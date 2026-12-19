"""Check generated lip geometry in the float32 precision used by glTF."""
from itertools import combinations
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'hayama'))
from head import _front, _mouth


class Mouth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = {}
        cls.faces = {}
        cls.states = (None, 'mouthHappy', 'mouthFocused', 'aa', 'ih', 'ou', 'ee', 'oh')

        def collect(name, color, vertices, faces, skin, morphs, **kwargs):
            cls.faces[name] = faces
            cls.parts[name] = {None: vertices.astype('f')}
            cls.parts[name].update({k: delta.astype('f') for k,delta in morphs.items()})

        _mouth(collect)

    def pose(self, first, second=None, mix=0.):
        # Match the relative target convention in the player.
        result = {}
        for name, states in self.parts.items():
            v = states[None].copy()
            for state, weight in ((first,1-mix),(second,mix)):
                if state is not None:
                    v += states[state]*weight
            result[name] = v*1000
        return result

    def test_distinct_silhouettes_and_teeth(self):
        for part in self.parts.values():
            self.assertEqual(set(self.states), set(part))
        def dimensions(state):
            p = self.pose(state)
            opening = np.vstack([p[k] for k in ('Mouth','Teeth','Tongue')])
            center = lambda name: p[name][abs(p[name][:,0]) < .01,1]
            return np.array([np.ptp(opening[:,0]), center('Teeth').max()-center('Tongue').min(),
                             np.ptp(center('Teeth')), np.ptp(center('Tongue'))])
        for closed in (None, 'mouthFocused'):
            self.assertLess(dimensions(closed)[1], .1)
        aa, ih, ou, ee, oh = map(dimensions, ('aa','ih','ou','ee','oh'))
        self.assertTrue(ih[0] > ee[0] > aa[0] > oh[0] > ou[0])
        self.assertTrue(dimensions('mouthHappy')[1] > aa[1] > oh[1] > ee[1] > ou[1] > ih[1])
        self.assertGreater(ih[2]/ih[1], .6)
        self.assertLess(ou[2], .1)
        self.assertGreater(aa[3], ee[3])

    def test_bands_and_skin_share_edges(self):
        names = ('LowerLip','Tongue','TongueShade','Mouth','TeethLine','Teeth','UpperLip')
        for state in self.states:
            parts = self.pose(state)
            bands = [parts[name].reshape(5,-1,3) for name in names]
            for a,b in zip(bands, bands[1:]):
                np.testing.assert_array_equal(a[-1], b[0])
            rows = np.concatenate([bands[0]]+[band[1:] for band in bands[1:]])
            rim = np.vstack((rows[0],rows[1:-1,-1],rows[-1,::-1],rows[-2:0:-1,0]))
            outer = parts['LipBase']
            np.testing.assert_array_equal(outer[:len(rim)], rim)
            x,y,z = outer[len(rim):].T
            self.assertTrue(np.all(z < _front(x,y)[:,2]))

    def test_transitions_stay_above_cheeks(self):
        # A morph follows a chord. Clear endpoints alone cannot guarantee the
        # teeth and corners clear the cheek halfway between a smile and an O.
        for first,second in combinations(self.states,2):
            for mix in np.linspace(0,1,11):
                for name,v in self.pose(first,second,mix).items():
                    a,b,c = v[self.faces[name]].transpose(1,0,2)
                    normal = np.cross(b-a,c-a)
                    case = (first,second,mix,name)
                    if name == 'LipBase':
                        self.assertGreater(np.linalg.norm(normal,axis=1).min(), 0, case)
                        continue
                    self.assertGreater(normal[:,2].min(), 0, case)
                    x,y,z = np.vstack((v,(a+b+c)/3)).T
                    self.assertGreater((z-_front(x,y)[:,2]).min(), .25, case)


if __name__ == '__main__':
    unittest.main()
