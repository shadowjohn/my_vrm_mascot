// Run from the project root with node scripts/life-wuri/cast_check.cjs.
// Load the binary directly, without running code from the generated JS assets.
'use strict'
const assert = require('node:assert/strict')
const { createHash } = require('node:crypto')
const fs = require('node:fs')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const { gunzipSync } = require('node:zlib')
const root = path.resolve(__dirname, '../..')
const out = path.join(root, 'output/life-wuri/cast')
const validator = require(path.join(root, 'output/life-wuri-qa/node_modules/gltf-validator'))
const dep = file => import(pathToFileURL(path.join(root, 'skills/vrm-animation-director/scripts/node_modules', file)))
const sha = input => createHash('sha256').update(input).digest('hex')
const chain = ['hips', 'spine', 'chest', 'upperChest', 'neck', 'head']
const fingers = []
const parents = new Map()
function addChain(start, names) {
  for (const name of names) {
    parents.set(name, start)
    start = name
  }
}
addChain(null, chain)
for (const side of ['left', 'right']) {
  addChain('hips', ['UpperLeg','LowerLeg','Foot','Toes'].map(b => side + b))
  addChain('upperChest', ['Shoulder','UpperArm','LowerArm','Hand'].map(b => side + b))
  for (const digit of ['Thumb','Index','Middle','Ring','Little']) {
    const joints = digit === 'Thumb' ? ['Metacarpal','Proximal','Distal'] : ['Proximal','Intermediate','Distal']
    const names = joints.map(j => side + digit + j)
    fingers.push(...names)
    addChain(side + 'Hand', names)
  }
}

function compareAsset(key, bytes) {
  const js = fs.readFileSync(path.join(out, 'assets', key + '.js'), 'utf8').trim()
  const prefix = 'window.castData("' + key + '","'
  assert(js.startsWith(prefix) && js.endsWith('");'), 'Missing or mismatched asset key')
  const body = js.slice(prefix.length, -3)
  assert(/^[A-Za-z0-9+/]+={0,2}$/.test(body), 'Expected a base64 payload')
  const plain = gunzipSync(Buffer.from(body, 'base64'), { maxOutputLength: bytes.length })
  assert(plain.equals(bytes), 'JS payload differs from VRM')
}

async function checkRig(loader, bytes) {
  const gltf = await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length), '')
  const vrm = gltf.userData.vrm
  assert(vrm && vrm.meta.metaVersion === '1', 'Expected a parsed VRM 1.0 avatar')
  const h = vrm.humanoid
  const raw = name => h.getRawBoneNode(name)
  assert.equal(Object.keys(h.rawHumanBones).length, 52, 'Raw human bone count')
  assert.equal(new Set([...parents.keys()].map(raw)).size, 52, 'Repeated human bone node')
  assert.equal(fingers.filter(name => !!raw(name)).length, 30, 'Finger bone count')
  vrm.update(0)
  vrm.scene.updateMatrixWorld(true)
  const pose = []
  for (const [name, parent] of parents) {
    const bone = raw(name)
    assert(bone && h.getNormalizedBoneNode(name), 'Missing raw or normalized ' + name)
    if (parent) assert(bone.parent === raw(parent), 'Unexpected parent for ' + name)
    assert(bone.matrixWorld.elements.every(Number.isFinite), 'Non-finite ' + name)
    pose.push([name, parent, bone.matrixWorld.toArray()])
  }
  const skins = new Set()
  vrm.scene.traverse(o => { if (o.isSkinnedMesh) skins.add(o.skeleton) })
  assert(skins.size, 'Missing skinned mesh')
  const signature = new Set()
  for (const skin of skins) {
    assert.equal(skin.bones.length, 52, 'Skin joint count')
    const byNode = new Map([...parents.keys()].map(name => [raw(name), name]))
    assert.equal(new Set(skin.bones).size, 52, 'Repeated skin joint')
    const binds = skin.bones.map((node, i) => {
      assert(byNode.has(node), 'Unmapped skin joint')
      const inverse = skin.boneInverses[i]
      const identity = node.matrixWorld.clone().multiply(inverse).elements
      assert(identity.every((x,k) => Math.abs(x - (k % 5 === 0 ? 1 : 0)) < 1e-5), 'Incorrect inverse bind: ' + byNode.get(node))
      return [byNode.get(node), inverse.toArray()]
    })
    signature.add(sha(JSON.stringify([pose, binds])))
  }
  assert.equal(signature.size, 1, 'Inconsistent meshes in one avatar')
  return [...signature][0]
}

async function main() {
  const { GLTFLoader } = await dep('three/examples/jsm/loaders/GLTFLoader.js')
  const { VRMLoaderPlugin } = await dep('@pixiv/three-vrm/lib/three-vrm.module.js')
  const loader = new GLTFLoader().register(parser => new VRMLoaderPlugin(parser))
  const manifest = JSON.parse(fs.readFileSync(path.join(out, 'manifest.json'), 'utf8'))
  const records = new Map(manifest.map(row => [row.key, row]))
  const result = {
    expected: 80, validated: 0, errors: 0, warnings: 0, codes: {},
    manifestMatches: 0, bundlesMatched: 0, loaded52With30Fingers: 0, matchingSets: 0,
    failures: [], rigs: {}, files: {},
  }
  const fail = (key, test, e) => result.failures.push({key, test, reason: String(e.message || e).slice(0, 300)})
  if (manifest.length !== 80 || records.size !== 80) fail('*','manifest','Expected 80 unique records')
  for (let i = 1; i <= 20; i++) {
    const id = String(i).padStart(2, '0')
    const signatures = []
    for (let look = 0; look < 4; look++) {
      const key = id + '-' + look
      let bytes
      try { bytes = fs.readFileSync(path.join(out, 'vrm', key + '.vrm')) }
      catch (e) { fail(key, 'read', e); continue }
      const digest = result.files[key] = sha(bytes)
      if (records.get(key)?.sha256 === digest) result.manifestMatches++
      else fail(key, 'manifest', 'SHA-256 mismatch')
      try {
        compareAsset(key, bytes)
        result.bundlesMatched++
      } catch (e) { fail(key, 'gzip', e) }
      try {
        const { issues } = await validator.validateBytes(bytes, { format: 'glb', uri: key + '.vrm' })
        result.validated++
        result.errors += issues.numErrors
        result.warnings += issues.numWarnings
        for (const msg of issues.messages) {
          result.codes[msg.code] = (result.codes[msg.code] || 0) + 1
          if (msg.severity === 0) fail(key, 'glTF', msg.message)
        }
      } catch (e) { fail(key, 'glTF', e) }
      try {
        signatures.push(await checkRig(loader, bytes))
        result.loaded52With30Fingers++
      } catch (e) { fail(key, 'three-vrm', e) }
    }
    if (signatures.length === 4 && new Set(signatures).size === 1) {
      result.matchingSets++
      result.rigs[id] = signatures[0]
    } else fail(id, 'rest-pose', 'Four identical mapped skeletons and bind matrices required')
  }
  const report = path.join(out, 'verify.json')
  fs.writeFileSync(report, JSON.stringify(result, null, 2) + '\n')
  const {files,rigs,failures,...counts} = result
  console.log(JSON.stringify({...counts, failures: failures.length, examples: failures.slice(0, 3)}))
  if (failures.length || result.errors) process.exitCode = 1
}
main().catch(e => { console.error(e); process.exitCode = 1 })
