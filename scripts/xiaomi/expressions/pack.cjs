const fs = require('node:fs')
const path = require('node:path')
const crypto = require('node:crypto')
const root = path.resolve(__dirname, '../../..')
const skills = path.join(root, 'skills')
const deps = path.join(skills, 'vrm-animation-director/scripts/node_modules')
const {buildSync} = require('../../../output/tall-tools/node_modules/esbuild')
const digest = b => crypto.createHash('sha256').update(b).digest('hex')
const hashes = {}
function read(name) {
  const buf = fs.readFileSync(path.resolve(root, name))
  hashes[name] = digest(buf)
  return buf
}
const model = read('models/xiaomi-tall-v10.vrm')
const gltf = JSON.parse(model.subarray(20, 20 + model.readUInt32LE(12)).toString('utf8'))
const presets = gltf.extensions.VRMC_vrm.expressions?.preset
for (const key of ['relaxed', 'surprised', 'blink', 'blinkLeft', 'blinkRight']) {
  const e = presets?.[key]
  if (!e?.isBinary || !(e.textureTransformBinds?.length || e.morphTargetBinds?.length || e.materialColorBinds?.length))
    throw Error('Expected a bound binary expression for '+key)
}
const data = {
  avatar: model.toString('base64'),
  pose: read('motions/poses/standing/xiaomi-tall-relax.vrma').toString('base64'),
  audio: read('docs/xiaomi/Pawstep/Dance.wav').toString('base64'),
}
const bundle = buildSync({
  entryPoints:[path.join(__dirname,'play.mjs')],bundle:true,format:'iife',target:'es2022',platform:'browser',
  write:false,minify:true,legalComments:'inline',
  // Preserve the production template's feature flag for byte-identical V10 builds.
  define:{__LAYOUT_ONLY__:'false'},
  alias:{'@3wa/actor':path.join(skills,'vrm-character-animation/scripts/cast.js')},nodePaths:[deps],
})
const code = bundle.outputFiles[0].text
const license = ['three','@pixiv/three-vrm','@pixiv/three-vrm-animation']
  .map(x => fs.readFileSync(path.join(deps,x,'LICENSE'),'utf8')).join('\n')
const html = read('scripts/xiaomi/expressions/play.html').toString('utf8').replace(/\r\n/g,'\n')
const all = html+'<script>window.tape='+JSON.stringify(data)+';</script><script>'+code.replace(/<\/script/gi,'<\\/script')+'</script><!-- '+license.replace(/-->/g,'-- >')+' --></body></html>'
const dir = path.join(root,'output','rebuild-xiaomi-v10')
fs.mkdirSync(dir,{recursive:true})
for (const name of ['dance.mjs','dance-motion.mjs','step.mjs']) read('scripts/xiaomi/pawstep/'+name)
for (const name of ['play.mjs','pack.cjs']) read('scripts/xiaomi/expressions/'+name)
for (const name of ['cast.js','pose.js']) read('skills/vrm-character-animation/scripts/'+name)
const out = path.join(dir,'Xiaomi-Pawstep.html')
fs.writeFileSync(out,all)
fs.writeFileSync(path.join(dir,'manifest.json'),JSON.stringify({
  inputs:hashes,html:digest(all),bytes:Buffer.byteLength(all),
},null,2)+'\n')
console.log(path.relative(root,out),Buffer.byteLength(all),digest(all))
