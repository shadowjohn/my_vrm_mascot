import {pose,rounds,prepare,actors,atContact} from './caststage.js'
import {measureContact} from '@3wa/contact'
import * as T from 'three'
export async function setup(w,h,cast,mode){
 const {scene,camera,draw}=prepare(w,h)
 const c=await actors(scene,cast,mode==='pair'?['MsWei','Damin']:undefined)
 const floor=new T.GridHelper(12,48,0x38436d,0x3c4664);scene.add(floor)
 const report={},samples=[]
 const hide=()=>Object.values(c).forEach(a=>a.root.visible=false)
 const test=(l,r,off)=>{
  l.root.position.z=-off*.5;r.root.position.z=off*.5
  return measureContact(l,r,{samplesPerMeter:300})
 }
 for(const r of rounds){
   if(!c[r.id])continue
   for(const e of r.takes){
    hide()
    let {off,point,target}=atContact(c,r,e)
    const a=c.MsWei,b=c[r.id]
    let m=test(a,b,off)
    if(e.what==='miss'){
     if(!m)m={distance:1,reach:.5,y:1.2,z:0}
     m.distance=Math.max(1.16,m.distance+.12)
    }
    if(!m)throw Error('no contact '+e.t)
    const val={...m,off,ay:point.y,by:target.y}
    report[e.t]=val;samples.push(e.t)
    console.log('HIT',e.t,e.type,e.what,' d',m.distance.toFixed(3),'∆Z',off.toFixed(3),'y',m.y.toFixed(2),m.attackerMesh,m.defenderMesh)
   }
 }
 if(c.Second){
   hide()
   let a=c.Second,b=c.SecondOne,t=20.5666667
   let ka=pose(a,t,0,0,90,{side:-1,punch:1}), kb=pose(b,t,0,0,-90,{side:1,punch:1})
   let off=a.root.localToWorld(ka.fist).z-b.root.localToWorld(kb.fist).z
   let m=test(a,b,off);report.duo={...m,off}
   console.log('DUO',JSON.stringify(report.duo))
 }
 window.report=report
 return t=>{
   hide()
   const r=rounds.find(r=>r.takes.some(e=>e.t===t))
   const e=r.takes.find(e=>e.t===t)
   const m=report[t]
   atContact(c,r,e)
   c.MsWei.root.position.set(-m.distance/2,c.MsWei.root.position.y,-m.off/2)
   c[r.id].root.position.set(m.distance/2,c[r.id].root.position.y,m.off/2)
   camera(0,.88,0,3.6,0,1.1)
   return draw()
 }
}
