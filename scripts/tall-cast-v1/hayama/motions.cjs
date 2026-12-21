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
  // Shift from a planted stance into a thumbs-up. Wind up at the
  // shoulder, close the fingers progressively, then raise the thumb.
  const hold=(a,b,c,d)=>wave?step(a,b)-step(c,d):0
  const brace=hold(.03,.91,3.03,3.94)
  const reach=hold(.29,1.41,2.84,3.69)
  const grip=hold(.38,1.04,3.1,3.68)
  const thumb=hold(.86,1.37,2.97,3.44)
  const turn=hold(.07,1.31,2.94,3.9)
  const coil=hold(.03,.37,.38,.87)
  const beat=hold(1.76,2.17,2.17,2.65)
  const nod=hold(1.69,2.05,2.08,2.54)
  const lift=hold(1.07,1.56,1.56,1.82)
  const recover=hold(3.19,3.61,3.61,4)
  if(!palm){
    rot.spine=q(-.22+.72*turn+1.2*nod,1.6+2.4*turn-1.8*coil,-.2-.25*turn+.5*coil)
    rot.chest=q(-.7+1.7*turn+1.5*nod,.7+6.3*turn-1.4*coil,.15+.35*turn-.44*beat)
    rot.upperChest=q(-.54*reach+.7*nod,1.2+4.1*turn+.54*beat,.45*turn+.28*lift)
    rot.neck=q(.68+1.51*nod-.4*lift,-.7-4.6*turn,.6*coil-.53*turn)
    rot.head=q(.4-2.16*turn+6.62*nod-.7*recover,-3.5-10.4*turn+1.42*coil,.67-2.1*reach+.39*beat)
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
    const a=right?reach:brace
    const mix=(x,y)=>x+(y-x)*a
    if(right){
      f('Shoulder',0,mix(.9,3),mix(6.9,2.2)-.74*beat+.62*coil)
      f('UpperArm',mix(-7,-29)-2.7*lift,mix(-8,7.4)+3.8*beat-3.5*coil,mix(49,41.5)-5.5*beat-1.2*lift,'YZX')
      f('LowerArm',mix(3,-42),mix(18,107.4)+3.7*beat+3.2*lift,mix(22,0))
      f('Hand',mix(-4,-9.7),mix(-3,-26)-2*lift+2.5*beat,mix(4,-.5)+3.4*lift)
    }else{
      f('Shoulder',0,mix(-1,1.4),mix(-7,-4))
      f('UpperArm',mix(-3,45),mix(9,-12),mix(-49,-35.5),'YZX')
      f('LowerArm',mix(2,6),mix(-14,-86),mix(-22,0))
      f('Hand',mix(-4,-11),mix(2,18),mix(-4,-8))
    }
    // Avoid a pinched little-finger root. Let the middle joints carry
    // the last part of the curl, leaving a narrow gap against the palm.
    for(const [i,n] of ['Index','Middle','Ring','Little'].entries()) {
      const curl=right?hold(.41-i*.04,1.11-i*.04,3.1+i*.03,3.58+i*.03):0
      const bend=(r0,r1)=>r0+(r1-r0)*curl
      const loose=[.23,.31,.38,.43][i]*(right?1:1-.55*brace)
      f(n+'Proximal',0,s*[-3,-1,1,4][i]*.21*(1-curl)+[-4.4,-1.3,1.6,5.3][i]*curl,-s*bend(31*loose,[60,60,60,44][i]),'ZYX')
      f(n+'Intermediate',0,0,-s*bend(62*loose,[70,70,70,72][i]))
      f(n+'Distal',0,0,-s*bend(29*loose,[44,44,44,45][i]))
    }
    if(right){
      f('ThumbMetacarpal',5-4*thumb,3+8*grip+18*thumb,4+2*grip-8*thumb)
      f('ThumbProximal',3-2*thumb,-4+16*thumb,-2+2*thumb)
      f('ThumbDistal',2-2*thumb,-8+7*thumb,3-2*thumb)
    }else{
      f('ThumbMetacarpal',6-2*brace,-3-2*brace,-4+3*brace)
      f('ThumbProximal',3-2*brace,4,2)
      f('ThumbDistal',2-2*brace,8-5*brace,-3+2*brace)
    }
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
    asset:{version:'2.0',generator:'3WA / Hayama'},extensionsUsed:[extension],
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
