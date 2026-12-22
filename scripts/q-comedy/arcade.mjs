import {T,V,PI,sin,cos,abs,max,group,box,flat,ball,rod,sides,star,label} from './stage.mjs'

export function gamepad(p,color){
 const g=group(p.root)
 const shell=0x29263e
 box(g,shell,0,0,0,.242,.067,.114,.03)
 box(g,color,0,0,.046,.217,.047,.033,.014)
 for(const s of [1,-1]){
  ball(g,shell,.111*s,-.006,-.024,.045,.046,.092).rotation.y=-s*.24
  box(g,0xc7d8ff,.092*s,.021,.05,.057,.022,.036,.01)
  rod(g,0x121525,[.042*s,.03,-.016],[.042*s,.05,-.016],.014)
  ball(g,color,.042*s,.05,-.016,.019,.007,.019)
 }
 for(const j of [0,1])box(g,0xe5dfca,-.092,.035,.01,j?.049:.014,.008,j?.014:.049,.004)
 for(let j=0;j<4;j++)ball(g,[0x5bffba,0xff6262,0xffcd36,0x47a7ff][j],.092+.019*cos(j*PI/2),.038,.016+.019*sin(j*PI/2),.009)
 for(let i=-1;i<=1;i++)box(g,flat(0xe4fff9),.016*i,0,.063,.009,.014,.004,.002)
 return g
}
export function arcade(screen){
 const el=document.createElement('canvas');el.width=800;el.height=450
 const ctx=el.getContext('2d'),map=new T.CanvasTexture(el)
 map.colorSpace=T.SRGBColorSpace
 screen.material.map=map;screen.material.needsUpdate=true
 const sky=ctx.createLinearGradient(0,0,0,450)
 sky.addColorStop(0,'#0f1348');sky.addColorStop(.64,'#602574');sky.addColorStop(.99,'#f7536c')
 return t=>{
  ctx.fillStyle=sky;ctx.fillRect(0,0,800,450)
  for(let j=0;j<74;j++)star(ctx,Math.abs(800+8493*j-t*112)%800,38+(j*77)%355,j%4?2:5,'#ffcddb')
  for(let i=0;i<4;i++){
   const y=78+82*i+21*sin(t*5+i),x=97+48*cos(t*7+i)
   const col=['#6eefff','#63f599','#ff7674','#ffd342'][i]
   ctx.fillStyle=col
   ctx.fillRect(x-26,y-19,9,38);ctx.fillRect(x-13,y-12,21,24);ctx.fillRect(x-28,y-6,61,12)
   ctx.fillRect(x-52,y-3,22,6);ctx.fillStyle='#fff';ctx.fillRect(x+3,y-4,23,8)
   for(let j=0;j<3;j++)ctx.fillRect(x+27+((t*522+165*j)%500),y,24,5)
  }
  ctx.save();ctx.translate(618+27*cos(3*t),209+39*sin(6*t))
  ctx.rotate(.085*sin(8*t))
  const boss=['  x     x  ','   x   x   ','  xxxxxxx  ',' xxoxxxoxx ','xxxxxxxxxxx','x xxxxxxx x','x x     x x','   xx xx   ']
  boss.forEach((row,j)=>[...row].forEach((a,i)=>{
   if(a===' ')return
   ctx.fillStyle=a==='x'?'#ff7a61':'#261028';ctx.fillRect((i-5)*17,(j-4)*17,17,17)
  }))
  ctx.restore()
  ctx.fillStyle='#241536';ctx.fillRect(406,12,372,32)
  ctx.fillStyle='#fd425b';ctx.fillRect(410,16,362*max(0,(3.41-t)/1.15),24)
  label(ctx,'4P   ★   3WA',106,30,27,'#fff495')
  if(t>=3.35){
   for(let j=0;j<25;j++)star(ctx,620+414*(t-3.35)*sin(j*7),205+425*(t-3.35)*cos(j*7),22,'#ffda43',j)
   label(ctx,'VICTORY!',400,207,94,'#faff98','#30163a',-.085)
  }
  map.needsUpdate=true
 }
}

