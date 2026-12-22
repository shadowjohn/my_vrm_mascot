import {T,V,PI,sin,cos,abs,max,min,ease,span,B,blink,player,sides,group,at,oval,createStage,glow,star,label,title,rays,wash} from './stage.mjs'
import {makeLiving} from './living.mjs'
import {gamepad,arcade,cleaning} from './arcade.mjs'
import {meter,menace,tag,wind} from './comic.mjs'

export async function setup(width,height){
 const F=createStage(width,height),{scene,c,shoot,point,light}=F
 const room=makeLiving(T,scene), tv=arcade(room.screen), jobs=cleaning(scene)
 const cast=await Promise.all(['hayama','xiaohei','zhengwei','damin','mswei'].map((id,k)=>player(id,scene,[1.20,1.17,1.16,1.25,1.43][k])))
 const [h,b,z,d,w]=cast,team=cast.slice(0,4)
 const pads=team.map((p,i)=>gamepad(p,[0x3a9fff,0x22dfa8,0xff615b,0xffcd38][i]))
 const shadows=cast.map((p,i)=>oval(scene,0,0,.88,.70,.54))
 const sky=at(scene,new T.HemisphereLight(0xfff4ef,0xffd3b9,1.45))
 const key=light(0xffe9cb,1.62,-3,4,3)
 const rim=light(0x9bdcff,1.15,1,3,-4)
 const flash=at(scene,new T.PointLight(0xff311d,0,3,1.6))
 const castLight=at(scene,new T.PointLight(0x8eeaff,.24,3.9,1.7),0,1.18,1.48)
 const spin=t=>{
  const u=max(0,min(t,29.70)-24.11),r=1.55
  return 2*PI*(u<=r?u*u/(2*r):u-r*.5)/.535
 }
 function step(t,reset){
  const chores=t>=13&&t<20.35
  room.tv.visible=t>=2.35&&t<3.90
  if(room.tv.visible)tv(t)
  room.sofa.visible=!room.tv.visible
  room.chair.visible=room.chairShade.visible=!chores
  const danger=span(t,5.2,13,.47), fury=span(t,9.75,12.88,.47)+span(t,22.45,24.17,.24)
  sky.intensity=1.37-.4*danger-.46*fury
  key.intensity=1.62-.76*fury
  rim.intensity=1.02+fury*1.26
  castLight.intensity=chores?0:(.22+.08*sin(t*27))*(1-danger)
  flash.intensity=(.4+.035*sin(t*47))*fury+.51*B(t,11.78,.17)
  const theta=spin(t),spinUp=ease(t,24.11,25.97)
  room.chair.rotation.y=theta
  for(const [k,p] of team.entries()){
   const last=p===d,work=chores&&k===(t<15.4?0:t<17.9?1:2)
   p.root.visible=t<13||work||(last&&t>=20.35)
   shadows[k].visible=work||(!last&&t<13)
   const pad=pads[k]
   pad.visible=t<12.58||last&&!chores
   if(!p.root.visible||work)continue
   const u=t+k*.61,jitter=sin(t*21+k*3)
   const rejoice=span(t,3.67,5.24,.35),stun=ease(t,6.6+.27*k,7.1+.27*k)*(1-ease(t,9.45,10.2))
   const freeze=last?0:stun
   const panic=last?ease(t,23.9,24.43):freeze
   const press=1-panic
   const run=last?0:ease(t,12.49,13)
   const jump=sin(PI*run)
   const q=last?theta:[.167,.074,-.064][k]+.43*freeze-1.33*run
   const x=last?1.4+.088*sin(q):[-1.96,-.938,.074][k]-run*(1.63-.52*k)
   const y=.526-p.hip*p.scale+.013*cos(u*12)*press+.019*panic*sin(t*23)+.1*jump+.055*rejoice
   const z=last?.38+.088*cos(q):-.064+run*(.89+.38*k)
   const cheek=last?span(t,20.35,22.65,.27):0
   p.pose(x,y,z,q,.061-.19*panic-.14*rejoice+.26*run,.013-.066*cos(u*6)-.051*rejoice+.094*panic,
    .061*sin(u*8)+.65*freeze+.34*stun*(last?1:0)-.54*B(t,24.39,.50),.078*sin(u*7)+.12*stun+.2*spinUp*sin(t*14))
   p.sit(t,.055+.24*rejoice+(last?.48:.213)*panic)
   if(run)p.walk(t*1.94,1.02)
   const lift=.038*abs(cos(8*u))+.105*rejoice+.053*cheek
   pad.position.set(.024*sin(u*9),.443+lift-.072*freeze,.278+.024*sin(u*7)+.085*rejoice)
   pad.rotation.set(.31+.18*cos(u*9),.05*sin(t*7),.17*sin(u*14)+.32*rejoice*sin(t*10))
   if(last&&t>=24.1){
    pad.position.set(.389+.075*spinUp,.63+.17*spinUp,.158)
    pad.rotation.z=1.17
   }
   if(!run)for(const [n,s] of sides){
    if(last&&t>=24.1&&s<0)p.hand(n,s,[-1,.06+sin(14*t)*.44,.36],[-.3,.89,.21],-.11)
    else p.reach(n,s,pad.localToWorld(V(last&&t>=24.1?-.045:.111*s,-.013,-.028)),[s,-1,-.3],[-.5*s,.2,1])
   }
   const glee=max(rejoice,cheek,last?press*.96:.49*press)
   p.face({blink:max(blink(u,.41,2.1,4.01+k*.34,8.11,11.14,14.6,22.9,28.06),.82*B(t,24.35,.21)),
    happy:glee,x:freeze*.95+sin(u*5)*.32-.75*B(t,24.29,.45),y:-.06+.45*panic,
    brow:panic>.32||run?'browSurprise':'auto',mouth:panic>.24||run?{oh:.8+.155*cos(t*27)}:null})
   p.update(reset,panic>.4?'open':'fist',.7)
   shadows[k].position.set(x,.429*(1-run)+.026,z)
  }
  jobs.update(t,h,b,z)
  if(chores){
   const k=t<15.4?0:t<17.9?1:2,p=team[k],r=p.root.position
   p.face({brow:'browFurrow',blink:blink(t,13.45,14.59,15.97,16.68,18.04,19.62),x:.45*sin(t*9),y:-.48,mouth:{oh:.41+.29*cos(t*22)}})
   p.update(reset||abs(t-[13,15.4,17.9][k])<.022,k?'relaxed':'fist',.76)
   if(k===2)jobs.connect(z)
   shadows[k].position.set(r.x,.024,r.z)
  }
  w.root.visible=shadows[4].visible=t>=5.21&&!chores
  if(w.root.visible){
   const entry=ease(t,5.21,6.65),late=t>=20.35
   const wx=late?.18:2.88-.205*entry,wz=late?.61:-1.94+1.66*entry
   const chuckle=ease(t,27.83,28.39)
   w.pose(wx,.016*chuckle*cos(t*31),wz,late?.65:-.32,.016+.062*fury+.104*chuckle,.129-.17*fury-.12*chuckle+.08*chuckle*sin(t*29),
    late?.27:.05,.083*cos(3*t)+.074*chuckle*cos(21*t))
   const walking=span(t,5.21,6.66,.19)
   if(walking)w.walk(t,walking)
   else for(const [n,s] of sides){
    if(fury>.25)w.hand(n,s,[.8*s,-1,.19],[-.71*s,-.69,.57])
    else w.reach(n,s,w.toWorld(-s*.082,.477+.047*s,.146),[s,-1,.11],[-s,0,.12])
   }
   w.face({focused:1-chuckle,happy:chuckle,brow:chuckle>.4?'auto':'browFurrow',
    blink:blink(t,6.36,8.98,10.18,21.23,25.76,28.61,29.42),x:late?.74:-.42,y:-.17})
   w.update(reset,fury>.2?'fist':'relaxed',.74)
   shadows[4].position.set(wx,.025,wz)
   flash.position.set(wx+(late?.52:-.13),.94,wz+.53)
  }
 }
 function film(t){
  const head=(p,x=0,y=.115,z=.18)=>p.raw('head').localToWorld(V(x,y,z))
  if(t<2.35){
   const u=ease(t,0,2.3)
   shoot([.16-.44*u,1.44-.23*u,4.0-.29*u],[-.105,.85,-.31],42-1.4*u,-.021*u)
  }else if(t<3.90){
   const u=ease(t,2.35,3.65)
   shoot([.39-.25*u,1.716+.086*u,-1.08+1.48*u],[0,1.0,2.75],36-5*u)
  }else if(t<5.21){
   const u=ease(t,3.9,5.21)
   shoot([.84+.27*u,1.21,2.08-.33*u],[1.374,1.03,.52],39,-.072)
   rays(c,800,450,.37)
  }else if(t<6.62){
   const u=ease(t,5.21,6.62)
   shoot([2.13+.06*u,.41+.43*u,.38+1.015*u],[2.85-.18*u,.78+.205*u,-1.9+1.62*u],40-6*u,.043)
   wash(c,'#dd1a22',.21*B(t,5.29,.24));rays(c,800,399,.58)
  }else if(t<9.75||t>=12.42&&t<13){
   shoot([.46,1.47,4.38-.10*sin(t*2)],[.24,1.00,-.34],43)
   if(t<9.75){
    label(c,'戰 鬥 力',800,78,54,'#ffe37d')
    for(const [k,p] of team.entries()){
     const [x,y]=point(head(p,0,.435,0))
     meter(c,t,x,y-38,k)
     if(k!==3&&t>7.23+.31*k)label(c,'!',x+89,y+123,77,'#ffc947','#582638',.19)
    }
   }else{
    rays(c,800,418,.69)
    if(t>12.58)label(c,'快！',709,257,107,'#fff3b3','#4d1620',-.14)
   }
  }else if(t<12.42||t>=22.45&&t<24.11){
   const stare=t>22
   const u=stare?ease(t,22.45,23.85):ease(t,9.75,11.86)
   const focal=head(w,0,.087,.081)
   const eye=focal.clone().addScaledVector(stare?V(.737,-.068,.676):V(-.222,-.082,.975),stare?1.36-.52*u:1.72-.62*u)
   const tremor=B(t,stare?23.85:11.79,.49)
   eye.x+=.015*cos(t*71)*tremor;eye.y+=.024*sin(t*39)*tremor
   shoot(eye.toArray(),focal.toArray(),stare?34:39,-.065+.117*u)
   menace(c,t,point(head(w,.069,.107,.188)))
  }else if(t<20.35){
   const k=t<15.4?0:t<17.9?1:2
   if(k===0)shoot([.63-.53*ease(t,13,15.4),1.04,3.32],[.06,.607,1.34],43,-.045)
   if(k===1)shoot([1.31-.24*ease(t,15.4,17.9),1.22,-1.94],[0,.844,-2.51],43,.048)
   if(k===2)shoot([-2.22-.16*ease(t,17.9,20.35),1.09,-2.13],[-3.44,.82,-2.981],38,-.045)
   tag(c,t,k,point([jobs.broom,jobs.plate,jobs.cloth][k].getWorldPosition(V())))
  }else if(t<22.45){
   const u=ease(t,20.35,22.19)
   shoot([1.24-.43*u,1.12,1.79+.84*u],[1.393-.57*u,.995,.56],39)
   const [x,y]=point(head(d,.27,.25,.01))
   label(c,'♪',x,y+23*sin(t*14),82,'#ffe63c','#401647',.12)
  }else{
   const u=ease(t,24.11,25.94),v=ease(t,27.48,29.69)
   const kick=B(t,29.71,.28)
   shoot([1.77-.71*u+.11*sin(3*t)*u,1.162+.34*u+.12*sin(t*4)*u,
    2.07+1.41*u-.58*v-.21*kick],[1.41-.49*u-.09*v,.988-.24*u+.139*v,.37],40-.045*v,
    -.048*cos(t*7)*u)
   const [x,y]=point(V(1.40,.826,.38))
   wind(c,t,x,y)
   if(t>29.68){
    const [tx,ty]=point(head(d,.037,.023,.21))
    star(c,tx,ty,48*B(t,29.81,.17),'#fff6a4',.23)
    rays(c,x,y,.88*B(t,29.73,.17))
   }
   if(t>=28.07){
    const [wx,wy]=point(head(w,-.301,.23,0))
    for(let i=0;i<3;i++){
     const q=(t*1.7+i/3)%1
     label(c,'哈',wx-q*142,wy-q*159,56+25*q,'#ffdc63','#401b3b',-.17-.28*q)
    }
   }
  }
  title(c,t*1.067,'魏小姐的殺氣','#ff695a')
 }
 return F.run(step,film)
}
