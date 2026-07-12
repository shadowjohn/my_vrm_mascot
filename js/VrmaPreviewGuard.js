const INVALID_HIPS_Y = 0.001;
const UPPER_BODY_MOTIONS = new Set(['victory', 'salute', 'attack']);
const UPPER_BODY_BONES = [
  'spine', 'chest', 'upperChest',
  'leftShoulder', 'leftUpperArm', 'leftLowerArm', 'leftHand',
  'rightShoulder', 'rightUpperArm', 'rightLowerArm', 'rightHand',
  'leftThumbMetacarpal', 'leftThumbProximal', 'leftThumbDistal',
  'leftIndexProximal', 'leftIndexIntermediate', 'leftIndexDistal',
  'leftMiddleProximal', 'leftMiddleIntermediate', 'leftMiddleDistal',
  'leftRingProximal', 'leftRingIntermediate', 'leftRingDistal',
  'leftLittleProximal', 'leftLittleIntermediate', 'leftLittleDistal',
  'rightThumbMetacarpal', 'rightThumbProximal', 'rightThumbDistal',
  'rightIndexProximal', 'rightIndexIntermediate', 'rightIndexDistal',
  'rightMiddleProximal', 'rightMiddleIntermediate', 'rightMiddleDistal',
  'rightRingProximal', 'rightRingIntermediate', 'rightRingDistal',
  'rightLittleProximal', 'rightLittleIntermediate', 'rightLittleDistal',
];

export function repairInvalidRestHips(vrmAnimation, fallbackY = 1) {
  const restHips = vrmAnimation?.restHipsPosition;
  if (!restHips || (Number.isFinite(restHips.y) && restHips.y >= INVALID_HIPS_Y)) return false;

  const sourceTrackY = Number(vrmAnimation.humanoidTracks?.translation?.get('hips')?.values?.[1]);
  restHips.y = Number.isFinite(sourceTrackY) && Math.abs(sourceTrackY) >= INVALID_HIPS_Y
    ? Math.abs(sourceTrackY)
    : fallbackY;
  return true;
}

export function stabilizeHipsPosition(clip, vrm) {
  const hipsNode = vrm?.humanoid?.getNormalizedBoneNode?.('hips');
  const targetY = Number(vrm?.humanoid?.normalizedRestPose?.hips?.position?.[1]);
  if (!hipsNode || !Number.isFinite(targetY)) return false;

  const track = clip?.tracks?.find((item) => item.name === `${hipsNode.name}.position`);
  if (!track?.values?.length) return false;

  const firstY = Number(track.values[1]);
  for (let index = 0; index < track.values.length; index += 3) {
    const sourceY = Number(track.values[index + 1]);
    track.values[index] = 0;
    track.values[index + 1] = targetY + (
      Number.isFinite(sourceY) && Number.isFinite(firstY) ? sourceY - firstY : 0
    );
    track.values[index + 2] = 0;
  }
  return true;
}

export function filterPreviewTracks(clip, vrm, motionName) {
  if (!UPPER_BODY_MOTIONS.has(motionName)) return false;

  const allowedNodes = new Set(UPPER_BODY_BONES.flatMap((boneName) => {
    const node = vrm?.humanoid?.getNormalizedBoneNode?.(boneName);
    return node ? [node.name] : [];
  }));
  clip.tracks = clip.tracks.filter((track) => {
    const separator = track.name.lastIndexOf('.');
    return separator > 0
      && track.name.slice(separator + 1) === 'quaternion'
      && allowedNodes.has(track.name.slice(0, separator));
  });
  return true;
}
