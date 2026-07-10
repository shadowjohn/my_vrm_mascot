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
