// node scripts/hayama/test_q_spring_motion.mjs [--dir output/q-springs/candidate] [--tall]
// Uses the project runtime in Node. Pixel decoding does not affect the joint solver.
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { createHash } from 'node:crypto'
import { parseArgs } from 'node:util'
import assert from 'node:assert/strict'
import { GLTFLoader } from '../../skills/vrm-animation-director/scripts/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import { Texture, Vector3 } from '../../skills/vrm-animation-director/scripts/node_modules/three/build/three.module.js'
import { VRMLoaderPlugin } from '../../skills/vrm-animation-director/scripts/node_modules/@pixiv/three-vrm/lib/three-vrm.module.js'
import { drive, SHOTS, STOP, DURATION, HZ } from './q_spring_action.mjs'

const root = fileURLToPath(new URL('../../', import.meta.url))
const { values: options } = parseArgs({ options: { dir: { type: 'string' }, tall: { type: 'boolean' } } })
const folder = options.dir ? path.resolve(options.dir) : path.join(root, 'models')
const output = path.join(root, 'output/q-springs/motion')
const stem = options.tall ? 'tall' : options.dir ? 'candidate' : 'report'
const read = file => JSON.parse(fs.readFileSync(file, 'utf8'))
const runtime = read(path.join(root, 'skills/vrm-animation-director/scripts/node_modules/@pixiv/three-vrm/package.json'))
const step = 1 / HZ, ticks = Math.round(DURATION * HZ), two = HZ / 15
const point = node => new Vector3().setFromMatrixPosition(node.matrixWorld)
const mm = v => v * 1000
const ms = frames => frames * 1000 / HZ
const round = v => +v.toFixed(4)
const hash = data => createHash('sha256').update(data).digest('hex')
const jsonNumber = (_, v) => {
  if (typeof v !== 'number') return v
  assert(Number.isFinite(v), 'Non-finite motion sample')
  return round(v)
}

async function loadModel(file) {
  const data = fs.readFileSync(file)
  const loader = new GLTFLoader()
    .register(() => ({ name: 'SkipPixels', loadTexture: async () => new Texture() }))
    .register(parser => new VRMLoaderPlugin(parser))
  const gltf = await loader.parseAsync(new Uint8Array(data).buffer, '')
  const vrm = gltf.userData.vrm
  const manager = vrm?.springBoneManager
  assert(manager?.joints.size, file + ': no runtime spring joints')
  const jointMap = new Map([...manager.joints].map(j => [j.bone, j]))
  const springs = gltf.parser.json.extensions.VRMC_springBone.springs
  const nodes = await gltf.parser.getDependencies('node')
  const chains = springs.map(s => {
    const bones = s.joints.map(j => nodes[j.node])
    const joints = bones.slice(0, -1).map((bone, i) => {
      const j = jointMap.get(bone)
      assert(j && j.child === bones[i+1], bone.name + ': joint not bound to expected child')
      return j
    })
    assert(joints.length, 'No spring segments for ' + s.name)
    return { name: s.name ?? bones[0].name, joints, anchor: bones[0].parent, tip: bones.at(-1) }
  })
  const colliders = manager.colliders.map((obj, i) => ({
    obj, id: obj.parent.name + '/' + obj.shape.type + i,
  }))
  return { vrm, manager, chains, colliders, digest: hash(data) }
}

// In the same instantaneous head/chest frame, compare the simulated child with
// the full chain frozen in bind pose. Using the last joint's parent as the
// anchor instead would suppress the earlier segment's contribution on a braid.
function sample(chain, colliders, data, i) {
  const tip = point(chain.tip)
  const rigid = data.local.clone().applyMatrix4(chain.anchor.matrixWorld)
  const error = tip.clone().sub(rigid)
  data.track.push({ tip, rigid, error, gap: mm(error.length()) })
  for (const j of chain.joints) {
    const tail = point(j.child)
    for (const { obj, id } of colliders) {
      const d = mm(obj.shape.calculateCollision(obj.colliderMatrix, tail, j.settings.hitRadius, new Vector3()))
      assert(Number.isFinite(d), 'Invalid clearance at ' + id)
      const enabled = j.colliderGroups.some(g => g.colliders.includes(obj))
      if (!data.clearance[id] || d < data.clearance[id].mm) {
        data.clearance[id] = { mm: d, at: i * step, segment: j.bone.name, enabled }
      }
    }
  }
}

