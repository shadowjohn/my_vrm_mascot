import argparse
import hashlib
import json
import math
import os
import struct
import sys
import uuid
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.inspect_vrm import inspect_vrm, read_glb_json


IK_CONTROLS = {"handIK.L", "handIK.R", "topIK.L", "topIK.R"}
SOURCE_URL = "https://sketchfab.com/3d-models/nanachi-made-in-abyss-081b710e909f4172af5b47ff7cba33e3"
VRM_NAME = "Nanachi - DimitriyArts conversion PoC"
VRM_VERSION = "1.0-local-poc"
VRM_AUTHORS = ["DimitriyArts", "FeatherMountain / 3wa.tw"]
VRM_COPYRIGHT = "Nanachi | Made in abyss by DimitriyArts"
VRM_THIRD_PARTY_LICENSES = (
    "CC BY 4.0 model license; Made in Abyss character rights are not granted."
)
VRM_LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
EXPECTED_RAW_LOOK_AT_OFFSET = (0.0, -0.08, 0.18)
EXPECTED_RAW_GRAVITY_DIR = (0.0, -1.0, 0.0)
COLLIDERS = (
    ("Head", "head", (0.0, -0.03, 0.10), 0.16),
    ("Chest", "spine.003", (0.0, 0.0, 0.0), 0.18),
    ("Hips", "spine", (0.0, 0.0, 0.0), 0.16),
)
SPRINGS = (
    ("Ear.L", ("ear1.L", "ear2.L", "ear3.L", "ear4.L"), 1.20, 0.35, 0.10, 0.020, ("Head",)),
    ("Ear.R", ("ear1.R", "ear2.R", "ear3.R", "ear4.R"), 1.20, 0.35, 0.10, 0.020, ("Head",)),
    ("SideHair.L", ("twis.L", "twis.L.001"), 0.80, 0.45, 0.25, 0.025, ("Head", "Chest")),
    ("SideHair.R", ("twis.R", "twis.R.001"), 0.80, 0.45, 0.25, 0.025, ("Head", "Chest")),
    ("BackHair", ("back2", "back3", "back4"), 0.65, 0.50, 0.30, 0.030, ("Chest",)),
    ("Tail", ("tail1", "tail2", "tail3", "tail4", "tail5"), 0.55, 0.35, 0.35, 0.035, ("Hips",)),
)
REQUIRED_HUMANOID_BONES = {
    "hips",
    "spine",
    "head",
    "leftUpperArm",
    "rightUpperArm",
    "leftLowerArm",
    "rightLowerArm",
    "leftHand",
    "rightHand",
    "leftUpperLeg",
    "rightUpperLeg",
    "leftLowerLeg",
    "rightLowerLeg",
    "leftFoot",
    "rightFoot",
}
EXPECTED_SOURCE_IMAGES = {
    "eye",
    "hair",
    "hair_abm",
    "hair_back",
    "helmet",
    "nanachi_body",
    "pants",
}
BLENDER_GENERATED_IMAGES = {"Render Result", "Viewer Node"}
HUMANOID_MAP = {
    "hips": "spine",
    "spine": "spine.001",
    "chest": "spine.002",
    "upper_chest": "spine.003",
    "neck": "neck",
    "head": "head",
    "left_eye": "eye.L",
    "right_eye": "eye.R",
    "left_shoulder": "shoulder.L",
    "right_shoulder": "shoulder.R",
    "left_upper_arm": "elbow.L",
    "right_upper_arm": "elbow.R",
    "left_lower_arm": "arm.L",
    "right_lower_arm": "arm.R",
    "left_hand": "hand.L",
    "right_hand": "hand.R",
    "left_upper_leg": "thigh.L",
    "right_upper_leg": "thigh.R",
    "left_lower_leg": "foot.L",
    "right_lower_leg": "foot.R",
    "left_foot": "top.L",
    "right_foot": "top.R",
    "left_toes": "top2.L",
    "right_toes": "top2.R",
    "left_thumb_metacarpal": "thumb1.L",
    "left_thumb_proximal": "thumb2.L",
    "right_thumb_metacarpal": "thumb1.R",
    "right_thumb_proximal": "thumb2.R",
}
for side, suffix in (("left", "L"), ("right", "R")):
    for finger, number in (("index", 1), ("middle", 2), ("ring", 3), ("little", 4)):
        HUMANOID_MAP[f"{side}_{finger}_proximal"] = f"finger{number}1.{suffix}"
        HUMANOID_MAP[f"{side}_{finger}_intermediate"] = f"finger{number}2.{suffix}"


def parse_args():
    parser = argparse.ArgumentParser(description="Prepare the Nanachi VRM source blend")
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--output-blend", required=True, type=Path)
    parser.add_argument("--output-vrm", type=Path)
    parser.add_argument("--report", required=True, type=Path)
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    args = parser.parse_args(argv)
    if args.prepare_only and args.output_vrm is not None:
        parser.error("--prepare-only cannot be combined with --output-vrm")
    if not args.prepare_only and args.output_vrm is None:
        parser.error("--output-vrm is required unless --prepare-only")
    return args


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def unique_temp_path(path, purpose):
    return path.with_name(
        f".{path.stem}.{purpose}-{uuid.uuid4().hex}{path.suffix}"
    )


