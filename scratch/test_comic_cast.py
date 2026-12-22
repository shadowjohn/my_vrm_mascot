"""Check the rig, expressions and distinct meshes actually exported for the cast."""
import csv
import json
import struct
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SIGNATURES = {
    'hayama': {'SpikesLocks', 'WrenchSteel', 'Undercut'},
    'xiaohei': {'BeanieFold', 'ChinStubble', 'WorkwearOrange', 'WorkwearStrap'},
    'xiaomin': {'BuzzCut', 'RoundFrames', 'Hoodie', 'Drawstrings'},
    'damin': {'DaminFrames', 'SpikesLocks', 'WatchBand', 'WatchHands'},
    'mswei': {'BobCut', 'TriangleClip', 'Hoops', 'Blazer', 'Heels'},
    'abao': {'SilverFringe', 'SideBraid', 'GoldStuds', 'ToolPouch'},
    'second': {'BuzzCut', 'Hoodie', 'TangerinePocket', 'ZipperPull', 'TrouserCuffs'},
    'second-one': {'BuzzCut', 'RaglanShirt', 'GrapeSleeves', 'CrewNeck', 'TrouserCuffs'},
    'zhengwei': {'CapCrown', 'CapVisor', 'CapStrap', 'WorkwearBreastPocket', 'WorkwearFlap',
                 'CameraBody', 'CameraGrip', 'CameraLens', 'CameraStrap'},
    'xiaomi': {'Ponytail', 'Headband', 'CatClips', 'InnerEars', 'ClipStuds', 'PawChain',
               'Browline', 'ClearRim', 'Lenses', 'BearPlush', 'BearClasp', 'Hoodie',
               'HoodRib', 'SleeveCrease', 'Sleeve3wa', 'Shorts', 'ToeCaps'},
}


