import { Vector3 } from 'three'
import { loadActor } from './cast.js'

function check(condition, reason) {
  if (!condition) throw Error('Character motion: ' + reason)
}

function maxDelta(a, b) {
  return Math.max(...a.map((v, i) => Math.abs(v - b[i])))
}

// Measure the animated meshes and joints, not the controller's target curves.
export async function verify() {
  const actor = await loadActor('Xiaomi')
  const { height, props, root, joints, footSamples, update } = actor
  check(footSamples.length > 1, 'no sole samples')
  check(props.length && props.every((p) => p.visible), 'missing tablet')

  const point = new Vector3()
  const snapshot = () => Object.values(joints).flatMap((joint) => joint.matrixWorld.toArray())
  const grip = () => {
    const inverse = joints.leftHand.matrixWorld.clone().invert()
    return props.flatMap((mesh) =>
      mesh.getVertexPosition(0, point).applyMatrix4(mesh.matrixWorld).applyMatrix4(inverse).toArray(),
    )
  }
  const standing = snapshot()
  const hold = grip()
  const speed = height * 1.85
  const stance = [[], []]
  let floorError = 0,
    peakFlight = 0

  // Two steps at 120 Hz. Compare the supporting ankle in world space,
  // as the contact vertex rolls from heel to toe.
  for (let i = 0; i < 60; i++) {
    const t = i / 120
    root.position.z = speed * t
    update(t, { run: 1, speed, noProps: true })
    check(
      props.every((p) => !p.visible),
      'noProps left the tablet visible',
    )
    check(snapshot().every(Number.isFinite), 'invalid transform on sample ' + i)
    const low = Math.min(
      ...footSamples.map(
        ({ obj, i }) => obj.getVertexPosition(i, point).applyMatrix4(obj.matrixWorld).y,
      ),
    )
    check(low >= -1e-5, 'sole penetrated the floor on sample ' + i)
    peakFlight = Math.max(peakFlight, low)
    if (i % 30 > 16) continue
    floorError = Math.max(floorError, Math.abs(low))
    const side = i < 30 ? 0 : 1
    const foot = side === 0 ? joints.leftFoot : joints.rightFoot
    stance[side].push(foot.getWorldPosition(point).z)
  }
  const drift = stance.map((z) => Math.max(...z) - Math.min(...z))
  check(floorError < 1e-5, 'lost ground contact')
  check(
    drift.every((d) => d < 0.01),
    'supporting ankle slipped over 1 cm',
  )
  check(peakFlight > 0.01 * height, 'no running flight phase')

  root.position.set(0, 0.4, 0)
  update(0.25, { air: 1, noProps: true })
  check(root.position.y === 0.4, 'jump overrode the director trajectory')
  root.position.y = 0
  const dance = { dance: 1, lift: 0.8, wave: 1, blink: 0.5 }
  update(0.42, dance)
  check(
    props.every((p) => p.visible),
    'failed to restore the tablet',
  )
  const handError = maxDelta(hold, grip())
  check(handError < 1e-4, 'tablet moved relative to the left hand')
  const first = snapshot()
  check(maxDelta(standing, first) > 0.01, 'dance did not change the pose')
  update(1.6, { balance: 1, noProps: true })
  update(0)
  check(maxDelta(standing, snapshot()) < 1e-6, 'failed to restore the standing pose')
  update(0.42, dance)
  const replayError = maxDelta(first, snapshot())
  check(replayError < 1e-6, 'scrubbing changed the dance pose')

  return {
    actor: actor.name,
    frames: 60,
    soleSamples: footSamples.length,
    maxContactErrorM: floorError,
    ankleDriftM: drift,
    peakFlightM: peakFlight,
    propMeshes: props.length,
    gripErrorM: handError,
    replayError,
  }
}
