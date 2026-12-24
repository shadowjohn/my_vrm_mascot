// Run from the mascot project with node scripts/life-wuri/views.cjs [--gray].
// All requests are answered from a fixed map. No server or network access.
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const { parseArgs } = require('node:util')
const root = path.resolve(__dirname, '../..')
const out = path.join(root, 'output/life-wuri')
const deps = path.join(root, 'skills/vrm-animation-director/scripts/node_modules')
const { chromium } = require(path.join(deps, 'playwright'))
const { values } = parseArgs({ options: {
  gray: { type: 'boolean' },
  browser: { type: 'string', default: 'chrome' },
  smoke: { type: 'boolean' },
} })
const avatar = values.smoke ? path.join(root, 'models/mswei-tall-show.vrm') : path.join(out, 'xiaohe.vrm')

async function main() {
  const buffer = fs.readFileSync(avatar)
  if (buffer.toString('ascii', 0, 4) !== 'glTF' || buffer.readUInt32LE(8) !== buffer.length)
    throw Error('Invalid VRM binary')
  const doc = JSON.parse(buffer.toString('utf8', 20, 20 + buffer.readUInt32LE(12)))
  if (doc.extensions?.VRMC_vrm?.specVersion !== '1.0') throw Error('Expected VRM 1.0')
  const modules = [
    'build/three.module.js', 'build/three.core.js',
    'examples/jsm/loaders/GLTFLoader.js',
    'examples/jsm/utils/BufferGeometryUtils.js', 'examples/jsm/utils/SkeletonUtils.js',
  ]
  const origin = 'http://wuri.invalid'
  const browser = await chromium.launch({ channel: values.browser, headless: true, args: ['--enable-unsafe-swiftshader'] })
  try {
    const page = await browser.newPage({ serviceWorkers: 'block' })
    const errors = []
    page.on('pageerror', e => errors.push(e.message))
    await page.route('**/*', route => {
      const url = new URL(route.request().url())
      if (url.origin !== origin) return route.abort()
      if (url.pathname === '/') return route.fulfill({ contentType: 'text/html', body:
        '<!doctype html><link rel="icon" href="data:,"><script type="importmap">' +
        '{"imports":{"three":"/build/three.module.js"}}</script>' })
      if (url.pathname === '/actor.vrm') return route.fulfill({ contentType: 'model/gltf-binary', body: buffer })
      const file = url.pathname.slice(1)
      if (!modules.includes(file)) return route.abort()
      return route.fulfill({ path: path.join(deps, 'three', file), contentType: 'text/javascript' })
    })
    await page.goto(origin)
    const info = await page.evaluate(async () => {
      const T = await import('three')
      const { GLTFLoader } = await import('/examples/jsm/loaders/GLTFLoader.js')
      // Load raw glTF so no retargeter, expression or secondary motion alters the rest skeleton.
      const { scene: actor } = await new GLTFLoader().loadAsync('/actor.vrm')
      const scene = new T.Scene()
      const renderer = new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true })
      renderer.outputColorSpace = T.SRGBColorSpace
      renderer.setClearColor(0, 0)
      renderer.setSize(2304, 2304, false)
      renderer.shadowMap.enabled = true
      renderer.shadowMap.type = T.PCFShadowMap
      const clay = new T.MeshStandardMaterial({ color: 0xbebebe, roughness: 0.92, side: T.DoubleSide })
      scene.add(actor)
      actor.updateMatrixWorld(true)
      actor.traverse(obj => {
        if (obj.isSkinnedMesh) obj.skeleton.update()
        if (obj.isMesh) obj.castShadow = obj.receiveShadow = true
      })
      const box = new T.Box3().setFromObject(actor, true)
      const mid = box.getCenter(new T.Vector3())
      const extent = box.getSize(new T.Vector3())
      // One physical scale and shared centreline for all three projections.
      const span = Math.max(extent.x, extent.y, extent.z) / .89
      if (!(span > 0 && Number.isFinite(span))) throw Error('Invalid size')
      const rig = new T.Group()
      rig.position.copy(mid)
      scene.add(rig)
      rig.add(new T.HemisphereLight(0xfffcf8, 0xdad6d9, 1.35))
      function light(color, power, x, y, z) {
        const lamp = new T.DirectionalLight(color, power)
        lamp.position.set(x, y, z)
        rig.add(lamp, lamp.target)
        return lamp
      }
      const key = light(0xfff3e7, 1.85, -2.5, 3.3, 4.3)
      key.castShadow = true
      key.shadow.mapSize.set(2048, 2048)
      Object.assign(key.shadow.camera, { left: -span, right: span, bottom: -span, top: span, near: .5, far: 9 })
      key.shadow.camera.updateProjectionMatrix()
      Object.assign(key.shadow, { intensity: .32, normalBias: .00135, bias: -.00004, radius: 3 })
      light(0xd5e9ff, .70, 3, .9, 2.3)
      light(0xfff5ee, 1.20, 2.5, 3.4, -3.7)
      const shots = {
        front: [0, mid, span], side: [Math.PI / 2, mid, span], back: [Math.PI, mid, span],
        face: [0, new T.Vector3(0, 1.47, 0), .41],
        hand: [0, new T.Vector3(.75, 1.266, 0), .255],
      }
      window.shot = ({ view, gray }) => {
        const [angle, target, size] = shots[view]
        // From +X the subject's left side is visible and +Z points to image left.
        const camera = new T.OrthographicCamera(-size/2, size/2, size/2, -size/2, .1, 10)
        camera.position.set(Math.sin(angle)*4, 0, Math.cos(angle)*4).add(target)
        camera.lookAt(target)
        rig.rotation.y = angle
        scene.overrideMaterial = gray ? clay : null
        renderer.render(scene, camera)
        const context = renderer.getContext()
        if (context.isContextLost() || !renderer.info.render.triangles) throw Error('Empty render')
        return renderer.domElement.toDataURL('image/png').split(',')[1]
      }
      return { mid: mid.toArray(), extent: extent.toArray(), span }
    })
    console.log(path.basename(avatar), info)
    const views = ['front', 'side', 'back']
    for (const gray of values.gray ? [false, true] : [false]) {
      for (const view of gray ? views : [...views, 'face', 'hand']) {
        const png = Buffer.from(await page.evaluate(opts => window.shot(opts), { view, gray }), 'base64')
        if (errors.length) throw Error(errors.join('\n'))
        if (png.toString('ascii', 1, 4) !== 'PNG' || png.readUInt32BE(16) !== 2304 ||
            png.readUInt32BE(20) !== 2304 || png[25] !== 6)
          throw Error('Expected RGBA PNG, 2304 x 2304')
        const folder = views.includes(view) ? path.join(out, gray ? 'shape-gray' : 'shape') : out
        if (!values.smoke) {
          fs.mkdirSync(folder, { recursive: true })
          fs.writeFileSync(path.join(folder, view + '.png'), png)
        }
        console.log(gray ? 'clay' : 'color', view, png.length)
      }
    }
  } finally { await browser.close() }
}
main().catch(err => { console.error(err); process.exitCode = 1 })
