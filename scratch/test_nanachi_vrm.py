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
EXPECTED_RAW_GRAVITY_DIR = (0.0, -1.0, 0.0)
RETAINED_TEMP_MARKER = "retained validated temporary VRM: "
EXPECTED_COLLIDERS = (
    ("Head", "head", (0.0, -0.03, 0.10), 0.16),
    ("Chest", "spine.003", (0.0, 0.0, 0.0), 0.18),
    ("Hips", "spine", (0.0, 0.0, 0.0), 0.16),
)
EXPECTED_SPRINGS = (
    ("Ear.L", ("ear1.L", "ear2.L", "ear3.L", "ear4.L"), 1.20, 0.35, 0.10, 0.020, ("Head",)),
    ("Ear.R", ("ear1.R", "ear2.R", "ear3.R", "ear4.R"), 1.20, 0.35, 0.10, 0.020, ("Head",)),
    ("SideHair.L", ("twis.L", "twis.L.001"), 0.80, 0.45, 0.25, 0.025, ("Head", "Chest")),
    ("SideHair.R", ("twis.R", "twis.R.001"), 0.80, 0.45, 0.25, 0.025, ("Head", "Chest")),
    ("BackHair", ("back2", "back3", "back4"), 0.65, 0.50, 0.30, 0.030, ("Chest",)),
    ("Tail", ("tail1", "tail2", "tail3", "tail4", "tail5"), 0.55, 0.35, 0.35, 0.035, ("Hips",)),
)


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
        "meshes": [
            {
                "primitives": [
                    {
                        "attributes": {"POSITION": 0},
                        "targets": [{"POSITION": 0}, {"NORMAL": 0}],
                    },
                    {
                        "attributes": {"POSITION": 0},
                        "targets": [{"POSITION": 0}],
                    },
                ]
            }
        ],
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


def task4_vrm_fixture():
    bone_names = sorted(
        REQUIRED_HUMANOID_BONES
        | {"body"}
        | {bone for _, bone, _, _ in EXPECTED_COLLIDERS}
        | {bone for _, chain, *_ in EXPECTED_SPRINGS for bone in chain}
    )
    node_indices = {name: index for index, name in enumerate(bone_names)}
    nodes = [
        {"name": bone_name, "scale": [1.0, 1.0, 1.0]}
        for bone_name in bone_names
    ]
    nodes[node_indices["body"]]["mesh"] = 0
    return {
        "asset": {"version": "2.0"},
        "nodes": nodes,
        "meshes": [{"name": "body", "extras": {"targetNames": ["smile", "Key 2"]}}],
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
                        bone_name: {"node": node_indices[bone_name]}
                        for bone_name in REQUIRED_HUMANOID_BONES
                    }
                },
                "lookAt": {
                    "type": "bone",
                    "offsetFromHeadBone": list(EXPECTED_RAW_LOOK_AT_OFFSET),
                },
                "expressions": {
                    "preset": {
                        "happy": {
                            "morphTargetBinds": [
                                {"node": node_indices["body"], "index": 0, "weight": 1.0}
                            ]
                        }
                    },
                    "custom": {},
                },
            },
            "VRMC_springBone": {
                "specVersion": "1.0",
                "colliders": [
                    {
                        "node": node_indices[bone],
                        "shape": {
                            "sphere": {"offset": list(offset), "radius": radius}
                        },
                    }
                    for _, bone, offset, radius in EXPECTED_COLLIDERS
                ],
                "colliderGroups": [
                    {"name": name, "colliders": [index]}
                    for index, (name, *_rest) in enumerate(EXPECTED_COLLIDERS)
                ],
                "springs": [
                    {
                        "name": name,
                        "joints": [
                            {
                                "node": node_indices[bone],
                                "hitRadius": hit_radius,
                                "stiffness": stiffness,
                                "gravityPower": gravity_power,
                                "gravityDir": list(EXPECTED_RAW_GRAVITY_DIR),
                                "dragForce": drag_force,
                            }
                            for bone in chain
                        ],
                        "colliderGroups": [
                            next(
                                index
                                for index, (group_name, *_rest) in enumerate(EXPECTED_COLLIDERS)
                                if group_name == requested_group
                            )
                            for requested_group in groups
                        ],
                    }
                    for name, chain, stiffness, drag_force, gravity_power, hit_radius, groups in EXPECTED_SPRINGS
                ],
            },
        },
    }


