"""Measure the exported long-proportion VRMs in their actual T-poses."""
import csv
import json
import struct
import unittest

import numpy as np

if __package__:
    from .test_comic_cast import ROOT, SIGNATURES
else:
    from test_comic_cast import ROOT, SIGNATURES


HEADS = {'hayama': 7, 'xiaohei': 7, 'xiaomin': 7, 'damin': 7,
         'mswei': 6, 'abao': 7, 'second': 5.5, 'second-one': 5.5, 'zhengwei': 7, 'xiaomi': 6}


class Export:
    def __init__(self, path):
        self.raw = path.read_bytes()
        length = struct.unpack_from('<I', self.raw, 12)[0]
        self.start = 28 + length
        self.doc = json.loads(self.raw[20:20+length])
        self.vrm = self.doc['extensions']['VRMC_vrm']
        self.bones = {k: b['node'] for k, b in self.vrm['humanoid']['humanBones'].items()}
        self.skin = self.doc['skins'][0]
        self.parts = {m['name']: m['primitives'][0]['attributes'] for m in self.doc['meshes']}
        self.parents = {c: i for i, node in enumerate(self.doc['nodes']) for c in node.get('children', [])}

    def array(self, index):
        acc = self.doc['accessors'][index]
        view = self.doc['bufferViews'][acc['bufferView']]
        size = {'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[acc['type']]
        kind = {5121: 'u1', 5123: '<u2', 5126: '<f4'}[acc['componentType']]
        offset = self.start + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        return np.frombuffer(self.raw, kind, size*acc['count'], offset).reshape(-1, size)

    def position(self, node):
        # The generator exports translation-only rest nodes. Reconstruct each
        # joint independently of the inverse matrices being checked.
        pos = np.zeros(3)
        while node is not None:
            pos += self.doc['nodes'][node]['translation']
            node = self.parents.get(node)
        return pos


class ComicTall(unittest.TestCase):
    def test_zhengwei_camera(self):
        for filename in ('zhengwei.vrm', 'zhengwei-tall.vrm'):
            model = Export(ROOT/'models'/filename)
            def points(part):
                return model.array(model.parts[part]['POSITION'])
            lens = points('CameraLens')
            # In spine bind space the knees peak at .473 / .599 H during
            # standardRun. Keep the case above them and between the Q fists.
            case = points('CameraBody')
            self.assertGreater(case[:,1].min(), .605 if '-tall' in filename else .478)
            self.assertLess(np.abs(case[:,0]).max(), .106)
            self.assertAlmostEqual(np.ptp(lens[:,0]), np.ptp(lens[:,1]), places=6)
            self.assertGreater(lens[:,2].min(), case[:,2].max())
            self.assertLess(points('CameraGrip')[:,0].mean(), lens[:,0].mean())
            self.assertGreater(points('CapVisor')[:,2].max(), points('Face')[:,2].max())
            self.assertGreater(points('CapVisor')[:,1].min(), points('Brows')[:,1].max())
            spine = model.skin['joints'].index(model.bones['spine'])
            for part in ('CameraBody', 'CameraGrip', 'CameraLens', 'CameraDial'):
                attr = model.parts[part]
                self.assertTrue((model.array(attr['JOINTS_0'])[:,0] == spine).all())
                self.assertTrue((model.array(attr['WEIGHTS_0'])[:,0] == 1).all())

    def test_xiaomi(self):
        for filename in ('xiaomi.vrm', 'xiaomi-tall.vrm'):
            with self.subTest(filename=filename):
                model = Export(ROOT/'models'/filename)
                meshes = {m['name']:m for m in model.doc['meshes']}
                nodes = model.doc['nodes']
                self.assertIn('VRMC_springBone',model.doc['extensionsUsed'])
                springs = model.doc['extensions']['VRMC_springBone']['springs']
                chains = {s['name']:[j['node'] for j in s['joints']] for s in springs}
                self.assertEqual(set(chains),{'HairPony','BearSwing'})
                # A disconnected spring can exist without moving any vertices.
                for part, parent, pivots in [('Ponytail','head',['HairPony','HairTip']),
                                             ('BearPlush','hips',['BearSwing'])]:
                    chain = chains[pivots[0]]
                    self.assertEqual([nodes[n]['name'] for n in chain[:-1]],pivots)
                    attrs = model.parts[part]
                    idx, weights = (model.array(attrs[k]) for k in ('JOINTS_0','WEIGHTS_0'))
                    active = {model.skin['joints'][i] for i in np.unique(idx[weights>0])}
                    self.assertTrue(set(chain[:-1]).issubset(active),part)
                    self.assertEqual([model.parents[n] for n in chain],[model.bones[parent],*chain[:-1]])
                    self.assertGreater(np.linalg.norm(nodes[chain[-1]]['translation']),0)

                self.assertGreater(model.array(model.parts['Sleeve3wa']['POSITION'])[:,0].min(),0)
                self.check_texture(model,meshes['Sleeve3wa'],wide=True)
                for part in ('Lenses','ClearRim'):
                    mat = model.doc['materials'][meshes[part]['primitives'][0]['material']]
                    self.assertEqual(mat['alphaMode'],'BLEND')
                    self.assertTrue(0 < mat['pbrMetallicRoughness']['baseColorFactor'][3] < 1)
                # The swinging clasp must clear the shorts during a high knee lift.
                ext = model.doc['extensions']['VRMC_springBone']
                bear = next(s for s in springs if s['name']=='BearSwing')
                group = ext['colliderGroups'][bear['colliderGroups'][0]]
                collider = ext['colliders'][group['colliders'][0]]
                self.assertEqual(collider['node'],model.bones['leftUpperLeg'])
                self.assertGreater(collider['shape']['capsule']['radius'],0)
                self.assertGreater(bear['joints'][0]['hitRadius'],0)
                self.assertEqual(model.vrm['expressions']['custom']['happyEyes']['overrideLookAt'],'blend')
                self.check_expression(model,'preset','surprised')
                for key in ('surprisedEyes','surprisedBrow','mouthSurprised','mouthClosed'):
                    self.check_expression(model,'custom',key)

    def test_exports(self):
        with (ROOT/'docs/art/comic-cast-v1/proportions.csv').open(encoding='utf-8-sig') as table:
            cast = {row['id']: row for row in csv.DictReader(table)}
        for actor, heads in HEADS.items():
            with self.subTest(actor=actor):
                model = Export(ROOT/'models'/(actor+'-tall.vrm'))
                self.assertEqual(model.vrm['meta']['name'], f"四格{cast[actor]['name']}・{heads}頭身")
                self.assertFalse(SIGNATURES[actor].difference(model.parts))
                self.check_proportions(model, float(cast[actor]['relative_height'])/100, heads)
                self.check_nose(model, heads)
                self.check_portrait(model, actor)
                self.check_skin(model, actor)
                self.check_expressions(model)

    def test_fitted_jackets(self):
        depths = {}
        for actor, coat, shirt in [('mswei','Blazer','Blouse'),
                                   ('abao','WorkwearCanvas','WorkwearCotton')]:
            model = Export(ROOT/'models'/(actor+'-tall.vrm'))
            peak = model.position(model.bones['chest'])[1]-.025
            depths[actor] = []
            for side in (-1,1):
                for part in (coat,shirt):
                    p = model.array(model.parts[part]['POSITION'])
                    strip = p[abs(p[:,0]-.035*side)<.012]
                    lower, front, upper = [strip[abs(strip[:,1]-y)<.016,2].max()
                                           for y in (peak-.07,peak,peak+.065)]
                    clearance = .012 if actor == 'abao' else .014
                    self.assertGreater(front,max(lower,upper)+clearance,part)
                    if part==coat:
                        depths[actor].append(front)
                    else:
                        self.assertLess(front,depths[actor][-1],part)
        # Abao wears a looser, relaxed denim jacket so her coat still clears Ms. Wei without a tight cinch.
        self.assertGreater(min(depths['abao']),max(depths['mswei'])+.004)

    def test_torso_shapes(self):
        keys = {'torsoBreath','torsoReach','torsoRise','torsoFall'}
        for actor in HEADS:
            model = Export(ROOT/'models'/(actor+'-tall.vrm'))
            custom = model.vrm['expressions']['custom']
            if actor not in ('mswei','abao','xiaomi'):
                self.assertFalse(keys.intersection(custom))
                continue
            if actor == 'xiaomi':
                expected = {'Hoodie','Hood','HoodRib','Drawstrings','Eyelets','Aglets',
                            'ZipTape','ZipTeeth','HoodStitches','BlackTop','Pockets'}
            elif actor == 'mswei':
                expected = {'Blazer','Blouse','Placket','Lapels','Collar','CollarLine','WorkwearSeam'}
            else:
                expected = {'Workwear'+name for name in
                            'Canvas PleatShade PleatLight Cotton Rib Stitch Fold Ink Snap'.split()}
            trunk = [model.skin['joints'].index(model.bones[b]) for b in ('hips','spine','chest')]
            for key in keys:
                parts = set()
                for bind in custom[key]['morphTargetBinds']:
                    mesh = model.doc['meshes'][model.doc['nodes'][bind['node']]['mesh']]
                    parts.add(mesh['name'])
                    prim = mesh['primitives'][0]
                    attrs = prim['attributes']
                    target = prim['targets'][bind['index']]
                    self.assertEqual(mesh['weights'][bind['index']],0)
                    pos = model.array(attrs['POSITION'])
                    delta = model.array(target['POSITION'])
                    self.assertEqual(delta.shape,pos.shape)
                    self.assertTrue(np.isfinite(delta).all() and delta.any())
                    self.assertLess(np.linalg.norm(delta,axis=1).max(),.008)
                    normal = model.array(attrs['NORMAL'])+model.array(target['NORMAL'])
                    np.testing.assert_allclose(np.linalg.norm(normal,axis=1),1,atol=1e-5)
                    # The sleeves share materials with the torso, but are pinned.
                    joints = model.array(attrs['JOINTS_0'])
                    arm = (~np.isin(joints,trunk) & (model.array(attrs['WEIGHTS_0'])>0)).any(axis=1)
                    # Test the hem in the actor's bind space, including Xiaomi's shorter rig.
                    hem = .55 * (159/170 if actor == 'xiaomi' else 1.)
                    self.assertFalse(delta[arm | (pos[:,2]<0) | (pos[:,1]<hem)].any())
                    if key=='torsoReach':
                        self.assertFalse(delta[pos[:,0]>.023].any())
                    elif key=='torsoBreath':
                        self.assertTrue((delta[:,2]>=0).all())
                    elif key=='torsoRise':
                        self.assertTrue((delta[:,1]>=0).all())
                    else:
                        self.assertTrue((delta[:,1]<=0).all())
                if actor == 'xiaomi':
                    self.assertTrue({'Hoodie','BlackTop'} <= parts <= expected, (key,parts))
                else:
                    self.assertEqual(parts,expected)

    def test_jacket_details_follow_fitted_height(self):
        for actor, detail, joint in [('mswei','Waistband','spine'), ('mswei','Buckle','spine'),
                                     ('abao','WorkwearStitch','chest')]:
            model = Export(ROOT/'models'/(actor+'-tall.vrm'))
            attrs = model.parts[detail]
            j = model.skin['joints'].index(model.bones[joint])
            w = np.where(model.array(attrs['JOINTS_0'])==j,model.array(attrs['WEIGHTS_0']),0).sum(axis=1)
            if actor=='abao':
                x,y,z = model.array(attrs['POSITION']).T
                # The piping at the bottom of the raised chest pockets.
                patch = (abs(x)>.034)&(abs(x)<.075)&(y>.63)&(y<.65)&(z>.045)
                self.assertTrue(patch.any())
                self.assertGreater(w[patch].min(),.35)
            else:
                self.assertGreater(w.min(),.09)
                self.assertGreater(np.ptp(w),.1)

    def check_texture(self, model, mesh, wide=False):
        prim = mesh['primitives'][0]
        uv = model.array(prim['attributes']['TEXCOORD_0'])
        self.assertEqual(len(uv),len(model.array(prim['attributes']['POSITION'])))
        self.assertTrue(((uv>=0)&(uv<=1)).all(),mesh['name'])
        if wide:
            self.assertTrue((np.ptp(uv,axis=0) > .5).all(),mesh['name'])
        mat = model.doc['materials'][prim['material']]
        tex = mat['pbrMetallicRoughness']['baseColorTexture']
        self.assertEqual(tex,mat['extensions']['VRMC_materials_mtoon']['shadeMultiplyTexture'])
        image = model.doc['images'][model.doc['textures'][tex['index']]['source']]
        start = model.start+model.doc['bufferViews'][image['bufferView']]['byteOffset']
        self.assertEqual(model.raw[start:start+8],b'\x89PNG\r\n\x1a\n')
        return mat

    def check_portrait(self, model, actor):
        # Compare the orbital wall to the brow and cheek on the actual face.
        # Exclude the detached eye meshes, nose and fringe from the measurement.
        face = model.array(model.parts['Face']['POSITION'])
        height = np.ptp(face[:,1])
        front = face[face[:,2] > 0]/height
        down = front[:,1].max()-front[:,1]
        def depth(x, y):
            nearest = np.argmin((front[:,0]-x)**2+(down-y)**2)
            return front[nearest,2]
        socket = depth(.17,.53)
        self.assertLess(socket+.012, min(depth(.17,.41),depth(.17,.667)))
        self.assertGreater(depth(0,.79),depth(0,.86)+.008)

        meshes = {m['name']:m for m in model.doc['meshes']}
        painted = ['Face','Pupils']
        hair = {'mswei': ['BobLocks','BobEnds'], 'xiaomi': ['Fringe','Ponytail'],
                'abao': ['SilverFringe','SilverWaves','SideBraid']}.get(actor, [])
        if actor in ('mswei','abao','xiaomi'):
            painted.extend(['Sclera','LipBase'])
            self.assertIn('blink', meshes['LidCrease']['extras']['targetNames'])
        for name in painted+hair:
            mat = self.check_texture(model,meshes[name],wide=name in hair)
            if name in hair:
                self.assertEqual(mat['extras']['hayamaTint'],'hair')

        # The inner edge of the lip roll should stay welded to the ink even
        # when the mouth is wide open or pursed.
        def pose(name, key):
            mesh = meshes[name]
            prim = mesh['primitives'][0]
            points = model.array(prim['attributes']['POSITION'])
            if key is not None:
                slot = mesh['extras']['targetNames'].index(key)
                points = points+model.array(prim['targets'][slot]['POSITION'])
            return points
        keys = [None,'mouthHappy','mouthFocused','aa','ih','ou','ee','oh']
        if actor == 'xiaomi':
            keys += ['mouthClosed','mouthSurprised']
        for key in keys:
            lower = pose('LowerLip',key).reshape(5,-1,3)[0]
            upper = pose('UpperLip',key).reshape(5,-1,3)[-1]
            lip = pose('LipBase',key).reshape(8,-1,3)
            n = len(lower)
            self.assertTrue(np.array_equal(lip[0,:n],lower),key)
            self.assertTrue(np.array_equal(lip[0,lip.shape[1]//2:][:n],upper[::-1]),key)
            # Xiaomi's rest mouth is an open smile. Compare her closed-lip pose here.
            if key == ('mouthClosed' if actor == 'xiaomi' else None):
                mid = lip[:,n//2,2]
                if actor in ('mswei','abao','xiaomi'):
                    # Soft oval-V lips and jaw on the three beautified tall women.
                    roll_max = .0011
                    self.assertTrue(.00025 < (mid.max()-mid[0])/height < roll_max)
                    center = lip[abs(lip[...,0]) < .01*height]
                    self.assertTrue(.027 < np.ptp(center[:,1])/height < .036)
                    ring = abs(face[:,1]-face[:,1].min()-.1*height) < .009*height
                    low = .40 if actor == 'xiaomi' else .46
                    self.assertTrue(low < np.ptp(face[ring,0])/height < .56)
                else:
                    self.assertGreater(mid.max(),mid[0]+height*.0004)
                self.assertLess(mid[-1],mid[0])

    def check_nose(self, model, heads):
        # Measure the visible projection beyond the cheeks in head units.
        # A flat decal or a detached nose would pass a mesh-name check.
        face = model.array(model.parts['Face']['POSITION'])
        nose = model.array(model.parts['Nose']['POSITION'])
        head = np.ptp(face[:, 1])
        tip = nose[nose[:, 2].argmax()]
        reach = (tip[2]-face[:, 2].max())/head
        span = np.ptp(nose[:, 1])/head
        if heads == 5.5:
            self.assertTrue(.04 < reach < .065 and .16 < span < .21)
        else:
            self.assertTrue(.065 < reach < .11 and .22 < span < .29)
        self.assertLess(abs(tip[0]), .01*head)
        self.assertLess(nose[:, 2].min(), face[:, 2].max())
        mouth = model.array(model.parts['UpperLip']['POSITION'])
        self.assertGreater(nose[:, 1].min(), mouth[:, 1].max())
        lip = next(m for m in model.doc['meshes'] if m['name'] == 'UpperLip')
        for key, target in zip(lip['extras']['targetNames'], lip['primitives'][0]['targets']):
            shape = mouth + model.array(target['POSITION'])
            center = shape[abs(shape[:, 0]) < .04*head]
            self.assertGreater(nose[:, 1].min()-center[:, 1].max(), .018*head, key)
        for name in ('Nose', 'NoseLine'):
            attrs = model.parts[name]
            joints = model.array(attrs['JOINTS_0'])
            weights = model.array(attrs['WEIGHTS_0'])
            self.assertTrue((joints[weights > 0] == model.skin['joints'].index(model.bones['head'])).all())

    def check_proportions(self, model, height, heads):
        # Measure the vertex data, excluding hair, hats and accessories.
        face_y = model.array(model.parts['Face']['POSITION'])[:, 1]
        self.assertAlmostEqual(face_y.max(), height, places=5)
        self.assertAlmostEqual(height/np.ptp(face_y), heads, places=3)
        hands = model.array(model.parts['WorkwearSkin']['POSITION'])[:, 0]/height
        sole = model.parts['WorkwearSole']
        points = model.array(sole['POSITION'])/height
        joints, weights = (model.array(sole[k]) for k in ('JOINTS_0', 'WEIGHTS_0'))
        for side, sign in (('left', 1), ('right', -1)):
            def joint(name):
                return model.position(model.bones[side+name])/height

            # Some outfits use the sole material on the belt as well.
            foot = model.skin['joints'].index(model.bones[side+'Foot'])
            shoe = points[((joints == foot) & (weights > 0)).any(axis=1)]
            self.assertTrue(len(shoe), side)
            self.assertAlmostEqual(shoe[:, 1].min(), 0, places=5)
            self.assertTrue(.09 < np.ptp(shoe[:, 2]) < .21, side+' shoe')
            self.assertTrue(.37 < joint('UpperLeg')[1] < .56, side+' thigh')
            self.assertTrue(.17 < joint('LowerLeg')[1] < .33, side+' knee')
            wrist = joint('Hand')[0]*sign
            self.assertTrue(.24 < wrist-joint('UpperArm')[0]*sign < .40, side+' reach')
            self.assertTrue(.065 < (sign*hands).max()-wrist < .14, side+' hand')

    def check_skin(self, model, actor):
        self.assertEqual(len(model.bones), 51)
        joints = model.skin['joints']
        inverse = model.array(model.skin['inverseBindMatrices']).reshape(-1, 4, 4)
        for i, node in enumerate(joints):
            expected = np.eye(4)
            expected[3, :3] = -model.position(node)
            np.testing.assert_allclose(inverse[i], expected, atol=1e-6)
        active = set()
        for name, attrs in model.parts.items():
            idx, weights = (model.array(attrs[k]) for k in ('JOINTS_0', 'WEIGHTS_0'))
            self.assertTrue((weights >= 0).all() and (idx < len(joints)).all(), name)
            self.assertFalse(idx[weights == 0].any(), name)
            np.testing.assert_allclose(weights.sum(axis=1), 1, atol=1e-6, err_msg=name)
            active.update(joints[i] for i in np.unique(idx[weights > 0]))
            if name == 'SideBraid':
                # The plait starts behind the ear and ends inside the tie.
                p = model.array(attrs['POSITION'])
                tie = model.array(model.parts['OrangeTie']['POSITION'])
                head = joints.index(model.bones['head'])
                chest = joints.index(model.bones['chest'])
                joint_names = [model.doc['nodes'][node]['name'] for node in joints]
                self.assertIn('HairBraid',joint_names)
                braid = joint_names.index('HairBraid')
                self.assertEqual(set(idx[weights > 0]),{head,chest,braid})
                self.assertTrue(((weights>0).sum(axis=1)==2).any())
                for vertex, joint in [(p[:,1].argmax(),head),(p[:,1].argmin(),braid)]:
                    self.assertEqual(idx[vertex,weights[vertex].argmax()],joint)
                # Each section is woven as one unit. Adjacent strands should
                # never pull apart when the chest and head rotate separately.
                for values in (idx, weights):
                    first,second,third = np.split(values,3)
                    np.testing.assert_array_equal(first,second)
                    np.testing.assert_array_equal(first,third)
                end = p[p[:,1] < tie[:,1].max()]
                self.assertTrue(len(end))
                self.assertTrue(((end.mean(axis=0) >= tie.min(axis=0)) &
                                 (end.mean(axis=0) <= tie.max(axis=0))).all())
        for side in ('left', 'right'):
            for finger in ('Thumb', 'Index', 'Middle', 'Ring', 'Little'):
                segments = ('Metacarpal', 'Proximal', 'Distal') if finger == 'Thumb' else (
                    'Proximal', 'Intermediate', 'Distal')
                parent = model.bones[side+'Hand']
                for segment in segments:
                    name = side+finger+segment
                    child = model.bones[name]
                    self.assertEqual(model.parents[child], parent, name)
                    self.assertIn(child, active, name)
                    parent = child
        if actor == 'hayama':
            springs = model.doc['extensions']['VRMC_springBone']['springs']
            pivots = {s['joints'][0]['node'] for s in springs}
            self.assertEqual(len(pivots), 7)
            self.assertTrue(pivots.issubset(active))
            for node in pivots:
                self.assertEqual(model.parents[node], model.bones['head'])
        elif actor in ('mswei','abao'):
            self.check_hair(model,actor,active)
        elif actor == 'xiaomi':
            self.assertIn('VRMC_springBone',model.doc['extensions'])
        else:
            self.assertNotIn('VRMC_springBone',model.doc['extensions'])

    def check_hair(self, model, actor, active):
        self.assertIn('VRMC_springBone',model.doc['extensionsUsed'])
        ext = model.doc['extensions']['VRMC_springBone']
        nodes = model.doc['nodes']
        names = [node['name'] for node in nodes]
        chains = {s['name']:s for s in ext['springs']}
        self.assertEqual(len(chains),7 if actor=='mswei' else 5)
        for name, chain in chains.items():
            parent = model.bones['chest' if name=='HairBraid' else 'head']
            self.assertEqual(len(chain['joints']),3 if name=='HairBraid' else 2)
            for joint in chain['joints'][:-1]:
                node = joint['node']
                self.assertEqual(model.parents[node],parent)
                self.assertIn(node,active)
                self.assertGreater(joint['stiffness'],0)
                self.assertTrue(0 < joint['dragForce'] < 1)
                self.assertEqual(joint['gravityPower'],0)
                parent = node
            tip = chain['joints'][-1]['node']
            self.assertEqual(model.parents[tip],parent)
            self.assertGreater(np.linalg.norm(nodes[tip]['translation']),.01)

        def influences(part):
            attrs = model.parts[part]
            idx, weights = (model.array(attrs[k]) for k in ('JOINTS_0','WEIGHTS_0'))
            return {names[model.skin['joints'][i]] for i in np.unique(idx[weights>0])}

        self.assertEqual(influences('Face'),{'head'})
        fringe = 'BobLocks' if actor=='mswei' else 'SilverFringe'
        self.assertEqual(influences(fringe),{'head','HairBangs','HairSweep'})
        if actor=='mswei':
            self.assertEqual(influences('BobEnds'),{'head','HairBobLeft','HairBobRight',
                                                   'HairFlipLeft','HairFlipRight','HairNape'})
            for part in ('TriangleClip','ClipEdge','BobCut'):
                self.assertEqual(influences(part),{'head'})
        else:
            self.assertEqual(influences('OrangeTie'),{'HairBraid'})
            self.assertEqual(influences('BraidTail'),{'HairBraid','HairTassel'})
            self.assertEqual(influences('SilverWaves'),{'head','HairSweep','HairCurl','HairFlick'})
            chain = chains['HairBraid']
            for joint in chain['joints'][:-1]:
                self.assertGreater(joint['hitRadius'],0)
            group = ext['colliderGroups'][chain['colliderGroups'][0]]
            self.assertEqual(len(group['colliders']),2)
            tie = model.array(model.parts['OrangeTie']['POSITION'])
            pivot = model.position(chain['joints'][1]['node'])
            np.testing.assert_allclose(tie.mean(axis=0),pivot,atol=.0004)
            # The collision spheres are at the ends of the two segments.
            # Rest pose must be clear of the coat but close enough for contact.
            for joint, end in zip(chain['joints'],chain['joints'][1:]):
                gaps = []
                for index in group['colliders']:
                    collider = ext['colliders'][index]
                    self.assertEqual(collider['node'],model.bones['chest'])
                    capsule = collider['shape']['capsule']
                    axis = np.array(capsule['tail'])-capsule['offset']
                    p = model.position(end['node'])-model.position(collider['node'])-capsule['offset']
                    t = np.clip(p@axis/(axis@axis),0,1)
                    gaps.append(np.linalg.norm(p-axis*t)-capsule['radius']-joint['hitRadius'])
                self.assertTrue(0 < min(gaps) < .003,gaps)

    def check_expressions(self, model):
        self.assertEqual(model.vrm['lookAt']['type'], 'expression')
        for group, keys in (
            ('preset', 'blink happy aa ih ou ee oh lookLeft lookRight lookUp lookDown'),
            ('custom', 'focused happyEyes focusedEyes happyBrow focusedBrow mouthHappy '
                       'mouthFocused browLeft browRight browFurrow browSurprise'),
        ):
            for key in keys.split():
                self.check_expression(model,group,key)

    def check_expression(self, model, group, key):
        binds = model.vrm['expressions'][group][key]['morphTargetBinds']
        self.assertTrue(binds, key)
        for bind in binds:
            mesh = model.doc['meshes'][model.doc['nodes'][bind['node']]['mesh']]
            target = mesh['primitives'][0]['targets'][bind['index']]
            delta = model.array(target['POSITION'])
            self.assertTrue(np.isfinite(delta).all() and delta.any(), key)


if __name__ == '__main__':
    unittest.main()
