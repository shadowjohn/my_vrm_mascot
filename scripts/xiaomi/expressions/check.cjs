const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const crypto=require('node:crypto'),{pathToFileURL}=require('node:url')
const {chromium}=require('../../../skills/vrm-animation-director/scripts/node_modules/playwright')
const sharp=require('../../../output/tall-tools/node_modules/sharp')
const root=path.resolve(__dirname,'../../..')
const dir=path.join(root,'output/rebuild-xiaomi-v10')
const out=path.join(dir,'QA')
const html=path.join(dir,'Xiaomi-Pawstep.html')
const manifest=JSON.parse(fs.readFileSync(path.join(dir,'manifest.json'),'utf8'))
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')
const im=x=>sharp(x).removeAlpha().raw().toBuffer({resolveWithObject:true})
const expected=(eyes,mouth)=>({blink:Number(eyes==='closed'),blinkLeft:Number(eyes==='left'),
 blinkRight:Number(eyes==='right'),relaxed:Number(mouth==='smile'),surprised:Number(mouth==='surprised')})
async function difference(a,b) {
  const [left,right]=await Promise.all([im(a),im(b)])
  const {width:w,height:h}=left.info
  assert.equal(right.info.width,w)
  assert.equal(right.info.height,h)
  let total=0,xSum=0,ySum=0,minX=w,minY=h,maxX=0,maxY=0
  for(let i=0;i<left.data.length;i+=3){
    const dif=Math.abs(left.data[i]-right.data[i])+Math.abs(left.data[i+1]-right.data[i+1])+Math.abs(left.data[i+2]-right.data[i+2])
    if(dif<=45)continue
    total++
    const x=i/3%w,y=Math.floor(i/3/w)
    minX=Math.min(x,minX);minY=Math.min(y,minY);maxX=Math.max(x,maxX);maxY=Math.max(y,maxY)
    xSum+=x;ySum+=y
  }
  return {count:total,box:total?[minX,minY,maxX,maxY]:null,cx:total?+(xSum/total/w).toFixed(4):null,cy:total?+(ySum/total/h).toFixed(4):null}
}
function checkWeights(actual,eyes,mouth) {
  assert.deepEqual(actual.weights,expected(eyes,mouth))
  assert.equal(actual.joints,18)
  assert.equal(new Set(actual.maps.blink.map(m=>m.id)).size,actual.maps.blink.length)
  for(const key of ['blinkLeft','blinkRight']){
    for(const material of actual.maps[key]){
      assert.equal(material.offset,(actual.weights.blink || actual.weights[key]) ? .5 : 0)
      assert.equal(material.offset,material.shade)
    }
  }
  assert(actual.maps.relaxed.length&&actual.maps.surprised.length)
  for(const m of actual.maps.relaxed){
    assert.equal(m.offset,m.shade)
    if(mouth==='laugh')assert.equal(m.offset,0)
    else assert(m.offset>0&&m.offset<1)
  }
}
async function layout(page,width,height){
  await page.setViewportSize({width,height})
  const result=await page.evaluate(()=>{
    const {scrollWidth,scrollHeight}=document.documentElement
    const buttons=[...document.querySelectorAll('button:not([hidden])')]
    const tooSmall=buttons.filter(b=>b.scrollWidth>b.clientWidth||b.scrollHeight>b.clientHeight).map(b=>b.textContent)
    const canvas=document.querySelector('canvas').getBoundingClientRect()
    const overlay=buttons.some(b=>{
      const r=b.getBoundingClientRect()
      return r.left<canvas.right-1&&r.right>canvas.left+1&&r.top<canvas.bottom-1&&r.bottom>canvas.top+1
    })
    return {width:innerWidth,height:innerHeight,overflow:[scrollWidth-innerWidth,scrollHeight-innerHeight],tooSmall,overlay}
  })
  assert.deepEqual(result.overflow,[0,0])
  assert.deepEqual(result.tooSmall,[])
  assert.equal(result.overlay,false)
  return result
}
async function touch(browser){
  const page=await browser.newPage({offline:true,viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message.slice(0,200)))
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,200))})
  await page.goto(pathToFileURL(html).href)
  await page.waitForSelector('body[data-ready=true]',{timeout:18000})
  const tap=s=>page.locator(s).tap()
  await tap('button[data-mode=face]')
  await tap('button[data-eyes=right]')
  await tap('button[data-mouth=surprised]')
  const s1=await page.evaluate(()=>window.pawstep.read())
  checkWeights(s1,'right','surprised')
  assert.equal(s1.time,0)
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight<=innerHeight))
  await page.screenshot({path:path.join(out,'Touch-Portrait.png')})
  await tap('canvas')
  await page.waitForFunction(()=>window.pawstep.read().playing&&window.pawstep.read().time>.08)
  await tap('button[data-eyes=left]')
  await tap('button[data-mouth=smile]')
  const s2=await page.evaluate(()=>window.pawstep.read())
  assert(s2.playing)
  checkWeights(s2,'left','smile')
  await tap('#play')
  await tap('#physics')
  assert.equal(await page.getAttribute('#physics','aria-pressed'),'false')
  await page.setViewportSize({width:844,height:390})
  await tap('button[data-mode=front]')
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight<=innerHeight))
  await page.screenshot({path:path.join(out,'Touch-Landscape.png')})
  assert.deepEqual(errors,[])
  return {mobileEmulation:true,dpr:2,portrait:[390,844],landscape:[844,390],paused:s1,playing:s2}
}
;(async()=>{
  fs.mkdirSync(out,{recursive:true})
  assert.equal(hash(html),manifest.html)
  for(const [file,sha] of Object.entries(manifest.inputs))assert.equal(hash(path.join(root,file)),sha)
  const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||'chrome'})
  const errors=[],warnings=[]
  const report={browser:browser.version(),offline:true,html:manifest.html,model:manifest.inputs['models/xiaomi-tall-v10.vrm'],manifest,errors,warnings}
  const save=()=>fs.writeFileSync(path.join(out,'player.json'),JSON.stringify(report,null,2)+'\n')
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1150,height:974},deviceScaleFactor:1})
    page.on('pageerror',e=>errors.push(e.message.slice(0,200)))
    page.on('console',m=>{
      if(m.type()==='error')errors.push(m.text().slice(0,200))
      if(m.type()==='warning')warnings.push(m.text().slice(0,200))
    })
    await page.goto(pathToFileURL(html).href)
    await page.waitForSelector('body[data-ready=true][data-emotes=true][data-surprise=true]',{timeout:30000})
    const view=page.locator('canvas')
    const canvas=name=>view.screenshot({path:path.join(out,name+'.png')})
    const shot=name=>page.screenshot({path:path.join(out,name+'.png')})
    const read=()=>page.evaluate(()=>window.pawstep.read())
    const set=async(k,v)=>{
      const b=page.locator('button[data-'+k+'="'+v+'"]')
      await b.click()
      assert.equal(await b.getAttribute('aria-pressed'),'true')
      assert.equal(await page.locator('button[data-'+k+'][aria-pressed=true]').count(),1)
    }
    const go=async t=>page.locator('#seek').evaluate((e,t)=>{e.value=t;e.dispatchEvent(new Event('input'))},t)
    report.initial=await read()
    checkWeights(report.initial,'open','laugh')
    await shot('Desktop')
    await set('mode','face')
    const stills={}
    report.combinations=[]
    for(const eyes of ['open','left','right','closed']){
      await set('eyes',eyes)
      for(const mouth of ['laugh','smile','surprised']){
        await set('mouth',mouth)
        const actual=await read()
        checkWeights(actual,eyes,mouth)
        assert.equal(actual.time,0)
        assert.equal(actual.playing,false)
        const key=eyes+'-'+mouth
        const frame=await canvas('Face-'+key)
        stills[key]=frame
        const lids=await difference(stills['open-'+mouth],frame)
        const lips=await difference(stills[eyes+'-laugh'],frame)
        if(eyes!=='open')assert(lids.count>200&&lids.cy<.53,JSON.stringify(lids))
        if(eyes==='left')assert(lids.cx>.52)
        if(eyes==='right')assert(lids.cx<.48)
        if(mouth!=='laugh')assert(lips.count>160&&lips.cy>.53,JSON.stringify(lips))
        report.combinations.push({eyes,mouth,lids,lips,mouthOffset:actual.maps.relaxed[0].offset})
      }
    }
    const distinct=await difference(stills['open-smile'],stills['open-surprised'])
    assert(distinct.count>140)
    report.smileVsSurprised=distinct
    await set('mouth','laugh')
    await set('eyes','open')
    const again=await view.screenshot()
    report.returnToNeutral=await difference(stills['open-laugh'],again)
    assert(report.returnToNeutral.count<10)
    console.log('Expressions verified',report.combinations.length,distinct)
    save()
    await set('eyes','auto')
    await set('mouth','smile')
    report.automatic=[]
    for(const [t,eyes] of [[1.17,'open'],[1.31,'closed'],[1.5,'open'],[1.31,'closed'],[1.17,'open']]){
      await go(t)
      const actual=await read()
      checkWeights(actual,eyes,'smile')
      report.automatic.push({t:actual.time,eyes,weights:actual.weights})
      await canvas('Blink-'+Math.round(t*100))
    }
    await go(1.31)
    const closed=await view.screenshot()
    await set('eyes','open')
    const held=await view.screenshot()
    report.automaticVsHeldOpen=await difference(closed,held)
    assert(report.automaticVsHeldOpen.count>400)
    await set('eyes','auto')
    await page.selectOption('#rate','.25')
    await go(1.06)
    await page.click('#play')
    // Capture the frame that met the condition; slow machines may already
    // have opened the eyes by the next independent Playwright round trip.
    const waitLids=async eyes=>(await page.waitForFunction(eyes=>{
      const sample=window.pawstep.read()
      return document.body.dataset.lids===eyes&&sample.playing&&sample
    },eyes,{timeout:8000})).jsonValue()
    const closedSample=await waitLids('closed')
    checkWeights(closedSample,'closed','smile')
    const openSample=await waitLids('open')
    checkWeights(openSample,'open','smile')
    assert(openSample.time>closedSample.time)
    report.autoPlayback=[closedSample,openSample]
    await page.selectOption('#rate','.5')
    await page.click('#sound')
    assert.equal(await page.getAttribute('#sound','aria-label'),'開啟聲音')
    await go(4.2)
    report.live=[]
    for(const [eyes,mouth] of [['left','smile'],['right','surprised'],['closed','laugh'],['open','laugh']]){
      await set('eyes',eyes)
      await set('mouth',mouth)
      const actual=await read()
      assert.equal(actual.playing,true)
      checkWeights(actual,eyes,mouth)
      await shot('Dancing-'+eyes)
      report.live.push({eyes,mouth,time:actual.time,weights:actual.weights,playing:true})
    }
    assert(report.live.every((p,i)=>i===0||p.time>report.live[i-1].time))
    await page.click('#play')
    const pause=await read()
    assert(!pause.playing)
    await page.waitForTimeout(300)
    assert.equal((await read()).time,pause.time)
    await page.click('#sound')
    assert.equal(await page.getAttribute('#sound','aria-label'),'靜音')
    console.log('Playback',report.live)
    save()
    await go(8.4)
    await set('mode','back')
    const on=await canvas('Spring-On')
    await page.click('#physics')
    const off=await canvas('Spring-Off')
    report.spring=await difference(on,off)
    assert(report.spring.count>5000)
    await page.click('#physics')
    assert.equal(await page.getAttribute('#physics','aria-pressed'),'true')
    for(const mode of ['side','front','back','face','cut'])await set('mode',mode)
    await go(4.5)
    await set('mouth','smile')
    await set('eyes','left')
    await shot('Desktop-Wink')
    const rect=await view.boundingBox()
    await page.mouse.move(rect.x+140,rect.y+175);await page.mouse.down()
    await page.mouse.move(rect.x+278,rect.y+175,{steps:10});await page.mouse.up()
    assert.equal(await page.locator('button[data-mode][aria-pressed=true]').count(),0)
    await set('mode','face')
    report.layouts=[]
    for(const [w,h] of [[1150,974],[1280,720],[390,844],[360,640],[320,568],[844,390],[590,351],[667,375],[540,680],[1024,600]]){
      report.layouts.push(await layout(page,w,h))
      if(w===390||w===320||w===844||w===1150)await shot('Layout-'+w)
    }
    await page.setViewportSize({width:390,height:844})
    await set('mouth','surprised')
    await set('eyes','right')
    checkWeights(await read(),'right','surprised')
    await shot('Phone-Surprised')
    await go(15.5)
    await set('mode','cut')
    await set('eyes','auto')
    await set('mouth','laugh')
    await page.selectOption('#rate','1')
    await page.click('#play')
    await page.waitForFunction(()=>!window.pawstep.read().playing&&window.pawstep.read().time>15.9,null,{timeout:6000})
    await page.click('#play')
    await page.waitForFunction(()=>window.pawstep.read().playing&&window.pawstep.read().time<1)
    await page.click('#play')
    checkWeights(await read(),'open','laugh')
    assert.deepEqual(errors,[])
    await page.close()
    report.touch=await touch(browser)
    report.complete=true
    report.cameraModes=5
    report.drag=true
    report.replay=true
    console.log('PASS',report.layouts.length,'layouts,',report.spring.count,'hair pixels',errors,warnings)
    save()
  }finally{
    save()
    await browser.close()
  }
})().catch(e=>{console.error(e);process.exitCode=1})
