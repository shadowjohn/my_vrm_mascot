// Rebuild the standalone viewer from the checked-in VRM, then open it offline.
const fs=require('node:fs')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const {createHash}=require('node:crypto')
const {execFileSync}=require('node:child_process')
const assert=require('node:assert/strict')
const {skeleton,bake}=require('./motions.cjs')
const root=path.resolve(__dirname,'../../..')
const deps=path.join(root,'skills/vrm-animation-director/scripts/node_modules')
const target=path.join(root,'output/rebuild-abao-v2.1')
const out=file=>path.join(target,file)
const source=path.join(root,'models/abao-tall-v2.1.vrm')
// Git may check out the template with CRLF on Windows.
const read=file=>fs.readFileSync(file,'utf8').replace(/\r\n/g,'\n')
const hash=b=>createHash('sha256').update(b).digest('hex')

function topo(){
  let result=''
  for(let i=0;i<14;i++){
    let line=''
    for(let j=0;j<180;j++){
      const t=j*Math.PI/90
      const r=(75+i*22)*(1+.147*Math.cos(4*t-.08*i)+.1*Math.sin(6*t)+.034*Math.cos(9*t))
      line+=(j?'L':'M')+(r*Math.cos(t)*1.24).toFixed(1)+' '+(r*Math.sin(t)*.83).toFixed(1)
    }
    result+='<path d="'+line+'Z"'+(i%4===0?' stroke-width="2"':'')+'/>'
  }
  return result
}

function parse(b){
  assert.equal(b.toString('ascii',0,4),'glTF')
  assert.equal(b.readUInt32LE(4),2)
  assert.equal(b.readUInt32LE(8),b.length)
  const doc=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)))
  assert.equal(doc.extensions?.VRMC_vrm?.specVersion,'1.0')
  assert([...(doc.images||[]),...(doc.buffers||[])].every(x=>!x.uri||x.uri.startsWith('data:')))
  assert.equal(doc.extensions.VRMC_vrm.meta.name,'阿寶 • Multiview')
  return doc
}

async function main(){
  const T=await import(pathToFileURL(path.join(deps,'three/build/three.module.js')).href)
  const esbuild=require(path.join(root,'output/tall-tools/node_modules/esbuild'))
  assert.equal(esbuild.version,'0.28.2','Use the pinned esbuild to reproduce the release HTML')
  const code=esbuild.buildSync({
    entryPoints:[path.join(__dirname,'stage.mjs')],bundle:true,nodePaths:[deps],minify:true,write:false,format:'iife',
    target:'es2022',platform:'browser',legalComments:'inline'
  }).outputFiles[0].text
  const licenses=['three','@pixiv/three-vrm','@pixiv/three-vrm-animation']
    .map(k=>read(path.join(deps,k,'LICENSE'))).join('\n')
  const b=fs.readFileSync(source), doc=parse(b)
  const rig=skeleton(T,doc)
  fs.mkdirSync(target,{recursive:true})
  const htmlFile=out('Abao-Multiview.html')
  const manifest={model:hash(b),motion:{},meta:doc.extensions.VRMC_vrm.meta.name}
  const motion={}
  for(const id of ['Relax','Palms','Wave']){
    const file=out('Abao-'+id+'.vrma')
    const buf=bake(T,rig,id,'Abao')
    fs.writeFileSync(file,buf)
    execFileSync('python',['-B',path.join(root,'skills/chibi-vrm-from-art/scripts/check_pair.py'),source,file,'--require-fingers'],{stdio:'inherit'})
    manifest.motion[id]=hash(buf)
    motion[id]=buf.toString('base64')
  }
  const tokens={TITLE:'阿寶',CODE:'ABAO',TOPO:topo(),
    PAYLOAD:JSON.stringify({model:b.toString('base64'),motion}),
    SCRIPT:('/*!\n'+licenses+'\n*/\n'+code).replace(/<\/script/gi,'<\\/script')}
  const html=read(path.join(__dirname,'index.html')).replace(/__([A-Z]+)__/g,(_,k)=>{
    assert(k in tokens,k)
    return tokens[k]
  })
  assert.equal(hash(fs.readFileSync(source)),manifest.model)
  fs.writeFileSync(htmlFile,html)
  manifest.html=hash(html)
  fs.writeFileSync(out('manifest.json'),JSON.stringify(manifest,null,2)+'\n')
  console.log(htmlFile,manifest.html)
  await require('./check.cjs')({htmlFile,target,deps,manifest})
}
main().catch(e=>{console.error(e);process.exitCode=1})
