// Shared by the workshop and the time-scrubbable running audition.
export const VOWELS = ['aa', 'ih', 'ou', 'ee', 'oh'];
const brows = ['browLeft', 'browRight', 'browFurrow', 'browSurprise'];
export const FACE_KEYS = ['happy', 'focused', 'blink', 'lookLeft', 'lookRight', 'lookUp', 'lookDown',
  'happyEyes', 'focusedEyes', 'happyBrow', 'focusedBrow', 'mouthHappy', 'mouthFocused', ...brows, ...VOWELS];
export const XIAOMI_FACE_KEYS = [...FACE_KEYS,'surprised','surprisedEyes','surprisedBrow','mouthSurprised','mouthClosed'];

const clamp = n => Number.isFinite(n) ? Math.max(0, Math.min(1,n)) : 0;
const smooth = n => { const t=clamp(n); return t*t*(3-2*t); };
const pulse = (t, center, width) => smooth(1-Math.abs(t-center)/width);

export function applyHayamaFace(vrm, {
  happy=0, focused=0, surprised=0, blink=0, brow='auto', browWeight=1, x=0, y=0, mouth=null,
} = {}) {
  const set = (name, value) => vrm.expressionManager.setValue(name, value);
  blink = clamp(blink);
  focused = clamp(focused);
  happy = Math.min(1-focused, clamp(happy));
  // Each region owns its own morphs. A blink closes the lids without
  // changing a raised eyebrow, and a syllable replaces only the mouth.
  set('blink', blink);
  set('happyEyes', happy*(1-blink));
  set('focusedEyes', focused*(1-blink));
  const lift = brow === 'auto' ? 0 : clamp(browWeight);
  set('happyBrow', happy*(1-lift));
  set('focusedBrow', focused*(1-lift));
  for (const name of brows) set(name, name === brow ? lift : 0);

  set('mouthHappy', mouth ? 0 : happy);
  set('mouthFocused', mouth ? 0 : focused);
  if (vrm.expressionManager.getExpression?.('surprisedEyes')) {
    const weight = Math.min(1-focused-happy, clamp(surprised));
    set('surprisedEyes', weight*(1-blink));
    set('surprisedBrow', weight*(1-lift));
    set('mouthSurprised', mouth ? 0 : weight);
  }
  const total = VOWELS.reduce((sum,key) => sum+clamp(mouth?.[key]), 0);
  for (const name of VOWELS) set(name, clamp(mouth?.[name])/Math.max(1,total));
  // An open smile is the neutral pose on Xiaomi. During speech, the
  // unvoiced part of a syllable should instead return the lips to rest.
  if (vrm.expressionManager.getExpression?.('mouthClosed')) {
    set('mouthClosed', mouth ? Math.max(0,1-total) : 0);
  }

  // +X is the actor's left. The VRM blink already attenuates LookAt.
  if (!Number.isFinite(x) || !Number.isFinite(y)) x = y = 0;
  const scale = (1-.7*focused)/Math.max(1, Math.hypot(x,y));
  vrm.lookAt.yaw = x*scale*30;
  vrm.lookAt.pitch = -y*scale*20;
}

export function runningFace(time, weight, cameraYaw=-1.166, elevation=.15) {
  // Eyes lead the turn. Keep the neck motion identical at every camera
  // angle so it matches the spring-bone simulation baked for this take.
  const glance = smooth((time-3.55)/.32);
  const turn = smooth((time-3.65)/.64);
  const headYaw = -.86*turn, headPitch = -.066*turn;
  return {
    headYaw, headPitch,
    focused:.62*weight, happy:smooth((time-3.65)/.45),
    blink:pulse(time,.58,.1) + pulse(time,3.54,.085),
    x:-.68*pulse(time,.73,.37) + glance*Math.max(-1,(cameraYaw-headYaw)/(Math.PI/6)),
    y:-.27*weight + glance*(elevation+headPitch)/(Math.PI/9),
    brow:'browLeft', browWeight:.88*pulse(time,.67,.49),
  };
}

// A short inspection pass with a dwell at each target. No wall-clock state
// leaks into the audition or the saved character recipe.
export function scanEyes(seconds) {
  const t = Number.isFinite(seconds) ? Math.max(0,seconds)%6 : 0;
  const targets = [[0,0],[-1,0],[1,0],[0,1],[0,-1],[0,0]];
  const i = Math.floor(t), mix = smooth((t-i)/.19);
  const [x,y] = targets[i], [prevX,prevY] = targets[(i+5)%6];
  return {x:prevX+(x-prevX)*mix, y:prevY+(y-prevY)*mix, blink:pulse(t,5.5,.1)};
}
