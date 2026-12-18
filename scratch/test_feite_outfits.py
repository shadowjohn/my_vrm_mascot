"""Verify workshop FIT assets in the actual exported VRM bind space."""
import unittest

import numpy as np

if __package__:
    from .test_comic_tall import Export, ROOT
else:
    from test_comic_tall import Export, ROOT


class FeiteOutfits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.navy = Export(ROOT / 'models/feite.vrm')
        cls.white = Export(ROOT / 'models/feite-white.vrm')

    def test_both_rigs_support_the_studio(self):
        self.assertEqual(self.navy.vrm['meta']['name'], '菲特 Feite')
        self.assertEqual(self.white.vrm['meta']['name'], '菲特 FIT · 白色連身服')
        self.assertEqual(self.navy.bones.keys(), self.white.bones.keys())
        for model in (self.navy, self.white):
            nodes = model.doc['nodes']
            by_name = {n['name']: i for i, n in enumerate(nodes)}
            expressions = model.vrm['expressions']
            self.assertTrue({'happy', 'blink', 'aa'} <= expressions['preset'].keys())
            for side, sign in [('left', 1), ('right', -1)]:
                hand = model.bones[side + 'Hand']
                socket = by_name[side + 'GripSocket']
                self.assertEqual(model.parents[socket], hand)
                np.testing.assert_allclose(model.position(socket) - model.position(hand),
                                           [sign * 0.051, -0.059, 0])
                for suffix in ('25', '50', '75', ''):
                    grip = expressions['custom'][side + 'Grip' + suffix]
                    names = {nodes[b['node']]['name'] for b in grip['morphTargetBinds']}
                    self.assertEqual(names, {side + 'Mittens', side + 'Thumb'})

    def test_official_turnaround(self):
        def points(part):
            return self.white.array(self.white.parts[part]['POSITION'])

        self.assertNotIn('WhiteCoverall', self.navy.parts)
        self.assertIn('WhiteCoverall', self.white.parts)
        # Ear tip to chin spans about 60% of total height on the design sheet.
        height = points('Ear1')[:, 1].max()
        self.assertAlmostEqual(1 - points('Cheeks')[:, 1].min() / height, 0.60, delta=0.015)
        self.assertGreater(points('Beacon')[:, 0].min(), 0)
        self.assertGreater(points('WhiteScarfKnot')[:, 0].min(), 0)
        self.assertGreater(points('FoxBrush')[:, 0].max(), 0.55)
        self.assertTrue({'blinkLeft', 'blinkRight', 'relaxed'} <= self.white.vrm['expressions']['preset'].keys())
        # Count blue bands at the outer seam of each ankle, excluding white gaps.
        coverall = self.white.parts['WhiteCoverall']
        x, y, z = points('WhiteCoverall').T
        blue = self.white.array(coverall['COLOR_0'])[:, 0] < 0.1
        for s in (1, -1):
            seam = (s*x > 0.2) & (abs(z - 0.004) < 0.001) & (y < 0.18)
            stripe = blue[seam][np.argsort(y[seam])]
            self.assertEqual(np.count_nonzero(~stripe[:-1] & stripe[1:]), 2)
            self.assertEqual(np.count_nonzero(stripe[:-1] & ~stripe[1:]), 2)


if __name__ == '__main__':
    unittest.main()