export function cleaning(scene){
 const broom=group(scene), bristles=group(broom), pole=0x4ab5b9
 rod(broom,pole,[0,0,0],[0,.97,0],.025)
 rod(broom,0x245978,[0,.86,0],[0,1.015,0],.032)
 box(bristles,pole,0,.01,0,.367,.072,.097,.022)
 for(let j=0;j<16;j++){
  const x=(j-7.5)*.022
  rod(bristles,j%2?0xffab42:0xffdc78,[x*1.17,-.099,0],[x,0,0],.017,.011)
 }
 const dust=Array.from({length:19},(_,i)=>ball(scene,i%2?0xf1d999:0xb49da0,0,0,0,.012+i%5*.009))
 const plate=group(scene)
 ball(plate,0xd9f2fc,0,0,0,.172,.17,.027)
 ball(plate,0x558fb7,0,0,.015,.145,.145,.021)
 ball(plate,0xe4f2ff,0,0,.024,.132,.132,.019)
 const water=rod(scene,flat(0x84edff,{transparent:true,opacity:.77}),[0,.62,-2.85],[0,.907,-2.85],.026,.018)
 const bubbles=Array.from({length:36},(_,j)=>ball(scene,flat(j%2?0xf1fbff:0x85e0ff,{transparent:true,opacity:j%3?.83:.58}),0,0,0,.014+.005*(j%6)))
 const sponge=group(scene)
 box(sponge,0xffb931,0,0,0,.163,.103,.069,.022)
 box(sponge,0x48a992,0,0,-.035,.163,.099,.018,.01)
 const cloth=group(scene)
 const grip=rod(cloth,0x257579,[0,0,0],[0,1,0],.024)
 ball(cloth,0x3f9992,0,0,.035,.047,.047,.028)
 box(cloth,0xffc440,0,0,0,.19,.167,.056,.026)
 box(cloth,0xffefb8,0,-.05,.001,.19,.017,.06,.006)
 function update(t,h,b,z){
  const sweep=t>=13&&t<15.4,wash=t>=15.4&&t<17.9,wipe=t>=17.9&&t<20.35
  broom.visible=sweep
  plate.visible=water.visible=sponge.visible=wash
  cloth.visible=wipe
  for(const m of dust)m.visible=sweep
  for(const m of bubbles)m.visible=wash
  if(sweep){
   const a=sin((t-13)*10)
   broom.position.set(.12+.56*a,.119,1.56+.045*cos(10*t))
   broom.rotation.set(-.105,0,.76*a+.13);bristles.rotation.z=-broom.rotation.z+.042*a
   h.pose(.04+.105*a,0,1.18,.16*a,.28,.17,-.05,.088*a)
   for(const [n,s] of sides){
    h.bone(n+'UpperLeg').rotation.z=s*.25
    h.reach(n,s,broom.localToWorld(V(0,.49+s*.121,0)),[s,-1,-.3],[-s,.12,.6])
   }
   dust.forEach((m,i)=>{
    const u=((t-13)*1.57+i/19)%1
    m.position.set((i%2?1:-1)*(.13+u*.88),.04+.15*sin(PI*u),1.59+.13*sin(i*112))
    m.scale.setScalar(.008+(1-u)*(i%5)*.014)
   })
  }
  if(wash){
   const a=t*16
   b.pose(-.097+.028*cos(a),0,-2.38,PI-.071,.136,.24,-.26,.09*sin(a))
   plate.position.set(.079,.79+.012*sin(a),-2.637)
   plate.rotation.y=1.15;plate.rotation.x=-.27
   sponge.position.copy(plate.localToWorld(V(.067*cos(a),.057*sin(a),.069)))
   sponge.rotation.copy(plate.rotation)
   b.reach('left',1,plate.localToWorld(V(-.136,-.04,0)),[1,-1,0],[.2,.2,1])
   b.reach('right',-1,sponge.position.clone().add(V(.009,-.018,.042)),[-1,-1,-.2],[-.42,.22,1])
   bubbles.forEach((m,j)=>{
    const u=(t*1.48+j*.118)%1
    m.position.set(.08+.125*sin(j*8)+u*.087,.66+(j%2?.71:.21)*u,-2.68+.19*cos(j*11))
    m.scale.setScalar((.012+.008*(j%6))*sin(u*PI))
   })
  }
  if(wipe){
   const a=(t-17.9)*12
   z.pose(-3.487+.076*cos(a),0,-2.874,PI-.15,.083,.016-.125*sin(a),-.16,.074*cos(a))
   cloth.position.set(-3.24+.129*cos(a),.844+.133*sin(a),-3.206)
   cloth.rotation.z=-.37*cos(a)
   z.reach('right',-1,cloth.position.clone().add(V(-.017,-.063,.137)),[-1,-1,-.2],[-.05,.28,1])
   z.hand('left',1,[.72,-1,.13],[-1,-.41,.55])
  }
 }
 function connect(z){
  const hand=cloth.worldToLocal(z.bone('rightHand').getWorldPosition(V()))
  grip.position.copy(hand).multiplyScalar(.5)
  grip.scale.y=hand.length()
  grip.quaternion.setFromUnitVectors(V(0,1,0),hand.normalize())
 }
 return {update,cloth,plate,broom,connect}
}
