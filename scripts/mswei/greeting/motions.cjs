// Recover the model's own rest translations in a neutral axis basis.
// In particular the source fingers are rotated, hierarchical Blender bones.
const assert = require('node:assert/strict')
function skeleton(T, model) {
  const poses = model.extensions.VRMC_vrm.humanoid.humanBones
  const indexToName = new Map(Object.entries(poses).map(([key,{node}])=>[node,key]))
  assert.equal(indexToName.size,52)
  const nodes=[], humanBones={}
  function visit(i,parent,matrix,origin) {
    const node=model.nodes[i]
    const tr = node.matrix ? new T.Matrix4().fromArray(node.matrix) : new T.Matrix4().compose(
      new T.Vector3(...(node.translation||[])), new T.Quaternion(...(node.rotation||[])),
      new T.Vector3(...(node.scale||[1,1,1])))
    const world=matrix.clone().multiply(tr)
    if(indexToName.has(i)) {
      const name=indexToName.get(i)
      const point=new T.Vector3().setFromMatrixPosition(world)
      const translation=point.clone().sub(origin).toArray()
      assert(translation.every(Number.isFinite))
      const idx=nodes.length
      if(parent!==null)(nodes[parent].children??=[]).push(idx)
      else assert.equal(name,'hips')
      nodes.push({name,translation})
      humanBones[name]={node:idx}
      parent=idx
      origin=point
    }
    for (const child of node.children||[]) visit(child,parent,world,origin)
  }
  for(const i of model.scenes[model.scene??0].nodes) visit(i,null,new T.Matrix4(),new T.Vector3())
  assert.equal(nodes.length,52)
  assert(nodes[0].translation[1]>.4)
  return {nodes,humanBones}
}

function sample(T,t,mode) {
  const r=Math.PI/180
  const q=(x=0,y=0,z=0,order='YXZ')=>new T.Quaternion().setFromEuler(new T.Euler(x*r,y*r,z*r,order))
  const rot={}
  const sat=v=>Math.max(0,Math.min(v,1))
  const smooth=x=>sat(x)**2*(3-2*sat(x))
  const step=(a,b)=>smooth((t-a)/(b-a))
  const palm=mode==='Palms'
  const wave=mode==='Wave'
  // Keep the feet and pelvis planted. The left arm gathers before the
  // right elbow rises, the wrist carries two ripples and the head nods last.
  const hold=(a,b,c,d)=>wave?step(a,b)-step(c,d):0
  const settle=hold(.04,.98,2.95,3.96)
  const reach=hold(.36,1.27,2.76,3.62)
  const open=hold(.64,1.36,2.68,3.42)
  const turn=hold(.07,1.03,2.57,3.86)
  const wrist=hold(1.14,1.45,2.36,2.72)*Math.sin((t-1.29)*Math.PI*2.71)
  const ripple=hold(1.06,1.38,2.28,2.66)*Math.sin((t-1.19)*Math.PI*2.71)
  const nod=hold(2.35,2.93,2.93,3.64)
  const lead=hold(.11,.32,.32,.66)
  const glance=hold(.01,.53,1.21,2.12)
  const recover=hold(3.26,3.67,3.67,4)
  if(!palm){
    rot.spine=q(.9*turn+2.6*nod,-1.8-2.6*turn,.5+1.05*turn-.17*ripple)
    rot.chest=q(.3+2.8*nod,4+8.5*turn-1.1*lead,-.85+1.2*turn-.8*lead+.32*ripple)
    rot.upperChest=q(-.54*reach+1.3*nod,1.1+4.2*turn-.4*ripple,.2+1.4*turn+.29*wrist)
    rot.neck=q(-.35-.9*turn+1.5*nod,-1.2-3*turn,-.65-.34*turn+.64*lead)
    rot.head=q(-1.8-1.2*turn+6.1*nod-.72*recover,-4-6.2*turn-3.8*glance,2.4+2.2*turn-.36*wrist-2.5*nod)
  }
  for(const [side,s] of [['left',1],['right',-1]]){
    const f=(n,...xs)=>rot[side+n]=q(...xs)
    if(palm) {
      f('LowerArm',-58.8)
      f('Hand',-29)
      f('ThumbMetacarpal',0,-s*9,s*3)
      for(const [i,n] of ['Index','Middle','Ring','Little'].entries())
        f(n+'Proximal',0,s*[-5,-1,2,6][i],s)
      continue
    }
    const right=side==='right'
    const a=right?reach:settle
    const mix=(x,y)=>x+(y-x)*a
    if(right){
      f('Shoulder',0,.9+1.6*reach,mix(7.2,.5)-.53*ripple)
      f('UpperArm',mix(-7,-71),mix(-8,15),mix(71.4,27)-.84*ripple,'YZX')
      f('LowerArm',mix(3,35),mix(16,106+5.1*ripple),0)
      f('Hand',mix(-4,-7),mix(-3,8+11*wrist),mix(4,-6+8*wrist))
    }else{
      f('Shoulder',0,mix(-1,1),mix(-7,-5))
      f('UpperArm',mix(-3,49.3),mix(9,-7.5),mix(-71.4,-40.2),'YZX')
      f('LowerArm',mix(2,5.2),mix(-13,-90.3),0)
      f('Hand',mix(-5,-18),mix(2,24.5),mix(-4,-9.4))
    }
    const spread=right?open:settle
    for(const [i,n] of ['Index','Middle','Ring','Little'].entries()) {
      const grip=[.18,.26,.32,.39][i]*(1-spread)+[.035,.044,.069,.105][i]*spread
      f(n+'Proximal',0,s*[-4,-1,2,6][i]*(.26+.42*spread),-s*29*grip)
      f(n+'Intermediate',0,0,-s*61*grip)
      f(n+'Distal',0,0,-s*31*grip)
    }
    f('ThumbMetacarpal',6-2*spread,-s*(3+2*spread),-s*(4-3*spread))
    f('ThumbProximal',3-2*spread,s*4,s*2)
    f('ThumbDistal',2-2*spread,s*(8-5*spread),-s*(3-2*spread))
  }
  return rot
}

