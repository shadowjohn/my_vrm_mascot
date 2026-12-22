import {T,V,PI,sin,cos,abs,max,min,ease,lerp,B,span,blink,group,at,box,ball,oval,curve,player,sides,createStage,label,star,glow,wash,rays} from './stage.mjs'
import {makeLiving} from './living.mjs'
import {supper,sticks,battlePlan,fire} from './supper.mjs'
import {wind} from './comic.mjs'

const beats=[[13.35,0,1],[14.35,2,3],[15.25,1,2],[16.2,3,0],[17.05,2,0],[17.85,1,3],[18.61,0,1],[19.36,2,3]]
const yaw=[0, .863,1.789,-1.77,-.864]
const face=(p,x=0,y=.117,z=.197)=>p.raw('head').localToWorld(V(x,y,z))
const palm=(p,side='right')=>p.bone(side+'Hand').localToWorld(V(side==='right'?-.038:.038,0,0))
const hero=(t)=>t<4? -1:t<6.27?0:t<8.28?1:t<10.32?2:t<12.69?3:-1

export async function setup(width,height){
 const F=createStage(width,height),{scene,c,shoot,light,point}=F
 const room=makeLiving(T,scene)
 room.sofa.visible=room.tv.visible=false
 const props=supper(scene)
 const {table,melon,setting}=props
 const cast=await Promise.all(['damin','second','second-one','abao','mswei'].map((id,i)=>player(id,scene,[1.31,1.32,1.31,1.26,1.30][i])))
 const [d,s,o,a,w]=cast
 const scroll=battlePlan(a)
 const pairs=[0xad201a,0x126156,0x443479,0x15528e].map(color=>sticks(scene,color))
 const chairs=cast.map((p,i)=>{
  if(!i)return room.chair
  const g=group(scene)
  box(g,0xa6472b,0,.36,0,.673,.111,.531,.039)
  box(g,0xffc456,0,.425,0,.647,.077,.509,.033)
  box(g,0x87321d,0,.65,-.297,.65,.325,.084,.038)
  for(const x of [-.247,.247])for(const z of [-.166,.166])box(g,0x773416,x,.211,z,.072,.417,.072,.012)
  return g
 })
 const bowls=yaw.map(setting)
 const sky=at(scene,new T.HemisphereLight(0xfff4e2,0xffdbab,1.43))
 const key=light(0xffe1be,1.55,-2,4,3),back=light(0x87cdff,1.29,2,3,-3)
 const broth=at(scene,new T.PointLight(0xff9535,.25,2.2,1.3),0,1.35,.046)
 const burn=at(scene,new T.PointLight(0xff6b13,0,2,1.52))
 const breathe=fire(scene)
 const spark=V(),landing=V(),from=V(),target=V()
 let hit=0,hot=0,angle=0
 const flight=(u,end)=>V(.245*sin(PI*u),.983+4*1.58*u*(1-u),-.013).addScaledVector(end.clone().sub(V(0,.983,-.013)),u)
 function step(t,reset){
  const focus=hero(t)
  const battle=span(t,3.65,24.51,.36)
  const lift=span(t,23.23,28.49,.56)
  const feed=ease(t,25.82,27.92)
  const bite=span(t,31.43,33.29,.48)
  const blaze=ease(t,34.7,35.18),spin=max(0,t-35.45)
  angle=spin<.73?spin*spin*6.92:(spin-.365)*10.10
  hot=blaze*(.90+.1*sin(t*32))
  const energy=ease(t,35.45,36.31)
  hit=0
  const attack=[0,0,0,0]
  for(const [j,[t0,i,k]] of beats.entries()){
   const pulse=B(t,t0,.435)
   if(pulse){
    attack[i]=max(attack[i],pulse)
    attack[k]=max(attack[k],B(t,t0,.34))
    if(t0===19.36){attack[0]=pulse;attack[1]=pulse}
    spark.set(.106*sin(j*4),1.163+.058*sin(j*5),.106*cos(j*8))
    hit=max(hit,B(t,t0,.155))
   }
  }
  const pull=ease(t,35.1,36.18)
  props.simmer(t)
  table.position.z=pull*.27
  room.chairShade.position.set(0,.023,-1.35-pull*.34)
  const showMap=span(t,10.36,12.68,.48)
  scroll.visible=showMap>.018
  scroll.position.y=.392+.116*showMap
  scroll.scale.x=max(.03,ease(t,10.81,11.41))
  scroll.rotation.set(.066,0,.066*sin(t*7))
  for(const [k,p] of cast.entries()){
   const dad=p===d,wei=p===w
   const look=span(t,19.62,24.17,.42)
   const grin=span(t,28.54,32.65,.71)
   const shriek=dad?blaze:0
   const launch=attack[k]||0
   const steal=k===1?B(t,7.21,.61):k===2?B(t,9.26,.56):0
   const bow=dad?B(t,5.26,.59):0
   const wriggle=sin(7*t+k*2.55)
   const jump=dad?-.055*bow-.038*launch+.04*blaze*sin(t*32):-.049*steal
   const radius=1.266+(dad?.43*pull:0),th=yaw[k]+(dad?angle:0)
   const cx=-radius*sin(yaw[k]),cz=-radius*cos(yaw[k])
   chairs[k].position.set(cx-.048*sin(yaw[k]),0,cz-.048*cos(yaw[k]))
   chairs[k].rotation.y=th
   const laughing=!dad?ease(t,35.78+k*.136,36.54+k*.136):0
   const turn=wei?.47*feed:(dad?.49: .27)*span(t,24.34,28.74,.43)
   const lean=.055+.161*launch+.121*steal+(wei?.19*feed*lift:0)-shriek*.235
   p.pose(cx+.04*sin(th),.541-p.scale*p.hip+jump+.007*wriggle+laughing*.018*sin(23*t),cz+.04*cos(th),th+(wei?-.49*feed*lift:0),
    lean,.085-.437*look+.107*bow-.096*bite-.25*shriek-.065*launch+.046*wriggle,
    turn+.078*sin(4*t+k)+.131*launch,.024*wriggle+(k===2?-.16*steal:0)+laughing*.12*sin(t*19))
   p.sit(t,.04+.17*launch+.42*shriek)
   const happy=dad?grin+.73*(1-battle)*(1-ease(t,4.06,4.26)):max(laughing,.52*(1-battle),wei?.75*feed:0)
   const focused=wei?battle*.25:battle*(1-.74*look)
   const yuck=dad&&t>32.89
   p.face({happy,focused,brow:yuck||look>.5?'browSurprise':'auto',x:.51*turn+.21*sin(t*3+k),y:-.57+.98*look+.74*shriek,
    mouth:yuck?{oh:blaze?.93:.32+.09*wriggle}:dad&&bite>.11?{aa:bite}:look>.37?{oh:.64}:null,
    blink:max(blink(t+k*.43,1.82,4.77,8.07,12.47,21.94,25.33,27.74,30.86,34.16,35.36,37.14),dad?.74*B(t,32.95,.255):0)})
   if(wei){
    const reach=p.toWorld(-.187+.135*feed,.751-.148*feed,.224+.164*feed)
    p.reach('right',-1,reach,[-1,-.32,-.41],[-.1,.29,1],lift)
    p.hand('left',1,[.36,-1,.23],[-.36,.371,1])
   }else{
    let gx=-.168+.072*launch,gy=.52+.047*launch+.19*steal,gz=.253+.105*launch
    if(dad&&t>30.25){gx=-.099;gy=.504+.107*bite;gz=.286}
    if(dad&&bow>.01){gx=lerp(gx,-.185,bow);gy+=.245*bow;gz-=.06*bow}
    if(showMap&&k===3){
     for(const [n,sign] of sides)p.reach(n,sign,p.toWorld(sign*.24*scroll.scale.x,.496,.252),[sign,-1,-.1],[0,0,1])
    }else if(shriek>.15){
     for(const [n,sign] of sides)p.hand(n,sign,[sign,.17+.43*sin(t*18),.1],[sign*.34,.95,.19])
    }else{
     p.reach('right',-1,p.toWorld(gx,gy,gz),[-1,-1,-.12],[.19,.18,1])
     if(!dad||t<30.26)p.hand('left',1,[.56,-1,.12],[-.15,.3,1],.21)
     else p.reach('left',1,p.toWorld(.096,.504+.107*bite,.285),[1,-1,-.1],[0,0,1])
    }
   }
   p.update(reset,wei&&lift>.06?'fist':k===0&&shriek?'open':bow>.3?'point':'fist',.75)
   if(k<4){
    const m=pairs[k]
    m.pivot.visible=t<3.8||((k===1||k===2)&&focus===k)||t>=12.68&&t<20.91
    from.copy(palm(p))
    const aim=p.toWorld(-.029,.481,.63)
    if(focus===k&&k!==0)aim.copy(p.toWorld(-.13-.18*steal,.82+.17*steal,.54+.18*steal))
    if(t>=12.68){
     const u=sin(t*9+k)
     aim.set(-.38*sin(th)+.076*u,1.081+.139*cos(8*t+k*4),-.38*cos(th)+.105*cos(u*4))
     aim.lerp(spark,launch)
     if(t>19.37)aim.lerp(V(0,.948,0),ease(t,19.37,19.71)*(1-ease(t,19.78,20.1)))
     aim.y+=B(t,19.97,.235)*.361
    }
    m.set(from,aim)
   }
  }
  const bowl=bowls[0]
  bowl.position.set(0,.676+.101*bite,-.791-.055*bite)
  const place=bowl.localToWorld(V(0,.188,0))
  landing.copy(palm(w)).add(V(0,.077,0))
  if(t<19.75)melon.position.set(.008*sin(t*4),.965+.007*sin(t*12),.009*cos(4*t))
  else if(t<24.05)melon.position.copy(flight((t-19.75)/4.30,landing))
  else melon.position.copy(landing).lerp(place,ease(t,27.96,28.28))
  const mouth=face(d,0,.011,.214)
  if(t>=28.28)melon.position.copy(place).lerp(mouth,ease(t,32.09,32.89))
  melon.visible=focus===-1&&t<32.94
  melon.scale.setScalar(1-ease(t,32.60,32.95))
  melon.rotation.set(t*1.87,t,0)
  const jet=V(.652+.096*sin(15*t),1,.54).applyAxisAngle(V(0,1,0),angle)
  breathe(t,mouth,jet,hot)
  burn.position.copy(mouth).addScaledVector(jet,.32);burn.intensity=.47*hot
  sky.intensity=1.42-.42*battle;key.intensity=1.59-.32*battle;back.intensity=1.29+.89*battle
  broth.intensity=.24+.041*sin(t*16)
 }
 function film(t){
  const heroId=hero(t),pos=melon.position,mono=t>=3.81&&t<24.36
  function visibility(only){
   cast.forEach((p,k)=>{
    const visible=!only||only.includes(k)
    p.root.visible=chairs[k].visible=visible
    if(k<4)pairs[k].pivot.visible&&=visible
   })
  }
  function take(eye,centre,fov,roll=0){
   c.save()
   if(mono)c.filter='grayscale(1) contrast(1.18)'
   shoot(eye,centre,fov,roll)
   c.restore()
  }
  visibility(null)
  table.visible=heroId===-1
  if(t<2.47){
   const e=ease(t,0,2.5)
   take([.42-.64*e,2.41-.66*e,3.11-.41*e],[0,.83,-.16],47-3*e)
  }else if(t<4){
   const e=ease(t,2.47,3.78)
   take([.22-.19*e,1.68-.27*e,.88-.26*e],[0,.92,0],39-8*e)
   glow(c,...point(pos),164,'#ffb131',.38)
  }else if(heroId>=0){
   visibility([heroId])
   const p=cast[heroId],k=heroId
   const u=ease(t,[4,6.27,8.28,10.32][k],[5.42,7.48,9.68,11.73][k])
   const pivot=face(p,0,k===3?-.034:.025,.093)
   const eye=pivot.clone().add(V(.28-.51*u, .15-.16*u,1.59-.33*u+(k===3?.28:0)).applyAxisAngle(V(0,1,0),yaw[k]))
   take(eye.toArray(),pivot.toArray(),37,.052*(k%2?-1:1))
   const flash=B(t,[5.25,7.22,9.24,11.35][k],.36)
   rays(c,800,420,.52*flash)
   if(!k){
    const [x,y]=point(face(d,.103,.126,.217))
    glow(c,x,y,162,'#e8ffff',flash);star(c,x,y,86*flash,'#ffffff',.38)
   }
   if(k===1||k===2)star(c,...point(pairs[k].pivot.localToWorld(V(0,0,.62))),54*flash,'#fffeda')
   label(c,['大閔','二世','二世之一','阿寶'][k],1284,734,78,'#fff8dd','#131015',-.085)
   label(c,['推鏡式','拔筷式','伏虎式','軍師'][k],1287,803,49,'#ffb745','#1b1025',-.085)
  }else if(t<19.75){
   const roll=hit*.042*cos(t*41),u=t-12.69
   if(t<14.86)take([-.54+.31*u,1.57-.14*u,1.81-.18*u],[0,1,-.15],41,roll)
   else if(t<17.56)take([.24*sin(3*t),3.78-.39*cos(3*t),.14],[0,.91,0],47,roll)
   else take([.49*sin(4*t),1.46+.17*cos(t*5),1.17],[0,1.043,0],39,roll)
   if(hit>.002){
    const [x,y]=point(spark)
    rays(c,x,y,hit*.93);glow(c,x,y,216,'#ffcc62',hit)
    for(let j=0;j<10;j++)star(c,x+(1-hit)*312*sin(j*4.3),y+(1-hit)*266*cos(j*4.3),hit*38,'#fff6af',j)
    star(c,x,y,97*hit,'#fff6ca',.48)
   }
  }else if(t<23.72){
   const u=ease(t,19.75,23.72),a=u*2*PI
   const r=1.46-.813*sin(u*PI)
   take([pos.x+sin(a)*r,pos.y+.39+.12*cos(a),pos.z+cos(a)*r],[pos.x,pos.y-.041,pos.z],36,.21*sin(3*t))
   const [x,y]=point(pos)
   rays(c,x,y,.51)
   for(let j=0;j<7;j++){
    const a=t*2+j*.896
    star(c,x+cos(a)*217,y+sin(a)*214,22+16*cos(5*a),'#ffe487',t)
   }
  }else if(t<25.82){
   visibility([4])
   take([.018,1.503,.44],[.651,1.27,-.636],33,-.037)
   const f=B(t,24.05,.28)
   rays(c,...point(pos),f);wash(c,'#fff6eb',f*.54)
   star(c,...point(pos),96*f,'#fff6a7')
  }else if(t<28.76){
   visibility([0,4])
   const u=ease(t,25.82,28.3)
   take([-.07-.17*u,1.604,.99-.27*u],[ .461-.242*u,1.052-.06*u,-.88],39,.02)
  }else if(t<35.51){
   visibility([0])
   const u=ease(t,28.76,31.30),v=ease(t,32.91,34.67)
   take([-.23+.25*u,1.51-.37*u+.23*hot,.48-.31*u-.31*v+.83*hot],[0,1.079+.056*v+ .293*hot,-1.019],37,-.022+.05*hot*sin(32*t))
   if(t<31.83){
    const q=span(t,29.33,31.81,.46)
    for(const side of [1,-1]){
     const [x,y]=point(face(d,.104*side,.093,.211))
     c.fillStyle='#65d9ffce';c.beginPath();c.ellipse(x,y+q*23,13*q,28*q,.3*side,0,PI*2);c.fill()
     star(c,x,y+18,10*q)
    }
   }
   if(t>=34.7){
    rays(c,800,414,.86*hot,'#ff9e22')
    glow(c,...point(face(d,0,.025,.221)),193,'#ff830c',hot)
   }
  }else{
   const u=ease(t,35.51,36.35)
   take([.284*sin(t*3),1.59+.21*u,1.26+1.76*u],[0,1.173,-.674],40,.048*cos(t*4))
   wind(c,t-10.95,...point(V(0,.86,-1.47)))
   if(t>36.7)label(c,'燙啊——！',819,772,81+12*sin(17*t),'#ffe054','#872015',-.066)
  }
  if(mono){
   c.fillStyle='#0d0913';c.fillRect(0,0,1600,47);c.fillRect(0,853,1600,47)
  }
 }
 return F.run(step,film)
}
