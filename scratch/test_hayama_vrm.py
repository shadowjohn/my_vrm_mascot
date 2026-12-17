"""Inspect the actual VRM delivered to the browser without loading the user's DB."""
import json
import struct
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


class HayamaModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = (ROOT / "models/hayama.vrm").read_bytes()
        magic, version, total, length, tag = struct.unpack_from("<4sIII4s", raw)
        assert (magic, version, total, tag) == (b"glTF", 2, len(raw), b"JSON")
        cls.doc = json.loads(raw[20:20 + length])
        size, tag = struct.unpack_from("<I4s", raw, length + 20)
        cls.blob = raw[length + 28:]
        assert tag == b"BIN\0" and len(cls.blob) == size
        cls.vrm = cls.doc["extensions"]["VRMC_vrm"]

    def array(self, key):
        a = self.doc["accessors"][key]
        v = self.doc["bufferViews"][a["bufferView"]]
        kind = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
        return np.frombuffer(self.blob, dtype=kind, offset=v["byteOffset"],
                             count=v["byteLength"] // np.dtype(kind).itemsize).reshape(a["count"], -1)

    def test_skeleton_and_bind_pose(self):
        self.assertEqual(self.vrm["specVersion"], "1.0")
        bones = self.vrm["humanoid"]["humanBones"]
        self.assertTrue({"hips", "spine", "chest", "neck", "head"}.issubset(bones))
        skin = self.doc["skins"][0]
        inverse = self.array(skin["inverseBindMatrices"])
        for side, sign in (("left", 1), ("right", -1)):
            for chain in (("Shoulder", "UpperArm", "LowerArm", "Hand"),
                          ("UpperLeg", "LowerLeg", "Foot", "Toes")):
                nodes = [bones[side + part]["node"] for part in chain]
                for parent, child in zip(nodes, nodes[1:]):
                    self.assertIn(child, self.doc["nodes"][parent]["children"])
                self.assertGreater(-inverse[skin["joints"].index(nodes[-1]), 12] * sign, 0)
        for i, node in enumerate(skin["joints"]):
            p = np.zeros(3)
            while node is not None:
                p += self.doc["nodes"][node].get("translation", [0, 0, 0])
                node = next((j for j, n in enumerate(self.doc["nodes"]) if node in n.get("children", [])), None)
            np.testing.assert_allclose(inverse[i, 12:15], -p, atol=1e-6)

    def test_finger_chains_and_knuckle_weights(self):
        bones = self.vrm["humanoid"]["humanBones"]
        joints = self.doc["skins"][0]["joints"]
        skin = next(m for m in self.doc["meshes"] if m["name"] == "WorkwearSkin")
        attributes = skin["primitives"][0]["attributes"]
        j, w = (self.array(attributes[k]) for k in ("JOINTS_0", "WEIGHTS_0"))
        for side in ("left", "right"):
            for finger in ("Thumb", "Index", "Middle", "Ring", "Little"):
                parts = ("Metacarpal", "Proximal", "Distal") if finger == "Thumb" else (
                    "Proximal", "Intermediate", "Distal")
                parent = bones[side + "Hand"]["node"]
                for part in parts:
                    key = side + finger + part
                    self.assertIn(key, bones)
                    child = bones[key]["node"]
                    self.assertIn(child, self.doc["nodes"][parent]["children"])
                    parent_weight, child_weight = (
                        np.where(j == joints.index(node), w, 0).sum(axis=1) for node in (parent, child))
                    self.assertTrue(np.any((parent_weight > .05) & (child_weight > .05)), key)
                    self.assertGreater(child_weight.max(), .95, key)
                    parent = child

    def test_geometry_and_skin(self):
        skin = self.doc["skins"][0]
        mixed = set()
        points = []
        for mesh in self.doc["meshes"]:
            for prim in mesh["primitives"]:
                attr = prim["attributes"]
                p, w, j = [self.array(attr[k]) for k in ("POSITION", "WEIGHTS_0", "JOINTS_0")]
                self.assertTrue(np.isfinite(p).all())
                points.append(p)
                self.assertTrue(self.array(prim["indices"]).max() < len(p))
                self.assertTrue((w >= 0).all() and j.max() < len(skin["joints"]))
                np.testing.assert_allclose(w.sum(axis=1), 1, atol=1e-6)
                mixed.update(np.unique(j[(w > .001) & (w < .999)]))
        for side in ("left", "right"):
            for joint in ("UpperArm", "LowerArm", "UpperLeg", "LowerLeg"):
                node = self.vrm["humanoid"]["humanBones"][side + joint]["node"]
                self.assertIn(skin["joints"].index(node), mixed, side + joint)
        y = np.concatenate(points)[:, 1]
        self.assertAlmostEqual(y.min(), 0, delta=.003)
        self.assertAlmostEqual(y.max(), 1.1, delta=.015)
        self.assertTrue(any(n.get("name","").startswith("Wrench") for n in self.doc["nodes"]))

    def test_hair_springs_and_seams(self):
        bones = self.vrm["humanoid"]["humanBones"]
        head = bones["head"]["node"]
        nodes = self.doc["nodes"]
        skin = self.doc["skins"][0]["joints"]
        self.assertIn("VRMC_springBone", self.doc["extensionsUsed"])
        ext = self.doc["extensions"]["VRMC_springBone"]
        self.assertEqual(ext["specVersion"], "1.0")
        pivots = set()
        for chain in ext["springs"]:
            joint, tip = chain["joints"]
            pivot = joint["node"]
            self.assertNotIn(pivot, pivots)
            self.assertIn(pivot, nodes[head]["children"])
            self.assertNotIn(nodes[pivot]["name"], bones)
            self.assertIn(tip["node"], nodes[pivot]["children"])
            self.assertGreater(np.linalg.norm(nodes[tip["node"]]["translation"]), .04)
            self.assertGreater(joint["stiffness"], 0)
            self.assertTrue(0 < joint["dragForce"] < 1)
            pivots.add(pivot)
        self.assertEqual(len(pivots), 7)
        seam = {}
        active = set()
        for mesh in self.doc["meshes"]:
            if not mesh["name"].startswith("Spikes"):
                continue
            attr = mesh["primitives"][0]["attributes"]
            p, j, w = [self.array(attr[k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")]
            for point, joint, weight in zip(p, j, w):
                influences = {skin[k]: v for k, v in zip(joint, weight) if v > 0}
                self.assertEqual(seam.setdefault(tuple(point), influences), influences)
                if mesh["name"] == "SpikesBase" or point[1] < .90:
                    self.assertEqual(influences, {head: 1.})
                active.update(k for k, v in influences.items() if v > .65 and k != head)
        self.assertEqual(active, pivots)

    def test_hair_sections_share_closed_edges_and_tint(self):
        surfaces = {}
        for mesh in self.doc["meshes"]:
            if mesh["name"] not in ("SpikesLocks", "SpikesGlints", "SpikesShadows"):
                continue
            prim = mesh["primitives"][0]
            self.assertEqual(self.doc["materials"][prim["material"]]["extras"]["hayamaTint"], "hair")
            points = self.array(prim["attributes"]["POSITION"])
            faces = self.array(prim["indices"]).reshape(-1, 3)
            surfaces[mesh["name"]] = points[faces]
        self.assertEqual(len(surfaces), 3)
        # The ridges and shadow strips are separate materials on the same locks.
        # Weld by position to detect gaps, including at the narrow tips.
        triangles = np.concatenate(list(surfaces.values()))
        _, indices = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
        indices = indices.reshape(-1, 3)
        edges = np.stack([indices, np.roll(indices, -1, axis=1)], axis=2).reshape(-1, 2)
        _, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
        self.assertTrue(np.all(counts == 2))
        for height in (.65, 1., 1.30):
            posed = triangles.copy()
            posed[:, :, 1] += np.maximum(0, posed[:, :, 1]-.96)*(height-1)
            a, b, c = posed.transpose(1, 0, 2)
            self.assertTrue(np.all(np.linalg.norm(np.cross(b-a, c-a), axis=1) > 0))
            self.assertAlmostEqual(posed[:, :, 1].max(), .96 + .14*height, delta=.002)

    def test_ear_surface_orientation(self):
        # The two ear shells share their open seam. Together they enclose positive volume.
        volume = 0
        for mesh in self.doc["meshes"]:
            if mesh["name"] in ("Auricles", "Concha"):
                prim = mesh["primitives"][0]
                p = self.array(prim["attributes"]["POSITION"])
                f = self.array(prim["indices"]).reshape(-1, 3)
                a, b, c = p[f].transpose(1, 0, 2)
                volume += np.sum(a * np.cross(b, c))
        self.assertGreater(volume, 0)

    def test_expression_bindings(self):
        exp = self.vrm["expressions"]
        self.assertEqual(self.vrm["lookAt"]["type"], "expression")
        for key in ("HorizontalInner", "HorizontalOuter", "VerticalUp", "VerticalDown"):
            self.assertEqual(self.vrm["lookAt"]["rangeMap"+key]["outputScale"], 1)
        presets = ("blink", "aa", "ih", "ou", "ee", "oh", "happy", "lookUp", "lookDown", "lookLeft", "lookRight")
        custom = ("focused", "browLeft", "browRight", "browFurrow", "browSurprise",
                  "happyEyes", "focusedEyes", "happyBrow", "focusedBrow", "mouthHappy", "mouthFocused")
        for name in presets + custom:
            binds = exp["preset" if name in presets else "custom"][name]["morphTargetBinds"]
            self.assertTrue(binds)
            for bind in binds:
                node = self.doc["nodes"][bind["node"]]
                if name.startswith("look"):
                    self.assertIn(node["name"], ("Pupils", "EyeGlints"))
                if name.startswith("brow") or name.endswith("Brow"):
                    self.assertEqual(node["name"], "Brows")
                mesh = node["mesh"]
                prim = self.doc["meshes"][mesh]["primitives"][0]
                delta = self.array(prim["targets"][bind["index"]]["POSITION"])
                self.assertTrue(np.isfinite(delta).all() and np.any(delta != 0))
        for mood in ("happy", "focused"):
            full = exp["preset" if mood == "happy" else "custom"][mood]
            parts = (mood+"Eyes", mood+"Brow", "mouth"+mood.capitalize())
            self.assertCountEqual(full["morphTargetBinds"],
                                  [b for key in parts for b in exp["custom"][key]["morphTargetBinds"]])


if __name__ == "__main__":
    unittest.main()
