import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector


COORDINATE_POLICY = (
    "Pose JSON [x, y, z, w] quaternions are normalized local deltas "
    "applied directly to T-pose pose bones."
)

BONE_MAP = {
    "hips": "Hips",
    "spine": "Spine",
    "chest": "Spine1",
    "neck": "Neck",
    "leftShoulder": "LeftShoulder",
    "leftUpperArm": "LeftArm",
    "leftLowerArm": "LeftForeArm",
    "leftHand": "LeftHand",
    "rightShoulder": "RightShoulder",
    "rightUpperArm": "RightArm",
    "rightLowerArm": "RightForeArm",
    "rightHand": "RightHand",
    "leftUpperLeg": "LeftUpLeg",
    "leftLowerLeg": "LeftLeg",
    "leftFoot": "LeftFoot",
    "leftToes": "LeftToeBase",
    "rightUpperLeg": "RightUpLeg",
    "rightLowerLeg": "RightLeg",
    "rightFoot": "RightFoot",
    "rightToes": "RightToeBase",
}


def script_args():
    parser = argparse.ArgumentParser(description="Bake Pose JSON to a T-pose rotational BVH with Blender.")
    parser.add_argument("--reference-bvh", required=True)
    parser.add_argument("--pose-json", required=True)
    parser.add_argument("--output-bvh", required=True)
    parser.add_argument("--report-json", required=True)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None
    return parser.parse_args(argv)


def reset_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def import_bvh(path, axis_forward="-Z", axis_up="Y"):
    reset_scene()
    result = bpy.ops.import_anim.bvh(
        filepath=str(path),
        target="ARMATURE",
        global_scale=0.01,
        frame_start=1,
        use_fps_scale=False,
        update_scene_fps=False,
        update_scene_duration=True,
        rotate_mode="NATIVE",
        axis_forward=axis_forward,
        axis_up=axis_up,
    )
    if "FINISHED" not in result:
        raise ValueError(f"Blender could not import BVH: {path}")
    armatures = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    if len(armatures) != 1:
        raise ValueError(f"expected one BVH armature, got {len(armatures)}")
    return armatures[0]


def action_frame_count(armature):
    action = armature.animation_data.action if armature.animation_data else None
    if not action:
        return 0
    start, end = action.frame_range
    return int(round(end - start)) + 1


