# UniVRM Rotational BVH PoC Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce and validate a T-pose rotational BVH from Pose Library item `#191` by using Blender's native BVH importer/exporter, with the official UniVRM BVH as the control.

**Architecture:** Keep `scripts/gvhmr_pt_to_bvh.py` unchanged. Add one Blender-side converter that imports the official reference hierarchy, applies Pose JSON local quaternions and hips translation, exports rotational BVH, re-imports it, and writes a compact round-trip report. A single Python test launches Blender against synthetic inputs; the real `#191` run remains a local integration check.

**Tech Stack:** Python 3, Blender 4.5.5 LTS Python API, Blender native BVH importer/exporter, existing Pose JSON v1.

---

### Task 1: Rotational BVH Converter With Blender Round-Trip Check

**Files:**
- Create: `scratch/test_pose_json_to_rotational_bvh.py`
- Create: `scripts/pose_json_to_rotational_bvh_blender.py`

- [ ] **Step 1: Write the failing Blender integration test**

Create `scratch/test_pose_json_to_rotational_bvh.py`:

```python
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "scripts" / "pose_json_to_rotational_bvh_blender.py"
BLENDER_EXE = Path(os.environ.get(
    "BLENDER_EXE",
    r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
))

REFERENCE_BVH = """HIERARCHY
ROOT Hips
{
  OFFSET 0.000000 0.000000 0.000000
  CHANNELS 6 Xposition Yposition Zposition Zrotation Xrotation Yrotation
  JOINT Spine
  {
    OFFSET 0.000000 10.000000 0.000000
    CHANNELS 3 Zrotation Xrotation Yrotation
    End Site
    {
      OFFSET 0.000000 10.000000 0.000000
    }
  }
}
MOTION
Frames: 2
Frame Time: 0.03333333
0 0 0 0 0 0 0 0 0
0 0 0 0 0 0 10 0 0
"""


def quat_z(degrees):
    radians = math.radians(degrees) / 2
    return [0, 0, math.sin(radians), math.cos(radians)]


def main():
    assert BLENDER_EXE.is_file(), f"Blender not found: {BLENDER_EXE}"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        reference = tmp / "reference.bvh"
        pose_json = tmp / "pose.json"
        output = tmp / "output.bvh"
        report = tmp / "report.json"
        reference.write_text(REFERENCE_BVH, encoding="utf-8", newline="\n")
        pose_json.write_text(json.dumps({
            "version": 1,
            "fps": 30,
            "frame_count": 3,
            "duration_ms": 67,
            "bones": {
                "hips": [
                    {"time_ms": 0, "rot": quat_z(0)},
                    {"time_ms": 33, "rot": quat_z(5)},
                    {"time_ms": 67, "rot": quat_z(10)},
                ],
                "spine": [
                    {"time_ms": 0, "rot": quat_z(0)},
                    {"time_ms": 33, "rot": quat_z(10)},
                    {"time_ms": 67, "rot": quat_z(20)},
                ],
            },
            "hips_position": [
                {"time_ms": 0, "pos": [0, 0, 0]},
                {"time_ms": 33, "pos": [0.01, 0, 0]},
                {"time_ms": 67, "pos": [0.02, 0, 0]},
            ],
        }), encoding="utf-8")

        result = subprocess.run([
            str(BLENDER_EXE),
            "--background",
            "--python", str(SCRIPT_PATH),
            "--",
            "--reference-bvh", str(reference),
            "--pose-json", str(pose_json),
            "--output-bvh", str(output),
            "--report-json", str(report),
        ], cwd=REPO_ROOT, capture_output=True, text=True, timeout=120)

        assert result.returncode == 0, result.stdout + result.stderr
        assert output.is_file()
        payload = json.loads(report.read_text(encoding="utf-8"))
        assert payload["ok"] is True
        assert payload["referenceFrames"] == 2
        assert payload["referenceHasNonZeroRotation"] is True
        assert payload["exportedFrames"] == 3
        assert payload["mappedBones"] == 2
        assert payload["rootChannelLines"] == 1
        assert payload["childChannelsAreRotationsOnly"] is True
        assert payload["hasNonZeroRotation"] is True
        assert payload["maxAngularErrorDegrees"] <= 0.5
        assert payload["maxRootError"] <= 0.001
        assert "Frames: 3" in output.read_text(encoding="utf-8")
    print("PASS test_pose_json_to_rotational_bvh")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run the test and verify RED**

Run:

```powershell
python scratch/test_pose_json_to_rotational_bvh.py
```

Expected: FAIL because `scripts/pose_json_to_rotational_bvh_blender.py` does not exist and no report is produced.

- [ ] **Step 3: Implement the minimal Blender converter**

Create `scripts/pose_json_to_rotational_bvh_blender.py`:

```python
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector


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


