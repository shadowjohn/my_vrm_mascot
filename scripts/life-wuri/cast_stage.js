import * as T from 'three'
import { GLTFLoader } from 'GLTFLoader'

const $ = id => document.getElementById(id)
const cast = window.PEOPLE
const canvas = $('studio')
const phase = document.body.dataset
const views = { front: 0, threequarter: 35, side: 90, back: 180, face: 0 }
const shapes = { slim: '纖瘦', regular: '適中', round: '圓潤' }
const pad = n => String(n).padStart(2, '0')
const options = [...document.querySelectorAll('[data-look]')]
const angles = [...document.querySelectorAll('[data-view]')]
const mark = (button, active) => button.setAttribute('aria-pressed', String(active))

// A classic local script works in file:// without cross-origin fetch or a web server.
// Resolve only the script executing this call, even if two requests share a key.
window.castData = (key, encoded) => document.currentScript?.receive?.(key, encoded)
function loadScript(key) {
  return new Promise((resolve, reject) => {
    const tag = document.createElement('script')
    const fail = () => reject(Error('Cannot load outfit ' + key))
    let payload
    tag.receive = (id, encoded) => { if (id === key) payload = encoded }
    tag.onerror = () => { tag.remove(); fail() }
    tag.onload = () => { tag.remove(); payload ? resolve(payload) : fail() }
    tag.src = 'assets/' + key + '.js'
    document.head.append(tag)
  })
}

function dispose(rig) {
  if (!rig) return
  const resources = new Set()
  rig.removeFromParent()
  rig.traverse(obj => {
    if (!obj.isMesh) return
    resources.add(obj.geometry)
    if (obj.skeleton) resources.add(obj.skeleton)
    for (const mat of [obj.material].flat()) {
      resources.add(mat)
      for (const v of Object.values(mat)) if (v?.isTexture) resources.add(v)
    }
  })
  resources.forEach(res => res.dispose())
}

function studio() {
  const renderer = new T.WebGLRenderer({ canvas, alpha: true, antialias: true })
  const scene = new T.Scene(), pivot = new T.Group()
  const camera = new T.OrthographicCamera(-1, 1, 1, -1, .01, 50)
  const key = new T.DirectionalLight(0xfff6eb, 1.75)
  const edge = new T.DirectionalLight(0xfff5d8, 1.55)
  key.position.set(-3.6, 5.5, 5)
  edge.position.set(4, 3, -4)
  scene.add(pivot, key, edge, new T.HemisphereLight(0xfffcf8, 0xffe9da, 1.82))

  const tile = document.createElement('canvas')
  tile.width = tile.height = 128
  const ctx = tile.getContext('2d')
  const gradient = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  gradient.addColorStop(0, '#433922')
  gradient.addColorStop(.36, '#53462b9f')
  gradient.addColorStop(1, '#54452b00')
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, 128, 128)
  const map = new T.CanvasTexture(tile)
  map.colorSpace = T.SRGBColorSpace
  function shadow(width, opacity) {
    const plane = new T.Mesh(new T.PlaneGeometry(width, width * .19),
      new T.MeshBasicMaterial({ map, opacity, transparent: true, depthWrite: false }))
    scene.add(plane)
    return plane
  }
  const haze = shadow(.94, .12)
  const feet = [shadow(.29, .33), shadow(.29, .33)]
  let actor, view = 'front', focus = false, angle = 0

  function paint() {
    if (!actor) return
    const { size, box, ankles } = actor
    const W = Math.max(1, canvas.clientWidth), H = Math.max(1, canvas.clientHeight)
    const h = size.y
    const scale = focus ? Math.min(H / (h * .335), W * .9 / (h * .235))
      : Math.min(H * .91 / h, W * .90 / Math.hypot(size.x, size.z))
    camera.position.set(0, box.max.y - h * (focus ? .156 : .5), 6)
    camera.left = -W / (2 * scale)
    camera.right = -camera.left
    camera.top = H / (2 * scale)
    camera.bottom = -camera.top
    camera.updateProjectionMatrix()
    pivot.rotation.y = -angle * Math.PI / 180
    pivot.updateMatrixWorld(true)
    haze.position.y = box.min.y
    ankles.forEach((ankle, i) => {
      const at = ankle.clone()
      at.z += .04 * h
      at.applyMatrix4(pivot.matrixWorld)
      feet[i].position.set(at.x, box.min.y, at.z - .02)
    })
    renderer.render(scene, camera)
    $('angle').textContent = ((Math.round(angle) % 360 + 360) % 360) + '°'
    angles.forEach(b => mark(b, view === b.dataset.view))
    phase.view = view
  }
  function resize() {
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2.5))
    renderer.setSize(Math.max(1, canvas.clientWidth), Math.max(1, canvas.clientHeight), false)
    paint()
  }
  function set(v) {
    view = v
    angle = views[v]
    focus = v === 'face'
    paint()
  }
  function turn(delta) {
    view = focus ? 'face' : 'custom'
    angle += delta
    paint()
  }
  angles.forEach(b => b.onclick = () => set(b.dataset.view))
  canvas.onkeydown = e => {
    if (!['ArrowLeft', 'ArrowRight', 'Home'].includes(e.key)) return
    e.preventDefault()
    if (e.key === 'Home') set('front')
    else turn((e.key === 'ArrowLeft' ? -1 : 1) * (e.shiftKey ? 1 : 10))
  }
  let start = null
  canvas.onpointerdown = e => {
    if (!e.isPrimary || e.button !== 0) return
    canvas.setPointerCapture(e.pointerId)
    start = e.clientX
  }
  canvas.onpointermove = e => {
    if (start === null || !canvas.hasPointerCapture(e.pointerId)) return
    turn((start - e.clientX) * 240 / Math.min(850, canvas.clientWidth))
    start = e.clientX
  }
  canvas.onlostpointercapture = () => { start = null }
  new ResizeObserver(resize).observe(canvas)
  resize()
  return file => {
    const rig = file.scene
    rig.updateMatrixWorld(true)
    rig.traverse(obj => {
      if (obj.isSkinnedMesh) obj.skeleton.update()
      if (obj.isMesh) obj.frustumCulled = false
    })
    const box = new T.Box3().setFromObject(rig, true)
    const size = box.getSize(new T.Vector3())
    if (!Number.isFinite(size.y) || size.y < .01) throw Error('Invalid actor bounds')
    const bones = file.parser.json.extensions.VRMC_vrm.humanoid.humanBones
    const ankles = ['leftFoot', 'rightFoot'].map(name => {
      const node = bones[name].node
      const joint = [...file.parser.associations].find(([, ref]) => ref.nodes === node)?.[0]
      if (!joint) throw Error('Missing ' + name)
      return joint.getWorldPosition(new T.Vector3())
    })
    dispose(actor?.rig)
    pivot.add(rig)
    actor = { rig, box, size, ankles }
    paint()
  }
}

