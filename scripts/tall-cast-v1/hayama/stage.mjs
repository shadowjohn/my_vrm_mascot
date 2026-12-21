import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'
import {VRMAnimationLoaderPlugin,createVRMAnimationClip,VRMLookAtQuaternionProxy} from '@pixiv/three-vrm-animation'

const $=id=>document.getElementById(id)
const group=(selector)=>[...document.querySelectorAll(selector)]
const pressed=(b,on)=>b.setAttribute('aria-pressed',String(on))
const state=document.body.dataset
const V=T.Vector3, rad=Math.PI/180
const ui=$('frame')
const channels=['happy','angry','blink','blinkLeft','blinkRight']
function decode(data) {
  const s=atob(data), arr=new Uint8Array(s.length)
  for(let i=0;i<s.length;i++)arr[i]=s.charCodeAt(i)
  return arr.buffer
}

// Mouth and lids are independent VRM channels. These pose-only takes contain
// no expression curves, so the expression manager retains weights on seeks.
function expressions(vrm,redraw) {
  const manager=vrm.expressionManager
  const bound=id=>!!manager?.getExpression(id)?.binds?.length
  const ready=channels.every(bound)
  state.emotes=String(ready)
  if(!ready)return
  const mouths=group('button[data-mouth]'), eyes=group('button[data-eyes]')
  let timer,shut=false
  function apply(mouth,lids) {
    state.mouth=mouth
    state.eyes=lids
    manager.setValue('happy',Number(mouth==='laugh'))
    manager.setValue('angry',Number(mouth==='serious'))
    manager.setValue('blink',Number(lids==='closed'||(lids==='natural'&&shut)))
    manager.setValue('blinkLeft',Number(lids==='wink'))
    manager.setValue('blinkRight',Number(lids==='winkRight'))
    manager.update()
    // A paused pose has no VRM update tick. Upload texture transforms to
    // both MToon maps immediately, without advancing the rig or spring cache.
    for(const material of vrm.materials||[])material.update?.(0)
    mouths.forEach(b=>pressed(b,b.dataset.mouth===mouth))
    eyes.forEach(b=>pressed(b,b.dataset.eyes===lids))
  }
  // A short binary eyelid hold is also visible on a paused canvas. Changing
  // the mouth leaves the next blink intact. Manual lids cancel both timers.
  function schedule(first) {
    if(state.eyes!=='natural'||document.hidden)return
    const delay=shut?110+Math.random()*32:first?1100+Math.random()*520:2400+Math.random()*2250
    timer=setTimeout(()=>{
      shut=!shut
      apply(state.mouth,state.eyes)
      redraw()
      schedule(false)
    },delay)
  }
  function select(lids) {
    clearTimeout(timer)
    shut=false
    apply(state.mouth,lids)
    redraw()
    schedule(true)
  }
  mouths.forEach(b=>b.onclick=()=>{apply(b.dataset.mouth,state.eyes);redraw()})
  eyes.forEach(b=>b.onclick=()=>select(b.dataset.eyes))
  document.addEventListener('visibilitychange',()=>{
    if(state.eyes==='natural')select('natural')
  })
  apply('smile','open')
  $('emotions').hidden=false
}