def import_bvh(path):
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
        axis_forward="-Z",
        axis_up="Y",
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


def normalized_quaternion(value, label, previous=None):
    if not isinstance(value, list) or len(value) != 4:
        raise ValueError(f"{label} must be [x, y, z, w]")
    x, y, z, w = [finite_number(item, label) for item in value]
    quat = Quaternion((w, x, y, z))
    if quat.length <= 1e-8:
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
        if target is None:
            skipped.append(f"{source_name}: reference bone {target_name} is missing")
            continue
        previous = None
        for index, key in enumerate(sorted(keys, key=lambda item: item.get("time_ms", item.get("timeMs", 0)))):
            frame = frame_for_time(key.get("time_ms", key.get("timeMs", 0)), fps)
            quat = normalized_quaternion(key.get("rot", key.get("rotation")), f"{source_name}[{index}]", previous)
            target.rotation_mode = "QUATERNION"
            target.rotation_quaternion = quat
            target.keyframe_insert("rotation_quaternion", frame=frame, group=target_name)
            previous = quat.copy()
            max_frame = max(max_frame, frame)
        mapped.append(target_name)

    hips = armature.pose.bones["Hips"]
    for index, key in enumerate(pose.get("hips_position") or []):
        value = key.get("pos", key.get("position"))
        if not isinstance(value, list) or len(value) != 3:
            raise ValueError(f"hips_position[{index}] must have three values")
        frame = frame_for_time(key.get("time_ms", key.get("timeMs", 0)), fps)
        hips.location = Vector([finite_number(item, f"hips_position[{index}]") for item in value])
        hips.keyframe_insert("location", frame=frame, group="Hips")
        max_frame = max(max_frame, frame)

    if not mapped:
        raise ValueError("Pose JSON has no mapped bone tracks")
    frame_count = int(pose.get("frame_count") or pose.get("frameCount") or max_frame)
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


def capture_pose(armature, frames, bone_names):
    captured = {}
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        captured[frame] = {
            "rotations": {
                name: tuple(armature.pose.bones[name].matrix_basis.to_quaternion())
                for name in bone_names
            },
            "hips": tuple(armature.pose.bones["Hips"].location),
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
        root_transform_only=False,
    )
    if "FINISHED" not in result or not path.is_file():
        raise ValueError(f"Blender could not export BVH: {path}")


def angular_error_degrees(expected, actual):
    a = Quaternion(expected)
    b = Quaternion(actual)
    return math.degrees(a.rotation_difference(b).angle)


def vector_error(expected, actual):
    return (Vector(expected) - Vector(actual)).length


