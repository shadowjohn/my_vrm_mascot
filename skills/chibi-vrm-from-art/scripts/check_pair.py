"""Read-only VRM 1.0 / VRMA 1.0 structural checks. Does not evaluate skinning or playback."""
import argparse
import json
import struct
from pathlib import Path

SIDES = ("left", "right")
REQUIRED = {"hips", "spine", "head"} | {
    side + part for side in SIDES
    for part in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")
}
FINGERS = {side + finger + joint for side in SIDES
           for finger in ("Thumb", "Index", "Middle", "Ring", "Little")
           for joint in (("Metacarpal", "Proximal", "Distal") if finger == "Thumb"
                         else ("Proximal", "Intermediate", "Distal"))}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def require_names(expected, actual, label):
    missing = sorted(expected.difference(actual))
    check(not missing, f"missing {label}: {', '.join(missing)}")


def at(items, index, label):
    check(isinstance(items, list) and type(index) is int and 0 <= index < len(items),
          f"{label}: invalid index {index!r}")
    return items[index]


def read_glb(path, key):
    size = path.stat().st_size
    with path.open("rb") as f:
        check(size >= 20 and f.read(12) == struct.pack("<4sII", b"glTF", 2, size),
              "invalid GLB 2 header or file length")
        chunks = []
        while f.tell() < size:
            check(size - f.tell() >= 8, "truncated GLB chunk header")
            length, kind = struct.unpack("<I4s", f.read(8))
            check(length % 4 == 0 and length <= size - f.tell(), "invalid GLB chunk length")
            if not chunks:
                check(kind == b"JSON", "first GLB chunk must be JSON")
                doc = json.loads(f.read(length).decode("utf-8"))
            else:
                check(kind != b"JSON" and (kind != b"BIN\0" or len(chunks) == 1),
                      "duplicate or misplaced GLB chunk")
                f.seek(length, 1)
            chunks.append((kind, length))
    check(doc["asset"]["version"] == "2.0", "expected glTF 2.0")
    if doc.get("buffers") and "uri" not in doc["buffers"][0]:
        check(len(chunks) > 1 and chunks[1][0] == b"BIN\0" and
              0 <= chunks[1][1] - doc["buffers"][0]["byteLength"] <= 3, "missing or invalid BIN")
    ext = doc.get("extensions", {}).get(key, {})
    check(key in doc.get("extensionsUsed", []) and ext.get("specVersion") == "1.0",
          f"expected {key} 1.0")
    return doc, ext


def bindings(doc, ext, motion=False):
    bones = ext.get("humanoid", {}).get("humanBones", {})
    expr = ext.get("expressions", {})
    expressions = expr.get("preset", {}).copy()
    custom = expr.get("custom", {})
    check(not expressions.keys() & custom.keys(), "duplicate preset/custom expression")
    expressions.update(custom)
    nodes = {}
    for kind, refs in (("bone", bones), ("expression", expressions if motion else {}),
                       ("lookAt", {"lookAt": ext["lookAt"]} if motion and "lookAt" in ext else {})):
        for name, ref in refs.items():
            index = ref["node"]
            at(doc["nodes"], index, name)
            check(index not in nodes, f"{name}: node {index} already mapped to {nodes.get(index)}")
            nodes[index] = (kind, name)
    return bones, expressions, nodes


def has_bind(doc, expr, name):
    active = False
    for bind in expr.get("morphTargetBinds", []):
        node = at(doc["nodes"], bind["node"], name)
        mesh = at(doc["meshes"], node["mesh"], name)
        check(mesh["primitives"], f"{name}: empty mesh")
        for primitive in mesh["primitives"]:
            at(primitive.get("targets", []), bind["index"], f"{name} morph target")
        active |= 0 < bind["weight"] <= 1
    for kind, fields in (("materialColorBinds", ("type", "targetValue")),
                         ("textureTransformBinds", ("scale", "offset"))):
        for bind in expr.get(kind, []):
            at(doc["materials"], bind["material"], name)
            active |= all(bind.get(field) for field in fields)
    return active


