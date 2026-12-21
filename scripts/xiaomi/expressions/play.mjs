import {setup} from '../pawstep/dance.mjs'
import {Vector3} from 'three'

function asFile(encoded,mime) {
  const raw=atob(encoded)
  const data=new Uint8Array(raw.length)
  for(let i=0;i<raw.length;i++)data[i]=raw.charCodeAt(i)
  return URL.createObjectURL(new Blob([data],{type:mime}))
}

// Eye closures last 6–9 frames on the music clock. Scrubbing, pausing and
// changing speed all use the very same sample, including after a replay.
const blinks=[[76,84],[202,209],[313,322],[448,455],[577,584],[689,698],[794,801],[907,913]]
function blinking(t){
  const frame=Math.round(t*60)
  return blinks.some(([start,end])=>frame>=start&&frame<end)
}

function expressions(vrm,redraw){
  const manager=vrm.expressionManager
  const state=document.body.dataset
  const channels=['relaxed','blink','blinkLeft','blinkRight']
  const bound=id=>!!manager?.getExpression(id)?.binds?.length
  const surprise=bound('surprised')
  if(surprise)channels.push('surprised')
  document.querySelector('button[data-mouth=surprised]').hidden=!surprise&&!__LAYOUT_ONLY__
  const ready=channels.every(bound)
  if(!ready&&!__LAYOUT_ONLY__)throw Error('Missing expressions')
  state.emotes=String(ready)
  state.surprise=String(surprise)
  function bind(key,initial) {
    const buttons=Array.from(document.querySelectorAll('button[data-'+key+']'))
    state[key+'Mode']=initial
    for(const button of buttons)button.onclick=()=>{
      state[key+'Mode']=button.dataset[key]
      for(const item of buttons)item.setAttribute('aria-pressed',String(state[key+'Mode']===item.dataset[key]))
      redraw()
    }
  }
  bind('eyes','auto')
  bind('mouth','laugh')
  let previous=''
  return t=>{
    const eyes=state.eyesMode==='auto' ? (blinking(t)?'closed':'open') : state.eyesMode
    const key=eyes+'_'+state.mouthMode
    if(key===previous)return
    state.lids=eyes
    previous=key
    if(!ready)return
    const weights={relaxed:state.mouthMode==='smile',surprised:state.mouthMode==='surprised',
                   blink:eyes==='closed',blinkLeft:eyes==='left',blinkRight:eyes==='right'}
    for(const id of channels)manager.setValue(id,Number(weights[id]))
    manager.update()
    // MToon samples transforms on both the base colour and shade maps.
    // A paused expression change must not advance the spring simulation.
    for(const material of vrm.materials||[])material.update?.(0)
  }
}

// Follow the head without rolling the horizon. Reuse the original renderer,
// studio lighting and single render call with a closer camera on demand.
function portrait(draw,isClose){
  const {head}=draw.show
  const target=new Vector3(), direction=new Vector3()
  draw.scene.onBeforeRender=(_renderer,_scene,camera)=>{
    if(!isClose())return
    target.set(0,.085,.042).applyMatrix4(head.matrixWorld)
    direction.set(0,0,1).transformDirection(head.matrixWorld)
    direction.y=.03
    direction.normalize()
    camera.position.copy(target).addScaledVector(direction,3.4)
    camera.lookAt(target)
    camera.near=2.3
    camera.fov=2*Math.atan(.595/6.8)*180/Math.PI
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld(true)
  }
}

