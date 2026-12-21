// 先以 actor.update(t, { noProps: true }) 重設姿勢，再疊一次攻防。
// side = +1 為角色左側，-1 為角色右側。動作權重介於 0 與 1。
// 回傳角色局部座標的骨節估計值。網格表面的實際接觸另用 measureContact。
import { Vector3, Quaternion, Euler, Matrix4 } from 'three'
const { abs, max, min, sin, sqrt, PI } = Math
const rad = PI / 180,
  unit = (x) => min(1, max(0, x || 0)),
  mix = (a, b, t) => a + (b - a) * t
const v = (x = 0, y = 0, z = 0) => new Vector3(x, y, z),
  quat = () => new Quaternion()
const r = (a = 0, b = 0, c = 0) => quat().setFromEuler(new Euler(a * rad, b * rad, c * rad, 'YXZ'))
const local = (world, parent) => parent.clone().invert().multiply(world)
const align = (axis, target, q) =>
  quat()
    .setFromUnitVectors(axis.clone().applyQuaternion(q).normalize(), target.clone().normalize())
    .multiply(q)
const sides = [
  ['left', 1],
  ['right', -1],
]
// 在兩節骨長可達的範圍內解肘或膝的位置，pole 控制彎曲方向。
function ik(a, b, d, pole, ref) {
  const l = a.length(),
    h = b.length(),
    n = min(l + h - 0.00025, max(abs(l - h) + 0.001, d.length()))
  const u = d.normalize(),
    along = (l * l - h * h + n * n) / (2 * n)
  const joint = pole
    .addScaledVector(u, -pole.dot(u))
    .normalize()
    .multiplyScalar(sqrt(max(0, l * l - along * along)))
    .addScaledVector(u, along)
  return [align(a, joint, ref), u.multiplyScalar(n).sub(joint)]
}
// 依左右手翻轉前臂局部 X 軸，讓拳心朝內，拇指朝上。
function grip(s, d) {
  const x = d.clone().normalize().multiplyScalar(s)
  const z = v()
    .crossVectors(x, v(0, 1, -0.12))
    .normalize()
  const y = v().crossVectors(z, x).normalize()
  return quat().setFromRotationMatrix(new Matrix4().makeBasis(x, y, z))
}
const cache = new WeakMap()
const fingers = ['Index', 'Middle', 'Ring', 'Little']
const segments = ['Proximal', 'Intermediate', 'Distal']
const required = sides.flatMap(([side]) =>
  [
    'Toes',
    'ThumbMetacarpal',
    'ThumbProximal',
    'ThumbDistal',
    ...fingers.flatMap((finger) => segments.map((segment) => finger + segment)),
  ].map((bone) => side + bone),
)
function measure(a) {
  // loadActor 接受部分缺指骨的人形。此處握拳和腳尖定位需完整骨鏈。
  const missing = required.filter((bone) => !a.joints[bone])
  if (missing.length) throw Error(a.name + ' 缺少攻防骨節 ' + missing.join(', '))
  const B = a.joints,
    L = B.leftLowerLeg.position.length() + B.leftFoot.position.length(),
    h = a.height
  const footY = max(L * 0.14, min(L * 0.36, -B.leftToes.position.y + 0.026 * h))
  const hipY = footY + L * 0.948 - B.leftUpperLeg.position.y
  const length = { L, footY, hipY }
  cache.set(a, length)
  return length
}
function center(a, b) {
  const inv = a.root.matrixWorld.clone().invert()
  return new Vector3().setFromMatrixPosition(b.matrixWorld).applyMatrix4(inv)
}
function floorGap(a) {
  if (!a.footSamples || a.root.scale.y <= 0) return 0
  const inv = a.root.matrixWorld.clone().invert(),
    p = v()
  let bottom = Infinity
  for (const { obj, i } of a.footSamples) {
    obj.getVertexPosition(i, p).applyMatrix4(obj.matrixWorld).applyMatrix4(inv)
    bottom = min(bottom, p.y)
  }
  return Number.isFinite(bottom) ? bottom : 0
}
export function fight(a, t = 0, o = {}) {
  const B = a.joints
  const { L, footY, hipY } = cache.get(a) || measure(a)
  const handSide = o.side === 1 || o.side === 'left' ? 1 : -1
  const active = handSide > 0 ? 'left' : 'right'
  const jab = unit(o.punch),
    high = unit(o.upper),
    kick = unit(o.kick),
    spin = unit(o.spinKick)
  const hit = unit(o.hit),
    fall = unit(o.fall),
    evade = unit(o.dodge),
    block = unit(o.block)
  const A = max(jab, high),
    K = max(kick, spin),
    prepare = unit(o.chamber)
  const w = unit(max(unit(o.guard), A, K, hit, fall, evade, block, prepare))
  const oldClearance = w > 0 && w < 1 ? floorGap(a) : 0
  const sign = handSide,
    beat = sin(t * PI * 4),
    idle = 1 - max(A, K, hit, fall, evade, block, prepare)
  const brace = max(K, prepare)
  const load = max(jab, high * 0.84)
  const hipYaw = sign * (6 - 28 * load - 24 * K - 19 * spin + 16 * prepare - 15 * evade + 14 * hit)
  const torsoYaw = sign * (4 - 21 * load - 17 * spin + 13 * evade - 21 * hit)
  const fold =
    12 + 9 * jab - 12 * high - 27 * kick - 36 * spin + 14 * evade + 7 * block - 32 * hit - 12 * fall
  const lateral = sign * (28 * evade - 6 * jab + 12 * hit + 10 * kick + 27 * spin + 6 * block)
  const settle =
    0.102 +
    0.018 * idle * beat +
    0.205 * evade +
    0.126 * hit +
    0.055 * jab +
    0.036 * block +
    0.12 * prepare -
    0.078 * brace -
    0.057 * high -
    0.085 * fall
  const hipPos = v(
    L * sign * (0.13 * load - 0.27 * brace - 0.18 * evade + 0.08 * hit),
    hipY - L * settle,
    L * (0.32 * load + 0.072 * block - 0.165 * evade - 0.22 * hit + 0.038 * K),
  )
  const put = (n, q) => B[n].quaternion.slerp(q, w)
  const setWorld = (n, q, parent) => put(n, local(q, parent))
  const world = (n, parent) => parent.clone().multiply(B[n].quaternion)
  const pos = (p, q, n) => B[n].position.clone().applyQuaternion(q).add(p)
  B.hips.position.lerp(hipPos, w)
  put('hips', r(0, hipYaw, -sign * (4 * load - 4 * brace + 7 * hit)))
  const hip = B.hips.quaternion
  put('spine', r(fold * 0.51, torsoYaw * 0.49, lateral * 0.57))
  put('chest', r(fold * 0.49, torsoYaw * 0.51, lateral * 0.43))
  const spine = world('spine', hip),
    chest = world('chest', spine)
  const spineP = pos(B.hips.position, hip, 'spine'),
    chestP = pos(spineP, spine, 'chest')
  const headTotal = r(
    3 + 2 * beat * idle - 5 * high + 4 * block + 7 * evade - 18 * hit + 4 * fall,
    sign * (-6 * jab - 8 * spin + 14 * hit + 4 * evade),
    lateral * 0.33 + sign * 4.5 * hit,
  )
  const neck = chest.clone().slerp(headTotal, 0.48)
  setWorld('neck', neck, chest)
  setWorld('head', headTotal, world('neck', chest))
  for (const [side, s] of sides) {
    const up = side + 'UpperLeg',
      lo = side + 'LowerLeg',
      foot = side + 'Foot',
      axis = sign === s
    const H = pos(B.hips.position, hip, up)
    const lift = axis ? max(K, prepare) : 0
    const wide = abs(B[up].position.x)
    const ankle = v(
      s * (wide + L * (0.17 + 0.055 * block - 0.083 * brace)),
      footY,
      L * ((s === -1 ? .166 : -.165) + 0.036 * load - 0.18 * hit),
    )
    const toe = r(0, s * (s === -1 ? 12 : 25) + s * brace * 16, 0)
    const pole = v(s * (axis ? 0.34 : 0.55), 0, 1)
    if (lift > 0) {
      const unfolding = unit((K - 0.3) / 0.7)
      const ext = unfolding * unfolding * (3 - 2 * unfolding)
      const kneeLift = unit(lift / 0.43)
      const chamber = v(0.13 * s, -0.22, 0.41)
      const strike = v(s * 0.045, 0.34, 0.935).lerp(v(s * 0.17, 0.29, 0.941), spin)
      const dst = chamber.lerp(strike, ext).multiplyScalar(L).add(H)
      ankle.lerp(dst, kneeLift)
      pole.lerp(v(0.26 * s, 0.93, 0.48), kneeLift)
      toe.slerp(r(mix(7, -70 + 48 * spin, ext), s * (8 + 22 * spin), -s * (8 + 34 * spin)), kneeLift)
    }
    if (fall > 0) {
      ankle.lerp(H.clone().add(v(s * 0.24, -0.86, 0.22 + (axis ? 0.2 : 0)).multiplyScalar(L)), fall)
      pole.lerp(v(s * 0.42, 0.14, 0.97), fall)
      toe.slerp(r(13, s * 29, s * 5), fall)
    }
    const [qa, lower] = ik(B[lo].position, B[foot].position, ankle.sub(H), pole, r(0, s * (axis ? 8 : 17), 0))
    const qb = align(B[foot].position, lower, r(0, s * 9, 0))
    setWorld(up, qa, hip)
    setWorld(lo, qb, qa)
    setWorld(foot, toe, qb)
  }
  for (const [side, s] of sides) {
    const axis = s === sign,
      sh = side + 'Shoulder',
      up = side + 'UpperArm',
      lo = side + 'LowerArm',
      hand = side + 'Hand'
    const reach = B[lo].position.length() + B[hand].position.length()
    const J = axis ? jab : 0,
      U = axis ? high : 0,
      attack = max(J, U)
    put(sh, r(0, -s * (7 + 20 * attack + 11 * block), s * (2 + 7 * U)))
    const shoulder = world(sh, chest)
    const shoulderP = pos(chestP, chest, sh),
      orig = pos(shoulderP, shoulder, up)
    // 拳頭從臉頰下方起手，避開 Q 版角色偏大的頭部。
    const target = v(
      s * (0.42 + 0.035 * idle * beat),
      0.072 + 0.018 * idle * beat,
      axis ? 0.78 : 0.67,
    ).multiplyScalar(reach)
    target.y += orig.y
    target.z += orig.z * 0.55
    const pole = v(s * 0.53, -1, -0.21)
    const aim = v(-s * 0.18, 0.91, 0.38)
    if (A > 0 && !axis) {
      target.lerp(
        v(s * 0.52, -0.014, 0.64)
          .multiplyScalar(reach)
          .add(v(0, orig.y, orig.z)),
        A,
      )
    }
    if (attack > 0) {
      const d = v(-orig.x * 0.86, 0.135 * reach, reach).normalize()
      d.lerp(v((-orig.x * 0.68) / reach, 0.57, 0.788).normalize(), U)
      target.lerp(
        d
          .clone()
          .multiplyScalar(reach * (0.995 - 0.074 * U))
          .add(orig),
        attack,
      )
      aim.lerp(v(-0.14 * s, 0.03 + 0.79 * U, 1 - 0.46 * U), attack)
      pole.lerp(v(s * 0.66, -1, -0.03), attack)
    }
    if (brace > 0) {
      const flank = axis ? v(s * 1.5, -0.51, 0.045) : v(s * 0.49, -0.085, 0.73)
      flank.lerp(axis ? v(s * 1.43, 0.05, -0.28) : v(s * 1.33, -0.18, -0.14), spin)
      target.lerp(flank.multiplyScalar(reach).add(v(0, orig.y, orig.z)), brace)
      aim.lerp(axis ? v(s, -0.3, 0.51) : v(-s * 0.18, 0.8, 0.53), brace)
      pole.lerp(v(0.31 * s, -0.87, -0.58), brace)
    }
    if (block > 0) {
      target.lerp(
        v(s * 0.208, 0.155 + (axis ? 0.091 : -0.07), axis ? 0.9 : 0.77)
          .multiplyScalar(reach)
          .add(v(0, orig.y, orig.z * 0.59)),
        block,
      )
      aim.lerp(v(-s * 0.58, 0.93, 0.27), block)
    }
    if (evade > 0) {
      target.lerp(
        v(s * 0.59, 0.01, 0.58)
          .multiplyScalar(reach)
          .add(v(0, orig.y, orig.z)),
        evade,
      )
    }
    if (hit > 0 || fall > 0) {
      const k = max(hit, fall)
      target.lerp(
        v(s * (0.79 + 0.1 * fall), axis ? 0.47 : -0.22, 0.33 - 0.165 * fall)
          .multiplyScalar(reach)
          .add(orig),
        k,
      )
      aim.lerp(v(s * 0.87, axis ? 0.52 : -0.05, 0.42), k)
    }
    const [qa, lower] = ik(B[lo].position, B[hand].position, target.sub(orig), pole, r(0, -s * 31, -s * 37))
    const qb = grip(s, lower)
    const qc = grip(s, aim).multiply(r(-s * 72 * (1 - J) + 5 * J))
    setWorld(up, qa, shoulder)
    setWorld(lo, qb, qa)
    setWorld(hand, qc, qb)
    for (const finger of fingers)
      for (const segment of segments) {
        const open = max(hit, fall, brace * 0.44)
        const curl = mix(segment === 'Intermediate' ? 77 : segment === 'Distal' ? 47 : 65, 12, open)
        const dp = B[side + finger + 'Intermediate'].position
        const fingerAxis = v(0, 0, -s)
        put(side + finger + segment, quat().setFromAxisAngle(fingerAxis, curl * rad))
      }
    const grasp = 1 - max(hit, fall, brace * 0.44)
    put(side + 'ThumbMetacarpal', r(16 * grasp, s * 40 * grasp, -s * 26 * grasp))
    put(side + 'ThumbProximal', r(13 * grasp, s * 18 * grasp, -s * 28 * grasp))
    put(side + 'ThumbDistal', r(18 * grasp, s * 10 * grasp, -s * 24 * grasp))
  }
  a.vrm.humanoid.update()
  a.root.updateMatrixWorld(true)
  if (w > 0 && fall < 1) {
    // 從跑步混入防守時保留原本的離地高度，再逐步把支撐腳踩回地面。
    a.stage.position.y += (1 - fall) * ((1 - w) * oldClearance - floorGap(a))
    a.stage.updateMatrixWorld(true)
  }
  const knuckles = center(a, B[active + 'MiddleProximal'])
  const fist = knuckles.clone().lerp(center(a, B[active + 'MiddleIntermediate']), 0.52)
  const ankle = center(a, B[active + 'Foot'])
  const toes = center(a, B[active + 'Toes'])
  const foot = ankle.lerp(toes, 0.54 + 0.5 * spin)
  const head = center(a, B.head)
  return { fist, foot, head, contact: K > A ? foot : fist }
}