def update_scene():
    bpy.context.view_layer.update()
    bpy.context.evaluated_depsgraph_get().update()


def mesh_objects():
    return sorted((obj for obj in bpy.data.objects if obj.type == "MESH"), key=lambda obj: obj.name)


def shape_key_names(obj):
    if not obj.data.shape_keys:
        return []
    return [key.name for key in obj.data.shape_keys.key_blocks]


def zero_shape_keys(objects):
    for obj in objects:
        if obj.data.shape_keys:
            for key in obj.data.shape_keys.key_blocks:
                key.value = 0.0
    update_scene()


def validate_source(armature, objects):
    if armature.type != "ARMATURE":
        raise RuntimeError("source contract failed: Armature must be an armature object")
    body = bpy.data.objects.get("body")
    if body is None or body.type != "MESH":
        raise RuntimeError("source contract failed: missing mesh object body")
    if shape_key_names(body) != ["Basis", "smile", "Key 2"]:
        raise RuntimeError("source contract failed: body shape keys must be Basis, smile, Key 2")

    bone_names = set(armature.data.bones.keys())
    missing_bones = sorted(set(HUMANOID_MAP.values()) - bone_names)
    if missing_bones:
        raise RuntimeError(f"source contract failed: missing mapped bones: {missing_bones}")
    missing_controls = sorted(IK_CONTROLS - bone_names)
    if missing_controls:
        raise RuntimeError(f"source contract failed: missing IK controls: {missing_controls}")

    if len(objects) != 17:
        raise RuntimeError(f"source contract failed: expected 17 meshes, found {len(objects)}")
    for obj in objects:
        modifiers = [modifier for modifier in obj.modifiers if modifier.type == "ARMATURE"]
        if obj.parent != armature or len(modifiers) != 1 or modifiers[0].object != armature:
            raise RuntimeError(
                f"source contract failed: {obj.name} must be parented to Armature with one Armature modifier"
            )

    source_images = {
        image.name: image
        for image in bpy.data.images
        if image.name not in BLENDER_GENERATED_IMAGES
    }
    missing_images = sorted(EXPECTED_SOURCE_IMAGES - set(source_images))
    if missing_images:
        raise ValueError(f"source contract failed: missing required images: {missing_images}")
    unexpected_images = sorted(set(source_images) - EXPECTED_SOURCE_IMAGES)
    if unexpected_images:
        raise ValueError(f"source contract failed: unexpected source images: {unexpected_images}")

    unpacked = sorted(
        name
        for name in EXPECTED_SOURCE_IMAGES
        if source_images[name].packed_file is None
    )
    if unpacked:
        raise ValueError(f"source contract failed: required images must be packed: {unpacked}")

    weighted_helpers = {}
    for name in ("arm.L.001", "arm.R.001"):
        group = body.vertex_groups.get(name)
        count = 0
        if group:
            count = sum(
                1
                for vertex in body.data.vertices
                if any(item.group == group.index and item.weight > 0.0 for item in vertex.groups)
            )
        weighted_helpers[name] = count
    expected = {"arm.L.001": 1708, "arm.R.001": 2318}
    if weighted_helpers != expected:
        raise RuntimeError(f"source contract failed: weighted helper counts changed: {weighted_helpers}")

def clear_animation_and_scene(armature, objects):
    for obj in list(bpy.data.objects):
        if obj != armature and obj not in objects:
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in [armature, *objects]:
        obj.animation_data_clear()
        if getattr(obj, "data", None):
            obj.data.animation_data_clear()
        if obj.type == "MESH" and obj.data.shape_keys:
            obj.data.shape_keys.animation_data_clear()
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)

    removed = []
    for pose_bone in armature.pose.bones:
        for constraint in list(pose_bone.constraints):
            if constraint.type in {"IK", "COPY_ROTATION"}:
                removed.append((pose_bone.name, constraint.name, constraint.type))
                pose_bone.constraints.remove(constraint)
    if len(removed) != 10:
        raise RuntimeError(f"source contract failed: expected 10 IK/copy-rotation constraints, found {len(removed)}")
    for pose_bone in armature.pose.bones:
        pose_bone.matrix_basis.identity()
    zero_shape_keys(objects)


def activate_object(obj):
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def apply_pre_armature_modifiers(objects):
    for obj in objects:
        if obj.name == "NurbsPath.004" and shape_key_names(obj) == ["Basis"]:
            obj.shape_key_remove(obj.data.shape_keys.key_blocks[0])
        while obj.modifiers and obj.modifiers[0].type != "ARMATURE":
            activate_object(obj)
            name = obj.modifiers[0].name
            result = bpy.ops.object.modifier_apply(modifier=name)
            if "FINISHED" not in result:
                raise RuntimeError(f"failed to apply modifier {obj.name}:{name}")
            update_scene()


