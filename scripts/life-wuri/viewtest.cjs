// Build with node scripts/life-wuri/bundle.cjs first. Pass --sample for an in-memory smoke test.
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url')
const root=path.resolve(__dirname,'../..')
const {chromium}=require(path.join(root,'skills/vrm-animation-director/scripts/node_modules/playwright'))
const assert=require('node:assert/strict')
const out=path.join(root,'output/life-wuri')
const sample=process.argv.includes('--sample')
const exe=process.env.CHROME_PATH||[
  path.join(process.env.PROGRAMFILES||'C:/Program Files','Google/Chrome/Application/chrome.exe'),
  path.join(process.env.LOCALAPPDATA||'', 'ms-playwright/chromium-1223/chrome-win64/chrome.exe'),
].find(p=>fs.existsSync(p))
async function test(){
  const browser=await chromium.launch({executablePath:exe,headless:true,args:['--disable-background-networking','--enable-unsafe-swiftshader']})
  try{
    const p=await browser.newPage({viewport:{width:1440,height:1080}})
    const errors=[]
    p.on('pageerror',e=>errors.push(e.message.slice(0,240)))
    p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,180))})
    await p.route(/^https?:/,r=>{errors.push('External HTTP request');return r.abort()})
    if(sample)await p.setContent(require('./bundle.cjs').build(path.join(root,'models/mswei-tall-v1.vrm')))
    else await p.goto(pathToFileURL(path.join(out,'index.html')).href)
    try{await p.waitForFunction(()=>!!document.body.dataset.ready,null,{timeout:20000})}catch(e){throw Error(errors.join(' / ')||e.message)}
    for(const view of ['front','threequarter','side','back','face','phone']){
      if(view==='phone')await p.setViewportSize({width:390,height:844})
      const dest=view==='phone'?'front':view
      await p.locator('button[data-view="'+dest+'"]').click()
      const info=await p.evaluate(()=>[document.body.dataset.ready,document.body.dataset.view,document.documentElement.scrollWidth-innerWidth])
      assert.deepEqual(info,['true',dest,0])
      if(!sample)await p.screenshot({path:path.join(out,'viewer-'+view+'.png')})
      console.log(view,info)
    }
    await p.mouse.move(120,340);await p.mouse.down();await p.mouse.move(180,340);await p.mouse.up()
    assert.equal(await p.locator('body').getAttribute('data-view'),'custom')
    await p.locator('#restore').click()
    assert.equal(await p.locator('body').getAttribute('data-view'),'front')
    assert.deepEqual(errors,[])
  }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1})