function start() {
  if (!Array.isArray(cast) || cast.length === 0) throw Error('Missing people.js')
  const display = studio()
  const loader = new GLTFLoader()
  const looks = cast.map(p => p.look)
  const link = $('download')
  let current = 0, revision = 0
  const people = cast.map((p, i) => {
    const button = document.createElement('button')
    const head = document.createElement('img')
    head.alt = ''
    head.src = 'portraits/' + pad(p.id) + '.jpg'
    button.className = 'person'
    button.title = p.name + ' · ' + p.age + ' 歲 · ' + shapes[p.shape]
    button.append(head, p.name)
    button.onclick = () => choose(i)
    $('people').append(button)
    return button
  })
  async function choose(index, look = looks[index]) {
    const person = cast[index]
    const id = pad(person.id), key = id + '-' + look
    if (key === phase.actor && phase.ready === 'true') return
    const token = ++revision
    current = index
    looks[index] = look
    people.forEach((b, i) => mark(b, index === i))
    people[index].scrollIntoView({ block: 'nearest', inline: 'nearest' })
    options.forEach((b, i) => mark(b, i === look))
    $('ticket').textContent = id
    $('count').textContent = pad(index + 1) + ' / ' + pad(cast.length)
    $('name').textContent = person.name
    $('meta').textContent = [person.sex === 'F' ? '女' : '男', person.age + ' 歲',
      person.height + ' cm', shapes[person.shape]].join(' · ')
    phase.ready = 'loading'
    link.removeAttribute('href')
    link.setAttribute('aria-disabled', 'true')
    $('status').textContent = '換裝中…'
    $('status').hidden = false
    let file
    try {
      const data = await loadScript(key)
      if (token !== revision) return
      const binary = typeof Uint8Array.fromBase64 === 'function'
        ? Uint8Array.fromBase64(data) : Uint8Array.from(atob(data), c => c.charCodeAt(0))
      const stream = new Blob([binary]).stream().pipeThrough(new DecompressionStream('gzip'))
      const buffer = await new Response(stream).arrayBuffer()
      if (token !== revision) return
      file = await loader.parseAsync(buffer, '')
      if (token !== revision) return dispose(file.scene)
      display(file)
      link.href = 'vrm/' + key + '.vrm'
      link.download = id + '-' + person.name + '-' + options[look].textContent.trim() + '.vrm'
      link.removeAttribute('aria-disabled')
      $('status').hidden = true
      phase.actor = key
      phase.ready = 'true'
    } catch (error) {
      dispose(file?.scene)
      if (token !== revision) return
      phase.ready = 'error'
      $('status').textContent = '無法試穿，請檢查 assets/' + key + '.js 後再點一次。'
      console.error(error)
    }
  }
  options.forEach((b, i) => b.onclick = () => choose(current, i))
  $('prev').onclick = () => choose((current + cast.length - 1) % cast.length)
  $('next').onclick = () => choose((current + 1) % cast.length)
  choose(0)
}
try {
  start()
} catch (error) {
  phase.ready = 'error'
  $('status').textContent = '無法開啟試衣間，請確認資料夾完整並使用支援 WebGL 2 的瀏覽器。'
  console.error(error)
}