def align_pose_bone(armature, bone_name, target_world_direction):
    pose_bone = armature.pose.bones[bone_name]
    head = armature.matrix_world @ pose_bone.head
    tail = armature.matrix_world @ pose_bone.tail
    direction = tail - head
    if direction.length == 0.0:
        raise RuntimeError(f"cannot align zero-length bone: {bone_name}")
    rotation = direction.normalized().rotation_difference(Vector(target_world_direction).normalized())
    pivot = Matrix.Translation(head)
    pose_bone.matrix = armature.matrix_world.inverted_safe() @ (
        pivot
        @ rotation.to_matrix().to_4x4()
        @ pivot.inverted_safe()
        @ armature.matrix_world
        @ pose_bone.matrix
    )
    update_scene()


def pose_t(armature):
    armature.matrix_world = Matrix.Rotation(-math.pi / 2.0, 4, "Z") @ armature.matrix_world
    update_scene()
    for suffix, direction in (("L", (1.0, 0.0, 0.0)), ("R", (-1.0, 0.0, 0.0))):
        for name in ("shoulder", "elbow", "arm", "hand"):
            align_pose_bone(armature, f"{name}.{suffix}", direction)
    for suffix in ("L", "R"):
        for name in ("thigh", "foot"):
            align_pose_bone(armature, f"{name}.{suffix}", (0.0, 0.0, -1.0))


def capture_evaluated_local(obj):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)
    try:
        to_local = obj.matrix_world.inverted_safe() @ evaluated.matrix_world
        return [tuple(to_local @ vertex.co) for vertex in mesh.vertices]
    finally:
        evaluated.to_mesh_clear()


def capture_evaluated_world(obj):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)
    try:
        return [tuple(evaluated.matrix_world @ vertex.co) for vertex in mesh.vertices]
    finally:
        evaluated.to_mesh_clear()


def disable_non_armature_modifiers(objects):
    states = []
    for obj in objects:
        for modifier in obj.modifiers:
            if modifier.type != "ARMATURE":
                states.append((modifier, modifier.show_viewport))
                modifier.show_viewport = False
    update_scene()
    return states


def restore_modifiers(states):
    for modifier, show_viewport in states:
        modifier.show_viewport = show_viewport
    update_scene()


def capture_states(objects, capture):
    captured = {}
    for obj in objects:
        zero_shape_keys(objects)
        states = {"Basis": capture(obj)}
        keys = obj.data.shape_keys.key_blocks if obj.data.shape_keys else []
        for key in list(keys)[1:]:
            zero_shape_keys(objects)
            key.value = 1.0
            update_scene()
            states[key.name] = capture(obj)
        captured[obj.name] = states
    zero_shape_keys(objects)
    return captured


def write_coordinates(objects, captured):
    for obj in objects:
        states = captured[obj.name]
        basis = states["Basis"]
        if len(basis) != len(obj.data.vertices):
            raise RuntimeError(
                f"pose capture changed vertex count for {obj.name}: {len(obj.data.vertices)} -> {len(basis)}"
            )
        obj.data.vertices.foreach_set("co", [value for co in basis for value in co])
        if obj.data.shape_keys:
            for key in obj.data.shape_keys.key_blocks:
                coords = states[key.name]
                if len(coords) != len(key.data):
                    raise RuntimeError(f"shape-key capture changed vertex count for {obj.name}:{key.name}")
                key.data.foreach_set("co", [value for co in coords for value in co])
                key.value = 0.0
        obj.data.update()
    update_scene()


def apply_pose_as_rest(armature):
    activate_object(armature)
    bpy.ops.object.mode_set(mode="POSE")
    result = bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if "FINISHED" not in result:
        raise RuntimeError("failed to apply T-pose as rest pose")
    update_scene()


def compare_geometry(before, objects):
    after = capture_states(objects, capture_evaluated_world)
    if set(after) != set(before):
        raise RuntimeError("pose bake changed mesh object names")

    errors = {}
    for object_name, expected_states in before.items():
        actual_states = after[object_name]
        if list(actual_states) != list(expected_states):
            raise RuntimeError(
                f"pose bake changed state names for {object_name}: "
                f"{list(expected_states)} -> {list(actual_states)}"
            )
        errors[object_name] = {}
        for state_name, expected in expected_states.items():
            actual = actual_states[state_name]
            if len(actual) != len(expected):
                raise RuntimeError(
                    f"pose bake changed evaluated vertex count for {object_name}:{state_name}: "
                    f"{len(expected)} -> {len(actual)}"
                )
            error = max(
                ((Vector(left) - Vector(right)).length for left, right in zip(expected, actual)),
                default=0.0,
            )
            errors[object_name][state_name] = error
            if error > 0.0001:
                raise RuntimeError(
                    f"pose bake world-space error for {object_name}:{state_name} "
                    f"is {error:.9f}, exceeds 0.0001"
                )
    maximum = max(error for states in errors.values() for error in states.values())
    return maximum, errors


