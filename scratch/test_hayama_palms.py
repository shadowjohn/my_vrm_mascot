"""Check the palm details at generation time without writing a VRM."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'hayama'))
from body import build_body


class PalmDetails(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = {}

        def collect(name, color, vertices, faces, weights, tint=None):
            if name in ('WorkwearPalmCrease', 'WorkwearPalmPad', 'WorkwearNail'):
                cls.parts[name] = vertices.astype('f4'), faces, weights, tint
        build_body(collect)

    def test_surface_quality(self):
        self.assertEqual(len(self.parts), 3)
        for name, (v, f, joints, tint) in self.parts.items():
            self.assertIsNone(tint, name)
            self.assertEqual(len(v), len(joints))
            self.assertTrue(np.isfinite(v).all(), name)
            a, b, c = v[f].transpose(1, 0, 2)
            self.assertTrue((np.linalg.norm(np.cross(b-a, c-a), axis=1) > 0).all(), name)
            # Every outer edge turns back into the skin, including the nail rim.
            edges = np.concatenate((f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]))
            pairs = set(map(tuple, edges))
            self.assertEqual(len(pairs), len(edges))
            self.assertEqual(pairs, {(b, a) for a, b in pairs}, name)
            for point, weights in zip(v, joints):
                prefix = 'left' if point[0] > 0 else 'right'
                self.assertTrue(all(joint.startswith(prefix) for joint in weights), name)
                self.assertAlmostEqual(sum(weights.values()), 1.)
                self.assertGreaterEqual(min(weights.values()), 0.)

    def test_finger_attachments(self):
        nails = self.parts['WorkwearNail'][2]
        lines = self.parts['WorkwearPalmCrease'][2]
        for side in ('left', 'right'):
            self.assertTrue(any(w.get(side+'Hand') == 1 for w in lines))
            for finger in ('Thumb', 'Index', 'Middle', 'Ring', 'Little'):
                tip = side+finger+'Distal'
                hinge = side+finger+('Proximal' if finger == 'Thumb' else 'Intermediate')
                self.assertTrue(any(w.get(tip, 0) > .98 for w in nails), tip)
                self.assertTrue(any(w.get(tip, 0) > .1 and w.get(hinge, 0) > .1
                                    for w in lines), hinge)


if __name__ == '__main__':
    unittest.main()
