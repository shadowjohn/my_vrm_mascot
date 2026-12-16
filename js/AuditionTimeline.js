export const AUDITION_SECONDS = 5;
export const SECONDARY_HZ = 60;
export const RUN_FROM = 1;
export const RUN_UNTIL = 3.6;
const smooth = n => { const x = Math.max(0, Math.min(1, n)); return x*x*(3-2*x); };

export function sampleAudition(seconds, distance = 3) {
  const time = Math.max(0, Math.min(AUDITION_SECONDS, Number.isFinite(seconds) ? seconds : 0));
  const phase = time < RUN_FROM ? 'stand' : time < RUN_UNTIL ? 'run' : 'stop';
  const u = Math.max(0, Math.min(1, (time-RUN_FROM)/(RUN_UNTIL-RUN_FROM)));
  return { time, phase, x: distance * smooth(u), weight: smooth(u/.13) * smooth((1-u)/.16), clipTime: Math.max(0, time-RUN_FROM) };
}

// The stage moves the actor. Leave vertical bob and all bone rotations intact.
export function pinHorizontalTranslation(values) {
  if (values.length < 3 || values.length % 3 !== 0) throw new TypeError('Expected position triples');
  const out = values.slice();
  for (let i=0; i<out.length; i+=3) { out[i]=out[0]; out[i+2]=out[2]; }
  return out;
}
