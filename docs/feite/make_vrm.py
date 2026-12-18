import json, struct

src = '/home/hatch/workspace/vrm-cast/feite/feite.glb'
dst = '/home/hatch/workspace/vrm-cast/feite/feite.vrm'
data = open(src, 'rb').read()
magic, ver, length = struct.unpack('<III', data[:12])
clen, ctype = struct.unpack('<II', data[12:20])
gltf = json.loads(data[20:20+clen])
rest = data[20+clen:]

nodes = gltf['nodes']
by_name = {n.get('name'): i for i, n in enumerate(nodes)}
human = ['hips','spine','chest','neck','head',
 'leftShoulder','leftUpperArm','leftLowerArm','leftHand',
 'rightShoulder','rightUpperArm','rightLowerArm','rightHand',
 'leftUpperLeg','leftLowerLeg','leftFoot',
 'rightUpperLeg','rightLowerLeg','rightFoot']
missing = [h for h in human if h not in by_name]
assert not missing, f'missing bones {missing}'
human_bones = {h: {'node': by_name[h]} for h in human}

gltf.setdefault('extensionsUsed', [])
if 'VRMC_vrm' not in gltf['extensionsUsed']:
    gltf['extensionsUsed'].append('VRMC_vrm')
gltf.setdefault('extensions', {})['VRMC_vrm'] = {
    'specVersion': '1.0',
    'meta': {
        'name': '菲特 Feite',
        'version': '0.1.0',
        'authors': ['Muse (小咪)'],
        'licenseUrl': 'https://vrm.dev/licenses/1.0/',
        'avatarPermission': 'onlyAuthor',
        'allowExcessivelyViolentUsage': False,
        'allowExcessivelySexualUsage': False,
        'commercialUsage': 'personalNonProfit',
        'allowPoliticalOrReligiousUsage': False,
        'allowAntisocialOrHateUsage': False,
        'creditNotation': 'unnecessary',
        'allowRedistribution': False,
        'modification': 'prohibited',
    },
    'humanoid': {'humanBones': human_bones},
    'firstPerson': {'meshAnnotations': []},
    'lookAt': {'offsetFromHeadBone': [0, 0.06, 0], 'type': 'bone'},
    'expressions': {'preset': {}},
}
gltf['asset']['generator'] = 'Muse Feite builder (Blender + VRMC_vrm injection)'

js = json.dumps(gltf, ensure_ascii=False).encode('utf-8')
js += b' ' * ((4 - len(js) % 4) % 4)
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + len(rest))
out += struct.pack('<II', len(js), 0x4E4F534A) + js + rest
open(dst, 'wb').write(out)
print('WROTE', dst, len(out), 'bytes; bones ok')