def assert_task4_vrm_contract(document):
    nodes = document["nodes"]
    vrm = document["extensions"]["VRMC_vrm"]
    presets = vrm["expressions"]["preset"]
    assert set(presets) == {"happy"}
    binds = presets["happy"]["morphTargetBinds"]
    assert len(binds) == 1
    bind = binds[0]
    node = nodes[bind["node"]]
    mesh = document["meshes"][node["mesh"]]
    target_name = mesh["extras"]["targetNames"][bind["index"]]
    assert node["name"] == "body"
    assert mesh["name"] == "body"
    assert target_name == "smile"
    assert target_name != "Key 2"
    assert math.isclose(bind["weight"], 1.0, abs_tol=1e-6)

    spring_bone = document["extensions"]["VRMC_springBone"]
    assert spring_bone["specVersion"] == "1.0"
    colliders = spring_bone["colliders"]
    groups = spring_bone["colliderGroups"]
    springs = spring_bone["springs"]
    assert len(colliders) == 3
    assert len(groups) == 3
    assert len(springs) == 6
    assert sum(len(spring["joints"]) for spring in springs) == 20

    assert [group["name"] for group in groups] == [item[0] for item in EXPECTED_COLLIDERS]
    for index, (group_name, bone_name, offset, radius) in enumerate(EXPECTED_COLLIDERS):
        collider = colliders[index]
        assert set(collider["shape"]) == {"sphere"}
        sphere = collider["shape"]["sphere"]
        assert nodes[collider["node"]]["name"] == bone_name
        assert all(math.isclose(a, b, abs_tol=1e-6) for a, b in zip(sphere["offset"], offset))
        assert sphere["radius"] > 0
        assert math.isclose(sphere["radius"], radius, abs_tol=1e-6)
        assert groups[index]["name"] == group_name
        assert groups[index]["colliders"] == [index]

    group_names = [group["name"] for group in groups]
    for spring, expected in zip(springs, EXPECTED_SPRINGS):
        name, chain, stiffness, drag_force, gravity_power, hit_radius, expected_groups = expected
        assert spring["name"] == name
        assert [nodes[joint["node"]]["name"] for joint in spring["joints"]] == list(chain)
        assert [group_names[index] for index in spring.get("colliderGroups", [])] == list(expected_groups)
        for joint in spring["joints"]:
            assert math.isclose(joint["stiffness"], stiffness, abs_tol=1e-6)
            assert math.isclose(joint["dragForce"], drag_force, abs_tol=1e-6)
            assert math.isclose(joint["gravityPower"], gravity_power, abs_tol=1e-6)
            assert math.isclose(joint["hitRadius"], hit_radius, abs_tol=1e-6)
            assert all(
                math.isclose(a, b, abs_tol=1e-6)
                for a, b in zip(joint["gravityDir"], EXPECTED_RAW_GRAVITY_DIR)
            )

    return {
        "colliders": [
            {
                "node": nodes[collider["node"]]["name"],
                "shape": "sphere",
                "offset": collider["shape"]["sphere"]["offset"],
                "radius": collider["shape"]["sphere"]["radius"],
            }
            for collider in colliders
        ],
        "colliderGroups": [
            {"name": group["name"], "colliders": group["colliders"]}
            for group in groups
        ],
        "springs": [
            {
                "name": spring["name"],
                "joints": [
                    {
                        "node": nodes[joint["node"]]["name"],
                        "stiffness": joint["stiffness"],
                        "dragForce": joint["dragForce"],
                        "gravityPower": joint["gravityPower"],
                        "gravityDir": joint["gravityDir"],
                        "hitRadius": joint["hitRadius"],
                    }
                    for joint in spring["joints"]
                ],
                "colliderGroups": [
                    groups[index]["name"]
                    for index in spring.get("colliderGroups", [])
                ],
            }
            for spring in springs
        ],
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
        directory = Path(directory)
        cases = []

        document = task4_vrm_fixture()
        document["nodes"][0]["scale"] = [-1.0, 1.0, 1.0]
        cases.append(("invalid-scale.vrm", document, "VRM node scales must be positive"))

        document = task4_vrm_fixture()
        document["extensions"]["VRMC_vrm"]["expressions"]["preset"]["happy"]["morphTargetBinds"][0]["weight"] = 0.5
        cases.append(("invalid-happy.vrm", document, "VRM happy expression mismatch"))

        document = task4_vrm_fixture()
        document["extensions"]["VRMC_springBone"]["springs"][0]["joints"][0]["stiffness"] = 9.9
        cases.append(
            (
                "invalid-springs.vrm",
                document,
                "VRM spring Ear.L joint ear1.L stiffness mismatch",
            )
        )

        for filename, document, expected_message in cases:
            path = directory / filename
            write_glb(path, document)

        serialized_cases = [
            (str(directory / filename), expected_message)
            for filename, _document, expected_message in cases
        ]
        probe = f"""
import json
import sys
from pathlib import Path

sys.path.insert(0, {str(ROOT)!r})
from scripts.build_nanachi_vrm import validate_vrm_output

evidence = []
for raw_path, expected_message in {serialized_cases!r}:
    try:
        validate_vrm_output(Path(raw_path))
    except ValueError as error:
        assert expected_message in str(error), error
        evidence.append({{"path": Path(raw_path).name, "error": str(error)}})
    else:
        raise AssertionError(f"Expected validation failure for {{raw_path}}")
print("VALIDATOR_NEGATIVE_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
"""
        result = run_blender(
            "--python-expr",
            f"exec({probe!r})",
            timeout=60,
        )
        log = result.stdout + result.stderr
        assert result.returncode == 0, log
        marker = next(
            (
                line
                for line in result.stdout.splitlines()
                if line.startswith("VALIDATOR_NEGATIVE_EVIDENCE=")
            ),
            None,
        )
        assert marker is not None, log
        evidence = json.loads(marker.removeprefix("VALIDATOR_NEGATIVE_EVIDENCE="))
        assert [item["path"] for item in evidence] == [item[0] for item in cases]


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
    assert summary["expressionPresets"] == {"happy": 1}
    assert summary["springBone"] == {
        "springs": 6,
        "joints": 20,
        "colliders": 3,
        "colliderGroups": 3,
        "names": [item[0] for item in EXPECTED_SPRINGS],
    }
    assert REQUIRED_HUMANOID_BONES <= summary["humanoidBones"].keys()
    assigned_nodes = list(summary["humanoidBones"].values())
    assert len(assigned_nodes) == len(set(assigned_nodes))
    assert payload["addonVersion"]
    assert payload["vrm"] == summary

    document = read_glb_json(output_vrm)
    spring_bone_contract = assert_task4_vrm_contract(document)
    assert payload["springBoneContract"] == spring_bone_contract
    head_collider = payload["springBoneContract"]["colliders"][0]
    assert head_collider["node"] == "head"
    assert head_collider["shape"] == "sphere"
    assert all(
        math.isclose(observed, expected, abs_tol=1e-6)
        for observed, expected in zip(
            head_collider["offset"], (0.0, -0.03, 0.1)
        )
    )
    assert math.isclose(head_collider["radius"], 0.16, abs_tol=1e-6)
    first_joint = payload["springBoneContract"]["springs"][0]["joints"][0]
    assert first_joint["node"] == "ear1.L"
    for field, expected in (
        ("stiffness", 1.2),
        ("dragForce", 0.35),
        ("gravityPower", 0.1),
        ("hitRadius", 0.02),
    ):
        assert math.isclose(first_joint[field], expected, abs_tol=1e-6)
    assert all(
        math.isclose(observed, expected, abs_tol=1e-6)
        for observed, expected in zip(
            first_joint["gravityDir"], EXPECTED_RAW_GRAVITY_DIR
        )
    )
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
    reconfigured_blend = output_blend.with_name("nanachi_vrm_reconfigured.blend")
    probe = (
        f"root = {str(ROOT)!r}\n"
        f"reconfigured_blend = {str(reconfigured_blend)!r}\n"
        f"expected_colliders = {EXPECTED_COLLIDERS!r}\n"
        f"expected_springs = {EXPECTED_SPRINGS!r}\n"
        + """
import json
import math
import sys

import bpy

sys.path.insert(0, root)
from scripts.build_nanachi_vrm import configure_vrm


def assert_task4_state():
    armature = bpy.data.objects["Armature"]
    assert bpy.context.view_layer.objects.active == armature
    extension = armature.data.vrm_addon_extension
    assert extension.spec_version == "1.0"

    happy = extension.vrm1.expressions.preset.happy
    assert len(happy.morph_target_binds) == 1
    happy_bind = happy.morph_target_binds[0]
    assert happy_bind.node.mesh_object_name == "body"
    assert happy_bind.index == "smile"
    assert math.isclose(happy_bind.weight, 1.0, abs_tol=1e-6)
    assert len(extension.vrm1.expressions.custom) == 0

    spring_bone = extension.spring_bone1
    assert len(spring_bone.colliders) == 3
    assert len(spring_bone.collider_groups) == 3
    assert len(spring_bone.springs) == 6
    assert sum(len(spring.joints) for spring in spring_bone.springs) == 20

    empty_objects = {obj for obj in bpy.data.objects if obj.type == "EMPTY"}
    collider_objects = {collider.bpy_object for collider in spring_bone.colliders}
    expected_empty_names = {
        "Armature Collider",
        "Armature Collider.001",
        "Armature Collider.002",
    }
    assert None not in collider_objects
    assert {obj.name for obj in empty_objects} == expected_empty_names
    assert empty_objects == collider_objects

    collider_uuids = [collider.uuid for collider in spring_bone.colliders]
    assert all(collider_uuids)
    assert len(set(collider_uuids)) == len(collider_uuids)
    collider_group_uuids = [group.uuid for group in spring_bone.collider_groups]
    assert all(collider_group_uuids)
    assert len(set(collider_group_uuids)) == len(collider_group_uuids)

    collider_group_refs = []
    for index, (group, expected) in enumerate(
        zip(spring_bone.collider_groups, expected_colliders)
    ):
        assert group.vrm_name == expected[0]
        refs = [reference.collider_uuid for reference in group.colliders]
        assert refs == [spring_bone.colliders[index].uuid]
        collider_group_refs.append(refs)

    group_uuids = {
        group.vrm_name: group.uuid for group in spring_bone.collider_groups
    }
    spring_group_refs = []
    for spring, expected in zip(spring_bone.springs, expected_springs):
        name, chain, stiffness, drag_force, gravity_power, hit_radius, groups = expected
        assert spring.vrm_name == name
        assert [joint.node.bone_name for joint in spring.joints] == list(chain)
        refs = [
            reference.collider_group_uuid for reference in spring.collider_groups
        ]
        assert refs == [group_uuids[group] for group in groups]
        spring_group_refs.append(refs)
        for joint in spring.joints:
            assert math.isclose(joint.stiffness, stiffness, abs_tol=1e-6)
            assert math.isclose(joint.drag_force, drag_force, abs_tol=1e-6)
            assert math.isclose(joint.gravity_power, gravity_power, abs_tol=1e-6)
            assert math.isclose(joint.hit_radius, hit_radius, abs_tol=1e-6)
            assert all(
                math.isclose(a, b, abs_tol=1e-6)
                for a, b in zip(joint.gravity_dir, (0.0, 0.0, -1.0))
            )

    for collider, expected in zip(spring_bone.colliders, expected_colliders):
        _group_name, bone_name, offset, radius = expected
        assert collider.node.bone_name == bone_name
        assert collider.shape_type == "Sphere"
        assert all(
            math.isclose(a, b, abs_tol=1e-6)
            for a, b in zip(collider.shape.sphere.offset, offset)
        )
        assert math.isclose(collider.shape.sphere.radius, radius, abs_tol=1e-6)

    return {
        "emptyObjects": sorted(obj.name for obj in empty_objects),
        "colliderObjects": sorted(obj.name for obj in collider_objects),
        "colliderUuids": collider_uuids,
        "colliderGroupUuids": collider_group_uuids,
        "colliderGroupRefs": collider_group_refs,
        "springGroupRefs": spring_group_refs,
    }


expected_images = {"eye", "hair", "hair_abm", "hair_back", "helmet", "nanachi_body", "pants"}
generated_images = {"Render Result", "Viewer Node"}
source_images = {image.name: image for image in bpy.data.images if image.name not in generated_images}
assert set(source_images) == expected_images
assert all(source_images[name].packed_file is not None for name in expected_images)

armature = bpy.data.objects["Armature"]
assert bpy.context.view_layer.objects.active == armature
builder_saved_state = assert_task4_state()
configure_vrm(armature)
configure_vrm(armature)
assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=reconfigured_blend)
assert "FINISHED" in bpy.ops.wm.open_mainfile(filepath=reconfigured_blend)
reconfigured_reopen_state = assert_task4_state()

armature = bpy.data.objects["Armature"]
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
    "builderSavedState": builder_saved_state,
    "reconfiguredReopenState": reconfigured_reopen_state,
    "staleEmptyObjects": [],
    "height": height,
    "minZ": minimum_z,
}
print("REOPEN_EVIDENCE=" + json.dumps(evidence, sort_keys=True))
"""
    )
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
    assert reconfigured_blend.is_file(), result.stdout + result.stderr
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
            "primitives": 2,
            "morphTargets": 3,
        }

        zero = inspect_vrm(vrm0_path)
        assert zero["vrmVersion"] == "0.0"
        assert zero["humanoidBones"] == {"hips": "hips"}
        assert zero["expressionPresets"] == {"joy": 0}
        assert zero["springBone"]["names"] == ["Tail"]
        assert zero["counts"]["primitives"] == 0
        assert zero["counts"]["morphTargets"] == 0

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

        malformed_meshes = directory / "malformed-meshes.vrm"
        document = vrm1_fixture()
        document["meshes"] = {}
        write_glb(malformed_meshes, document)
        assert_raises_value_error(malformed_meshes, "GLB meshes must be an array")

        malformed_mesh = directory / "malformed-mesh.vrm"
        document = vrm1_fixture()
        document["meshes"] = [None]
        write_glb(malformed_mesh, document)
        assert_raises_value_error(malformed_mesh, "GLB mesh 0 must be an object")

        malformed_primitives = directory / "malformed-primitives.vrm"
        document = vrm1_fixture()
        document["meshes"][0]["primitives"] = {}
        write_glb(malformed_primitives, document)
        assert_raises_value_error(
            malformed_primitives, "GLB mesh 0 primitives must be an array"
        )

        malformed_primitive = directory / "malformed-primitive.vrm"
        document = vrm1_fixture()
        document["meshes"][0]["primitives"] = [None]
        write_glb(malformed_primitive, document)
        assert_raises_value_error(
            malformed_primitive, "GLB mesh 0 primitive 0 must be an object"
        )

        malformed_targets = directory / "malformed-targets.vrm"
        document = vrm1_fixture()
        document["meshes"][0]["primitives"][0]["targets"] = {}
        write_glb(malformed_targets, document)
        assert_raises_value_error(
            malformed_targets,
            "GLB mesh 0 primitive 0 targets must be an array",
        )

        malformed_target = directory / "malformed-target.vrm"
        document = vrm1_fixture()
        document["meshes"][0]["primitives"][0]["targets"] = [None]
        write_glb(malformed_target, document)
        assert_raises_value_error(
            malformed_target,
            "GLB mesh 0 primitive 0 target 0 must be an object",
        )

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
