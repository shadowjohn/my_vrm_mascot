import assert from 'node:assert/strict';
import { bakeHayamaHair, createStudioHair } from '../js/HayamaHair.js';
import { RUN_FROM, AUDITION_SECONDS } from '../js/AuditionTimeline.js';

// One scalar replaces a rotation here so the test can observe interpolation
// and aliasing without WebGL or a copy of the three-vrm runtime.
const bone = {
  quaternion: {
    angle:0,
    clone() { return {angle:this.angle}; },
    slerpQuaternions(a, b, t) { this.angle = a.angle*(1-t) + b.angle*t; },
  },
  updateMatrix() { this.displayed = this.quaternion.angle; },
};
let poseTime, count = 0;
const spring = {
  joints: new Set([{bone}]),
  reset() { bone.quaternion.angle = 0; },
  update(dt) {
    count++;
    assert.ok(Math.abs(poseTime-RUN_FROM-count*dt) < 1e-8);
    bone.quaternion.angle += dt;
  },
};
const seek = bakeHayamaHair(spring, t=>{poseTime=t;});
assert.equal(poseTime, AUDITION_SECONDS);
assert.equal(count, (AUDITION_SECONDS-RUN_FROM)*60);
const steps = count;
for (const time of [0, RUN_FROM, 1.873, 4.15, 1.873, 1.873, AUDITION_SECONDS, 0]) {
  seek(time);
  assert.ok(Math.abs(bone.displayed-Math.max(0,time-RUN_FROM)) < 1e-8);
}
assert.equal(count, steps);
const shape = {type:'capsule', radius:.05};
const sphere = {type:'sphere',radius:.168};
const settings = {hitRadius:.011};
const scaled = {
  colliders:[{shape},{shape:sphere}], joints:new Set([{bone, settings}]),
  reset() { bone.quaternion.angle = 0; },
  update() {},
};
for (const ratio of [.85, 1.18, 1]) {
  bakeHayamaHair(scaled, () => {
    assert.equal(shape.radius,.05*ratio);
    assert.equal(sphere.radius,.168*ratio);
    assert.equal(settings.hitRadius,.011*ratio);
  },ratio);
  assert.equal(shape.radius,.05);
  assert.equal(sphere.radius,.168);
  assert.equal(settings.hitRadius,.011);
}
assert.throws(()=>bakeHayamaHair(scaled,()=>{ throw Error('pose'); },.85), /pose/);
assert.equal(shape.radius,.05);
assert.equal(settings.hitRadius,.011);
console.log('PASS fixed-step hair, fractional sample, paused seek, reverse seek and replay');

assert.equal(createStudioHair({}),null);
function studio(rate) {
  const q = angle => ({
    angle,
    clone() { return q(this.angle); },
    copy(src) { this.angle = src.angle; },
    slerpQuaternions:bone.quaternion.slerpQuaternions,
  });
  const rig = new Map();
  const getNormalizedBoneNode = name => {
    if (!rig.has(name)) rig.set(name,{quaternion:q(0)});
    return rig.get(name);
  };
  const head = getNormalizedBoneNode('head').quaternion;
  const ticks = [], capsule = {type:'capsule',radius:.05};
  const springSettings = {hitRadius:.012, stiffness:1.5, dragForce:.09};
  let raw, resets = 0;
  const driver = createStudioHair({
    humanoid:{getNormalizedBoneNode, update() { raw = head.angle; }},
    scene:{updateMatrixWorld() {}},
    update(dt) { assert.equal(dt,0); },
    springBoneManager:{
      colliders:[{shape:capsule}],
      joints:new Set([{bone:{name:'HairTassel'}, settings:springSettings}]),
      reset() { resets++; },
      update(dt) { assert.equal(dt,1/60); ticks.push(raw); },
    },
  });
  const recipe = {height:100,build:100,faceWidth:100};
  function sample(t, motion) {
    head.angle = motion === 'turn' ? -.43 : 0;
    return driver(t, motion, recipe);
  }
  assert.equal(sample(0,'idle'),false);
  assert.equal(sample(100,'turn'),true);
  assert.equal(head.angle,0);
  ticks.length = 0;
  for (let i=1; i<=2*rate; i++) sample(100+i*1000/rate,'turn');
  assert.equal(ticks.length,120);
  assert.ok(ticks[0]<0 && ticks[0]>ticks[1] && ticks[1]>ticks[2]);
  assert.ok(ticks[12]<-.17 && ticks[12]>-.25);
  assert.equal(ticks.at(-1),-.43);
  assert.equal(sample(2100,'turn'),false);
  assert.equal(sample(60000,'wave'),true);
  assert.equal(ticks.length,120);
  assert.equal(head.angle,-.43);
  sample(60100,'wave');
  assert.ok(head.angle>-.43 && head.angle<0);
  assert.equal(sample(60120,null),false);
  assert.equal(sample(60140,'turn'),true);
  assert.equal(head.angle,0);
  sample(60200,'idle');
  assert.equal(sample(60210,'still'),false);
  const n = resets;
  for (const height of [85,118,100]) {
    recipe.height = height;
    sample(60300,'idle');
    assert.equal(capsule.radius,.05*(height/100));
    assert.equal(springSettings.hitRadius,.012*(height/100));
  }
  assert.equal(resets,n+3);
  const count = ticks.length;
  sample(62000,'idle');
  sample(500,'idle');
  assert.equal(ticks.length,count);
  assert.equal(resets,n+5);
}
for (const rate of [30,60,120]) studio(rate);
console.log('PASS studio turn, interruption, rest, sleep, scale and 30/60/120 Hz sampling');