def bvh_structure(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    channel_counts = [int(line.strip().split()[1]) for line in lines if line.strip().startswith("CHANNELS ")]
    frame_line = next((line for line in lines if line.strip().startswith("Frames:")), "")
    if not channel_counts or not frame_line:
        raise ValueError("exported BVH is missing channels or frame count")
    return {
        "frames": int(frame_line.split(":", 1)[1].strip()),
        "rootChannelLines": sum(count == 6 for count in channel_counts),
        "childChannelsAreRotationsOnly": all(count == 3 for count in channel_counts[1:]),
    }


def validate_round_trip(path, expected, sample_frames, mapped):
    armature = import_bvh(path)
    errors = []
    root_errors = []
    has_non_zero = False
    for frame in sample_frames:
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        for name in mapped:
            actual = tuple(armature.pose.bones[name].matrix_basis.to_quaternion())
            error = angular_error_degrees(expected[frame]["rotations"][name], actual)
            errors.append(error)
            has_non_zero = has_non_zero or Quaternion(actual).angle > 1e-6
        root_errors.append(vector_error(expected[frame]["hips"], tuple(armature.pose.bones["Hips"].location)))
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
```

- [ ] **Step 4: Run the test and verify GREEN**

Run:

```powershell
python scratch/test_pose_json_to_rotational_bvh.py
```

Expected:

```text
PASS test_pose_json_to_rotational_bvh
```

- [ ] **Step 5: Run syntax and regression checks**

Run:

```powershell
python -m py_compile scripts/pose_json_to_rotational_bvh_blender.py scratch/test_pose_json_to_rotational_bvh.py
python scratch/test_gvhmr_pt_to_bvh.py
git diff --check
```

Expected: both Python commands exit `0`, the positional BVH regression prints `PASS test_gvhmr_pt_to_bvh`, and `git diff --check` prints nothing.

- [ ] **Step 6: Commit the converter and test**

```powershell
git add -- scripts/pose_json_to_rotational_bvh_blender.py scratch/test_pose_json_to_rotational_bvh.py
git commit -m "feat: add Blender rotational BVH proof"
```

### Task 2: Run The Official Control And Item #191 Experiment

**Files:**
- Local input: `local_assets/univrm_poc/univrm_reference.bvh`
- Local output: `local_assets/univrm_poc/pose_191_rotational.bvh`
- Local report: `local_assets/univrm_poc/pose_191_report.json`

- [ ] **Step 1: Download the official UniVRM BVH with bounded retry**

Run:

```powershell
$target = 'local_assets\univrm_poc\univrm_reference.bvh'
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
$url = 'https://raw.githubusercontent.com/vrm-c/UniVRM/master/Packages/VRM10/Samples~/VRM10Viewer/Motions/vrm10viewer_test_motion.txt'
for ($attempt = 1; $attempt -le 3; $attempt++) {
    try {
        Invoke-WebRequest -UseBasicParsing -TimeoutSec 60 -Uri $url -OutFile $target
        break
    } catch {
        if ($attempt -eq 3) { throw }
        Start-Sleep -Seconds 2
    }
}
```

Expected: `local_assets/univrm_poc/univrm_reference.bvh` exists and is approximately 3.4 MB.

- [ ] **Step 2: Run the real `#191` conversion**

Run:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' `
  --background `
  --python scripts\pose_json_to_rotational_bvh_blender.py `
  -- `
  --reference-bvh local_assets\univrm_poc\univrm_reference.bvh `
  --pose-json local_assets\pose_db\corrected\20260629_015250_be281857_pose_191_corrected_pose.json `
  --output-bvh local_assets\univrm_poc\pose_191_rotational.bvh `
  --report-json local_assets\univrm_poc\pose_191_report.json
```

Expected: Blender exits `0` and prints a JSON report with `"ok": true`.

- [ ] **Step 3: Verify the real integration report**

Run:

```powershell
python -c "import json; p=json.load(open(r'local_assets\univrm_poc\pose_191_report.json',encoding='utf-8')); assert p['ok']; assert p['referenceFrames']==4007; assert p['referenceHasNonZeroRotation']; assert p['exportedFrames']==732; assert p['mappedBones']==20; assert p['rootChannelLines']==1; assert p['childChannelsAreRotationsOnly']; assert p['hasNonZeroRotation']; assert p['maxAngularErrorDegrees']<=0.5; assert p['maxRootError']<=0.001; print(p)"
```

Expected: the report dictionary is printed with no assertion failure.

- [ ] **Step 4: Confirm local artifacts remain ignored**

Run:

```powershell
git check-ignore -v local_assets/univrm_poc/univrm_reference.bvh local_assets/univrm_poc/pose_191_rotational.bvh local_assets/univrm_poc/pose_191_report.json
git status --short
```

Expected: all three files resolve to the existing `local_assets/` ignore rule; Git status does not list them.

### Task 3: Record The PoC Result And Deferred Work

**Files:**
- Modify: `history.md`

- [ ] **Step 1: Add the verified result to `history.md`**

Insert this section at the top of `history.md` after the report passes:

```markdown
## 2026-07-11

- 完成 UniVRM 前置 rotational BVH PoC：以 UniVRM 官方 4007-frame T-Pose BVH 作控制組，透過 Blender 4.5 原生 importer/exporter 將 Pose Library `#191` 的 20 組骨頭 quaternion 與 hips translation 輸出為 732-frame rotational BVH。
- Blender 重新匯入驗證通過：Root 維持 6 channels、子骨維持 3 rotation channels，抽樣影格最大骨頭角度誤差不超過 0.5 度、Hips 位移誤差不超過 0.001 Blender units。
- 延後項目：純 Python rotational BVH writer 以本次 Blender 輸出作 golden reference；Unity 2022.3 / UniVRM Converter、Importer、Viewer；以及 `manualCorrections`、`boneOffsets`、手勢的 VRMA bake。
```

- [ ] **Step 2: Run the full phase verification**

Run fresh:

```powershell
python scratch/test_pose_json_to_rotational_bvh.py
python scratch/test_gvhmr_pt_to_bvh.py
python -m py_compile scripts/pose_json_to_rotational_bvh_blender.py scratch/test_pose_json_to_rotational_bvh.py
git diff --check
git status --short
```

Expected: both tests pass, compilation exits `0`, `git diff --check` is silent, and Git status lists only the intended tracked changes plus the existing `db.sqlite-shm` and `db.sqlite-wal` files.

- [ ] **Step 3: Commit the verified history update**

```powershell
git add -- history.md
git commit -m "docs: record rotational BVH proof"
```

- [ ] **Step 4: Verify final repository state**

Run:

```powershell
git log -3 --oneline --decorate
git status --short --branch
```

Expected: the converter/test commit and history commit are at HEAD; only `db.sqlite-shm` and `db.sqlite-wal` remain untracked.