class ComicCast(unittest.TestCase):
    def setUp(self):
        with (ROOT/'docs/art/comic-cast-v1/proportions.csv').open(encoding='utf-8-sig') as table:
            self.cast = {row['id']: row for row in csv.DictReader(table)}

    def test_export(self):
        for actor, parts in SIGNATURES.items():
            with self.subTest(actor=actor):
                raw = (ROOT/'models'/(actor+'.vrm')).read_bytes()
                magic, version, size, length = struct.unpack_from('<4sIII', raw)
                self.assertEqual((magic, version, size), (b'glTF', 2, len(raw)))
                doc = json.loads(raw[20:20+length])
                vrm = doc['extensions']['VRMC_vrm']
                self.assertEqual(vrm['meta']['name'], '四格'+self.cast[actor]['name'])
                meshes = {m['name']:m for m in doc['meshes']}
                self.assertFalse(parts.difference(meshes))
                self.assertEqual('WrenchSteel' in meshes, actor == 'hayama')
                self.assertEqual('VRMC_springBone' in doc['extensions'], actor in ('hayama','xiaomi','abao','mswei'))
                self.assertEqual(len(vrm['humanoid']['humanBones']), 51)
                self.assertEqual(vrm['lookAt']['type'], 'expression')
                faces = vrm['expressions']
                for k in ('blink','happy','aa','ih','ou','ee','oh','lookUp','lookDown','lookLeft','lookRight'):
                    self.assertTrue(faces['preset'][k]['morphTargetBinds'])
                for k in ('focused','happyEyes','focusedEyes','happyBrow','focusedBrow','mouthHappy',
                          'mouthFocused','browLeft','browRight','browFurrow','browSurprise'):
                    self.assertTrue(faces['custom'][k]['morphTargetBinds'])
                tints = {m.get('extras',{}).get('hayamaTint') for m in doc['materials']}
                self.assertTrue({'hair','jacket'}.issubset(tints))
                for mesh, bound, expected in [('WorkwearSole','min',0),('Face','max',float(self.cast[actor]['relative_height'])/100)]:
                    pos = meshes[mesh]['primitives'][0]['attributes']['POSITION']
                    self.assertAlmostEqual(doc['accessors'][pos][bound][1],expected,places=5)
                skin = doc['skins'][0]
                def influences(attributes, key, dtype):
                    accessor = doc['accessors'][attributes[key]]
                    data = doc['bufferViews'][accessor['bufferView']]
                    return np.frombuffer(raw, dtype=dtype, count=4*accessor['count'],
                                         offset=28+length+data['byteOffset']).reshape(-1,4)

                for name, mesh in meshes.items():
                    attrs = mesh['primitives'][0]['attributes']
                    joints = influences(attrs, 'JOINTS_0', 'u1')
                    weights = influences(attrs, 'WEIGHTS_0', '<f4')
                    self.assertTrue((weights >= 0).all(), name)
                    self.assertTrue((joints < len(skin['joints'])).all(), name)
                    self.assertFalse(joints[weights == 0].any(), name)
                    np.testing.assert_allclose(weights.sum(axis=1), 1., atol=1e-6, err_msg=name)

                if actor in ('abao', 'mswei'):
                    self.assertIn('VRMC_springBone', doc['extensionsUsed'])
                    ext = doc['extensions']['VRMC_springBone']
                    self.assertEqual(ext['specVersion'], '1.0')
                    bones = [node['name'] for node in doc['nodes']]
                    guards = {bones[c['node']]: c['shape']['sphere'] for c in ext['colliders']}
                    self.assertEqual(set(guards), {'head', 'chest'})
                    self.assertAlmostEqual(guards['chest']['radius'], .09)
                    self.assertTrue(.16 < guards['head']['radius'] < .18)
                    self.assertEqual(ext['colliderGroups'][0]['colliders'], [0, 1])
                    expected = {
                        'abao': {'HairBangs': [2.4], 'HairSweep': [2.0], 'HairCurl': [1.25],
                                 'HairFlick': [1.4], 'HairBraid': [1.05, 1.4]},
                        'mswei': {'HairBangs': [2.2], 'HairSweep': [2.5], 'HairBobRight': [1.4],
                                  'HairBobLeft': [1.5], 'HairNape': [1.9]},
                    }[actor]
                    self.assertEqual(len(ext['springs']), len(expected))
                    self.assertEqual({s['name'] for s in ext['springs']}, set(expected))
                    def weight(mesh, bone):
                        a = meshes[mesh]['primitives'][0]['attributes']
                        index = skin['joints'].index(bones.index(bone))
                        return (influences(a,'WEIGHTS_0','<f4') *
                                (influences(a,'JOINTS_0','u1') == index)).sum(axis=1)
                    for chain in ext['springs']:
                        name = chain['name']
                        self.assertEqual(chain['colliderGroups'], [0])
                        nodes = chain['joints']
                        self.assertEqual([j['stiffness'] for j in nodes[:-1]], expected[name])
                        self.assertEqual(bones[nodes[0]['node']], name)
                        for parent, child in zip(nodes, nodes[1:]):
                            self.assertIn(child['node'], doc['nodes'][parent['node']]['children'])
                            self.assertEqual(parent['gravityPower'], 0.)
                            self.assertGreater(parent['dragForce'], 0.)
                            self.assertLess(parent['dragForce'], 1.)
                            self.assertGreater(parent['hitRadius'], 0.)
                        if name == 'HairBraid':
                            self.assertEqual([bones[j['node']] for j in nodes],
                                             ['HairBraid','HairTassel','HairTasselTip'])
                            self.assertEqual(nodes[0]['hitRadius'], .012)
                    targets = (('SilverFringe','HairBangs'), ('SilverFringe','HairSweep'),
                               ('SilverWaves','HairCurl'), ('SilverWaves','HairFlick'),
                               ('SideBraid','HairBraid'), ('BraidTail','HairTassel')) if actor == 'abao' else (
                               ('BobLocks','HairBangs'), ('BobLocks','HairSweep'),
                               ('BobCut','HairBobRight'), ('BobCut','HairBobLeft'), ('BobCut','HairNape'))
                    for mesh, bone in targets:
                        w = weight(mesh, bone)
                        self.assertGreater(w.max(), .98, bone)
                        for lo, hi in ((.2, .4), (.6, .8)):
                            self.assertTrue(((w > lo) & (w < hi)).any(), bone)
                    if actor == 'abao':
                        np.testing.assert_allclose(weight('OrangeTie','HairBraid'), 1.)
                        for bone in ('HairBraid','HairTassel'):
                            self.assertFalse(weight('ToolPouch',bone).any())

                view = doc['bufferViews'][doc['accessors'][skin['inverseBindMatrices']]['bufferView']]
                matrices = np.frombuffer(raw,dtype='<f4',count=16*len(skin['joints']),
                                         offset=28+length+view['byteOffset']).reshape(-1,4,4)
                parents = {i:j for j,n in enumerate(doc['nodes']) for i in n.get('children',[])}
                for i,node in enumerate(skin['joints']):
                    p = np.zeros(3)
                    while node is not None:
                        p += doc['nodes'][node]['translation']
                        node = parents.get(node)
                    np.testing.assert_allclose(p, -matrices[i,3,:3], atol=1e-6)

                if actor in ('mswei', 'abao', 'second', 'second-one', 'zhengwei', 'xiaomi'):
                    row = self.cast[actor]
                    height = float(row['relative_height'])/100
                    def bounds(name, key):
                        pos = meshes[name]['primitives'][0]['attributes']['POSITION']
                        return np.array(doc['accessors'][pos][key])/height
                    def joint(name):
                        node = vrm['humanoid']['humanBones'][name]['node']
                        return -matrices[skin['joints'].index(node),3,:3]/height
                    self.assertAlmostEqual(1/(1-bounds('Face','min')[1]), float(row['heads']), places=3)
                    for side in ('left','right'):
                        self.assertAlmostEqual(joint(side+'LowerLeg')[1], float(row['knee_height_over_H']), places=5)
                        reach = abs(joint(side+'Hand')[0]-joint(side+'UpperArm')[0])
                        self.assertAlmostEqual(reach, float(row['shoulder_to_wrist_over_H']), places=5)
                    # The VRM faces +Z. Actor left is positive X in the bind pose.
                    if actor == 'abao':
                        self.assertGreater(bounds('SideBraid','min')[0],0)
                        self.assertLess(bounds('ToolPouch','max')[0],0)
                    if actor == 'mswei':
                        self.assertGreater(bounds('TriangleClip','min')[0],0)
                    if actor == 'xiaomi':
                        self.assertAlmostEqual(height,159/170)
                        # Preserve a long visible leg below the shorts and keep
                        # the dropped hoodie loose without widening the torso.
                        leg = bounds('Turnups','min')[1]-bounds('Socks','max')[1]
                        self.assertGreater(leg,.17)
                        self.assertAlmostEqual(joint('leftFoot')[1],.055,places=5)
                        self.assertAlmostEqual(bounds('WorkwearSole','min')[1],0,places=5)
                        coat = bounds('Hoodie','max')[0]-bounds('Hoodie','min')[0]
                        self.assertTrue(.33 < coat < .38)
                        self.assertGreater(bounds('Sleeve3wa','min')[0],0)
                        self.assertGreater(bounds('CatClips','max')[1],1)
                    if actor == 'second-one':
                        self.assertNotIn('Hoodie', meshes)


if __name__ == '__main__':
    unittest.main()