async function load() {
  const {model,motion}=window.bundle
  delete window.bundle
  const file=await new GLTFLoader().register(p=>new VRMLoaderPlugin(p)).parseAsync(decode(model),'')
  const vrm=file.userData.vrm
  if(vrm?.meta?.metaVersion!=='1')throw Error('Expected VRM 1.0')
  if(vrm.lookAt){
    const proxy=new VRMLookAtQuaternionProxy(vrm.lookAt)
    proxy.name='VRMLookAtQuaternionProxy'
    vrm.scene.add(proxy)
  }
  const mixer=new T.AnimationMixer(vrm.scene), actions={}
  for (const [key,src] of Object.entries(motion)) {
    const animation=await new GLTFLoader().register(p=>new VRMAnimationLoaderPlugin(p)).parseAsync(decode(src),'')
    const clip=createVRMAnimationClip(animation.userData.vrmAnimations[0],vrm)
    if(clip.tracks.length<53)throw Error('Missing tracks')
    const action=mixer.clipAction(clip)
    action.clampWhenFinished=true
    action.setLoop(T.LoopOnce,1)
    actions[key]=action
  }
  const h=vrm.humanoid, rig=vrm.scene
  const wrist=side=>joint(side+'Hand')
  function joint(key) {return h.getRawBoneNode(key).getWorldPosition(new V())}
  rig.updateMatrixWorld(true)
  if(wrist('left').x<0||wrist('right').x>0)throw Error('Unexpected hand basis')
  rig.traverse(o=>{if(o.isMesh)o.frustumCulled=false})
  const springs=vrm.springBoneManager
  const bones=Array.from(springs?.joints||[],j=>j.bone)
  const rest=bones.map(b=>b.quaternion.clone()), cache={}
  let physics=bones.length>0, current=''
  state.joints=String(bones.length)
  $('hair').hidden=!physics
  function pose(mode,t) {
    if(current!==mode){
      mixer.stopAllAction()
      h.resetNormalizedPose()
      actions[mode]?.reset().play()
      current=mode
    }
    // A LoopOnce action pauses at the last key. Wrap this closed clip so
    // consecutive cycles and reverse inspection always evaluate the track.
    if(mode!=='T')mixer.setTime(mode==='Wave'?t%4:.5)
    vrm.update(0)
    rig.updateMatrixWorld(true)
  }
  function solve(mode) {
    if(cache[mode]||!bones.length)return
    pose(mode,0)
    springs.reset()
    const step=()=>{
      springs.update(1/60)
      rig.updateMatrixWorld(true)
    }
    for(let i=0;i<75;i++)step()
    const result=cache[mode]=[]
    const frames=mode==='Wave'?240:1
    const first=bones.map(b=>b.quaternion.clone())
    let swing=0
    for(let i=0;i<frames;i++){
      pose(mode,i/60)
      step()
      const rotations=bones.map(b=>b.quaternion.clone())
      result.push(rotations)
      for(let k=0;k<bones.length;k++)swing=Math.max(swing,rotations[k].angleTo(first[k])/rad)
    }
    if(!Number.isFinite(swing))throw Error('Invalid spring rotation')
    if(mode==='Wave')state.swing=swing.toFixed(3)
  }
  function sample(mode,t=0) {
    solve(mode)
    pose(mode,t)
    const frame=mode==='Wave'?t*60:0
    for(let i=0;i<bones.length;i++){
      const b=bones[i]
      if(!physics)b.quaternion.copy(rest[i])
      else {
        const a=Math.floor(frame)%cache[mode].length
        const c=(a+1)%cache[mode].length
        b.quaternion.copy(cache[mode][a][i]).slerp(cache[mode][c][i],frame-Math.floor(frame))
      }
      b.updateMatrix()
    }
    rig.updateMatrixWorld(true)
    state.pose=mode
    state.time=t.toFixed(3)
  }
  return {vrm,rig,joint,sample,wrist,setPhysics(v){physics=v}}
}

