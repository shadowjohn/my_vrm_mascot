import * as T from 'three'
import {loadActor} from '@3wa/actor'
import {eyes,material} from './material.js'
import plan from '../gray-five-q/ref/cues.json'
const names=['Second', 'Damin', 'SecondOne', 'Abao', 'MsWei']
const R=Math.PI/180,V=()=>new T.Vector3()
const specs=[
 // head facing, pitch (positive = down), body facing, key, tone, expression, pupils
 [[-6,-29,18,[-.83,.87,.39],[.96,.061],1,[0,-.004]],[-16,12,21,[-.66,.53,.65],[.96,.065],1,[.003,-.005]]],
 [[-27,7,-42,[-.9,.34,.39],[.88,.043],2,[-.002,.002]],[0,-7,0,[.0,.68,.57],[.90,.07],2,[0,0]]],
 [[-6,7,14,[-.6,.86,.59],[.985,.071],1,[.007,-.003]],[37,-21,16,[-.68,.69,.57],[.978,.069],1,[.008,-.005]]],
 [[26,10,32,[.65,.9,.31],[.88,.045],1,[.009,0]],[-7,8,-12,[.84,.67,.38],[.92,.052],1,[.003,-.005]]],
 [[-13,19,-19,[-.94,-.35,.3],[.82,.05],0,[.0005,-.007]],[0,23,-8,[.94,-.1,.43],[.83,.063],0,[0,-.009]]]
]
// Sample the skin directly in the unposed VRM. The vertex shader uses the same local coordinates.
function sample(mesh,eye,sign){
 const [ipd,y,z]=eye,g=mesh.geometry,index=g.index,pos=g.attributes.position
 const tri=new T.Triangle(),b=V(),p=new T.Vector3(sign*ipd/2,y,0)
 const get=i=>index?index.getX(i):i
 let result,depth=0
 for(let k=0;k<(index?.count||pos.count);k+=3){
  const a=get(k),c=get(k+1),d=get(k+2)
  if(pos.getZ(a)<z*.58)continue
  tri.a.set(pos.getX(a),pos.getY(a),0)
  tri.b.set(pos.getX(c),pos.getY(c),0)
  tri.c.set(pos.getX(d),pos.getY(d),0)
  if(tri.getArea()<1e-12||!tri.containsPoint(p))continue
  tri.getBarycoord(p,b)
  const z0=pos.getZ(a)*b.x+pos.getZ(c)*b.y+pos.getZ(d)*b.z
  if(z0<=depth)continue
  result=V();depth=z0
  for(const [i,w] of [[a,b.x],[c,b.y],[d,b.z]])result.addScaledVector(mesh.getVertexPosition(i,V()).applyMatrix4(mesh.matrixWorld),w)
 }
 if(!result)throw Error('No front eye surface '+mesh.name)
 return result
}

