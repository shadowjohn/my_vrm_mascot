import { RUN_FROM, SECONDARY_HZ } from './AuditionTimeline.js';

const keys = ['torsoBreath','torsoReach','torsoRise','torsoFall'];

// Older workshop files can still use the original skeletal poses.
function controls(vrm) {
  const manager = vrm.expressionManager;
  if (!keys.every(key => manager?.getExpression(key))) return null;
  return (breath, reach, shift) => {
    manager.setValue('torsoBreath', breath);
    manager.setValue('torsoReach', reach);
    manager.setValue('torsoRise', Math.max(0, shift));
    manager.setValue('torsoFall', Math.max(0, -shift));
  };
}

// Damped displacement relative to the moving attachment. A change of
// velocity imparts an opposite impulse. Constant travel adds no motion.
function spring(frequency, damping) {
  let x = 0, v = 0;
  const k = frequency*frequency;
  return (target, dt, impulse = 0) => {
    if (!dt) {
      x = target;
      v = 0;
    } else {
      v = (v+impulse+dt*k*(target-x))/(1+dt*(2*damping*frequency+dt*k));
      x += v*dt;
    }
    return x;
  };
}

function suspension() {
  const springStep = spring(20,.42);
  let last, speed = 0;
  return (height, dt) => {
    const next = dt ? (height-last)/dt : 0;
    const offset = springStep(0,dt,speed-next);
    last = height;
    speed = next;
    // Avoid hard stops when the run clip blends into a standing pose.
    return Math.tanh(offset/.007);
  };
}

export function createStudioTorso(vrm) {
  const apply = controls(vrm);
  if (!apply) return null;
  const expand = spring(26,.82), pull = spring(25,.55), follow = suspension();
  let last;
  return (now, motion, inhale, arm) => {
    const active = motion && motion !== 'still';
    const elapsed = (now-last)/1000;
    last = now;
    const dt = active && elapsed > 0 && elapsed <= .25 ? elapsed : 0;
    const count = Math.max(1,Math.ceil(dt*120-1e-6));
    let breath, reach, shift;
    for (let i=0; i<count; i++) {
      breath = expand(motion === 'idle' ? inhale : 0,dt/count);
      reach = pull(motion === 'wave' ? arm : 0,dt/count);
      shift = follow(.0024*breath+.009*reach,dt/count);
    }
    apply(Math.max(0,Math.min(1,breath)),Math.max(0,Math.min(1,reach)),shift);
  };
}

export function createRunTorso(vrm, height) {
  const apply = controls(vrm);
  if (!apply) return null;
  const chest = vrm.humanoid.getRawBoneNode('chest');
  const follow = suspension(), fabric = spring(52,.85), track = [];
  return {
    // Sample after grounding, in units of standing height. Include the
    // forward lean of the chest but ignore horizontal stage travel.
    record() {
      const m = chest.matrixWorld.elements;
      const y = (m[13]+.08*m[9])/height;
      const dt = track.length ? 1/SECONDARY_HZ : 0;
      // The supporting foot can switch in a single sample. Let the fabric
      // absorb that impulse instead of reversing the folds in one frame.
      track.push(fabric(follow(y,dt),dt));
    },
    seek(time) {
      const frame = Math.max(0,Math.min(track.length-1,(time-RUN_FROM)*SECONDARY_HZ));
      const i = Math.floor(frame);
      const shift = track[i]+(track[Math.ceil(frame)]-track[i])*(frame-i);
      apply(0,0,Math.abs(shift)<.0001 ? 0 : shift);
    },
  };
}
