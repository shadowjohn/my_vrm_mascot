// Shared by the Q hair preview and the numerical test. The caller steps vrm.update(dt).
export const SHOTS = ['turn', 'jump', 'shake']
export const STOP = [2.2, 1.8, 2.0]
export const DURATION = 3.6
export const HZ = 60

const turn = [[.4, 0], [.8, 60], [1.1, 60], [1.7, -60], [1.9, -60], [2.2, 0]]
const shake = [[.4, 0], [.6, 60], [.9, -60], [1.2, 60], [1.5, -60], [1.8, 60], [2, 0]]
const load = [[.4, 0], [.7, -.06], [.8, 0]]
const land = [[1.4, 0], [1.5, -.07], [1.8, 0]]

function sample(keys, t) {
  if (t <= keys[0][0]) return keys[0][1]
  for (let i = 1; i < keys.length; i++) {
    const [end, b] = keys[i]
    if (t > end) continue
    const [start, a] = keys[i - 1]
    const u = (t - start) / (end - start)
    return a + (b - a) * u * u * (3 - 2 * u)
  }
  return keys[keys.length - 1][1]
}

// t in seconds, yaw in degrees, y in metres. Independent of wall clock and render rate.
export function action(shot, t) {
  if (!Number.isFinite(t) || !SHOTS[shot]) throw new RangeError('Expected shot 0, 1 or 2 and finite time')
  if (shot === 1) {
    const u = (t - .8) / .6
    return { yaw: 0, y: t <= .8 ? sample(load, t) : t >= 1.4 ? sample(land, t) : 1.68 * u * (1 - u) }
  }
  return { yaw: sample(shot === 0 ? turn : shake, t), y: 0 }
}

// Use a parent Group for framing. These assignments affect only normalized local yaw and root height.
export function drive(vrm, shot, t, baseY = 0) {
  const pose = action(shot, t)
  const rad = pose.yaw * Math.PI / 180
  const bone = name => vrm.humanoid.getNormalizedBoneNode(name)
  bone('chest').rotation.y = rad * .15
  bone('neck').rotation.y = rad * .25
  bone('head').rotation.y = rad * .60
  vrm.scene.position.y = baseY + pose.y
  return pose
}
