import assert from 'node:assert/strict';
import { hasHayamaFingers, poseHayamaHands } from '../js/HayamaHands.js';

const nodes = new Map();
for (const side of ['left', 'right']) {
  for (const f of ['Thumb', 'Index', 'Middle', 'Ring', 'Little']) {
    const parts = f === 'Thumb' ? ['Metacarpal','Proximal','Distal'] : ['Proximal','Intermediate','Distal'];
    for (const k of parts) {
      const rotation = { set(x,y,z) { this.angles = [x,y,z]; } };
      nodes.set(side+f+k, {rotation});
    }
  }
}
const rig = {humanoid:{getNormalizedBoneNode:name=>nodes.get(name)}};
const sample = (pose, weight) => {
  poseHayamaHands(rig, pose, weight);
  return Object.fromEntries([...nodes].map(([name,node])=>[name, node.rotation.angles]));
};
assert.ok(hasHayamaFingers(rig));
const relaxed = sample('auto'), open = sample('open'), fist = sample('fist');
const point = sample('point'), wave = sample('wave'), run = sample('run');
assert.deepEqual(sample('run',0), relaxed);
assert.deepEqual(sample('wave',0), relaxed);
const halfRun = sample('run', .5);
for (const key of nodes.keys()) {
  assert.ok(fist[key].every(Number.isFinite));
  assert.notDeepEqual(open[key], fist[key]);
  assert.deepEqual(wave[key], key.startsWith('left') ? relaxed[key] : open[key]);
  if (!key.includes('Index')) assert.deepEqual(point[key], fist[key]);
  else assert.equal(point[key][2], open[key][2]);
  if (!key.includes('Thumb')) {
    assert.ok(Math.abs(relaxed[key][2]) < Math.abs(run[key][2]));
    assert.ok(Math.abs(run[key][2]) < Math.abs(fist[key][2]));
  }
  const mirror = key.replace(/^left/, 'right');
  for (const [i,angle] of fist[key].entries()) {
    if (key !== mirror) assert.ok(angle === fist[mirror][i]*(i ? -1 : 1));
    assert.ok(Math.abs(halfRun[key][i]-(run[key][i]+relaxed[key][i])/2) < 1e-10);
  }
}
assert.deepEqual(sample('run'), run);
nodes.delete('rightThumbMetacarpal');
assert.equal(hasHayamaFingers(rig), false);
console.log('PASS 30 mirrored finger joints, gesture selection, wave/run transitions and missing thumb');
