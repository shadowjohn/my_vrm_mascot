// Re-open the actual muxed file in a standalone offline Chrome tab; sample decoded video, never the scene canvas.
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict')
const {spawnSync,execFileSync}=require('node:child_process'),{pathToFileURL}=require('node:url'),{createHash}=require('node:crypto')
const {chromium}=require('../../../skills/vrm-animation-director/scripts/node_modules/playwright')
const name='3WA-MsWei-1v9-Rematch.mp4'
process.chdir(path.resolve(__dirname,'../../../output/rebuild-wei-rematch'))
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'))
const info=JSON.parse(execFileSync('ffprobe',['-v','error','-show_entries','stream=codec_name,codec_type,channels,sample_rate,duration,width,height,avg_frame_rate,nb_frames,pix_fmt,color_space:format=duration,size','-of','json',name]))
const v=info.streams.find(s=>s.codec_type==='video'),a=info.streams.find(s=>s.codec_type==='audio')
assert.equal(v.codec_name,'h264')
assert.equal(v.width,1920);assert.equal(v.height,1080);assert.equal(v.nb_frames,'1800')
assert.equal(v.avg_frame_rate,'30/1');assert.equal(+v.duration,60)
assert.equal(a.codec_name,'aac');assert.equal(a.channels,2);assert.equal(a.sample_rate,'48000');assert(Math.abs(+a.duration-60)<.023)
const full=spawnSync('ffmpeg',['-hide_banner','-nostats','-xerror','-i',name,'-map','0:v:0','-map','0:a:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],{encoding:'utf8'})
assert.equal(full.status,0,full.stderr.slice(-650))
const loudness=full.stderr.slice(full.stderr.lastIndexOf('Summary:'))
const shots=read('./frames/shoot.json'),film=read('./frames/report.json'),scans=read('./scanned/report.json'),audio=read('./audio/mix.json')
assert.equal(shots.used.length,20);assert.equal(film.actors.length,10)
assert.equal(film.contact.length,31)
const clean=scans.filter(x=>x.what!=='miss'),misses=scans.filter(x=>x.what==='miss')
assert.equal(clean.length,31);assert.equal(misses.length,3)
const checks=clean.map(x=>{
 const frame=film.contact.find(o=>Math.abs(o.t-x.t)<.01)
 assert(frame&&frame.x>0&&frame.x<1920&&frame.y>0&&frame.y<1080)
 const nearest=audio.cues.filter(y=>['punch','clash','block','kick','heavy'].includes(y.type)).sort((a,b)=>Math.abs(a.t-x.t)-Math.abs(b.t-x.t))[0]
 assert(Math.abs(nearest.t-x.t)<.017)
 return {frame:Math.round(x.t*30),actor:x.id,mm:x.mm[0],type:nearest.type,deltaAudioMs:Math.round(10000*(nearest.t-x.t))/10}
})
const gaps={maxAbsAtHitMM:Math.max(...clean.map(x=>Math.abs(x.mm[0]))),minNearMM:Math.min(...scans.flatMap(x=>Object.values(x.mm))),minMissMM:Math.min(...misses.map(x=>x.mm[0]))}
assert(gaps.maxAbsAtHitMM<1&&gaps.minNearMM>-2&&gaps.minMissMM>90,JSON.stringify(gaps))
async function main(){
 const browser=await chromium.launch({channel:'chrome'})
 const tests=[]
 try{
  const page=await browser.newPage({offline:true,viewport:{width:1280,height:720}})
  await page.goto(pathToFileURL(path.resolve(name)).href,{waitUntil:'domcontentloaded'})
  const video=page.locator('video')
  await video.evaluate(el=>{el.muted=true;el.controls=false;el.pause()})
  await page.waitForFunction(()=>document.querySelector('video')?.readyState>=2)
  fs.mkdirSync('film',{recursive:true})
  for(const [frame,output] of [[28,'Title'],[81,'Wei'],[220,'Kick'],[617,'Cross'],[1170,'Hayama'],[1367,'Catch'],[1651,'Final'],[1792,'Photo']]){
   const obj=await video.evaluate(async(v,f)=>{
    const ready=new Promise(resolve=>v.addEventListener('seeked',resolve,{once:true}))
    v.currentTime=(f+.20)/30;await ready
    const c=document.createElement('canvas')
    c.width=v.videoWidth;c.height=v.videoHeight
    const ctx=c.getContext('2d');ctx.drawImage(v,0,0)
    return {t:v.currentTime,w:c.width,h:c.height,data:(()=>{try{return c.toDataURL('image/jpeg',.96).split(',')[1]}catch(err){if(err.name!=='SecurityError')throw err;return ''}})()}
   },frame)
   const buf=obj.data?Buffer.from(obj.data,'base64'):execFileSync('ffmpeg',['-v','error','-ss',String(obj.t),'-i',name,'-an','-frames:v','1','-c:v','mjpeg','-q:v','2','-f','image2pipe','pipe:1'],{maxBuffer:4194304})
   assert(buf.length>40000&&obj.w===1920&&obj.h===1080)
   fs.writeFileSync('film/'+output+'.jpg',buf)
   tests.push({frame,time:obj.t,bytes:buf.length,stillEncoder:obj.data?'browser':'ffmpeg'})
  }
  const playback=await video.evaluate(async v=>{
    const test=async (from,to)=>{
     v.currentTime=from
     await v.play()
     const start=performance.now()
     while(!v.ended && v.currentTime<to && performance.now()-start<8000)await new Promise(r=>setTimeout(r,40))
     const o={from,time:v.currentTime,ended:v.ended,error:v.error?.message,decoded:v.getVideoPlaybackQuality()?.totalVideoFrames}
     v.pause();return o
    }
    return [await test(19.55,21.52),await test(44.9,46.75),await test(58.26,60)]
  })
  assert(playback.every(x=>!x.error&&x.time>x.from+1.2)&&playback.at(-1).ended)
  const sha256=createHash('sha256').update(fs.readFileSync(name)).digest('hex')
  const data={sha256,info,loudness,gaps,cues:audio.cues.length,checks,tests,chrome:browser.version(),playback}
  fs.writeFileSync('verified.json',JSON.stringify(data,null,2))
  console.log(JSON.stringify({...data,tests:tests.length,checks:checks.length},null,2))
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
