import assert from 'node:assert/strict';
import {sampleAudition} from '../js/AuditionTimeline.js';
import {motionPayload, auditionActor, comicGait, closeRunCycle, softenHayamaLeg} from '../js/AuditionMotion.js';
import {comicActor} from '../js/ComicCharacterRecipe.js';

for (const id of ['hayama','xiaohei','xiaomin','damin','mswei','abao','second','second-one','zhengwei','xiaomi']) {
  assert.equal(auditionActor('?actor='+id),id);
  const query = '?actor='+id+'&style=tall';
  assert.equal(auditionActor(query),id);
  const original = comicActor('?actor='+id);
  const tall = comicActor(query);
  assert.equal(tall.style,'tall');
  assert.equal(tall.height,original.height);
  const {height} = tall;
  const leg = (tall.heads===5.5 ? .456 : .492)*height;
  const q = comicGait(original,height);
  assert.equal(q.speed,(id==='xiaomi' ? 2.03 : 1.87)*height);
  assert.equal(q.contact,original.contactHeight*height);
  const gait = comicGait(tall,height,leg);
  assert.ok(gait.speed>q.speed);
  assert.ok(gait.contact>0 && gait.contact<height*.1);
  const scaled = comicGait(tall,height*.88,leg*.88);
  assert.ok(Math.abs(scaled.speed-gait.speed*.88)<1e-7);
  assert.ok(Math.abs(scaled.contact-gait.contact*.88)<1e-7);
}
for (const query of ['', '?model=hayama', '?actor=https://example.org', '?style=tall', '?actor=../abao&style=tall']) {
  assert.equal(auditionActor(query), 'pool');
}
const bytes = obj => new TextEncoder().encode(JSON.stringify(obj)).buffer;
const original = {asset:{version:'2.0'}, scenes:[{nodes:[0]}], nodes:[{mesh:0, skin:0, name:'hips'}],
  images:[{uri:'Image_0.jpg'}], meshes:[{}], animations:[{}], extensions:{VRMC_vrm_animation:{humanoid:{}}}};
const anim = JSON.parse(motionPayload(bytes(original)));
assert.equal(anim.images, undefined);
assert.equal(anim.meshes, undefined);
assert.deepEqual(anim.nodes, [{name:'hips'}]);
assert.deepEqual(anim.extensions, original.extensions);
assert.deepEqual(anim.animations, original.animations);
const binary = new TextEncoder().encode('glTF').buffer;
assert.equal(motionPayload(binary), binary);
const rig = structuredClone(original);
rig.extensions.VRMC_vrm_animation.humanoid.humanBones = {
  hips:{node:0},leftUpperLeg:{node:1},leftLowerLeg:{node:2},leftFoot:{node:3},
};
rig.nodes = [
  {name:'mixamorig:Hips',translation:[0,-.272,0],children:[1]},
  {translation:[.16,-.04,0],children:[2]}, {translation:[0,.28,0],children:[3]},
  {translation:[0,.26,0]},
];
assert.equal(JSON.parse(motionPayload(bytes(rig))).nodes[0].translation[1], -.272);
const repaired = JSON.parse(motionPayload(bytes(rig),true));
assert.ok(Math.abs(repaired.nodes[0].translation[1] - .58)<1e-6);
rig.nodes[0].translation[1] = .67;
assert.equal(JSON.parse(motionPayload(bytes(rig),true)).nodes[0].translation[1], .67);
const track = {times:Float32Array.from({length:18},(_,i)=>i/24),
  values:Float32Array.from({length:54},(_,i)=>i),getValueSize:()=>3};
const clip = {tracks:[track], duration:17/24, resetDuration(){this.duration=track.times.at(-1)}};
closeRunCycle(clip);
assert.equal(clip.duration, .75);
assert.deepEqual([...track.values.slice(-3)], [0,1,2]);
closeRunCycle(clip);
assert.equal(track.times.length, 19);

// Mirrored quaternion signs represent the same pose. Keep the small turns
// exact, retain the off-axis motion, and round off only the deep folds.
for (const [segment, start, peak, cap, axis] of [
  ['UpperLeg', 74, 109.28, 90, [-1, .001, -.003]],
  ['LowerLeg', 98, 154.55, 120, [.993, -.023, .114]],
]) {
  const rotation = degrees => {
    const half = degrees*Math.PI/360;
    return [...axis.map(x => x*Math.sin(half)/Math.hypot(...axis)), Math.cos(half)];
  };
  const high = rotation(peak);
  const src = Float32Array.of(...rotation(0), ...rotation(50), ...rotation(start),
    ...rotation(start+.1), ...rotation(start+10), ...high, ...high.map(x=>-x));
  const originalValues = src.slice();
  const dst = softenHayamaLeg(segment, src);
  assert.deepEqual(src, originalValues);
  assert.equal(dst.length, src.length);
  assert.deepEqual(dst.slice(0,12), src.slice(0,12));
  const angle = i => Math.acos(Math.abs(dst[4*i+3]))*360/Math.PI;
  assert.ok(Math.abs(angle(3)-(start+.1)) < .0001);
  assert.ok(angle(3)<angle(4) && angle(4)<angle(5));
  assert.ok(angle(5)>cap-1 && angle(5)<cap);
  assert.ok(Math.abs(Math.hypot(...dst.slice(20,24))-1)<1e-6);
  assert.ok(Math.abs(dst[22]/dst[20]-axis[2]/axis[0])<1e-6);
  assert.deepEqual(dst.slice(24), dst.slice(20,24).map(x=>-x));
  const long = softenHayamaLeg(segment, src, true);
  assert.deepEqual(long.slice(0,12),src.slice(0,12));
  const longPeak = Math.acos(Math.abs(long[23]))*360/Math.PI;
  assert.ok(longPeak>angle(5) && longPeak<peak);
  assert.ok(Math.abs(Math.hypot(...long.slice(20,24))-1)<1e-6);
}
for (const [seconds, phase, distance] of [[0,'stand',0],[2.3,'run',1.5],[5,'stop',3]]) {
  const frame = sampleAudition(seconds);
  assert.equal(frame.phase, phase);
  assert.ok(Math.abs(frame.x-distance)<1e-6);
}
console.log('PASS actor, VRMA payload, loop seam, Q and tall gait, leg limits and timeline');
