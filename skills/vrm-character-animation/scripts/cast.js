// Single shared Three.js module; restore each actor's actual VRMA before posing.
import { AnimationMixer, Box3, Group, LoopOnce, Vector3 } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import {
  VRMAnimationLoaderPlugin,
  VRMLookAtQuaternionProxy,
  createVRMAnimationClip,
} from '@pixiv/three-vrm-animation'
import { controller } from './pose.js'
const prop = /^(?:Cast\s*(?:Camera|Drink|Note|Pudding)|Camera.*Sling|XiaomiTablet|A7.*(?:Pencil|map))/i

const files = {
  Hayama: 'hayama-q-show',
  Abao: 'abao-map-v8',
  MsWei: 'mswei-q-show',
  Damin: 'damin-q-show',
  Xiaomin: 'xiaomin-q-show',
  Xiaohei: 'xiaohei-q-show',
  Zhengwei: 'zhengwei-q-show',
  Second: 'second-q-show',
  SecondOne: 'second-one-q-show',
  Xiaomi: 'xiaomi-idea',
}
const required = [
  'hips',
  'spine',
  'chest',
  'neck',
  'head',
  ...['left', 'right'].flatMap((side) =>
    ['Shoulder', 'UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot'].map(
      (bone) => side + bone,
    ),
  ),
]

export async function loadActor(name, options = {}) {
  if (typeof name !== 'string' || !name.trim()) throw Error('Expected a non-empty actor name')
  const file = Object.hasOwn(files, name) && files[name]
  if (!file && !(options.vrm && options.vrma))
    throw Error('Unknown actor ' + name + ', supply both options.vrm and options.vrma')
  const modelUrl = options.vrm ?? '/models/' + file + '.vrm'
  const poseUrl = options.vrma ?? '/motions/poses/standing/' + file + '.vrma'
  const [model, take] = await Promise.all([
    new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(modelUrl),
    new GLTFLoader().register((p) => new VRMAnimationLoaderPlugin(p)).loadAsync(poseUrl),
  ])
  const vrm = model.userData.vrm,
    motion = take.userData.vrmAnimations?.[0]
  if (!vrm || !motion) throw Error('Missing actor or pose ' + name)
  if (vrm.lookAt) {
    const proxy = new VRMLookAtQuaternionProxy(vrm.lookAt)
    proxy.name = 'VRMLookAtQuaternionProxy'
    vrm.scene.add(proxy)
  }
  const root = new Group()
  root.name = 'Q-' + name
  const stage = new Group()
  root.add(stage)
  stage.add(vrm.scene)
  root.updateMatrixWorld(true)
  const skinned = [],
    props = []
  vrm.scene.traverse((mesh) => {
    if (!mesh.isMesh) return
    skinned.push(mesh)
    mesh.frustumCulled = false
    let p = mesh
    for (; p && p !== vrm.scene; p = p.parent)
      if (prop.test(p.name)) {
        props.push(mesh)
        break
      }
  })
  const h = vrm.humanoid
  const joints = Object.fromEntries(
    Object.keys(h.humanBones).map((n) => [n, h.getNormalizedBoneNode(n)]),
  )
  const missing = required.filter((n) => !joints[n])
  if (missing.length) throw Error(name + ' missing normalized bones: ' + missing.join(', '))
  const rest = h.getNormalizedPose()
  const clip = createVRMAnimationClip(motion, vrm)
  const mixer = new AnimationMixer(vrm.scene)
  const act = mixer.clipAction(clip)
  act.setLoop(LoopOnce, 1)
  act.clampWhenFinished = true
  act.play()
  // The standing take supplies the grip and neutral pose, sampled once.
  mixer.setTime(clip.duration / 2)
  vrm.humanoid.update()
  vrm.expressionManager?.update()
  root.updateMatrixWorld(true)
  const bounds = new Box3(),
    v = new Vector3(),
    footSamples = new Map()
  for (const obj of skinned) {
    if (!obj.geometry?.attributes.position) continue
    const len = obj.geometry.attributes.position.count
    for (let i = 0; i < len; i++) {
      obj.getVertexPosition(i, v).applyMatrix4(obj.matrixWorld)
      bounds.expandByPoint(v)
      // Retain each shoe's lowest vertex per centimetre of depth.
      const key = Math.floor(v.z * 100) * 2 + (v.x > 0 ? 1 : 0)
      if (!footSamples.has(key) || footSamples.get(key).y > v.y) footSamples.set(key, { obj, i, y: v.y })
    }
  }
  const height = bounds.max.y - bounds.min.y
  if (!Number.isFinite(height) || height <= 0) throw Error('Invalid model bounds for ' + name)
  stage.position.y = -bounds.min.y
  const actor = {
    name,
    root,
    height,
    vrm,
    stage,
    props,
    joints,
    rest,
    footSamples: [...footSamples.values()].filter((p) => p.y < bounds.min.y + 0.115),
  }
  actor.update = controller(actor)
  actor.update(0)
  return actor
}
