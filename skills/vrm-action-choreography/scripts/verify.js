import { loadActor } from '../../vrm-character-animation/scripts/cast.js'
import { fight } from './fight.js'
import { measureContact } from './contact.js'

function near(label, value, target, tolerance) {
  if (!Number.isFinite(value) || Math.abs(value - target) > tolerance)
    throw Error(label + ' 實測 ' + value + '，預期 ' + target + ' ± ' + tolerance)
}

function pose(actor, direction, move) {
  actor.root.position.set(0, 0, 0)
  actor.root.rotation.set(0, (direction * Math.PI) / 2, 0)
  actor.update(0.15, { noProps: true })
  fight(actor, 0.15, { guard: 1, side: -direction, [move]: 1 })
}

// 下列數值只校驗這兩個專案模型的固定姿勢，不可作為別組角色的站距。
function checkPair(attacker, defender, move, expected) {
  pose(attacker, 1, move)
  pose(defender, -1, 'block')
  const contact = measureContact(attacker, defender)
  if (!contact) throw Error(move + ' 與格擋沒有共同投影')
  for (const [i, key] of ['distance', 'reach', 'y', 'z'].entries())
    near(move + '.' + key, contact[key], expected[i], 0.01)
  return contact
}

export async function verify() {
  const [wei, damin] = await Promise.all([loadActor('MsWei'), loadActor('Damin')])
  const punch = checkPair(wei, damin, 'punch', [0.915, 0.659, 0.693, -0.031])
  if (!punch.attackerMesh.includes('Hands')) throw Error('先接觸的部位並非魏小姐的手')
  // 世界 X 的起點可不同。取樣密度加倍後，公尺值應一致。
  wei.root.position.x = -1.5
  damin.root.position.x = 1.5
  const fine = measureContact(wei, damin, { samplesPerMeter: 450 })
  for (const key of ['distance', 'reach', 'y', 'z'])
    near('450 samples/m ' + key, fine?.[key], punch[key], 0.01)

  const kick = checkPair(damin, wei, 'kick', [0.949, 0.598, 0.778, 0.084])
  wei.root.position.z = 4
  if (measureContact(damin, wei) !== null) throw Error('錯開 Z 軸後仍回報接觸')
  return { punch, kick, fineDistance: fine.distance, separated: true }
}
