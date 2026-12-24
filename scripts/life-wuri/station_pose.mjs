// LIFE cast raw GLTFLoader rigs. All distances in metres, +Z forward, +X subject left.
// No mixer state: a seek recomputes the pose from elapsed time and travelled distance.
const TAU = 2 * Math.PI
const { sin, cos, sqrt, min, max } = Math
const clamp = x => min(1, max(0, x))
const fract = x => x - Math.floor(x)

export function createPose(THREE, scene, person) {
  const V = (x=0,y=0,z=0) => new THREE.Vector3(x,y,z)
  const Q = () => new THREE.Quaternion()
  const rot = (x=0,y=0,z=0,order='XYZ') => Q().setFromEuler(new THREE.Euler(x,y,z,order))
  const B = {}, blinks = []
  scene.traverse(o => {
    if (o.isBone) B[o.name] = o
    const index = o.morphTargetDictionary?.blink
    if (index != null) blinks.push([o.morphTargetInfluences, index])
  })
  const id = Number(person.id), seed = id * 2.399963
  const older = clamp((person.age - 45) / 35)
  const broad = person.shape === 'round', scale = person.height / 164.5
  const rest = B.hips.position.clone()
  const restShoulder = ['spine','chest','upperChest','leftShoulder','leftUpperArm'].reduce((v,n)=>v+B[n].position.y,0)
  const step = scale * (.475 + .018 * sin(seed) - .077 * older)
  const sides = ['left','right'].map((side,i) => {
    const b = name => B[side+name]
    const s = i ? -1 : 1
    const hip = b('UpperLeg'), knee = b('LowerLeg'), ankle = b('Foot')
    const a = knee.position.length(), c = ankle.position.length()
    const footY = rest.y + hip.position.y + knee.position.y + ankle.position.y
    const fingers = []
    for (const [j,digit] of ['Index','Middle','Ring','Little','Thumb'].entries()) {
      const names = j === 4 ? ['Metacarpal','Proximal','Distal'] : ['Proximal','Intermediate','Distal']
      for (let k = 0; k < 3; k++) {
        const curl = j === 4 ? [.17,.15,.10][k] : [.15,.28,.16][k]*(1+j*.24)
        // Close the spread of the T-pose and curl toward the palm (+Z at rest).
        const spread = k ? 0 : [-.17,-.036,.083,.20,-.16][j]
        fingers.push({bone:b(digit+names[k]), q:rot(0,-s*curl,s*spread)})
      }
    }
    return {s,hip,knee,ankle,a,c,footY,fingers,arm:b('UpperArm'),low:b('LowerArm'),
      hand:b('Hand'),goal:V(),phase:i*.5}
  })

  // Solve both thigh and calf in actor space, then convert to local joint rotations.
  // Projecting the pole onto the perpendicular bisector keeps the knee pointing +Z.
  function legs(seated=false) {
    for (const {hip,knee,ankle,goal,a,c} of sides) {
      const dst = goal.clone().sub(B.hips.position).sub(hip.position)
      const d = min(a+c-1e-8,max(Math.abs(a-c)+1e-8,dst.length()))
      const f = dst.clone().normalize(), u = (a*a-c*c+d*d)/(2*d)
      const thigh = V(0,0,1).addScaledVector(f,-f.z).normalize()
        .multiplyScalar(sqrt(max(0,a*a-u*u))).addScaledVector(f,u)
      const shin = dst.sub(thigh)
      const q1 = hip.quaternion.setFromUnitVectors(knee.position.clone().normalize(),thigh.normalize())
      const q2 = Q().setFromUnitVectors(ankle.position.clone().normalize(),shin.normalize())
      knee.quaternion.copy(q1).invert().multiply(q2)
      ankle.quaternion.copy(q2).invert()
      if(seated) ankle.quaternion.multiply(rot(feetPitch))
    }
  }

  // The cloth thickness depends on body type and trousers. Cache each fixed
  // seated posture after fitting the skinned underside to the seat plane.
  let seatedY, lastSeat, feetPitch=0
  function seated(seat) {
    if (seat !== lastSeat) {
      const {a,c,footY}=sides[0]
      // On a high bench, tip the sole toward the ground instead of stretching
      // the shin. Short legs may dangle with the ball of the foot pointing down.
      const ankleY=max(footY,seat+.048*scale-c)
      feetPitch=min(.65,(ankleY-footY)/(.128*scale))
      let support=0
      const probes = []
      scene.traverse(mesh => {
        if (!mesh.isSkinnedMesh) return
        const pos = mesh.geometry.attributes.position
        for (let i=0; i<pos.count; i++) {
          const y = pos.getY(i)
          if (y < footY) support=max(support,(footY-y)*cos(feetPitch)+pos.getZ(i)*sin(feetPitch))
          if (y > rest.y-.305*scale && y < rest.y+.045*scale && Math.abs(pos.getX(i)) < .24*scale)
            probes.push([mesh,i])
        }
      })
      for (const {goal,s} of sides)
        goal.set(s*(broad ? .128:.101)*scale,max(ankleY,support),a-scale*(.017+s*.013*cos(seed)))
      seatedY = seat+.112*scale
      const v = V()
      for (let i=0; i<6; i++) {
        B.hips.position.set(0,seatedY,0)
        legs(true)
        scene.updateWorldMatrix(true,false)
        scene.updateMatrixWorld(true)
        let bottom = Infinity
        for (const [mesh,j] of probes) {
          mesh.getVertexPosition(j,v)
          if (v.z >= -.16 && v.z <= .16) bottom = min(bottom,v.y)
        }
        if (!Number.isFinite(bottom)) break
        seatedY += seat-bottom
      }
      lastSeat = seat
      for (const side of sides) side.chair = side.goal.clone()
    }
    B.hips.position.set(0,seatedY,0)
    for(const side of sides) side.goal.copy(side.chair)
  }

  // Optional pathAt(deltaMetres) samples {x,z,angle} relative to this distance.
  function sample(t,mode,distance=0,seatY=.45,pathAt=null) {
    const walk = mode==='walk', sit = mode==='sit'
    const frame = walk && pathAt ? pathAt(0) : null
    const beat = distance / (2*step) + fract(seed)
    const phase = beat*TAU
    const breathe = sin(t*(1.69+.15*cos(seed)-.24*older)+seed)
    const sway = sin(.75*t+seed)
    const glance = sin(.43*t+seed)*(.5+.5*cos(.79*t+seed))
    const pitch = .012*breathe
    B.spine.rotation.set((sit ? .083:walk ? .048:.012)+older*.047+pitch,0,0)
    B.chest.rotation.set(-.018+.008*breathe,walk ? .072*cos(phase):.025*glance,0)
    B.upperChest.rotation.set(-.014,0,walk ? .018*sin(phase):.009*sway)
    B.neck.rotation.set(-.034,.07*glance,0)
    B.head.rotation.set(.016+.041*sin(.71*t+seed)+.031*older,glance*(walk ? .11:.25),.035*sway)
    const blink = Math.abs(fract(t/(3.2+.66*cos(seed))+seed)-.5)
    for (const [weights,i] of blinks) weights[i] = clamp((.034-blink)/.022)
    if (sit) seated(seatY)
    else {
      const x = scale*(walk ? .021*sin(phase):.013*sway)
      let y = rest.y - scale*(walk ? .018+.009*cos(phase*2):.007+.003*older)
      for (const leg of sides) {
        const {s,goal,footY,hip,a,c,phase:offset} = leg
        const p = fract(beat+offset)
        // Fixed world contact for the first 54% of the gait. Match the
        // takeoff and landing velocities while advancing one stride in swing.
        const swing = clamp((p-.54)/.46)
        const z = walk ? 2*step*(.27-p+swing*swing*(3-2*swing)) : s*.024*scale*cos(seed)
        const lift = walk ? .069*scale*sin(Math.PI*swing)**2 : 0
        goal.set(s*scale*(walk?(broad ? .094:.073):.111),footY+lift,z)
        // A stance foot stays at the same path distance as the body turns.
        // Offset it perpendicular to the path there, then return to actor space.
        if (frame) {
          const at = pathAt(z)
          const ux = at.x + goal.x*cos(at.angle) - frame.x
          const uz = at.z - goal.x*sin(at.angle) - frame.z
          goal.x = ux*cos(frame.angle) - uz*sin(frame.angle)
          goal.z = ux*sin(frame.angle) + uz*cos(frame.angle)
          leg.yaw = at.angle - frame.angle
        }
        const dx = goal.x-x-hip.position.x, dz = goal.z-hip.position.z
        const limit = goal.y-hip.position.y+sqrt(max(0,(a+c-.002)**2-dx*dx-dz*dz))
        y = .5*(y+limit-Math.hypot(y-limit,.006))
      }
      B.hips.position.set(x,y,0)
    }
    legs(sit)
    if (frame) for (const leg of sides) leg.ankle.quaternion.multiply(rot(0,leg.yaw))
    for (const {s,arm,low,hand,fingers} of sides) {
      if (sit) {
        arm.quaternion.copy(rot(-.23,0,-s*1.23))
        // Fold the forearm forward over the lap. Share the pronation between
        // elbow and wrist so the inner sleeve does not collapse at the bend.
        const drop = min(.39,max(-.30, (seatedY-seatY + restShoulder - .27*scale - .216*scale)/(.26*scale)))
        const axis = V(-.47,-s*drop,s*.86).normalize()
        const up = V(-s,-.16,0).cross(axis).normalize()
        const forearm = Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(axis,up,V().crossVectors(axis,up)))
        low.quaternion.copy(arm.quaternion).invert().multiply(forearm)
        hand.quaternion.copy(rot(1.08,0,0))
      } else {
        const swing = walk ? s*.355*cos(phase) : .025*sway
        arm.quaternion.copy(rot(.125+swing,0,-s*(broad?1.21:1.286)))
        low.quaternion.copy(rot(.94,-s*(.245+.02*breathe),-s*.26,'ZYX'))
        hand.quaternion.copy(rot(.45,-s*.04,0))
      }
      for (const {bone,q} of fingers) bone.quaternion.copy(q)
    }
  }
  return sample
}