def validate_shape_deformation(objects):
    body = next(obj for obj in objects if obj.name == "body")
    keys = body.data.shape_keys.key_blocks
    basis = keys["Basis"]
    deformation = {}
    for name in ("smile", "Key 2"):
        deformation[name] = max(
            (keys[name].data[index].co - basis.data[index].co).length
            for index in range(len(basis.data))
        )
        if deformation[name] <= 0.0:
            raise RuntimeError(f"body shape key lost deformation: {name}")
    return deformation


def remove_ik_controls(armature, objects):
    used = set()
    for obj in objects:
        for vertex in obj.data.vertices:
            for item in vertex.groups:
                if item.weight > 0.0:
                    used.add(obj.vertex_groups[item.group].name)
    weighted = sorted(IK_CONTROLS & used)
    if weighted:
        raise RuntimeError(f"refusing to remove weighted IK controls: {weighted}")

    activate_object(armature)
    bpy.ops.object.mode_set(mode="EDIT")
    for name in sorted(IK_CONTROLS):
        armature.data.edit_bones.remove(armature.data.edit_bones[name])
    bpy.ops.object.mode_set(mode="OBJECT")
    update_scene()
    return sorted(IK_CONTROLS)


def visible_bounds(objects):
    minimum = Vector((math.inf, math.inf, math.inf))
    maximum = Vector((-math.inf, -math.inf, -math.inf))
    for obj in objects:
        for co in capture_evaluated_world(obj):
            point = Vector(co)
            minimum.x = min(minimum.x, point.x)
            minimum.y = min(minimum.y, point.y)
            minimum.z = min(minimum.z, point.z)
            maximum.x = max(maximum.x, point.x)
            maximum.y = max(maximum.y, point.y)
            maximum.z = max(maximum.z, point.z)
    if not math.isfinite(minimum.x):
        raise RuntimeError("cannot normalize an empty model")
    return minimum, maximum


def normalize_root(armature, objects):
    minimum, maximum = visible_bounds(objects)
    height = maximum.z - minimum.z
    if height <= 0.0:
        raise RuntimeError("model has no visible height")
    factor = 1.2 / height
    armature.scale = Vector(armature.scale) * factor
    update_scene()

    minimum, maximum = visible_bounds(objects)
    armature.location += Vector(
        (-(minimum.x + maximum.x) / 2.0, -(minimum.y + maximum.y) / 2.0, -minimum.z)
    )
    update_scene()
    minimum, maximum = visible_bounds(objects)
    return {
        "min": list(minimum),
        "max": list(maximum),
        "height": maximum.z - minimum.z,
    }


def bone_direction(armature, name):
    bone = armature.pose.bones[name]
    return (armature.matrix_world @ bone.tail - armature.matrix_world @ bone.head).normalized()


def angle_degrees(left, right):
    return math.degrees(left.angle(right))


def t_pose_metrics(armature, pose_bake_error):
    arm_errors = []
    elbow_bends = []
    leg_errors = []
    for suffix, target in (("L", Vector((1.0, 0.0, 0.0))), ("R", Vector((-1.0, 0.0, 0.0)))):
        directions = [bone_direction(armature, f"{name}.{suffix}") for name in ("shoulder", "elbow", "arm", "hand")]
        arm_errors.extend(angle_degrees(direction, target) for direction in directions)
        elbow_bends.append(angle_degrees(directions[1], directions[2]))
        leg_errors.extend(
            angle_degrees(bone_direction(armature, f"{name}.{suffix}"), Vector((0.0, 0.0, -1.0)))
            for name in ("thigh", "foot")
        )
    return {
        "maxArmHorizontalErrorDegrees": max(arm_errors),
        "maxElbowBendDegrees": max(elbow_bends),
        "maxLegVerticalErrorDegrees": max(leg_errors),
        "maxPoseBakeError": pose_bake_error,
    }


def ensure_positive_mesh_scales(objects):
    applied = []
    for obj in objects:
        if all(component > 0 for component in obj.scale):
            continue
        before = capture_evaluated_world(obj)
        activate_object(obj)
        result = bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        if "FINISHED" not in result:
            raise RuntimeError(f"failed to apply rotation/scale for {obj.name}")
        update_scene()
        after = capture_evaluated_world(obj)
        if len(after) != len(before):
            raise RuntimeError(f"rotation/scale apply changed vertex count for {obj.name}")
        error = max(
            ((Vector(left) - Vector(right)).length for left, right in zip(before, after)),
            default=0.0,
        )
        if error > 0.0001:
            raise RuntimeError(
                f"rotation/scale apply shifted {obj.name} world geometry by {error:.9f}"
            )
        applied.append({"object": obj.name, "maxWorldError": error})

    invalid = {obj.name: list(obj.scale) for obj in objects if any(value <= 0 for value in obj.scale)}
    if invalid:
        raise RuntimeError(f"export meshes must have positive scale: {invalid}")
    return applied


