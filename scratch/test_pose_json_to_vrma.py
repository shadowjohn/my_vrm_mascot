import json
import math
import struct
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pose_json_to_vrma import convert_pose_json_to_vrma
from vrma_pose_converter import convert_vrma_to_pose_json
import pose_db


def read_glb(path):
    data = Path(path).read_bytes()
    magic, version, total_length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or version != 2 or total_length != len(data):
        raise AssertionError("invalid GLB header")

    chunks = {}
    offset = 12
    while offset < len(data):
        chunk_length, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        chunks[chunk_type] = data[offset:offset + chunk_length]
        offset += chunk_length

    document = json.loads(chunks[0x4E4F534A].rstrip(b" \0"))
    return document, chunks[0x004E4942]


def read_float_accessor(document, blob, accessor_index):
    accessor = document["accessors"][accessor_index]
    view = document["bufferViews"][accessor["bufferView"]]
    components = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[accessor["type"]]
    offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    count = accessor["count"] * components
    values = struct.unpack_from("<" + "f" * count, blob, offset)
    return [list(values[index:index + components]) for index in range(0, count, components)]


class PoseJsonToVrmaTests(unittest.TestCase):
    def test_pose_json_exports_readable_vrma(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp = Path(temp_dir)
            output = tmp / "sample.vrma"
            pose = {
                "name": "sample",
                "duration_ms": 1000,
                "frame_count": 2,
                "bones": {
                    "leftUpperArm": [
                        {"time_ms": 0, "rot": [0, 0, 0, 1]},
                        {"time_ms": 1000, "rot": [0, 0.707107, 0, 0.707107]},
                    ],
                },
                "hips_position": [
                    {"time_ms": 0, "pos": [0, 0, 0]},
                    {"time_ms": 1000, "pos": [0.1, 0.2, 0.3]},
                ],
            }

            result = convert_pose_json_to_vrma(pose, output)
            roundtrip = convert_vrma_to_pose_json(output)

            self.assertEqual(result["channels"], 2)
            self.assertTrue(output.read_bytes().startswith(b"glTF"))
            self.assertEqual(roundtrip["frame_count"], 2)
            self.assertIn("leftUpperArm", roundtrip["bones"])
            self.assertEqual(roundtrip["duration_ms"], 1000)

    def test_hips_translation_has_positive_rest_for_finite_retargeting(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "hips.vrma"
            convert_pose_json_to_vrma({
                "name": "hips",
                "duration_ms": 1000,
                "bones": {
                    "hips": [
                        {"time_ms": 0, "rot": [0, 0, 0, 1]},
                        {"time_ms": 1000, "rot": [0, 0, 0, 1]},
                    ],
                },
                "hips_position": [
                    {"time_ms": 0, "pos": [0, 0, 0]},
                    {"time_ms": 1000, "pos": [0.1, 0.2, 0.3]},
                ],
            }, output)

            document, blob = read_glb(output)
            hips_node = document["extensions"]["VRMC_vrm_animation"]["humanoid"]["humanBones"]["hips"]["node"]
            self.assertIn(hips_node, document["scenes"][document["scene"]]["nodes"])
            source_rest_y = document["nodes"][hips_node].get("translation", [0, 0, 0])[1]
            self.assertGreaterEqual(source_rest_y, 0.001)

            channel = next(
                channel for channel in document["animations"][0]["channels"]
                if channel["target"] == {"node": hips_node, "path": "translation"}
            )
            output_accessor = document["animations"][0]["samplers"][channel["sampler"]]["output"]
            source_track = read_float_accessor(document, blob, output_accessor)
            target_rest_y = 0.3
            target_scale = target_rest_y / source_rest_y
            retargeted_track = [[component * target_scale for component in value] for value in source_track]

            self.assertTrue(math.isfinite(target_scale))
            self.assertTrue(all(math.isfinite(component) for value in retargeted_track for component in value))
            self.assertAlmostEqual(retargeted_track[0][1], target_rest_y, places=6)

    def test_pose_db_pose_json_row_exports_vrma(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            base = Path(temp_dir)
            source = base / "pose.json"
            source.write_text(json.dumps({
                "name": "db pose",
                "duration_ms": 1000,
                "bones": {
                    "hips": [
                        {"time_ms": 0, "rot": [0, 0, 0, 1]},
                        {"time_ms": 1000, "rot": [0, 0, 0, 1]},
                    ],
                },
            }), encoding="utf-8")
            db_path = base / "db.sqlite"
            item = pose_db.create_item(db_path, {
                "title": "db pose",
                "source_kind": "pose_json",
                "source_url": "pose.json",
                "pose_json_path": "pose.json",
            })

            exported = pose_db.convert_pose_json_item_to_vrma(db_path, base, item["id"])

            self.assertEqual(exported["status_vrma"], 3)
            self.assertTrue(exported["vrma_path"].endswith(".vrma"))
            self.assertTrue((base / exported["vrma_path"]).exists())


if __name__ == "__main__":
    unittest.main()
