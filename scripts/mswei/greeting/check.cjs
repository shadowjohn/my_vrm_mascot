const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const {pathToFileURL}=require('node:url')
module.exports=async function check({htmlFile,target,deps,manifest}){
  const {chromium}=require(path.join(deps,'playwright'))
  const browser=await chromium.launch({channel:'chrome'})
  const file=key=>path.join(target,key)
  try {
    const page=await browser.newPage({offline:true,viewport:{width:1280,height:946}})
    const errs=[],requests=[]
    page.on('pageerror',e=>errs.push(e.message))
    page.on('console',m=>{if(m.type()==='error'){console.log(m.text().slice(0,275));errs.push(m.text().slice(0,275))}})
    page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url().slice(0,160))})
    await page.goto(pathToFileURL(htmlFile).href)
    await page.waitForSelector('body[data-ready="true"]',{timeout:45000})
    const data=()=>page.evaluate(()=>({...document.body.dataset}))
    const click=async s=>page.locator(s).first().click()
    const mode=id=>click('button[data-mode="'+id+'"]')
    const lens=id=>click('button[data-lens="'+id+'"]')
    const mouth=id=>click('button[data-mouth="'+id+'"]')
    const eyes=id=>click('button[data-eyes="'+id+'"]')
    const weights=()=>page.evaluate(()=>window.guide.expression())
    const camera=(t=0,yaw=0,id='front')=>page.evaluate(args=>window.guide.fix(...args),[t,yaw,id])
    const read=()=>page.evaluate(()=>window.guide.read())
    const shot=async id=>page.screenshot({path:file(id+'.png'),animations:'disabled'})
    async function crop(id){
      const canvas=page.locator('canvas'), box=await canvas.boundingBox()
      const width=Math.min(834,box.height*.89)
      const x=Math.round((box.width-width)*.5)
      await page.screenshot({path:file(id+'.png'),clip:{x,y:box.y,width:Math.floor(width),height:box.height}})
    }
    async function inspect(viewport){
      await page.setViewportSize(viewport)
      await page.waitForTimeout(150)
      const report=await page.evaluate(()=>{
        const b=[...document.querySelectorAll('button')].filter(x=>x.offsetWidth)
        return b.filter(x=>{
          const r=x.getBoundingClientRect()
          const e=document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2)
          return r.left<0||r.right>innerWidth+.1||r.top<0||r.bottom>innerHeight+.1||!x.contains(e)
        }).map(x=>x.outerHTML.slice(0,100))
      })
      assert.deepEqual(report,[],JSON.stringify(viewport)+' '+report)
    }
    await shot('Studio')
    await crop('Front')
    const relax=await read()
    assert.equal(relax.name,manifest.meta)
    assert((await data()).pose==='Relax')
    const height=Number((await data()).height)
    const snapshots={Relax:relax}
    for(const [id,yaw] of [['Diagonal',-42],['Opposite',42],['Side',90],['Back',180]]){
      await camera(0,yaw)
      await crop(id)
    }
    await lens('face')
    await crop('Face')
    assert.equal((await data()).emotes,'true','Missing one or more bound VRM expression channels')
    const expressions={}
    const expected=(m='smile',e='open')=>({
      happy:Number(m==='laugh'),angry:Number(m==='serious'),
      blink:Number(e==='closed'),blinkLeft:Number(e==='wink'),blinkRight:Number(e==='winkRight')
    })
    const base=expected()
    assert.deepEqual(await weights(),base)
    const combinations=[
      ['Smile','smile','open'],['Laugh','laugh','open'],['Smile-Wink','smile','wink'],
      ['Wink','laugh','wink'],['Wink-Right','laugh','winkRight'],['Smile-Wink-Right','smile','winkRight'],
      ['Blink','laugh','closed'],['Smile-Blink','smile','closed'],
      ['Serious','serious','open'],['Serious-Blink','serious','closed'],['Serious-Wink','serious','wink'],['Serious-Wink-Right','serious','winkRight'],
      ['Restore','smile','open'],
    ]
    await page.evaluate(()=>{window.faceFrames={}})
    for(const [id,m,e] of combinations){
      if((await data()).mouth!==m)await mouth(m)
      if((await data()).eyes!==e)await eyes(e)
      assert.deepEqual(await weights(),expected(m,e))
      assert.equal((await data()).lens,'face')
      assert.deepEqual((await read()).joints,relax.joints)
      // Compare the rendered 3D canvas, excluding all HTML controls.
      const result=await page.evaluate(key=>{
        const canvas=document.querySelector('canvas')
        const buf=document.createElement('canvas')
        buf.width=buf.height=648
        const ctx=buf.getContext('2d')
        ctx.drawImage(canvas,(canvas.width-canvas.height)/2,0,canvas.height,canvas.height,0,0,648,648)
        const data=ctx.getImageData(0,0,648,648).data
        const values={}
        for(const [prev,b] of Object.entries(window.faceFrames)){
          let count=0, minX=648, maxX=-1,minY=648,maxY=-1
          for(let p=0;p<data.length;p+=4){
            if(Math.abs(data[p]-b[p])+Math.abs(data[p+1]-b[p+1])+Math.abs(data[p+2]-b[p+2])<45)continue
            count++
            const x=(p/4)%648, y=Math.floor(p/(4*648))
            minX=Math.min(minX,x);maxX=Math.max(maxX,x)
            minY=Math.min(minY,y);maxY=Math.max(maxY,y)
          }
          values[prev]={pixels:count,bounds:count?[minX,minY,maxX,maxY]:null}
        }
        window.faceFrames[key]=data
        return values
      },id)
      expressions[id]=result
      if(id!=='Smile'&&id!=='Restore')await crop('Face-'+id)
      if(id==='Smile-Wink')await shot('Face-Controls')
    }
    await eyes('natural')
    await mouth('smile')
    const autoBlink=await page.evaluate(async()=>{
      const source=document.querySelector('canvas'),buf=document.createElement('canvas')
      buf.width=buf.height=648
      const ctx=buf.getContext('2d',{willReadFrequently:true})
      function diff(ref){
        ctx.clearRect(0,0,648,648)
        ctx.drawImage(source,(source.width-source.height)/2,0,source.height,source.height,0,0,648,648)
        const actual=ctx.getImageData(0,0,648,648).data
        const expected=window.faceFrames[ref]
        let count=0
        for(let i=0;i<actual.length;i+=4){
          if(Math.abs(actual[i]-expected[i])+Math.abs(actual[i+1]-expected[i+1])+Math.abs(actual[i+2]-expected[i+2])>=45)count++
        }
        return count
      }
      const start=performance.now(),events=[]
      return await new Promise((resolve,reject)=>{
        const sample=()=>{
          const weights=window.guide.expression()
          const ms=performance.now()-start
          if(ms>5600){reject(Error('Natural blink did not return to open'));return}
          if(weights.blink!==events.at(-1)?.blink){
            events.push({ms:Math.round(ms),...weights,pixelError:diff(weights.blink?'Smile-Blink':'Smile')})
          }
          if(events.length===3)resolve(events)
          else setTimeout(sample,12)
        }
        sample()
      })
    })
    assert.deepEqual(autoBlink.map(e=>e.blink),[0,1,0])
    assert(autoBlink.every(e=>e.pixelError===0&&e.happy===0&&e.angry===0&&e.blinkLeft===0&&e.blinkRight===0))
    assert.equal((await data()).eyes,'natural')
    console.log('Natural blink open / closed / open (ms)',autoBlink.map(e=>e.ms))
    await eyes('open')
    await mouth('smile')
    await page.evaluate(()=>{delete window.faceFrames})
    console.log('VRM expression pixels',Object.entries(expressions).map(([k,v])=>[k,v.Smile?.pixels??0]))
    for(const [id,comparisons] of Object.entries(expressions)){
      for(const [name,measurement] of Object.entries(comparisons)){
        if(id==='Restore'&&name==='Smile')assert.equal(measurement.pixels,0)
        else assert(measurement.pixels>60,'Expression change too small: '+name+' / '+id+' '+measurement.pixels)
      }
    }
    // At zero yaw Ms Wei's left eye projects to the right of her right eye.
    assert(expressions.Wink.Laugh.bounds[0]>expressions['Wink-Right'].Laugh.bounds[2])
    assert(expressions.Laugh.Smile.bounds[1]>expressions.Blink.Laugh.bounds[3])
    for(const [name,left,right,both] of [
      ['Smile','Smile-Wink','Smile-Wink-Right','Smile-Blink'],
      ['Laugh','Wink','Wink-Right','Blink'],
      ['Serious','Serious-Wink','Serious-Wink-Right','Serious-Blink'],
    ]){
      const [l,r,b]=[left,right,both].map(k=>expressions[k][name])
      assert(l.bounds[0]>r.bounds[2],name+' eye sides crossed')
      assert.equal(l.pixels+r.pixels,b.pixels,name+' blink differs from two winks')
      assert(b.bounds[3]<expressions.Laugh.Smile.bounds[1],name+' blink changes mouth')
    }
    await camera(0,-90,'face')
    await crop('Profile-R')
    await camera(0,90,'face')
    await crop('Profile-L')
    await camera(0,-43,'face')
    await crop('Portrait-R')
    await camera(0,44,'face')
    await crop('Portrait')
    await lens('bob')
    await crop('Bob')
    for(const angle of [0,72]){
      await page.evaluate(angle=>window.guide.frame(0,angle,9,0,.122,.045,.355),angle)
      await crop('Shoes-'+angle)
    }
    await lens('back')
    assert.equal((await data()).angle,'180')
    await mode('T')
    snapshots.T=await read()
    await shot('T')
    await mode('Palms')
    snapshots.Palms=await read()
    await shot('Palms')
    const distance=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]))
    for(const s of ['left','right']){
      const hand=s+'Hand', tip=s+'MiddleDistal', thumb=s+'ThumbDistal'
      const raw=snapshots.T.joints, rest=snapshots.Relax.joints
      assert(distance(raw[hand],rest[hand])>.18)
      assert(Math.abs(raw[tip][0])>Math.abs(raw[hand][0])+.06)
      assert(raw[thumb][2]>raw[tip][2])
      assert(distance(snapshots.Palms.joints[thumb],raw[thumb])>.015)
      assert(rest[tip][1]<rest[hand][1])
      await lens(s)
      await crop(s+'-palm')
      await mode('T')
      await crop(s+'-back')
      await mode('Palms')
    }
    await mode('Wave')
    await page.waitForFunction(()=>Number(document.body.dataset.time)>.18)
    await click('#turn')
    await mouth('smile')
    await eyes('natural')
    const start=await data()
    await page.waitForFunction(s=>document.body.dataset.angle!==s.angle&&document.body.dataset.time!==s.time,start)
    assert.equal(await page.getAttribute('#turn','aria-pressed'),'true')
    await page.waitForFunction(()=>window.guide.expression().blink===1,null,{polling:12,timeout:4200})
    await eyes('wink')
    await page.waitForTimeout(205)
    if(Number(start.joints)){
      await click('#hair')
      assert.equal(await page.getAttribute('#hair','aria-pressed'),'false')
      await click('#hair')
    }
    assert.equal((await data()).pose,'Wave')
    assert.deepEqual(await weights(),expected('smile','wink'))
    await click('#turn')
    await click('#reset')
    await mouth('smile')
    await eyes('open')
    assert.deepEqual(await weights(),base)
    const swing=Number((await data()).swing??0)
    assert(swing>.002)
    const {report,skin}=await page.evaluate(()=>window.guide.trace())
    const traces=path.join(target,'traces')
    fs.mkdirSync(traces,{recursive:true})
    fs.writeFileSync(path.join(traces,'skin.bin'),Buffer.from(skin,'base64'))
    fs.writeFileSync(path.join(traces,'trace.json'),JSON.stringify({...report,model:manifest.model,html:manifest.html},null,2)+'\n')
    console.log('Soles',report.soleVertices,report.maxSoleDrift,'Chest',report.tipRelativeUpperChest,'Versus fixed',report.tipVsFixed)
    assert(report.soleVertices>20 && report.maxSoleDrift<.001)
    const y=[[1.48,'Wave-A'],[1.85,'Wave-B'],[2.20,'Wave-C']]
    for(const [t,id] of y){
      await camera(t)
      await crop(id)
      snapshots[id]=await read()
      const j=snapshots[id].joints
      assert(j.rightHand[1]>j.hips[1]+.22)
      assert(j.rightHand[0]<j.head[0]-.08)
      for(const s of ['left','right'])assert(distance(j[s+'Foot'],relax.joints[s+'Foot'])<1e-5)
    }
    const amplitude=distance(snapshots['Wave-A'].joints.rightMiddleDistal,snapshots['Wave-B'].joints.rightMiddleDistal)
    assert(amplitude>.04,'Too little movement '+amplitude)
    await camera(1.48)
    assert.deepEqual((await read()).joints,snapshots['Wave-A'].joints)
    await mouth('smile')
    await eyes('wink')
    await camera(1.48)
    assert.deepEqual((await read()).joints,snapshots['Wave-A'].joints)
    assert.deepEqual(await weights(),expected('smile','wink'))
    await crop('Wave-Smile-Wink')
    for(const yaw of [-56,44,86,167]){
      await camera(1.48,yaw)
      await crop('Wave-View'+(yaw<0?'':'-')+yaw)
    }
    await eyes('open')
    await mouth('smile')
    const physics=Number((await data()).joints)
    assert(physics>0,'No active spring joints')
    {
      assert.equal(report.tipVsFixed.length,5,'One or more hair chains missing')
      const peak=report.tipVsFixed.reduce((a,b)=>a.mm>=b.mm?a:b)
      assert(peak.mm>0 && report.tipRelativeUpperChest.length===report.tipVsFixed.length)
      await camera(peak.frame/60,26,'face')
      const on=await page.locator('canvas').screenshot()
      await crop('Spring-On')
      await click('#hair')
      const off=await page.locator('canvas').screenshot()
      await crop('Spring-Off')
      assert(!on.equals(off),'Physics difference not visible at sample')
      await click('#hair')
    }
    await mode('Relax')
    assert.deepEqual((await read()).joints,relax.joints)
    const before=await data()
    await click('#plus')
    assert(Number((await data()).zoom)>Number(before.zoom))
    await click('#minus')
    await click('#turn')
    await page.waitForFunction(()=>Math.abs(Number(document.body.dataset.angle))>1)
    await click('#turn')
    await click('#reset')
    const drag=async ()=>{
      await page.mouse.move(488,390)
      await page.mouse.down()
      await page.mouse.move(630,398,{steps:6})
      await page.mouse.up()
    }
    await drag()
    assert.notEqual((await data()).angle,'0')
    await click('#reset')
    await click('#pan')
    await drag()
    assert.equal((await data()).angle,'0')
    await click('#reset')
    for(const [width,height] of [[1280,850],[960,700],[781,570],[790,799],[810,580],[821,500],[820,390],[568,320],[561,776],[492,776],[390,844],[320,554],[375,658]]){
      await inspect({width,height})
      if(width===390||width===820)await shot(width===390?'Mobile':'Landscape')
      if(width===390){
        await lens('face')
        await eyes('closed')
        await mouth('smile')
        assert.deepEqual(await weights(),expected('smile','closed'))
        await shot('Mobile-Face')
        await lens('front')
        await mouth('smile')
        await eyes('open')
      }
    }
    assert.deepEqual(requests,[])
    assert.deepEqual(errs,[])
    const result={browser:browser.version(),offline:true,model:manifest.model,html:manifest.html,height,handTravel:amplitude,joints:physics,springSwingDeg:swing,snapshots,trace:report,expressions,autoBlink,requests,errors:errs}
    fs.writeFileSync(file('qa.json'),JSON.stringify(result,null,2)+'\n')
    console.log('Offline checks OK',height,amplitude,physics,swing)
  }finally{
    await browser.close()
  }
}
