import {pose,joint,clamp,ease,gate,arc,attack,defend,liftFor,R} from './caststage.js'
import marks from '@3wa/marks'
import * as T from 'three'
const {sin,cos,PI,abs,max,min}=Math
const up=new T.Vector3(0,1,0)
export function tip(a,angle){
 if(!angle)return
 const p=joint(a,'hips')
 a.root.rotateX(-angle*R)
 a.root.position.add(p.sub(joint(a,'hips')))
}
export function rotate(a,deg){
 a.root.position.applyAxisAngle(up,deg*R)
 a.root.rotation.y+=deg*R
}
function blend(e,k){
 const u={...e}
 for(let x in u)if(x!=='side')u[x]*=k
 return u
}
export const pairTime=617/30
export function duel(c,r,t){
 const a=c.MsWei,b=c[r.id],boss=r.index===8,u=t-r.start
 let first=r.takes[0].t,enter=1-ease(first-1.16,first-.24,t)
 let center=0
 if(boss)center=-1.02*gate(47.84,48.8,49.5,51,t)
 let gap=1.89+.075*sin(u*6),off=0
 let h=[0,0],spin=[0,0],tilt=[0,0],f=[{},{ }],run=[0,0],shift=[0,0],fx=[],power=0,blur=0
 if(!boss){
  shift[1]+=enter*(r.index===2?2.25:2.72)
  run[1]=ease(.015,.48,enter)
 }else{
  shift[0]-=enter*1.13;shift[1]+=enter*1.06
  run[0]=gate(44.18,44.5,44.77,45,t)
  run[1]=gate(44.25,44.5,45.05,45.37,t)
  const come=gate(47.88,48.63,49.37,50,t)
  shift[0]-=come*.79;shift[1]+=come*.88
  run[1]=gate(49.22,49.51,49.76,49.95,t)
  run[0]=gate(49.25,49.51,49.65,49.87,t)
  // Fake the same windup, then drop below the guard.
  f[0].chamber=.88*gate(53.96,54.12,54.24,54.46,t)
  f[0].dodge=.73*gate(54.21,54.5,54.65,54.9,t)
  shift[0]-=.28*gate(53.86,54.26,54.58,54.91,t)
  const fly=arc((t-54.59)/.40)
  h[0]=fly*.109+.29*arc((t-55.146)/.405)
 }
 let selected=Infinity
 for(let e of r.takes){
  const k=+!e.w,j=1-k,age=t-e.t,kind=e.what,isOut=kind==='out',final=e.t===55,push=kind==='push',stop=kind==='stop',miss=kind==='miss'
  const hold=stop?.34:final?.14:isOut||push?.073:.031, dt=age>0?max(0,age-hold):age
  if(dt<-.67||dt>1.65)continue
  const m=marks[e.t],distance=abs(dt),kick=/kick/i.test(e.type),wind=e.type==='spinKick'
  const g=gate(-.32,-.012,.003,.29,dt)
  const hit=gate(kick?-.23:-.194,0,.016,kick?.247:.205,dt)
  if(distance<selected && distance<=.34){
   selected=distance
   gap=(1-g)*(1.82+.07*cos(t*6))+m.distance*g
   off=m.off*g
   let z=blend(attack(e),hit)
   if(kick)z.chamber=gate(-.33,-.19,-.132,-.015,dt)*.88
   if(e.type==='upper')z.dodge=max(f[k].dodge||0,gate(-.265,-.156,-.13,0,dt)*.62)
   f[k]={...f[k],...z}
   f[j]={...f[j],...blend(defend(e),gate(-.257,-.012,.013,.23,dt))}
   if(!miss&&!isOut&&!push){
    f[j].hit=(stop?.04:.19)*gate(.012,.082,.094,.252,dt)
    shift[j]+=(j?1:-1)*.073*gate(.008,.092,.12,.31,dt)
   }
   if(miss)spin[j]+=e.side*44*gate(-.31,-.1,-.05,.31,dt)*(1-hit)
  }
  if(wind){
   spin[k]+=e.side*360*gate(-.58,-.10,-.095,-.094,dt)*(dt<-.095?1:0)
   h[k]+=.17*arc((dt+.53)/.51)
  }
  h[k]+=liftFor(e)*arc((dt+.28)/.56)
  if((isOut||push)&&dt>0){
   let duration=final?1.256:push?.81:.65
   let p=clamp(dt/duration),angle=final?365:push?16:r.index===1?36:r.index===4?29:23
   shift[j]+=(j?1:-1)*(final?3.04:push?.45:1.95)*(1-(1-p)**1.75)
   if(push)shift[j]*=1-ease(48.72,49.24,t)
   h[j]+=(final?1.13:push?.37:.44+(r.index%3)*.11)*arc(p)
   if(final)tilt[j]=angle*ease(.025,.94,p)
   else tilt[j]=angle*arc(p)
   if(!push||t<49.31){
    f[j].hit=gate(.016,.12,.40,.71,p)
    f[j].fall=gate(.071,.31,.54,.77,p)*.86
    f[j].dodge=gate(.66,.97,1,1.27,dt/duration)*.88
    if(p===1)f[j].dodge=.95*gate(.78,.96,1.04,1.24,dt/duration)
   }
  }
  if(!miss && age>=-1e-5 && age<.48){
   fx.push({age,e,p:new T.Vector3(center-m.distance/2+m.reach,m.y,m.z)})
   power=max(power,(isOut||push||stop?1:.54)*(1-ease(.008,.235,age)))
  }
  if(miss||wind||isOut||push)blur=max(blur,gate(-.35,-.06,.028,.36,age))
 }
 const dx=[center-gap/2+shift[0],center+gap/2+shift[1]]
 for(let i=0;i<2;i++){
  const actor=i?b:a
  let v=run[i]
  pose(actor,t,dx[i],(i?.5:-.5)*off,(i?-90:90)+spin[i],{guard:1-v,...f[i]},h[i],{run:v,speed:3.82,stern:i===1&&r.index!==6,blink:f[i].hit>.76?.93:0})
  tip(actor,tilt[i])
 }
 return {fx,power,blur,dx,h,center}
}
export function brothers(c,t){
 const m=marks.duo,b=c.Second,d=c.SecondOne,a=c.MsWei,dt=t-pairTime
 const leap=clamp((t-19.94)/1.10),air=arc(leap),duck=gate(19.68,19.87,19.93,20.14,t)+gate(20.9,21.08,21.11,21.33,t)
 const streak=gate(-.189,0,.036,.25,dt),ouch=gate(.046,.17,.27,.52,dt)
 const run=1-ease(20.05,20.425,t)
 const gap=m.distance/2+(1-ease(19.66,pairTime,t))*1.24+.47*ease(.05,.42,dt)
 for(const [i,x] of [[1,b],[-1,d]]){
  pose(x,t,-gap*i,-i*m.off*.5,90*i-i*67*ease(.36,.85,dt),{guard:1-run,side:-i,punch:streak,hit:ouch},.146*arc((dt-.06)/.38),{run,speed:3.8,blink:ouch,tilt:11*i})
  tip(x,21*ouch)
 }
 pose(a,t,0,-.14+1.43*leap,90-90*leap,{guard:1-ease(20.99,21.46,t),chamber:.91*air,dodge:duck},1.74*air,{laugh:t>21.23,wink:t>21.34,tilt:-9})
 tip(a,-360*ease(.016,.975,leap))
 const fx=dt>=0&&dt<.48?[{age:dt,p:new T.Vector3(-m.distance/2+m.reach,m.y,m.z),e:{what:'clash',w:0,t:pairTime}}]:[]
 return {fx,power:gate(-.001,0,.018,.26,dt),blur:air,air}
}
