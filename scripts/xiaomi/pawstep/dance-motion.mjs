// Xiaomi • sixteen seconds, in-place, 120 bpm. The director owns hair simulation.
// Ankle targets live on the floor. Hips carry all translation, including the turn.
import {Vector3, Quaternion, Euler} from 'three'
const {min,max,abs,sin,cos,sqrt,PI} = Math
const R=PI/180, V=(...args)=>new Vector3(...args)
const Q=(x=0,y=0,z=0,order='YXZ')=>new Quaternion().setFromEuler(new Euler(x*R,y*R,z*R,order))
const sat=t=>max(0,min(1,t)), smooth=t=>sat(t)**2*(3-2*sat(t))
const step=(a,b,t)=>smooth((t-a)/(b-a)), peak=(a,b,c,t)=>step(a,b,t)-step(b,c,t)
const blend=(a,b,u)=>a+(b-a)*u
function track(rows,b){
  if(b<=rows[0][0])return rows[0].slice(1)
  let j=rows.findIndex(r=>r[0]>=b)
  if(j<0)return rows.at(-1).slice(1)
  const a=rows[j-1],c=rows[j],p=rows[j-2]||a,n=rows[j+1]||c
  const dt=c[0]-a[0],u=(b-a[0])/dt
  const slope=(x,y)=>x*y>0?2*x*y/(x+y):0
  return c.slice(1).map((v,k)=>{
    k++
    const d=(v-a[k])/dt
    const m=a===p?0:slope(d,(a[k]-p[k])/(a[0]-p[0]))
    const h=n===c?0:slope(d,(n[k]-v)/(n[0]-c[0]))
    return blend(a[k],v,smooth(u))+dt*u*(1-u)*((1-u)*m-u*h)
  })
}
// Step entries specify lift, plant, x/z, clearance, toe pitch, and landing yaw.
const stepsL=[
 [0,0,.108,-.01,0,0,6],[.14,.93,.299,-.016,.072,14,14],
 [3.11,3.96,-.034,.03,.112,19,4],[4.15,4.91,.241,.06,.064,9,16],
 [6.98,7.9,.162,-.01,.155,34,11],[8.93,9.94,.156,.022,.121,27,16],
 [10.98,11.92,.124,.044,.109,14,8],[12.94,13.96,.19,.07,.127,-9,19],
 [15.11,15.92,.168,-.022,.079,16,7],[21,21.56,.18,.045,.041,8,15],
 [23,24,.119,.01,.098,18,8],[24.97,25.92,.23,.03,.11,19,16],
 [27.09,27.97,.06,.044,.16,21,8]
]
const stepsR=[
 [0,0,-.11,0,0,0,-8],[1.12,1.91,.092,.039,.113,23,-7],
 [2.16,2.95,-.263,-.02,.069,11,-16],[5.08,5.94,.036,-.034,.14,25,-5],
 [6.15,6.95,-.171,.045,.083,6,-11],[7.96,8.92,-.161,.034,.119,26,-14],
 [9.96,10.94,-.19,-.01,.103,19,-18],[11.98,12.91,-.144,.098,.131,-10,-15],
 [14.03,14.98,-.051,-.111,.129,23,-7],[19.98,20.83,-.159,-.03,.096,10,-8],
 [24.03,24.93,-.191,.074,.103,12,-12],
 [26.02,26.91,-.176,-.073,.155,31,-18]
]
// Weight passes over the supporting shoe just before releasing the other foot.
const sway=[
 [0,-.033],[.48,-.038],[1.46,.205],[1.92,.202],[2.57,.196],[3.55,-.164],[4.34,-.152],
 [5.59,.148],[6.42,.16],[7.47,-.08],[8.49,.079],[9.44,-.082],[10.44,.086],[11.47,-.107],
 [12.48,.061],[13.47,-.077],[14.44,.116],[15.47,-.031],[16.04,.022],[16.89,-.083],
 [19.25,-.079],[20.34,.063],[21.56,.01],[22.25,.009],[23.65,-.088],[24.5,.051],
 [25.46,-.098],[26.46,.129],[27.44,-.054],[28.15,.018],[29.12,.008],[32,.012]
]
const turns=[[0,0],[15.32,0],[16.42,-24],[17,35],[18,180],[19,328],[19.69,374],[20.38,356],[21,360],[32,360]]
function foot(s,b,turn,pivot,flight) {
 const list=s>0?stepsL:stepsR
 let [,,x,z,,,yaw]=list[0], y=0,pitch=0
 for(let i=1;i<list.length;i++) {
   const [a,c,px,pz,height,tilt,dir]=list[i]
   if(b<a)break
   const u=sat((b-a)/(c-a)),lift=sin(PI*u)**2
   x=blend(x,px,smooth(u));z=blend(z,pz,smooth(u));yaw=blend(yaw,dir,smooth(u))
   y=height*lift;pitch=tilt*lift
 }
 const p=V(x,.10+y,z)
 if(pivot>0) {
   const rotation=(b>18?turn-360:turn)*pivot
   yaw+=rotation
   if(s>0) {
     const high=step(16.4,17.29,b)-step(18.85,19.86,b)
     const local=V(.263+.021*high,.10+.235*high,-.057-.089*high).applyQuaternion(Q(0,rotation))
     p.lerp(local.add(V(-.095,0,.035)),pivot)
     pitch+=35*high*pivot
   } else {
     pitch+=pivot*9
     // The shoe rolls onto its front pad as she turns. Keep the pad fixed,
     // then use the measured outsole heights rather than an ideal flat sole.
     const pivotPoint=V(-.0264,-.0985,.1521)
     p.add(pivotPoint.clone().applyQuaternion(Q(0,-7))).sub(pivotPoint.applyQuaternion(Q(pitch,yaw)))
     const radius=[.1,.102186,.104465,.106812,.10914,.111541,.113908,.116264,.118672,.121043]
     p.y=blend(radius[Math.floor(pitch)],radius[Math.ceil(pitch)],pitch%1)
   }
 }
 const kick=flight*flight/.151
 p.y+=flight+kick*(s>0?.52:1.45)
 p.x+=s*kick*.27
 p.z-=kick*(s>0?.17:1.06)
 pitch+=kick*(s>0?176:300)
 return {p,yaw,pitch}
}
function align(v,t,ref) {
 return new Quaternion().setFromUnitVectors(v.clone().applyQuaternion(ref).normalize(),t.normalize()).multiply(ref)
}
const rel=(child,parent)=>parent.clone().invert().multiply(child)
function leg(B,side,s,hip,foot,facing) {
 const low=B[side+'LowerLeg'],end=B[side+'Foot'],up=B[side+'UpperLeg']
 const target=foot.p.clone().sub(hip)
 const dist=target.length(),d=target.normalize(),a=low.position.length(),c=end.position.length()
 const along=(a*a-c*c+dist*dist)/(2*dist)
 const pole=V(s*.2,0,1).applyQuaternion(Q(0,facing))
 const knee=pole.addScaledVector(d,-pole.dot(d)).normalize().multiplyScalar(sqrt(max(0,a*a-along*along))).addScaledVector(d,along)
 const thigh=align(low.position,knee.clone(),Q(0,facing+s*9))
 const shin=align(end.position,d.multiplyScalar(dist).sub(knee),thigh)
 up.quaternion.copy(rel(thigh,B.hips.quaternion))
 low.quaternion.copy(rel(shin,thigh))
 end.quaternion.copy(rel(Q(foot.pitch,foot.yaw),shin))
}
// Elevation, sweep, upper-arm roll, elbow bend, forearm roll, wrist flex, finger curl.
const shapes={
 start:[-60,3,8,27,0,-8,.21],low:[-48,-18,6,28,-9,-12,.24],reach:[-3,14,40,13,14,-14,.08],
 whip:[-58,15,15,106,14,17,.55],pump:[-46,18,44,119,9,13,.69],
 hit:[37,16,55,14,13,-12,.13],high:[58,13,67,20,-7,1,.20],
 paw:[-16,32,61,115,16,21,.82],pat:[-36,44,41,96,-6,37,.72],
 tuck:[-52,8,-29,81,4,5,.22],back:[-42,-33,-16,32,6,-10,.13],
 arc:[-13,17,68,83,11,9,.20],fold:[-47,34,20,120,5,2,.52],
 down:[-58,-7,4,21,-3,-18,.39],wave:[-13,13,75,91,9,0,.035],
 up:[19,18,77,58,7,-6,.08]
}
const gestures=[
 [0,'start','pump'],[.55,'low','arc'],[1.13,'pump','low'],[1.72,'hit','whip'],[2.19,'reach','pump'],
 [2.65,'low','arc'],[3.11,'whip','pump'],[3.66,'pump','hit'],[4.14,'arc','reach'],[4.62,'pump','low'],
 [5,'high','down'],[5.55,'arc','pump'],[6,'low','reach'],[6.58,'down','pump'],[7,'pump','high'],
 [7.53,'arc','arc'],[8,'paw','paw'],[8.57,'paw','pat'],[9,'pat','paw'],[9.62,'paw','paw'],
 [10,'pat','pat'],[10.56,'pat','paw'],[11,'paw','pat'],[11.66,'arc','paw'],[12,'paw','paw'],
 [12.55,'reach','paw'],[13,'up','tuck'],[13.53,'pump','arc'],[14,'tuck','up'],[14.6,'pump','pump'],
 [15,'up','up'],[15.52,'reach','reach'],[16,'back','whip'],[16.59,'reach','fold'],[17,'fold','pump'],
 [17.94,'arc','pump'],[18.63,'up','fold'],[19.12,'high','arc'],[19.79,'reach','reach'],
 [20.18,'pump','back'],[20.69,'back','arc'],[21.05,'arc','pump'],[21.56,'back','back'],
 [22.05,'hit','hit'],[22.2,'high','hit'],[22.76,'low','low'],[23.23,'pump','arc'],[23.82,'high','paw'],
 [24.24,'pump','paw'],[24.68,'paw','pat'],[25.17,'pat','paw'],[25.71,'hit','pump'],
 [26.22,'arc','low'],[26.76,'low','pump'],[27.37,'paw','up'],[27.98,'tuck','wave'],
 [28.42,'tuck','up'],[28.88,'tuck','wave'],[31.52,'tuck','wave'],[32,'tuck','wave']
]
const armTracks=[1,2].map(k=>gestures.map(row=>[row[0],...shapes[row[k]]]))
function arm(B,s,side,b,energy) {
 const [lift,sweep,twist,bend,roll,wrist,grip]=track(armTracks[s>0?0:1],b+(s>0?.055:-.026)*energy)
 const wave=s>0?0:step(27.85,28.65,b)-step(30.94,31.92,b)
 const float=energy*sin(2*PI*b-.58*s)
 const cuff=wave*sin(2*PI*(b-28.5))
 const shoulder=B[side+'Shoulder'],upper=B[side+'UpperArm'],elbow=B[side+'LowerArm'],hand=B[side+'Hand']
 shoulder.quaternion.copy(Q(0,-s*(sweep*.17+2),s*(lift*.136+4+float*2)))
 upper.quaternion.copy(Q(-twist,-s*(sweep*.83-2),s*(lift*.86-4),'YZX'))
 elbow.quaternion.copy(Q(-roll,-s*(bend+float*3.8+cuff*12),0))
 hand.quaternion.copy(Q(-3,-s*(float*4+cuff*16),-s*(wrist+float*6+cuff*17)))
 for(const [i,f] of ['Index','Middle','Ring','Little'].entries()) {
   const amount=sat(grip*(.93+.045*i)+.025*float)
   for(const [k,j] of ['Proximal','Intermediate','Distal'].entries()) {
     const spread=k===0?[-4,-1,2,5][i]*amount:0
     B[side+f+j].quaternion.copy(Q(0,s*spread,-s*[[31,28,25,17][i],75,47][k]*amount))
   }
 }
 B[side+'ThumbMetacarpal'].quaternion.copy(Q(5+11*grip,s*(-6+3*grip),-s*(3+12*grip)))
 B[side+'ThumbProximal'].quaternion.copy(Q(6*grip,s*12*grip,s*5*grip))
 B[side+'ThumbDistal'].quaternion.copy(Q(8*grip,s*(6+13*grip),-s*(1+11*grip)))
}
export function pose(actor,t) {
 const b=sat(t/16)*32, B=actor.joints
 const energy=1-step(27.91,29.1,b),hold=step(27.4,28.63,b)
 const cat=step(7.37,8,b)-step(11.7,12.6,b)
 const turn=track(turns,b)[0],pivot=step(16,16.81,b)-step(19.21,20,b)
 const groove=energy*(1-pivot*.84)
 const beat=cos(2*PI*(b-.1)),swing=sin(PI*(b-.07))
 const launch=sat((b-21.82)/.75),flight=.151*4*launch*(1-launch)
 const crouch=.103*peak(21.05,21.56,21.84,b)+.096*peak(22.55,22.84,23.49,b)
 const pulse=groove*(.5+.5*beat)
 const rock=cos(PI*(b+.038)),finish=sin(2*PI*(b-28.2))*hold
 const x=track(sway,b)[0]+hold*.004*finish
 const z=.013-.036*pulse-.72*crouch+.012*sin(PI*b)*groove
 const roll=4.2*rock*groove+hold*4
 const yaw=turn+8*swing*groove+hold*9
 B.hips.quaternion.copy(Q(1+1.5*pulse,yaw,roll))
 const targets=[1,-1].map(s=>{
   const side=s>0?'left':'right'
   const goal=foot(s,b,turn,pivot,flight)
   const offset=B[side+'UpperLeg'].position.clone().applyQuaternion(B.hips.quaternion)
   const reach=B[side+'LowerLeg'].position.length()+B[side+'Foot'].position.length()-.0013
   const cap=goal.p.y-offset.y+sqrt(max(0,reach**2-(goal.p.x-x-offset.x)**2-(goal.p.z-z-offset.z)**2))
   return {s,side,goal,offset,cap}
 })
 const rise=.788-.041*pulse-.006*groove-crouch+.027*pivot+.004*finish
 const height=min(rise,...targets.map(k=>k.cap-flight))+flight
 actor.root.position.setScalar(0)
 actor.root.quaternion.identity()
 actor.stage.position.setScalar(0)
 B.hips.position.set(x,height,z)
 for(const k of targets) {
   const hip=k.offset.add(B.hips.position)
   leg(B,k.side,k.s,hip,k.goal,turn)
   B[k.side+'Toes'].quaternion.identity()
   arm(B,k.s,k.side,b,energy)
 }
 const lean=groove*(7+cat*5)*cos(PI*(b-.23)) +hold*(6+finish*.65)
 const twist=groove*(-18*sin(PI*(b-.24)))+pivot*10-19*hold
 const pitch=3+6*pulse+118*crouch-5*pivot+1.2*finish
 for(const [key,part] of [['spine',.48],['chest',.34],['upperChest',.18]]) {
   B[key].quaternion.copy(Q(pitch*part,twist*part,(lean-roll)*part))
 }
 const tilt=groove*(7+cat*6)*sin(PI*(b-.41))-hold*14
 const look=groove*13*sin(PI*(b-.14))+pivot*22*cos((b-17.42)*PI*.75)+10*hold
 const nod=groove*4.8*cos(2*PI*(b-.31))-pitch*.83-2*hold
 for(const [key,part] of [['neck',.39],['head',.61]]) {
   B[key].quaternion.copy(Q(nod*part,look*part,tilt*part))
 }
 actor.vrm.humanoid.update()
 actor.root.updateMatrixWorld(true)
 return {height,turn,flight}
}