def configure_vrm(armature):
    extension = armature.data.vrm_addon_extension
    extension.spec_version = "1.0"
    meta = extension.vrm1.meta
    meta.vrm_name = VRM_NAME
    meta.version = VRM_VERSION
    meta.authors.clear()
    for author in VRM_AUTHORS:
        meta.authors.add().value = author
    meta.references.clear()
    meta.references.add().value = SOURCE_URL
    meta.copyright_information = VRM_COPYRIGHT
    meta.third_party_licenses = VRM_THIRD_PARTY_LICENSES
    meta.avatar_permission = "everyone"
    meta.commercial_usage = "corporation"
    meta.credit_notation = "required"
    meta.allow_redistribution = True
    meta.modification = "allowModificationRedistribution"
    meta.other_license_url = VRM_LICENSE_URL

    human_bones = extension.vrm1.humanoid.human_bones
    human_bones.filter_by_human_bone_hierarchy = True
    for property_name, bone_name in HUMANOID_MAP.items():
        getattr(human_bones, property_name).node.bone_name = bone_name
    errors = list(human_bones.error_messages())
    if errors:
        raise ValueError("Invalid humanoid mapping: " + "; ".join(errors))

    look_at = extension.vrm1.look_at
    look_at.type = "bone"
    look_at.offset_from_head_bone = EXPECTED_RAW_LOOK_AT_OFFSET

    expressions = extension.vrm1.expressions
    for expression in expressions.all_name_to_expression_dict().values():
        expression.morph_target_binds.clear()
        expression.material_color_binds.clear()
        expression.texture_transform_binds.clear()
    expressions.custom.clear()
    happy = expressions.preset.happy
    bpy.data.objects["body"].data.name = "body"
    bind = happy.morph_target_binds.add()
    bind.node.mesh_object_name = "body"
    bind.index = "smile"
    bind.weight = 1.0

    spring_bone = extension.spring_bone1
    old_collider_objects = []
    for collider in spring_bone.colliders:
        if collider.bpy_object:
            old_collider_objects.extend(collider.bpy_object.children)
            old_collider_objects.append(collider.bpy_object)
    spring_bone.springs.clear()
    spring_bone.collider_groups.clear()
    spring_bone.colliders.clear()
    for obj in old_collider_objects:
        if obj.name in bpy.data.objects:
            bpy.data.objects.remove(obj, do_unlink=True)

    colliders = {}
    for group_name, bone_name, offset, radius in COLLIDERS:
        collider = spring_bone.add_collider(bpy.context, armature)
        collider.node.bone_name = bone_name
        collider.shape_type = "Sphere"
        collider.shape.sphere.offset = offset
        collider.shape.sphere.radius = radius
        colliders[group_name] = collider

    collider_groups = {}
    for group_name, *_rest in COLLIDERS:
        group = spring_bone.add_collider_group()
        group.vrm_name = group_name
        group.add_collider().collider_uuid = colliders[group_name].uuid
        collider_groups[group_name] = group

    for name, chain, stiffness, drag_force, gravity_power, hit_radius, groups in SPRINGS:
        spring = spring_bone.add_spring()
        spring.vrm_name = name
        for bone_name in chain:
            joint = spring.add_joint()
            joint.node.bone_name = bone_name
            joint.stiffness = stiffness
            joint.drag_force = drag_force
            joint.gravity_power = gravity_power
            joint.gravity_dir = (0.0, 0.0, -1.0)
            joint.hit_radius = hit_radius
        for group_name in groups:
            spring.add_collider_group().collider_group_uuid = collider_groups[group_name].uuid

    for group in spring_bone.collider_groups:
        group.fixup()
    for spring in spring_bone.springs:
        spring.fixup()
    return extension


def retain_happy_expression_preset(path):
    raw = path.read_bytes()
    if len(raw) < 12 or struct.unpack_from("<4sI", raw) != (b"glTF", 2):
        raise ValueError("Invalid exported GLB header")

    chunks = []
    document = None
    offset = 12
    while offset < len(raw):
        if offset + 8 > len(raw):
            raise ValueError("Invalid exported GLB chunk")
        chunk_length, chunk_type = struct.unpack_from("<II", raw, offset)
        offset += 8
        end = offset + chunk_length
        if end > len(raw):
            raise ValueError("Invalid exported GLB chunk")
        payload = raw[offset:end]
        if chunk_type == 0x4E4F534A:
            document = json.loads(payload.decode("utf-8").rstrip(" \t\r\n\0"))
        chunks.append((chunk_type, payload))
        offset = end

    if document is None:
        raise ValueError("Exported GLB JSON chunk not found")
    presets = document["extensions"]["VRMC_vrm"]["expressions"]["preset"]
    happy = presets.get("happy")
    if not isinstance(happy, dict):
        raise ValueError("Exported VRM happy expression missing")
    document["extensions"]["VRMC_vrm"]["expressions"]["preset"] = {"happy": happy}

    rewritten_chunks = []
    json_written = False
    for chunk_type, payload in chunks:
        if chunk_type == 0x4E4F534A and not json_written:
            payload = json.dumps(document, separators=(",", ":")).encode("utf-8")
            payload += b" " * (-len(payload) % 4)
            json_written = True
        rewritten_chunks.append(struct.pack("<II", len(payload), chunk_type) + payload)
    body = b"".join(rewritten_chunks)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)


