import {T,V,PI,sin,cos,abs,max,min,lerp,curve,ease,B,span,blink,at,group,box,flat,player,sides,createStage,glow,star,wash,label,title} from './stage.mjs'
import {makeBedroom} from './bedroom.mjs'

// A curved pair of dental arches, in the head's local frame.
function smile(d){
 const lips=[],head=d.raw('head'),g=group(head,0,.019,.19)
 d.v.scene.traverse(m=>{if(m.isSkinnedMesh&&/^(Mouth|Teeth|LowerLip|UpperLip|LipBase|Tongue)/.test(m.name))lips.push(m)})
 const enamel=[]
 const plate=new T.Shape()
 plate.moveTo(-.110,.028);plate.quadraticCurveTo(0,-.001,.110,.028)
 plate.bezierCurveTo(.079,-.062,-.079,-.062,-.110,.028)
 const geo=new T.ShapeGeometry(plate,38),v=geo.attributes.position
 for(let i=0;i<v.count;i++)v.setZ(i,-.016*(v.getX(i)/.11)**2)
 at(g,new T.Mesh(geo,flat(0x241429,{side:T.DoubleSide})))
 for(const row of [1,-1])for(let k=-4;k<=4;k++){
  const f=k/4,x=k*.0216,h=.0245*(1-.48*f*f)
  const mat=flat(0xfffbdf),m=box(g,mat,x,.0195*f*f-.0097+row*(.00065+h*.5),.0016-.016*(x/.11)**2,.0213,h,.009,.0032)
  m.rotation.set(0,.23*f,.42*f,'ZYX')
  enamel.push({row,k,m,mat})
 }
 const tooth=box(g,flat(0xffeda4),0,-.006,.009,.030,.033,.010,.005)
 return {g,set(open,warm,count,mode){
  for(const m of lips)m.visible=open<.052
  g.visible=open>.04
  g.scale.set(.65+.35*open,max(.035,open),1)
  tooth.visible=mode
  for(const {row,k,m,mat} of enamel){
   m.visible=!mode
   const active=abs(k)<=count
   mat.color.set(row>0?0xf2fcff:0xd7efff).lerp(new T.Color(row>0?0xffed9b:0xffb447),warm)
   if(!active)mat.color.multiplyScalar(.12)
  }
 }}
}
export async function setup(width,height){
 const F=createStage(width,height),{scene,c,shoot,point,light}=F
 const room=makeBedroom(T,scene)
 const jaw=await (await fetch('/output/q-comedy/jaw.json')).json()
 const [d,s,l,w]=await Promise.all([['damin',1.29],['second',1.30],['second-one',1.26],['mswei',1.65]].map(z=>player(z[0],scene,z[1])))
 const teeth=smile(d)
 const sky=at(scene,new T.HemisphereLight(0xe4eeff,0xf6c399,1.4))
 const key=light(0xffdeac,1.65,-3, 4,4)
 const moon=light(0x83b1ff,.4,3,3,-3)
 const beam=at(scene,new T.PointLight(0xb0e9ff,.1,2.1,1.45))
 const bounce=at(scene,new T.PointLight(0xffbc59,.1,2,1.75))
 let lit,warm,open,one,count
 function step(t,reset){
  const trigger=t>=3.3&&t<6.75||t>=9.1
  lit=trigger?0:1
  const night=ease(t,4.22,5.55)*(1-ease(t,6.76,7.02))
  warm=ease(t,14.22,14.64)
  open=max(night,ease(t,9.78,10.39))
  one=t>=22.61
  count=4-[21.05,21.42,21.79,22.16].filter(k=>t>=k).length
  const switched=lit ? 1:0
  const dim=one?.42:1
  const light=lit?1:.052+.048*warm
  key.intensity=1.46*light
  sky.intensity=1.56*light
  sky.color.set(lit?0xfff5f0:0x819cfc)
  moon.intensity=lit?.69:.13
  room.lamp.intensity=1.2*switched;room.bulb.emissiveIntensity=.72*switched
  room.switches.rotation.x=lit?-.24:.24
  const press=B(t,14.23,.20)
  const snooze=span(t,7,9.9,.18)
  const shake=B(t,6.91,.27)
  const bit=B(t,22.64,.18)
  const pulse=.01*cos(t*4)
  const grin=one?.40+.04*sin(16*t):open
  teeth.set(grin,warm,count,one)
  d.pose(0,.693-d.hip*d.scale+pulse-.019*press,-.118,0,-.105-.18*shake,
    .142+.065*press-.084*snooze+.034*sin(3*t),.15*B(t,2.32,1.35)+.175*B(t,13.1,1.24)+.31*B(t,19.0,1.45),
    .03*sin(3*t)+snooze*.21-.12*press-.12*bit)
  d.sit()
  const eyesClosed=max(snooze,span(t,3.16,4.23,.32),press)
  d.face({blink:max(eyesClosed,blink(t,.62,2.09,5.42,11,15.13,20.52,22.62)),brow:one||t>=6.75&&t<=7.13?'browSurprise':'auto',
    happy:open*.73,x:.88*B(t,2.02,1.8)+.93*B(t,18.6,1.65),y:.57*B(t,13.7,1)})
  d.update(reset)
  for(const [p,x,delay] of [[s,1.04,0],[l,-1.04,.25]]){
   const u=t-delay
   const speaking=p===s?jaw.one[Math.round(t*48)]||0:0
   const laugh=ease(u,23.02,23.5)
   const curious=span(u,4.73,7.1,.47)+ease(u,10.08,10.75)
   const awake=1-max(span(u,2.8,5.44,.4),span(u,7.46,10.25,.4))
   const wiggle=sin(u*24)*laugh
   p.pose(x,.68-p.hip*p.scale+.008*sin(u*4)+.016*wiggle,-.063,-x*.21,-.08,
    .13+.03*cos(u*3)-.11*speaking+.1*wiggle,-x*(.31*curious-.25*speaking),.12*sin(u*2)+x*.11+wiggle*.11)
   p.sit()
   const lift=p===s?span(t,17.12,20.27,.32):0
   if(lift){
    p.hand('left',1,[.88,-.92+.78*lift,.31],[.2,.95,.56],-.16)
   }
   p.face({happy:laugh,blink:max(1-awake,blink(u,1.57,6.84,11.77,14.41,16.63,19.51,21.98)),x:-x*(.72*curious)+speaking*.58,y:.12,
    brow:curious&&!laugh?'browSurprise':'auto',mouth:speaking?{aa:speaking}:curious&&awake&&!laugh?{oh:.48+.22*cos(6*u)}:null})
   p.update(reset,lift?'point':'relaxed',lift||.7)
  }
  const walkTo=span(t,0,1.69,.46)+span(t,11.39,12.81,.45)
  const tap=span(t,13.69,14.94,.46)
  const switching=B(t,3.3,.53)+B(t,6.75,.47)+B(t,9.1,.49)
  const moved=t>=12.7
  w.root.visible=t<16.51
  if(!moved){
   const x=curve(t,0,3.56,1.82,2.85,11.42,2.85,12.65,1.95)
   const yaw=-1.19-.21*switching+.39*B(t,7.82,.91)
   w.pose(x,0,curve(t,0,-.50,1.8,-1.16,11.4,-1.16,12.7,.18),yaw,.04,.12,.24-.53*switching,.08*sin(t*3))
   w.walk(t,walkTo)
   const goal=V(2.25,1,-1.48)
   w.reach('right',-1,goal,[-1,-1,-.1],[-.10,.10,1],switching)
  }else{
   w.pose(.727,.355,.123,-1.14,.31+.13*tap,.03+.17*tap,.23,.02)
   w.bone("rightUpperLeg").rotation.x=.85;w.bone("leftUpperLeg").rotation.x=.85
   w.reach('right',-1,V(.23-.063*tap,1.429+.062*(1-tap),.106),[-.8,-1,-.5],[-.08,.36,1],tap)
  }
  const a=jaw.lights[Math.round(48*t)]||0
  w.face({focused:ease(t,5.48,6.23)*(1-ease(t,14.31,15.33))*.77,
   blink:blink(t,1.04,2.34,6.85,8.47,11.44,15.26),brow:t>10&&t<14.42?'browFurrow':'auto',
   happy:ease(t,14.56,15.35)*.64,x:-.45,y:-.11,mouth:a>.028?{aa:a}:null})
  w.update(reset,switching>.2||tap>.2?'point':'relaxed',.98)
  const pos=teeth.g.getWorldPosition(V())
  beam.position.copy(pos).add(V(0,.03,.33))
  beam.intensity=dim*open*(.252+.018*cos(t*14))*(.42+.145*count)
  beam.color.set(0x8fddff).lerp(new T.Color(0xffb333),warm)
  bounce.position.copy(pos).add(V(0,-.026,.10))
  bounce.intensity=.021*open*dim
  bounce.color.copy(beam.color)
 }
 function film(t){
  const focus=teeth.g.getWorldPosition(V())
  if(t<2.83){
   const q=ease(t,0,2.85)
   shoot([-.47+.75*q,2.14-.30*q,5.02-.48*q],[.54,1.08,-.13],47-6*q)
  }else if(t<3.74||t>=6.31&&t<6.95||t>=8.61&&t<9.43){
   shoot([1.74,1.29,.05],[2.57,1.10,-1.4],39,.045)
  }else if(t<6.31||t>=9.43&&t<11.42){
   const u=t<6.31?ease(t,3.74,6.25):ease(t,9.43,11.34)
   shoot([.16-.16*u,1.53-.27*u,2.75-1.63*u],[0,1.17-.04*u,-.035],42-7*u)
  }else if(t<8.61){
   shoot([.40,1.30,1.56],[.018,1.19,0],33,.055)
  }else if(t<12.7){
   shoot([-.3,1.62,3.56],[.81,1.10,-.13],38)
  }else if(t<14.97){
   shoot([.1,1.40+.02*B(t,14.23,.14),2.32-.37*ease(t,12.7,14.2)],[.32,1.34,.04],36,-.028)
  }else if(t<16.51){
   shoot([-.21,1.38,1.56],[.02,1.185,.07],32)
  }else if(t<20.31){
   const k=ease(t,16.51,18.34)
   shoot([.46+.27*k,1.45-.19*k,2.05-.65*k],[.829+.14*k,1.12,-.022],35)
  }else if(t<23.38){
   const u=ease(t,20.31,22.76)
   shoot([.04,1.29,1.52-.54*u],[0,1.15,.06],37-4*u)
  }else shoot([-.09,1.54,3.05+.24*ease(t,23.38,25)],[0,1.12,0],35)
  const [x,y]=point(focus)
  const fore=point(focus.clone().add(V(.1,0,0)))
  const r=abs(fore[0]-x)
  if(!lit)wash(c,'#080b2f',.13)
  if(!lit&&open<.3)wash(c,'#010109',(t>6?.37:.84)*(1-open/.3))
  const peak=B(t,14.39,.28)+B(t,22.66,.22)
  if(open>.01&&t<6.31||t>=9.48&&open>.01){
   if(t<16.51||t>20.31){
    glow(c,x,y,r*(one?.99:2.78),warm>.5?'#ffac29':'#72e5ff',open*(one?.61:.43))
    const shine=one?x+.17*r:x+r*.94
    star(c,shine,y-(one?.14:.24)*r,(.10+.038*sin(t*8)+peak*.185)*r*open,'#fffed4',.23)
   }
  }
  if(peak>.06)for(let j=0;j<12;j++){
   const a=j*2.4,h=r*(1.16+.46*sin(j*4))
   star(c,x+h*cos(a),y+h*sin(a),14*peak,'#fff4a9',a+t)
  }
  if(t>=7.16&&t<8.55){
   for(let j=0;j<3;j++){
    const k=(t*1.09+j/3)%1
    label(c,'Z',1070+201*k,528-381*k,39+58*k,'#f8f6ff','#393553',-.31+.21*k)
   }
  }
  if(t>21&&t<23.37){
   for(let j=0;j<6;j++){
    const active=j<(one?1:count+2)
    c.fillStyle=active?'#ffda68':'#382640';c.beginPath()
    c.roundRect(661+48*j,794,38,22,8);c.fill()
   }
  }
  if(t>.98&&t<2.83)label(c,'好啦，該睡覺囉。',1130,793,46)
  if(t>17.68&&t<20.23)label(c,'媽，留一格，我怕黑。',800,794,54,'#fff5bf','#1d1639')
  title(c,t,'誰還沒睡？','#ffd668')
 }
 return F.run(step,film)
}
