"""Sample the actual float32 eye expression targets before VRM packaging."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'hayama'))
from head import _eyes, _front


class HayamaEyes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = {}

        def collect(name, color, vertices, faces, skin, morphs, tint):
            cls.parts[name] = (vertices.astype('f4'), faces,
                               {k: v.astype('f4') for k, v in morphs.items()})
        _eyes(collect)

    def pose(self, name, weights):
        verts, _, morphs = self.parts[name]
        p = verts.copy()
        for key, strength in weights.items():
            if key in morphs:
                p += strength*morphs[key]
        return p*1000

    def test_character_left_is_positive_x(self):
        for name in ('Pupils', 'EyeGlints'):
            for key, axis, sign in (('lookLeft', 0, 1), ('lookRight', 0, -1),
                                    ('lookUp', 1, 1), ('lookDown', 1, -1)):
                delta = self.parts[name][2][key]
                self.assertTrue(np.all(delta[:, axis]*sign > 0), (name, key))
        for key, sign in (('browLeft', 1), ('browRight', -1)):
            base, _, targets = self.parts['Brows']
            selected = base[:, 0]*sign > 0
            self.assertTrue((targets[key][selected, 1] > 0).all())
            self.assertFalse(targets[key][~selected].any())

    def test_brow_clearance(self):
        for emotion in ('happy', 'focused'):
            for strength in np.linspace(0, 1, 11):
                for key in ('browLeft', 'browRight', 'browFurrow', 'browSurprise'):
                    for lift in (0, .25, .5, .75, 1):
                        p = self.pose('Brows', {emotion: strength*(1-lift), key: lift})
                        a, b, c = p[self.parts['Brows'][1]].transpose(1, 0, 2)
                        self.assertTrue((np.cross(b-a, c-a)[:, 2] > 0).all())
                        self.assertTrue((p[:, 2] > _front(p[:, 0], p[:, 1])[:, 2]).all())

    def test_pupils_stay_inside_the_lids(self):
        # The studio scales the eye expression by the open fraction. VRM's
        # overrideLookAt multiplies gaze by that same fraction during blinks.
        for focus in (0, .25, .5, .75, 1):
            for blink in np.linspace(0, 1, 5):
                radius = (1-blink)*(1-.7*focus)
                for angle in np.arange(16)*np.pi/8:
                    x, y = radius*np.array([np.cos(angle), np.sin(angle)])
                    w = {'focused': focus*(1-blink), 'blink': blink,
                         'lookLeft' if x > 0 else 'lookRight': abs(x),
                         'lookUp' if y > 0 else 'lookDown': abs(y)}
                    pupils, whites, lids = (self.pose(name, w).reshape(2, 9, -1, 3)
                                            for name in ('Pupils', 'Sclera', 'UpperLids'))
                    for p, white, lid in zip(pupils, whites, lids):
                        xs = np.abs(p[0, :, 0])
                        self.assertGreater(xs.min(), np.abs(white[0, :, 0]).min())
                        self.assertLess(xs.max(), np.abs(white[0, :, 0]).max())
                        low = np.interp(xs, np.abs(white[0, :, 0]), white[0, :, 1])
                        high = np.interp(xs, np.abs(lid[-1, :, 0]), lid[-1, :, 1])
                        self.assertTrue((p[0, :, 1] > low).all(), w)
                        self.assertTrue((p[-1, :, 1] < high).all(), w)
                        self.assertTrue((np.diff(p[:, :, 1], axis=0) > 0).all(), w)


if __name__ == '__main__':
    unittest.main()
