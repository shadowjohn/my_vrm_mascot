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
repo = Path(__file__).resolve().parents[3]
root = repo / 'output/rebuild-mswei-v1/traces'
source = repo / 'models/mswei-tall-v1.vrm'
raw = source.read_bytes()
meta = json.loads((root/'trace.json').read_text(encoding='utf8'))
assert meta['model'] == hashlib.sha256(raw).hexdigest()
assert meta['html'] == hashlib.sha256((root.parent / 'MsWei-Multiview.html').read_bytes()).hexdigest()
assert (meta['fps'], meta['samples']) == (60, 241)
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
    indices=f.astype(np.int32,copy=False)
    def evaluate(m):
        coords=np.einsum('nijk,nik->nj',m[j],vertices)[:,:3]
        assert np.all(np.isfinite(coords))
        return coords
    return evaluate, indices, v

# Compare independent regions, avoiding the armhole and cuff joins.
parts = {k:[] for k in ('bob','shoulders','left','right','cuffL','cuffR','waist','pants','shirt','belt')}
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
        if n=='hair':
            put('bob',y<1.48)
        elif n.startswith('arm.'):
            put('left' if x.mean()>0 else 'right',abs(x)>.5)
        elif n=='trousers':
            put('pants',y>.60)
        elif n in ['blazer','blouse']:
            put('shoulders',y>1.31)
            if n=='blazer':
                put('waist',(y<1.30)&(abs(x)<.21))
                put('cuffL',x>.355)
                put('cuffR',x<-.355)
            else:put('shirt',y>.98)
        elif n=='belt':
            put('belt',y>.1)

built={k:b for k,vs in parts.items() if (b:=build(vs))}
pairs=[('bob','shoulders')]+[(a,b) for a in ('left','right','cuffL','cuffR') for b in ('waist','shirt','belt','pants')]
assert all(a in built and b in built for a,b in pairs),set(parts)-set(built)
report={a+'/'+b:[] for a,b in pairs}
print('Groups', {k:len(f) for k,(_,f,_) in built.items()},flush=True)
assert pairs
def strict_hits(a,b,hits):
    # Hunyuan's material seams can be shared by name-distinct meshes.
    # Exclude triangle pairs with coinciding rest corner(s); require a
    # sign change across both planes to discard tangencies.
    ids=np.asarray(hits)
    ia=np.asarray(built[a][1])[ids[:,0]]
    ib=np.asarray(built[b][1])[ids[:,1]]
    u=built[a][2][ia]; v=built[b][2][ib]
    shared=np.min(np.linalg.norm(u[:,:,None,:]-v[:,None,:,:],axis=-1),axis=(1,2))<1e-5
    def crossing(u,v):
        n=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])
        n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-14)
        d=((v-u[:,0,None,:])*n[:,None,:]).sum(-1)
        return np.minimum(d.max(1),-d.min(1))
    u=cache[a][ia];v=cache[b][ib]
    depth=np.minimum(crossing(u,v),crossing(v,u))
    keep=~shared&(depth>1e-5)
    return ids[keep].tolist(),round(float(depth[keep].max(initial=0)*1000),4)

for frame,m in enumerate(matrices):
    cache={}
    boxes={}
    def get(k):
        if k not in cache:
            fun,indices,_=built[k]
            points=fun(m)
            cache[k]=points
            boxes[k]=(points.min(0),points.max(0))
        return boxes[k]
    bvhs={}
    def bvh(k):
        if k not in bvhs:
            bvhs[k]=BVHTree.FromPolygons(cache[k].tolist(),built[k][1].tolist(),all_triangles=True)
        return bvhs[k]
    for a,b in pairs:
        lo,hi=get(a)
        bl,bh=get(b)
        if (hi<bl).any() or (bh<lo).any():continue
        hits=bvh(a).overlap(bvh(b))
        if hits:hits,depth=strict_hits(a,b,hits)
        if hits:
            idx=np.array([built[a][1][t[0]] for t in hits])
            p=cache[a][idx].mean((0,1))
            report[a+'/'+b].append([frame,len(hits),*(round(float(x),4) for x in p),depth])
    if frame%60==0:print('Sample',frame,{k:len(v) for k,v in report.items()},flush=True)
out={'model':meta['model'],'html':meta['html'],'samples':meta['samples'],'step':1,'rate':meta['fps'],
     'columns':['frame','pairs','x','y','z','planeDepthMm'],'triangles':{k:len(f) for k,(_,f,_) in built.items()},'contacts':report}
(root/'contacts.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
print('Done',{k:(len(v),max(v,key=lambda x:x[1],default=None)) for k,v in report.items()})
assert not any(report.values()), 'Unexpected intersections. See traces/contacts.json.'
