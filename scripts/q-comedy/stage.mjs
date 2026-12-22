import * as T from 'three'
import {loadComicModel} from '../../js/HayamaModel.js'
import {CAST} from '../../js/ComicCharacterRecipe.js'
import {poseHayamaHands} from '../../js/HayamaHands.js'
import {applyHayamaFace} from '../../js/HayamaFace.js'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
export {T}
export const {sin,cos,abs,max,min,PI,pow}=Math
export const V=(...p)=>new T.Vector3(...p),sat=x=>max(0,min(1,x)),lerp=(a,b,t)=>a+(b-a)*t
export const ease=(t,a,b)=>{const x=sat((t-a)/(b-a));return x*x*(3-2*x)}
export const B=(t,c,w)=>ease(abs(t-c),w,0), span=(t,a,b,r=.15)=>ease(t,a,a+r)*(1-ease(t,b-r,b))
export const blink=(t,...times)=>max(0,...times.map(k=>B(t,k,.112)))
export const at=(parent,m,x=0,y=0,z=0)=>{parent.add(m);m.position.set(x,y,z);return m}
export const group=(p,...q)=>at(p,new T.Group(),...q)
export const paint=c=>typeof c==='object'?c:new T.MeshStandardMaterial({color:c,roughness:.67})
export const flat=(color,opts={})=>new T.MeshBasicMaterial({color,...opts})
export const box=(p,c,x,y,z,w,h,d,r=0)=>at(p,new T.Mesh(r?new RoundedBoxGeometry(w,h,d,2,r):new T.BoxGeometry(w,h,d),paint(c)),x,y,z)
export function ball(p,c,x,y,z,w,h=w,d=w){
 const m=at(p,new T.Mesh(new T.SphereGeometry(1,18,12),paint(c)),x,y,z)
 m.scale.set(w,h,d);return m
}
export function rod(p,c,a,b,r,r2=r){
 const d=V(...b).sub(V(...a)),m=at(p,new T.Mesh(new T.CylinderGeometry(r2,r,d.length(),14),paint(c)))
 m.position.copy(V(...a).lerp(V(...b),.5))
 m.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return m
}
export const sides=[['left',1],['right',-1]]
export function curve(t,...pairs){
 for(let i=2;i<pairs.length;i+=2)if(t<=pairs[i])return lerp(pairs[i-1],pairs[i+1],ease(t,pairs[i-2],pairs[i]))
 return pairs.at(-1)
}
const aim=(a,b)=>new T.Quaternion().setFromUnitVectors(a.clone().normalize(),b.clone().normalize())
export async function player(id,scene,scale=1){
 const v=await loadComicModel(CAST.find(a=>a.id===id)),root=group(scene)
 const bone=n=>v.humanoid.getNormalizedBoneNode(n),raw=n=>v.humanoid.getRawBoneNode(n)
 root.add(v.scene);root.scale.setScalar(scale)
 const hip=bone('hips').position.y
 const hand=(n,s,u,f,w=-.6)=>{
  const q=aim(V(s,0,0),V(...u)),r=aim(V(s,0,0),V(...f))
  bone(n+'UpperArm').quaternion.copy(q)
  bone(n+'LowerArm').quaternion.copy(q.invert().multiply(r))
  bone(n+'Hand').rotation.set(w,0,0)
 }
 function reach(n,s,goal,pole=[s,-1,-.5],dir=[0,0,1],weight=1){
  const u=bone(n+'UpperArm'),l=bone(n+'LowerArm'),h=bone(n+'Hand')
  const g=u.parent.worldToLocal(goal.clone()).sub(u.position)
  const a=l.position.length(),b=h.position.length(),k=min(a+b-.0001,max(g.length(),abs(a-b)+.0001))
  g.normalize()
  const p=V(...pole);p.addScaledVector(g,-p.dot(g)).normalize()
  const x=(k*k+a*a-b*b)/(2*k),elbow=g.clone().multiplyScalar(x).addScaledVector(p,Math.sqrt(max(0,a*a-x*x)))
  const q=aim(l.position,elbow),r=aim(h.position,g.multiplyScalar(k).sub(elbow))
  u.quaternion.slerp(q,weight)
  l.quaternion.slerp(q.invert().multiply(r),weight)
  h.quaternion.slerp(r.invert().multiply(aim(V(s,0,0),V(...dir))),weight)
 }
 const toWorld=(...a)=>root.localToWorld(V(...a))
 function pose(x,y,z,yaw=0,lean=0,nod=0,turn=0,tilt=0){
  root.position.set(x,y,z);root.rotation.set(0,yaw,0)
  bone('spine').rotation.set(lean,0,0)
  bone('head').rotation.set(nod,turn,tilt,'YXZ')
  bone('chest').rotation.set(0,0,0)
  for(const [n,s] of sides){
   hand(n,s,[s*.23,-1,.05],[s*.07,-1,.24])
   bone(n+'UpperLeg').rotation.set(0,0,s*.066)
   bone(n+'LowerLeg').rotation.set(0,0,0)
   bone(n+'Foot').rotation.set(0,0,0)
  }
 }
 function sit(t=0,kick=0){
  for(const [n,s] of sides){
   const a=1.47+kick*sin(12*t+s)
   bone(n+'UpperLeg').rotation.set(-a,0,s*.12)
   bone(n+'LowerLeg').rotation.x=a-.21-kick*cos(t*8+s)
  }
 }
 function walk(t,amount=1){
  const swing=t*11.3
  root.position.y+=abs(sin(swing))*.027*amount
  for(const [n,s] of sides){
   bone(n+'UpperLeg').rotation.x=s*.57*cos(swing)*amount-.07
   bone(n+'LowerLeg').rotation.x=(.1+.51*max(0,-s*sin(swing)))*amount
   bone(n+'Foot').rotation.x=-.1*amount
   hand(n,s,[s*.28,-1,s*.48*cos(swing)*amount],[0,-1,.25+s*.47*cos(swing)*amount])
  }
 }
 const face=options=>applyHayamaFace(v,options)
 function update(reset,style='relaxed',amount=.75){
  poseHayamaHands(v,style,amount)
  root.updateWorldMatrix(true,true)
  if(reset){
   v.humanoid.update();root.updateWorldMatrix(true,true)
   v.springBoneManager?.reset()
  }
  v.update(1/48);root.updateWorldMatrix(true,true)
 }
 return {v,root,scale,hip,bone,raw,pose,sit,walk,reach,hand,toWorld,face,update}
}
export function createStage(width,height){
 const gl=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 gl.setSize(width,height,false)
 const out=document.createElement('canvas')
 out.width=width;out.height=height
 const c=out.getContext('2d',{alpha:false})
 c.scale(width/1600,height/900)
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(38,16/9,.02,60)
 scene.background=new T.Color(0x0d1125)
 const point=v=>{const q=v.clone().project(cam);return [800*(q.x+1),450*(1-q.y)]}
 const light=(hex,n,x,y,z)=>at(scene,new T.DirectionalLight(hex,n),x,y,z)
 function shoot(eye,look,fov,roll=0){
  cam.position.set(...eye);cam.lookAt(...look);cam.rotateZ(roll)
  cam.fov=fov;cam.updateProjectionMatrix()
  gl.render(scene,cam);c.drawImage(gl.domElement,0,0,1600,900)
 }
 const vignette=c.createRadialGradient(800,430,261,800,445,968)
 vignette.addColorStop(0,'#0d052300');vignette.addColorStop(.7,'#0b062309');vignette.addColorStop(1,'#09051f69')
 let prev=-1
 function run(step,film){
  return i=>{
   const t=i/24
   if(i===0||prev!==i-1)step(t,true)
   else {step(t-1/48,false);step(t,false)}
   prev=i
   c.save();film(t,i);c.restore()
   if(t<3.3)window.episodeCard?.(c,t)
   c.fillStyle=vignette;c.fillRect(0,0,1600,900)
   if(t<.25)wash(c,'#0e1125',1-ease(t,0,.25))
   return out.toDataURL('image/jpeg',.97).split(',')[1]
  }
 }
 return {gl,scene,cam,c,point,light,shoot,run}
}
export function wash(c,color,a){
 c.save();c.globalAlpha=sat(a);c.fillStyle=color;c.fillRect(0,0,1600,900);c.restore()
}
export function label(c,str,x,y,size,color='#fffae8',border='#211632',angle=0,align='center'){
 c.save();c.translate(x,y);c.rotate(angle)
 c.fillStyle=color;c.strokeStyle=border;c.lineWidth=max(3,size*.115);c.lineJoin='round'
 c.font='bold '+size+'px "Microsoft JhengHei",sans-serif';c.textAlign=align;c.textBaseline='middle'
 if(border)c.strokeText(str,0,0)
 c.fillText(str,0,0);c.restore()
}
export function rays(c,x,y,a,hue='#fffbed'){
 if(a<=.001)return
 c.save();c.translate(x,y);c.fillStyle=hue
 for(let j=0;j<82;j++){
  c.rotate(2*PI/82)
  const k=abs(sin(j*8581.371))
  c.globalAlpha=a*(.11+.36*k);c.beginPath()
  c.moveTo(1200,-8-8*k);c.lineTo(1300,10);c.lineTo(1110-701*abs(sin(j*129.12)),0);c.fill()
 }
 c.restore()
}
export function glow(c,x,y,r,col,opacity=1){
 c.save();c.globalAlpha=sat(opacity);c.globalCompositeOperation='lighter'
 const g=c.createRadialGradient(x,y,0,x,y,r)
 g.addColorStop(0,col+'b0');g.addColorStop(.23,col+'4a');g.addColorStop(1,col+'00')
 c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2);c.restore()
}
export function star(c,x,y,r,color='#fffdda',angle=0){
 if(r<.01)return
 c.save();c.translate(x,y);c.rotate(angle);c.scale(r,r);c.fillStyle=color
 c.beginPath();c.moveTo(0,-1.32);c.quadraticCurveTo(.135,-.08,1,0);c.quadraticCurveTo(.135,.08,0,1.32)
 c.quadraticCurveTo(-.135,.08,-1,0);c.quadraticCurveTo(-.135,-.08,0,-1.32);c.fill();c.restore()
}
export function title(c,t,name,color){
 if(t>2.52)return
 c.save();c.globalAlpha=span(t,.06,2.5,.35)
 const y=773+30*(1-ease(t,.09,.44))
 c.translate(82,y);c.rotate(-.044)
 c.fillStyle='#1e183cee';c.beginPath();c.roundRect(-19,-52,name.length*72+53,107,21);c.fill()
 c.fillStyle=color;c.fillRect(-20,34,name.length*72+49,8)
 label(c,name,4,0,71,'#fffaeb','#2b1e41',0,'left')
 star(c,name.length*72+26,-41,24,color,t*1.2);c.restore()
}
export function oval(scene,x,z,w,d,opacity=.4,y=.026){
 const el=document.createElement('canvas');el.width=el.height=128
 const ctx=el.getContext('2d'),g=ctx.createRadialGradient(64,64,0,64,64,64)
 g.addColorStop(0,'#130c23ff');g.addColorStop(.47,'#130c239a');g.addColorStop(1,'#130c2300')
 ctx.fillStyle=g;ctx.fillRect(0,0,128,128)
 const m=at(scene,new T.Mesh(new T.PlaneGeometry(w,d),flat(0xffffff,{map:new T.CanvasTexture(el),transparent:true,depthWrite:false,opacity})),x,y,z)
 m.rotation.x=-PI/2;return m
}
