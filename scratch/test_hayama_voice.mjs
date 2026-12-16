import assert from 'node:assert/strict';
import { createVoice } from '../js/HayamaVoice.js';

// Standalone Node process. Every stream, element and audio graph is synthetic.
const contexts = [], urls = new Map(), changes = [];
let calls = 0, request, serial = 0;
const devices = {getUserMedia(options) { calls++; return request(options); }};
Object.defineProperty(globalThis,'navigator',{value:{mediaDevices:devices},configurable:true});
globalThis.window = globalThis;
URL.createObjectURL = file => {
  const url = 'blob:fake-'+(++serial);
  urls.set(url,file);
  return url;
};
URL.revokeObjectURL = url => assert.ok(urls.delete(url));
globalThis.Audio = class {
  play() { this.playing=true; return urls.get(this.src).play?.(); }
  pause() { this.playing=false; }
  removeAttribute(key) { delete this[key]; }
  load() { this.unloaded=!this.src; }
};
const node = () => ({
  outputs:[], connect(target) { this.outputs.push(target); return target; },
  disconnect() { this.disconnected=true; },
});
globalThis.AudioContext = class {
  sampleRate = 48000;
  destination = {};
  constructor() { contexts.push(this); }
  createAnalyser() {
    return this.analyser = {
      ...node(), get frequencyBinCount() { return this.fftSize/2; },
      getFloatTimeDomainData(data) { data.fill(0); },
      getFloatFrequencyData(data) { data.fill(-Infinity); },
    };
  }
  createMediaElementSource(audio) { this.audio=audio; return this.source=node(); }
  createMediaStreamSource(stream) { this.stream=stream; return this.source=node(); }
  async resume() {}
  async close() { this.closed=true; }
};
function microphone() {
  const tracks = [{stops:0,stop() { this.stops++; }}];
  return {getAudioTracks:()=>tracks,getTracks:()=>tracks,track:tracks[0]};
}
function released(ctx) {
  assert.ok(ctx.closed && ctx.analyser.disconnected);
  if (ctx.source) assert.ok(ctx.source.disconnected);
  if (ctx.stream) assert.equal(ctx.stream.track.stops,1);
  if (ctx.audio) assert.ok(ctx.audio.unloaded && !ctx.audio.playing);
}

const voice = createVoice((...args)=>changes.push(args));
const frame = () => voice.sample(1/60);
function stopped(message) {
  assert.equal(voice.kind,undefined);
  assert.equal(frame(),null);
  assert.equal(urls.size,0);
  assert.equal(changes.at(-1)[0],'');
  if (message) assert.match(changes.at(-1)[1],message);
  released(contexts.at(-1));
}
assert.equal(frame(),null);
assert.equal(contexts.length,0);
assert.equal(calls,0);
const cancelled = voice.start();
voice.stop(); // Cancel while the context is resuming, before asking for access.
await cancelled;
stopped();
assert.equal(calls,0);

request = async () => { throw {name:'NotAllowedError'}; };
await voice.start();
stopped(/權限/);
request = microphone;
await voice.start();
const mic = contexts.at(-1);
assert.ok(voice.kind==='mic' && frame().level===0);
assert.deepEqual(mic.source.outputs,[mic.analyser]);
assert.deepEqual(mic.analyser.outputs,[]); // No monitoring via ctx.destination.
await voice.start({});
released(mic);
const file = contexts.at(-1);
assert.ok(file.audio.playing && urls.has(file.audio.src));
assert.deepEqual(file.source.outputs,[file.analyser]);
assert.deepEqual(file.analyser.outputs,[file.destination]);
mic.stream.track.onended?.();
assert.equal(voice.kind,'file');
file.audio.onended();
stopped();
await voice.start({play:async()=>{ throw Error('decode failed'); }});
stopped(/無法播放/);
await voice.start({});
contexts.at(-1).audio.onerror();
stopped(/無法播放/);

// The user switched to a file while permission was pending. Neither a late
// grant nor a late refusal may replace the new graph or its UI status.
for (const grant of [true,false]) {
  let finish;
  const late = microphone();
  request = () => new Promise((resolve,reject)=>{
    finish = () => grant ? resolve(late) : reject({name:'NotAllowedError'});
  });
  const pending = voice.start();
  await Promise.resolve();
  assert.equal(frame(),null);
  voice.stop();
  stopped();
  await voice.start({});
  const count = changes.length;
  finish();
  await pending;
  assert.equal(changes.length,count);
  assert.equal(late.track.stops,Number(grant));
  assert.ok(voice.kind==='file' && frame().level===0);
  voice.stop();
  stopped();
}

// A rejected play promise and stale media events may arrive after a switch.
let rejectPlay;
const pending = voice.start({play:()=>new Promise((_,reject)=>{ rejectPlay=reject; })});
await Promise.resolve();
const stale = contexts.at(-1);
request = microphone;
await voice.start();
released(stale);
const count = changes.length;
rejectPlay(Error('interrupted'));
stale.audio.onerror?.();
stale.audio.onended?.();
await pending;
assert.equal(changes.length,count);
assert.equal(voice.kind,'mic');
contexts.at(-1).stream.track.onended();
stopped(/中斷/);
await voice.start();
voice.stop();
voice.stop();
stopped();
contexts.forEach(released);
console.log('PASS microphone isolation, permission races, file playback, stale errors and complete cleanup');
