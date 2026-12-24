// Orthographic character sheets and portraits. Only local geometry is loaded.
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const root = path.resolve(__dirname,'../..')
const out = path.join(root,'output/life-wuri/cast')
const deps = path.join(root,'skills/vrm-animation-director/scripts/node_modules')
const {chromium} = require(path.join(deps,'playwright'))
const origin = 'http://wardrobe.invalid'
const people = JSON.parse(fs.readFileSync(path.join(out,'people.js'),'utf8').split('=')[1].split(';')[0])
const dense = process.argv.includes('--shape')
const mode = process.argv.includes('--all') ? [0,1,2,3] : [null]
const thumbs = path.join(out,'thumbs')
fs.mkdirSync(thumbs,{recursive:true})

async function main(){
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
 try {
  const page=await browser.newPage({serviceWorkers:'block'})
  await page.route('**/*',route=>{
   const url=new URL(route.request().url())
   if(url.origin!==origin) return route.abort()
   if(url.pathname==='/') return route.fulfill({contentType:'text/html',body:
    '<!doctype html><link rel="icon" href="data:,"><script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script>'})
   if(/^\/vrm\/\d\d-[0-3]\.vrm$/.test(url.pathname))
    return route.fulfill({path:path.join(out,url.pathname),contentType:'model/gltf-binary'})
   if(/^\/(build|examples)\/[\w/.]+\.js$/.test(url.pathname))
    return route.fulfill({path:path.join(deps,'three',url.pathname),contentType:'text/javascript'})
   return route.abort()
  })
  await page.goto(origin)
  await page.evaluate(async()=>{
   const T=await import('three')
   const {GLTFLoader}=await import('/examples/jsm/loaders/GLTFLoader.js')
   const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true})
   const loader=new GLTFLoader()
   window.pose=async (file,views)=>{
    const {scene:actor}=await loader.loadAsync('/vrm/'+file+'.vrm')
    actor.updateMatrixWorld(true)
    actor.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.update()})
    const bbox=new T.Box3().setFromObject(actor,true)
    const mid=bbox.getCenter(new T.Vector3()),span=Math.max(...bbox.getSize(new T.Vector3()).toArray())/.89
    const scene=new T.Scene()
    const rig=new T.Group()
    rig.position.copy(mid)
    scene.add(actor,rig)
    rig.add(new T.HemisphereLight(0xfff9f1,0xe4d9e0,1.44))
    function light(color,power,x,y,z){
     const lamp = new T.DirectionalLight(color,power)
     lamp.position.set(x,y,z)
     rig.add(lamp,lamp.target)
    }
    light(0xfff3e7,1.91,-2.5,3.3,4.3)
    light(0xd5e9ff,.68,3,.9,2.3)
    light(0xfff4df,1.4,2.5,3.4,-3.7)
    const result={}
    for(const view of views){
     const head=view==='portrait', mini=view==='thumb'
     const size=head?320:mini?440:2304
     const angle=({portrait:.13,front:0,thumb:0,side:Math.PI/2,back:Math.PI})[view]
     const h=bbox.max.y
     const center=head?new T.Vector3(0,h*.889,0):mid
     const w=(head?h*.25:span)/2
     const cam=new T.OrthographicCamera(-w,w,w,-w,.1,9)
     cam.position.set(Math.sin(angle)*4,0,Math.cos(angle)*4).add(center)
     cam.lookAt(center)
     rig.rotation.y=angle
     renderer.setClearColor(head?0xf1e9db:0,head?1:0)
     renderer.setSize(size,size,false)
     renderer.render(scene,cam)
     if(!renderer.info.render.triangles || renderer.getContext().isContextLost())throw Error(file)
     result[view]=renderer.domElement.toDataURL(head?'image/jpeg':'image/png',.94).split(',')[1]
    }
    actor.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose();o.skeleton?.dispose()}})
    return result
   }
  })
  for(const person of people){
   const id=String(person.id).padStart(2,'0')
   const dir=path.join(out,'shape',id)
   if(dense) fs.mkdirSync(dir,{recursive:true})
   for(const look of mode){
    const key=id+'-'+(look??person.look)
    const names=dense?['front','side','back']:look===null?['portrait','thumb']:['thumb']
    const data=await page.evaluate(([file,shots])=>window.pose(file,shots),[key,names])
    for(const [view,encoded] of Object.entries(data)){
     const dest=view==='portrait'?path.join(out,'portraits',id+'.jpg'):
      view==='thumb'?path.join(thumbs,key+'.png'):path.join(dir,view+'.png')
     fs.writeFileSync(dest,Buffer.from(encoded,'base64'))
    }
   }
   console.log(id,person.name)
  }
 } finally {await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
