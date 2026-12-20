import { comicActor } from './ComicCharacterRecipe.js';

export function auditionActor(query) {
  return comicActor(query)?.id ?? 'pool';
}

// A taller rig sweeps the foot farther in each frame of standardRun.
// Use standing leg length in world units, including any saved height change.
export function comicGait(profile, height, legHeight) {
  if (profile.style !== 'tall') {
    // The longer-legged Xiaomi Q rig sweeps 2.03 scalp heights per second
    // during sole contact in standardRun. Keep the other Q timings intact.
    const speed = profile.id === 'xiaomi' ? 2.03 : 1.87;
    return {speed:speed*height, contact:profile.contactHeight*height};
  }
  // Across the eight tall rigs the planted sole sweeps back about 5.06 leg
  // lengths per clip second. End contact before the forward swing begins.
  return {speed:5.06*legHeight, contact:.166*legHeight};
}

// The short legs and thick trousers fold into the boots at standardRun's
// 109° hip and 155° knee peaks. Leave the planted part of the stride alone.
const legLimits = { UpperLeg: [74, 90], LowerLeg: [98, 120] };
const tallLimits = { UpperLeg: [88, 103], LowerLeg: [112, 135] };
export function softenHayamaLeg(segment, values, tall = false) {
  const [start, cap] = (tall ? tallLimits : legLimits)[segment].map(degrees => degrees*Math.PI/360);
  const span = cap-start;
  const out = values.slice();
  for (let i=0; i<values.length; i+=4) {
    const w = values[i+3];
    const length = Math.hypot(values[i], values[i+1], values[i+2]);
    // Work in half angles and preserve the original quaternion hemisphere.
    const half = Math.atan2(length, Math.abs(w));
    if (half <= start) continue;
    const soft = start + span*Math.tanh((half-start)/span);
    const scale = Math.sin(soft)/length;
    for (let j=0; j<3; j++) out[i+j] *= scale;
    out[i+3] = (w < 0 ? -1 : 1)*Math.cos(soft);
  }
  return out;
}

// standardRun contains 18 distinct samples at 24 Hz. Interpolate from the
// final pose back to the first one instead of jumping across the loop seam.
export function closeRunCycle(clip) {
  if (Math.abs(clip.duration - 17/24) > 1e-5) return;
  for (const track of clip.tracks) {
    const stride = track.getValueSize();
    track.times = Float32Array.of(...track.times, 18/24);
    track.values = Float32Array.of(...track.values, ...track.values.slice(0, stride));
  }
  clip.resetDuration();
}

// The local JSON VRMA also embeds a source mannequin and an unavailable texture.
// Keep only its skeleton and animation, leaving the file and binary VRMAs untouched.
export function motionPayload(buffer, adaptHayama = false) {
  if (new DataView(buffer).getUint32(0) === 0x676c5446) return buffer;
  const doc = JSON.parse(new TextDecoder().decode(buffer));
  if (!doc.extensions?.VRMC_vrm_animation) throw new Error('找不到 VRMA 動作');
  for (const key of ['images','materials','textures','samplers','meshes','skins']) delete doc[key];
  for (const node of doc.nodes) {
    delete node.mesh;
    delete node.skin;
  }
  if (adaptHayama) {
    const bones = doc.extensions.VRMC_vrm_animation.humanoid?.humanBones;
    const joint = name => doc.nodes[bones?.[name]?.node];
    const hips = joint('hips');
    // This FBX conversion stores a negative bind height. Use the straight leg's
    // vertical span to prevent the VRMA loader from inverting vertical motion.
    if (hips?.name === 'mixamorig:Hips' && hips.translation?.[1] < 0) {
      const [thigh, knee, ankle] = ['leftUpperLeg','leftLowerLeg','leftFoot'].map(key => joint(key)?.translation);
      if (thigh && knee && ankle) {
        const span = Math.abs(thigh[1]) + Math.hypot(...knee) + Math.hypot(...ankle);
        if (span > 0) hips.translation[1] = span;
      }
    }
  }
  return JSON.stringify(doc);
}
