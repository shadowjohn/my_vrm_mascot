"""Parametric garment and character forms in metres, Y up and Z front."""
import math as m
import numpy as np
from math import cos,sin,pi
parts=[]
def rgb(c):
 return np.array([int(c[i:i+2],16) for i in (1,3,5)])/255
def unit(a):
 return a/max(np.linalg.norm(a),1e-12)
def blend(a,b,t):
 t=min(max(t,0),1)
 return (1-t)*a+t*b
def smooth(t):
 t=np.clip(t,0.,1.)
 return t*t*(3-2*t)
def curve(rows,steps=3):
 r=np.array(rows,dtype=float);out=[]
 for i in range(len(r)-1):
  a,b,c,d=r[max(0,i-1)],r[i],r[i+1],r[min(i+2,len(r)-1)]
  for x in range(steps):
   u=x/steps
   out.append(b+u*.5*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*(b-c)+d-a))))
 return np.array(out+[r[-1]])
def grid(name,p,col,w,*,closed=True,flip=False,colors=None,roughness=.82,metallic=0):
 p=np.array(p,float);h,n,_=p.shape
 verts=p.reshape(-1,3);f=[]
 for i in range(h-1):
  for j in range(n if closed else n-1):
   a=i*n+j;b=i*n+(j+1)%n
   f.extend(((a,b,a+n),(b,b+n,a+n)))
 f=np.array(f,dtype=int)
 if flip:f=f[:,::-1]
 piece=dict(name=name,color=col,verts=verts,faces=f,weights=w if isinstance(w,str) else [w(*v) for v in verts],roughness=roughness,metallic=metallic)
 if colors is not None:piece['colors']=np.clip(np.array(colors).reshape(-1,3),0,1)
 parts.append(piece)
 return piece
def lathe(name,rings,c,w,n=32,steps=1,power=1,modify=None,tint=None,**kw):
 # ring = height, x radius, z radius [, x center, z center]
 arr=[]; shades=[]
 for row in curve(rings,steps):
  y,rx,rz=row[:3]
  cx,cz=row[3:] if len(row)>3 else (0,0)
  ring=[];sh=[]
  for a in np.arange(n)*2*pi/n:
   sx,sz=sin(a),cos(a)
   x=cx+max(rx,.00001)*m.copysign(abs(sx)**power,sx)
   z=cz+max(rz,.00001)*m.copysign(abs(sz)**power,sz)
   pt=modify(x,y,z,a) if modify else [x,y,z]
   ring.append(pt)
   if tint:sh.append(tint(*pt,a))
  arr.append(ring);shades.append(sh)
 return grid(name,arr,c,w,colors=shades if tint else None,**kw)
def ball(name,center,scale,col,w='head',n=14,h=9,rot=0,**kw):
 x,y,z=center;rx,ry,rz=scale
 def tilt(a,b,c,t):
  return [x+(a-x)*cos(rot)-(b-y)*sin(rot),y+(b-y)*cos(rot)+(a-x)*sin(rot),c]
 return lathe(name,[(y+sin(v)*ry,cos(v)*rx,cos(v)*rz,x,z) for v in np.linspace(-pi/2,pi/2,h+1)],col,w,n=n,modify=tilt,**kw)
def tube(name,rows,col,w='head',n=9,steps=3,ref=(0,0,1),tint=None,**kw):
 # loft an elliptical cross-section along a 3D spline. Last radius is depth.
 q=curve(rows,steps);rings=[];shades=[]
 old=None
 for i,row in enumerate(q):
  axis=unit(q[min(len(q)-1,i+1),:3]-q[max(i-1,0),:3])
  u=unit(np.cross(axis,ref))
  if np.linalg.norm(u)<.5:u=unit(np.cross(axis,[0,1,0]))
  if old is not None and np.dot(u,old)<0:u=-u
  old=u;v=np.cross(axis,u)
  r=max(row[3],.00001);d=max(row[-1],.00001)
  rings.append([row[:3]+u*r*cos(t)+v*d*sin(t) for t in np.arange(n)*2*pi/n])
  if tint: shades.append([tint(i/(len(q)-1),t) for t in np.arange(n)*2*pi/n])
 return grid(name,rings,col,w,colors=shades if tint else None,**kw)
def ribbon(name,points,width,depth,c,w='head',**kw):
 return tube(name,[[*p,width,depth] for p in points],c,w,**kw)
def mixbone(a,b,t):
 u=float(smooth(t))
 return {a:1-u,b:u}
