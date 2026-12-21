import {rounds,prepare,actors} from './caststage.js'
import {duel,brothers,pairTime} from './battle.js'
import {measureContact} from '@3wa/contact'
export async function setup(w,h,cast){
 const {scene,camera,draw}=prepare(w,h)
 const c=await actors(scene,cast),arr=[]
 const test=(r,e,duo=false)=>{
  const r0=Math.round(e.t*30)
  let gaps={}
  for(const f of [-4,-3,-2,-1,0,1,2,3,4,5,6,7]){
   const t=(r0+f)/30
   for(let x of Object.values(c))x.root.visible=false
   if(duo)brothers(c,t)
   else duel(c,r,t)
   let a=duo?c.Second:c.MsWei,b=duo?c.SecondOne:c[r.id]
   let m=measureContact(a,b,{samplesPerMeter:f===0?300:145})
   let gap=b.root.position.x-a.root.position.x-(m?.distance||0)
   gaps[f]=Math.round(gap*10000)/10
  }
  arr.push({id:r.id,t:e.t,what:e.what,mm:gaps})
  console.log(e.t,e.what,gaps[0],Math.min(...Object.values(gaps)))
 }
 for(let r of rounds)for(let e of r.takes)test(r,e)
 test(rounds[3],{t:pairTime,what:'clash'},true)
 window.report=arr
 camera(0,1,0,4,0,1)
 return draw
}
