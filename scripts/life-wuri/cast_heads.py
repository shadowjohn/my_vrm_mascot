"""Daily cast. Shared Xiaohe facial topology, age contours and sculpted coiffures."""
from forms import *
from math import exp,sqrt
dark='#351F27';warm='#6F3930'

def shade(c,t):
 return '#'+''.join('%02X'%int(i) for i in np.clip((rgb(c)*(1+t)+.048*t)*255,0,255))

def dye(c,d,x):
 return blend(rgb(c),rgb(d),x)
def portrait(skin,person):
 start=len(parts)
 age=person['age']
 male=person['sex']=='M'
 hair=person['hair']
 style=person['style']
 elder=float(smooth((age-37)/40))
 youth=float(smooth((24-age)/10))
 fullness={'regular':0,'slim':-1,'round':1}[person['shape']]
 eye_scale=1-.165*male-.185*elder+.054*youth
 brow=shade(hair,-.28 if age>=57 else .12)

 # Forehead, cheek pads and tapered jaw. The nose is a continuous displacement.
 profile=curve([(1.327,0,0,.043),(1.331,.026,.039,.045),(1.344,.051,.061,.042),(1.36,.074,.082,.033),(1.386,.102,.100,.021),(1.417,.118,.115,.011),(1.455,.123,.122,.003),(1.493,.126,.123,-.001),(1.534,.123,.117,-.004),(1.567,.111,.109,-.007),(1.59,.087,.088,-.009),(1.609,.052,.052,-.01),(1.617,0,0,-.01)],3)
 for row in profile:
  y=row[0]
  row[1]*=1+(.095*male+.063*fullness+.033*youth)*smooth((1.44-y)/.084)
  row[2]*=1+(.04*male+.018*fullness)*smooth((1.41-y)/.07)
 def bump(x,y):
  def g(cx,cy,rx,ry):
   return exp(-((abs(x)-cx)/rx)**2-((y-cy)/ry)**2)
  return (.011+.002*male+.002*elder)*g(0,1.409,.012,.009)+.0045*g(0,1.426,.012,.026)+.003*g(.066,1.414,.032,.022)-.0025*g(.055,1.45,.036,.026)+.002*g(0,1.38,.036,.014)
 def f(x,y):
  w,d,c=[np.interp(y,profile[:,0],profile[:,j]) for j in (1,2,3)]
  return c+d*sqrt(max(0,1-(x/max(w,.001))**2))+bump(x,y)
 def skin_tint(x,y,z,a):
  c=rgb(skin)
  if z>0:
   hot=(.53-.22*male-.13*elder)*exp(-((abs(x)-.079)/.031)**2-((y-1.416)/.017)**2)+.29*exp(-(x/.014)**2-((y-1.406)/.008)**2)
   c=blend(c,rgb('#FD827D'),hot)
   c=blend(c,rgb('#C86C59'),.25*exp(-((abs(x)-.05)/.038)**2-((y-1.469)/.017)**2))
  return c
 lathe('Face',[(y,w,d,0,c) for y,w,d,c in profile],skin,'head',n=52,tint=skin_tint,
       modify=lambda x,y,z,a:[x,y,z+(bump(x,y) if cos(a)>0 else 0)])
 for s in [-1,1]:
  ball('Ear',(s*.122,1.421,.004),(.018,.029,.016),skin,n=12,h=8)
  ball('Concha',(s*.13,1.421,.016),(.009,.018,.005),'#DA8771',rot=s*.18,n=10,h=6)
  ball('Lobe',(s*.126,1.402,.013),(.008,.01,.006),skin,n=8,h=5)
  # Faint freckles either side of nose.
  for x,y,r in ([(.07,1.416,.0014),(.057,1.42,.001),(.083,1.419,.0011)] if style in (1,4,6) else []):
   ball('Freckle',(s*x,y,f(s*x,y)+.00005),(r,r,.0005),'#CF8065',n=7,h=5)
  ball('Nostril',(s*.0055,1.4035,f(.0055,1.4035)),(.00165,.00086,.00078),'#BA685C',n=10,h=5,rot=s*.35)
  # Eye surfaces and iris discs sit on a shared convex lens.
  X=.0515;Y=1.447;W=.031-.0015*male;H=.017*eye_scale
  def lens(x,y):
   return f(x,y)+.0024+.0063*(1-((abs(x)-X)/W)**2-((y-Y)/.024)**2)
  def blink(p):
   v=p['verts'];q=v.copy()
   q[:,1]=Y-.003+.0035*(1-((abs(v[:,0])-X)/W)**2)+.0018*(abs(v[:,0])-X)/W+.025*(v[:,1]-Y)
   q[:,2]=[f(x,y)-.002 for x,y,z in q]
   p['morphs']={'blink':q-v}
  def disk(name,x0,y0,rx,ry,d,c,eye=False,tint=None):
   pts=[];co=[]
   if not eye:
    y0=Y+(y0-Y)*eye_scale
    ry*=eye_scale
    rx*=.32+.68*eye_scale
   for v in [.001,.39,.73,.93,1]:
    row=[];cols=[]
    for a in np.linspace(0,2*pi,24,endpoint=False):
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
  for x,y,r in [(.0495-.005*s,1.454,.0041),(.0495+.005*s,1.441,.00185)]:
   disk('Catchlight',x,y,r,r,.00205,'#FFFEF6')
  upper=[];lower=[]
  for a in np.linspace(-pi/2,pi/2,16):
   t=sin(a);x=s*(X+W*t)
   y=Y+cos(a)*H+.002*t
   upper.append((x,y,lens(x,y)+.0015,(.0015+.0013*cos(a)+.00075*t)*(.76 if male else 1)))
   y=Y-cos(a)*H*.75+.002*t
   lower.append((x,y,lens(x,y)+.0005,.00035+.00055*cos(a)+.00027*t))
  if not male:upper.extend([(s*.086,1.451,f(.086,1.451)+.002,.00135),(s*.089,1.454,f(.089,1.454)+.001,.0001)])
  lashes=tube('Eyeliner',upper,'#341E24',n=7,steps=1)
  v= lashes['verts'];q=v.copy()
  for i,(x,y,z) in enumerate(q):
   t=(abs(x)-X)/W; q[i,1]=Y-.004+.004*(1-t*t)+.0015*t+(y-np.mean(v[(i//7)*7:(i//7+1)*7,1]))*.8
   q[i,2]=f(x,q[i,1])+.002+z-np.mean(v[(i//7)*7:(i//7+1)*7,2])
  lashes['morphs']={'blink':q-v}
  blink(tube('Lower lash',lower,'#9C5747',n=6,steps=1))
  # Fine curved folds follow the cheek, not a flat plane in front of it.
  if age>=49:
   for j in range(1+(age>=68)):
    line=[]
    for x,y,r in [(.03,1.431,.0001),(.051,1.426,.00105),(.069,1.428,.0008),(.084,1.434,.00012)]:
     y-=.004*j
     line.append((s*x,y,f(x,y)+.0007,r*elder,.00054))
    tube('Smile fold',line,shade(skin,-.12-.078*elder),n=5,steps=2)
  if age>=68:
   for angle in [-1,1]:
    tube('Crow foot',[(s*x,y,f(x,y)+.00072,r,.00065) for x,y,r in [
     (.082,Y,.00013),(.088,Y+angle*.0024,.00077),(.096,Y+angle*.0055,.00013)]],shade(skin,-.185),n=5,steps=2)
  tube('Brow',[(s*x,y,f(x,y)+.002,r*(1+.57*male),.0018) for x,y,r in [(.024,1.479,.001),(.032,1.482,.003),(.048,1.486,.0036),(.065,1.486,.003),(.08,1.48,.0003)] for y in [y-.005*male-.0018*elder]],brow,steps=3,n=7)
 def smile(name,dy,r,c):
  p=[]
  for t in np.linspace(-1,1,17):
   x=.024*t;y=1.377+.005*t*t+dy*(1-t*t)
   p.append([x,y,f(x,y)+.0013,r*(1-.69*t*t),r*.72])
  lip=tube(name,p,c,steps=1,n=7)
  v=lip['verts'];q=v.copy()
  for i,(x,y,z) in enumerate(q):
   u=x/.024
   xx=x*1.12;yy=y+.004*u*u-.002*(1-u*u)*(dy<0)
   q[i]=[xx,yy,z+f(xx,yy)-f(x,y)]
  lip['morphs']={'happy':q-v}
 smile('Lip',-.0023,.0026,'#B66A59' if male else '#DE736E')
 smile('Smile',0,.00155,'#943E3F')

 if male and style in (6,9,10):
  colour=shade(hair,-.17)
  for sign in (-1,1):
   pts=[(.0002,1.389,.0016),(.009,1.39,.0044),(.018,1.388,.0046),(.027,1.384,.0026),(.032,1.38,.0002)]
   tube('Moustache',[(sign*x,y,f(x,y)+.002,r,r*.63) for x,y,r in pts],colour,n=8)
  if style==9:
   tube('Chin whiskers',[(x,y,f(x,y)+.0018,r,r*.85) for x,y,r in [
    (-.021,1.354,.0005),(-.012,1.352,.0054),(0,1.35,.0078),(.012,1.352,.0054),(.021,1.354,.0005)]],colour,n=9)
 if person['glasses']: frames(male,style,age)
 coif(hair,male,style)
 # Carry the expressions through the same lateral change as their rest shape.
 wide=1+.042*fullness+.021*male
 for p in parts[start:]:
  p['verts'][:,0]*=wide
  for delta in p.get('morphs',{}).values():delta[:,0]*=wide

def frames(male,style,age):
 c=('#525560' if male else '#773F39') if age<65 else '#846948'
 power=.66 if male and style%3 else .95
 def edge(v):
  return m.copysign(abs(v)**power,v)
 for s in (-1,1):
  path=[]
  for t in np.linspace(0,2*pi,35):
   x=.052+.039*edge(cos(t))
   path.append([s*x,1.447+.028*edge(sin(t)),.144-.013*(x/.092)**2,.0023 if age<60 else .0018])
  tube('Lens rim',path,c,n=6,steps=1,roughness=.37)
  tube('Temple',[(s*.09,1.452,.132,.0023),(s*.112,1.453,.101,.0025),(s*.129,1.452,.048,.0025),(s*.132,1.443,.004,.002)],c,n=6,ref=(0,1,0))
 tube('Bridge',[(-.015,1.452,.143,.0019),(0,1.456,.143,.002),(.015,1.452,.143,.0019)],c,n=6)

def coif(hair,male,style):
 light=shade(hair,.18)
 deep=shade(hair,-.16)
 i=style
 high=male and i in (4,8,9,10)
 crop=male and i in (4,9)
 long=not male and i in (3,4,6,7)
 radius=.139 if crop else .143 if male else .148
 rise=.16 if crop else .169 if male else .175
 front=([0,1.32,1.29,1.16,1.02,1.25,1.02,1.15,1.04,.64,.94] if male else
        [0,1.32,1.24,1.21,1.15,1.10,1.2,1.21,1.11,1.26,1.04])[i]
 def cap(a,t):
  u=abs(a)
  end=front+.034*cos(a*7+.45*i)+(.12*cos(a*4) if male and i==9 else 0)
  end=blend(end,1.72,float(smooth((u-.73)/.56)))
  end=blend(end,2.23 if male else 2.35,float(smooth((u-1.47)/.91)))
  b=end*t
  r=sin(b)+.088*max(0,b-1.52)
  offset=-.005 if crop else -.013
  return [radius*r*sin(a),1.472+rise*cos(b),offset+(radius+.006)*r*cos(a)]
 # Turn the cap edge back into the head for covered temples from any angle.
 angles=np.linspace(-pi,pi,56,endpoint=False)
 levels=np.linspace(.001,1,17)
 surface=[[cap(a,t) for a in angles] for t in levels]
 surface.append([[x*.77,1.47+.8*(y-1.47),z*.77] for x,y,z in surface[-1]])
 grid('Crown',surface,hair,'head',flip=True,colors=[
  [rgb(hair)*(.94+.065*cos(13*a+t*2.8)+.041*cos(24*a+t)) for a in angles] for t in [*levels,1.1]])
 def lock(pts,c=hair,ref=(0,0,1),n=9):
  tube('Tress',pts,c,ref=ref,n=n,steps=2,tint=lambda t,a: rgb(c)*(.9+.14*sin(pi*t)+.067*cos(3*a+2*t)))
 def tuft(x,y,z,rx,ry,rz,c=hair,rot=0,n=12):
  ball('Curl',(x,y,z),(rx,ry,rz),c,rot=rot,n=n,h=7)
 # A natural nape and a set of raised ridges from the crown.
 if not crop:
  tuft(0,1.453,-.071,.125,.099,.076,deep,n=22)
 for j,a in enumerate(np.linspace(-pi,pi,16,endpoint=False)):
  if abs(a)<1 and not high:continue
  pts=[]
  for t,w in [(.045,.002),(.39,.022),(.73,.029),(.94,.02),(1.016,.0002)]:
   b=a+(.11 if high else .26)*(1-t)
   x,y,z=cap(b,t)
   pts.append([x,y,z,w,w*(.19 if high else .45)])
  lock(pts,shade(hair,.095*cos(j*5)),(sin(a),0,cos(a)),n=7)
 # Shoulder-length and long styles taper behind the collar.
 if long:
  end={3:1.207,4:1.271,6:1.336,7:1.359}[i]
  for j,a in enumerate(np.linspace(-1.36,1.36,12)):
   path=[]
   for t,w in [(0,.016),(.25,.042),(.52,.044),(.78,.032),(.94,.025),(1,.0007)]:
    x=sin(a)*(.123+.023*sin(pi*t))
    y=1.556-(1.556-end+.011*cos(j*3))*t
    z=-.06-.077*cos(a)-.058*t
    # Leave the folded hood clear in the long straight style.
    if i==3:z-=.024*smooth((1.39-y)/.15)
    if i==6:
     x+=.014*sin(10*t+j*.41)
     z+=.014*cos(9*t+j*.37)
    path.append([x,y,z,w,w*.81])
   lock(path,shade(hair,.10*cos(j*3)),(sin(a),0,-cos(a)))
 if not male and i in (4,5,8,10):
  y,z,r={4:(1.538,-.155,.044),5:(1.631,-.059,.067),8:(1.406,-.138,.06),10:(1.475,-.147,.075)}[i]
  tuft(0,y,z,r*1.08,r*.95,r,hair,n=20)
  for j in range(8):
   a=j*pi/4
   tuft(.62*r*sin(a),y+.55*r*cos(a),z-.2*r,.43*r,.49*r,.79*r,shade(hair,.12*cos(j*4)),-a)
  if i==4:
   tuft(0,y-.024,z-.04,.038,.013,.021,'#B5714B')
   lock([(0,y-.01,z-.03,.026),(.016,1.439,-.205,.041),(.01,1.35,-.214,.026),(-.014,1.307,-.2,.0008)],light)
 if not male and i==1:
  for s in (-1,1):
   tuft(s*.123,1.435,-.038,.035,.039,.038)
   tuft(s*.141,1.415,-.039,.027,.012,.024,'#D06543',s*.34)
   for j in range(4):
    tuft(s*(.146+.007*(j%2)+.004*j),1.397-.015*j,-.038,.019-.001*j,.019,.021,light if j%2 else hair,s*.44)
   tuft(s*.164,1.341,-.038,.014,.007,.014,'#D06543')
   lock([(s*.164,1.34,-.038,.01),(s*.167,1.329,-.035,.014),(s*.18,1.317,-.03,.0002)])
 if (male and i==5) or (not male and i==9):
  for j,a in enumerate(np.linspace(-pi,pi,15,endpoint=False)):
   for k,t in enumerate([.46,.88]):
    x,y,z=cap(a+.13*k,t)
    r=.038+.007*sin(13*a+.6*k)
    tuft(x*.94,y,z*.96,r,r*.93,r,shade(hair,.135*cos(j*3+k)))
  tuft(0,1.628,-.022,.067,.037,.067,n=15)
 elif (male and i in (1,2)) or (not male and i==1):
  for j in range(-4,5):
   t=j/4
   y=1.489+(.019*cos(j*3) if male else .008*cos(j*4))+.008*abs(t)
   x=.104*t;z=.144-.057*t*t
   dx=(.027 if i==2 else .015)*cos(4*j+.3)
   if male and i==2:
    y+=.026+.012*t
    dx+=.021
   lock([(x*.53,1.615,.042,.009,.008),(x*.89,1.577,z*.83,.034,.023),
    (x,1.522,z,.02,.013),(x+dx,y,z-.014,.0006,.0005)],shade(hair,.13*sin(j*2)))
  if male:
   for j in range(-3,4):
    x=.035*j;y=1.637-.037*(j/3)**2
    lock([(x*.71,y-.054,0,.021),(x,y-.013,.025,.031),(x+.042,y+.018*sin(j*2)+.006,.038,.0006)],shade(hair,.135*cos(j*3)))
 elif male and i in (4,8,9,10):
  # Keep the receding hairline visible and add silver sideburns.
  for s in [-1,1]:
   lock([(s*.103,1.551,.045,.012),(s*.124,1.524,.063,.016),(s*.128,1.475,.041,.012),(s*.121,1.428,.037,.0006)],light)
  if i in (8,10):
   for j in range(6):
    x=.026*(j-3)
    lock([(x-.027,1.542,.096,.009),(x,1.58,.096,.021),(x+.042,1.61,.057,.026),(x+.063,1.613,.014,.0004)],shade(hair,.12*cos(j*4)))
 elif male and i==6:
  for j in range(-4,5):
   x=.026*j;k=(j/4)**2
   lock([(x,1.54,.103-.04*k,.007),(x,1.581,.12-.046*k,.024),(x+.009,1.64-.044*k,.061,.028),(x+.009,1.647-.046*k,-.013,.026),(x+.016,1.609-.048*k,-.097,.001)],shade(hair,.17*cos(j*3)),(0,1,.1))
 else:
  # Side part, centre part and pixie styles use different sweep lengths.
  part=0 if i==7 and not male else -.042 if i in (2,6) else .041
  if male and i==7:part=-.055
  for s in (-1,1):
   for j in range(4):
    k=j/3
    x=s*.108
    h=(.029 if i in (5,8,10) else -.011 if i==2 else 0)+.037*k
    lock([(part*.78,1.606,.069,.017,.014),(part*.74+x*.26,1.561+h,.12-.025*k,.031,.02),
     (part*.4+x*.63,1.526+h,.131-.024*k,.026,.016),
     (x*.94,1.501+h,.096,.022,.012),(x*1.12,1.456+h,.065,.0005,.0005)],shade(hair,.145*cos(j*4+s)))
 if not male and i!=9:
  for s in (-1,1):
   e=1.343 if long else 1.384 if i in (1,2) else 1.418
   for j in range(2):
    x=s*(.121+.016*j)
    lock([(x*.76,1.567,.076,.008,.006),(x,1.517,.079-.029*j,.021,.016),
      (x*(1.05 if i==6 else 1),1.459,.061-.032*j,.016,.012),
      (x*.93,(1.459+e)*.5,.053-.038*j,.012,.007),
      (x*(1.12 if i==6 else .84),e+.012*j,.044-.03*j,.0005,.0005)],light if j else hair)
