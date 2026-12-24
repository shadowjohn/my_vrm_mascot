"""Sculpted head with a side-swept bob. All features follow the skull surface."""
from forms import *
from math import exp,sqrt
dark='#351F27';hair='#512E2B';warm='#6F3930';shade='#341F25'
def dye(c,d,x):
 return blend(rgb(c),rgb(d),x)
def portrait(skin):
 # Forehead, cheek pads and tapered jaw. The nose is a continuous displacement.
 profile=curve([(1.327,0,0,.043),(1.331,.026,.039,.045),(1.344,.051,.061,.042),(1.36,.074,.082,.033),(1.386,.102,.100,.021),(1.417,.118,.115,.011),(1.455,.123,.122,.003),(1.493,.126,.123,-.001),(1.534,.123,.117,-.004),(1.567,.111,.109,-.007),(1.59,.087,.088,-.009),(1.609,.052,.052,-.01),(1.617,0,0,-.01)],6)
 def bump(x,y):
  def g(cx,cy,rx,ry):
   return exp(-((abs(x)-cx)/rx)**2-((y-cy)/ry)**2)
  return .011*g(0,1.409,.012,.009)+.0045*g(0,1.426,.012,.026)+.003*g(.066,1.414,.032,.022)-.0025*g(.055,1.45,.036,.026)+.002*g(0,1.38,.036,.014)
 def f(x,y):
  w,d,c=[np.interp(y,profile[:,0],profile[:,j]) for j in (1,2,3)]
  return c+d*sqrt(max(0,1-(x/max(w,.001))**2))+bump(x,y)
 def skin_tint(x,y,z,a):
  c=rgb(skin)
  if z>0:
   hot=.62*exp(-((abs(x)-.079)/.031)**2-((y-1.416)/.017)**2)+.29*exp(-(x/.014)**2-((y-1.406)/.008)**2)
   c=blend(c,rgb('#FD827D'),hot)
   c=blend(c,rgb('#C86C59'),.25*exp(-((abs(x)-.05)/.038)**2-((y-1.469)/.017)**2))
  return c
 lathe('Face',[(y,w,d,0,c) for y,w,d,c in profile],skin,'head',n=100,tint=skin_tint,
       modify=lambda x,y,z,a:[x,y,z+(bump(x,y) if cos(a)>0 else 0)])
 for s in [-1,1]:
  ball('Ear',(s*.122,1.421,.004),(.018,.029,.016),skin,n=16,h=12)
  ball('Concha',(s*.13,1.421,.016),(.009,.018,.005),'#DA8771',rot=s*.18)
  ball('Lobe',(s*.126,1.402,.013),(.008,.01,.006),skin)
  # Faint freckles either side of nose.
  for x,y,r in [(.07,1.416,.0014),(.057,1.42,.001),(.083,1.419,.0011)]:
   ball('Freckle',(s*x,y,f(s*x,y)+.00005),(r,r,.0005),'#CF8065',n=7,h=5)
  ball('Nostril',(s*.0055,1.4035,f(.0055,1.4035)),(.00165,.00086,.00078),'#BA685C',n=10,h=5,rot=s*.35)
  # Eye surfaces and iris discs sit on a shared convex lens.
  X=.0515;Y=1.447;W=.031;H=.017
  def lens(x,y):
   return f(x,y)+.0024+.0063*(1-((abs(x)-X)/W)**2-((y-Y)/.024)**2)
  def blink(p):
   v=p['verts'];q=v.copy()
   q[:,1]=Y-.003+.0035*(1-((abs(v[:,0])-X)/W)**2)+.0018*(abs(v[:,0])-X)/W+.025*(v[:,1]-Y)
   q[:,2]=[f(x,y)-.002 for x,y,z in q]
   p['morphs']={'blink':q-v}
  def disk(name,x0,y0,rx,ry,d,c,eye=False,tint=None):
   pts=[];co=[]
   for v in [.001,.22,.48,.68,.82,.92,1]:
    row=[];cols=[]
    for a in np.linspace(0,2*pi,36,endpoint=False):
     t=cos(a)*v;k=sin(a)*v
     x=s*(x0+t*rx)
     y=y0+k*ry*(.87+.13*k if eye else 1)+(.002*t if eye else 0)
     z=lens(x,y)+d
     row.append([x,y,z])
     cols.append(rgb(c) if tint is None else tint(v,k))
    pts.append(row);co.append(cols)
   blink(grid(name,pts,c,'head',flip=s>0,colors=co))
  disk('Sclera',X,Y,W,H,0,'#FFF6EA',True,lambda v,k:dye('#FFF8ED','#C58E88',max(0,k)*.34))
  disk('Limbal ring',.0495,1.448,.0158,.0147,.00045,dark)
  disk('Tea iris',.0495,1.448,.0138,.0136,.00095,warm,False,lambda v,k:dye('#3A2024','#E5963D',(.64-.88*k)*v*.89))
  disk('Pupil',.0495,1.45,.009,.0116,.00145,'#281925')
  for x,y,r in [(.0495-.005*s,1.455,.0045),(.0495+.005*s,1.440,.00185)]:
   disk('Catchlight',x,y,r,r,.00205,'#FFFEF6')
  upper=[];lower=[]
  for a in np.linspace(-pi/2,pi/2,16):
   t=sin(a);x=s*(X+W*t)
   y=Y+cos(a)*H+.002*t
   upper.append((x,y,lens(x,y)+.0015,.0015+.0013*cos(a)+.00075*t))
   y=Y-cos(a)*H*.75+.002*t
   lower.append((x,y,lens(x,y)+.0005,.00035+.00055*cos(a)+.00027*t))
  upper.extend([(s*.086,1.451,f(.086,1.451)+.002,.00135),(s*.089,1.454,f(.089,1.454)+.001,.0001)])
  lashes=tube('Eyeliner',upper,'#341E24',n=7,steps=2)
  v= lashes['verts'];q=v.copy()
  for i,(x,y,z) in enumerate(q):
   t=(abs(x)-X)/W; q[i,1]=Y-.004+.004*(1-t*t)+.0015*t+(y-np.mean(v[(i//7)*7:(i//7+1)*7,1]))*.8
   q[i,2]=f(x,q[i,1])+.002+z-np.mean(v[(i//7)*7:(i//7+1)*7,2])
  lashes['morphs']={'blink':q-v}
  blink(tube('Lower lash',lower,'#9C5747',n=6,steps=2))
  tube('Brow',[(s*x,y,f(x,y)+.002,r,.0018) for x,y,r in [(.024,1.479,.001),(.032,1.482,.003),(.048,1.486,.0036),(.065,1.486,.003),(.08,1.48,.0003)]],'#63332D',steps=4)
 def smile(name,dy,r,c):
  p=[]
  for t in np.linspace(-1,1,17):
   x=.024*t;y=1.377+.005*t*t+dy*(1-t*t)
   p.append([x,y,f(x,y)+.0013,r*(1-.69*t*t),r*.72])
  lip=tube(name,p,c,steps=2,n=8)
  v=lip['verts'];q=v.copy()
  for i,(x,y,z) in enumerate(q):
   u=x/.024
   xx=x*1.12;yy=y+.004*u*u-.002*(1-u*u)*(dy<0)
   q[i]=[xx,yy,z+f(xx,yy)-f(x,y)]
  lip['morphs']={'happy':q-v}
 smile('Lip',-.0023,.0026,'#ED8478')
 smile('Smile',0,.00155,'#943E3F')
 first=len(parts)
 bob()
 for hair_part in parts[first:]:
  v=hair_part["verts"]
  v[:,1]+=.026*smooth((1.431-v[:,1])/.103)
  v[:,0]*=.982
def bob():
 # Curved cap, cut above the eyes and below the nape.
 def cap(a,t):
  u=abs(a)
  end=1.24+.055*cos(a*3)+1.14*smooth((u-.79)/.67)+.06*cos(6*a)
  ang=end*t
  lift=max(0,(ang-1.57))
  return [( .151*sin(ang)+.035*lift)*sin(a),1.472+.17*cos(ang)-.013*lift,-.013+(.158*sin(ang)+.018*lift)*cos(a)]
 angles=np.linspace(-pi,pi,80,endpoint=False)
 grid('Chestnut crown',[[cap(a,t) for a in angles] for t in np.linspace(.002,1,27)],hair,'head',flip=True,
      colors=[[rgb(hair)*(.96+.053*cos(14*a+t*2.3)+.036*cos(29*a+2.5*t)) for a in angles] for t in np.linspace(.002,1,27)])
 # Bob volume behind the neck, with cheek framing curls.
 ball('Nape',(0,1.439,-.074),(.135,.13,.081),shade,n=36,h=22)
 def lock(pts,c,ref=(0,0,1)):
  def dye_lock(t,a):
   return rgb(c)*(.92+.13*sin(t*pi)+.046*cos(4*a+2*t)+.05*exp(-((t-.45)/.08)**2))
  tube('Bob',pts,c,ref=ref,n=12,steps=4,tint=dye_lock)
 for i,a in enumerate(np.linspace(1.03,2*pi-1.03,19)):
  u=a if a<pi else a-2*pi
  k=1 if u>0 else -1
  pts=[]
  for t,r,d in [( .04,.004,.004),(.32,.023,.012),(.61,.032,.018),(.83,.031,.019),(1,.022,.012)]:
   v=u+k*(1-t)*.18
   x,y,z=cap(v,t)
   pts.append((x*.99,y,z,r,d))
  x,y,z=pts[-1][:3]
  if abs(u)<1.4:y=1.344
  pts[-1]=(x,y,z,.021,.012)
  pts.append((x*.86,y-.019-.014*cos(i*2),z*.93+.012,.0006,.0006))
  lock(pts,[hair,'#5C332E','#46262A','#5B302B'][i%4],(sin(a),0,cos(a)))
 for s in (-1,1):
  lock([(s*.09,1.581,.069,.014,.008),(s*.119,1.532,.089,.022,.016),
   (s*.122,1.47,.071,.018,.015),(s*.121,1.412,.052,.013,.01),
   (s*.11,1.367,.044,.006,.006),(s*.097,1.35,.049,.0004,.0004)],'#61332A')
  lock([(s*.091,1.564,.087,.01,.01),(s*.107,1.522,.09,.01,.009),(s*.106,1.458,.069,.007,.006),(s*.11,1.408,.053,.004,.005),(s*.102,1.391,.059,.0006,.0005)],hair)
 # The part is offset to the character's left. Taper the ends rather than cutting a solid helmet.
 lock([(.041,1.612,.066,.012,.009),(.018,1.576,.119,.041,.023),(-.02,1.54,.142,.037,.017),(-.061,1.519,.12,.027,.016),(-.094,1.501,.091,.016,.012),(-.105,1.466,.076,.0003,.0004)],hair)
 lock([(.033,1.606,.081,.013,.01),(.014,1.563,.139,.022,.013),(-.007,1.534,.154,.021,.011),(-.028,1.509,.141,.013,.009),(-.052,1.496,.117,.0003,.0002)],'#5C3029')
 lock([(.048,1.602,.073,.014,.015),(.061,1.561,.119,.028,.023),(.078,1.529,.123,.022,.014),(.098,1.494,.099,.013,.009),(.108,1.455,.071,.0004,.0003)],'#64352E')
 lock([(.03,1.614,.077,.015,.012),(-.017,1.603,.107,.025,.015),(-.059,1.575,.121,.03,.014),(-.092,1.547,.111,.024,.015),(-.119,1.509,.086,.0005,.001)],'#593029')
 lock([(.03,1.584,.104,.012,.014),(.037,1.547,.137,.012,.012),(.048,1.512,.134,.008,.008),(.065,1.49,.114,.0003,.001)],'#6B3930')
 for pts in [
 [(.022,1.574,.15),(-.002,1.546,.165),(-.027,1.52,.155),(-.043,1.506,.134)],
 [(.021,1.605,.105),(-.014,1.597,.131),(-.048,1.575,.142),(-.081,1.55,.133)],
 [(.052,1.594,.107),(.066,1.563,.143),(.076,1.542,.145),(.087,1.518,.133)]]:
  tube('Satin streak',[(*p,r) for p,r in zip(pts,[.0002,.0021,.00165,.00015])],'#814636',n=6,steps=4)
