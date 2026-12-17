import copy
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
  JOINT LeftArm
  {
    OFFSET 10.000000 0.000000 0.000000
    CHANNELS 3 Zrotation Xrotation Yrotation
    JOINT LeftForeArm
    {
      OFFSET 10.000000 0.000000 0.000000
      CHANNELS 3 Zrotation Xrotation Yrotation
      End Site
      {
        OFFSET 5.000000 0.000000 0.000000
      }
    }
  }
  JOINT RightArm
  {
    OFFSET -10.000000 0.000000 0.000000
    CHANNELS 3 Zrotation Xrotation Yrotation
    End Site
    {
      OFFSET -10.000000 0.000000 0.000000
    }
  }
}
MOTION
Frames: 2
Frame Time: 0.03333333
0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
0 0 0 0 0 0 10 0 0 0 0 0 0 0 0 0 0 0
"""

COORDINATE_POLICY = (
    "Pose JSON [x, y, z, w] quaternions are normalized local deltas "
    "applied directly to T-pose pose bones."
)


def pose_payload():
    # Precomputed intrinsic local XYZ deltas: Hips (11,-23,37), Spine (-17,29,-41).
    return {
        "version": 1,
        "fps": 30,
        "frame_count": 3,
        "duration_ms": 67,
        "bones": {
            "hips": [
                {"time_ms": 0, "rot": [0, 0, 0, 1]},
                {"time_ms": 33, "rot": [
                    0.026098962873220444,
                    -0.21799667179584503,
                    0.2913820743560791,
                    0.9310707449913025,
                ]},
                {"time_ms": 67, "rot": [
                    -0.10204622149467468,
                    0.14265747368335724,
                    -0.27279120683670044,
                    0.9459494352340698,
                ]},
            ],
            "spine": [
                {"time_ms": 0, "rot": [0, 0, 0, 1]},
                {"time_ms": 33, "rot": [
                    -0.22076080739498138,
                    0.18183280527591705,
                    -0.36999309062957764,
                    0.8839154839515686,
                ]},
                {"time_ms": 67, "rot": [
                    0.13742361962795258,
                    -0.18071679770946503,
                    0.3675350844860077,
                    0.9018725752830505,
                ]},
            ],
            "leftUpperArm": [
                {"time_ms": 0, "rot": [0, 0, 0, 1]},
                {"time_ms": 33, "rot": [0.18, -0.31, 0.42, 0.83]},
                {"time_ms": 67, "rot": [-0.23, 0.37, -0.16, 0.88]},
            ],
            "leftLowerArm": [
                {"time_ms": 0, "rot": [0, 0, 0, 1]},
                {"time_ms": 33, "rot": [-0.27, 0.14, 0.33, 0.89]},
                {"time_ms": 67, "rot": [0.31, -0.19, 0.28, 0.88]},
            ],
        },
        "hips_position": [
            {"time_ms": 0, "pos": [0, 0, 0]},
            {"time_ms": 33, "pos": [0.012, -0.023, 0.034]},
            {"time_ms": 67, "pos": [-0.021, 0.032, -0.043]},
        ],
    }


def run_converter(tmp, reference, pose, case_name):
    pose_json = tmp / f"{case_name}.json"
    output = tmp / f"{case_name}.bvh"
    report = tmp / f"{case_name}-report.json"
    pose_json.write_text(json.dumps(pose), encoding="utf-8")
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
    return result, output, report


def assert_sign_invariant_angular_error():
    expression = (
        "import sys; "
        f"sys.path.insert(0, {str(SCRIPT_PATH.parent)!r}); "
        "from pose_json_to_rotational_bvh_blender import angular_error_degrees; "
        "from mathutils import Quaternion; "
        "value = angular_error_degrees(Quaternion((0.1, 0.2, 0.3, 0.9)), "
        "Quaternion((-0.1, -0.2, -0.3, -0.9))); "
        "print('ANGULAR_ERROR_Q_NEG_Q=' + str(value))"
    )
    result = subprocess.run([
        str(BLENDER_EXE),
        "--background",
        "--python-expr", expression,
    ], capture_output=True, text=True, timeout=120)
    output = result.stdout + result.stderr
    marker = "ANGULAR_ERROR_Q_NEG_Q="
    assert marker in output, output
    value = float(output.split(marker, 1)[1].splitlines()[0])
    assert value < 1e-6, value


def assert_known_bvh_frame(output):
    lines = [line.strip() for line in output.read_text(encoding="utf-8").splitlines() if line.strip()]
    channel_lines = [line for line in lines if line.startswith("CHANNELS ")]
    assert channel_lines == [
        "CHANNELS 6 Xposition Yposition Zposition Xrotation Yrotation Zrotation",
        "CHANNELS 3 Xrotation Yrotation Zrotation",
        "CHANNELS 3 Xrotation Yrotation Zrotation",
        "CHANNELS 3 Xrotation Yrotation Zrotation",
        "CHANNELS 3 Xrotation Yrotation Zrotation",
    ], channel_lines
    motion_index = lines.index("MOTION")
    second_frame = [float(value) for value in lines[motion_index + 4].split()]
    # Blender-independent oracle: q_bvh=(x,-z,y,w), then intrinsic XYZ decomposition.
    expected_prefix = [
        1.2, -3.4, -2.3,
        -5.406379, -33.640051, -27.990645,
        -39.852429, 35.015791, 36.296038,
    ]
    assert len(second_frame) == 18, second_frame
    for index, (actual, wanted) in enumerate(zip(second_frame, expected_prefix)):
        assert math.isclose(actual, wanted, abs_tol=0.0001), (second_frame, index, actual, wanted)
    expected_arm_channels = [
        -56.017031, -36.104049, -44.142205,
        30.127124, -31.007379, 42.291804,
    ]
    for index, (actual, wanted) in enumerate(zip(second_frame[9:15], expected_arm_channels), 9):
        assert math.isclose(actual, wanted, abs_tol=0.0001), (second_frame, index, actual, wanted)
    assert all(abs(value) < 0.0001 for value in second_frame[15:]), second_frame


def main():
    assert BLENDER_EXE.is_file(), f"Blender not found: {BLENDER_EXE}"
    assert_sign_invariant_angular_error()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        reference = tmp / "reference.bvh"
        reference.write_text(REFERENCE_BVH, encoding="utf-8", newline="\n")
        pose = pose_payload()
        result, output, report = run_converter(tmp, reference, pose, "valid")

        assert result.returncode == 0, result.stdout + result.stderr
        assert output.is_file()
        assert_known_bvh_frame(output)
        payload = json.loads(report.read_text(encoding="utf-8"))
        assert payload["ok"] is True
        assert payload["referenceFrames"] == 2
        assert payload["referenceHasNonZeroRotation"] is True
        assert payload["exportedFrames"] == 3
        assert payload["mappedBones"] == 4
        assert payload["rootChannelLines"] == 1
        assert payload["childChannelsAreRotationsOnly"] is True
        assert payload["hasNonZeroRotation"] is True
        assert payload["maxAngularErrorDegrees"] <= 0.5
        assert payload["maxRootError"] <= 0.001
        assert "Frames: 3" in output.read_text(encoding="utf-8")

        for case_name, frame_count in (
            ("zero", 0),
            ("fractional", 1.5),
            ("nonfinite", math.nan),
            ("boolean", True),
            ("string", "3"),
        ):
            invalid_pose = copy.deepcopy(pose)
            invalid_pose["frame_count"] = frame_count
            invalid, _, _ = run_converter(tmp, reference, invalid_pose, f"frame-count-{case_name}")
            message = invalid.stdout + invalid.stderr
            assert invalid.returncode != 0, f"invalid frame_count accepted: {frame_count}"
            assert "frame_count must be a finite positive integer" in message, message

        malformed_pose = copy.deepcopy(pose)
        malformed_pose["bones"]["spine"][1] = 7
        malformed, _, _ = run_converter(tmp, reference, malformed_pose, "malformed-key")
        message = malformed.stdout + malformed.stderr
        assert malformed.returncode != 0, "malformed spine key accepted"
        assert "spine[1] must be an object" in message, message

        missing_target_pose = copy.deepcopy(pose)
        missing_target_pose["bones"]["chest"] = [7]
        malformed, _, _ = run_converter(tmp, reference, missing_target_pose, "malformed-missing-target-key")
        message = malformed.stdout + malformed.stderr
        assert malformed.returncode != 0, "malformed chest key accepted"
        assert "chest[0] must be an object" in message, message

        malformed_pose = copy.deepcopy(pose)
        malformed_pose["hips_position"][1] = 7
        malformed, _, _ = run_converter(tmp, reference, malformed_pose, "malformed-hips-position-key")
        message = malformed.stdout + malformed.stderr
        assert malformed.returncode != 0, "malformed hips_position key accepted"
        assert "hips_position[1] must be an object" in message, message
        assert payload["coordinatePolicy"] == COORDINATE_POLICY
    print("PASS test_pose_json_to_rotational_bvh")


if __name__ == "__main__":
    main()