// Hair and face sections share a sculpt but have split vertices. Resolve their
// shared edges in bind space, then filter only the material boundary, not the mesh.
function featherEdges(parts){
 const dictionary=new Map(),nodes=[],groups=[]
 const here=V()
 for(const [g,skin] of parts){
  const p=g.attributes.position, I=g.index
  const v=Array.from({length:p.count},(_,i)=>{
   const key=here.fromBufferAttribute(p,i).toArray().join('/')
   let k=dictionary.get(key)
   if(k===undefined){
    k=nodes.length
    nodes.push({near:[],sum:0,n:0,normal:V()})
    dictionary.set(key,k)
   }
   nodes[k].normal.add(here.fromBufferAttribute(g.attributes.normal,i))
   return k
  })
  for(let i=0;i<(I?.count||p.count);i+=3) {
   let a=v[I?I.getX(i):i],b=v[I?I.getX(i+1):i+1],c=v[I?I.getX(i+2):i+2]
   for(const [t,j,k] of [[a,b,c],[b,c,a],[c,a,b]]){
    const pt=nodes[t]
    pt.near.push(j,k)
    pt.sum+=skin;pt.n++
   }
  }
  groups.push([g,v])
 }
 let field=nodes.map(pt=>pt.sum/Math.max(1,pt.n))
 for(let i=0;i<4;i++)field=nodes.map((pt,j)=>pt.near.length?.34*field[j]+.66*pt.near.reduce((s,k)=>s+field[k],0)/pt.near.length:field[j])
 let normals=nodes.map(n=>n.normal.normalize())
 for(let i=0;i<3;i++)normals=nodes.map((n,j)=>{
   if(!n.near.length)return normals[j]
   return n.near.reduce((v,k)=>v.add(normals[k]),V()).normalize().lerp(normals[j],.4).normalize()
 })
 for(const [g,v] of groups){
   g.setAttribute('skinWeightQ',new T.Float32BufferAttribute(v.map(i=>field[i]),1))
   let n=g.attributes.normal
   for(let i=0;i<v.length;i++){
    const a=v[i]
    const p=here.fromBufferAttribute(n,i).lerp(normals[a],.72).normalize()
    n.setXYZ(i,p.x,p.y,p.z)
   }
   n.needsUpdate=true
 }
}
export async function setup(w,h,cast,mode){
 const gl=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 gl.autoClear=false;gl.setSize(w,h,false);gl.setClearColor(0,0)
 const cam=new T.OrthographicCamera(-360,360,194,-194,.1,6000)
 cam.position.z=3000;cam.updateMatrixWorld(true)
 const scenes=[],report={fps:30,actors:[],shots:{}}
 window.report=report
 for(let role=0;role<5;role++){
  const name=names[role],actor=await loadActor(name,cast[name]),mats=new Map(),parts=[],iris=[],scene=new T.Scene()
  actor.root.name=name
  scene.add(actor.root)
  actor.root.traverse(obj=>{
   if(!obj.isMesh)return
   const m=obj.material
   if(name==='Abao'){
    if(m.name==='A5. Apricot')m.name='Apricot'
    if(m.name.includes('Rose ash'))m.name='Hair • Silver'
    if(m.name.startsWith('A5.Outfit'))m.name='Tailoring • Navy'
    if(m.name.includes('Ink • hairline'))m.name='Hair • Edge'
   }
   if((m.isMToonMaterial&&m.isOutline)||m.name.startsWith('C •')){obj.visible=false;return}
   if(m.name==='Apricot')iris.push(obj)
   if(m.name==='Apricot'||m.name.startsWith('Hair •')||m.name.startsWith('Tailoring •'))parts.push([obj.geometry,+(m.name==='Apricot')])
   if(!mats.has(m))mats.set(m,material(m,role,[w,h]))
   obj.material=mats.get(m)
  })
  featherEdges(parts)
  if(iris.length!==1)throw Error('eye count '+name+' '+JSON.stringify([...mats.keys()].map(m=>m.name)))
  report.actors.push({name,height:actor.height,eyes:iris.map(m=>m.name)})
  let previous=-1,base
  scenes.push((solo,step)=>{
   const [yaw,pitch,body,light,levels,em,sight]=specs[role][solo]
   const ix=plan.solo[role].introIndex
   const dest=solo?plan.solo[role].eyes:plan.intro.eyesAtStart[ix]
   const [a,b]=dest,span=Math.hypot(a[0]-b[0],a[1]-b[1])
   const dx=solo?0:step*plan.intro.dxPerStep[ix===0?'leftEdge':ix===4?'rightEdge':'middle']
   if(previous!==solo){
    const root=actor.root
    root.position.set(0,0,0);root.rotation.set(0,body*R,0);root.scale.setScalar(1)
    actor.update(0,{noProps:true})
    if(name==='Abao'){
     // Put down the removed map and pencil for the family portrait.
     for(const [side,sgn] of [['left',1],['right',-1]]){
      actor.joints[side+'UpperArm'].rotation.set(0,0,-sgn*1.12)
      actor.joints[side+'LowerArm'].rotation.set(0,-sgn*.31,0)
     }
    }
    const n=actor.joints.neck,H=actor.joints.head
    n.quaternion.setFromEuler(new T.Euler(pitch*.34*R,(yaw-body)*.41*R,0,'YXZ'))
    const q=H.parent.getWorldQuaternion(new T.Quaternion()).invert()
    H.quaternion.copy(q.multiply(new T.Quaternion().setFromEuler(new T.Euler(pitch*R,yaw*R,0,'YXZ'))))
    actor.vrm.humanoid.update();root.updateMatrixWorld(true)
    let [l,r]=[-1,1].map(side=>sample(iris[0],eyes[role],side)),d=r.clone().sub(l)
    const factor=span/Math.hypot(d.x,d.y)*(solo?([.856,1.01,.85,.872,1.016][role]):([1.05,1.025,.946,1.016,.971][role]))
    const roll=-Math.atan2(b[1]-a[1],b[0]-a[0])-Math.atan2(d.y,d.x)
    root.scale.setScalar(factor);root.rotateOnWorldAxis(new T.Vector3(0,0,1),roll)
    const mid=l.add(r).multiplyScalar(factor*.5).applyAxisAngle(new T.Vector3(0,0,1),roll)
    base=new T.Vector3((a[0]+b[0])*.5-360,194-(a[1]+b[1])*.5,0).sub(mid)
    report.shots[name+solo]={pitch,yaw,span,roll:roll/R,factor}
    previous=solo
   }
   actor.root.position.copy(base);actor.root.position.x+=dx+(solo&&role===3?-47:0)+(!solo?([4,8,1,-12,2][role]):0);actor.root.position.y-=solo?([20,64,42,4,21][role]):([15,-4,5,8,7][role])
   for(let m of mats.values()){
    const u=m.uniforms
    u.dir.value.set(...sight);u.key.value.set(...light);u.tone.value.set(...levels,0);u.closeup.value=solo
   }
   gl.clearDepth()
   gl.render(scene,cam)
  })
 }
 const sheet=()=>{let c=document.createElement('canvas');c.width=w;c.height=h;return c}
 const output=sheet(),ctx=output.getContext('2d',{alpha:false}),frames=new Map()
 function shoot(key){
  if(frames.has(key))return frames.get(key)
  let solo=key<0,i=-key-1,c=sheet(),p=c.getContext('2d',{alpha:false})
  if(!solo)p.fillStyle='#090909'
  else{
    const grad=p.createLinearGradient(0,0,0,h),colors=[['#484848','#101010'],['#0c0c0c','#232323'],['#363636','#101010'],['#191919','#101010'],['#2a2a2a','#101010']][i]
    grad.addColorStop(0,colors[0]);grad.addColorStop(1,colors[1]);p.fillStyle=grad
  }
  p.fillRect(0,0,w,h);if(solo&&i===0){const a=p.createRadialGradient(w*.04,0,0,w*.04,0,w*.45);a.addColorStop(0,"#f2f2f243");a.addColorStop(1,"#11111100");p.fillStyle=a;p.fillRect(0,0,w,h)}
  gl.clear()
  for(let ix of (solo?[i]:[0,2,4,3,1]))scenes[ix](+solo,key)
  p.drawImage(gl.domElement,0,0)
  if(solo)frames.set(key,c)
  return c
 }
 let last
 return t=>{
  const f=Math.min(385,Math.round(t*30))
  if(f<113){
   const s=plan.intro.step[f]
   if(s!==last)ctx.drawImage(shoot(s),0,0)
   last=s
  }else{
   last=null
   let i=plan.solo.findIndex(o=>f<=o.last)
   const x=plan.mix.findIndex(m=>f>=m.first&&f<=m.last)
   if(x!==-1)i=x
   ctx.drawImage(shoot(-i-1),0,0)
   if(x!==-1){
    const m=plan.mix[x]
    ctx.globalAlpha=m.incoming[f-m.first];ctx.drawImage(shoot(-i-2),0,0);ctx.globalAlpha=1
   }
  }
  return output
 }
}
