import assert from 'node:assert/strict';

import {
  filterPreviewTracks,
  repairInvalidRestHips,
  stabilizeHipsPosition,
} from '../js/VrmaPreviewGuard.js';

function animation(restY, firstTrackY) {
  return {
    restHipsPosition: { y: restY },
    humanoidTracks: {
      translation: new Map([
        ['hips', { values: new Float32Array([0, firstTrackY, 0]) }],
      ]),
    },
  };
}

function vrm() {
  const names = {
    hips: 'Normalized_Hips',
    head: 'Normalized_Head',
    chest: 'Normalized_Chest',
    leftUpperArm: 'Normalized_LeftUpperArm',
    leftUpperLeg: 'Normalized_LeftUpperLeg',
  };
  return {
    humanoid: {
      normalizedRestPose: { hips: { position: [0, 0.9, 0] } },
      getNormalizedBoneNode(name) {
        return names[name] ? { name: names[name] } : null;
      },
    },
  };
}

function testRepairsInvalidRestHips() {
  const negative = animation(-0.272, 0.628);
  assert.equal(repairInvalidRestHips(negative), true);
  assert.equal(Number(negative.restHipsPosition.y.toFixed(4)), 0.628);

  const zero = animation(0, 0);
  assert.equal(repairInvalidRestHips(zero), true);
  assert.equal(zero.restHipsPosition.y, 1);

  const valid = animation(1.043, 1.007);
  assert.equal(repairInvalidRestHips(valid), false);
  assert.equal(valid.restHipsPosition.y, 1.043);
}

function testStabilizesHipsAtTargetHeight() {
  const clip = {
    tracks: [{
      name: 'Normalized_Hips.position',
      values: new Float32Array([0.4, 1.2, 2.5, 0.6, 1.3, 2.8]),
    }],
  };

  stabilizeHipsPosition(clip, vrm());

  assert.deepEqual(
    Array.from(clip.tracks[0].values, (value) => Number(value.toFixed(4))),
    [0, 0.9, 0, 0, 1, 0],
  );
}

function testUpperBodyMotionsCannotMoveHeadOrLegs() {
  const clip = {
    tracks: [
      { name: 'Normalized_Hips.position' },
      { name: 'Normalized_Hips.quaternion' },
      { name: 'Normalized_Head.quaternion' },
      { name: 'Normalized_Chest.quaternion' },
      { name: 'Normalized_LeftUpperArm.quaternion' },
      { name: 'Normalized_LeftUpperLeg.quaternion' },
    ],
  };

  filterPreviewTracks(clip, vrm(), 'victory');
  assert.deepEqual(clip.tracks.map((track) => track.name), [
    'Normalized_Chest.quaternion',
    'Normalized_LeftUpperArm.quaternion',
  ]);
}

testRepairsInvalidRestHips();
testStabilizesHipsAtTargetHeight();
testUpperBodyMotionsCannotMoveHeadOrLegs();
console.log('PASS VRMA preview guard');
