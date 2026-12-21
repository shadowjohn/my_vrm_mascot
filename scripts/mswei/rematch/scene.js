import * as T from 'three'
import {actors,prepare,pose,gate,ease,rounds,ids,R,joint,arc,clamp} from './caststage.js'
import {duel,brothers,rotate} from './battle.js'
import {lens} from './camera.js'
import {roof} from './roof.js'
import {tea} from './tea.js'
import {graphic} from './graphics.js'
const {sin,cos,max,min,PI}=Math
function shade(scene,c){
 const mask=document.createElement('canvas');mask.width=mask.height=128
 const pen=mask.getContext('2d'),g=pen.createRadialGradient(64,64,0,64,64,64)
 g.addColorStop(0,'#08051bee');g.addColorStop(.52,'#09052191');g.addColorStop(1,'#09072100')
 pen.fillStyle=g;pen.fillRect(0,0,128,128)
 const map=new T.CanvasTexture(mask),geo=new T.PlaneGeometry(1,1)
 const all=Object.values(c).map(a=>[a,...Array.from({length:3},()=>{
   const p=new T.Mesh(geo,new T.MeshBasicMaterial({map,depthWrite:false,transparent:true}))
   p.rotation.x=-PI/2;scene.add(p);return p
 })])
 return ()=>{
  for(const [a,s,l,r] of all){
   s.visible=l.visible=r.visible=a.root.visible
   if(!a.root.visible)continue
   const h=max(a.root.position.y,0)
   s.scale.set(1.59+.55*h,.87+.39*h,1);s.material.opacity=.7/(1+1.7*h)
   s.position.set(a.root.position.x,.006,a.root.position.z-.09)
   for(const [p,n] of [[l,'left'],[r,'right']]){
    const pt=joint(a,n+'Foot')
    p.position.set(pt.x,.009,pt.z);p.material.opacity=.88*(1-ease(.11,.41,pt.y))
    p.scale.set(.48,.42,1)
   }
  }
 }
}
export async function setup(w,h,cast,mode){
 const {scene,cam,draw,camera}=prepare(w,h)
 const lights=roof(scene),c=await actors(scene,cast),all=ids.map(id=>c[id]),table=tea(scene),shadow=shade(scene,c)
 const output=document.createElement('canvas');output.width=w;output.height=h
 const pen=output.getContext('2d',{alpha:false});pen.scale(w/1920,h/1080)
 const graph=graphic(pen)
 window.report={fps:30,actors:all.map(a=>[a.root.name,a.height]),contact:[],timeline:[]}
 function crowd(t,active,skip=[]){
   for(let i=1;i<10;i++){
    let who=all[i]
    if(who.root.visible||skip.includes(who))continue
    const phi=(-72+i*15.5)*R, x=sin(phi)*5.5,z=-cos(phi)*5.2
    // Reject offscreen extras before evaluating all their skinned vertices.
    const p=new T.Vector3(x,1,z).project(cam)
    if(Math.abs(p.x)>1.26||p.z>=1||Math.abs(p.y)>1.35)continue
    pose(who,1.47*t+i*.7,x,z,-phi/R,null,0,{bounce:.49,wave:i%3===1?.84+.15*cos(i+t*2.1):.08,dance:.46+.24*sin(t*1.4+i),turn:4*sin(t+i),laugh:i%3===0,lean:5*sin(6*t+i)})
   }
 }
 function intro(t){
   if(t<2){
    pose(c.MsWei,t,0,0,5,{guard:ease(1,2,t)})
    for(let i=1;i<10;i++){
     const angle=R*((i-5)*40+8),dist=2.91+.18*cos(i*5)-.34*ease(.04,1.89,t)
     pose(all[i],t+i*.45,dist*sin(angle),dist*cos(angle),angle/R+180,{guard:.59+.38*ease(.33,1.91,t),side:i%2?1:-1})
    }
    const b=ease(.01,2,t)
    camera(.12,.49,0,6.32-.94*b,-51+75*b,8.34-2.52*b,6-9*b,38)
   }else{
    let a=ease(2,3.86,t),guard=ease(3.42,3.97,t)
    pose(c.MsWei,t,0,0,-16+21*a,{guard},0,{tilt:-6+11*a,nod:4*sin(t*7),turn:9,wink:t>2.82&&t<3.09,aa:.12+.47*max(0,sin(t*23))})
    camera(.055,1.36+.1*a-.23*guard,0,2.17-.83*a+.78*guard,19-22*a,1.29-.27*guard,3-6*a)
    crowd(t)
   }
 }
 function bossIntro(t){
    const p=ease(40.02,42.12,t)
    if(t<42.95){
     const b=gate(40,40.15,41.63,42.08,t)
     pose(c.Damin,t,0,1.76*p,-7,{guard:.74*ease(41.93,42.5,t)},0,{run:b*.31,speed:1,stern:true,nod:5*cos(t*4)})
     if(t<41.18)camera(-.09,.3+.18*p,1.76*p,1.51+1.06*p,-31+35*p,.17,6-3*p)
     else camera(0,1.02+.37*p,1.76*p,3.42-p*1.7,31-32*p,.83+.21*p,-3+p*4)
     crowd(t)
    }else{
     let k=ease(42.95,44,t)
     pose(c.MsWei,t,0,0,27,{guard:.41+.32*k},0,{turn:-8,tilt:6,aa:.2})
     camera(.07,1.42-.04*k,0,1.61-.42*k,-9+19*k,1.33,4-5*k)
     crowd(t)
    }
 }
 function end(t){
  if(t<58.3){
   const v=ease(56.4,57.2,t)
   pose(c.Damin,t,0,0,-16,{guard:.92*(1-v),dodge:.84*(1-v)},0,{wave:.89*v,turn:13,nod:7+7*sin(9*t),tilt:-12*v,blink:t>56.98&&t<57.4?1:0,aa:.25+.56*max(0,sin(t*21))})
   camera(.033,.92+.44*v,0,2.81-.83*v+.075*(t-57.3),-22+28*v,.88+.41*v,4-5*v)
   crowd(t)
   return
  }
  const q=ease(58.36,59.27,t)
  table.visible=true;table.position.set(0,0,1)
  const order=['Hayama','Xiaohei','Abao','Damin','Zhengwei','Xiaomin','Second','MsWei','Xiaomi','SecondOne']
  for(let i=0;i<order.length;i++){
   const a=c[order[i]],back=i<6,x=back?[-2.28,-1.52,-.13,.81,1.57,2.31][i]:(i<8?-1:1)*([1.54,.62,.25,1.26][i-6])
   pose(a,t+i*.31,x,back?-1.08:.12,-x*6,null,0,{wave:i%2?.91:.27,tilt:(i%3-1)*7,turn:3*x,laugh:i!==3,bounce:.21,lean:-2*x,wink:i===7})
  }
  if(t<58.66)camera(0,.9,1,1.51,9-17*ease(58.3,58.66,t),1.74,0,35)
  else camera(.02,1.03,-.26,4.23+.83*q,-3+3*q,2.09+.25*q,-1+q,34)
 }
 const roundAt=t=>rounds.find(r=>t>=r.start&&t<r.end)
 return t0=>{
   let t=min(t0,59.4)
   lights(t);table.visible=false;for(const a of all)a.root.visible=false
   let r=roundAt(t),st={}
   if(t<4)intro(t)
   else if(t>=56.4)end(t)
   else if(t>=40&&t<44)bossIntro(t)
   else if(t>=19.67&&t<22){
    st=brothers(c,t)
    if(t<21.4){
     let progress=ease(19.67,21.4,t)
     camera(0,.87+.755*st.air,.04+progress*.65,4.19+1.97*st.air,24-42*progress,.77+1.32*progress,-5+11*progress,35)
    }else camera(0,1.26,.75,2.52,2,1.42,2)
    crowd(t)
   }else{
    st=duel(c,r,t)
    lens(camera,st,t)
    if(r.index===3){
     for(let a of [c.MsWei,c.SecondOne])rotate(a,180)
     for(const e of st.fx)e.p.applyAxisAngle(new T.Vector3(0,1,0),PI)
     cam.position.x*=-1;cam.quaternion.y*=-1;cam.quaternion.z*=-1;cam.updateMatrixWorld(true);crowd(t,r,[c.Second])
    }
    if(r.index!==3)crowd(t,r)
   }
   for(let o of st.fx||[]){
    const v=o.p.project(cam);o.x=960+960*v.x;o.y=540-540*v.y
    if(o.age<.016)window.report.contact.push({t,id:r.id,hit:o.e.what,x:Math.round(o.x),y:Math.round(o.y)})
   }
   shadow()
   pen.drawImage(draw(),0,0,1920,1080)
   graph(t0,r,st)
   return output
 }
}
