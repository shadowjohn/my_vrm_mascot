import { Vector3, Quaternion, Euler } from 'three'
const { sin, cos, PI, min, max, abs, sqrt } = Math,
  R = PI / 180,
  TAU = PI * 2
const sat = (x) => min(1, max(0, x)),
  blend = (x, y, t) => x + (y - x) * t
const v = (x = 0, y = 0, z = 0) => new Vector3(x, y, z)
const rot = (x = 0, y = 0, z = 0) => new Quaternion().setFromEuler(new Euler(x * R, y * R, z * R, 'YXZ'))
const align = (from, to, ref) =>
  new Quaternion()
    .setFromUnitVectors(from.clone().applyQuaternion(ref).normalize(), to.clone().normalize())
    .multiply(ref)
// Two bone IK in the parent frame. Clamp the reach to avoid flipping at full extension.
const IK = (first, last, target, pole, ref) => {
  const a = first.length(),
    b = last.length(),
    d = max(abs(a - b) + 0.00001, min(target.length(), a + b - 0.000002))
  const forward = target.normalize(),
    u = (a * a - b * b + d * d) / (2 * d)
  const elbow = pole
    .addScaledVector(forward, -pole.dot(forward))
    .normalize()
    .multiplyScalar(sqrt(max(0, a * a - u * u)))
    .addScaledVector(forward, u)
  const q1 = align(first, elbow, ref),
    q2 = align(last, forward.multiplyScalar(d).sub(elbow), q1)
  return [q1, q2]
}
function phase(x) {
  return x - Math.floor(x)
}
// A foot stays planted from 0 through .27. During swing it folds beneath
// the hip, follows the thigh forward and opens for the next strike.
function stride(p, L, speed) {
  const dist = min(0.5, (speed * 0.07) / L),
    k = dist / 0.14
  const keys = [
    [0, dist, 0.015, -3],
    [0.066, dist - k * 0.066, 0, 0],
    [0.145, dist - k * 0.145, 0, 0],
    [0.218, dist - k * 0.218, 0.029, 5],
    [0.27, dist - k * 0.27, 0.092, 15],
    [0.347, -dist - 0.15, 0.222, 32],
    [0.424, -0.59, 0.39, 53],
    [0.53, -0.48, 0.515, 66],
    [0.646, -0.147, 0.466, 48],
    [0.754, 0.227, 0.349, 16],
    [0.87, dist + 0.078, 0.189, -13],
    [0.935, dist + 0.095, 0.097, -14],
    [1, dist, 0.015, -3],
  ]
  const i = keys.findIndex((k) => k[0] > p)
  const a = keys[i - 1],
    b = keys[i],
    t = (p - a[0]) / (b[0] - a[0])
  const prev = keys[i - 2] || [keys.at(-2)[0] - 1, ...keys.at(-2).slice(1)],
    after = keys[i + 1] || [1 + keys[1][0], ...keys[1].slice(1)]
  function interp(j) {
    let m = ((b[j] - prev[j]) * (b[0] - a[0])) / (b[0] - prev[0]),
      n = ((after[j] - a[j]) * (b[0] - a[0])) / (after[0] - a[0])
    if ((b[j] - a[j]) * (a[j] - prev[j]) <= 0) m = 0
    if ((b[j] - a[j]) * (after[j] - b[j]) <= 0) n = 0
    return a[j] + (b[j] - a[j]) * t * t * (3 - 2 * t) + t * (1 - t) * ((1 - t) * m - t * n)
  }
  return [L * interp(1), L * max(0, interp(2)), interp(3)]
}
const carried = {
  Abao: 'LR',
  MsWei: 'L',
  Damin: 'R',
  Xiaomin: 'R',
  Zhengwei: 'R',
  Second: 'R',
  SecondOne: 'R',
  Xiaomi: 'L',
}
export function controller(actor) {
  const { vrm, root, props, name, height, joints: B } = actor
  const ground = actor.stage.position.y,
    probe = v(),
    actorInverse = root.matrixWorld.clone()
  const motionSeed = (name.charCodeAt(0) + name.charCodeAt(name.length - 1) * 3 + name.length) * 0.52
  const entries = Object.entries(B),
    base = {},
    P = {},
    Q = {}
  for (const [n, b] of entries) {
    base[n] = b.quaternion.clone()
    P[n] = b.getWorldPosition(v())
    Q[n] = b.getWorldQuaternion(new Quaternion())
  }
  const aa0 = vrm.expressionManager?.getValue('aa') || 0,
    hip = B.hips.position.clone()
  const L = B.leftLowerLeg.position.length() + B.leftFoot.position.length()
  const fingers = entries.filter(([n]) => /(?:Index|Middle|Ring|Little|Thumb)/.test(n))
  // Analytic secondary motion on the cast rigs. Do not advance the spring solver in parallel.
  const motions = []
  vrm.scene.traverse((o) => {
    if (o.isBone && /^(?:Pony|Hem|Fringe|Braid|Side|Crown|Bob)/.test(o.name)) {
      const weight = /Pony|Braid/.test(o.name) ? 1 : /Hem/.test(o.name) ? 0.4 : 0.33
      motions.push([o, o.quaternion.clone(), weight, motions.length * 0.255])
    }
  })
  function delta(n, x, y, z) {
    B[n].quaternion.premultiply(rot(x, y, z))
  }
  function pose(n, q, a = 1) {
    if (a > 0) B[n].quaternion.slerp(q, a)
  }
  function local(world, parent) {
    return parent.clone().invert().multiply(world)
  }
  function setChain(up, low, end, qa, qb, qc, parent, w = 1) {
    pose(up, local(qa, parent), w)
    pose(low, local(qb, qa), w)
    pose(end, local(qc, qb), w)
  }
  function arm(side, s, t, o, run, air, balance, dance, bounce, lift, wave) {
    const sh = side + 'Shoulder',
      up = side + 'UpperArm',
      lo = side + 'LowerArm',
      hand = side + 'Hand'
    const hasProp =
      props.length > 0 &&
      !o.noProps &&
      Object.hasOwn(carried, name) &&
      carried[name].includes(s > 0 ? 'L' : 'R')
    const armSwing = -s * cos(TAU * (phase(t * 2) + 0.076))
    const shQ = B[sh].quaternion.clone()
    const armL = B[lo].position.length() + B[hand].position.length()
    if (hasProp) {
      // Keep the original finger grip, wrist roll and object together. For
      // active shots reach forward instead of swinging the object through the torso.
      const moving = max(run, air, balance, dance, bounce)
      const chest = Q.chest
      const pos = local(Q[hand], chest)
      let target = P[hand].clone().sub(P[up]).applyQuaternion(chest.clone().invert())
      const add = {
        Abao: s < 0 ? [0.07, -0.08, 0.05] : [0.018, 0.48, 0.16],
        MsWei: [0.045, 0.33, 0.12],
        Xiaomi: [0.04, 0.35, 0.01],
        Zhengwei: [-0.035, 0.65, 0.2],
        Damin: [-0.31, 0.3, 0.16],
        Xiaomin: [-0.05, 0.28, 0.18],
        Second: [0.048, 0.33, 0.12],
        SecondOne: [-0.07, 0.2, 0.15],
      }[name]
      const leash = name === 'Zhengwei' ? 0.05 : 1
      target.addScaledVector(v(s * add[0], add[1], add[2]), lift * armL)
      target.addScaledVector(
        v(
          s * (0.11 * run + 0.08 * air + 0.51 * balance + 0.055 * dance),
          -0.125 * armSwing * run + 0.14 * air + 0.13 * balance + 0.082 * dance * sin(TAU * 2 * t),
          0.07 * run - 0.04 * armSwing * run + 0.077 * air,
        ),
        armL * leash,
      )
      const pole = P[lo].clone().sub(P[up]).applyQuaternion(chest.clone().invert()).normalize()
      const [qa, qb] = IK(B[lo].position, B[hand].position, target, pole, local(Q[up], chest))
      const baseTwist = align(
        B[hand].position,
        P[hand].clone().sub(P[lo]).applyQuaternion(chest.clone().invert()),
        local(Q[up], chest),
      )
      const diff = baseTwist.invert().multiply(local(Q[lo], chest))
      qb.multiply(diff)
      const w = min(1, 5 * max(moving, lift))
      setChain(up, lo, hand, qa, qb, pos, shQ, w)
      return
    }
    const swing = armSwing * (1 - air)
    const alpha = max(run, air)
    if (alpha > 0) {
      const A = blend(-6 - 51 * swing, s === 1 ? 56 : -64, air)
      const bend = blend(75 + 8 * swing, 58, air)
      const qa = rot(A, 0, -s * 70).multiply(rot(24))
      const qb = rot(A - bend, 0, -s * 96).multiply(rot(64))
      const qc = qb.clone().multiply(rot(12, 0, 0))
      setChain(up, lo, hand, qa, qb, qc, shQ, alpha)
    }
    if (dance > 0) {
      const a = sin(TAU * t + 1.17 * s),
        b = sin(TAU * 2 * t - 1.2)
      const qa = rot(-17, -s * 17, s * (-27 + 27 * a))
      const qb = rot(-22, -s * 25, s * (38 + 40 * a + 18 * b))
      setChain(up, lo, hand, qa, qb, qb, shQ, dance)
    }
    if (balance > 0) {
      const a = cos(TAU * t * 0.72 + motionSeed)
      const qa = rot(0, -s * 7, s * (-6 + 10 * s * a)),
        qb = rot(0, -s * 22, s * (3 + 11 * s * a)),
        qc = qb.clone().multiply(rot(78, 0, -s * 7))
      setChain(up, lo, hand, qa, qb, qc, shQ, balance)
    }
    const greet = wave * (s < 0 || (!o.noProps && carried[name] === 'R') ? 1 : 0)
    if (greet > 0) {
      const wag = sin(TAU * 2.35 * t + motionSeed)
      const qa = rot(0, -s * 36, -s * 11),
        qb = rot(0, -s * 46, s * (72 + 12 * wag)),
        qc = rot(0, -s * 16, s * (76 + 27 * wag))
      setChain(up, lo, hand, qa, qb, qc, shQ, greet)
    }
    const flex = max(alpha, balance, greet, dance)
    if (flex > 0)
      for (const [n, b] of fingers) {
        if (!n.startsWith(side)) continue
        const curl = blend(
          n.endsWith('Intermediate') ? 81 : n.endsWith('Distal') ? 49 : 62,
          7,
          max(balance, greet),
        )
        if (n.includes('Thumb')) {
          b.quaternion.slerp(
            rot(0, -s * blend(29, 8, max(balance, greet)), s * (n.endsWith('Metacarpal') ? 16 : 5)),
            flex,
          )
          continue
        }
        b.quaternion.slerp(
          rot(0, -s * curl, s * (n.includes('Index') ? 4 : n.includes('Little') ? -6 : 0)),
          flex,
        )
      }
  }
  // Absolute seconds. Reset the pose for scrubbing and non-linear render passes.
  function update(t = 0, o = {}) {
    if (!Number.isFinite(t)) throw Error('Expected finite time for ' + name)
    for (const [n, b] of entries) b.quaternion.copy(base[n])
    B.hips.position.copy(hip)
    const run = sat(o.run || 0),
      air = sat(o.air || 0),
      dance = sat(o.dance || 0),
      balance = sat(o.balance || 0),
      bounce = sat(o.bounce || 0)
    const lift = sat(o.lift || 0),
      wave = sat(o.wave || 0),
      p = phase(t * 2)
    const cycle = cos(TAU * (p - 0.045)),
      impact = cos(TAU * 2 * (p - 0.116)),
      beat = sin(TAU * 2 * t),
      sway = sin(TAU * t)
    const squash = bounce * 0.23 + dance * (0.082 + 0.065 * beat)
    const fwd = run * (1 - air)
    const sideShift = (0.05 * sway * dance + 0.026 * sin(TAU * p) * fwd) * L
    const drop = (squash + 0.106 * fwd + 0.062 * impact * fwd) * L
    B.hips.position.y -= drop
    B.hips.position.x += sideShift
    delta('hips', 0, -fwd * 4 * cycle, 0)
    const bow = (o.bow || 0) + fwd * 12 + air * 10 + squash * 49
    const lean = (o.lean || 0) + fwd * 4 * cycle + 5 * air + 10 * sway * dance + balance * 7 * sin(4 * t)
    const twist = cycle * fwd * 13 + dance * 15 * cos(TAU * t)
    delta('spine', bow * 0.56, twist * 0.58, lean * 0.58)
    delta('chest', bow * 0.44, twist * 0.42, lean * 0.42)
    const headX = (o.nod || 0) - 8 * fwd - 4 * air + 2 * dance * beat - lean * 0.035
    const headY = (o.turn || 0) - twist * 0.5
    const headZ = (o.tilt || 0) - lean * 0.31 + 2 * fwd * cycle
    delta('neck', 0.36 * headX, 0.38 * headY, 0.37 * headZ)
    delta('head', 0.64 * headX, 0.62 * headY, 0.63 * headZ)
    const legWork = max(fwd, air, bounce, dance)
    for (const [side, s] of [
      ['left', 1],
      ['right', -1],
    ]) {
      const up = side + 'UpperLeg',
        low = side + 'LowerLeg',
        foot = side + 'Foot'
      if (legWork > 0) {
        const phaseLeg = phase(p + (s < 0 ? 0.5 : 0)),
          [z, y, pitch] = stride(phaseLeg, L, o.speed ?? 1.85 * height)
        const rel = P[foot].clone().sub(P[up])
        const rootDrift = B[up].position
          .clone()
          .applyQuaternion(B.hips.quaternion)
          .sub(B[up].position.clone().applyQuaternion(base.hips))
        rel.sub(rootDrift)
        rel.x -= sideShift
        rel.x = blend(rel.x, -s * L * 0.066, fwd)
        rel.z = blend(rel.z, z, fwd) + 0.035 * L * dance * s * beat
        rel.y += drop + y * fwd
        const ahead = s > 0
        rel.lerp(v(s * 0.113, ahead ? -0.47 : -0.51, ahead ? 0.52 : -0.6).multiplyScalar(L), air)
        const ref = rot(0, s * 7, 0)
        const [qa, qb] = IK(
          B[low].position,
          B[foot].position,
          rel,
          v(s * (0.33 - 0.23 * fwd + 0.15 * air), 0, 1),
          ref,
        )
        const qc = Q[foot]
          .clone()
          .slerp(rot(pitch, s * 6, 0), fwd)
          .slerp(rot(ahead ? -13 : 53, s * 9, 0), air)
        setChain(up, low, foot, qa, qb, qc, B.hips.quaternion, min(1, 12 * legWork))
      }
      arm(side, s, t, o, run, air, balance, dance, bounce, lift, wave)
    }
    for (const item of props) item.visible = !o.noProps
    vrm.humanoid.update()
    const energy = max(fwd, 0.8 * air, dance, bounce)
    for (const [o, baseQ, k, offset] of motions) {
      o.quaternion.copy(baseQ)
      if (energy)
        o.quaternion.multiply(
          rot(
            k * (6 * sin(2 * TAU * p - offset) + 3.5) * energy,
            0,
            k * 5 * sin(TAU * p - offset) * energy,
          ),
        )
    }
    vrm.expressionManager?.setValue('blink', sat(o.blink || 0))
    vrm.expressionManager?.setValue('aa', sat(o.aa ?? aa0))
    vrm.expressionManager?.update()
    actor.stage.position.y = ground
    root.updateMatrixWorld(true)
    if (legWork > 0 && air < 1 && actor.footSamples?.length && root.scale.y > 0) {
      // Use the two skinned soles as contact probes. Offsets are applied only
      // inside the actor so the director's flight and spin stay untouched.
      actorInverse.copy(root.matrixWorld).invert()
      let low = Infinity
      for (const { obj, i } of actor.footSamples) {
        obj.getVertexPosition(i, probe).applyMatrix4(obj.matrixWorld).applyMatrix4(actorInverse)
        low = min(low, probe.y)
      }
      const airTime = sat((phase(p * 2) - 0.55) / 0.45)
      const flight = 0.068 * L * fwd * sin(PI * airTime)
      actor.stage.position.y += blend(flight - low, 0, air) * min(1, 10 * legWork)
      actor.stage.updateMatrixWorld(true)
    }
  }
  return update
}
