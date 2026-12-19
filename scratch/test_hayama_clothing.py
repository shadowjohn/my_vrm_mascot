"""Regression checks for the procedural clothing, independent of the VRM player."""
import sys
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'hayama'))
from body import build_body


class Clothing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = {}
        cls.faces = {}
        cls.tint = {}

        def collect(name, color, points, faces, skin, **kwargs):
            cls.parts[name] = points, skin
            cls.faces[name] = faces
            cls.tint[name] = kwargs.get('tint')

        build_body(collect)

    def test_pleats_share_the_garment_surface(self):
        # Matching positions AND weights ensure that a fold cannot separate
        # from the garment under arbitrary animation or body scaling.
        edges = Counter()
        bindings = {}
        for suffix in ('Canvas','Denim','PleatShade','PleatLight'):
            name = 'Workwear'+suffix
            self.assertEqual(self.tint[name], 'jacket')
            points, skin = self.parts[name]
            a,b,c = points[self.faces[name]].transpose(1,0,2)
            self.assertGreater(np.linalg.norm(np.cross(b-a,c-a),axis=1).min(), 1e-11)
            positions = list(map(tuple,points))
            for position, weights in zip(positions, skin):
                self.assertEqual(bindings.setdefault(position, weights), weights)
            for i,j,k in self.faces[name]:
                edges.update([(positions[i],positions[j]),(positions[j],positions[k]),
                              (positions[k],positions[i])])
        self.assertTrue(all(edges[b,a] == n for (a,b),n in edges.items()))

    def test_pleats_follow_both_arms_and_knees(self):
        for tone in ('PleatLight','PleatShade'):
            points, skin = self.parts['Workwear'+tone]
            for sign, side in [(1,'left'),(-1,'right')]:
                def blended(pair):
                    return any(x*sign > 0 and pair.issubset(weights)
                               for (x,y,z),weights in zip(points,skin))
                self.assertTrue(blended({side+'UpperArm',side+'Shoulder'}))
                self.assertTrue(blended({side+'UpperLeg',side+'LowerLeg'}))
                self.assertTrue(blended({'hips','spine'}))

    def test_crotch_seam(self):
        points, skin = self.parts['WorkwearDenim']
        seam = np.flatnonzero(np.abs(points[:, 0]) < 1e-7)
        self.assertGreater(len(seam), 0)
        _, counts = np.unique(points[seam, 1:].round(7), axis=0, return_counts=True)
        self.assertTrue(np.all(counts == 2))
        self.assertTrue(all(skin[i] == {'hips': 1.} for i in seam))

    def test_sleeve_rolls_clear_elbow(self):
        points, skin = self.parts['WorkwearFold']
        for side, sign in [('left', 1), ('right', -1)]:
            cuff = np.flatnonzero(points[:, 0]*sign > .28)
            self.assertGreater(len(cuff), 0)
            self.assertTrue(all(skin[i] == {side+'UpperArm': 1.} for i in cuff))

    def test_cargo_pockets_stay_on_outer_thigh(self):
        for side, sign in [('left', 1), ('right', -1)]:
            for name in ('WorkwearCanvas', 'WorkwearFold'):
                points, skin = self.parts[name]
                pocket = np.flatnonzero((points[:, 1] < .30) & (points[:, 0]*sign > 0))
                self.assertGreater(len(pocket), 0)
                # A front-facing cargo pocket runs into the chest pocket when
                # the thigh comes level with the belt at the top of a stride.
                self.assertGreater(sign*points[pocket, 0].mean(), .18)
                self.assertLess(abs(points[pocket, 2].mean()), .025)
                self.assertGreater(skin[pocket[0]][side+'UpperLeg'], .8)
                self.assertTrue(all(skin[i] == skin[pocket[0]] for i in pocket))

    def test_hem_above_outsole_at_toe_off(self):
        points, skin = self.parts['WorkwearDenim']
        for side, sign in [('left', 1), ('right', -1)]:
            hem = np.flatnonzero((points[:, 1] < .084) & (points[:, 0]*sign > 0))
            self.assertGreater(len(hem), 0)
            # Compare in foot space. The shin turns by the inverse ankle angle.
            y, z = points[hem, 1] - .055, points[hem, 2]
            w = np.array([skin[i].get(side+'Foot', 0.) for i in hem])
            for angle in np.radians([-48, 48]):
                height = .055 + w*y + (1-w)*(y*np.cos(angle) - z*np.sin(angle))
                self.assertGreater(height.min(), .025)


if __name__ == '__main__':
    unittest.main()
