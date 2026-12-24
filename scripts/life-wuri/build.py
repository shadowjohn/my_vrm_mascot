"""Xiaohe / an original young adult train traveller, open-hand T stance."""
from pathlib import Path
from forms import *
from hands import add_hands,round_palms
from pack import write
from portrait import portrait
OUT=Path(__file__).resolve().parents[2]/'output'/'life-wuri'
OUT.mkdir(exist_ok=True,parents=True)
skin='#F6BB98';ink='#293D55'; jade='#267672';edge='#1A5959'
ivory='#FFF1D3';gold='#E5A444'; gum='#B67649';white='#FFF9E9'
bones={'hips':(None,[0,.848,0]),'spine':('hips',[0,.938,0]),'chest':('spine',[0,1.07,0]),
       'upperChest':('chest',[0,1.168,0]),'neck':('upperChest',[0,1.282,0]),'head':('neck',[0,1.385,0])}
def torso(x,y,z):
 if y<.982:return mixbone('hips','spine',(y-.87)/.112)
 if y<1.09:return mixbone('spine','chest',(y-.982)/.108)
 return mixbone('chest','upperChest',(y-1.09)/.095)
def lower(side,s):
 hip=side+'UpperLeg';low=side+'LowerLeg';foot=side+'Foot';toes=side+'Toes'
 def leg(x,y,z):
  if y>.786:return mixbone(hip,'hips',(y-.786)/.113)
  if y<.19:return mixbone(foot,low,(y-.08)/.09)
  return mixbone(low,hip,(y-.356)/.15)
 bones.update({hip:('hips',[s*.088,.834,0]), low:(hip,[s*.101,.446,.013]),foot:(low,[s*.114,.08,0]),toes:(foot,[s*.114,.031,.124])})
 # Wide pleated slacks, tapered at the ankle.
 rings=[(.143,.038,.044,.114,0),(.146,.068,.073,.114,0),(.169,.070,.078,.114,.0),(.205,.067,.072,.113,.0),(.223,.071,.075,.113,.002),(.329,.072,.084,.11,.005),(.408,.071,.079,.106,.008),(.442,.074,.080,.104,.008),(.475,.072,.083,.103,.009),(.61,.082,.095,.097,.004),(.719,.089,.101,.094,-.001),(.79,.09,.108,.09,0),(.835,.086,.112,.086,0),(.875,.081,.104,.083,0),(.902,.067,.092,.078,0),(.934,.058,.073,.077,0)]
 def crease(x,y,z,a):
  f=(.003*cos(6*a+.64*y)-.002*sin(a*9+.5))*smooth((.83-y)/.16)
  if y>.7:
   # Blend both leg openings into matching halves of a continuous waistband.
   height=[.7,.776,.812,.84,.87,.91,.939]
   u=float(smooth((y-.703)/.119))
   radius=np.interp(y,height,[.181,.181,.18,.178,.173,.162,.153])
   deep=np.interp(y,height,[.093,.108,.111,.112,.111,.106,.098])
   t=(1+s*sin(a))*.5
   shell=deep*(1-t**2)**.5*m.copysign(1,cos(a))
   x=blend(x,s*radius*t,u);z=blend(z,shell,u)
  return [x+f*sin(a),y,z+f*cos(a)]
 def shade(x,y,z,a):
  return rgb(ink)*(.78+.28*smooth((y-.13)/.53)+.036*cos(10*a+2*y)-.12*m.exp(-((y-.82)/.05)**2))
 lathe('Twill',[(y,r,d,s*x,z) for y,r,d,x,z in rings],ink,leg,n=36,steps=2,power=.88,modify=crease,tint=shade)
 lathe('Split cuff',[(y,r,d,s*.114,0) for y,r,d in [(.144,.068,.076),(.147,.073,.081),(.175,.073,.082),(.181,.072,.080),(.182,.066,.075)]],'#354B61',leg,n=32,power=.88,modify=crease)
 lathe('Folded seam',[(y,.0735,.0824,s*.114,0) for y in [.171,.173]],'#496078',leg,n=32,power=.88,modify=crease)
 x=s*.114
 lathe('Socks',[(y,r,r,x,0) for y,r in [(.052,.039),(.088,.041),(.123,.037),(.184,.043)]],ivory,leg,n=20)
 for y,col in [(.119,edge),(.13,gold)]:
  lathe('Sock stripe',[(v,.0398,.0398,x,0) for v in [y,y+.005]],col,leg,n=20)
 def shoeshape(X,y,z,a):
  dy=.008*max((z-.132)/.045,0)**2
  return (X+(X-x)*(.10*sin(3*a+.2)*s+.09*cos(a)),y+dy,z)
 def shoe(name,prof,color):
  lathe(name,[(y,r,d,x,z) for y,r,d,z in prof],color,foot,n=32,power=.78,modify=shoeshape)
 shoe('Gum',[(0,0,0,.052),(0,.051,.115,.052),(.002,.056,.12,.052),(.012,.056,.121,.052),(.014,.054,.117,.052)],gum)
 shoe('Foxing',[(.011,.055,.119,.052),(.014,.057,.12,.052),(.03,.056,.121,.052),(.035,.054,.118,.052),(.036,.047,.112,.052)],ivory)
 shoe('Canvas',[(.031,.054,.118,.052),(.045,.053,.116,.052),(.055,.051,.106,.046),(.062,.047,.089,.037),(.076,.046,.073,.019),(.092,.045,.06,.006),(.1,.044,.054,-.002),(.101,.036,.049,-.002)],white)
 shoe('Heel tab',[(.089,.046,.058,.003),(.097,.046,.057,0),(.104,.044,.053,-.002),(.105,.038,.048,-.002)],jade)
 for i in range(4):
  y=.069+i*.007;z=.112-i*.014
  ribbon('Laces',[(x-.022,y-.005,z),(x,y,z+.002),(x+.022,y-.005,z)],.0033,.004,'#E6CBA6',foot,n=8,steps=2)
 for dx in [-1,1]:
  ribbon('Side tick',[(x+(.044-dx*s*.003)*dx,.066,.012),(x+(.052-dx*s*.005)*dx,.047,.045),(x+(.052-dx*s*.003)*dx,.048,.076)],.006,.005,jade,foot,n=8,ref=(1,0,0))