function bake(T, rig, mode, avatar) {
  const {nodes,humanBones}=rig
  const seconds=mode==='Wave'?4:1, fps=mode==='Wave'?60:1, count=seconds*fps+1
  const payload=[], bufferViews=[], accessors=[]
  const animation={name:avatar+' '+mode,samplers:[],channels:[]}
  const extension='VRMC_vrm_animation'
  const doc={
    asset:{version:'2.0',generator:'3WA / Ms Wei'},extensionsUsed:[extension],
    extensions:{[extension]:{specVersion:'1.0',humanoid:{humanBones}}},
    scene:0,scenes:[{nodes:[0]}],nodes,animations:[animation],bufferViews,accessors,
  }
  let offset=0
  function data(type,arr) {
    const bytes=Buffer.from(Float32Array.from(arr).buffer)
    payload.push(bytes)
    const bufferView=bufferViews.push({buffer:0,byteOffset:offset,byteLength:bytes.length})-1
    offset+=bytes.length
    return accessors.push({bufferView,componentType:5126,count,type})-1
  }
  const input=data('SCALAR',Array.from({length:count},(_,i)=>i/fps))
  Object.assign(accessors[0],{min:[0],max:[seconds]})
  const rotations=Array.from({length:count},(_,i)=>sample(T,i/fps,mode))
  function track(node,path,type,values) {
    const output=data(type,values)
    const sampler=animation.samplers.push({input,output,interpolation:'LINEAR'})-1
    animation.channels.push({sampler,target:{node,path}})
  }
  nodes.forEach(({name},node)=>{
    let prev=null
    const frames=rotations.map(rot=>{
      const current=rot[name]||new T.Quaternion()
      assert(Math.abs(current.length()-1)<1e-6)
      if(prev)assert(current.angleTo(prev)<.19 && current.dot(prev)>0,'Motion jump '+name)
      prev=current
      return current.toArray()
    })
    assert.deepEqual(frames[0],frames.at(-1))
    track(node,'rotation','VEC4',frames.flat())
  })
  track(0,'translation','VEC3',Array.from({length:count},()=>nodes[0].translation).flat())
  doc.buffers=[{byteLength:offset}]
  const header=Buffer.from(JSON.stringify(doc)), n=(header.length+3)&~3
  const result=Buffer.alloc(28+n+offset,0x20)
  result.write('glTF',0)
  result.writeUInt32LE(2,4)
  result.writeUInt32LE(result.length,8)
  result.writeUInt32LE(n,12)
  result.write('JSON',16)
  header.copy(result,20)
  result.writeUInt32LE(offset,20+n)
  result.write('BIN\0',24+n)
  Buffer.concat(payload).copy(result,28+n)
  return result
}
module.exports={skeleton,bake}
