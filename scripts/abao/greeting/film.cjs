// Render the offline stage itself, at absolute frame times. No external assets.
const fs=require('node:fs'),path=require('node:path')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const {once}=require('node:events')
const {spawn,execFileSync}=require('node:child_process')
const {createHash}=require('node:crypto')
const {chromium}=require('../../../skills/vrm-animation-director/scripts/node_modules/playwright')
const hash=file=>createHash('sha256').update(fs.readFileSync(file)).digest('hex')
const root=path.resolve(__dirname,'../../..')
const output=path.join(root,'output/rebuild-abao-v2.1')
const src=path.join(output,'Abao-Multiview.html')
const manifest=JSON.parse(fs.readFileSync(path.join(output,'manifest.json'),'utf8'))
assert.equal(hash(src),manifest.html)
assert.equal(hash(path.join(root,'models/abao-tall-v2.1.vrm')),manifest.model)
const film=path.join(output,'Abao-Greeting.mp4')
const tmp=path.join(output,'Abao-Greeting-'+process.pid+'.mp4')
const shots=path.join(output,'traces','film')
fs.mkdirSync(shots,{recursive:true})
const W=1080,H=1350,fps=60,seconds=8
const frames=Array.from({length:fps*seconds},(_,i)=>i)
const selected=new Set([0,62,143,214,261,288,312,322,330,353,378,393,418,440,479])
// The face atlas is binary, so switch at the crest of the greeting.
// Cue boundaries use the same 60 Hz timeline as the arm choreography.
const expressions=[
  {frame:0,mouth:'laugh',eyes:'open'},
  {frame:318,mouth:'smile',eyes:'closed'},
  {frame:326,mouth:'smile',eyes:'open'},
  {frame:370,mouth:'smile',eyes:'wink'},
  {frame:391,mouth:'smile',eyes:'open'},
  {frame:402,mouth:'laugh',eyes:'open'},
]
function camera(i) {
  const t=i/fps
  const sat=u=>Math.max(0,Math.min(1,u))
  const step=(i,j)=>{
    const u=sat((t-i)/(j-i))
    return u*u*(3-2*u)
  }
  // Accelerate for the first and last half-second of the orbit.
  function turn(t,n,e) {
    if(t<e)return .5*t*t/e/(n-e)
    if(t>n-e)return 1-.5*(n-t)**2/e/(n-e)
    return (t-.5*e)/(n-e)
  }
  const angle=turn(Math.min(t,4.74),4.74,.575)
  const approach=step(4.37,6.35),finish=step(7.13,7.99)
  const yaw=-12+377*angle-14*step(4.55,7.94)
  const pitch=4.5+2*Math.sin(angle*Math.PI)**2-2.85*approach
  const size=1.116-.251*approach-.171*finish
  const x=-.049*(step(4.28,5.31)-step(7.32,7.985))
  const y=.50+.14*approach+.072*finish
  const wave=Math.max(0,t-4.0)
  return [wave,yaw,pitch,x,y,0,size]
}
async function prepare({W,H,expressions}) {
  const canvas=document.querySelector('canvas')
  await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))
  if(canvas.width!==W||canvas.height!==H)throw Error('Unexpected canvas '+canvas.width+'x'+canvas.height)
  const h=Number(document.body.dataset.height)
  const buffer=document.createElement('canvas')
  buffer.width=W
  buffer.height=H
  const ctx=buffer.getContext('2d',{alpha:false})
  const paper=document.createElement('canvas')
  paper.width=W
  paper.height=H
  const bg=paper.getContext('2d')
  const gradient=bg.createRadialGradient(W/2,H*.4,0,W/2,H*.46,H*.8)
  gradient.addColorStop(0,'#fffefa')
  gradient.addColorStop(.72,'#faf3e7')
  gradient.addColorStop(1,'#f4e8d6')
  bg.fillStyle=gradient
  bg.fillRect(0,0,W,H)
  const contour=document.getElementById('map').cloneNode(true)
  contour.setAttribute('xmlns','http://www.w3.org/2000/svg')
  contour.setAttribute('width',W)
  contour.setAttribute('height',H)
  contour.setAttribute('viewBox','0 0 820 1025')
  const lines=contour.querySelectorAll('use')
  lines[0].setAttribute('transform','translate(-115 740) rotate(22) scale(.77)')
  lines[1].setAttribute('transform','translate(863 -90) rotate(42) scale(.8)')
  const group=contour.querySelector('g[stroke-dasharray]')
  group.setAttribute('transform','translate(-42 136) scale(.65)')
  contour.querySelector('g[fill="#dc8032"]').setAttribute('transform','translate(-42 136) scale(.65)')
  const img=new Image()
  img.src='data:image/svg+xml,'+encodeURIComponent(contour.outerHTML)
  await img.decode()
  bg.globalAlpha=.42
  bg.drawImage(img,0,0)
  if(document.body.dataset.emotes!=='true')throw Error('Expression controls not bound')
  window.grab=([i,[t,a,b,x,y,z,size]])=>{
    const cue=expressions.findLast(c=>i>=c.frame)
    for(const key of ['mouth','eyes']){
      if(document.body.dataset[key]!==cue[key])document.querySelector('button[data-'+key+'="'+cue[key]+'"]').click()
    }
    window.guide.frame(t,a,b,x*h,y*h,z*h,size*h)
    const weights=window.guide.expression()
    if(weights.relaxed!==Number(cue.mouth==='smile')||weights.blink!==Number(cue.eyes==='closed')||
       weights.blinkLeft!==Number(cue.eyes==='wink')||weights.blinkRight!==0)throw Error('Expression lost at '+i)
    ctx.drawImage(paper,0,0)
    ctx.drawImage(canvas,0,0)
    return buffer.toDataURL('image/jpeg',.985).split(',')[1]
  }
}
// Check browser decoding and presentation separately from FFmpeg's frame count.
async function playback(browser,file){
  const page=await browser.newPage({offline:true,viewport:{width:W,height:H}})
  await page.goto(pathToFileURL(file).href)
  const result=await page.locator('video').evaluate(async v=>{
    v.pause()
    v.muted=true
    v.currentTime=0
    const end=new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>reject(Error('Playback timed out')),20000)
      v.onended=()=>{clearTimeout(timer);resolve()}
      v.onerror=()=>reject(Error(v.error.message))
    })
    let last=0
    function presented(_,meta){
      last=meta.mediaTime
      if(!v.ended)v.requestVideoFrameCallback(presented)
    }
    v.requestVideoFrameCallback(presented)
    await v.play()
    await end
    return {width:v.videoWidth,height:v.videoHeight,duration:v.duration,last,
      dropped:v.getVideoPlaybackQuality().droppedVideoFrames}
  })
  assert.equal(result.width,W)
  assert.equal(result.height,H)
  assert.equal(result.duration,seconds)
  assert(result.last>seconds-.2,'No frames presented near the end of playback')
  console.log('Offline Chrome playback',browser.version(),result)
  await page.close()
}
async function run(){
  for(const tool of ['ffmpeg','ffprobe'])execFileSync(tool,['-version'])
  const browser=await chromium.launch({channel:'chrome'})
  let enc=null
  try {
    const errors=[]
    const page=await browser.newPage({offline:true,viewport:{width:W/2,height:H/2},deviceScaleFactor:2})
    page.on('pageerror',e=>errors.push(e.message))
    await page.goto(pathToFileURL(src).href)
    await page.waitForSelector('body[data-ready="true"]')
    await page.addStyleTag({content:'#frame{inset:0!important} aside,header,footer{display:none!important}'})
    await page.locator('button[data-mode="Wave"]').evaluate(b=>b.click())
    await page.evaluate(prepare,{W,H,expressions})
    enc=spawn('ffmpeg',['-hide_banner','-loglevel','error','-nostdin','-n','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0',
        '-an','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','15','-threads','6',
        '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart',tmp],{stdio:['pipe','ignore','inherit']})
    const complete=once(enc,'close')
    for(const i of frames){
      const b=Buffer.from(await page.evaluate(c=>window.grab(c),[i,camera(i)]),'base64')
      if(selected.has(i))fs.writeFileSync(path.join(shots,i+'.jpg'),b)
      if(!enc.stdin.write(b))await once(enc.stdin,'drain')
      if(i%120===0)console.log('frame',i)
    }
    assert.deepEqual(errors,[])
    assert.equal(hash(src),manifest.html)
    enc.stdin.end()
    const [status]=await complete
    enc=null
    assert.equal(status,0)
    const info=JSON.parse(execFileSync('ffprobe',['-loglevel','error','-select_streams','v','-show_entries','stream=codec_name,width,height,duration,r_frame_rate,nb_frames','-of','json',tmp],{encoding:'utf8'})).streams[0]
    assert.equal(info.codec_name,'h264')
    assert.equal(info.width,W)
    assert.equal(info.height,H)
    assert.equal(info.r_frame_rate,fps+'/1')
    assert.equal(+info.nb_frames,frames.length)
    assert.equal(+info.duration,seconds)
    execFileSync('ffmpeg',['-v','error','-xerror','-i',tmp,'-f','null','-'])
    await page.close()
    await playback(browser,tmp)
    fs.renameSync(tmp,film)
    const sha=hash(film)
    fs.writeFileSync(path.join(output,'film.json'),JSON.stringify({html:manifest.html,model:manifest.model,encoding:info,expressions,sha256:sha},null,2)+'\n')
    console.log('Verified',film,info,sha)
  }finally{
    if(enc)enc.kill()
    await browser.close()
  }
}
run().catch(e=>{console.error(e);process.exitCode=1})
