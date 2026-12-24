// Only scripts are inlined. A chosen outfit is loaded separately from assets/ on demand.
const fs = require('node:fs')
const path = require('node:path')
const root = path.resolve(__dirname, '../..')
const three = path.join(root, 'skills/vrm-animation-director/scripts/node_modules/three')
const read = f => fs.readFileSync(f, 'utf8').replace(/\r\n/g, '\n')
function build() {
  const imports = {}
  for (const [id, file] of Object.entries({
    'three': 'build/three.module.js',
    'three-core': 'build/three.core.js',
    GLTFLoader: 'examples/jsm/loaders/GLTFLoader.js',
    BufferGeometryUtils: 'examples/jsm/utils/BufferGeometryUtils.js',
    SkeletonUtils: 'examples/jsm/utils/SkeletonUtils.js',
  })) {
    const js = read(path.join(three, file))
      .replaceAll("'./three.core.js'", "'three-core'")
      .replaceAll("'../utils/BufferGeometryUtils.js'", "'BufferGeometryUtils'")
      .replaceAll("'../utils/SkeletonUtils.js'", "'SkeletonUtils'")
    imports[id] = 'data:text/javascript;charset=utf-8;base64,' + Buffer.from(js).toString('base64')
  }
  const license = read(path.join(three, 'LICENSE'))
  const runtime = read(path.join(__dirname, 'cast_stage.js'))
  const tokens = {
    IMPORTS: JSON.stringify({ imports }),
    SCRIPT: ('/*!\n' + license + '\n*/\n' + runtime).replace(/<\/script/gi, '<\\/script')
  }
  return read(path.join(__dirname, 'cast.html')).replace(/__([A-Z]+)__/g, (_, k) => tokens[k])
}
module.exports = { build }
if (require.main === module) {
  const out = path.join(root, 'output/life-wuri/cast')
  fs.mkdirSync(out, { recursive: true })
  const html = build()
  fs.writeFileSync(path.join(out, 'index.html'), html)
  console.log('output/life-wuri/cast/index.html', Buffer.byteLength(html), 'bytes')
}
