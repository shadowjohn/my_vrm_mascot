"""Run in a separate Blender background process. Fuse the open hand without joining its nails."""
import bpy, sys, json
from mathutils.kdtree import KDTree
from pathlib import Path
src, dst=map(Path,sys.argv[-2:])
items=json.loads(src.read_text(encoding='utf-8'))
verts=[];faces=[];weights=[]
for part in items:
 n=len(verts)
 verts += [[x*1000,y*1000,z*1000] for x,y,z in part['verts']]
 faces += [tuple(i+n for i in f) for f in part['faces']]
 weights+=part['weights']
kd=KDTree(len(verts))
for i,p in enumerate(verts):kd.insert(p,i)
kd.balance()
ctx=bpy.context
bpy.ops.object.select_all(action='DESELECT')
m=bpy.data.meshes.new('Open hand')
m.from_pydata(verts,[],faces)
m.update()
obj=bpy.data.objects.new('Hand',m)
ctx.collection.objects.link(obj)
ctx.view_layer.objects.active=obj
obj.select_set(True)
m.remesh_voxel_size=1.12
m.remesh_voxel_adaptivity=0
bpy.ops.object.voxel_remesh()
def soften(n,f):
 mod=obj.modifiers.new('Palm fillet','SMOOTH')
 mod.iterations=n;mod.factor=f
 bpy.ops.object.modifier_apply(modifier=mod.name)
soften(15,.78)
mod=obj.modifiers.new('Reduce planar regions','DECIMATE')
mod.ratio=min(.95,4750/(len(obj.data.polygons)*2))
mod.use_collapse_triangulate=True
bpy.ops.object.modifier_apply(modifier=mod.name)
soften(2,.36)
m=obj.data;m.calc_loop_triangles()
def skin(v):
 w={}
 for p,i,d in kd.find_n(v.co,6):
  for k,x in weights[i].items():w[k]=w.get(k,0)+x/(1+d*d)
 total=sum(w.values())
 return {k:v/total for k,v in w.items() if v>0}
dst.write_text(json.dumps(dict(verts=[[v/1000 for v in x.co] for x in m.vertices],
 faces=[list(x.vertices) for x in m.loop_triangles],weights=[skin(v) for v in m.vertices])),encoding='utf-8')
