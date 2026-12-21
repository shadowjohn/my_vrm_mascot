import { loadActor } from '@3wa/actor'
import { stage, ease, pulse } from '@3wa/stage'

export async function setup(width, height) {
  const { camera, box, add, draw } = stage(width, height)
  const runner = await loadActor('Hayama')
  add(runner)
  for (const z of [-0.85, 0.85]) box(0xfff8eb, 0, 0.001, z, 28, 0.002, 0.04)
  for (let x = -12; x < 12; x++) {
    box(0xe9955f, x, 0.002, 0.62, 0.14, 0.003, 0.04)
    box(x % 2 ? 0x71b7b3 : 0x5ba8ae, x, 0.17, -2, 0.99, 0.34, 0.12)
  }
  box(0xe46a38, 0, 0.17, 0, 0.46, 0.34, 1.1)
  box(0xffbf42, 0, 0.35, 0, 0.49, 0.04, 1.13)
  for (const x of [-0.13, 0, 0.13]) box(0xffedb1, x, 0.17, 0.556, 0.06, 0.29, 0.01).rotation.z = -0.32
  return t => {
    const speed = 2.4
    // Linear travel, then integrate a linear brake from 2.75 to 3.25 seconds.
    const brake = Math.min(1, Math.max(0, (t - 2.75) / 0.5))
    const x = speed * (Math.min(t, 3.25) - 2 - 0.25 * brake * brake)
    const u = Math.min(1, Math.max(0, t - 1.5))
    const y = 4 * 0.74 * u * (1 - u)
    const turn = ease(3, 3.5, t)
    runner.root.position.set(x, y, 0)
    runner.root.rotation.y = Math.PI / 2 - 1.42 * turn
    runner.update(t, {
      run: 1 - brake, speed, air: pulse(1.5, 1.74, 2.28, 2.5, t),
      bounce: pulse(1.28, 1.4, 1.41, 1.5, t) + pulse(2.5, 2.59, 2.6, 2.79, t),
      wave: ease(3.25, 3.48, t), aa: 0.8 * turn, blink: pulse(2.46, 2.51, 2.53, 2.6, t),
    })
    const lead = 0.32 * (1 - turn)
    camera.position.set(x + 1.62 - 1.9 * turn, 1.1 + y * 0.54, 3.8 + y - 0.28 * turn)
    camera.lookAt(x + lead, 0.78 + y * 0.53, 0)
    return draw()
  }
}
