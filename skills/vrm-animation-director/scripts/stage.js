import * as T from 'three'

// Curves use absolute seconds so a preview matches the encoded frame at the same time.
export const ease = (start, end, t) => T.MathUtils.smoothstep(t, start, end)
export const pulse = (a, b, c, d, t) => ease(a, b, t) * (1 - ease(c, d, t))

export function stage(width, height) {
  const scene = new T.Scene()
  scene.background = new T.Color(0xfff2db)
  scene.fog = new T.Fog(0xfff2db, 5, 14)
  const camera = new T.PerspectiveCamera(32, width / height, 0.04, 60)
  camera.position.set(0, 1.28, 3.6)
  camera.lookAt(0, 0.8, 0)
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  renderer.setSize(width, height, false)
  const key = new T.DirectionalLight(0xfff5e7, 1.75)
  const rim = new T.DirectionalLight(0xffefdc, 1.12)
  key.position.set(-3, 5, 5)
  rim.position.set(3, 1, -4)
  scene.add(key, rim, new T.HemisphereLight(0xfffbf7, 0xfcefff, 1.85))

  function box(color, x, y, z, w, h, depth) {
    const mesh = new T.Mesh(new T.BoxGeometry(w, h, depth), new T.MeshLambertMaterial({ color }))
    mesh.position.set(x, y, z)
    scene.add(mesh)
    return mesh
  }
  box(0xf6d6b6, 0, -0.04, 0, 44, 0.08, 32)
  // Soft ground reference. Keep its centre at floor level even during a leap.
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 128
  const ctx = canvas.getContext('2d')
  const shade = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  shade.addColorStop(0, '#4a2545aa')
  shade.addColorStop(1, '#4a254500')
  ctx.fillStyle = shade
  ctx.fillRect(0, 0, 128, 128)
  const map = new T.CanvasTexture(canvas)
  const actors = []
  function add(actor) {
    const shadow = new T.Mesh(new T.PlaneGeometry(1.25, 0.65),
      new T.MeshBasicMaterial({ map, transparent: true, depthWrite: false }))
    shadow.rotation.x = -Math.PI / 2
    scene.add(actor.root, shadow)
    actors.push({ actor, shadow })
  }
  function draw() {
    for (const { actor, shadow } of actors) {
      const { x, y, z } = actor.root.position
      shadow.position.set(x, 0.006, z)
      shadow.material.opacity = 0.83 / (1 + Math.max(0, y) * 3)
      shadow.visible = actor.root.visible
      shadow.scale.setScalar(actor.root.scale.y * actor.height / 1.4)
    }
    renderer.render(scene, camera)
    return renderer.domElement
  }
  return { scene, camera, box, add, draw }
}
