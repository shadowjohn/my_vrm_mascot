import * as T from 'three'
import { loadActor } from '@3wa/actor'
import { fight } from '@3wa/fight'
import { measureContact } from '@3wa/contact'
import { stage, pulse, ease } from '@3wa/stage'

function pose(actor, t, x, dir, side, move) {
  actor.root.position.set(x, 0, 0)
  actor.root.rotation.y = dir * Math.PI / 2
  actor.update(t, { noProps: true })
  fight(actor, t, { guard: 1, side, ...move })
}

function spacing(attacker, defender, time, move, side) {
  pose(attacker, time, 0, 1, side, { [move]: 1 })
  pose(defender, time, 0, -1, -side, { block: 1 })
  const contact = measureContact(attacker, defender)
  if (!contact) throw Error('No shared silhouette for ' + move)
  console.log(move, JSON.stringify(contact))
  return contact.distance
}

export async function setup(width, height) {
  const [wei, damin] = await Promise.all([loadActor('MsWei'), loadActor('Damin')])
  const { scene, camera, box, add, draw } = stage(width, height)
  add(wei)
  add(damin)
  const ring = new T.Mesh(new T.RingGeometry(1.46, 1.51, 96), new T.MeshBasicMaterial({ color: 0xfff7e6 }))
  ring.rotation.x = -Math.PI / 2
  ring.position.y = 0.002
  scene.add(ring)
  for (let i = -10; i <= 10; i++) {
    box(i % 2 ? 0x499498 : 0x4e9b9e, i, 0.22, -2.4, 0.99, 0.44, 0.3)
    box(0x407688, i, 0.21, -2.23, 0.94, 0.04, 0.02)
  }

  // Rotate the second pairing back by 180 degrees for the shot. Keep Wei on screen left.
  const punchGap = spacing(wei, damin, 1.5, 'punch', -1)
  const kickGap = spacing(damin, wei, 3, 'kick', 1)
  return t => {
    const punch = pulse(1.27, 1.5, 1.53, 1.82, t)
    const kick = pulse(2.74, 3, 3.03, 3.38, t)
    const block = pulse(1.07, 1.39, 1.61, 1.99, t)
    const counter = pulse(2.45, 2.86, 3.13, 3.52, t)
    const first = pulse(0.92, 1.5, 1.53, 1.98, t)
    const last = pulse(2.38, 3, 3.03, 3.54, t)
    const gap = 1.39 - (1.39 - punchGap) * first - (1.39 - kickGap) * last
    const middle = 0.19 * first - 0.19 * last
    pose(wei, t, middle - gap / 2, 1, -1, { punch, block: counter })
    pose(damin, t, middle + gap / 2, -1, 1, { block, chamber: pulse(2.28, 2.62, 2.74, 3, t), kick })
    const focus = first + last
    camera.position.set(0.82 - 1.64 * ease(0, 4, t), 1.2 - 0.31 * focus, 3.72 - 0.34 * focus)
    camera.lookAt(middle * 0.75, 0.75, 0)
    return draw()
  }
}