def arm(side,s):
 shoulder=side+'Shoulder';up=side+'UpperArm';low=side+'LowerArm';hand=side+'Hand'
 bones.update({shoulder:('upperChest',[s*.069,1.252,0]),up:(shoulder,[s*.158,1.254,0]),low:(up,[s*.437,1.254,-.004]),hand:(low,[s*.697,1.254,0])})
 def wt(x,y,z):
  d=abs(x)
  if d<.107:return mixbone('upperChest',shoulder,(d-.055)/.052)
  if d<.25:return mixbone(shoulder,up,(d-.107)/.132)
  if d<.568:return mixbone(up,low,(d-.375)/.124)
  return mixbone(low,hand,(d-.665)/.052)
 def sleeve(name,prof,c,tint=None,n=22,steps=2):
  tube(name,[(s*x,1.254+h,0,r,d) for x,h,r,d in prof],c,wt,n=n,steps=steps,tint=tint)
 sleeve('Wrist',[(.612,0,.035,.03),(.677,0,.031,.025),(.699,0,.029,.024),(.705,0,.027,.023)],skin)
 def knit(u,a):
  return rgb(jade)*(.94+.065*cos(a*7+4*u)*sin(pi*u)+.042*sin(31*u))
 sleeve('Sleeve',[(.072,-.018,.048,.054),(.122,-.014,.061,.066),(.158,-.011,.067,.071),(.194,-.009,.069,.07),(.241,-.009,.067,.068),(.32,-.011,.062,.064),(.38,-.011,.059,.059),(.419,-.015,.06,.06),(.44,-.011,.057,.058),(.463,-.012,.058,.059),(.50,-.01,.054,.056),(.557,-.009,.057,.055),(.59,-.009,.056,.054),(.607,-.006,.052,.05),(.611,-.005,.048,.048),(.623,-.002,.05,.051),(.633,0,.043,.045),(.637,0,.03,.026)],jade,knit)
 sleeve('Cuff',[(.616,-.002,.051,.052),(.62,-.002,.053,.053),(.653,0,.044,.044),(.657,0,.043,.043),(.658,0,.03,.029)],edge)
 for a,r in [(.628,.0524),(.638,.050)]:
  sleeve('Cuff trim',[(a-.001,-.001,r-.002,r-.002),(a,-.001,r,r),(a+.0033,-.001,r-.0005,r-.0005),(a+.004,-.001,r-.0025,r-.0025)],ivory,n=24,steps=1)
