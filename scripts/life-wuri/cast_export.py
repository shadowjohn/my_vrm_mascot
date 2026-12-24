"""Check T poses from the rendered alpha channel. Package unmodified local assets."""
import hashlib
import json
import struct
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from PIL import Image

out = Path(__file__).resolve().parents[2]/'output'/'life-wuri'/'cast'
people = json.loads((out/'people.js').read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
models = {r['key']:r for r in json.loads((out/'manifest.json').read_bytes())}
checks = json.loads((out/'verify.json').read_bytes())
assert checks['matchingSets']==20 and not checks['failures']
for key,record in models.items():
    assert checks['files'][key]==record['sha256']


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def verify(person):
    num = str(person['id']).zfill(2)
    key = num+'-'+str(person['look'])
    vrm = out/'vrm'/(key+'.vrm')
    assert sha(vrm)==models[key]['sha256']
    # The orthographic camera has 11% padding in the larger dimension.
    lo,hi = np.asarray(models[key]['bounds'])
    mid = (lo+hi)/2
    px = 2304*.89/max(hi-lo)
    raw = vrm.read_bytes()
    doc = json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    skin = doc['skins'][0]
    acc = doc['accessors'][skin['inverseBindMatrices']]
    start = doc['bufferViews'][acc['bufferView']].get('byteOffset',0)+28+struct.unpack_from('<I',raw,12)[0]
    binds = np.frombuffer(raw,dtype='<f4',offset=start,count=16*52).reshape(52,16)
    rest = {doc['nodes'][i]['name']:-b[12:15] for i,b in zip(skin['joints'],binds)}
    data = {'base':key,'scale':px,'views':{},'palms':[]}
    for view in ('front','side','back'):
        path = out/'shape'/num/(view+'.png')
        with Image.open(path) as im:
            assert im.mode=='RGBA' and im.size==(2304,2304)
            alpha = im.getchannel('A')
            box = alpha.getbbox()
            assert box and min(*box[:2],2304-box[2],2304-box[3])>90
            assert abs((box[3]-box[1])-person['height']*.01*px)<3
            data['views'][view] = dict(bbox=box,sha256=sha(path))
            if view=='side':
                continue
            mask = np.asarray(alpha)>96
            arc = np.linspace(-1.28,1.65,1200)
            for hand,sign in [('left',1),('right',-1)]:
                wrist = rest[hand+'Hand']
                finger = rest[hand+'MiddleProximal']
                x = wrist[0]+(finger[0]-wrist[0])*(.045+.064*np.cos(arc))/.081
                y = wrist[1]+.064*person['height']/164.5*np.sin(arc)
                u = np.rint(1152+(1 if view=='front' else -1)*px*(x-mid[0])).astype(int)
                v = np.rint(1152-px*(y-mid[1])).astype(int)
                line = mask[v,u]
                cuts = np.flatnonzero(np.diff(line.astype(np.int8)))
                gaps = np.diff(arc[cuts])[1::2]*.064*px*person['height']/164.5
                assert not line[0] and not line[-1] and len(cuts)==10 and min(gaps)>6,(key,view,hand,cuts,gaps)
                data['palms'].append(dict(hand=hand,view=view,fingers=len(cuts)//2,gaps=gaps.round(2).tolist()))
    assert len({tuple(d['bbox'][1::2]) for d in data['views'].values()})==1
    return data


def package(name,files):
    target = out.parent/(name+'.zip')
    with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=2) as z:
        for f in files:
            z.write(f, f.relative_to(out))
    with ZipFile(target) as z:
        assert z.testzip() is None and len(z.namelist())==len(files)
    print(target.name,len(files),target.stat().st_size,sha(target))


report = [verify(p) for p in people]
print(len(report),'people, 20 aligned view sets, 80 five-finger arcs')
(out/'views.json').write_text(json.dumps(report,indent=1),encoding='utf-8')
package('wuri-20-views',sorted((out/'shape').glob('*/*.png'))+[out/'views.json',out/'people.js',out/'roster.jpg'])
core = [out/x for x in ('index.html','people.js','roster.jpg','portrait.jpg','manifest.json','verify.json')]
for dirname,ext in [('assets','js'),('vrm','vrm'),('portraits','jpg')]:
    core.extend(sorted((out/dirname).glob('*.'+ext)))
assert len(core)==186
package('wuri-20-wardrobe',core)
