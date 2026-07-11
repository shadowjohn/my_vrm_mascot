import argparse
import json
import math
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.inspect_vrm import inspect_vrm, read_glb_json


JSON_CHUNK = 0x4E4F534A
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe")
SOURCE = ROOT / "local_assets" / "characters" / "nanachi-source" / "nanachi_relinked.blend"
BUILDER = ROOT / "scripts" / "build_nanachi_vrm.py"
SOURCE_URL = "https://sketchfab.com/3d-models/nanachi-made-in-abyss-081b710e909f4172af5b47ff7cba33e3"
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
# The VRM 1.0 exporter preserves these axes and only adds float32 rounding.
EXPECTED_RAW_LOOK_AT_OFFSET = (0.0, -0.08, 0.18)
RETAINED_TEMP_MARKER = "retained validated temporary VRM: "


def blender_command(*args):
    return [
        str(BLENDER),
        "--background",
        "--python-exit-code",
        "1",
        *map(str, args),
    ]


def run_blender(*args, timeout):
    return subprocess.run(
        blender_command(*args),
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def retained_temp_path(log):
    for line in log.splitlines():
        if RETAINED_TEMP_MARKER in line:
            return Path(line.split(RETAINED_TEMP_MARKER, 1)[1].strip())
    raise AssertionError(f"retained temporary VRM path missing from log:\n{log}")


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


def task3_vrm_fixture():
    bone_names = sorted(REQUIRED_HUMANOID_BONES)
    return {
        "asset": {"version": "2.0"},
        "nodes": [
            {"name": bone_name, "scale": [1.0, 1.0, 1.0]}
            for bone_name in bone_names
        ],
        "extensions": {
            "VRMC_vrm": {
                "specVersion": "1.0",
                "meta": {
                    "name": "Nanachi - DimitriyArts conversion PoC",
                    "version": "1.0-local-poc",
                    "authors": ["DimitriyArts", "FeatherMountain / 3wa.tw"],
                    "references": [SOURCE_URL],
                    "copyrightInformation": "Nanachi | Made in abyss by DimitriyArts",
                    "thirdPartyLicenses": (
                        "CC BY 4.0 model license; "
                        "Made in Abyss character rights are not granted."
                    ),
                    "avatarPermission": "everyone",
                    "commercialUsage": "corporation",
                    "creditNotation": "required",
                    "allowRedistribution": True,
                    "modification": "allowModificationRedistribution",
                    "otherLicenseUrl": "https://creativecommons.org/licenses/by/4.0/",
                },
                "humanoid": {
                    "humanBones": {
                        bone_name: {"node": index}
                        for index, bone_name in enumerate(bone_names)
                    }
                },
                "lookAt": {
                    "type": "bone",
                    "offsetFromHeadBone": list(EXPECTED_RAW_LOOK_AT_OFFSET),
                },
                "expressions": {"preset": {}},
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


def run_path_collision_probes():
    with TemporaryDirectory() as directory:
        directory = Path(directory)
        for name in ("report-source", "report-output", "output-source"):
            case = directory / name
            case.mkdir()
            source = case / "source.blend"
            output = source if name == "output-source" else case / "output.blend"
            report = {
                "report-source": source,
                "report-output": output,
                "output-source": case / "report.json",
            }[name]
            shutil.copyfile(SOURCE, source)
            if output != source:
                output.write_bytes(b"OUTPUT_SENTINEL")
            source_before = source.read_bytes()
            output_before = output.read_bytes()

            result = run_blender(
                source,
                "--python",
                BUILDER,
                "--",
                "--prepare-only",
                "--output-blend",
                output,
                "--report",
                report,
                timeout=60,
            )
            log = result.stdout + result.stderr
            assert result.returncode != 0, log
            assert "source blend, output blend, and report paths must be distinct" in log, log
            assert source.read_bytes() == source_before, f"{name} overwrote source"
            assert output.read_bytes() == output_before, f"{name} overwrote output"

        case = directory / "vrm-report"
        case.mkdir()
        source = case / "source.blend"
        output_blend = case / "output.blend"
        output_vrm = case / "output.vrm"
        shutil.copyfile(SOURCE, source)
        output_vrm.write_bytes(b"VRM_SENTINEL")
        source_before = source.read_bytes()
        result = run_blender(
            source,
            "--python",
            BUILDER,
            "--",
            "--output-blend",
            output_blend,
            "--output-vrm",
            output_vrm,
            "--report",
            output_vrm,
            timeout=60,
        )
        log = result.stdout + result.stderr
        assert result.returncode != 0, log
        assert "paths must be distinct" in log, log
        assert source.read_bytes() == source_before
        assert output_vrm.read_bytes() == b"VRM_SENTINEL"


def run_missing_image_contract_probe():
    probe = f"""
import sys

import bpy

sys.path.insert(0, {str(ROOT)!r})
from scripts.build_nanachi_vrm import mesh_objects, validate_source

armature = bpy.data.objects["Armature"]
bpy.data.images.remove(bpy.data.images["eye"])
try:
    validate_source(armature, mesh_objects())
except ValueError as error:
    assert "missing required images: ['eye']" in str(error), error
else:
    raise AssertionError("validate_source accepted a source missing the eye image")
print("PASS missing_image_contract")
"""
    result = run_blender(
        SOURCE,
        "--python-expr",
        f"exec({probe!r})",
        timeout=60,
    )
    assert "PASS missing_image_contract" in result.stdout, result.stdout + result.stderr


def run_unpacked_image_contract_probe():
    probe = f"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, {str(ROOT)!r})
from scripts.build_nanachi_vrm import mesh_objects, validate_source

armature = bpy.data.objects["Armature"]
eye = bpy.data.images["eye"]
eye.unpack(method="USE_ORIGINAL")
assert eye.packed_file is None
assert Path(bpy.path.abspath(eye.filepath)).is_file()
try:
    validate_source(armature, mesh_objects())
except ValueError as error:
    assert "required images must be packed: ['eye']" in str(error), error
else:
    raise AssertionError("validate_source accepted an unpacked reachable eye image")
print("PASS unpacked_image_contract")
"""
    result = run_blender(
        SOURCE,
        "--python-expr",
        f"exec({probe!r})",
        timeout=60,
    )
    assert "PASS unpacked_image_contract" in result.stdout, result.stdout + result.stderr


def run_report_publication_failure_probe():
    with TemporaryDirectory() as directory:
        directory = Path(directory)
        output_blend = directory / "output.blend"
        output_vrm = directory / "output.vrm"
        report = directory / "report-target"
        sentinel = b"PREVIOUS_VALID_VRM_SENTINEL"
        output_vrm.write_bytes(sentinel)
        report.mkdir()

        result = run_blender(
            SOURCE,
            "--python",
            BUILDER,
            "--",
            "--output-blend",
            output_blend,
            "--output-vrm",
            output_vrm,
            "--report",
            report,
            timeout=300,
        )
        log = result.stdout + result.stderr
        assert result.returncode != 0, log
        assert "report publication failed" in log, log
        assert output_vrm.read_bytes() == sentinel, "report failure replaced final VRM"
        temp_vrm = retained_temp_path(log)
        assert temp_vrm.is_file() and temp_vrm.stat().st_size > 0
        assert temp_vrm.parent == directory
        assert not any(path.name.startswith(".report-target.") for path in directory.iterdir())
        print(
            "PASS report_failure_preserves_final "
            + json.dumps(
                {
                    "sentinelBytes": len(sentinel),
                    "tempVrmBytes": temp_vrm.stat().st_size,
                    "retainedTemp": str(temp_vrm),
                },
                sort_keys=True,
            )
        )


def run_final_publication_failure_probe():
    with TemporaryDirectory() as directory:
        directory = Path(directory)
        output_blend = directory / "output.blend"
        output_vrm = directory / "output.vrm"
        report = directory / "report.json"
        vrm_sentinel = b"PREVIOUS_FINAL_VRM"
        report_sentinel = b'{"previous":true}\n'
        output_vrm.write_bytes(vrm_sentinel)
        report.write_bytes(report_sentinel)
        output_vrm.chmod(0o444)
        try:
            result = run_blender(
                SOURCE,
                "--python",
                BUILDER,
                "--",
                "--output-blend",
                output_blend,
                "--output-vrm",
                output_vrm,
                "--report",
                report,
                timeout=300,
            )
        finally:
            output_vrm.chmod(0o666)

        log = result.stdout + result.stderr
        assert result.returncode != 0, log
        assert "final VRM publication failed" in log, log
        assert output_vrm.read_bytes() == vrm_sentinel
        assert report.read_bytes() == report_sentinel
        temp_vrm = retained_temp_path(log)
        assert temp_vrm.is_file() and temp_vrm.stat().st_size > 0
        assert temp_vrm.parent == directory
        assert temp_vrm.name != "output.tmp.vrm"
        assert {path.name for path in directory.iterdir()} == {
            output_blend.name,
            output_vrm.name,
            report.name,
            temp_vrm.name,
        }
        print(
            "PASS final_failure_rolls_back_report "
            + json.dumps(
                {
                    "reportBytes": len(report_sentinel),
                    "retainedTemp": str(temp_vrm),
                    "vrmBytes": len(vrm_sentinel),
                },
                sort_keys=True,
            )
        )


def run_prepare_only_output_vrm_probe():
    with TemporaryDirectory() as directory:
        directory = Path(directory)
        output_blend = directory / "output.blend"
        output_vrm = directory / "forbidden.vrm"
        report = directory / "report.json"
        result = run_blender(
            SOURCE,
            "--python",
            BUILDER,
            "--",
            "--prepare-only",
            "--output-blend",
            output_blend,
            "--output-vrm",
            output_vrm,
            "--report",
            report,
            timeout=300,
        )
        log = result.stdout + result.stderr
        assert result.returncode != 0, log
        assert "--prepare-only cannot be combined with --output-vrm" in log, log
        assert not output_blend.exists()
        assert not output_vrm.exists()
        assert not report.exists()


def run_prepare_only_probe():
    with TemporaryDirectory() as directory:
        directory = Path(directory)
        output_blend = directory / "prepared.blend"
        report = directory / "report.json"
        result = run_blender(
            SOURCE,
            "--python",
            BUILDER,
            "--",
            "--prepare-only",
            "--output-blend",
            output_blend,
            "--report",
            report,
            timeout=300,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert output_blend.is_file()
        assert report.is_file()
        assert {path.name for path in directory.iterdir()} == {
            output_blend.name,
            report.name,
        }


def run_validator_negative_probe():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "invalid-scale.vrm"
        document = task3_vrm_fixture()
        document["nodes"][0]["scale"] = [-1.0, 1.0, 1.0]
        write_glb(path, document)
        probe = f"""
import sys
from pathlib import Path

sys.path.insert(0, {str(ROOT)!r})
from scripts.build_nanachi_vrm import validate_vrm_output

validate_vrm_output(Path({str(path)!r}))
"""
        result = run_blender(
            "--python-expr",
            f"exec({probe!r})",
            timeout=60,
        )
        log = result.stdout + result.stderr
        assert result.returncode != 0, log
        assert "VRM node scales must be positive" in log, log


def run_integration(output_dir):
    output_blend = output_dir / "nanachi_vrm_source.blend"
    output_vrm = output_dir / "nanachi_dimitriyarts.vrm"
    report = output_dir / "conversion_report.json"
    result = run_blender(
        SOURCE,
        "--python",
        BUILDER,
        "--",
        "--output-blend",
        output_blend,
        "--output-vrm",
        output_vrm,
        "--report",
        report,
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
    pose_bake_errors = payload["poseBakeErrors"]
    assert len(pose_bake_errors) == 17
    for object_name, states in pose_bake_errors.items():
        expected_states = {"Basis", "smile", "Key 2"} if object_name == "body" else {"Basis"}
        assert set(states) == expected_states
        assert all(error <= 0.0001 for error in states.values())
    reported_max = max(
        error
        for states in pose_bake_errors.values()
        for error in states.values()
    )
    assert payload["tPose"]["maxPoseBakeError"] == reported_max
    assert payload["shapeKeys"]["body"] == ["Basis", "smile", "Key 2"]
    assert payload["sourceSha256Before"] == payload["sourceSha256After"]
    assert output_blend.is_file()
    assert output_vrm.is_file() and output_vrm.stat().st_size > 0
    assert {path.name for path in output_dir.iterdir()} == {
        output_blend.name,
        output_vrm.name,
        report.name,
    }

    summary = inspect_vrm(output_vrm)
    assert summary["vrmVersion"] == "1.0"
    assert REQUIRED_HUMANOID_BONES <= summary["humanoidBones"].keys()
    assigned_nodes = list(summary["humanoidBones"].values())
    assert len(assigned_nodes) == len(set(assigned_nodes))
    assert payload["addonVersion"]
    assert payload["vrm"] == summary

    document = read_glb_json(output_vrm)
    vrm = document["extensions"]["VRMC_vrm"]
    assert vrm["specVersion"] == "1.0"
    meta = vrm["meta"]
    assert meta["name"] == "Nanachi - DimitriyArts conversion PoC"
    assert meta["version"] == "1.0-local-poc"
    assert meta["authors"] == ["DimitriyArts", "FeatherMountain / 3wa.tw"]
    assert meta["references"] == [SOURCE_URL]
    assert meta["copyrightInformation"] == "Nanachi | Made in abyss by DimitriyArts"
    assert meta["thirdPartyLicenses"] == (
        "CC BY 4.0 model license; Made in Abyss character rights are not granted."
    )
    assert meta["avatarPermission"] == "everyone"
    assert meta["commercialUsage"] == "corporation"
    assert meta["creditNotation"] == "required"
    assert meta["allowRedistribution"] is True
    assert meta["modification"] == "allowModificationRedistribution"
    assert meta["otherLicenseUrl"] == "https://creativecommons.org/licenses/by/4.0/"
    assert vrm["lookAt"]["type"] == "bone"
    raw_look_at_offset = vrm["lookAt"]["offsetFromHeadBone"]
    assert len(raw_look_at_offset) == len(EXPECTED_RAW_LOOK_AT_OFFSET)
    assert all(
        math.isclose(observed, expected, abs_tol=1e-6)
        for observed, expected in zip(
            raw_look_at_offset, EXPECTED_RAW_LOOK_AT_OFFSET
        )
    ), raw_look_at_offset
    assert all(
        component > 0
        for node in document.get("nodes", [])
        for component in node.get("scale", [])
    )
    return output_blend, output_vrm


def run_reopen_probe(output_blend):
    probe = """
import json
import math

import bpy

expected_images = {"eye", "hair", "hair_abm", "hair_back", "helmet", "nanachi_body", "pants"}
generated_images = {"Render Result", "Viewer Node"}
source_images = {image.name: image for image in bpy.data.images if image.name not in generated_images}
assert set(source_images) == expected_images
assert all(source_images[name].packed_file is not None for name in expected_images)

armature = bpy.data.objects["Armature"]
assert bpy.context.view_layer.objects.active == armature
bone_names = set(armature.data.bones.keys())
controls = {"handIK.L", "handIK.R", "topIK.L", "topIK.R"}
assert not controls & bone_names
helpers = {"arm.L.001", "arm.R.001"}
assert helpers <= bone_names

body = bpy.data.objects["body"]
keys = body.data.shape_keys.key_blocks
key_names = [key.name for key in keys]
key_counts = {key.name: len(key.data) for key in keys}
key_values = {key.name: key.value for key in keys}
assert key_names == ["Basis", "smile", "Key 2"]
assert key_counts == {"Basis": 31112, "smile": 31112, "Key 2": 31112}
assert all(value == 0.0 for value in key_values.values())

helper_counts = {}
for name in sorted(helpers):
    group = body.vertex_groups.get(name)
    assert group is not None
    helper_counts[name] = sum(
        1
        for vertex in body.data.vertices
        if any(item.group == group.index and item.weight > 0.0 for item in vertex.groups)
    )
assert helper_counts == {"arm.L.001": 1708, "arm.R.001": 2318}
assert len(bpy.data.actions) == 0
assert sum(len(bone.constraints) for bone in armature.pose.bones) == 0

minimum_z = math.inf
maximum_z = -math.inf
depsgraph = bpy.context.evaluated_depsgraph_get()
for obj in bpy.data.objects:
    if obj.type != "MESH":
        continue
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)
    try:
        for vertex in mesh.vertices:
            z = (evaluated.matrix_world @ vertex.co).z
            minimum_z = min(minimum_z, z)
            maximum_z = max(maximum_z, z)
    finally:
        evaluated.to_mesh_clear()
height = maximum_z - minimum_z
assert 1.15 <= height <= 1.25
assert abs(minimum_z) <= 0.01

evidence = {
    "imagesPacked": sorted(expected_images),
    "controlsAbsent": sorted(controls),
    "helperWeights": helper_counts,
    "shapeKeyCounts": key_counts,
    "shapeKeyValues": key_values,
    "actions": len(bpy.data.actions),
    "constraints": sum(len(bone.constraints) for bone in armature.pose.bones),
    "height": height,
    "minZ": minimum_z,
}
print("REOPEN_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
"""
    result = run_blender(
        output_blend,
        "--python-expr",
        f"exec({probe!r})",
        timeout=60,
    )
    marker = next(
        (line for line in result.stdout.splitlines() if line.startswith("REOPEN_EVIDENCE=")),
        None,
    )
    assert marker is not None, result.stdout + result.stderr
    evidence = json.loads(marker.removeprefix("REOPEN_EVIDENCE="))
    print("PASS reopen_output_contract " + json.dumps(evidence, sort_keys=True))
    return evidence


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--integration", action="store_true")
    args = parser.parse_args()
    assert blender_command("--version")[1:4] == [
        "--background",
        "--python-exit-code",
        "1",
    ]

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
        run_path_collision_probes()
        run_missing_image_contract_probe()
        run_unpacked_image_contract_probe()
        run_validator_negative_probe()
        run_prepare_only_output_vrm_probe()
        run_prepare_only_probe()
        run_report_publication_failure_probe()
        run_final_publication_failure_probe()
        with TemporaryDirectory() as directory:
            output_blend, _output_vrm = run_integration(Path(directory))
            run_reopen_probe(output_blend)

    print("PASS test_nanachi_vrm")


if __name__ == "__main__":
    main()
