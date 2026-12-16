import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createLipSync} from '../js/HayamaLipSync.js';

// Independent Blackman-windowed DFT. Only compute bins used by the analyser.
function spectrum(wave, rate) {
  const n = wave.length;
  const windowed = wave.map((v,i) => {
    const a = 2*Math.PI*i/n;
    return v*(.42-.5*Math.cos(a)+.08*Math.cos(2*a));
  });
  const bins = new Float32Array(n/2).fill(-Infinity);
  for (let k=0; k*rate/n<3500; k++) {
    const a = 2*Math.PI*k/n, c = Math.cos(a), s = Math.sin(a);
    let x = 1, y = 0, re = 0, im = 0;
    for (const v of windowed) {
      re += v*x;
      im += v*y;
      const nx = x*c-y*s;
      y = x*s+y*c;
      x = nx;
    }
    bins[k] = 20*Math.log10(Math.hypot(re,im)/n);
  }
  return bins;
}

function frame(wave,rate) {
  return [wave, spectrum(wave,rate)];
}
function check({mouth, level}, key) {
  const values = Object.values(mouth);
  assert.ok(values.every(x=>x>=0 && x<=1));
  assert.ok(level>=0 && level<=1);
  assert.ok(Math.abs(values.reduce((s,x)=>s+x,0)-level)<1e-6);
  if (key) assert.ok(mouth[key]>.5, key+' '+JSON.stringify(mouth));
  return level;
}

const formants = {aa:[800,1200], ih:[300,2400], ou:[300,800], ee:[500,2100], oh:[500,900]};
for (const [rate,n] of [[16000,512],[44100,2048],[48000,2048],[96000,4096]]) {
  const lip = createLipSync(rate,n);
  const wave = fn=>Float32Array.from({length:n},(_,i)=>fn(i*2*Math.PI/rate));
  let seed = 73;
  const noise = () => ((seed=seed*16807%2147483647)/2147483647 - .5)*.2;
  for (const fn of [()=>0, ()=>.3, t=>.1*Math.sin(60*t), t=>.13*Math.sin(440*t), noise]) {
    const signal = frame(wave(fn),rate);
    assert.equal(check(lip.sample(...signal,.2)),0);
  }
  let filtered = 0;
  for (let j=0; j<8; j++) {
    const room = wave(t=>.06*Math.sin(120*t)+(filtered=.94*filtered+.07*noise()));
    assert.ok(check(lip.sample(...frame(room,rate),1/60))<.15);
  }
  const signal = (a,b,gain=.2) => frame(wave(t=>gain*(Math.sin(100*t)*.33+Math.sin(a*t)+.7*Math.sin(b*t))),rate);
  for (const [key,[a,b]] of Object.entries(formants)) {
    const input = signal(a,b);
    for (let i=0;i<10;i++) check(lip.sample(...input,1/60),i>5 ? key : null);
  }
  lip.reset();
  const aa = signal(...formants.aa), silence = frame(wave(()=>0),rate);
  assert.equal(check(lip.sample(...silence,1/60)),0);
  assert.ok(check(lip.sample(...aa,1/60))>.4);
  const second = check(lip.sample(...aa,1/60));
  lip.reset();
  assert.ok(Math.abs(check(lip.sample(...aa,1/30))-second)<1e-6);
  assert.ok(check(lip.sample(...silence,1/60))<second);
  assert.equal(check(lip.sample(...silence,.18)),0);
  assert.equal(check(lip.sample(...signal(800,1200,.0008),.2)),0);
}

// Hold independent windows from the local greeting. Include the four pauses.
const wav = readFileSync(new URL('../data/hayama/greeting.wav',import.meta.url));
const rate = wav.readUInt32LE(24), n = 1024;
const lip = createLipSync(rate,n);
for (const [time,key] of [[.04],[.24,'aa'],[.64,'ou'],[.738,'oh'],[.96,'ih'],[1.47,'aa'],
    [2],[2.916,'ee'],[3.58,'aa'],[4.2],[4.696,'ih'],[5.46,'ou'],[5.66,'aa'],[6.1]]) {
  const start = Math.round(time*rate)-n/2;
  const wave = Float32Array.from({length:n},(_,i)=>wav.readInt16LE(44+(start+i)*2)/32768);
  const level = check(lip.sample(...frame(wave,rate),.2),key);
  if (!key) assert.equal(level,0);
}
// Stream the same PCM through short, overlapping mic-like windows. The
// visible shapes should vary during speech and settle shut in every pause.
const live = createLipSync(rate,512), seen = new Set();
for (let i=0; i<400; i++) {
  const t = i/60, start = Math.round(t*rate)-512;
  const wave = Float32Array.from({length:512},(_,j)=>start+j<0?0:wav.readInt16LE(44+(start+j)*2)/32768);
  const state = live.sample(...frame(wave,rate),1/60);
  const level = check(state);
  if (level>.2) {
    const keys = Object.keys(state.mouth);
    seen.add(keys.reduce((a,b)=>state.mouth[a]>state.mouth[b]?a:b));
  }
  if (t<.1 || (t>.5 && t<.55) || (t>1.85 && t<2.4) || (t>4 && t<4.5) || t>6.2) {
    assert.ok(level<.08);
  }
}
assert.deepEqual(seen,new Set(Object.keys(formants)));
console.log('PASS live mouth blends, noise gate, response time, four sample rates and real greeting');
