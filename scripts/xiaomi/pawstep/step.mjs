import * as T from 'three'
import {loadActor} from '@3wa/actor'
import {pose} from './dance-motion.mjs'

// Integrate once at a fixed rate. Draw and seek read the same spring samples.
export async function performer(url='/models/xiaomi-tall-v9.vrm',stance='/motions/poses/standing/xiaomi-tall-relax.vrma'){
 const actor=await loadActor('Xiaomi',{vrm:url,vrma:stance})
 const manager=actor.vrm.springBoneManager
 if(!manager || manager.joints.size!==18 || manager.colliders.length!==17)throw Error('Missing VRM1 springs: '+manager?.joints.size+'/'+manager?.colliders.length)
 const head=actor.vrm.humanoid.getRawBoneNode('head')
 const bones=[...manager.joints].map(j=>j.bone)
 const rest=bones.map(b=>b.quaternion.clone())
 const tips=['XM_Tail_6','XM_Twist_L_3','XM_Wisp_L_3','XM_Twist_R_3','XM_Wisp_R_3'].map(n=>actor.root.getObjectByName(n))
 const localTip=b=>head.worldToLocal(b.getWorldPosition(new T.Vector3()))
 const origin=tips.map(localTip), traj=[], data=[]
 const dt=1/60
 function update(){
   manager.update(dt)
   actor.root.updateMatrixWorld(true)
 }
 pose(actor,0)
 manager.reset()
 for(let j=0;j<90;j++)update()
 const summary={peakMm:tips.map(()=>0),maxAngles:bones.map(()=>0),peakTime:tips.map(()=>0)}
 for(let i=0;i<=960;i++){
   pose(actor,i*dt)
   update()
   const d=tips.map((b,k)=>localTip(b).distanceTo(origin[k])*1000)
   const q=bones.map(b=>b.quaternion.clone())
   for(let k=0;k<d.length;k++){
     if(!Number.isFinite(d[k]))throw Error('Invalid spring result')
     if(d[k]>summary.peakMm[k]){summary.peakTime[k]=+(i*dt).toFixed(3);summary.peakMm[k]=+d[k].toFixed(2)}
   }
   q.forEach((u,k)=>summary.maxAngles[k]=Math.max(summary.maxAngles[k],Math.round(u.angleTo(rest[k])*180/Math.PI)))
   traj.push(d)
   data.push(q)
 }
 summary.samples=[0,1,4,6.5,7.75,8.25,8.75,9,9.25,9.5,10,11,11.5,12,14,15,16].map(t=>[t,...traj[Math.round(t*60)].map(Math.round)])
 summary.order=bones.map(b=>b.name)
 function seek(t,active=true){
   t=Math.max(0,Math.min(16,t))
   const info=pose(actor,t)
   const p=t*60,i=Math.floor(p),q=data[i],r=data[Math.min(i+1,960)]
   for(let j=0;j<bones.length;j++){
     if(active)bones[j].quaternion.copy(q[j]).slerp(r[j],p-i)
     else bones[j].quaternion.copy(rest[j])
     // VRMSpringBoneJoint owns these local matrices and disables automatic recomposition.
     bones[j].updateMatrix()
   }
   actor.root.updateMatrixWorld(true)
   if(active&&Number.isInteger(p)){
     const dist=localTip(tips[0]).distanceTo(origin[0])*1000
     if(Math.abs(dist-traj[i][0])>.001)throw Error('Cached spring drift at '+t)
   }
   return info
 }
 return {actor,seek,summary,tips,head}
}