def validate_vrm_output(path):
    summary = inspect_vrm(path)
    if summary["vrmVersion"] != "1.0":
        raise ValueError("VRM output must use VRM 1.0")

    document = read_glb_json(path)
    vrm = document["extensions"]["VRMC_vrm"]
    human_bones = vrm.get("humanoid", {}).get("humanBones", {})
    missing = sorted(REQUIRED_HUMANOID_BONES - set(human_bones))
    if missing:
        raise ValueError(f"VRM output is missing required humanoid bones: {missing}")
    assigned_nodes = [binding.get("node") for binding in human_bones.values()]
    if len(assigned_nodes) != len(set(assigned_nodes)):
        raise ValueError("VRM humanoid nodes must be unique")

    expected_meta = {
        "name": VRM_NAME,
        "version": VRM_VERSION,
        "authors": VRM_AUTHORS,
        "references": [SOURCE_URL],
        "copyrightInformation": VRM_COPYRIGHT,
        "thirdPartyLicenses": VRM_THIRD_PARTY_LICENSES,
        "avatarPermission": "everyone",
        "commercialUsage": "corporation",
        "creditNotation": "required",
        "allowRedistribution": True,
        "modification": "allowModificationRedistribution",
        "otherLicenseUrl": VRM_LICENSE_URL,
    }
    meta = vrm.get("meta", {})
    for name, expected in expected_meta.items():
        if meta.get(name) != expected:
            raise ValueError(
                f"VRM metadata {name} mismatch: {meta.get(name)!r} != {expected!r}"
            )

    look_at = vrm.get("lookAt", {})
    if look_at.get("type") != "bone":
        raise ValueError("VRM LookAt type must be bone")
    raw_offset = look_at.get("offsetFromHeadBone", [])
    if len(raw_offset) != len(EXPECTED_RAW_LOOK_AT_OFFSET) or not all(
        math.isclose(observed, expected, abs_tol=1e-6)
        for observed, expected in zip(raw_offset, EXPECTED_RAW_LOOK_AT_OFFSET)
    ):
        raise ValueError(f"VRM LookAt offset mismatch: {raw_offset}")

    invalid_scales = {
        index: node.get("scale")
        for index, node in enumerate(document.get("nodes", []))
        if any(component <= 0 for component in node.get("scale", []))
    }
    if invalid_scales:
        raise ValueError(f"VRM node scales must be positive: {invalid_scales}")
    if summary["expressionPresets"] != {"happy": 1}:
        raise ValueError(
            f"VRM happy expression mismatch: {summary['expressionPresets']}"
        )
    try:
        expressions = vrm["expressions"]
        presets = expressions["preset"]
        binds = presets["happy"]["morphTargetBinds"]
        bind = binds[0]
        node = document["nodes"][bind["node"]]
        mesh = document["meshes"][node["mesh"]]
        target_name = mesh["extras"]["targetNames"][bind["index"]]
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError("VRM happy expression mismatch") from error
    if (
        set(presets) != {"happy"}
        or expressions.get("custom") != {}
        or len(binds) != 1
        or set(bind) != {"node", "index", "weight"}
        or node.get("name") != "body"
        or mesh.get("name") != "body"
        or target_name != "smile"
        or not math.isclose(bind.get("weight", -1), 1.0, abs_tol=1e-6)
    ):
        raise ValueError("VRM happy expression mismatch")

    expected_spring_summary = {
        "springs": 6,
        "joints": 20,
        "colliders": 3,
        "colliderGroups": 3,
        "names": [item[0] for item in SPRINGS],
    }
    if summary["springBone"] != expected_spring_summary:
        raise ValueError(
            f"VRM spring bone contract mismatch: {summary['springBone']}"
        )
    spring_bone = document.get("extensions", {}).get("VRMC_springBone", {})
    nodes = document.get("nodes", [])
    colliders = spring_bone.get("colliders", [])
    collider_groups = spring_bone.get("colliderGroups", [])
    springs = spring_bone.get("springs", [])
    if spring_bone.get("specVersion") != "1.0":
        raise ValueError("VRM spring bone contract mismatch")

    spring_bone_contract = {
        "colliders": [],
        "colliderGroups": [],
        "springs": [],
    }
    try:
        if [group["name"] for group in collider_groups] != [item[0] for item in COLLIDERS]:
            raise ValueError("VRM spring bone contract mismatch")
        for index, (group_name, bone_name, offset, radius) in enumerate(COLLIDERS):
            collider = colliders[index]
            group = collider_groups[index]
            sphere = collider["shape"]["sphere"]
            if (
                set(collider["shape"]) != {"sphere"}
                or nodes[collider["node"]].get("name") != bone_name
                or len(sphere.get("offset", [])) != 3
                or not all(
                    math.isclose(observed, expected, abs_tol=1e-6)
                    for observed, expected in zip(sphere["offset"], offset)
                )
                or sphere.get("radius", 0) <= 0
                or not math.isclose(sphere["radius"], radius, abs_tol=1e-6)
                or group["name"] != group_name
                or group.get("colliders") != [index]
            ):
                raise ValueError("VRM spring bone contract mismatch")
            spring_bone_contract["colliders"].append(
                {
                    "node": nodes[collider["node"]]["name"],
                    "shape": "sphere",
                    "offset": list(sphere["offset"]),
                    "radius": sphere["radius"],
                }
            )

        group_names = [group["name"] for group in collider_groups]
        spring_bone_contract["colliderGroups"] = [
            {"name": group["name"], "colliders": list(group["colliders"])}
            for group in collider_groups
        ]
        for spring, expected in zip(springs, SPRINGS):
            name, chain, stiffness, drag_force, gravity_power, hit_radius, groups = expected
            joints = spring["joints"]
            joint_names = [nodes[joint["node"]].get("name") for joint in joints]
            assigned_groups = [
                group_names[index] for index in spring.get("colliderGroups", [])
            ]
            if (
                spring.get("name") != name
                or joint_names != list(chain)
                or assigned_groups != list(groups)
            ):
                raise ValueError("VRM spring bone contract mismatch")
            contract_joints = []
            for joint, joint_name in zip(joints, joint_names):
                for field, expected_value in (
                    ("stiffness", stiffness),
                    ("dragForce", drag_force),
                    ("gravityPower", gravity_power),
                    ("hitRadius", hit_radius),
                ):
                    observed = joint.get(field, -1)
                    if not math.isclose(observed, expected_value, abs_tol=1e-6):
                        raise ValueError(
                            f"VRM spring {name} joint {joint_name} {field} mismatch: "
                            f"{observed!r} != {expected_value!r}"
                        )
                gravity_dir = joint.get("gravityDir", [])
                if len(gravity_dir) != 3 or not all(
                    math.isclose(observed, expected, abs_tol=1e-6)
                    for observed, expected in zip(
                        gravity_dir, EXPECTED_RAW_GRAVITY_DIR
                    )
                ):
                    raise ValueError(
                        f"VRM spring {name} joint {joint_name} gravityDir mismatch"
                    )
                contract_joints.append(
                    {
                        "node": joint_name,
                        "stiffness": joint["stiffness"],
                        "dragForce": joint["dragForce"],
                        "gravityPower": joint["gravityPower"],
                        "gravityDir": list(gravity_dir),
                        "hitRadius": joint["hitRadius"],
                    }
                )
            spring_bone_contract["springs"].append(
                {
                    "name": name,
                    "joints": contract_joints,
                    "colliderGroups": assigned_groups,
                }
            )
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError("VRM spring bone contract mismatch") from error
    return summary, spring_bone_contract


