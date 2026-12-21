"""Run inside an isolated Blender process after the offline player's QA."""
import hashlib
import json
import re
import struct
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

assert bpy.app.background
base = Path(__file__).resolve().parents[3]
root = base / 'output/rebuild-abao-v2.1/traces'
source = base / 'models/abao-tall-v2.1.vrm'
raw = source.read_bytes()
meta = json.loads((root/'trace.json').read_text(encoding='utf8'))
assert meta['model'] == hashlib.sha256(raw).hexdigest()
assert meta['html'] == hashlib.sha256((root.parent / 'Abao-Multiview.html').read_bytes()).hexdigest()
size = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20+size])
assert len(doc['skins']) == 1
ids = doc['skins'][0]['joints']
names = [doc['nodes'][j]['name'] for j in ids]
assert [re.sub(r'[^\w.-]', '', s) for s in names] == [re.sub(r'[^\w.-]', '', s) for s in meta['joints']]
matrices = np.fromfile(root/'skin.bin', dtype='<f4').reshape(meta['samples'], len(names), 4, 4).transpose(0,1,3,2)

def array(i):
    access = doc['accessors'][i]
    view = doc['bufferViews'][access['bufferView']]
    dtype = {5126:'<f4', 5121:'u1', 5123:'<u2', 5125:'<u4'}[access['componentType']]
    count = {'VEC3':3, 'VEC4':4, 'SCALAR':1}[access['type']]
    assert view.get('byteStride',count*np.dtype(dtype).itemsize) == count*np.dtype(dtype).itemsize
    start = 28+size+view.get('byteOffset',0)+access.get('byteOffset',0)
    return np.frombuffer(raw,dtype=dtype,offset=start,count=count*access['count']).reshape(-1,count)

def build(slices):
    vs, fs, js, ws = [], [], [], []
    offset = 0
    for v,f,j,w in slices:
        ids, picked = np.unique(f, return_inverse=True)
        vs.append(v[ids])
        fs.append(picked.reshape(-1,3)+offset)
        js.append(j[ids])
        ws.append(w[ids])
        offset += len(ids)
    if not offset:
        return
    v,f,j,w=map(np.vstack,(vs,fs,js,ws))
    vertices = np.column_stack([v,np.ones(len(v),'f')])[:,None,:]*w[:,:,None]
    indices=f.tolist()
    def evaluate(m):
        coords=np.einsum('nijk,nik->nj',m[j],vertices)[:,:3]
        assert np.all(np.isfinite(coords))
        return coords
    return evaluate, indices

# Only compare independent, visible surfaces. Leave the braid root, sleeve join
# and pocket attachment out of the test to avoid intentional common borders.
parts = {k:[] for k in ('braid','jacket','torso','bag','hands','pants','sleeves','wrists')}
for obj in doc['nodes']:
    if 'mesh' not in obj or obj.get('skin')!=0:continue
    n=obj['name'].lower()
    for prim in doc['meshes'][obj['mesh']]['primitives']:
        a=prim['attributes']
        v=array(a['POSITION'])
        f=array(prim['indices']).reshape(-1,3).astype(int)
        j=array(a['JOINTS_0'])
        w=array(a['WEIGHTS_0'])
        x,y,z=v[f].mean(1).T
        def put(key,mask):
            if mask.any():parts[key].append((v,f[mask],j,w))
        if re.search('braid|plait|ab_plume|ab_hairtie|側辮',n):
            put('braid',y<1.435)
        elif re.search(r'hand|palm|arm\.',n):
            put('hands',abs(x)>.605)
            put('wrists',(abs(x)<=.605)&(abs(x)>.47))
        elif re.search('pouch|bag|satchel|腰包',n):
            put('bag',np.ones(len(f),bool))
        elif re.search('pant|short|cargo|trouser|jean',n):
            put('pants',y>.53)
        elif re.search('jacket|coat|collar|cuff|sleeve',n):
            put('jacket',(y>.54)&(x<.38)&(x>-.32))
            put('sleeves',abs(x)>.273)
        elif re.search('body|shirt|top|neck|torso|tee',n):
            put('torso',(y>.58)&(y<1.465)&(abs(x)<.24))

built={k:b for k,vs in parts.items() if (b:=build(vs))}
pairs=[('braid','jacket'),('braid','torso'),('sleeves','bag'),('wrists','bag'),('hands','bag'),
       ('hands','pants'),('hands','jacket'),('hands','torso')]
pairs=[(a,b) for a,b in pairs if a in built and b in built]
report={a+'/'+b:[] for a,b in pairs}
print('Groups', {k:len(f) for k,(_,f) in built.items()},flush=True)
assert pairs
for frame,m in enumerate(matrices):
    cache={}
    boxes={}
    def get(k):
        if k not in cache:
            fun,indices=built[k]
            points=fun(m)
            cache[k]=points
            boxes[k]=(points.min(0),points.max(0))
        return boxes[k]
    bvhs={}
    def bvh(k):
        if k not in bvhs:
            bvhs[k]=BVHTree.FromPolygons(cache[k].tolist(),built[k][1],all_triangles=True)
        return bvhs[k]
    for a,b in pairs:
        lo,hi=get(a)
        bl,bh=get(b)
        if (hi<bl).any() or (bh<lo).any():continue
        hits=bvh(a).overlap(bvh(b))
        if hits:
            idx=np.array([built[a][1][t[0]] for t in hits])
            p=cache[a][idx].mean((0,1))
            report[a+'/'+b].append([frame,len(hits),*(round(float(x),4) for x in p)])
    if frame%60==0:print('Sample',frame,{k:len(v) for k,v in report.items()},flush=True)
out={'model':meta['model'],'html':meta['html'],'samples':meta['samples'],'rate':meta['fps'],
     'triangles':{k:len(f) for k,(_,f) in built.items()},'contacts':report}
(root/'contacts.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
print('Done',{k:(len(v),max(v,key=lambda x:x[1],default=None)) for k,v in report.items()})
