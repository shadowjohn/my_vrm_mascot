"""Check the exported camera geometry used by ZhengweiCamera.js on both rigs."""
import unittest

import numpy as np

if __package__:
    from .test_comic_tall import Export, ROOT
else:
    from test_comic_tall import Export, ROOT


class ComicCamera(unittest.TestCase):
    def test_photo_attachments(self):
        for filename in ('zhengwei.vrm', 'zhengwei-tall.vrm'):
            with self.subTest(model=filename):
                model = Export(ROOT/'models'/filename)

                def points(name):
                    return model.array(model.parts['Camera'+name]['POSITION'])

                case = points('Body')
                lo, hi = case.min(0), case.max(0)
                grip, shutter = points('Grip'), points('Shutter')
                # The index presses the button over the grip, and the finder
                # lines up with the opposite eye above the lens.
                self.assertLess(grip[:,0].min(), shutter[:,0].min())
                self.assertGreater(grip[:,0].max(), shutter[:,0].max())
                self.assertLessEqual(shutter[:,1].min(), hi[1])
                self.assertGreater(shutter[:,1].max(), hi[1])
                self.assertGreater(points('Window')[:,1].min(), points('Lens')[:,1].max())
                self.assertGreater(points('Window')[:,0].min(), (hi[0]+lo[0])/2)

                # Each end moves with a different lug. Keep both embedded in
                # the case, with the front run rising and the side run returning.
                strap = points('Strap')
                rings = strap[:-2].reshape(-1, 4, 3)
                path = rings.mean(axis=1)
                ends = path[[0,-1]]
                self.assertTrue(((lo <= ends) & (ends <= hi)).all())
                self.assertTrue((np.diff(path[:22,1]) > 0).all())
                self.assertTrue((np.diff(path[-7:,2]) > 0).all())
                self.assertGreater(ends[0,0], (hi[0]+lo[0])/2)
                self.assertLess(ends[1,0], (hi[0]+lo[0])/2)

                # The animation moves the buckle with section 11. Each
                # piping tube must match its edge section for section.
                buckle = points('Buckle')
                center = (buckle.min(0)+buckle.max(0))/2
                self.assertEqual(np.linalg.norm(path-center, axis=1).argmin(), 11)
                width = np.linalg.norm(rings[:,3]-rings[:,2], axis=1)
                self.assertLess(np.linalg.norm(path[11]-center), width[11]/2)
                tubes = points('Piping').reshape(2, 8*len(path)+2, 3)
                for tube, edge in zip(tubes, (3, 2)):
                    seam = tube[:-2].reshape(-1, 8, 3).mean(axis=1)
                    gap = np.linalg.norm(seam-rings[:,edge], axis=1)
                    self.assertTrue((gap < width/4).all(), f'detached piping at edge {edge}')


if __name__ == '__main__':
    unittest.main()
