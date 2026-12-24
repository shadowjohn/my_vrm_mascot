// Contact sheets of the actual neutral pose renders for inspection.
const {chromium}=require('../../skills/vrm-animation-director/scripts/node_modules/playwright')
const fs=require('node:fs')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const out=path.resolve(__dirname,'../../output/life-wuri/cast')
const people=JSON.parse(fs.readFileSync(path.join(out,'people.js'),'utf8').split('=')[1].split(';')[0])
const d2=id=>('0'+id).slice(-2)
const looks=['針織開襟','條紋短袖','連帽運動','襯衫背心']
async function main(){
 const browser=await chromium.launch({channel:'chrome'})
 try{
  const page=await browser.newPage()
  // Local portraits and labels only.
  for(const kind of ['roster','portrait',0,1,2,3,'side','back']){
   const head=kind==='portrait', overview=kind==='roster'
   const size=head?202:262
   const markup=people.map(p=>{
    const id=d2(p.id),look=typeof kind==='number'?kind:p.look
    const extra=kind==='side'||kind==='back'
    const url=extra?'shape/'+id+'/'+kind+'.png':head?'portraits/'+id+'.jpg':'thumbs/'+id+'-'+look+'.png'
    return '<article><img src="'+url+'"><footer><b><small>'+id+'</small> '+p.name+'</b><span>'+p.age+' 歲　'+p.height+' cm</span></footer></article>'
   }).join('')
   await page.setViewportSize({width:size*5+92,height:4*(size+54)+132})
   fs.writeFileSync(path.join(out,(typeof kind==='number'?'look-':'')+kind+'.html'),'<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:26px;background:#eeeae1;color:#203f3a;font-family:"Microsoft Jhenghei",sans-serif}main{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}article{border-radius:14px;overflow:hidden;background:#fffcf6}header,footer{display:flex;align-items:center;justify-content:space-between}header{height:65px;padding-bottom:14px}h1{font-size:26px;letter-spacing:2px}span{font-size:13px;color:#685f53;font-weight:500}small{color:#b95d3b;font:13px monospace}img{display:block;width:100%;aspect-ratio:1}footer{padding:8px 12px 10px 12px;font-size:17px}</style><header><h1>烏日候車室　·　'+(overview?'日常旅客':head?'旅客名冊':kind==='side'?'左側':kind==='back'?'背面':looks[kind])+'</h1><span>WURI　 /　 LIFE　　 20 人　×　4 套</span></header><main>'+markup+'</main>')
   await page.goto(pathToFileURL(path.join(out,(typeof kind==="number"?"look-":"")+kind+".html")).href)
   await page.evaluate(async()=>{await Promise.all(Array.from(document.images,i=>i.decode()));await document.fonts.ready})
   await page.screenshot({path:path.join(out,typeof kind==='number'?'look-'+kind+'.jpg':kind+'.jpg'),quality:94})
  }
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
