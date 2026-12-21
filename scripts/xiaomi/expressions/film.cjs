// Render exact frames from the self-contained live player, with its own controls.
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url')
const {spawn,execFileSync}=require('node:child_process')
const {once}=require('node:events')
const {createHash}=require('node:crypto')
const assert=require('node:assert/strict')
const {chromium}=require('../../../skills/vrm-animation-director/scripts/node_modules/playwright')
const root=path.resolve(__dirname,'../../..')
const file=f=>path.join(root,'output/rebuild-xiaomi-v10',f)
const html=file('Xiaomi-Pawstep.html'),music=path.join(root,'docs/xiaomi/Pawstep/Dance.wav')
const hash=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const manifest=JSON.parse(fs.readFileSync(file('manifest.json'),'utf8'))
const vrm=hash(path.join(root,'models/xiaomi-tall-v10.vrm'))
assert.equal(vrm,manifest.inputs['models/xiaomi-tall-v10.vrm'])
assert.equal(hash(music),manifest.inputs['docs/xiaomi/Pawstep/Dance.wav'])
assert.equal(hash(html),manifest.html)
const cues=[
 [0,'cut','auto','laugh'],[116,'cut','auto','smile'],[175,'cut','auto','laugh'],
 [240,'face','auto','smile'],[266,'face','left','smile'],[287,'face','auto','smile'],
 [308,'face','auto','laugh'],[360,'cut','auto','laugh'],[493,'cut','auto','smile'],
 [576,'cut','auto','laugh'],[649,'cut','auto','surprised'],[682,'cut','auto','laugh'],
 [733,'cut','auto','smile'],[784,'cut','auto','laugh'],[840,'face','auto','laugh'],
 [887,'face','auto','smile'],[925,'face','right','smile'],[946,'face','auto','laugh']
]
const samples=new Set([0,78,118,196,238,241,270,294,315,328,347,375,469,496,580,650,670,705,815,842,895,910,935,957])
const preview=process.argv.includes('--preview')
const takes=file('takes')
fs.mkdirSync(takes,{recursive:true})
const output=file('Xiaomi-Pawstep.mp4'),tmp=file('takes/movie-'+Date.now()+'.mp4')
;(async()=>{
 const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||'chrome'})
 let enc
 try{
  const page=await browser.newPage({offline:true,viewport:{width:1280,height:1060},deviceScaleFactor:2})
  const issues=[]
  page.on('pageerror',e=>issues.push(e.message.slice(0,220)))
  await page.goto(pathToFileURL(html).href)
  await page.waitForSelector('body[data-ready="true"]',{timeout:35000})
  const size=await page.evaluate(cues=>{
   const canvas=document.querySelector('canvas'),seek=document.getElementById('seek')
   const select=(k,value)=>{
    const b=document.querySelector('button[data-'+k+'="'+value+'"]')
    if(!b||b.hidden)throw Error(value)
    if(b.getAttribute('aria-pressed')!=='true')b.click()
   }
   window.filmAt=i=>{
    const [,mode,eyes,mouth]=cues.findLast(c=>i>=c[0])
    select('mode',mode);select('mouth',mouth);select('eyes',eyes)
    seek.value=i/60
    seek.dispatchEvent(new Event('input'))
    const info=window.pawstep.read()
    if(Math.abs(info.time-i/60)>.001)throw Error('Seek mismatch '+i+' '+info.time)
    return [canvas.toDataURL('image/jpeg',.976).split(',')[1],info.weights]
   }
   return [canvas.width,canvas.height]
  },cues)
  console.log('canvas',size)
  let complete
  if(!preview){
   enc=spawn('ffmpeg',['-loglevel','error','-nostdin','-n','-f','image2pipe','-framerate','60','-vcodec','mjpeg','-i','pipe:0','-i',music,'-t','16','-map','0:v:0','-map','1:a:0','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','15','-threads','6','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',tmp],{stdio:['pipe','ignore','inherit']})
   complete=once(enc,'close')
  }
  const trace=[]
  for(let i=0;i<960;i++){
   if(preview&&!samples.has(i))continue
   const [s,weights]=await page.evaluate(k=>window.filmAt(k),i)
   const bytes=Buffer.from(s,'base64')
   if(samples.has(i))fs.writeFileSync(path.join(takes,i+'.jpg'),bytes)
   if(!trace.length||JSON.stringify(trace.at(-1).weights)!==JSON.stringify(weights))trace.push({i,weights})
   if(enc&&!enc.stdin.write(bytes))await once(enc.stdin,'drain')
   if(i%120===0)console.log('frame',i)
  }
  assert.deepStrictEqual(issues,[])
  assert.equal(hash(html),manifest.html)
  if(enc){
   enc.stdin.end()
   const [code]=await complete;enc=null;assert.equal(code,0)
   const streams=JSON.parse(execFileSync('ffprobe',['-loglevel','error','-show_entries','stream=codec_name,width,height,duration,r_frame_rate,nb_frames','-of','json',tmp],{encoding:'utf8'})).streams
   assert.equal(streams[0].codec_name,'h264')
   assert.equal(streams[1].codec_name,'aac')
   assert.equal(Number(streams[0].nb_frames),960)
   assert.equal(Number(streams[0].duration),16)
   execFileSync('ffmpeg',['-v','error','-xerror','-i',tmp,'-f','null','-'])
   fs.renameSync(tmp,output)
   const sha=hash(output)
   fs.writeFileSync(file('film.json'),JSON.stringify({model:vrm,html:manifest.html,sha256:sha,streams,cues,trace},null,2)+'\n')
   console.log('verified',sha,streams)
  }
 }finally{if(enc)enc.kill();await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