// Shift the simulated world trajectory relative to the rigid trajectory.
// This estimates travel phase, which can differ from the settling time.
function lag(track, stop) {
  const span = Math.round(.3 * HZ)
  let best = Infinity, lag = 0, extent = 0
  for (let shift = -span; shift <= span; shift++) {
    let sse = 0
    for (let i = span; i <= stop + span; i++) {
      const base = track[i].rigid
      sse += base.distanceToSquared(track[i+shift].tip)
      if (shift === 0) extent = Math.max(extent, mm(base.distanceTo(track[0].rigid)))
    }
    if (sse < best) { best = sse; lag = shift }
  }
  return extent < .01 ? null : ms(lag)
}

function stepPeak(track, stride, begin = 0) {
  let peak = 0
  for (let i = begin + stride; i < track.length; i += stride) {
    peak = Math.max(peak, mm(track[i].error.distanceTo(track[i-stride].error)))
  }
  return peak
}

function metrics({ track, clearance }, stop) {
  const gaps = track.map(p => p.gap)
  const peak = Math.max(...gaps)
  const end = ticks - Math.round(.4 * HZ)
  // Count only substantial one-tick reversals in the final stationary hold.
  let flips = 0
  for (let i = end + 1; i < ticks; i++) {
    const a = track[i].error.clone().sub(track[i-1].error)
    const b = track[i+1].error.clone().sub(track[i].error)
    if (mm(a.length()) >= .1 && mm(b.length()) >= .1 && a.dot(b) < 0) flips++
  }
  // Right-censor when the last sample still exceeds the reporting band.
  function settle(band) {
    const last = gaps.findLastIndex(d => d > band)
    return last === ticks ? null : ms(Math.max(last + 1 - stop, 0))
  }
  return {
    peakMm: peak, peakAt: gaps.indexOf(peak) * step, travelLagMs: lag(track, stop),
    stopMm: gaps[stop], after100Mm: gaps[stop+6], after200Mm: gaps[stop+12],
    settle1mmMs: settle(1), settle10pctMs: settle(peak * .1),
    idleMm: Math.max(...gaps.slice(0,24)), tailPeakMm: Math.max(...gaps.slice(end)),
    tailStepMm: stepPeak(track, 1, end), tailFlips: flips,
    peakStepMm: stepPeak(track, 1), displayTwosStepMm: stepPeak(track, two),
    clearance,
  }
}

// Sample the fully solved track, matching 30 fps playback held for two pictures.
// A new pose is displayed at ticks 0,4,8,... without pausing the physics clock.
function displayTwos(track, stop) {
  const drawings = track.filter((_, i) => i < ticks && i % two === 0)
  const pairCount = drawings.length
  const tail = drawings.slice(-Math.round(.4 * HZ / two))
  const peak = Math.max(...drawings.map(p => p.gap))
  const last = drawings.findLastIndex(p => p.gap > peak * .1)
  return {
    drawings: pairCount, peakMm: peak, peakStepMm: stepPeak(drawings, 1),
    tailPeakMm: Math.max(...tail.map(p => p.gap)), tailStepMm: stepPeak(tail, 1),
    settle10pctMs: last + 1 === pairCount ? null : ms(Math.max(0, (last + 1) * two - stop)),
  }
}


