// Offline fixed-step animation player. Select a short with --film.
import {chromium} from '../../skills/vrm-animation-director/scripts/node_modules/playwright/index.mjs'
import path from 'node:path'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {parseArgs} from 'node:util'
const root=fileURLToPath(new URL('../../',import.meta.url))
const {values:opt}=parseArgs({options:{
  film:{type:'string',default:'bed'},width:{type:'string',default:'1920'},at:{type:'string'},start:{type:'string',default:'0'},end:{type:'string'},
  debug:{type:'boolean'},resume:{type:'boolean'}
}})
const show=opt.film
const duration={bed:25,rage:30,hotpot:40,retouch:30,sign:30}
assert(Object.hasOwn(duration,show))
const w=Number(opt.width), h=w*9/16, origin='http://midnight.local/'
const out=path.join(root,'output/q-comedy',show,opt.at?'check':'frames')
fs.mkdirSync(out,{recursive:true})
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--use-angle=d3d11','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-background-timer-throttling']})
try{
  const page=await browser.newPage({offline:true,viewport:{width:w,height:h}})
  const errors=[]
  page.on('console',m=>{if(['log','error'].includes(m.type())||opt.debug)console.log(m.text().slice(0,500));if(m.type()==='error')errors.push(m.text())})
  page.on('pageerror',e=>{console.log(e.message,e.stack);errors.push(e.message)})
  const dep='/skills/vrm-animation-director/scripts/node_modules/'
  const imports={'three':dep+'three/build/three.module.js','three/addons/':dep+'three/examples/jsm/','@pixiv/three-vrm':dep+'@pixiv/three-vrm/lib/three-vrm.module.js'}
  await page.route('**/*',route=>{
    const u=route.request().url()
    if(u===origin)return route.fulfill({contentType:'text/html',body:'<!doctype html><meta charset=utf-8><link rel="icon" href="data:,"><script type="importmap">'+JSON.stringify({imports})+'</script><body></body>'})
    if(!u.startsWith(origin))return route.abort()
    const file=path.resolve(root,u.slice(origin.length))
    if(!file.startsWith(path.resolve(root)+path.sep)||!fs.existsSync(file))return route.abort()
    return route.fulfill({path:file,contentType:file.endsWith('.vrm')?'model/gltf-binary':'text/javascript'})
  })
  await page.goto(origin)
  await page.evaluate(async ([w,h,show])=>{
    if(['hotpot','retouch','sign'].includes(show)){
      const {drawCard}=await import('/scripts/q-comedy/series-card.mjs')
      window.episodeCard=(c,t)=>drawCard(c,t,show)
    }
    const {setup}=await import('/scripts/q-comedy/'+show+'.mjs')
    window.take=await setup(w,h)
  },[w,h,show])
  const start=+opt.start,end=+(opt.end??duration[show]*24)
  const todo=opt.at?opt.at.split(',').map(x=>Math.round(+x*24)):Array.from({length:end-start},(_,i)=>start+i)
  const begin=Date.now()
  for(const i of todo){
    const file=path.join(out,String(i).padStart(4,'0')+'.jpg')
    if(opt.resume&&fs.existsSync(file))continue
    const data=await page.evaluate(i=>window.take(i),i)
    if(errors.length)throw new Error(errors.join('\n').slice(0,1000))
    fs.writeFileSync(file,Buffer.from(data,'base64'))
    if(i%48===0||opt.at)console.log('Frame',i,'t =',+(i/24).toFixed(3),'elapsed',((Date.now()-begin)/1000).toFixed(1))
  }
}finally{await browser.close()}