def tracks(doc, nodes, fingers, expressions):
    check(len(doc.get("animations", [])) == 1, "expected one VRMA animation")
    clip = doc["animations"][0]
    seen, rotations, faces = set(), set(), set()
    for channel in clip["channels"]:
        target = channel["target"]
        index, path = target["node"], target["path"]
        at(doc["nodes"], index, "animation target")
        check(index in nodes, f"unmapped animated node {index}")
        kind, name = nodes[index]
        check((index, path) not in seen, f"{name}: duplicate {path} channel")
        seen.add((index, path))
        if kind == "lookAt":
            check(path == "rotation", f"lookAt: invalid {path} track")
        elif kind == "bone" and path == "rotation":
            rotations.add(name)
        else:
            check(path == "translation" and (kind != "bone" or name == "hips"),
                  f"{name}: invalid {path} track")
            if kind == "expression":
                faces.add(name)
        sampler = at(clip["samplers"], channel["sampler"], f"{name} sampler")
        times = at(doc["accessors"], sampler["input"], f"{name} input")
        values = at(doc["accessors"], sampler["output"], f"{name} output")
        mult = 3 if sampler.get("interpolation") == "CUBICSPLINE" else 1
        check(times["type"] == "SCALAR" and times["count"] > 0 and
              values["type"] == ("VEC4" if path == "rotation" else "VEC3") and
              values["count"] == times["count"] * mult, f"{name}: incompatible sampler accessors")
    check(seen, "empty VRMA animation")
    require_names(fingers, rotations, "finger rotation tracks")
    require_names(expressions, faces, "expression translation tracks")
    return {"rotations": len(rotations), "expressionTracks": sorted(faces),
            "hipsTranslation": any(nodes[i] == ("bone", "hips") and p == "translation" for i, p in seen)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("avatar", type=Path)
    parser.add_argument("motion", nargs="?", type=Path)
    parser.add_argument("--require-fingers", action="store_true")
    parser.add_argument("--expression", action="append", default=[])
    parser.add_argument("--min-springs", type=int, default=0)
    args = parser.parse_args()
    fingers = FINGERS if args.require_fingers else set()
    requested = set(args.expression)
    path = args.avatar
    try:
        doc, ext = read_glb(path, "VRMC_vrm")
        bones, expressions, _ = bindings(doc, ext)
        require_names(REQUIRED | fingers, bones, "avatar bones")
        require_names(requested, expressions, "avatar expressions")
        bound = {name for name, expr in expressions.items() if has_bind(doc, expr, name)}
        require_names(requested, bound, "active expression binds")
        springs = doc["extensions"].get("VRMC_springBone", {}).get("springs", [])
        for spring in springs:
            check(spring["joints"], "empty spring chain")
            for joint in spring["joints"]:
                at(doc["nodes"], joint["node"], "spring joint")
        check(0 <= args.min_springs <= len(springs), f"found {len(springs)} springs, requested {args.min_springs}")
        result = dict(bones=len(bones), fingers=len(FINGERS.intersection(bones)),
                      boundExpressions=sorted(bound), springs=len(springs))
        if args.motion:
            path = args.motion
            motion, animation = read_glb(path, "VRMC_vrm_animation")
            mapped, faces, nodes = bindings(motion, animation, True)
            require_names(set(mapped), bones, "VRMA bones on avatar")
            require_names(set(faces), expressions, "VRMA expressions on avatar")
            result.update(tracks(motion, nodes, fingers, requested))
            inactive = sorted(set(result["expressionTracks"]) - bound)
            if inactive:
                result["unboundExpressionTracks"] = inactive
        print(json.dumps(result))
    except (OSError, ValueError, TypeError, AttributeError, KeyError, IndexError, struct.error) as exc:
        parser.error(f"{path}: {exc}")


if __name__ == "__main__":
    main()
