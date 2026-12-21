import { Vector3 } from 'three'

// X 以各自角色原點為基準，正值朝向對手。Y、Z 固定在共同的世界取樣格上。
function project(actor, direction, samplesPerMeter) {
  const { root } = actor
  // 父層先更新，再走 SkinnedMesh.updateMatrixWorld 重算 bindMatrixInverse。
  // 僅呼叫 updateWorldMatrix 會讓前一幀的 root 平移重複套用在蒙皮頂點。
  root.parent?.updateWorldMatrix(true, false)
  root.updateMatrixWorld(true)
  const p = new Vector3()
  const originX = root.getWorldPosition(p).x
  const meshes = []
  let minY = Infinity,
    minZ = Infinity,
    maxY = -Infinity,
    maxZ = -Infinity
  root.traverseVisible((obj) => {
    if (!obj.isMesh || !obj.geometry.attributes.position) return
    const { attributes, index, drawRange } = obj.geometry
    const vertices = new Float32Array(3 * attributes.position.count)
    for (let i = 0; i < attributes.position.count; i++) {
      // 包含骨骼及 morph 變形，不能直接取綁定姿勢的 position。
      obj.getVertexPosition(i, p).applyMatrix4(obj.matrixWorld)
      vertices[3 * i] = direction * (p.x - originX)
      vertices[3 * i + 1] = p.y * samplesPerMeter
      vertices[3 * i + 2] = p.z * samplesPerMeter
      minY = Math.min(minY, vertices[3 * i + 1])
      maxY = Math.max(maxY, vertices[3 * i + 1])
      minZ = Math.min(minZ, vertices[3 * i + 2])
      maxZ = Math.max(maxZ, vertices[3 * i + 2])
    }
    const start = drawRange.start
    const end = Math.min(index?.count ?? attributes.position.count, start + drawRange.count)
    meshes.push({ vertices, index: index?.array, name: obj.name, start, end })
  })
  return { meshes, minY, minZ, maxY, maxZ }
}

// 對每一個共同的 YZ 樣點，保留最接近對手的三角形深度和網格編號。
function rasterize(meshes, grid) {
  const { y0, y1, z0, z1, width, size } = grid
  const depth = new Float32Array(size).fill(-Infinity)
  const owner = new Uint32Array(size)
  meshes.forEach(({ vertices: v, index, start, end }, id) => {
    for (let i = start; i + 2 < end; i += 3) {
      const a = 3 * (index ? index[i] : i)
      const b = 3 * (index ? index[i + 1] : i + 1)
      const c = 3 * (index ? index[i + 2] : i + 2)
      const ay = v[a + 1],
        az = v[a + 2]
      const by = v[b + 1],
        bz = v[b + 2]
      const cy = v[c + 1],
        cz = v[c + 2]
      const lowY = Math.max(y0, Math.ceil(Math.min(ay, by, cy)))
      const highY = Math.min(y1, Math.floor(Math.max(ay, by, cy)))
      const lowZ = Math.max(z0, Math.ceil(Math.min(az, bz, cz)))
      const highZ = Math.min(z1, Math.floor(Math.max(az, bz, cz)))
      if (lowY > highY || lowZ > highZ) continue
      const det = (bz - cz) * (ay - cy) + (cy - by) * (az - cz)
      if (!det) continue
      for (let y = lowY; y <= highY; y++) {
        for (let z = lowZ; z <= highZ; z++) {
          const u = ((bz - cz) * (y - cy) + (cy - by) * (z - cz)) / det
          const w = ((cz - az) * (y - cy) + (ay - cy) * (z - cz)) / det
          if (u < 0 || w < 0 || u + w > 1) continue
          const key = (y - y0) * width + z - z0
          const x = v[a] * u + v[b] * w + v[c] * (1 - u - w)
          if (x > depth[key]) {
            depth[key] = x
            owner[key] = id
          }
        }
      }
    }
  })
  return { depth, owner }
}

/**
 * 沿世界 +X 逼近時首個可能的接觸。攻方朝 +X，守方朝 -X。
 * distance 為兩原點沿 X 的建議間距，reach 為相對攻方 X 的偏移。
 * y、z 為世界座標，單位皆為公尺。沒有共同樣點時回傳 null。
 */
export function measureContact(attacker, defender, { samplesPerMeter = 225 } = {}) {
  if (!Number.isFinite(samplesPerMeter) || samplesPerMeter <= 0)
    throw new RangeError('samplesPerMeter 必須是有限正數')
  const a = project(attacker, 1, samplesPerMeter)
  const b = project(defender, -1, samplesPerMeter)
  const y0 = Math.ceil(Math.max(a.minY, b.minY))
  const y1 = Math.floor(Math.min(a.maxY, b.maxY))
  const z0 = Math.ceil(Math.max(a.minZ, b.minZ))
  const z1 = Math.floor(Math.min(a.maxZ, b.maxZ))
  if (y0 > y1 || z0 > z1) return null
  const width = z1 - z0 + 1
  const size = width * (y1 - y0 + 1)
  if (![y0, y1, z0, z1].every(Number.isSafeInteger) || size > 4_000_000)
    throw new RangeError('取樣範圍過大，請檢查世界座標、角色尺度或降低 samplesPerMeter')
  const grid = { y0, y1, z0, z1, width, size }
  const front = rasterize(a.meshes, grid)
  const back = rasterize(b.meshes, grid)
  let distance = -Infinity,
    best = -1
  for (let k = 0; k < size; k++) {
    const span = front.depth[k] + back.depth[k]
    if (span > distance) {
      distance = span
      best = k
    }
  }
  if (best < 0) return null
  return {
    distance,
    reach: front.depth[best],
    y: (y0 + Math.floor(best / width)) / samplesPerMeter,
    z: (z0 + (best % width)) / samplesPerMeter,
    attackerMesh: a.meshes[front.owner[best]].name,
    defenderMesh: b.meshes[back.owner[best]].name,
  }
}
