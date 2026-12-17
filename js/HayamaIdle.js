// Additive motion for Hayama's compact torso. Time is local to the preview,
// so a paused pose or a replay needs no random state or accumulated offsets.
const unit = n => Number.isFinite(n) ? Math.max(0,Math.min(1,n)) : 0;
function smooth(n) {
  const t = unit(n);
  return t*t*(3-2*t);
}

function breathe(seconds) {
  // A shorter inhale, a longer release and a brief rest. Vary the tempo
  // independently of the gestures so a blink never cues every breath.
  const t = Math.max(0,seconds);
  const phase = (t/4.1 + .07*Math.sin(t*.78)) % 1;
  return smooth(phase/.37)*smooth((.95-phase)/.58)*(.93 + .07*Math.sin(t*.99));
}

const blinks = [1.54, 4.86, 8.34, 12.92, 13.25, 16.43, 19.12];
export function sampleIdle(seconds) {
  const time = Number.isFinite(seconds) ? Math.max(0,seconds) : 0;
  const t = time % 21;
  const cue = (start, rise, hold, fall) =>
    smooth((t-start)/rise)*smooth((start+rise+hold+fall-t)/fall);
  let blink = 0;
  for (const at of blinks) blink += cue(at-.094,.072,.044,.124);

  // A curious glance to his left, a look down at his right hand, then
  // a small acknowledging nod. The eyes arrive before the head turns.
  const glance = cue(1.57,.13,.68,.23);
  const down = cue(4.9,.16,.87,.19);
  const aside = cue(10.62,.11,.52,.22);
  const up = cue(16.48,.19,.62,.35);
  const listen = cue(1.71,.43,.31,.73);
  const check = cue(5.05,.41,.46,.64);
  const left = .62*cue(1.81,.29,.34,.49);
  const right = .46*cue(10.78,.22,.26,.52);
  return {
    breath:breathe(time), shoulder:breathe(time-.14),
    blink, x:.43*glance - .61*down - .41*aside + .21*up,
    y:.13*glance - .71*down + .09*aside + .32*up,
    brow:left ? 'browLeft' : right ? 'browRight' : 'auto', browWeight:left+right,
    shift:.025*Math.sin(.68*time) + .012*Math.sin(1.08*time),
    turn:.115*listen - .103*check - .074*cue(10.76,.34,.22,.54),
    tilt:-.057*listen + .031*check + .04*cue(16.61,.47,.25,.71),
    nod:.126*check + .061*cue(8.21,.23,.03,.34) - .026*up,
    rightArm:cue(5.02,.46,.28,.61),
    rightWrist:cue(5.18,.39,.31,.64),
    leftArm:cue(13.43,.5,.13,.82),
  };
}

// Apply once after the studio restores the normalized pose each frame.
// Do not translate the pelvis or scale the rig: the shoes must stay planted.
export function poseIdle(vrm, sample, strength=1, gestures=1) {
  const amount = unit(strength);
  if (!amount) return;
  const motion = amount*unit(gestures);
  const breath = amount*sample.breath;
  const lift = amount*sample.shoulder;
  const shift = motion*sample.shift;
  const turn = motion*sample.turn;
  const add = (name,x,y,z) => {
    const r = vrm.humanoid.getNormalizedBoneNode(name)?.rotation;
    if (!r) return;
    r.x += x;
    r.y += y;
    r.z += z;
  };
  // Arc the jacket front up around the sternum. Counter-rotate the neck
  // to keep the large head nearly level through the inhale.
  add('spine', .012*breath, 0, shift);
  add('chest', -.054*breath, .13*turn, -.35*shift);
  add('neck', .024*breath, .25*turn, -.2*shift);
  add('head', .009*breath + motion*sample.nod, .62*turn, motion*sample.tilt - .45*shift);

  // Let the arms hang under the rising shoulders, with a delayed wrist roll.
  for (const side of ['left','right']) {
    const sign = side === 'left' ? 1 : -1;
    const arm = motion*(side === 'left' ? .42*sample.leftArm : sample.rightArm);
    const wrist = side === 'left' ? arm : motion*sample.rightWrist;
    add(side+'Shoulder', 0, 0, sign*(.05*lift + .017*arm));
    add(side+'UpperArm', .028*breath - .092*arm, 0, -sign*.036*lift - .65*shift);
    add(side+'LowerArm', 0, -sign*(.024*lift + .68*arm), 0);
    add(side+'Hand', -.32*wrist, 0, sign*(.012*lift + .073*wrist));
  }
}
