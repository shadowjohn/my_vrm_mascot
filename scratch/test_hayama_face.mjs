import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { sampleAudition } from '../js/AuditionTimeline.js';
import { FACE_KEYS, VOWELS, applyHayamaFace, runningFace, scanEyes } from '../js/HayamaFace.js';
import { DURATION, LINE, sampleSpeech } from '../js/HayamaSpeech.js';

const near = (a,b) => assert.ok(Math.abs(a-b)<1e-8, `${a} != ${b}`);
const brows = ['browLeft','browRight','browFurrow','browSurprise'];
assert.deepEqual([...VOWELS].sort(), ['aa','ee','ih','oh','ou']);
const layers = [
  ['blink','happyEyes','focusedEyes'],
  ['happyBrow','focusedBrow',...brows],
  ['mouthHappy','mouthFocused',...VOWELS],
];
// Keep one rig across changes to catch weights left over from a previous mode.
const weights = {};
const vrm = {
  lookAt: {},
  expressionManager: { setValue(key,value) {
    assert.ok(FACE_KEYS.includes(key) && value>=0 && value<=1, `${key}: ${value}`);
    weights[key] = value;
  } },
};
function face(options) {
  applyHayamaFace(vrm,options);
  for (const keys of layers) {
    assert.ok(keys.reduce((sum,key)=>sum+weights[key],0)<=1+1e-8, keys.join(','));
  }
  const {yaw,pitch} = vrm.lookAt;
  assert.ok(Math.hypot(yaw/30,pitch/20)<=1+1e-8);
  // A signed zero from the negative gaze sweep is still straight ahead.
  return {...weights,yaw:yaw||0,pitch:pitch||0};
}

const neutral = face({});
assert.ok(Object.values(neutral).every(v=>v===0));
const mixed = face({happy:1, focused:.6, blink:.25, brow:'browRight', browWeight:.5});
near(mixed.happyEyes,.3);
near(mixed.focusedEyes,.45);
near(mixed.happyBrow,.2);
near(mixed.focusedBrow,.3);
near(mixed.browRight,.5);
near(mixed.mouthHappy,.4);
near(mixed.mouthFocused,.6);
for (const brow of brows) {
  const shut = face({happy:1, blink:2, brow, mouth:{aa:1,ih:1,oh:-1,ee:NaN}});
  assert.equal(shut[brow],1);
  assert.equal(shut.blink,1);
  assert.equal(shut.happyEyes+shut.focusedEyes,0);
  assert.equal(shut.aa,.5);
  assert.equal(shut.ih,.5);
  assert.equal(shut.mouthHappy+shut.mouthFocused,0);
}
assert.deepEqual(face({}),neutral);
// Only rigs with the extra eye, brow and mouth layers support surprise.
assert.deepEqual(face({surprised:1}),neutral);
const extra = ['surprisedEyes','surprisedBrow','mouthSurprised'];
const mix = {};
const xiaomi = {lookAt:{}, expressionManager:{
  getExpression:name => extra.includes(name) || name === 'mouthClosed',
  setValue:(name,value) => {mix[name] = value;},
}};
applyHayamaFace(xiaomi,{surprised:1});
assert.deepEqual(extra.map(key=>mix[key]),[1,1,1]);
applyHayamaFace(xiaomi,{surprised:1, blink:.8, brow:'browLeft', browWeight:.6, mouth:{ih:1}});
near(mix.surprisedEyes,.2);
near(mix.surprisedBrow,.4);
near(mix.browLeft,.6);
near(mix.mouthSurprised,0);
near(mix.ih,1);
near(mix.mouthClosed,0);
applyHayamaFace(xiaomi,{surprised:1,mouth:{}});
near(mix.mouthClosed,1);
near(mix.mouthSurprised,0);
applyHayamaFace(xiaomi,{mouth:{aa:.2,ih:.3}});
near(mix.mouthClosed,.5);
applyHayamaFace(xiaomi,{mouth:{aa:.9,ih:.7}});
near(mix.mouthClosed,0);
applyHayamaFace(xiaomi,{happy:1});
near(mix.mouthClosed,0);
assert.deepEqual(extra.map(key=>mix[key]),[0,0,0]);
near(mix.happyEyes,1);
for (const [x,y,yaw,pitch] of [[3,0,30,0],[-2,0,-30,0],[0,5,0,-20],[0,-3,0,20],[3,4,18,-16]]) {
  const full = face({x,y}), focused = face({x,y,focused:1});
  near(full.yaw,yaw);
  near(full.pitch,pitch);
  near(focused.yaw,yaw*.3);
  near(focused.pitch,pitch*.3);
}
assert.deepEqual(face({x:NaN,y:1,blink:Infinity}),neutral);
for (const [i,[x,y]] of [[0,0],[-1,0],[1,0],[0,1],[0,-1],[0,0]].entries()) {
  assert.deepEqual(scanEyes(i+.25),{x,y,blink:0});
  assert.deepEqual(scanEyes(i+6.25),scanEyes(i+.25));
}
near(scanEyes(2.095).x,0);
near(scanEyes(5.5).blink,1);
for (const bad of [-.1,NaN,Infinity]) assert.deepEqual(scanEyes(bad),scanEyes(0));

