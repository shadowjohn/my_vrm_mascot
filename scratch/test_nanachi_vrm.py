import argparse
import json
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.inspect_vrm import inspect_vrm


JSON_CHUNK = 0x4E4F534A
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe")
SOURCE = ROOT / "local_assets" / "characters" / "nanachi-source" / "nanachi_relinked.blend"
BUILDER = ROOT / "scripts" / "build_nanachi_vrm.py"


def write_glb(path, document, chunk_type=JSON_CHUNK):
    payload = json.dumps(document, separators=(",", ":")).encode("utf-8")
    payload += b" " * (-len(payload) % 4)
    chunk = struct.pack("<II", len(payload), chunk_type) + payload
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(chunk)) + chunk)


def vrm1_fixture():
    return {
        "asset": {"version": "2.0"},
        "nodes": [{"name": "hips"}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
        "materials": [{}],
        "textures": [{"source": 0}],
        "images": [{"uri": "body.png"}],
        "accessors": [{"min": [-0.2, 0.0, -0.1], "max": [0.2, 1.2, 0.1]}],
        "extensions": {
            "VRMC_vrm": {
                "specVersion": "1.0",
                "humanoid": {"humanBones": {"hips": {"node": 0}}},
                "expressions": {
                    "preset": {"happy": {"morphTargetBinds": [{}]}}
                },
            },
            "VRMC_springBone": {
                "specVersion": "1.0",
                "colliders": [{"node": 0}],
                "colliderGroups": [{"name": "Body", "colliders": [0]}],
                "springs": [
                    {
                        "name": "Tail",
                        "joints": [{"node": 0}],
                        "colliderGroups": [0],
                    }
                ],
            },
        },
    }


def vrm0_fixture():
    return {
        "asset": {"version": "2.0"},
        "nodes": [{"name": "hips"}],
        "meshes": [],
        "extensions": {
            "VRM": {
                "specVersion": "0.0",
                "humanoid": {"humanBones": [{"bone": "hips", "node": 0}]},
                "blendShapeMaster": {
                    "blendShapeGroups": [
                        {"name": "Joy", "presetName": "JOY", "binds": []}
                    ]
                },
                "secondaryAnimation": {
                    "boneGroups": [{"comment": "Tail", "bones": [0]}],
                    "colliderGroups": [{"node": 0, "colliders": [{}]}],
                },
            }
        },
    }


def assert_raises_value_error(path, message):
    try:
        inspect_vrm(path)
    except ValueError as error:
        assert message in str(error), error
    else:
        raise AssertionError(f"Expected ValueError containing {message!r}")


def run_missing_image_contract_probe():
    probe = f"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, {str(ROOT)!r})
from scripts.build_nanachi_vrm import mesh_objects, validate_source

source = Path(bpy.data.filepath)
armature = bpy.data.objects["Armature"]
bpy.data.images.remove(bpy.data.images["eye"])
try:
    validate_source(source, armature, mesh_objects())
except ValueError as error:
    assert "missing required images: ['eye']" in str(error), error
else:
    raise AssertionError("validate_source accepted a source missing the eye image")
print("PASS missing_image_contract")
"""
    result = subprocess.run(
        [
            str(BLENDER),
            "--background",
            str(SOURCE),
            "--python-expr",
            f"exec({probe!r})",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert "PASS missing_image_contract" in result.stdout, result.stdout + result.stderr


def run_integration():
    output_dir = SOURCE.parent
    output_blend = output_dir / "nanachi_vrm_source.blend"
    report = output_dir / "conversion_report.json"
    output_blend.unlink(missing_ok=True)
    report.unlink(missing_ok=True)
    result = subprocess.run(
        [
            str(BLENDER),
            "--background",
            str(SOURCE),
            "--python",
            str(BUILDER),
            "--",
            "--prepare-only",
            "--output-blend",
            str(output_blend),
            "--report",
            str(report),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert report.is_file(), result.stdout + result.stderr
    payload = json.loads(report.read_text(encoding="utf-8"))
    assert payload["ok"] is True
    assert 1.15 <= payload["bounds"]["height"] <= 1.25
    assert abs(payload["bounds"]["min"][2]) <= 0.01
    assert payload["tPose"]["maxArmHorizontalErrorDegrees"] <= 5
    assert payload["tPose"]["maxElbowBendDegrees"] <= 5
    assert payload["tPose"]["maxLegVerticalErrorDegrees"] <= 8
    assert payload["tPose"]["maxPoseBakeError"] <= 0.0001
    assert payload["shapeKeys"]["body"] == ["Basis", "smile", "Key 2"]
    assert payload["sourceSha256Before"] == payload["sourceSha256After"]
    assert output_blend.is_file()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--integration", action="store_true")
    args = parser.parse_args()

    with TemporaryDirectory() as directory:
        directory = Path(directory)
        vrm1_path = directory / "one.vrm"
        vrm0_path = directory / "zero.vrm"
        write_glb(vrm1_path, vrm1_fixture())
        write_glb(vrm0_path, vrm0_fixture())

        one = inspect_vrm(vrm1_path)
        assert one["vrmVersion"] == "1.0"
        assert one["humanoidBones"] == {"hips": "hips"}
        assert one["expressionPresets"] == {"happy": 1}
        assert one["springBone"] == {
            "springs": 1,
            "joints": 1,
            "colliders": 1,
            "colliderGroups": 1,
            "names": ["Tail"],
        }
        assert one["bounds"]["height"] == 1.2
        assert one["bytes"] == vrm1_path.stat().st_size
        assert one["counts"] == {
            "nodes": 1,
            "meshes": 1,
            "materials": 1,
            "textures": 1,
            "images": 1,
        }

        zero = inspect_vrm(vrm0_path)
        assert zero["vrmVersion"] == "0.0"
        assert zero["humanoidBones"] == {"hips": "hips"}
        assert zero["expressionPresets"] == {"joy": 0}
        assert zero["springBone"]["names"] == ["Tail"]

        invalid_header = directory / "invalid.vrm"
        invalid_header.write_bytes(b"not a glb")
        assert_raises_value_error(invalid_header, "Invalid GLB header")

        no_json = directory / "no-json.vrm"
        write_glb(no_json, {}, chunk_type=0x004E4942)
        assert_raises_value_error(no_json, "GLB JSON chunk not found")

        non_object_root = directory / "non-object-root.vrm"
        write_glb(non_object_root, [])
        assert_raises_value_error(non_object_root, "GLB JSON root must be an object")

        truncated_chunk = directory / "truncated-chunk.vrm"
        write_glb(truncated_chunk, vrm1_fixture())
        raw = bytearray(truncated_chunk.read_bytes())
        raw.extend(struct.pack("<II", 4, 0x004E4942) + b"\0\0")
        struct.pack_into("<I", raw, 8, len(raw))
        truncated_chunk.write_bytes(raw)
        assert_raises_value_error(truncated_chunk, "Invalid GLB chunk")

        not_vrm = directory / "not-vrm.vrm"
        write_glb(not_vrm, {"asset": {"version": "2.0"}})
        assert_raises_value_error(not_vrm, "VRM extension not found")

        malformed_extensions = directory / "malformed-extensions.vrm"
        write_glb(malformed_extensions, {"extensions": []})
        assert_raises_value_error(
            malformed_extensions, "GLB extensions must be an object"
        )

        malformed_vrm1 = directory / "malformed-vrm1.vrm"
        write_glb(malformed_vrm1, {"extensions": {"VRMC_vrm": None}})
        assert_raises_value_error(
            malformed_vrm1, "VRMC_vrm extension must be an object"
        )

        malformed_vrm0 = directory / "malformed-vrm0.vrm"
        write_glb(malformed_vrm0, {"extensions": {"VRM": None}})
        assert_raises_value_error(malformed_vrm0, "VRM extension must be an object")

        missing_vrm1_version = directory / "missing-vrm1-version.vrm"
        document = vrm1_fixture()
        document["extensions"]["VRMC_vrm"].pop("specVersion")
        write_glb(missing_vrm1_version, document)
        assert_raises_value_error(
            missing_vrm1_version, "Unsupported VRMC_vrm specVersion"
        )

        unsupported_vrm1 = directory / "unsupported-vrm1.vrm"
        document = vrm1_fixture()
        document["extensions"]["VRMC_vrm"]["specVersion"] = "1.1"
        write_glb(unsupported_vrm1, document)
        assert_raises_value_error(unsupported_vrm1, "Unsupported VRMC_vrm specVersion")

        unsupported_vrm0 = directory / "unsupported-vrm0.vrm"
        document = vrm0_fixture()
        document["extensions"]["VRM"]["specVersion"] = "1.0"
        write_glb(unsupported_vrm0, document)
        assert_raises_value_error(unsupported_vrm0, "Unsupported VRM specVersion")

        legacy_vrm0 = directory / "legacy-vrm0.vrm"
        document = vrm0_fixture()
        document["extensions"]["VRM"].pop("specVersion")
        write_glb(legacy_vrm0, document)
        assert inspect_vrm(legacy_vrm0)["vrmVersion"] == "0.0"

        single = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "inspect_vrm.py"), str(vrm1_path)],
            check=True,
            capture_output=True,
            text=True,
        )
        assert json.loads(single.stdout)["vrmVersion"] == "1.0"

        report = directory / "report.json"
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "inspect_vrm.py"),
                str(vrm1_path),
                str(vrm0_path),
                "--output",
                str(report),
            ],
            check=True,
        )
        comparison = json.loads(report.read_text(encoding="utf-8"))
        assert comparison["left"]["vrmVersion"] == "1.0"
        assert comparison["right"]["vrmVersion"] == "0.0"

        original_bytes = {
            vrm1_path: vrm1_path.read_bytes(),
            vrm0_path: vrm0_path.read_bytes(),
        }
        for output_path in original_bytes:
            rejected = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "inspect_vrm.py"),
                    str(vrm1_path),
                    str(vrm0_path),
                    "--output",
                    str(output_path),
                ],
                capture_output=True,
                text=True,
            )
            assert rejected.returncode != 0
            assert "--output must not overwrite an input file" in rejected.stderr
            assert all(path.read_bytes() == data for path, data in original_bytes.items())

    if args.integration:
        run_missing_image_contract_probe()
        run_integration()

    print("PASS test_nanachi_vrm")


if __name__ == "__main__":
    main()
