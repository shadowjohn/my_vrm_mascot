// Fixed-step capture. Keep all generated files outside the source tree.
const fs = require('node:fs')
const path = require('node:path')
const { createHash } = require('node:crypto')
const { parseArgs } = require('node:util')
const assert = require('node:assert/strict')
const root = path.resolve(__dirname, '../../..')
const workspace = path.join(root, 'output/rebuild-wei-rematch')
const skills = path.join(root, 'skills')
const deps = path.join(skills, 'vrm-animation-director/scripts/node_modules')
const { chromium } = require(path.join(deps, 'playwright'))
const { buildSync } = require(path.join(root, 'output/tall-tools/node_modules/esbuild'))
const { values: opts } = parseArgs({ options: Object.fromEntries(
  'scene mode times width height out fps duration start end quality'.split(' ').map(s => [s, { type:'string' }])
)})
const sha = b => createHash('sha256').update(b).digest('hex')
const local = (s, dir = workspace) => {
  const p = path.resolve(dir,s)
  assert(p.startsWith(dir+path.sep), 'Expected a path under '+dir)
  return p
}
const write = (p, obj) => fs.writeFileSync(p,JSON.stringify(obj,null,2)+'\n')
const width = Number(opts.width ?? 1920), height = Number(opts.height ?? 1080)
const fps = Number(opts.fps ?? 30), duration = Number(opts.duration ?? 60)
const start = Number(opts.start ?? 0), end = Number(opts.end ?? duration*fps)
const quality = Number(opts.quality ?? .96), mode = opts.mode || 'main'
const scene = opts.scene || 'scene.js', out = local(opts.out || (opts.times ? 'checks' : 'frames'))
for (const n of [width,height,fps,start,end]) assert(Number.isSafeInteger(n) && n>=0)
assert(width*height>0 && width<=8192 && height<=8192 && fps>0 && start<end && quality>0 && quality<=1)
const probes = opts.times !== undefined
const jobs = probes ? opts.times.split(',').map(t=>{
  t=t.trim()
  assert(t && Number.isFinite(+t) && +t>=0,'Invalid --times value')
  return { t:+t, name:String(+t)+'.jpg' }
}) : Array.from({length:end-start},(_,k)=>({ t:(k+start)/fps, name:String(k+start).padStart(4,'0')+'.jpg' }))
assert(new Set(jobs.map(j=>j.name)).size===jobs.length,'Duplicate time')
const alias = {
  '@3wa/actor': path.join(skills,'vrm-character-animation/scripts/cast.js'),
  '@3wa/marks': local('marks/report.json'),
  '@3wa/contact': path.join(skills,'vrm-action-choreography/scripts/contact.js'),
}
const code = buildSync({
  entryPoints:[local(scene,__dirname)], alias, nodePaths:[deps], bundle:true, write:false,
  format:'iife', globalName:'RematchScene', target:'es2022', platform:'browser', charset:'utf8'
}).outputFiles[0].text
const origin = 'http://rematch.local/'
const cast = {}, files = new Map(), sources = {}
const people = require('./cast.json')
assert.equal(Object.keys(people).length,10)
for (const [name, actor] of Object.entries(people)) {
  cast[name]={}; sources[name]={label:actor.label}
  for (const key of ['vrm','vrma']) {
    const src=local(actor[key].path, root)
    const digest=sha(fs.readFileSync(src))
    assert.equal(digest,actor[key].sha256,name+' '+key+' differs from approved lineup')
    const url='cast/'+name+'.'+key
    cast[name][key]='/'+url
    files.set(origin+url,{src,digest})
    sources[name][key]={path:path.relative(root,src).replaceAll('\\','/'),sha256:digest}
  }
}
fs.mkdirSync(out,{recursive:true})
write(local('cast.json'),sources)
console.log('Verified models and poses:',Object.keys(cast).join(', '))
async function main(){
  const browser=await chromium.launch({channel:'chrome',args:['--ignore-gpu-blocklist','--enable-gpu','--use-angle=d3d11','--enable-unsafe-swiftshader','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']})
  try {
    const page=await browser.newPage({offline:true,serviceWorkers:'block',viewport:{width,height}})
    const errors=[],used=new Set()
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text());if(m.type()!=='warning')console.log(m.text())})
    page.on('pageerror',e=>errors.push(e.message))
    page.on('crash',()=>errors.push('Chrome renderer crashed'))
    const check=()=>{if(errors.length)throw Error(errors.join('\n'))}
    await page.route('**/*',async route=>{
      const url=route.request().url()
      if(url===origin)return route.fulfill({contentType:'text/html',body:'<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><body></body>'})
      if(!files.has(url)){errors.push('Unregistered asset: '+url);return route.abort()}
      const {src,digest}=files.get(url)
      const body=fs.readFileSync(src)
      if(sha(body)!==digest){errors.push('Asset changed during load: '+src);return route.abort()}
      used.add(path.basename(src))
      await route.fulfill({body,contentType:'model/gltf-binary'})
    })
    await page.goto(origin)
    await page.addScriptTag({content:code})
    check()
    const gpu=await page.evaluate(async ({width,height,mode,cast,quality})=>{
      const draw=await window.RematchScene.setup(width,height,cast,mode)
      if(typeof draw!=='function')throw Error('Expected setup to return a draw(t) function')
      window.captureRematch=async t=>{
        const canvas=await draw(t)
        if(!(canvas instanceof HTMLCanvasElement)||canvas.width!==width||canvas.height!==height)
          throw Error('Expected HTMLCanvasElement '+width+' x '+height)
        const url=canvas.toDataURL('image/jpeg',quality)
        if(!url.startsWith('data:image/jpeg;base64,'))throw Error('JPEG failed at '+t)
        return url.slice(23)
      }
      const gl=document.createElement('canvas').getContext('webgl2')
      if(!gl)return 'unknown'
      const dbg=gl.getExtension('WEBGL_debug_renderer_info')
      const info=gl.getParameter(dbg?.UNMASKED_RENDERER_WEBGL??gl.RENDERER)
      gl.getExtension('WEBGL_lose_context')?.loseContext()
      return info
    },{width,height,cast,mode,quality})
    check()
    console.log('Renderer:',gpu,'loaded',used.size,'assets')
    const t0=performance.now()
    for(const [index,{t,name}] of jobs.entries()){
      const frame=Buffer.from(await page.evaluate(t=>window.captureRematch(t),t),'base64')
      check()
      assert(frame.length>4 && frame.readUInt16BE(0)===0xffd8 && frame.readUInt16BE(frame.length-2)===0xffd9,'Bad JPEG '+name)
      const dest=path.join(out,name)
      fs.writeFileSync(dest+'.part',frame)
      fs.renameSync(dest+'.part',dest)
      if(index===0||(index+1)%90===0||index===jobs.length-1)
        console.log(name,index+1,'/',jobs.length,((performance.now()-t0)/1000).toFixed(2),'s')
    }
    const report=await page.evaluate(()=>window.report??null)
    if(report!==null)write(path.join(out,'report.json'),report)
    check()
    write(path.join(out,'shoot.json'),{scene,mode,width,height,quality,fps,first:jobs[0],last:jobs.at(-1),frames:jobs.length,...(probes?{jobs}:{}),gpu,chrome:browser.version(),bundleSHA256:sha(code),used:[...used],sources})
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e.stack||e);process.exitCode=1})
