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
  const reach=wave?step(.22,1.13)-step(2.84,3.76):0
  const greetings=wave?step(.95,1.34)-step(2.52,2.99):0
  const swing=greetings*Math.sin((t-1.1)*Math.PI*3.05)
  const wrist=greetings*Math.sin((t-1.2)*Math.PI*3.05)
  const eye=wave?step(.06,.87)-step(2.93,3.97):0
  // The torso anticipates the hand. Settle the rib cage behind the
  // shoulders, keeping the pelvis and both leg chains in the standing pose.
  const float=wave?step(.19,.87)-step(2.87,3.60):0
  const weight=wave?step(.78,1.13)-step(2.49,3.04):0
  const ebb=weight*Math.sin((t-.97)*Math.PI*3.05)
  const follow=weight*Math.sin((t-1.04)*Math.PI*3.05)
  const gather=wave?step(.06,.25)-step(.25,.57):0
  const release=wave?step(3.22,3.64)-step(3.64,3.99):0
  const lean=-3.8*float+1.25*gather+.83*release
  if(!palm) {
    rot.spine=q(.54*float+.43*gather,-1.6-2*eye,-.7+.56*lean+.5*ebb)
    rot.chest=q(.4+.82*reach+.5*ebb,2.2+5*eye-1.08*ebb,.4+.34*lean+.81*ebb)
    rot.upperChest=q(.51*follow,1.3*float-1.31*follow,.1*lean+.76*follow)
    rot.neck=q(-.7-.39*float,-.5-1.9*eye+.73*follow,1.2-.25*lean)
    rot.head=q(.7-2.46*eye+1.08*swing,-2.1-1.48*eye,-2.8-4.4*eye-.51*wrist)
  }
  for (const [side,s] of [['left',1],['right',-1]]) {
    const f=(n,...xs)=>rot[side+n]=q(...xs)
    const dominant=side==='right'
    const active=dominant?reach:0
    const mix=(a,b)=>a*(1-active)+b*active
    const curl=1-active
    const bend=dominant?18:13
    const lift=dominant?-78:-82
    if(palm) {
      f('LowerArm',-58.8)
      f('Hand',-29)
      f('ThumbMetacarpal',0,-s*9,s*3)
      for(const [i,n] of ['Index','Middle','Ring','Little'].entries())
        f(n+'Proximal',0,s*[-5,-1,2,6][i],s)
      continue
    }
    // Abao holds her right forearm clear of the pouch. Wave in two stages,
    // letting the fingers and wrist trail the elbow.
    const liftNow=mix(lift,-13)+(dominant?1.06*follow:1.75*float-.89*follow)
    const sweep=mix(-7,12)
    f('Shoulder',0,-s*(2+sweep*.17),s*(liftNow*.136+4))
    f('UpperArm',-mix(6,75),-s*(sweep*.83-2),s*(liftNow*.86-4),'YZX')
    f('LowerArm',-mix(-3,9),-s*mix(bend,90+10*swing),0)
    f('Hand',-5,-s*mix(-1,15*wrist),-s*mix(4,15*wrist))
    for(const [i,n] of ['Index','Middle','Ring','Little'].entries()) {
      const grip=[.26,.35,.44,.49][i]*curl+.03*active
      const spread=[-5,-1,3,7][i]
      f(n+'Proximal',0,s*spread*(.14*curl+active),-s*32*grip)
      f(n+'Intermediate',0,0,-s*66*grip)
      f(n+'Distal',0,0,-s*39*grip)
    }
    f('ThumbMetacarpal',5+2*curl,-s*(5+3*active),-s*(5*curl-1))
    f('ThumbProximal',2*curl,s*5*curl,s*2*curl)
    f('ThumbDistal',2*curl,s*(4+5*curl),-s*(1+5*curl))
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
    asset:{version:'2.0',generator:'3WA / Field Guide'},extensionsUsed:[extension],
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
