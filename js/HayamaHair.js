import { AUDITION_SECONDS, RUN_FROM, SECONDARY_HZ } from './AuditionTimeline.js';

// three-vrm transforms capsule endpoints with the rig, but tests radii in
// world units. Always resize from bind dimensions, including slider edits.
function collisionScale(manager) {
  const radii = [];
  for (const {shape} of manager.colliders ?? []) {
    if (shape.type === 'capsule' || shape.type === 'sphere') radii.push([shape, 'radius', shape.radius]);
  }
  for (const {settings} of manager.joints) {
    if (settings?.hitRadius) radii.push([settings, 'hitRadius', settings.hitRadius]);
  }
  return scale => {
    for (const [obj, key, value] of radii) obj[key] = value * scale;
  };
}

export function bakeHayamaHair(manager, poseAt, scale = 1) {
  if (scale === 1) return bakeRotations(manager, poseAt);
  const resize = collisionScale(manager);
  try {
    resize(scale);
    return bakeRotations(manager, poseAt);
  } finally {
    resize(1);
  }
}

// The workshop owns this VRM. Its small gestures need a softer response
// than the running clip, which loads a fresh copy of the exported rig.
export function createStudioHair(vrm, {useModelSettings = false} = {}) {
  const manager = vrm.springBoneManager;
  if (!manager?.joints.size) return null;
  const resize = collisionScale(manager);
  // The short Q locks are already tuned for a 60 Hz solver.
  if (!useModelSettings) for (const {bone, settings} of manager.joints) {
    const braid = bone.name === 'HairBraid' || bone.name === 'HairTassel';
    settings.stiffness *= braid ? .135 : .215;
    settings.dragForce = braid ? .115 : .14;
  }
  const joints = ['spine','chest','neck','head'].map(name => {
    const q = vrm.humanoid.getNormalizedBoneNode(name).quaternion;
    return {q, last:q.clone(), from:q.clone(), target:q.clone()};
  });
  const step = 1000/60;
  let lastTime, tick, state, changeTime, dimensions, duration = 320;

  // The caller has already sampled the idle, wave or held pose. Interpolate
  // its driving bones at each solver tick, even when the screen runs at 30 Hz.
  return (now, next, recipe) => {
    const shape = [recipe.height,recipe.build,recipe.faceWidth].join('/');
    const changed = next !== state;
    const reset = !next || dimensions !== shape || now < lastTime ||
      (!changed && now-lastTime > 250) || (next === 'still' && state === 'idle');
    if (changed) {
      changeTime = now;
      duration = next === 'turn' || state === 'turn' ? 460 : 320;
      for (const j of joints) j.from.copy(j.last);
    }
    if (reset) {
      resize(recipe.height/100);
      changeTime = -Infinity;
      tick = now;
      vrm.update(0);
      vrm.scene.updateMatrixWorld(true);
      manager.reset();
    } else {
      // After a held turn the renderer can sleep for minutes. Start the
      // return from the held pose without replaying that gap.
      if (now-lastTime > 250) tick = lastTime = now;
      const t = Math.min(1,(now-changeTime)/duration);
      const mix = t*t*(3-2*t);
      for (const j of joints) j.target.slerpQuaternions(j.from,j.q,mix);
      while (tick+step <= now+1e-6 && now > lastTime) {
        tick += step;
        const u = Math.min(1,(tick-lastTime)/(now-lastTime));
        for (const j of joints) j.q.slerpQuaternions(j.last,j.target,u);
        // Transfer the interpolated pose to the raw rig. Face and material
        // animation run only once, at the display pose below.
        vrm.humanoid.update();
        manager.update(1/60);
      }
      for (const j of joints) j.q.copy(j.target);
      vrm.update(0);
    }
    for (const j of joints) j.last.copy(j.q);
    lastTime = now;
    state = next;
    dimensions = shape;
    // Keep drawing during follow-through, then allow held views to sleep.
    return now-changeTime < 1800;
  };
}

// Solve the actual VRM springs once at a fixed rate. Replaying these local
// rotations keeps a paused frame, a backward seek and slow motion identical.
function bakeRotations(manager, poseAt) {
  const rate = SECONDARY_HZ;
  const steps = Math.ceil((AUDITION_SECONDS-RUN_FROM)*rate);
  const tracks = Array.from(manager.joints, ({bone}) => ({bone, keys:[]}));
  poseAt(RUN_FROM);
  manager.reset();
  for (let i=0; i<=steps; i++) {
    if (i > 0) {
      poseAt(RUN_FROM+i/rate);
      manager.update(1/rate);
    }
    for (const {bone, keys} of tracks) keys.push(bone.quaternion.clone());
  }
  manager.reset();
  return time => {
    const frame = Math.max(0, Math.min(steps, (time-RUN_FROM)*rate));
    const i = Math.min(steps-1, Math.floor(frame));
    for (const {bone, keys} of tracks) {
      bone.quaternion.slerpQuaternions(keys[i], keys[i+1], frame-i);
      // three-vrm turns off matrixAutoUpdate for spring joints.
      bone.updateMatrix();
    }
  };
}
