// Capture the workshop's two comic VRMs in offline Chrome, using fixed physics ticks.
import { chromium } from '../../skills/vrm-animation-director/scripts/node_modules/playwright/index.mjs'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { parseArgs } from 'node:util'
import { execFileSync } from 'node:child_process'
import assert from 'node:assert/strict'
import { HZ, DURATION } from './q_spring_action.mjs'

const root = fileURLToPath(new URL('../../',import.meta.url))
const deps = 'skills/vrm-animation-director/scripts/node_modules/'
const {values:opt} = parseArgs({options:{
  dir:{type:'string',default:'models'}, sample:{type:'boolean'}, rear:{type:'boolean'},
}})
const output = path.join(root,'output/q-springs',opt.rear?'rear':'front')
fs.mkdirSync(output,{recursive:true})
const origin='http://comic.local/'
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--use-angle=d3d11','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
try {
  const page=await browser.newPage({offline:true,viewport:{width:1600,height:900}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
  const imports={'three':'/'+deps+'three/build/three.module.js','three/addons/':'/'+deps+'three/examples/jsm/','@pixiv/three-vrm':'/'+deps+'@pixiv/three-vrm/lib/three-vrm.module.js'}
  await page.route('**/*',async route=>{
    const url=route.request().url()
    if(url===origin)return route.fulfill({contentType:'text/html',body:'<!doctype html><meta charset=utf-8><link rel="icon" href="data:,"><script type="importmap">'+JSON.stringify({imports})+'</script><body></body>'})
    if(!url.startsWith(origin))return route.abort()
    let f=url.slice(origin.length)
    if(/^models\/(mswei|abao)\.vrm$/.test(f))f=path.join(opt.dir,path.basename(f))
    const file=path.resolve(root,f)
    if(!file.startsWith(root)||!fs.existsSync(file))return route.abort()
    return route.fulfill({path:file,contentType:f.endsWith('.vrm')?'model/gltf-binary':'text/javascript'})
  })
  await page.goto(origin)
  await page.evaluate(async rear=>{
    const T=await import('three')
    const {loadComicModel,setHayamaRest}=await import('/js/HayamaModel.js')
    const {CAST}=await import('/js/ComicCharacterRecipe.js')
    const {drive,HZ,DURATION}=await import('/scripts/hayama/q_spring_action.mjs')
    const canvas=document.createElement('canvas')
    canvas.width=1600;canvas.height=900
    const g=canvas.getContext('2d',{alpha:false})
    const gl=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
    gl.setSize(800,740,false)
    const cam=new T.OrthographicCamera(-.4,.4,.37,-.37,.01,12)
    const V=()=>new T.Vector3(), red='#993854', blue='#285679'
    const people=[]
    for(const [id,bone,anchor,label,color] of [['abao','HairTasselTip','chest','阿寶   /   側辮',blue],['mswei','HairBobRightTip','head','魏小姐   /   右側鮑伯',red]]){
      const profile=CAST.find(e=>e.id===id)
      const vrm=await loadComicModel(profile)
      setHayamaRest(vrm)
      const scene=new T.Scene(),key=new T.DirectionalLight(0xfff3e8,1.65),rim=new T.DirectionalLight(0xffe3bb,1.25)
      key.position.set(-3,5,5);rim.position.set(3,4,-4)
      scene.add(key,rim,new T.HemisphereLight(0xfffbf7,0xe1c6b9,1.77),vrm.scene)
      scene.rotation.y=rear?Math.PI:0
      vrm.update(0);scene.updateMatrixWorld(true)
      const tail=vrm.scene.getObjectByName(bone)
      const frame=vrm.humanoid.getRawBoneNode(anchor)
      const rest=frame.worldToLocal(tail.getWorldPosition(V()))
      people.push({scene,vrm,frame,tail,rest,label,color})
    }
    function text(str,x,y,size,color='#24303b',weight=700,align='left'){
      g.font=weight+' '+size+'px "Microsoft JhengHei", Arial, sans-serif'
      g.fillStyle=color;g.textAlign=align;g.fillText(str,x,y)
    }
    function stroke(points,color,width){
      g.beginPath()
      for(const [x,y] of points)g.lineTo(x,y)
      g.strokeStyle=color;g.lineWidth=width;g.stroke()
    }
    window.draw=(shot,tick,save)=>{
      const t=tick/HZ
      if(save){
        g.fillStyle='#fcf9f3';g.fillRect(0,0,1600,900)
        text('0'+(shot+1)+'   /   03',42,53,24,'#a74e34')
        text(['轉頭  ±60°','跳躍落地','快速甩頭'][shot],201,54,31)
        text(rear?'背面   /   髮尾偏移量':'髮尾偏移量   /   60 Hz',1554,52,22,'#546273',600,'right')
        stroke([[40,79],[1560,79]],'#d1ceca',1)
      }
      for(const [i,p] of people.entries()){
        const {scene,vrm,frame,tail,rest,color,label}=p
        const pose=drive(vrm,shot,t)
        const b=name=>vrm.humanoid.getNormalizedBoneNode(name)
        // Limb poses only. The three physical drivers match the numerical test.
        const lift=shot===1?Math.max(0,pose.y/.42):0
        for(const [side,sign] of [['left',1],['right',-1]]){
          b(side+'UpperArm').rotation.z=-sign*(1.28-.68*lift)
          // In the anticipation and landing, shorten the legs by the root
          // displacement while keeping the planted ankle in place.
          const leg = b(side+'LowerLeg').position.length()
          const shin = b(side+'Foot').position.length()
          const height = leg+shin+Math.min(0,pose.y)
          const pitch = (a,b) => Math.acos(Math.min(1,(a*a+height*height-b*b)/(2*a*height)))
          const thigh = pitch(leg,shin), knee = pitch(shin,leg)
          b(side+'UpperLeg').rotation.x=-thigh-.48*lift
          b(side+'LowerLeg').rotation.x=thigh+knee+.97*lift
          b(side+'Foot').rotation.x=-knee+.17*lift
        }
        vrm.expressionManager.setValue('blink',Math.max(0,1-Math.abs(t-2.72)/.087))
        if(!tick){
          p.path=[]
          vrm.update(0);scene.updateMatrixWorld(true);vrm.springBoneManager.reset()
        }else vrm.update(1/HZ)
        scene.updateMatrixWorld(true)
        const mm=1000*frame.worldToLocal(tail.getWorldPosition(V())).distanceTo(rest)
        p.path.push(mm)
        if(!save)continue
        const jump=shot===1, x=i*800, span=jump?1.66:.79
        cam.zoom=.74/span
        cam.position.set(0,jump?.738:.705,3);cam.updateProjectionMatrix()
        gl.render(scene,cam)
        const light=g.createRadialGradient(x+400,420,15,x+400,420,525)
        light.addColorStop(0,i?'#fbe0d0':'#e0e6f0');light.addColorStop(1,'#fcf9f3')
        g.fillStyle=light;g.fillRect(x,82,800,708)
        if(jump){
          g.fillStyle='rgba(45,39,40,'+(.185-.10*lift)+')'
          g.beginPath();g.ellipse(x+400,435+.738*cam.zoom*1000,104-31*lift,13-3*lift,0,0,2*Math.PI);g.fill()
        }
        g.drawImage(gl.domElement,0,16,800,708,x,82,800,708)
        text(label,x+41,841,23,color)
        text(mm.toFixed(1)+' mm',x+757,841,24,color,700,'right')
        stroke([[x+250,856],[x+588,856]],'#dedbd7',2)
        const path=p.path.map((v,j)=>[x+250+338*j/(DURATION*HZ),856-Math.min(54,v*(i?.51:1.27))])
        stroke(path,color,3)
        g.fillStyle=color;g.beginPath();g.arc(...path.at(-1),4,0,2*Math.PI);g.fill()
      }
      if(!save)return
      stroke([[800,100],[800,766]],'#dfdbd6',1)
      return canvas.toDataURL('image/jpeg',.973).split(',')[1]
    }
  },!!opt.rear)
  let index=0
  for(let shot=0;shot<3;shot++){
    for(let tick=0;tick<DURATION*HZ;tick++){
      const save=opt.sample?[0,52,68,88,103,121,133].includes(tick):tick%2===0
      const jpg=await page.evaluate(([shot,tick,save])=>window.draw(shot,tick,save),[shot,tick,save])
      assert.deepEqual(errors,[])
      if(!save)continue
      const name=opt.sample?shot+'-'+tick:String(index++).padStart(4,'0')
      fs.writeFileSync(path.join(output,name+'.jpg'),Buffer.from(jpg,'base64'))
    }
    console.log('Shot',shot+1,'complete')
  }
  if(!opt.sample){
    assert.equal(index,324)
    execFileSync('ffmpeg',['-v','error','-y','-framerate','30','-i',path.join(output,'%04d.jpg'),'-frames:v',String(index),
      '-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
      '-c:v','libx264','-crf','15','-preset','fast','-movflags','+faststart',path.join(output,'Q-Springs.mp4')])
  }
}finally{await browser.close()}