def outfit():
 # Waistband, hips, and a softly curved cardigan with a pearl stitch border.
 lathe('Waist',[(.772,.001,.001),(.79,.05,.04),(.814,.075,.079),(.865,.12,.09),(.945,.116,.08)],ink,'hips',n=40,steps=3,power=.9)
 lathe('Belt',[(.907,.165,.111),(.928,.159,.108),(.941,.156,.106)],'#64402C','hips',n=32)
 lathe('Crew tee',[(.925,.145,.101),(.965,.137,.098),(1.06,.13,.092),(1.14,.15,.11),(1.195,.149,.112),(1.244,.145,.086),(1.266,.122,.066),(1.286,.066,.059),(1.293,.048,.046)],white,torso,steps=3,n=40)
 lathe('Neck',[(1.248,.058,.056),(1.286,.05,.046),(1.317,.047,.044),(1.355,.048,.043),(1.39,.062,.059)],skin,lambda x,y,z:mixbone('neck','head',(y-1.32)/.07),n=32,steps=3,tint=lambda x,y,z,a:rgb(skin)*(.83+.17*smooth((1.345-y)/.074)))
 lathe('Collar',[(1.272,.107,.073),(1.283,.082,.069),(1.296,.061,.056),(1.296,.046,.045)],ivory,torso,n=32,steps=2,modify=lambda x,y,z,a:(x,y-.018*max(0,cos(a))**2,z+.005*max(0,cos(a))))
 lathe('Ribbed neckline',[(1.285,.066,.06),(1.293,.060,.054),(1.295,.046,.046)],'#E5C596',torso,n=40,steps=2,modify=lambda x,y,z,a:(x,y-.033*max(0,cos(a))**2,z+.026*max(0,cos(a))))
 body=curve([(.91,.156,.104,.255),(.917,.168,.116,.25),(.953,.164,.117,.255),(.967,.166,.118,.25),(.987,.163,.116,.245),(1.03,.157,.112,.24),(1.083,.156,.116,.244),(1.14,.165,.126,.27),(1.184,.173,.125,.327),(1.229,.179,.108,.383),(1.257,.172,.092,.45),(1.278,.139,.075,.556),(1.29,.109,.065,.675),(1.298,.069,.057,1.0),(1.294,.054,.052,1.3)],3)
 def pt(row,a,inflate=0):
  y,r,d,cut=row
  ripple=.0022*cos(13*a+3*y)*smooth((1.22-y)/.21)
  return [(r+ripple+inflate)*sin(a),y,(d+ripple+inflate)*cos(a)]
 def knit(y):
  return '#1D615D' if y<.95 else jade
 rows=[];cs=[]
 for row in body:
  y,r,d,a=row
  angles=np.linspace(a,2*pi-a,65)
  rows.append([pt(row,u) for u in angles])
  cs.append([rgb(knit(y))*(.96+.06*sin(u*7+6*y)+.05*cos(13*u)*smooth((1.23-y)/.09)) for u in angles])
 grid('Jade cardigan',rows,jade,torso,closed=False,colors=cs)
 # Welt, decorative saddle stitching and small brass fasteners.
 for s in (-1,1):
  placket=[pt(row,s*row[-1],.001) for row in body]
  ribbon('Button band',placket,.011,.0065,edge,torso,n=10,steps=1)
  ribbon('Ivory binding',[pt(row,s*(row[-1]-.046),.004) for row in body[:-6]],.002,.0025,ivory,torso,n=7,steps=1)
  for row in body[[5,14,20,26]]:
   x,y,z=pt(row,s*(row[-1]+.023),.009)
   if s==1:
    ball('Button', (x,y,z),(.0063,.0063,.0032),gold,torso,n=10,h=6)
   else:
    ribbon('Button loop',[(x-.004,y,z),(x+.004,y,z)],.0014,.0014,'#113F45',torso,n=6,steps=1)
  line=[]
  for u in np.linspace(.55,1.28,14):
   y=1.042-(u-.55)*.076
   row=[y]+[np.interp(y,body[:-3,0],body[:-3,j]) for j in (1,2,3)]
   line.append(pt(row,s*u,.004))
  ribbon('Welt pocket',line,.006,.004,edge,torso,steps=1)
  ribbon('Welt piping',[(x,y+.004,z+.002) for x,y,z in line],.0014,.002,'#65B4A0',torso,steps=1)
 # A small embroidered sprig, permanently sewn on the shirt.
 for i in range(3):
  ball('Embroidered leaf',(.086+i*.009,1.19+.006*(i%2),.111-i*.004),(.0045,.009,.003),ivory if i==1 else gold,torso,n=10,h=6,rot=.65-i*.65)
for side,s in [('left',1),('right',-1)]:
 lower(side,s);arm(side,s)
outfit()
add_hands(bones,parts)
round_palms(parts,OUT.parent/"life-wuri-qa"/"palm")
portrait(skin)
write(OUT/'xiaohe.vrm',bones,parts)
v=np.vstack([p['verts'] for p in parts])
print('bones',len(bones),'triangles',sum(len(p['faces']) for p in parts),'bbox',v.min(axis=0),v.max(axis=0))
