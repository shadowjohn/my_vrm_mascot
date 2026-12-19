// Timings for data/hayama/greeting.wav only. Chinese word cues come from
// the local voice. The three two-syllable words are split at energy valleys.
export const LINE = '嗨，我是羽山。準備好了嗎？一起跑步吧！';
export const DURATION = 6.665;
const words = [
  [.100,.405], [.605,.795], [.795,1.080], [1.080,1.295], [1.295,1.690],
  [2.540,2.814], [2.814,3.035], [3.035,3.265], [3.265,3.430], [3.430,3.755],
  [4.605,4.813], [4.813,5.045], [5.045,5.340], [5.340,5.520], [5.520,5.915],
];

// Place closures before b/p/m, round the vowel in 羽, and let compound
// vowels travel between two shapes. Unnamed keys are closed lips.
const keys = [
  [0], [.068], [.185,'aa',.86], [.34,'ih',.76], [.423],
  [.57], [.64,'ou',.8], [.738,'oh',.94], [.805,'ee',.23], [.96,'ih',.76],
  [1.045,'ih',.24], [1.17,'ou',.92], [1.286,'ih',.35], [1.47,'aa',.82], [1.67],
  [2.50], [2.642,'ou',.73], [2.729,'ee',.4], [2.785], [2.832],
  [2.916,'ee',.84], [3.014,'ih',.7], [3.122,'aa',.9], [3.226,'oh',.8],
  [3.319,'ee',.52], [3.389], [3.461], [3.581,'aa',.86], [3.757],
  [4.56], [4.696,'ih',.9], [4.79,'ih',.2], [4.934,'ih',.96],
  [5.012], [5.096], [5.175,'aa',.93], [5.28,'oh',.77], [5.324],
  [5.39], [5.46,'ou',.93], [5.514], [5.57], [5.66,'aa',.9], [5.828], [DURATION],
];

export function sampleSpeech(seconds) {
  const time = Number.isFinite(seconds) ? Math.max(0, Math.min(DURATION,seconds)) : 0;
  const end = keys.findIndex(([t]) => t >= time);
  const [from, a, wa] = keys[Math.max(0,end-1)], [to, b, wb] = keys[end];
  const t = to === from ? 0 : (time-from)/(to-from);
  const mix = t*t*(3-2*t);
  const mouth = {};
  if (a) mouth[a] = wa*(1-mix);
  if (b) mouth[b] = (mouth[b] ?? 0) + wb*mix;
  // Small lead-ins to the question and the invitation. Pose by media time
  // so pausing or seeking lands on the same gesture as normal playback.
  const ease = v => v*v*(3-2*v);
  const beat = (at,width) => ease(Math.max(0,1-Math.abs(time-at)/width));
  // Close briskly, hold for a frame even at 30 fps, then open more slowly.
  const blink = at => ease(1-Math.min(1, Math.max(0,Math.abs(time-at)-.022)/(time<at ? .07 : .12)));
  const question = time > 2 && time < 4;
  return {
    mouth,
    x: -.52*beat(2.21,.55) + .38*beat(4.32,.48),
    y: .34*beat(2.28,.52) - .18*beat(4.36,.52),
    nod: .065*beat(.48,.4) - .035*beat(3.55,.69) + .055*beat(5.71,.42),
    tilt: -.045*beat(.31,.55) + .071*beat(3.49,.91) - .042*beat(5.22,.74),
    word:words.findIndex(([start,stop]) => time>=start && time<stop),
    blink:blink(1.98) + blink(4.08) + blink(6.16),
    brow:question ? 'browLeft' : 'browSurprise',
    browWeight:question ? .97*beat(3.56,.72) : .58*beat(.23,.35)+.76*beat(5.18,.65),
  };
}
