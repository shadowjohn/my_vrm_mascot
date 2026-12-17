import assert from 'node:assert/strict';
import { poseIdle, sampleIdle } from '../js/HayamaIdle.js';

const names = ['spine','chest','neck','head'];
for (const side of ['left','right']) {
  for (const bone of ['Shoulder','UpperArm','LowerArm','Hand']) names.push(side+bone);
}
function pose(t, strength, gestures) {
  const bones = Object.fromEntries(names.map(name=>[name,{rotation:{x:0,y:0,z:0}}]));
  bones.rightUpperArm.rotation.z = 1.07;
  bones.leftUpperArm.rotation.z = -1.07;
  bones.rightHand.rotation.x = -.45;
  // Both leg chains descend from the hips. No access to this branch,
  // global scale or raw bones is needed to animate a planted idle.
  const vrm = {humanoid:{getNormalizedBoneNode(name) {
    assert.ok(names.includes(name), 'Unexpected idle joint '+name);
    return bones[name];
  }}};
  poseIdle(vrm,sampleIdle(t),strength,gestures);
  return Object.fromEntries(names.map(name=>[name,bones[name].rotation]));
}

for (const t of [undefined,-1,NaN,Infinity,-Infinity]) assert.deepEqual(sampleIdle(t),sampleIdle(0));
const rest = pose(0);
for (const strength of [0,-1,NaN,Infinity]) assert.deepEqual(pose(5.64,strength),rest);
assert.deepEqual(pose(5.64,2,3),pose(5.64));
const raised = pose(5.64), quiet = pose(5.64,1,0);
assert.ok(raised.rightHand.x < -.61 && raised.rightLowerArm.y > .45);
assert.equal(quiet.rightHand.x,-.45);
assert.equal(quiet.head.y,0);
assert.ok(quiet.chest.x<-.04);
const half = pose(5.64,.5);
for (const name of names) {
  for (const axis of ['x','y','z']) {
    const target = (rest[name][axis]+raised[name][axis])*.5;
    assert.ok(Math.abs(half[name][axis]-target)<1e-9);
  }
}

// Forward kinematics on the breath-only pose. Use the bind heights and
// jacket depth from scripts/hayama/{build,body}.py in scalp-height units.
const inhale = pose(1.32,1,0);
const pitch = inhale.spine.x + inhale.chest.x;
const chestY = .43 + .08*Math.cos(inhale.spine.x);
const front = chestY + .036*Math.cos(pitch) - .139*Math.sin(pitch) - .546;
const lift = chestY + (.045 + .107*Math.sin(inhale.leftShoulder.z))*Math.cos(pitch) - .555;
assert.ok(front > .004 && front < .007 && lift > .004 && lift < .007);
assert.equal(inhale.leftShoulder.z,-inhale.rightShoulder.z);
assert.ok(Math.abs(pitch+inhale.neck.x+inhale.head.x)<.012);

let previous = sampleIdle(0), blinks=0, breaths=0;
for (let frame=1;frame<=42*60;frame++) {
  const s = sampleIdle(frame/60);
  for (const key of ['blink','browWeight','breath','shoulder','rightArm','rightWrist','leftArm']) {
    assert.ok(s[key]>=0 && s[key]<=1,key);
  }
  // Only the glance at the lowered hand reaches toward the edge of the eye.
  const t = frame/60 % 21;
  assert.ok(Math.hypot(s.x,s.y) < (t>=4.9 && t<=6.12 ? .95 : .6));
  assert.ok(['auto','browLeft','browRight'].includes(s.brow));
  assert.ok(Math.abs(s.shift)<.04 && Math.abs(s.turn)<.12);
  for (const key of ['breath','shoulder','nod','shift','turn','tilt','rightArm','rightWrist','leftArm']) {
    assert.ok(Math.abs(s[key]-previous[key])<.07, 'Jump at frame '+frame+' in '+key);
  }
  if (s.blink===1 && previous.blink<1) blinks++;
  if (s.breath>.5 && previous.breath<=.5) breaths++;
  previous=s;
}
assert.equal(blinks,14);
assert.ok(breaths>=9 && breaths<=11);
assert.ok(sampleIdle(1.7).x>.4 && sampleIdle(1.7).turn===0);
assert.equal(sampleIdle(2.14).brow,'browLeft');
assert.equal(sampleIdle(10.98).brow,'browRight');
assert.ok(sampleIdle(5.64).x<-.55 && sampleIdle(5.64).y<-.65);
assert.deepEqual(pose(5.64),raised);
assert.deepEqual(pose(0),rest);
console.log('PASS planted idle, replay, gaze, strength and breath. Chest lift',front,'shoulder lift',lift);