def export_temp_vrm(armature, objects, temp_vrm):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    try:
        result = bpy.ops.export_scene.vrm(
            filepath=str(temp_vrm),
            check_existing=False,
            use_addon_preferences=False,
            export_only_selections=True,
            enable_advanced_preferences=False,
            armature_object_name=armature.name,
        )
        if "FINISHED" not in result:
            raise RuntimeError(f"VRM exporter returned {sorted(result)}")
        retain_happy_expression_preset(temp_vrm)
        summary, spring_bone_contract = validate_vrm_output(temp_vrm)
    except Exception as error:
        if temp_vrm.is_file():
            raise RuntimeError(
                f"{error}; retained temporary VRM for diagnosis: {temp_vrm}"
            ) from error
        raise
    return summary, spring_bone_contract


def publish_report(report_path, temp_report, report_text):
    try:
        with temp_report.open("x", encoding="utf-8") as stream:
            stream.write(report_text)
        parsed = json.loads(temp_report.read_text(encoding="utf-8"))
        if not isinstance(parsed, dict) or parsed.get("ok") is not True:
            raise ValueError("temporary report validation failed")
        os.replace(temp_report, report_path)
    except Exception as error:
        try:
            temp_report.unlink(missing_ok=True)
        except OSError as cleanup_error:
            raise RuntimeError(
                f"report publication failed for {report_path}; "
                f"also failed to clean {temp_report}: {cleanup_error}"
            ) from error
        raise RuntimeError(f"report publication failed for {report_path}") from error