const $=id=>document.getElementById(id)
const path=d=>'<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="'+d+'"/></svg>'
const play=$('play'),mute=$('sound'),seek=$('seek'),audio=new Audio()
const physics=$('physics'),view=$('view'),modes=[...document.querySelectorAll('[data-mode]')]
const labels=()=>{
  const paused=audio.paused||audio.ended
  play.innerHTML=path(paused?'M6 3L21 12 6 21Z':'M5 4H10V20H5ZM14 4H19V20H14Z')
  play.setAttribute('aria-label',paused?'播放':'暫停')
  mute.innerHTML=path('M3 9H7L13 4V20L7 15H3Z'+(audio.muted?'M15 10L16 9L18 11L20 9L21 10L19 12L21 14L20 15L18 13L16 15L15 14L17 12Z':'M15 8Q19 12 15 16L16.5 17.5Q22 12 16.5 6.5ZM18 5Q25 12 18 19L19.4 20.4Q28 12 19.4 3.6Z'))
  mute.setAttribute('aria-label',audio.muted?'開啟聲音':'靜音')
}
labels()
async function boot(){
  const model=[window.tape.avatar,window.tape.pose].map(b=>asFile(b,'model/gltf-binary'))
  audio.preload='auto'
  audio.src=asFile(window.tape.audio,'audio/wav')
  const dpr=Math.min(window.devicePixelRatio,2)
  const w=Math.min(960,Math.max(640,Math.round(view.clientWidth*dpr/8)*8))
  const draw=await setup(w,5*w/4,...model)
  model.forEach(u=>URL.revokeObjectURL(u))
  delete window.tape
  const canvas=draw.renderer.domElement
  canvas.setAttribute('aria-label','小咪跳舞，左右拖曳可旋轉視角')
  view.append(canvas)
  let mode='cut',active=true,raf=0
  portrait(draw,()=>mode==='face')
  const updateExpression=expressions(draw.show.actor.vrm,()=>paint())
  const paint=()=>{
    const t=audio.currentTime
    updateExpression(t)
    draw(t,mode,active)
    seek.value=t
    $('time').textContent=t.toFixed(1)+' / 16'
  }
  function tick(){
    cancelAnimationFrame(raf)
    paint()
    if(!audio.ended&&!audio.paused)raf=requestAnimationFrame(tick)
  }
  function setMode(value){
    mode=value
    modes.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)))
    paint()
  }
  async function toggle(){
    if(!audio.paused){audio.pause();return}
    if(audio.ended||audio.currentTime>15.99)audio.currentTime=0
    await audio.play()
  }
  for(const event of ['play','pause','ended'])audio.addEventListener(event,()=>{labels();tick()})
  seek.oninput=()=>{audio.currentTime=Number(seek.value);paint()}
  $('rate').onchange=e=>{audio.playbackRate=Number(e.target.value)}
  mute.onclick=()=>{audio.muted=!audio.muted;labels()}
  play.onclick=toggle
  physics.onclick=()=>{active=!active;physics.setAttribute('aria-pressed',String(active));paint()}
  modes.forEach(b=>b.onclick=()=>setMode(b.dataset.mode))
  let drag
  canvas.onpointerdown=e=>{
    if(!e.isPrimary)return
    drag={x:e.clientX,y:e.clientY,angle:typeof mode==='number'?mode:mode==='back'?180:mode==='side'?82:0}
    canvas.setPointerCapture(e.pointerId)
  }
  canvas.onpointermove=e=>{
    if(drag&&Math.abs(e.clientX-drag.x)>3)setMode(drag.angle-270*(e.clientX-drag.x)/canvas.clientWidth)
  }
  canvas.onpointerup=e=>{
    if(drag&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<4)toggle()
    drag=null
  }
  canvas.onpointercancel=()=>{drag=null}
  window.addEventListener('keydown',e=>{
    if(e.code==='Space'&&e.target===document.body){e.preventDefault();toggle()}
  })
  // Read-only snapshot of the runtime channels for offline acceptance tests.
  window.pawstep=Object.freeze({read(){
    const manager=draw.show.actor.vrm.expressionManager
    const names=['blink','blinkLeft','blinkRight','relaxed','surprised']
    return {time:audio.currentTime,playing:!audio.paused&&!audio.ended,
            weights:Object.fromEntries(names.map(k=>[k,manager?.getValue(k)??null])),
            maps:Object.fromEntries(names.map(k=>[k,manager?.getExpression(k)?.binds?.map(b=>{
              const m=b.material
              return {name:m?.name,id:m?.id,offset:m?.map?.offset.x,shade:m?.shadeMultiplyTexture?.offset.x}
            })||[]])),
            joints:draw.show.actor.vrm.springBoneManager.joints.size,
            hairPeakMm:draw.show.summary.peakMm}
  }})
  tick()
  $('loading').hidden=true;play.disabled=false
  document.body.dataset.ready='true'
}
boot().catch(e=>{$('loading').textContent='無法載入，請使用支援 WebGL 2 的瀏覽器。';console.error(e)})
