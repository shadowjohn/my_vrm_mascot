import * as T from 'three'
import {loadActor} from '@3wa/actor'
import {fight} from './tallfight.js'
import raw from './rounds.json'
export const rounds=raw.map(([id,title,nick,takes],i)=>({id,title,nick,index:i,start:i*4.5+4,end:i===8?57:8.5+i*4.5,takes:takes.map(([t,w,type,side,what='block'])=>({t,w,type,side,what}))}))
export const ids=['MsWei',...rounds.map(a=>a.id)]
export const R=Math.PI/180
export const clamp=x=>Math.max(0,Math.min(1,x))
export const ease=(a,b,t)=>{let k=clamp((t-a)/(b-a));return k*k*(3-2*k)}
export const gate=(a,b,c,d,t)=>ease(a,b,t)*ease(d,c,t)
export const arc=k=>4*clamp(k)*(1-clamp(k))
export function prepare(W,H){
 const scene=new T.Scene(),renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 renderer.setSize(W,H,false)
 scene.background=new T.Color(0x242234)
 let cam=new T.PerspectiveCamera(33,W/H,.04,160)
 let key=new T.DirectionalLight(0xffedde,1.64),rim=new T.DirectionalLight(0xffab8c,1.01),blue=new T.DirectionalLight(0x7dceff,.54)
 key.position.set(3,5,5);rim.position.set(-3,1.7,-3);blue.position.set(-3,3,.2)
 scene.add(key,rim,blue,new T.HemisphereLight(0xf9edff,0xffeeff,1.54))
 function camera(x,y,z,d,yaw,eye,roll=0,fov=33){
   cam.position.set(x+d*Math.sin(R*yaw),eye,z+d*Math.cos(R*yaw))
   cam.lookAt(x,y,z)
   cam.rotateZ(R*roll)
   cam.fov=fov;cam.updateProjectionMatrix();cam.updateMatrixWorld(true)
 }
 return {scene,cam,camera,renderer,draw(){renderer.render(scene,cam);return renderer.domElement}}
}
export async function actors(scene,cast,names=ids){
 const castMap={}
 for(let i=0;i<names.length;i+=2)await Promise.all(names.slice(i,i+2).map(async (n)=>{
   let a=await loadActor(n,cast[n]);scene.add(a.root);castMap[n]=a;a.root.visible=false
   if(a.height<1.36||a.height>1.86)throw Error('not tall '+n)
   a.root.name=n;a.root.traverse(m=>{if(m.isMesh)m.frustumCulled=false})
 }))
 return castMap
}
export function pose(a,t,x,z,yaw,move={},lift=0,opt={}){
 a.root.position.set(x,lift,z)
 a.root.rotation.set(0,yaw*R,0,'YXZ');a.root.visible=true
 const em=a.vrm.expressionManager
 if(em)for(const id of ['blink','blinkLeft','blinkRight','happy','angry'])em.setValue(id,0)
 a.update(t,{...opt,noProps:true})
 if(em){
   if(opt.laugh)em.setValue('happy',1)
   if(opt.stern)em.setValue('angry',1)
   if(opt.wink)em.setValue('blinkLeft',1)
   em.update()
   for(const m of a.vrm.materials||[])m.update?.(0)
 }
 if(move)return fight(a,t,{guard:1,...move})
}
export function identityTime(e){return e.t}
export function attack(e){return e.type==='upper'?{side:e.side,punch:.94,upper:e.t===55?.41:.32}:{side:e.side,[e.type]:1}}
export function defend(e){return e.what==='miss'?{side:-e.side,dodge:1}:{side:-e.side,block:1}}
export function joint(a,n){return a.joints[n].getWorldPosition(new T.Vector3())}
export function liftFor(e){return ({7.3:.205,11.8:.035,14.5:.27,15.4:.32,16.5:.21,18.5:.34,19.3:.30,28.5:.135,32.5:.26,33.5:.23,38.9:.2,45.5:.24,55:.045})[e.t]||0}
export function atContact(c,r,e){
 const left=c.MsWei,right=c[r.id],s=e.side,k=e.w?left:right,h=e.w?right:left
 const hot=pose(k,e.t,0,0,e.w?90:-90,attack(e),liftFor(e))
 pose(h,e.t,0,0,e.w?-90:90,defend(e))
 const point=k.root.localToWorld(hot.contact.clone())
 const target=joint(h,(s===1?'right':'left')+'Hand')
 let off=(point.z-target.z)*(e.w?1:-1)
 if(e.what==='miss')off=e.side*.42
 return {off,point,target}
}