// Sample the front depth of a rest mesh on a 1 mm grid. This flags new contacts
// in the face/coat windows. It is not a full mesh intersection test.
function frontSurface(mesh){
 const depth=new Float32Array(600*1200);depth.fill(-1000)
 const g=mesh.geometry,p=g.attributes.position,t=g.index
 const pos=i=>new Vector3().fromBufferAttribute(p,t.getX(i)).multiplyScalar(1000)
 for(let i=0;i<t.count;i+=3){
  const a=pos(i),b=pos(i+1),c=pos(i+2)
  const x0=Math.ceil(Math.min(a.x,b.x,c.x)),x1=Math.floor(Math.max(a.x,b.x,c.x))
  const y0=Math.ceil(Math.min(a.y,b.y,c.y)),y1=Math.floor(Math.max(a.y,b.y,c.y))
  const det=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y)
  if(Math.abs(det)<1e-7)continue
  for(let y=y0;y<=y1;y++)for(let x=Math.max(-299,x0);x<=Math.min(299,x1);x++){
   const u=((b.y-c.y)*(x-c.x)+(c.x-b.x)*(y-c.y))/det
   const v=((c.y-a.y)*(x-c.x)+(a.x-c.x)*(y-c.y))/det
   if(u<0||v<0||u+v>1)continue
   const k=600*y+x+300
   depth[k]=Math.max(depth[k],u*a.z+v*b.z+(1-u-v)*c.z)
  }
 }
 return (x,y)=>depth[600*Math.round(y)+Math.round(x)+300]
}

function trackSurface(vrm, counters) {
  const meshes = {}
  vrm.scene.traverse(m => { if (m.isSkinnedMesh) meshes[m.name] ??= m })
  const face = frontSurface(meshes.Face)
  const coat = meshes.SideBraid && frontSurface(meshes.WorkwearCanvas)
  const head = vrm.humanoid.getRawBoneNode('head'), chest = vrm.humanoid.getRawBoneNode('chest')
  const h0 = head.matrixWorld.clone(), c0 = chest.matrixWorld.clone()
  const hair = Object.values(meshes).filter(m =>
    /^(SilverFringe|SilverWaves|BobLocks|BobCut|SideBraid|OrangeTie|BraidTail)$/.test(m.name))
  assert.equal(hair.length, coat ? 5 : 2)
  const point = new Vector3(), local = new Vector3()
  const bound = new Set()
  Object.assign(counters, {embeddedAtBind:0, newFace:0, eyeOverlap:0, coat:0})
  return tick => {
    const h = h0.clone().multiply(head.matrixWorld.clone().invert())
    const c = c0.clone().multiply(chest.matrixWorld.clone().invert())
    let newFace = 0, eyeOverlap = 0, jacket = 0
    for (const mesh of hair) {
      const braid = ['SideBraid','OrangeTie','BraidTail'].includes(mesh.name)
      const p = mesh.geometry.attributes.position
      for (let j=0; j<p.count; j++) {
        if (!braid && p.getY(j) > .921) continue
        mesh.getVertexPosition(j, point).applyMatrix4(mesh.matrixWorld)
        local.copy(point).applyMatrix4(h).multiplyScalar(1000)
        const {x,y,z} = local
        if (z>40 && y<=815 && y>=627 && Math.abs(x)<135) {
          const depth = face(x,y)
          if (depth-z>1) {
            const key = mesh.name+'/'+j
            if (!tick) bound.add(key)
            else if (!bound.has(key)) newFace++
          }
          if (y>=736 && y<794 && Math.abs(x)<122 && z>depth-2) eyeOverlap++
        }
        if (braid) {
          const b = local.copy(point).applyMatrix4(c).multiplyScalar(1000)
          if (b.y<620 && b.y>380 && b.z>80 && coat(b.x,b.y)-b.z>1) jacket++
        }
      }
    }
    counters.embeddedAtBind = bound.size
    counters.newFace = Math.max(counters.newFace,newFace)
    counters.eyeOverlap = Math.max(counters.eyeOverlap,eyeOverlap)
    counters.coat = Math.max(counters.coat,jacket)
  }
}