function bounds(actor) {
  // Evaluate posed skin vertices. Skeleton helpers and unposed AABBs distort
  // the full-body fit and the apparent distance between feet and ground.
  const body=new T.Box3(),tool=new T.Box3()
  const p=new V(), baseFeet=[new T.Box3(),new T.Box3()]
  const feet=['leftFoot','rightFoot'].map(k=>actor.joint(k))
  const low=[]
  actor.rig.traverse(o=>{
    if(!o.isMesh||!o.geometry?.attributes?.position||!o.visible)return
    const accessory=/wrench|spanner|扳手/i.test([o.name,o.parent?.name,o.material?.name].join(' '))
    for(let i=0;i<o.geometry.attributes.position.count;i++){
      o.getVertexPosition(i,p).applyMatrix4(o.matrixWorld)
      body.expandByPoint(p)
      if(accessory)tool.expandByPoint(p)
      if(p.y<.13)low.push(p.clone())
    }
  })
  if(body.isEmpty()||!Number.isFinite(body.max.y))throw Error('Empty character')
  for(const point of low){
    if(point.y>body.min.y+.024)continue
    const i=point.distanceToSquared(feet[0])<point.distanceToSquared(feet[1])?0:1
    baseFeet[i].expandByPoint(point)
  }
  return {size:body.getSize(new V()),body,tool,feet:baseFeet}
}

function shadows(scene,measure) {
  const canvas=document.createElement('canvas')
  canvas.width=canvas.height=192
  const ctx=canvas.getContext('2d')
  const gradient=ctx.createRadialGradient(96,96,2,96,96,96)
  gradient.addColorStop(0,'#182331')
  gradient.addColorStop(.44,'#38475b7a')
  gradient.addColorStop(1,'#72839200')
  ctx.fillStyle=gradient
  ctx.fillRect(0,0,192,192)
  const tex=new T.CanvasTexture(canvas)
  tex.colorSpace=T.SRGBColorSpace
  const {feet,size,body}=measure
  function shadow(c,w,d,opacity) {
    const mat=new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false,opacity,side:T.DoubleSide})
    const mesh=new T.Mesh(new T.PlaneGeometry(w,d),mat)
    mesh.rotation.x=-Math.PI/2
    mesh.position.set(c.x,body.min.y-.0008,c.z)
    scene.add(mesh)
  }
  for(const foot of feet){
    if(foot.isEmpty())continue
    const c=foot.getCenter(new V()), s=foot.getSize(new V())
    shadow(c,Math.max(.19,s.x*2),Math.max(.33,s.z*1.8),.6)
  }
  shadow(body.getCenter(new V()),size.y*.78,size.y*.6,.24)
}

