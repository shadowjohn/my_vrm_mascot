// Rebuild the standalone viewer and compare its bytes with the checked-in release.
const fs=require('node:fs')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const {createHash}=require('node:crypto')
const {execFileSync}=require('node:child_process')
const assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../..')
const deps=path.join(root,'skills/vrm-animation-director/scripts/node_modules')
// Keep paths allowlisted and pose offsets independent between characters.
const cast={
  Hayama:   ['hayama','羽山','HAYAMA'],
  Xiaohei:  ['xiaohei','小黑','XIAO HEI','293232','466867','dce5e2','f1f6f4','b9dacc'],
  Zhengwei: ['zhengwei','正偉','ZHENG WEI','8b2b27','9a4734','efdbd5','fcf4ee','f7ca8d'],
  Damin:    ['damin','大閔','DA MIN','76400f','79512b','f6e4be','fff9ea','ffce63'],
  Xiaomin:  ['xiaomin','小閔','XIAO MIN','12504f','25716c','d5e9e1','f0f8f5','a2dcc5'],
  Second:   ['second','二世','SECOND','135575','2b5c7a','d8eaf0','f0f8fa','ffcb71'],
  SecondOne:['second-one','二世之一','SECOND ONE','512d75','67478c','e1dbef','faf7ff','ffdb72'],
}
// Git may check out the template with CRLF on Windows.
const read=file=>fs.readFileSync(file,'utf8').replace(/\r\n/g,'\n')
const hash=b=>createHash('sha256').update(b).digest('hex')

function parse(b,title,name){
  assert.equal(b.toString('ascii',0,4),'glTF')
  assert.equal(b.readUInt32LE(4),2)
  assert.equal(b.readUInt32LE(8),b.length)
  const doc=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)))
  assert.equal(doc.extensions?.VRMC_vrm?.specVersion,'1.0')
  assert([...(doc.images||[]),...(doc.buffers||[])].every(x=>!x.uri||x.uri.startsWith('data:')))
  assert(doc.extensions.VRMC_vrm.meta.name.split(' •')[0]===title || doc.extensions.VRMC_vrm.meta.name.split(' •')[0]===name,'Wrong avatar: '+doc.extensions.VRMC_vrm.meta.name)
  return doc
}

async function build(name){
  const [slug,title,codeName,ink,accent,edge,tint,silver]=cast[name]
  const profile=path.join(__dirname,name==='Hayama'?'hayama':'six')
  const {skeleton,bake}=require(path.join(profile,'motions.cjs'))
  const target=path.join(root,'output','rebuild-tall-cast-v1',name)
  const out=file=>path.join(target,file)
  const source=path.join(root,'models',slug+'-tall-v1.vrm')
  const T=await import(pathToFileURL(path.join(deps,'three/build/three.module.js')).href)
  const esbuild=require(path.join(root,'output/tall-tools/node_modules/esbuild'))
  assert.equal(esbuild.version,'0.28.2','Use the pinned esbuild to reproduce the release HTML')
  const code=esbuild.buildSync({
    entryPoints:[path.join(profile,'stage.mjs')],bundle:true,nodePaths:[deps],minify:true,write:false,format:'iife',
    target:'es2022',platform:'browser',legalComments:'inline'
  }).outputFiles[0].text
  const licenses=['three','@pixiv/three-vrm','@pixiv/three-vrm-animation']
    .map(k=>read(path.join(deps,k,'LICENSE'))).join('\n')
  const b=fs.readFileSync(source), doc=parse(b,title,name)
  const rig=skeleton(T,doc)
  fs.mkdirSync(target,{recursive:true})
  const htmlFile=out(name+'-Multiview.html')
  const manifest={model:hash(b),motion:{},meta:doc.extensions.VRMC_vrm.meta.name}
  const motion={}
  const actions=name==='Hayama'?['Relax','Palms','Wave']:['Relax','Palms']
  for(const id of actions){
    const file=out(name+'-'+id+'.vrma')
    const buf=bake(T,rig,id,name)
    fs.writeFileSync(file,buf)
    execFileSync('python',['-B',path.join(root,'skills/chibi-vrm-from-art/scripts/check_pair.py'),source,file,'--require-fingers'],{stdio:'inherit'})
    manifest.motion[id]=hash(buf)
    const dir=id==='Wave'?'gestures':'poses/standing'
    const release=path.join(root,'motions',dir,slug+'-tall-'+id.toLowerCase()+'.vrma')
    assert.equal(manifest.motion[id],hash(fs.readFileSync(release)),release)
    motion[id]=buf.toString('base64')
  }
  const tokens={TITLE:title,CODE:codeName,INK:ink,ACCENT:accent,EDGE:edge,TINT:tint,SILVER:silver,
    PAYLOAD:JSON.stringify({model:b.toString('base64'),motion}),
    SCRIPT:('/*!\n'+licenses+'\n*/\n'+code).replace(/<\/script/gi,'<\\/script')}
  const physicsTitle={Xiaohei:'斜背包擺動',Zhengwei:'相機擺動'}[name] || '髮型物理'
  const html=read(path.join(profile,'index.html')).replaceAll('髮型物理',physicsTitle).replace(/__([A-Z]+)__/g,(_,k)=>{
    assert(k in tokens,k)
    return tokens[k]
  })
  assert.equal(hash(fs.readFileSync(source)),manifest.model)
  fs.writeFileSync(htmlFile,html)
  manifest.html=hash(html)
  fs.writeFileSync(out('manifest.json'),JSON.stringify(manifest,null,2)+'\n')
  const release=path.join(root,'docs/tall-cast-v1',name,path.basename(htmlFile))
  assert.equal(manifest.html,hash(fs.readFileSync(release)),release)
  console.log(name,actions.join(', '),manifest.html)
}
async function main(){
  const names=process.argv.slice(2)
  for(const name of names)assert(Object.hasOwn(cast,name),'Choose one of '+Object.keys(cast).join(', '))
  for(const name of names.length?names:Object.keys(cast))await build(name)
}
main().catch(e=>{console.error(e);process.exitCode=1})
