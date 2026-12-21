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

// The shoulder breadth and upper-arm length are taken from each actor's
// T pose. The larger jackets need more clearance at the waist.
function sample(T,mode,avatar,rig) {
  const r=Math.PI/180
  const q=(x=0,y=0,z=0,order='YXZ')=>new T.Quaternion().setFromEuler(new T.Euler(x*r,y*r,z*r,order))
  const rot={}
  const palm=mode==='Palms'
  const wide=avatar==='Damin'||avatar==='Xiaohei'
  const boy=avatar==='Second'||avatar==='SecondOne'
  if(!palm){
    rot.spine=q(0,1.5,-.25)
    rot.chest=q(.25,1.2,.45)
    rot.upperChest=q(0,.35,0)
    rot.neck=q(0,-1.1,.37)
    rot.head=q(boy?.28:-.42,-2.3,boy?1.15:-.73)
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
    const get=k=>rig.nodes[rig.humanBones[side+k].node].translation
    const span=Math.abs(get('Shoulder')[0]+get('UpperArm')[0])
    const arm=Math.hypot(...get('LowerArm'))+Math.hypot(...get('Hand'))
    const margin=Math.max(0,Math.min(3.3,(.42-span/arm)*21))
    const angle=(wide?65.5:boy?67.5:69.5)-margin
    f('Shoulder',0,-s,-s*6.5)
    f('UpperArm',-5,s*8,-s*(angle+(s<0?.5:0)),'YZX')
    f('LowerArm',3,-s*(s>0?12:16),0)
    f('Hand',-4,s*2,-s*3)
    for(const [i,n] of ['Index','Middle','Ring','Little'].entries()) {
      const t=[.19,.26,.31,.38][i]
      f(n+'Proximal',0,s*[-1.8,-.7,.8,2][i],-s*30*t)
      f(n+'Intermediate',0,0,-s*60*t)
      f(n+'Distal',0,0,-s*28*t)
    }
    f('ThumbMetacarpal',5,-s*4,-s*4)
    f('ThumbProximal',3,s*4,s*2)
    f('ThumbDistal',2,s*8,-s*3)
  }
  return rot
}

function bake(T, rig, mode, avatar) {
  const {nodes,humanBones}=rig
  const seconds=1, fps=1, count=2
  const payload=[], bufferViews=[], accessors=[]
  const animation={name:avatar+' '+mode,samplers:[],channels:[]}
  const extension='VRMC_vrm_animation'
  const doc={
    asset:{version:'2.0',generator:'3WA / Cast'},extensionsUsed:[extension],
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
  const rotations=Array.from({length:count},(_,i)=>sample(T,mode,avatar,rig))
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