async function stage() {
  const actor=await load()
  const world=new T.Scene(), camera=new T.OrthographicCamera(-1,1,1,-1,.04,12)
  const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true})
  const key=new T.DirectionalLight(0xfff4eb,1.66)
  const fill=new T.HemisphereLight(0xfffcf7,0xf6edff,1.54)
  const rim=new T.DirectionalLight(0xffefd9,.78)
  world.add(actor.rig,key,fill,rim)
  ui.appendChild(renderer.domElement)
  const canvas=renderer.domElement
  const ctl=new OrbitControls(camera,canvas)
  ctl.minPolarAngle=.06
  ctl.maxPolarAngle=Math.PI*.82
  ctl.rotateSpeed=.68
  ctl.autoRotateSpeed=2.35
  const lenses=group('[data-lens]'), poses=group('button[data-mode]')
  const readings={}, clamp=T.MathUtils.clamp
  let lens='front', mode='Relax', aspect=1, span=1.96, pan=false, t0=0, hold=false
  let raf=0, last=0
  function draw(viewYaw) {
    const yaw=typeof viewYaw==='number'?viewYaw:ctl.getAzimuthalAngle()
    const azimuth=(Math.round(yaw/rad)+360)%360
    $('needle').setAttribute('transform','rotate('+(-azimuth)+' 27 27)')
    $('angle').textContent=azimuth+'°'
    key.position.set(Math.sin(yaw+.43)*5.4,3.8,Math.cos(yaw+.43)*5.4)
    rim.position.set(-Math.sin(yaw+.98)*4,1.4,-Math.cos(yaw+.98)*4)
    renderer.render(world,camera)
    state.zoom=camera.zoom.toFixed(3)
    state.angle=String(azimuth)
  }
  function tick(now) {
    raf=0
    const elapsed=(now-t0)*.001
    if(mode==='Wave'&&!hold)actor.sample(mode,Math.max(elapsed,0)%4)
    if(ctl.autoRotate)ctl.update(Math.min(.075,(now-last)*.001))
    last=now
    draw()
    schedule()
  }
  function schedule(){
    if(!raf&&(ctl.autoRotate||mode==='Wave'&&!hold))raf=requestAnimationFrame(tick)
  }
  function turn(enabled) {
    ctl.autoRotate=enabled
    pressed($('turn'),enabled)
    last=performance.now()
    if(enabled){setPan(false);selectLens('free');schedule()}
  }
  function setPan(v) {
    pan=v
    pressed($('pan'),v)
    ctl.mouseButtons.LEFT=v?T.MOUSE.PAN:T.MOUSE.ROTATE
    ctl.touches.ONE=v?T.TOUCH.PAN:T.TOUCH.ROTATE
    $('guide').textContent=v?'拖曳平移 ・ 滾輪縮放':'拖曳旋轉 ・ 滾輪縮放'
  }
  function selectLens(id){
    state.lens=lens=id
    lenses.forEach(b=>pressed(b,b.dataset.lens===id))
  }
  function fit(id,customYaw) {
    turn(false)
    setPan(false)
    selectLens(id)
    const m=readings[mode]
    const h=m.size.y
    let target=m.body.getCenter(new V()), yaw=id==='back'?180:0, pitch=4
    let height=h*1.085,width=Math.max(m.size.x*1.12,h*.52)
    if(mode==='Wave'){
      width=Math.max(width,h*.76)
      height*=1.08
    }
    if(id==='face'){
      target=actor.joint('head')
      target.y=m.body.max.y-.123*h
      height=h*.305
      width=h*.266
      pitch=1
    }else if(id==='left'||id==='right') {
      const wrist=actor.wrist(id), end=actor.joint(id+'MiddleDistal')
      target=wrist.clone().lerp(end,.51)
      const length=wrist.distanceTo(end)
      height=length*1.8
      width=length*1.93
      pitch=mode==='T'?77:mode==='Palms'?0:6
      yaw=(mode==='Relax'?(id==='left'?60:-60):0)
    }else if(id==='tool') {
      target=m.tool.isEmpty()?actor.joint('upperChest').add(new V(0,0,.1)):m.tool.getCenter(new V())
      height=h*.315
      width=h*.35
      pitch=4.4
      yaw=target.x<0?-18:18
    }
    if(customYaw!==undefined)yaw=customYaw
    // In portrait mode both controls sit outside the canvas. When docked
    // vertically reserve a margin so the T-pose fingers stay selectable.
    const sideMargin=['emotions','cameras'].reduce((gap,key)=>{
      const panel=$(key)
      if(panel.hidden||!panel.offsetWidth||getComputedStyle(panel).flexDirection!=='column')return gap
      const r=panel.getBoundingClientRect()
      return Math.max(gap,(key==='emotions'?r.right:innerWidth-r.left)+4)
    },0)
    const safeAspect=Math.max(.1,aspect-2*sideMargin/ui.clientHeight)
    const ratio=Math.max(height,width/safeAspect)
    const a=yaw*rad,b=pitch*rad
    ctl.target.copy(target)
    camera.position.copy(target).add(new V(Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b)).multiplyScalar(4.3))
    camera.zoom=clamp(span/ratio,ctl.minZoom,ctl.maxZoom)
    camera.updateProjectionMatrix()
    ctl.update()
    draw()
  }
  function resize(){
    const w=ui.clientWidth,h=ui.clientHeight
    if(!(w&&h))return
    renderer.setPixelRatio(Math.min(2,Math.max(1.35,devicePixelRatio)))
    renderer.setSize(w,h,false)
    aspect=w/h
    span=Math.max(1.96,.88/aspect)
    camera.top=span/2
    camera.bottom=-span/2
    camera.left=-aspect*span/2
    camera.right=aspect*span/2
    ctl.minZoom=.20
    ctl.maxZoom=24
    camera.updateProjectionMatrix()
    if(lens==='free')draw()
    else fit(lens)
  }
  function stance(id){
    mode=id
    hold=false
    actor.sample(id,0)
    readings[mode]??=bounds(actor)
    if(mode==='Relax'&&!state.height){
      state.height=readings[mode].size.y.toFixed(4)
      shadows(world,readings[mode])
    }
    state.span=readings[mode].size.x.toFixed(4)
    poses.forEach(b=>pressed(b,b.dataset.mode===mode))
    t0=performance.now()
    schedule()
  }
  function free(){turn(false);selectLens('free')}
  function zoom(scale) {
    free()
    camera.zoom=clamp(camera.zoom*scale,ctl.minZoom,ctl.maxZoom)
    camera.updateProjectionMatrix()
    draw()
  }
  $('minus').onclick=()=>zoom(1/1.25)
  $('plus').onclick=()=>zoom(1.25)
  $('pan').onclick=()=>{turn(false);setPan(!pan)}
  $('turn').onclick=()=>turn(!ctl.autoRotate)
  $('reset').onclick=canvas.ondblclick=()=>fit('front')
  $('hair').onclick=()=>{
    const enabled=$('hair').getAttribute('aria-pressed')!=='true'
    actor.setPhysics(enabled)
    pressed($('hair'),enabled)
    actor.sample(mode,Number(state.time))
    draw()
  }
  ctl.addEventListener('start',free)
  ctl.addEventListener('change',draw)
  lenses.forEach(b=>b.onclick=()=>{
    const id=b.dataset.lens
    if((id==='left'||id==='right')&&mode!=='Palms'&&mode!=='T')stance('Palms')
    fit(id)
  })
  poses.forEach(b=>b.onclick=()=>{
    const id=b.dataset.mode
    stance(id)
    const keep=(lens==='left'||lens==='right')&&(id==='T'||id==='Palms')
    fit(keep?lens:'front')
  })
  expressions(actor.vrm,draw)
  stance('Relax')
  resize()
  new ResizeObserver(resize).observe(ui)
  $('load').hidden=true
  state.ready='true'
  // Local reproducible screenshots read these world coordinates, never UI labels.
  window.guide={
    expression(){
      const mgr=actor.vrm.expressionManager
      return Object.fromEntries(channels.map(k=>[k,mgr?.getValue(k)]))
    },
    fix(t,yaw=0,id='front'){
      hold=true
      actor.sample(mode,t)
      fit(id,yaw)
    },
    frame(t,yaw,pitch,cx,cy,cz,size){
      hold=true
      actor.sample(mode,t)
      const target=new V(cx,cy,cz), a=yaw*rad, b=pitch*rad
      camera.position.copy(target).add(new V(Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b)).multiplyScalar(4.3))
      camera.zoom=span/size
      camera.lookAt(target)
      camera.updateProjectionMatrix()
      draw(a)
    },
    read(){
      const joints={}
      for(const name of ['head','hips','leftHand','rightHand','leftLowerArm','rightLowerArm','leftUpperArm','rightUpperArm','leftIndexDistal','rightIndexDistal','leftLittleDistal','rightLittleDistal','rightThumbProximal','rightIndexProximal','rightMiddleProximal','rightLittleProximal','upperChest','leftMiddleDistal','rightMiddleDistal','leftThumbDistal','rightThumbDistal','leftFoot','rightFoot']){
        joints[name]=actor.joint(name).toArray()
      }
      const box=bounds(actor)
      return {joints,min:box.body.min.toArray(),max:box.body.max.toArray(),name:actor.vrm.meta.name}
    },
    trace(){
      if(mode!=='Wave')throw Error('Select the thumbs-up pose before inspection')
      hold=true
      const rig=actor.rig, meshes=[]
      rig.traverse(m=>{if(m.isSkinnedMesh)meshes.push(m)})
      const sk=meshes[0].skeleton
      if(!meshes.every(m=>m.skeleton===sk))throw Error('Unexpected skin layout')
      const springs=[...actor.vrm.springBoneManager?.joints||[]]
      const tips=springs.filter(j=>j.child&&!springs.some(k=>k.bone===j.child)).map(j=>j.child)
      const head=actor.vrm.humanoid.getRawBoneNode('head')
      const chest=actor.vrm.humanoid.getRawBoneNode('upperChest')
      const p=new V(), feet=[], initial=[], rest=[], maxTravel=[], maxDeg=[], worlds=[]
      const startLocal=[], relativeChest=[], fixedDelta=[]
      const peak=(list,k,name,frame,mm)=>{
        if(!Number.isFinite(mm))throw Error('Invalid tip measurement')
        if(frame===0||mm>list[k].mm)list[k]={name,frame,mm}
      }
      const report={samples:241, fps:60, minSoleY:Infinity, maxSoleDrift:0, soleVertices:0}
      const prev=$('hair').getAttribute('aria-pressed')==='true'
      actor.setPhysics(true)
      actor.sample('Wave',0)
      for(const m of meshes){
        for(let i=0;i<m.geometry.attributes.position.count;i++){
          m.getVertexPosition(i,p).applyMatrix4(m.matrixWorld)
          if(p.y<readings.Relax.body.min.y+.018)feet.push([m,i,p.clone()])
        }
      }
      report.soleVertices=feet.length
      for(let i=0;i<report.samples;i++){
        // Evaluate at the same time with neutral spring rotations. World
        // distance then isolates visible tip motion from chest/head motion.
        actor.setPhysics(false)
        actor.sample('Wave',i/60)
        const fixed=tips.map(tip=>tip.getWorldPosition(new V()))
        actor.setPhysics(true)
        actor.sample('Wave',i/60)
        sk.update()
        // The uploaded bone texture may contain padding to a square.
        worlds.push(...sk.boneMatrices.subarray(0,16*sk.bones.length))
        for(const [m,j,base] of feet) {
          m.getVertexPosition(j,p).applyMatrix4(m.matrixWorld)
          report.maxSoleDrift=Math.max(report.maxSoleDrift,p.distanceTo(base))
          report.minSoleY=Math.min(report.minSoleY,p.y)
        }
        tips.forEach((tip,k)=>{
          const world=tip.getWorldPosition(p)
          const local=head.worldToLocal(world.clone())
          const upper=chest.worldToLocal(world.clone())
          initial[k]??=local.clone()
          startLocal[k]??=upper.clone()
          peak(maxTravel,k,tip.name,i,local.distanceTo(initial[k])*1000)
          peak(relativeChest,k,tip.name,i,upper.distanceTo(startLocal[k])*1000)
          peak(fixedDelta,k,tip.name,i,world.distanceTo(fixed[k])*1000)
        })
        springs.forEach((s,k)=>{
          rest[k]??=s.bone.quaternion.clone()
          const deg=s.bone.quaternion.angleTo(rest[k])/rad
          if(i===0||deg>maxDeg[k].deg)maxDeg[k]={name:s.bone.name,frame:i,deg}
        })
      }
      actor.setPhysics(prev)
      report.tipTravel=maxTravel
      report.tipRelativeUpperChest=relativeChest
      report.tipVsFixed=fixedDelta
      report.localRotation=maxDeg
      report.joints=sk.bones.map(o=>o.name)
      const packed=new Uint8Array(Float32Array.from(worlds).buffer)
      let str=''
      for(let i=0;i<packed.length;i+=32768)str+=String.fromCharCode(...packed.subarray(i,i+32768))
      return {report,skin:btoa(str)}
    },
  }
}
stage().catch(err=>{
  console.error(err)
  $('load').className='error'
  $('load').textContent='角色載入失敗，請確認檔案完整並啟用 WebGL 2。'
})