function simulate(model, shot, stride, display, contacts) {
  const { vrm, manager, chains, colliders } = model
  drive(vrm, shot, 0)
  vrm.update(0)
  vrm.scene.updateMatrixWorld(true)
  manager.reset()
  vrm.scene.updateMatrixWorld(true)
  const measure = contacts && trackSurface(vrm, contacts)
  const rows = chains.map(c => ({
    local: c.anchor.worldToLocal(point(c.tip)), track: [], clearance: {},
  }))
  for (let i = 0; i <= ticks; i++) {
    if (i) {
      drive(vrm, shot, (i - i % stride) * step)
      vrm.update(step)
      vrm.scene.updateMatrixWorld(true)
    }
    measure?.(i)
    chains.forEach((chain, j) => sample(chain, colliders, rows[j], i))
  }
  const stop = Math.ceil(Math.round(STOP[shot] * HZ) / stride) * stride
  if (display) rows.forEach((row, j) => { display[chains[j].name] = displayTwos(row.track, stop) })
  return Object.fromEntries(rows.map((row, j) => [chains[j].name, metrics(row, stop)]))
}

const result = {
  runtime: runtime.name + '@' + runtime.version,
  hz: HZ, seconds: DURATION, stopSeconds: Object.fromEntries(SHOTS.map((name, i) => [name, STOP[i]])),
  notes: {
    smooth: 'Fresh reset per shot. Continuous pose at 60 Hz. All offsets in mm from the rigid bind chain on the same moving parent.',
    twos: 'Primary playback on twos: 54 drawings taken from smooth every fourth tick, each shown twice at 30 fps. Collision tests are shared with the full-rate track.',
    stress: 'Separate discontinuous input test: step only the driver at 15 Hz, continue solving at 60 Hz. Stop is the first held input sample at or after the last key.',
    travelLagMs: 'Least-squares shift of world tip vs rigid path at 60 Hz, from -300 to +300 ms. Positive is late. Null for stationary path.',
    settle: 'From last input change until inside the specified band for the rest of this clip. Null if still outside at end.',
    tail: 'Final 0.4 s at rest. Flips are consecutive 60 Hz offset increments >= 0.1 mm with negative dot product.',
    step: 'Max change of offset vector in one 60 Hz tick or per displayed drawing sampled every 4 ticks at 30 fps on twos.',
    clearance: 'Minimum signed joint-tail clearance including hit radius; enabled indicates solver binding. Does not test hair or face mesh contact.',
  },
  models: {},
}
for (const name of ['abao','mswei']) {
  const file = path.join(folder, name + (options.tall ? '-tall' : '') + '.vrm')
  const model = await loadModel(file)
  const chains = Object.fromEntries(model.chains.map(c => [c.name, {
    parent: c.anchor.name, tip: c.tip.name,
    segments: c.joints.map(j => ({
      bone: j.bone.name, stiffness: j.settings.stiffness, drag: j.settings.dragForce,
      gravity: j.settings.gravityPower, radius: j.settings.hitRadius,
    })),
  }]))
  const shots = {}
  for (const [i, shot] of SHOTS.entries()) {
    const twos = {}
    const surfaces = options.tall ? undefined : {}
    const smooth = simulate(model, i, 1, twos, surfaces)
    const stress = simulate(model, i, two)
    shots[shot] = { smooth, twos, stress, surfaces }
    if (surfaces) {
      assert.equal(surfaces.newFace + surfaces.eyeOverlap + surfaces.coat, 0,
        name + '/' + shot + ' ' + JSON.stringify(surfaces))
      for (const [chain, v] of Object.entries(smooth)) {
        const label = name+'/'+shot+'/'+chain
        assert(v.peakMm > 1 && v.idleMm < .01, label+' rest or motion')
        assert(v.tailFlips === 0 && twos[chain].tailStepMm < .1, label+' jitter')
        assert(v.settle10pctMs !== null && v.settle10pctMs <= 200.01, label+' settling')
        const held = twos[chain].settle10pctMs
        assert(held !== null && held <= 200.01, label+' settling on twos')
        assert(Object.values(v.clearance).every(x => x.enabled && x.mm >= 0), label+' clearance')
      }
    }
    const peaks = Object.entries(smooth).map(([k, v]) => k + '=' + round(v.peakMm)).join(' ')
    console.log(name, shot, 'peak mm', peaks)
  }
  result.models[name] = { file: path.basename(file), sha256: model.digest, chains, shots }
}
fs.mkdirSync(output, { recursive: true })
const report = path.join(output, stem + '.json')
fs.writeFileSync(report, JSON.stringify(result, jsonNumber, 2) + '\n')
console.log(report)