const run = t => face(runningFace(t,sampleAudition(t).weight));
const times = [0,.58,.67,1.36,2.24,3.54,3.85,5];
const frames = times.map(run);
assert.deepEqual(frames[0],neutral);
near(frames[1].blink,1);
assert.ok(frames[2].browLeft>.8 && frames[2].yaw<0);
assert.ok(frames[4].focusedEyes>.5 && frames[4].mouthFocused>.5);
near(frames[5].blink,1);
near(frames.at(-1).mouthHappy,1);
for (const i of [4,4,0,7,1,6,3,0]) assert.deepEqual(run(times[i]),frames[i]);
for (const yaw of [-Math.PI/2,-1.166,-1]) {
  const lead = runningFace(3.79,0,yaw);
  const stop = runningFace(5,0,yaw);
  assert.ok(lead.x<-.5 && lead.headYaw>-.2);
  near(stop.headYaw,-.86);
  near(stop.headYaw+stop.x*Math.PI/6, Math.max(yaw,-.86-Math.PI/6));
  near(stop.y*Math.PI/9-stop.headPitch,.15);
  near(runningFace(0,0,yaw).headYaw,0);
}

// Check the delivered PCM and compare the 15 highlights with the voice cues,
// including the three within-word valleys measured during synthesis.
const wav = readFileSync(new URL('../data/hayama/greeting.wav',import.meta.url));
assert.equal(wav.toString('ascii',0,4),'RIFF');
assert.equal(wav.toString('ascii',8,16),'WAVEfmt ');
assert.equal(wav.toString('ascii',36,40),'data');
assert.equal(wav.readUInt32LE(4)+8,wav.length);
assert.equal(wav.readUInt32LE(40)+44,wav.length);
assert.deepEqual([20,22,32,34].map(i=>wav.readUInt16LE(i)),[1,1,2,16]);
const rate = wav.readUInt32LE(24);
assert.equal(rate,16000);
near((wav.length-44)/(2*rate),DURATION);
const samplesPerMs = rate/1000;
assert.equal(LINE,'嗨，我是羽山。準備好了嗎？一起跑步吧！');
const intervals = [
  [100,405],[605,795],[795,1080],[1080,1295],[1295,1690],
  [2540,2814],[2814,3035],[3035,3265],[3265,3430],[3430,3755],
  [4605,4813],[4813,5045],[5045,5340],[5340,5520],[5520,5915],
];
assert.equal(intervals.length,LINE.replace(/[，。？！]/g,'').length);
const energy = (a,b) => {
  let squares = 0;
  for (let j=a*samplesPerMs; j<b*samplesPerMs; j++) squares += wav.readInt16LE(44+2*j)**2;
  return Math.sqrt(squares/((b-a)*samplesPerMs));
};
for (const [i,[a,b]] of intervals.entries()) {
  assert.equal(sampleSpeech(a/1000).word,i);
  assert.equal(sampleSpeech((b-1)/1000).word,i);
  assert.equal(sampleSpeech(b/1000).word,intervals[i+1]?.[0]===b ? i+1 : -1);
  assert.ok(energy(a,b)>150, `Silent syllable ${i}`);
}
for (const [a,b] of [[0,50],[450,550],[1750,2480],[3820,4540],[6000,6665]]) {
  assert.ok(energy(a,b)<100);
  assert.equal(sampleSpeech((a+b)/2000).word,-1);
}
const speak = t => face({happy:1,...sampleSpeech(t)});
for (const t of [0,.5,1.98,2.814,3.43,4.08,5.045,5.34,5.52,6.16,DURATION]) {
  const pose = speak(t);
  assert.ok(layers[2].every(k=>pose[k]===0), `Open lips at ${t}`);
}
for (const [key,t] of [['aa',.185],['ih',.96],['ou',1.17],['ee',2.916],['oh',.738]]) {
  assert.ok(speak(t)[key]>.7, key);
}
for (let ms=0; ms<=DURATION*1000; ms+=5) speak(ms/1000);
assert.equal(speak(1.98).blink,1);
for (const t of [1.98,4.08,6.16]) assert.equal(speak(Math.round(t*30)/30).blink,1);
assert.ok(sampleSpeech(2.21).x<-.5 && sampleSpeech(4.32).x>.35);
assert.ok(sampleSpeech(3.56).tilt>.06);
assert.deepEqual(sampleSpeech(NaN),sampleSpeech(0));
assert.deepEqual(sampleSpeech(20),sampleSpeech(DURATION));
assert.deepEqual(run(0),neutral);
console.log('PASS face layers, gaze, scan, replay, PCM duration, 15 syllables, closures and 5 vowels');
