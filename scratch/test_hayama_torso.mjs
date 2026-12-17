import assert from 'node:assert/strict';
import { createStudioTorso, createRunTorso } from '../js/HayamaTorso.js';
import { sampleIdle } from '../js/HayamaIdle.js';
import { RUN_FROM, SECONDARY_HZ } from '../js/AuditionTimeline.js';

const keys = ['torsoBreath','torsoReach','torsoRise','torsoFall'];
const rig = () => {
  const elements = Array(16).fill(0), weights = {};
  return {
    elements, weights,
    humanoid:{getRawBoneNode:() => ({matrixWorld:{elements}})},
    expressionManager:{
      getExpression:key => keys.includes(key),
      setValue(key, value) {
        assert.ok(keys.includes(key) && value >= 0 && value <= 1);
        weights[key] = value;
      },
    },
  };
};
assert.equal(createStudioTorso({}),null);
assert.equal(createRunTorso({},1),null);
for (const rate of [30,60,120]) {
  const vrm = rig(), w = vrm.weights;
  const pose = createStudioTorso(vrm);
  for (let i=0; i<=rate; i++) pose(i*1000/rate,'idle',sampleIdle(i/rate).breath,0);
  assert.ok(w.torsoBreath>.7 && w.torsoBreath<sampleIdle(1).breath);
  assert.equal(w.torsoReach,0);
  for (let i=1; i<=rate; i++) pose(1000+i*1000/rate,'wave',0,Math.min(1,3*i/rate));
  assert.ok(w.torsoReach>.98 && w.torsoBreath<.001);
  let rise = 0, fall = 0;
  for (let i=1; i<=rate; i++) {
    pose(2000+i*1000/rate,'idle',0,0);
    assert.equal(w.torsoRise*w.torsoFall,0);
    rise = Math.max(rise,w.torsoRise);
    fall = Math.max(fall,w.torsoFall);
  }
  assert.ok(rise>.08 && fall>.03);
  assert.ok(w.torsoReach+w.torsoRise+w.torsoFall<.001);
  for (const motion of ['still',null]) {
    pose(4000,'wave',0,1);
    pose(4010,motion,1,1);
    assert.deepEqual(Object.values(w),[0,0,0,0]);
  }
  pose(10000,'idle',.5,0);
  assert.deepEqual(Object.values(w),[.5,0,0,0]);
}

function run(height) {
  const vrm = rig(), track = createRunTorso(vrm,height);
  for (let i=0; i<=3*SECONDARY_HZ; i++) {
    const y = .7 + (i<=SECONDARY_HZ ? .012*Math.sin(i*4*Math.PI/SECONDARY_HZ) : 0);
    vrm.elements[13] = y*height;
    track.record();
  }
  const sample = frame => {
    track.seek(RUN_FROM+frame/SECONDARY_HZ);
    const {torsoReach,torsoBreath,torsoRise,torsoFall} = vrm.weights;
    assert.equal(torsoReach+torsoBreath+torsoRise*torsoFall,0);
    return torsoRise-torsoFall;
  };
  const half = sample(13.5);
  assert.ok(Math.abs(half-(sample(13)+sample(14))/2)<1e-8);
  assert.equal(sample(0),0);
  assert.equal(sample(3*SECONDARY_HZ),0);
  assert.equal(sample(13.5),half);
  const frames = Array.from({length:SECONDARY_HZ},(_,i)=>sample(i));
  assert.ok(Math.max(...frames)>.2 && Math.min(...frames)<-.2);
  return frames;
}
const small = run(.85), large = run(1.18);
assert.ok(small.every((x,i)=>Math.abs(x-large[i])<1e-8));
console.log('PASS torso breathing, raised arm, damping, still, scaling and run seek');