def armature_has_non_zero_rotation(armature, frame_count):
    frames = sorted({1, max(1, (frame_count + 1) // 2), frame_count})
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        if any(bone.matrix_basis.to_quaternion().angle > 1e-6 for bone in armature.pose.bones):
            return True
    return False


def finite_number(value, label):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    return value


def finite_positive_integer(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite positive integer")
    value = float(value)
    if not math.isfinite(value) or value <= 0 or not value.is_integer():
        raise ValueError(f"{label} must be a finite positive integer")
    return int(value)


def normalized_quaternion(value, label, previous=None):
    if not isinstance(value, list) or len(value) != 4:
        raise ValueError(f"{label} must be [x, y, z, w]")
    x, y, z, w = [finite_number(item, label) for item in value]
    quat = Quaternion((w, x, y, z))
    if quat.magnitude <= 1e-8:
        raise ValueError(f"{label} has zero length")
    quat.normalize()
    if previous is not None and previous.dot(quat) < 0:
        quat.negate()
    return quat


def frame_for_time(time_ms, fps):
    return round(finite_number(time_ms, "time_ms") * fps / 1000) + 1


def reset_pose(armature):
    for bone in armature.pose.bones:
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = Quaternion()
        bone.location = Vector((0, 0, 0))
        bone.scale = Vector((1, 1, 1))


def apply_pose_json(armature, pose):
    fps = finite_number(pose.get("fps"), "fps")
    if fps <= 0:
        raise ValueError("fps must be greater than zero")
    bones = pose.get("bones")
    if not isinstance(bones, dict) or not bones:
        raise ValueError("Pose JSON has no bones")
    if armature.pose.bones.get("Hips") is None:
        raise ValueError("reference BVH has no Hips bone")

    if armature.animation_data:
        armature.animation_data_clear()
    reset_pose(armature)
    action = bpy.data.actions.new("PoseJsonAction")
    armature.animation_data_create()
    armature.animation_data.action = action
    mapped = []
    skipped = []
    max_frame = 1

    for source_name, target_name in BONE_MAP.items():
        keys = bones.get(source_name)
        target = armature.pose.bones.get(target_name)
        if not isinstance(keys, list) or not keys:
            skipped.append(f"{source_name}: no source track")
            continue
        for index, key in enumerate(keys):
            if not isinstance(key, dict):
                raise ValueError(f"{source_name}[{index}] must be an object")
        if target is None:
            skipped.append(f"{source_name}: reference bone {target_name} is missing")
            continue
        previous = None
        for index, key in enumerate(sorted(keys, key=lambda item: item.get("time_ms", item.get("timeMs", 0)))):
            frame = frame_for_time(key.get("time_ms", key.get("timeMs", 0)), fps)
            quat = normalized_quaternion(key.get("rot", key.get("rotation")), f"{source_name}[{index}]", previous)
            target.rotation_mode = "QUATERNION"
            # Pose JSON 已是 T-pose 骨骼的 local delta，直接套用可避免重複轉換座標。
            target.rotation_quaternion = quat
            target.keyframe_insert("rotation_quaternion", frame=frame, group=target_name)
            previous = quat.copy()
            max_frame = max(max_frame, frame)
        mapped.append(target_name)

    hips = armature.pose.bones["Hips"]
    for index, key in enumerate(pose.get("hips_position") or []):
        if not isinstance(key, dict):
            raise ValueError(f"hips_position[{index}] must be an object")
        value = key.get("pos", key.get("position"))
        if not isinstance(value, list) or len(value) != 3:
            raise ValueError(f"hips_position[{index}] must have three values")
        frame = frame_for_time(key.get("time_ms", key.get("timeMs", 0)), fps)
        hips.location = Vector([finite_number(item, f"hips_position[{index}]") for item in value])
        hips.keyframe_insert("location", frame=frame, group="Hips")
        max_frame = max(max_frame, frame)

    if not mapped:
        raise ValueError("Pose JSON has no mapped bone tracks")
    frame_count_value = pose.get("frame_count", pose.get("frameCount", max_frame))
    frame_count = finite_positive_integer(frame_count_value, "frame_count")
    if frame_count < max_frame:
        frame_count = max_frame
    bpy.context.scene.render.fps = int(round(fps))
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = frame_count
    return mapped, frame_count, skipped


def select_armature(armature):
    bpy.ops.object.select_all(action="DESELECT")
    armature.select_set(True)
    bpy.context.view_layer.objects.active = armature


def bvh_channel_transform(bone):
    rest_inverse = bone.bone.matrix_local.inverted()
    if bone.parent:
        transform = (
            bone.parent.bone.matrix_local
            @ bone.parent.matrix.inverted()
            @ bone.matrix
            @ rest_inverse
        )
    else:
        transform = bone.matrix @ rest_inverse
    head = bone.bone.head_local
    return Matrix.Translation(-head) @ transform @ Matrix.Translation(head)


def capture_pose(armature, frames, bone_names):
    captured = {}
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        hips = armature.pose.bones["Hips"]
        captured[frame] = {
            "rotations": {
                name: tuple(bvh_channel_transform(armature.pose.bones[name]).to_quaternion())
                for name in bone_names
            },
            "hips": tuple(bvh_channel_transform(hips).to_translation() + hips.bone.head),
        }
    return captured


def export_bvh(armature, path, frame_count):
    path.parent.mkdir(parents=True, exist_ok=True)
    select_armature(armature)
    result = bpy.ops.export_anim.bvh(
        filepath=str(path),
        global_scale=100.0,
        frame_start=1,
        frame_end=frame_count,
        rotate_mode="NATIVE",
        root_transform_only=True,
    )
    if "FINISHED" not in result or not path.is_file():
        raise ValueError(f"Blender could not export BVH: {path}")


def angular_error_degrees(expected, actual):
    a = Quaternion(expected)
    b = Quaternion(actual)
    a.normalize()
    b.normalize()
    dot = max(-1.0, min(1.0, abs(a.dot(b))))
    if dot >= 1.0 - 1e-7:
        return 0.0
    return math.degrees(2.0 * math.acos(dot))


def vector_error(expected, actual):
    return (Vector(expected) - Vector(actual)).length


def bvh_structure(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    channel_counts = [int(line.strip().split()[1]) for line in lines if line.strip().startswith("CHANNELS ")]
    frame_line = next((line for line in lines if line.strip().startswith("Frames:")), "")
    if not channel_counts or not frame_line:
        raise ValueError("exported BVH is missing channels or frame count")
    if channel_counts[0] != 6 or any(count != 3 for count in channel_counts[1:]):
        raise ValueError("exported BVH must have 6 root channels and 3 channels per child")
    return {
        "frames": int(frame_line.split(":", 1)[1].strip()),
        "rootChannelLines": sum(count == 6 for count in channel_counts),
        "childChannelsAreRotationsOnly": all(count == 3 for count in channel_counts[1:]),
    }


def validate_round_trip(path, expected, sample_frames, mapped):
    armature = import_bvh(path, axis_forward="Y", axis_up="Z")
    errors = []
    root_errors = []
    has_non_zero = False
    for frame in sample_frames:
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        for name in mapped:
            actual = tuple(bvh_channel_transform(armature.pose.bones[name]).to_quaternion())
            error = angular_error_degrees(expected[frame]["rotations"][name], actual)
            errors.append(error)
            has_non_zero = has_non_zero or Quaternion(actual).angle > 1e-6
        hips = armature.pose.bones["Hips"]
        actual_hips = bvh_channel_transform(hips).to_translation() + hips.bone.head
        root_errors.append(vector_error(expected[frame]["hips"], actual_hips))
    return {
        "maxAngularErrorDegrees": max(errors, default=0),
        "maxRootError": max(root_errors, default=0),
        "hasNonZeroRotation": has_non_zero,
        "reimportedFrames": action_frame_count(armature),
    }


def main():
    args = script_args()
    reference = Path(args.reference_bvh).resolve()
    pose_path = Path(args.pose_json).resolve()
    output = Path(args.output_bvh).resolve()
    report_path = Path(args.report_json).resolve()
    for path in (reference, pose_path):
        if not path.is_file():
            raise ValueError(f"input not found: {path}")
    pose = json.loads(pose_path.read_text(encoding="utf-8"))

    armature = import_bvh(reference)
    reference_frames = action_frame_count(armature)
    reference_has_rotation = armature_has_non_zero_rotation(armature, reference_frames)
    mapped, frame_count, skipped = apply_pose_json(armature, pose)
    sample_frames = sorted({1, max(1, (frame_count + 1) // 2), frame_count})
    expected = capture_pose(armature, sample_frames, mapped)
    export_bvh(armature, output, frame_count)

    structure = bvh_structure(output)
    round_trip = validate_round_trip(output, expected, sample_frames, mapped)
    report = {
        "ok": (
            reference_frames > 0
            and reference_has_rotation
            and structure["frames"] == frame_count
            and round_trip["reimportedFrames"] == frame_count
            and structure["rootChannelLines"] == 1
            and structure["childChannelsAreRotationsOnly"]
            and round_trip["hasNonZeroRotation"]
            and round_trip["maxAngularErrorDegrees"] <= 0.5
            and round_trip["maxRootError"] <= 0.001
        ),
        "coordinatePolicy": COORDINATE_POLICY,
        "referenceFrames": reference_frames,
        "referenceHasNonZeroRotation": reference_has_rotation,
        "exportedFrames": structure.pop("frames"),
        "mappedBones": len(mapped),
        "mappedBoneNames": mapped,
        "skippedBoneTracks": skipped,
        "sampleFrames": sample_frames,
        **structure,
        **round_trip,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    print(json.dumps(report, ensure_ascii=False))
    if not report["ok"]:
        raise ValueError("BVH round-trip validation failed")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
