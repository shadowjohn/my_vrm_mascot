"""Read-only checks for three RGBA projections and a VRM 1.0 rig. No network or Blender required."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def views(args):
    try:
        from PIL import Image
    except ImportError as exc:
        raise ValueError("views requires Pillow") from exc

    report, crops, warnings = {}, set(), []
    for slot in ("front", args.side, "back"):
        path = args.folder / ("side.png" if slot == args.side else slot + ".png")
        with Image.open(path) as image:
            require(image.format == "PNG" and image.mode == "RGBA" and not image.is_animated,
                    f"{path}: expected one RGBA PNG")
            require(image.width * image.height <= 16_000_000, f"{path}: exceeds 16 MP")
            alpha = image.getchannel("A")
            lo, hi = alpha.getextrema()
            require(lo == 0 and hi >= 128, f"{path}: missing transparency or silhouette")
            box = alpha.point(lambda a: 255 if a >= 8 else 0).getbbox()
            # Ignore padding and hidden RGB in fully transparent pixels.
            crop = image.crop(box).convert("RGBa")
            key = (crop.size, hashlib.sha256(crop.tobytes()).digest())
            require(key not in crops, f"{path}: duplicate view after alpha crop")
            crops.add(key)
            if 0 in box[:2] or box[2] == image.width or box[3] == image.height:
                warnings.append(f"{slot}: alpha touches an edge, inspect for clipping")
            report[slot] = dict(sha256=digest(path), size=list(image.size), alpha8_bbox=list(box),
                                widthHeight=round(crop.width / crop.height, 4))
    result = dict(views=report, warnings=warnings)
    require(bool(args.proof) == bool(args.mesh), "provide --proof and --mesh together")
    if args.proof:
        # Match an explicit 3WA 2mv receipt to local files. Never follow paths in a receipt.
        proof = json.loads(args.proof.read_text(encoding="utf-8-sig"))
        require(proof["model"] == "tencent/Hunyuan3D-2mv", "unexpected model")
        require(set(proof["views"]) == set(report), "different view slots")
        for slot, data in report.items():
            for field in ("sha256", "size", "alpha8_bbox"):
                require(proof["views"][slot][field] == data[field], f"{slot}: {field} mismatch")
        enc = proof["encoder"]
        slots = [0, 1, 2] if args.side == "left" else [0, 2, 3]
        hashes = enc["tensor_sha256"]
        shape = enc["input_shape"]
        require(enc["name"] == "DinoImageEncoderMV" and enc["view_idxs"] == slots
                and len(shape) == 5 and shape[:3] == [1, 3, 3] and min(shape[-2:]) > 0
                and len(hashes) == len(set(hashes)) == 3
                and all(re.fullmatch("[0-9a-f]{64}", h) for h in hashes), "invalid encoder views")
        require(args.mesh.stat().st_size == proof["bytes"] and digest(args.mesh) == proof["sha256"],
                "white mesh does not match receipt")
        result.update(encoderSlots=slots, meshSHA256=proof["sha256"])
    return result


def glb(path):
    size = path.stat().st_size
    with path.open("rb") as stream:
        magic, version, length, n, kind = struct.unpack("<4sIII4s", stream.read(20))
        require((magic, version, length, kind) == (b"glTF", 2, size, b"JSON")
                and 0 < n <= size - 28 and n % 4 == 0, "invalid GLB header or JSON chunk")
        doc = json.loads(stream.read(n).decode("utf-8"))
        count, tag = struct.unpack("<I4s", stream.read(8))
        require(tag == b"BIN\0" and count % 4 == 0 and count == size - 28 - n
                and 0 < doc["buffers"][0]["byteLength"] <= count <= doc["buffers"][0]["byteLength"] + 3,
                "invalid GLB binary chunk")
    require(doc["asset"]["version"] == "2.0" and "VRMC_vrm" in doc["extensionsUsed"]
            and doc["extensions"]["VRMC_vrm"]["specVersion"] == "1.0", "expected VRM 1.0")
    return doc


def index(items, i, label):
    require(type(i) is int and 0 <= i < len(items), f"{label}: invalid index {i!r}")
    return i


def graph(nodes):
    parents = {}
    for i, node in enumerate(nodes):
        for child in node.get("children", []):
            index(nodes, child, f"node {i}")
            require(child not in parents, f"node {child} referenced by multiple parents")
            parents[child] = i
    visited = set()
    for i in parents:
        chain = set()
        while i in parents and i not in visited:
            require(i not in chain, f"cycle at node {i}")
            chain.add(i)
            i = parents[i]
        visited.update(chain)

    def ordered(seq, label):
        for a, b in zip(seq, seq[1:]):
            i = parents.get(b)
            while i is not None and i != a:
                i = parents.get(i)
            require(i == a, f"{label}: node {b} does not descend from {a}")
    return ordered


def humanoid(doc, ordered, fingers):
    refs = doc["extensions"]["VRMC_vrm"]["humanoid"]["humanBones"]
    bones = {k: index(doc["nodes"], v["node"], k) for k, v in refs.items()}
    require(len(set(bones.values())) == len(bones), "duplicate humanoid node mapping")

    def chain(names, optional=()):
        missing = set(names) - set(optional) - bones.keys()
        require(not missing, "missing bones: " + ", ".join(sorted(missing)))
        ordered([bones[k] for k in names if k in bones], names[-1])

    chest = ["chest", "upperChest"]
    chain(["hips", "spine", *chest, "neck", "head"], [*chest, "neck"])
    total = 0
    for side in ("left", "right"):
        limb = [side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")]
        chain(["spine", *chest, *limb], [*chest, limb[0]])
        leg = [side + k for k in ("UpperLeg", "LowerLeg", "Foot", "Toes")]
        chain(["hips", *leg], [leg[-1]])
        for digit in ("Thumb", "Index", "Middle", "Ring", "Little"):
            parts = ("Metacarpal", "Proximal") if digit == "Thumb" else ("Proximal", "Intermediate")
            names = [side + digit + end for end in (*parts, "Distal")]
            chain([limb[-1], *names], [] if fingers else names)
            total += sum(name in bones for name in names)
    return dict(humanoid=len(bones), fingers=total)


def vrm(args):
    doc = glb(args.avatar)
    nodes = doc["nodes"]
    ordered = graph(nodes)
    result = humanoid(doc, ordered, args.require_fingers)
    ext = doc["extensions"].get("VRMC_springBone", {})
    if "VRMC_springBone" in doc["extensions"]:
        require("VRMC_springBone" in doc["extensionsUsed"] and ext["specVersion"] == "1.0",
                "expected VRMC_springBone 1.0")
    colliders = ext.get("colliders", [])
    groups = ext.get("colliderGroups", [])
    for i, c in enumerate(colliders):
        index(nodes, c["node"], f"collider {i}")
        require(set(c["shape"]) in ({"sphere"}, {"capsule"}), f"invalid collider shape {i}")
        radius = next(iter(c["shape"].values()))["radius"]
        require(math.isfinite(radius) and radius >= 0, f"invalid collider radius {i}")
    for i, group in enumerate(groups):
        for c in group["colliders"]:
            index(colliders, c, f"collider group {i}")
    chains, driven = [], set()
    for i, spring in enumerate(ext.get("springs", [])):
        name = spring.get("name", f"spring {i}")
        joints = [index(nodes, j["node"], name) for j in spring["joints"]]
        require(len(joints) >= 2, f"{name}: need a root and a tip for playback")
        ordered(joints, name)
        # Only the segment starts are driven. A tip may start the next chain.
        require(driven.isdisjoint(joints[:-1]), f"{name}: duplicate driven spring joint")
        driven.update(joints[:-1])
        if "center" in spring:
            index(nodes, spring["center"], name)
        links = spring.get("colliderGroups", [])
        for g in links:
            index(groups, g, name)
        chains.append(dict(name=name, joints=len(joints), groups=links))
    require(0 <= args.min_springs <= len(chains),
            f"found {len(chains)} springs, requested {args.min_springs}")
    count = sum(c["joints"] for c in chains)
    result.update(sha256=digest(args.avatar), meshes=len(doc["meshes"]), springs=len(chains),
                  springJoints=count, segments=count - len(chains), colliders=len(colliders),
                  colliderGroups=len(groups), chains=chains)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    v = modes.add_parser("views", help="check front.png, side.png, back.png with Pillow")
    v.add_argument("folder", type=Path)
    v.add_argument("--side", choices=("left", "right"), default="left")
    v.add_argument("--proof", type=Path, help="3WA 2mv GLB receipt JSON")
    v.add_argument("--mesh", type=Path, help="original white GLB corresponding to --proof")
    m = modes.add_parser("vrm", help="inspect humanoid ancestry and spring connections")
    m.add_argument("avatar", type=Path)
    m.add_argument("--require-fingers", action="store_true")
    m.add_argument("--min-springs", type=int, default=0)
    args = parser.parse_args()
    try:
        result = views(args) if args.mode == "views" else vrm(args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, KeyError, TypeError, ValueError, IndexError, AttributeError, struct.error) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