def rollback_report(report_path, previous_bytes):
    if previous_bytes is None:
        report_path.unlink(missing_ok=True)
        return

    rollback_temp = unique_temp_path(report_path, "report-rollback")
    try:
        with rollback_temp.open("xb") as stream:
            stream.write(previous_bytes)
        os.replace(rollback_temp, report_path)
    finally:
        rollback_temp.unlink(missing_ok=True)


def main():
    args = parse_args()
    source = Path(bpy.data.filepath).resolve()
    output_blend = args.output_blend.resolve()
    report_path = args.report.resolve()
    temp_report = unique_temp_path(report_path, "report-temp")
    output_vrm = (
        args.output_vrm.resolve() if not args.prepare_only and args.output_vrm else None
    )
    temp_vrm = unique_temp_path(output_vrm, "vrm-temp") if output_vrm else None
    paths = [source, output_blend, report_path, temp_report]
    paths.extend(path for path in (output_vrm, temp_vrm) if path is not None)
    if len(set(paths)) != len(paths) and args.prepare_only:
        raise ValueError("source blend, output blend, and report paths must be distinct")
    if len(set(paths)) != len(paths):
        raise ValueError(
            "source blend, output blend, report, output VRM, and temporary paths must be distinct"
        )
    if not source.is_file():
        raise RuntimeError("open nanachi_relinked.blend before running this script")

    source_hash_before = sha256(source)
    armature = bpy.data.objects.get("Armature")
    if armature is None:
        raise RuntimeError("source contract failed: missing object Armature")
    objects = mesh_objects()
    validate_source(armature, objects)
    clear_animation_and_scene(armature, objects)
    apply_pre_armature_modifiers(objects)
    pose_t(armature)

    zero_shape_keys(objects)
    pre_bake_geometry = capture_states(objects, capture_evaluated_world)
    modifier_states = disable_non_armature_modifiers(objects)
    captured = capture_states(objects, capture_evaluated_local)
    write_coordinates(objects, captured)
    apply_pose_as_rest(armature)
    restore_modifiers(modifier_states)
    pose_bake_error, pose_bake_errors = compare_geometry(pre_bake_geometry, objects)
    shape_deformation = validate_shape_deformation(objects)
    removed_controls = remove_ik_controls(armature, objects)
    bounds = normalize_root(armature, objects)
    t_pose = t_pose_metrics(armature, pose_bake_error)
    applied_mesh_transforms = ensure_positive_mesh_scales(objects)
    if any(value <= 0 for value in armature.scale):
        raise RuntimeError(f"Armature must have positive scale: {list(armature.scale)}")
    extension = configure_vrm(armature) if not args.prepare_only else None

    output_blend.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    if output_vrm:
        output_vrm.parent.mkdir(parents=True, exist_ok=True)
    activate_object(armature)
    bpy.ops.wm.save_as_mainfile(filepath=str(output_blend))
    source_hash_after = sha256(source)
    if source_hash_before != source_hash_after:
        raise RuntimeError("source blend changed during conversion")
    if not args.prepare_only:
        vrm_summary, spring_bone_contract = export_temp_vrm(
            armature, objects, temp_vrm
        )
    else:
        vrm_summary = spring_bone_contract = None

    report = {
        "ok": True,
        "sourceSha256Before": source_hash_before,
        "sourceSha256After": source_hash_after,
        "bounds": bounds,
        "tPose": t_pose,
        "poseBakeErrors": pose_bake_errors,
        "shapeKeys": {obj.name: shape_key_names(obj) for obj in objects if obj.data.shape_keys},
        "shapeKeyDeformation": {"body": shape_deformation},
        "removedControls": removed_controls,
        "humanoidMap": HUMANOID_MAP,
        "appliedMeshTransforms": applied_mesh_transforms,
    }
    if extension:
        report["addonVersion"] = list(extension.addon_version)
        report["vrm"] = vrm_summary
        report["springBoneContract"] = spring_bone_contract
    report_output = json.dumps(report)
    previous_report = report_path.read_bytes() if report_path.is_file() else None
    try:
        publish_report(report_path, temp_report, json.dumps(report, indent=2) + "\n")
    except Exception as error:
        if temp_vrm and temp_vrm.is_file():
            raise RuntimeError(
                f"{error}; retained validated temporary VRM: {temp_vrm}"
            ) from error
        raise

    try:
        print(report_output, flush=True)
        if output_vrm:
            os.replace(temp_vrm, output_vrm)
    except Exception as error:
        try:
            rollback_report(report_path, previous_report)
        except Exception as rollback_error:
            raise RuntimeError(
                f"final VRM publication failed for {output_vrm}; "
                f"report rollback failed: {rollback_error}; "
                f"retained validated temporary VRM: {temp_vrm}"
            ) from error
        if output_vrm:
            raise RuntimeError(
                f"final VRM publication failed for {output_vrm}; "
                f"retained validated temporary VRM: {temp_vrm}"
            ) from error
        raise


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR build_nanachi_vrm: {error}", file=sys.stderr)
        raise
