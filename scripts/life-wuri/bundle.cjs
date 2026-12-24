// Native import map, no web server or CDN. Keep every dependency and asset pinned locally.
const fs=require('node:fs'), path=require('node:path')
const root=path.resolve(__dirname,'../..')
const deps=path.join(root,'skills/vrm-animation-director/scripts/node_modules')
const out=path.join(root,'output/life-wuri')
const read=f=>fs.readFileSync(f,'utf8').replace(/\r\n/g,'\n')
const modules={
  'three':'three/build/three.module.js',
  'three-core':'three/build/three.core.js',
  'GLTFLoader':'three/examples/jsm/loaders/GLTFLoader.js',
  'BufferGeometryUtils':'three/examples/jsm/utils/BufferGeometryUtils.js',
  'SkeletonUtils':'three/examples/jsm/utils/SkeletonUtils.js',
  '@pixiv/three-vrm':'@pixiv/three-vrm/lib/three-vrm.module.min.js',
}
function build(modelPath) {
  const imports={}
  for(const [id,file] of Object.entries(modules)){
    const js=read(path.join(deps,file))
      .replaceAll("'./three.core.js'","'three-core'")
      .replaceAll("'../utils/BufferGeometryUtils.js'","'BufferGeometryUtils'")
      .replaceAll("'../utils/SkeletonUtils.js'","'SkeletonUtils'")
    imports[id]='data:text/javascript;charset=utf-8;base64,'+Buffer.from(js).toString('base64')
  }
  const runtime=read(path.join(__dirname,'stage.js'))
  const licenses=['three','@pixiv/three-vrm'].map(lib=>read(path.join(deps,lib,'LICENSE'))).join('\n')
  const file=fs.readFileSync(modelPath)
  if(file.toString('ascii',0,4)!=='glTF'||file.readUInt32LE(8)!==file.length)throw Error('Invalid binary model')
  const doc=JSON.parse(file.toString('utf8',20,20+file.readUInt32LE(12)))
  if(doc.extensions?.VRMC_vrm?.specVersion!=='1.0')throw Error('Expected VRM 1.0')
  if([...(doc.images||[]),...(doc.buffers||[])].some(x=>x.uri&&!x.uri.startsWith('data:')))throw Error('Unbundled resource')
  const tokens={IMPORTS:JSON.stringify({imports}),MODEL:file.toString('base64'),
    SCRIPT:('/*!\n'+licenses+'\n*/\n'+runtime).replace(/<\/script/gi,'<\\/script')}
  return read(path.join(__dirname,'viewer.html')).replace(/__([A-Z]+)__/g,(_,k)=>tokens[k])
}
module.exports={build}
if(require.main===module){
  const html=build(path.join(out,'xiaohe.vrm'))
  fs.writeFileSync(path.join(out,'index.html'),html)
  console.log('output/life-wuri/index.html',Buffer.byteLength(html),'bytes')
}
