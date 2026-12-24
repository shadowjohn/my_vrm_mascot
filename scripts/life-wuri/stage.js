import * as T from 'three'
import {GLTFLoader} from 'GLTFLoader'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'

const $=id=>document.getElementById(id)
const views={front:0,threequarter:35,side:90,back:180,face:0}
const controls=[...document.querySelectorAll('[data-view]')]
const canvas=$('studio')
const rad=Math.PI/180

function shadow(size,x,z,opacity){
  const source=document.createElement('canvas')
  source.width=source.height=128
  const ctx=source.getContext('2d')
  const shade=ctx.createRadialGradient(64,64,0,64,64,64)
  shade.addColorStop(0,'#443220')
  shade.addColorStop(.33,'#554322a0')
  shade.addColorStop(1,'#60533800')
  ctx.fillStyle=shade
  ctx.fillRect(0,0,128,128)
  const tex=new T.CanvasTexture(source)
  tex.colorSpace=T.SRGBColorSpace
  const plane=new T.Mesh(new T.PlaneGeometry(size,size*.19),new T.MeshBasicMaterial({
    map:tex,opacity,transparent:true,depthWrite:false
  }))
  plane.position.set(x,0,z)
  return plane
}

async function start(){
  const bytes=Uint8Array.from(atob($('model').textContent.trim()),c=>c.charCodeAt(0))
  $('model').remove()
  const file=await new GLTFLoader().register(p=>new VRMLoaderPlugin(p)).parseAsync(bytes.buffer,'')
  const vrm=file.userData.vrm
  if(vrm?.meta?.metaVersion!=='1')throw Error('Expected VRM 1.0')
  // Keep the authored palm orientation. Only the parent turntable rotates.
  const rig=vrm.scene
  rig.traverse(o=>{if(o.isMesh)o.frustumCulled=false})
  const pivot=new T.Group(),scene=new T.Scene()
  pivot.add(rig)
  scene.add(pivot)
  rig.updateMatrixWorld(true)
  const box=new T.Box3().setFromObject(rig,true)
  const height=box.max.y-box.min.y
  if(!Number.isFinite(height)||height<.01)throw Error('Invalid actor bounds')
  const centre=box.getCenter(new T.Vector3())
  const feet=['left','right'].map(side=>{
    const ankle=vrm.humanoid.getRawBoneNode(side+'Foot').getWorldPosition(new T.Vector3())
    const spot=shadow(height*.16,0,0,.35)
    scene.add(spot)
    return {ankle,spot}
  })
  const haze=shadow(height*.61,0,0,.14)
  haze.position.y=box.min.y
  scene.add(haze)
  const key=new T.DirectionalLight(0xfff6eb,1.75)
  key.position.set(-3.6,5.5,5)
  const edge=new T.DirectionalLight(0xfff5d8,1.55)
  edge.position.set(4,3,-4)
  scene.add(key,edge,new T.HemisphereLight(0xfffcf8,0xffe9da,1.82))
  const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:true})
  const camera=new T.OrthographicCamera(-1,1,1,-1,.01,50)
  let angle=0,view='front',focus=false
  const size=box.getSize(new T.Vector3())
  function paint(){
    const W=canvas.clientWidth,H=canvas.clientHeight
    const portrait=W<620
    const top=portrait?document.querySelector('header').getBoundingClientRect().bottom+12:14
    const bottom=document.querySelector('footer').getBoundingClientRect().top-14
    const usable=Math.max(120,bottom-top)
    // Preserve a fixed scale for all full-body angles and a generous margin beyond fingertips.
    const scale=focus ? Math.min(usable/(height*.335),(W*.93)/(height*.235))
      : Math.min(usable/(height*1.045),(W*.935)/Math.hypot(size.x,size.z))
    const targetY=focus?box.max.y-height*.155:centre.y
    const cy=targetY+((top+bottom)*.5-H*.5)/scale
    camera.position.set(0,cy,6)
    camera.left=-W/(2*scale)
    camera.right=-camera.left
    camera.top=H/(2*scale)
    camera.bottom=-camera.top
    camera.updateProjectionMatrix()
    // -Y rotation shows the actor's left profile, nose pointing to screen left.
    pivot.rotation.y=-angle*rad
    pivot.updateMatrixWorld(true)
    for(const {ankle,spot} of feet){
      const v=ankle.clone()
      v.z+=.04*height
      v.applyMatrix4(pivot.matrixWorld)
      spot.position.set(v.x,box.min.y,v.z-.02)
    }
    renderer.render(scene,camera)
    $('angle').textContent=((Math.round(angle)%360+360)%360)+'°'
    controls.forEach(b=>b.setAttribute('aria-pressed',String(view===b.dataset.view)))
    document.body.dataset.view=view
    document.body.dataset.ready='true'
  }
  function resize(){
    renderer.setPixelRatio(Math.min(devicePixelRatio||1,2.5))
    renderer.setSize(canvas.clientWidth,canvas.clientHeight,false)
    paint()
  }
  function set(v){
    if(!Object.hasOwn(views,v))v='front'
    view=v
    angle=views[v]
    focus=v==='face'
    paint()
  }
  function turn(d){
    angle+=d
    view=focus?'face':'custom'
    paint()
  }
  controls.forEach(b=>b.onclick=()=>set(b.dataset.view))
  $('restore').onclick=()=>set('front')
  window.addEventListener('hashchange',()=>set(location.hash.slice(1)))
  window.addEventListener('resize',resize)
  canvas.onkeydown=e=>{
    if(e.key==='Home'){set('front');e.preventDefault()}
    if(['ArrowLeft','ArrowRight'].includes(e.key)){
      turn((e.key==='ArrowLeft'?-1:1)*(e.shiftKey?1:10))
      e.preventDefault()
    }
  }
  let anchor=null
  canvas.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return
    canvas.setPointerCapture(e.pointerId)
    anchor=e.clientX
  }
  canvas.onpointermove=e=>{
    if(anchor===null||!canvas.hasPointerCapture(e.pointerId))return
    turn((anchor-e.clientX)*240/Math.min(innerWidth,850))
    anchor=e.clientX
  }
  canvas.onlostpointercapture=()=>{anchor=null}
  $('status').hidden=true
  resize()
  set(location.hash.slice(1))
}
start().catch(e=>{
  document.body.dataset.ready='error'
  $('status').textContent='無法顯示角色，請以支援 WebGL 2 的瀏覽器重新開啟。'
  console.error(e)
})
