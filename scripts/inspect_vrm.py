import argparse
import json
import struct
from collections.abc import Mapping
from pathlib import Path


JSON_CHUNK = 0x4E4F534A


def read_glb_json(path):
    path = Path(path)
    raw = path.read_bytes()
    if len(raw) < 12:
        raise ValueError(f"Invalid GLB header: {path}")

    magic, version, length = struct.unpack_from("<4sII", raw, 0)
    if magic != b"glTF" or version != 2 or length != len(raw):
        raise ValueError(f"Invalid GLB header: {path}")

    offset = 12
    json_chunk = None
    while offset < len(raw):
        if offset + 8 > len(raw):
            raise ValueError(f"Invalid GLB chunk: {path}")
        size, chunk_type = struct.unpack_from("<II", raw, offset)
        offset += 8
        end = offset + size
        if end > len(raw):
            raise ValueError(f"Invalid GLB chunk: {path}")
        if chunk_type == JSON_CHUNK and json_chunk is None:
            json_chunk = raw[offset:end]
        offset = end

    if json_chunk is None:
        raise ValueError(f"GLB JSON chunk not found: {path}")
    try:
        document = json.loads(json_chunk.decode("utf-8").rstrip(" \t\r\n\0"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Invalid GLB JSON chunk: {path}") from error
    if not isinstance(document, dict):
        raise ValueError(f"GLB JSON root must be an object: {path}")
    return document


def _node_name(document, index):
    nodes = document.get("nodes", [])
    if not isinstance(index, int) or not 0 <= index < len(nodes):
        raise ValueError(f"Invalid humanoid node index: {index}")
    return nodes[index].get("name") or f"node_{index}"


def _mesh_structure(document, path):
    meshes = document.get("meshes", [])
    if not isinstance(meshes, list):
        raise ValueError(f"GLB meshes must be an array: {path}")

    primitives = []
    morph_targets = 0
    for mesh_index, mesh in enumerate(meshes):
        if not isinstance(mesh, Mapping):
            raise ValueError(f"GLB mesh {mesh_index} must be an object: {path}")
        mesh_primitives = mesh.get("primitives", [])
        if not isinstance(mesh_primitives, list):
            raise ValueError(
                f"GLB mesh {mesh_index} primitives must be an array: {path}"
            )
        for primitive_index, primitive in enumerate(mesh_primitives):
            if not isinstance(primitive, Mapping):
                raise ValueError(
                    f"GLB mesh {mesh_index} primitive {primitive_index} "
                    f"must be an object: {path}"
                )
            targets = primitive.get("targets", [])
            if not isinstance(targets, list):
                raise ValueError(
                    f"GLB mesh {mesh_index} primitive {primitive_index} "
                    f"targets must be an array: {path}"
                )
            for target_index, target in enumerate(targets):
                if not isinstance(target, Mapping):
                    raise ValueError(
                        f"GLB mesh {mesh_index} primitive {primitive_index} "
                        f"target {target_index} must be an object: {path}"
                    )
            primitives.append(primitive)
            morph_targets += len(targets)
    return len(meshes), primitives, morph_targets


def _bounds(document, primitives):
    accessors = document.get("accessors", [])
    positions = {
        primitive.get("attributes", {}).get("POSITION")
        for primitive in primitives
    }
    pairs = [
        (accessors[index].get("min"), accessors[index].get("max"))
        for index in positions
        if isinstance(index, int) and 0 <= index < len(accessors)
    ]
    pairs = [pair for pair in pairs if all(len(value or []) >= 3 for value in pair)]
    if not pairs:
        return {"min": None, "max": None, "height": None}

    minimum = [min(pair[0][axis] for pair in pairs) for axis in range(3)]
    maximum = [max(pair[1][axis] for pair in pairs) for axis in range(3)]
    return {"min": minimum, "max": maximum, "height": maximum[1] - minimum[1]}


def _vrm1_summary(document, vrm):
    human_bones = vrm.get("humanoid", {}).get("humanBones", {})
    humanoid = {
        bone: _node_name(document, binding.get("node"))
        for bone, binding in human_bones.items()
    }
    presets = vrm.get("expressions", {}).get("preset", {})
    expressions = {
        name: len(expression.get("morphTargetBinds", []))
        for name, expression in presets.items()
    }

    spring = document.get("extensions", {}).get("VRMC_springBone", {})
    springs = spring.get("springs", [])
    return humanoid, expressions, {
        "springs": len(springs),
        "joints": sum(len(item.get("joints", [])) for item in springs),
        "colliders": len(spring.get("colliders", [])),
        "colliderGroups": len(spring.get("colliderGroups", [])),
        "names": [item["name"] for item in springs if item.get("name")],
    }


def _vrm0_summary(document, vrm):
    humanoid = {
        binding["bone"]: _node_name(document, binding.get("node"))
        for binding in vrm.get("humanoid", {}).get("humanBones", [])
        if binding.get("bone")
    }
    groups = vrm.get("blendShapeMaster", {}).get("blendShapeGroups", [])
    expressions = {
        (group.get("presetName") or group.get("name", "")).lower(): len(
            group.get("binds", [])
        )
        for group in groups
        if group.get("presetName") or group.get("name")
    }

    secondary = vrm.get("secondaryAnimation", {})
    springs = secondary.get("boneGroups", [])
    collider_groups = secondary.get("colliderGroups", [])
    return humanoid, expressions, {
        "springs": len(springs),
        "joints": sum(len(item.get("bones", [])) for item in springs),
        "colliders": sum(len(item.get("colliders", [])) for item in collider_groups),
        "colliderGroups": len(collider_groups),
        "names": [
            item.get("comment") or item.get("name")
            for item in springs
            if item.get("comment") or item.get("name")
        ],
    }


def inspect_vrm(path):
    path = Path(path)
    document = read_glb_json(path)
    mesh_count, primitives, morph_targets = _mesh_structure(document, path)
    extensions = document.get("extensions", {})
    if not isinstance(extensions, Mapping):
        raise ValueError(f"GLB extensions must be an object: {path}")
    if "VRMC_vrm" in extensions:
        vrm = extensions["VRMC_vrm"]
        if not isinstance(vrm, Mapping):
            raise ValueError(f"VRMC_vrm extension must be an object: {path}")
        if vrm.get("specVersion") != "1.0":
            raise ValueError(
                f"Unsupported VRMC_vrm specVersion: {vrm.get('specVersion')!r}"
            )
        version = "1.0"
        humanoid, expressions, spring = _vrm1_summary(document, vrm)
    elif "VRM" in extensions:
        vrm = extensions["VRM"]
        if not isinstance(vrm, Mapping):
            raise ValueError(f"VRM extension must be an object: {path}")
        if vrm.get("specVersion") not in (None, "0.0"):
            raise ValueError(
                f"Unsupported VRM specVersion: {vrm.get('specVersion')!r}"
            )
        version = "0.0"
        humanoid, expressions, spring = _vrm0_summary(document, vrm)
    else:
        raise ValueError(f"VRM extension not found: {path}")

    return {
        "vrmVersion": version,
        "bytes": path.stat().st_size,
        "counts": {
            "nodes": len(document.get("nodes", [])),
            "meshes": mesh_count,
            "materials": len(document.get("materials", [])),
            "textures": len(document.get("textures", [])),
            "images": len(document.get("images", [])),
            "primitives": len(primitives),
            "morphTargets": morph_targets,
        },
        "humanoidBones": humanoid,
        "expressionPresets": expressions,
        "springBone": spring,
        "bounds": _bounds(document, primitives),
    }


def main():
    parser = argparse.ArgumentParser(description="Inspect VRM metadata")
    parser.add_argument("models", nargs="+", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if len(args.models) not in (1, 2):
        parser.error("provide one or two VRM files")
    if args.output and args.output.resolve() in {
        model.resolve() for model in args.models
    }:
        parser.error("--output must not overwrite an input file")

    summaries = [inspect_vrm(path) for path in args.models]
    result = summaries[0] if len(summaries) == 1 else {
        "left": summaries[0],
        "right": summaries[1],
    }
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
