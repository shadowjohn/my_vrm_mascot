// The palms face down in the bind pose. Finger flexion mirrors across X,
// while the thumb rolls under the palm before it sweeps across the fingers.
const fingers = ['Index', 'Middle', 'Ring', 'Little'];
const hinges = ['Proximal', 'Intermediate', 'Distal'];
const thumbHinges = ['Metacarpal', 'Proximal', 'Distal'];
const hands = [['left', 1], ['right', -1]];

// Radians at the three knuckles, then the spread and the thumb's opposition.
const relaxed = [.19, .29, .14, .06, .21];
const open = [.02, .04, .02, .29, -.12];
const fist = [1.10, 1.39, .96, .01, 1];
const running = [.81, 1.16, .69, .025, .80];
const fan = [1, .23, -.43, -1.25];
const curl = [.94, 1, 1.045, 1.08];

export function hasHayamaFingers(vrm) {
  const bone = name => vrm.humanoid.getNormalizedBoneNode(name);
  return hands.every(([side]) =>
    thumbHinges.every(h => bone(side+'Thumb'+h)) &&
    fingers.every(f => hinges.every(h => bone(side+f+h))));
}

export function poseHayamaHands(vrm, pose, weight = 1) {
  const mix = (a, b) => a + (b-a)*weight;
  for (const [side, sign] of hands) {
    const rotation = name => vrm.humanoid.getNormalizedBoneNode(side+name).rotation;
    const grip = pose === 'run' ? running :
      pose === 'fist' || pose === 'point' ? fist :
      pose === 'open' || (pose === 'wave' && side === 'right') ? open : relaxed;
    for (let i = 0; i < fingers.length; i++) {
      const target = pose === 'point' && i === 0 ? open : grip;
      const spread = mix(relaxed[3], grip[3])*fan[i];
      for (let k = 0; k < hinges.length; k++) {
        const bend = mix(relaxed[k], target[k])*curl[i];
        rotation(fingers[i]+hinges[k]).set(0, k === 0 ? -sign*spread : 0, -sign*bend, 'YZX');
      }
    }
    const thumb = mix(relaxed[4], grip[4]);
    rotation('ThumbMetacarpal').set(.07 + thumb*.18, sign*(thumb*.5-.12), -sign*.69*thumb, 'YXZ');
    rotation('ThumbProximal').set(0, sign*thumb*.66, -sign*.045*thumb, 'YXZ');
    rotation('ThumbDistal').set(0, sign*thumb*.42, -sign*.05*thumb, 'YXZ');
  }
}
