import { getMotionClip } from './MotionClips.js';

/**
 * MotionController — 程序式動作系統
 *
 * 管理 idle / think / presenting / warning 與短動作 clip。
 * 所有動作都是程序式產生（不依賴外部動畫檔），
 * Phase 2 再加入 Mixamo FBX / VRMA 支援。
 *
 * 注意：頭部由 LookAtController 控制，MotionController 不碰 head bone。
 */

/** 取得 VRM bone name 對應 (0.6.7 相容) */
function getBoneNames() {
  if (typeof THREE !== 'undefined' && THREE.VRMHumanoidBoneName) {
    return THREE.VRMHumanoidBoneName;
  }
  // fallback
  return {
    Spine: 'spine', Chest: 'chest', Hips: 'hips',
    LeftUpperArm: 'leftUpperArm', LeftLowerArm: 'leftLowerArm',
    RightUpperArm: 'rightUpperArm', RightLowerArm: 'rightLowerArm',
    LeftHand: 'leftHand', RightHand: 'rightHand',
    LeftUpperLeg: 'leftUpperLeg', LeftLowerLeg: 'leftLowerLeg',
    LeftFoot: 'leftFoot',
    LeftToes: 'leftToes',
    RightUpperLeg: 'rightUpperLeg', RightLowerLeg: 'rightLowerLeg',
    RightFoot: 'rightFoot',
    RightToes: 'rightToes',
    LeftShoulder: 'leftShoulder', RightShoulder: 'rightShoulder',
  };
}

function getHumanoidBoneNode(humanoid, boneName) {
  if (typeof humanoid?.getNormalizedBoneNode === 'function') {
    return humanoid.getNormalizedBoneNode(boneName);
  }
  return humanoid?.getBoneNode?.(boneName) ?? null;
}

function normalizeVrmaNodeName(name) {
  return String(name || '').replace(/[:_\s.-]/g, '').toLowerCase();
}

function addVrmaNodeBoneMapping(map, nodeName, boneName) {
  if (!map || !nodeName || !boneName) return;
  map.set(nodeName, boneName);
  map.set(normalizeVrmaNodeName(nodeName), boneName);
}

function resolveVrmaMappedBoneName(map, nodeName) {
  if (!map || !nodeName) return null;
  const normalized = normalizeVrmaNodeName(nodeName);
  const direct = map.get(nodeName) || map.get(normalized);
  if (direct) return direct;
  for (const [key, boneName] of map.entries()) {
    if (normalizeVrmaNodeName(key) === normalized) {
      return boneName;
    }
  }
  return null;
}

const DEG = Math.PI / 180;

export const DEFAULT_POSE_PRESET_URL = 'motions/poses/default.json';
export const ALICIA_SOLID_POSE_PRESET_URL = 'motions/poses/alicia_solid.json';

const MODEL_POSE_PRESET_URLS = {
  'models/mascot.vrm': ALICIA_SOLID_POSE_PRESET_URL,
  'mascot.vrm': ALICIA_SOLID_POSE_PRESET_URL,
};

const PROCEDURAL_ACTIONS = new Set(['walk', 'walk_cycle']);
const LOWER_BODY_RUNTIME_BONES = new Set([
  'hips',
  'leftUpperLeg',
  'leftLowerLeg',
  'leftFoot',
  'leftToes',
  'rightUpperLeg',
  'rightLowerLeg',
  'rightFoot',
  'rightToes',
]);

function isLocomotionActionName(name = '') {
  const normalized = String(name || '').toLowerCase();
  return (
    normalized === 'walk' ||
    normalized === 'walk_cycle' ||
    normalized.includes('walk') ||
    normalized.includes('run') ||
    normalized.includes('locomotion')
  );
}

export const POSE_CALIBRATION_BONES = [
  'hips',
  'spine',
  'chest',
  'leftUpperArm',
  'rightUpperArm',
  'leftLowerArm',
  'rightLowerArm',
  'leftHand',
  'rightHand',
];

export const DEFAULT_POSE_PRESET = {
  model: 'default',
  basePose: {
    rotation: {
      spine:          { x: 2, y: 0, z: -2 },
      chest:          { x: -1, y: -2, z: -1 },
      leftShoulder:   { x: 0, y: 0, z: 4 },
      rightShoulder:  { x: 0, y: 0, z: -4 },
      leftUpperArm:   { x: 7, y: 0, z: 42 },
      rightUpperArm:  { x: 7, y: 0, z: -42 },
      leftLowerArm:   { x: 0, y: -9, z: 0 },
      rightLowerArm:  { x: 0, y: 9, z: 0 },
      leftHand:       { x: 0, y: 0, z: 0 },
      rightHand:      { x: 0, y: 0, z: 0 },
      leftUpperLeg:   { x: 1, y: 0, z: 2 },
      rightUpperLeg:  { x: -1, y: 0, z: -2 },
      leftLowerLeg:   { x: 0, y: 0, z: 0 },
      rightLowerLeg:  { x: 0, y: 0, z: 0 },
      leftFoot:       { x: 0, y: 0, z: 0 },
      rightFoot:      { x: 0, y: 0, z: 0 },
    },
    position: {
      hips:           { x: -0.008, y: 0, z: 0 },
    },
  },
};

const AXES = ['x', 'y', 'z'];
const FINGER_BONES = {
  left: [
    'leftThumbProximal', 'leftThumbIntermediate', 'leftThumbDistal',
    'leftIndexProximal', 'leftIndexIntermediate', 'leftIndexDistal',
    'leftMiddleProximal', 'leftMiddleIntermediate', 'leftMiddleDistal',
    'leftRingProximal', 'leftRingIntermediate', 'leftRingDistal',
    'leftLittleProximal', 'leftLittleIntermediate', 'leftLittleDistal',
  ],
  right: [
    'rightThumbProximal', 'rightThumbIntermediate', 'rightThumbDistal',
    'rightIndexProximal', 'rightIndexIntermediate', 'rightIndexDistal',
    'rightMiddleProximal', 'rightMiddleIntermediate', 'rightMiddleDistal',
    'rightRingProximal', 'rightRingIntermediate', 'rightRingDistal',
    'rightLittleProximal', 'rightLittleIntermediate', 'rightLittleDistal',
  ],
};

const HAND_POSE_CURL_PRESETS = Object.freeze({
  open: { thumb: 0.08, index: 0.08, middle: 0.08, ring: 0.08, little: 0.08 },
  relaxed: { thumb: 0.45, index: 0.52, middle: 0.56, ring: 0.58, little: 0.6 },
  fist: { thumb: 0.78, index: 0.9, middle: 0.92, ring: 0.92, little: 0.92 },
  trigger: { thumb: 0.55, index: 0.2, middle: 0.86, ring: 0.9, little: 0.92 },
  peace: { thumb: 0.45, index: 0.08, middle: 0.08, ring: 0.9, little: 0.92 },
  thumbsUp: { thumb: 0.06, index: 0.88, middle: 0.9, ring: 0.9, little: 0.9 },
});

function cloneJson(value) {
  return JSON.parse(JSON.stringify(value));
}

function finiteNumber(value, fallback = 0) {
  const num = Number(value);
  return Number.isFinite(num) ? num : fallback;
}

function normalizeAxes(input = {}, fallback = {}) {
  return {
    x: finiteNumber(input.x, finiteNumber(fallback.x, 0)),
    y: finiteNumber(input.y, finiteNumber(fallback.y, 0)),
    z: finiteNumber(input.z, finiteNumber(fallback.z, 0)),
  };
}

function normalizePosePreset(preset = {}) {
  const normalized = cloneJson(DEFAULT_POSE_PRESET);
  normalized.model = preset.model || normalized.model;

  const presetBasePose = preset.basePose || {};
  const presetRotation = presetBasePose.rotation || {};
  const presetPosition = presetBasePose.position || {};

  for (const bone of Object.keys(presetRotation)) {
    const fallback = normalized.basePose.rotation[bone] || { x: 0, y: 0, z: 0 };
    normalized.basePose.rotation[bone] = normalizeAxes(presetRotation[bone], fallback);
  }

  for (const bone of Object.keys(presetPosition)) {
    const fallback = normalized.basePose.position[bone] || { x: 0, y: 0, z: 0 };
    normalized.basePose.position[bone] = normalizeAxes(presetPosition[bone], fallback);
  }

  return normalized;
}

function normalizeRotationOffsets(rotation = {}) {
  const normalized = {};
  for (const [bone, axes] of Object.entries(rotation || {})) {
    normalized[bone] = normalizeAxes(axes);
  }
  return normalized;
}

function normalizeHandPoseOverride(handPoseOverride = {}) {
  const normalized = {};
  for (const side of ['left', 'right']) {
    const raw = handPoseOverride?.[side];
    const gesture = typeof raw === 'string' ? raw : raw?.gesture;
    const preset = HAND_POSE_CURL_PRESETS[gesture];
    if (!preset) continue;
    normalized[side] = {
      gesture,
      fingerCurlByFinger: { ...preset },
    };
  }
  return normalized;
}

function correctionTimeMs(keyframe = {}) {
  return finiteNumber(keyframe.timeMs ?? keyframe.time_ms, 0);
}

function mergeRotationOffsets(...items) {
  const merged = {};
  for (const item of items) {
    for (const [bone, axes] of Object.entries(item || {})) {
      merged[bone] ||= { x: 0, y: 0, z: 0 };
      for (const axis of AXES) {
        merged[bone][axis] += finiteNumber(axes?.[axis], 0);
      }
    }
  }
  return merged;
}

function sampleManualCorrection(manualCorrections = {}, timeMs = 0) {
  const keys = Array.isArray(manualCorrections.keyframes) ? manualCorrections.keyframes : [];
  if (!keys.length) return null;
  const sorted = keys
    .filter((item) => item && Number.isFinite(correctionTimeMs(item)))
    .sort((a, b) => correctionTimeMs(a) - correctionTimeMs(b));
  if (!sorted.length) return null;

  const exact = sorted.find((item) => Math.abs(correctionTimeMs(item) - timeMs) <= 5);
  if (exact) {
    return {
      boneOffsets: normalizeRotationOffsets(exact.boneOffsets || exact.additiveRotation || {}),
      handPoseOverride: normalizeHandPoseOverride(exact.handPoseOverride || {}),
    };
  }

  const previous = sorted.filter((item) => correctionTimeMs(item) <= timeMs).at(-1) || null;
  const next = sorted.find((item) => correctionTimeMs(item) >= timeMs) || null;
  const nearest = !previous ? next : !next ? previous
    : Math.abs(timeMs - correctionTimeMs(previous)) <= Math.abs(correctionTimeMs(next) - timeMs) ? previous : next;
  if (!previous || !next || correctionTimeMs(previous) === correctionTimeMs(next)) {
    return {
      boneOffsets: normalizeRotationOffsets(nearest?.boneOffsets || nearest?.additiveRotation || {}),
      handPoseOverride: normalizeHandPoseOverride(nearest?.handPoseOverride || {}),
    };
  }

  const ratio = Math.max(0, Math.min(1, (timeMs - correctionTimeMs(previous)) / (correctionTimeMs(next) - correctionTimeMs(previous))));
  const boneOffsets = {};
  const bones = new Set([
    ...Object.keys(previous.boneOffsets || {}),
    ...Object.keys(next.boneOffsets || {}),
  ]);
  for (const bone of bones) {
    boneOffsets[bone] = {};
    for (const axis of AXES) {
      boneOffsets[bone][axis] = lerp(
        finiteNumber(previous.boneOffsets?.[bone]?.[axis], 0),
        finiteNumber(next.boneOffsets?.[bone]?.[axis], 0),
        ratio
      );
    }
  }
  const handSource = ratio < 0.5 ? previous : next;
  return {
    boneOffsets,
    handPoseOverride: normalizeHandPoseOverride(handSource?.handPoseOverride || {}),
  };
}

function fingerNameFromBone(boneName = '') {
  if (boneName.includes('Thumb')) return 'thumb';
  if (boneName.includes('Index')) return 'index';
  if (boneName.includes('Middle')) return 'middle';
  if (boneName.includes('Ring')) return 'ring';
  if (boneName.includes('Little')) return 'little';
  return '';
}

function normalizedCurl(value, fallback = 0) {
  return Math.max(0, Math.min(1, finiteNumber(value, fallback)));
}

function assertAxis(axis) {
  if (!AXES.includes(axis)) {
    throw new Error(`Invalid pose axis: ${axis}`);
  }
}

function normalizeModelPresetKey(url = '') {
  return String(url)
    .split(/[?#]/)[0]
    .replace(/\\/g, '/')
    .replace(/^.*\/models\//, 'models/')
    .replace(/^.*\//, '')
    .toLowerCase();
}

/**
 * 依模型 URL 取得 base pose preset；找不到 model-specific preset 時回到 default。
 * @param {string} modelUrl
 * @returns {string}
 */
export function getPosePresetUrlForModel(modelUrl = '') {
  const normalized = String(modelUrl)
    .split(/[?#]/)[0]
    .replace(/\\/g, '/')
    .toLowerCase();
  const direct = MODEL_POSE_PRESET_URLS[normalized];
  if (direct) return direct;

  const key = normalizeModelPresetKey(modelUrl);
  return MODEL_POSE_PRESET_URLS[key] || DEFAULT_POSE_PRESET_URL;
}

export function applyVrmaRestRotation(values, restRotation) {
  if (!values || !restRotation || restRotation.length < 4) return values;
  const out = new Float32Array(values.length);
  const rx = restRotation[0] || 0;
  const ry = restRotation[1] || 0;
  const rz = restRotation[2] || 0;
  const rw = restRotation[3] ?? 1;

  for (let i = 0; i < values.length; i += 4) {
    const x = values[i] || 0;
    const y = values[i + 1] || 0;
    const z = values[i + 2] || 0;
    const w = values[i + 3] ?? 1;
    out[i] = x * rw + w * rx + y * rz - z * ry;
    out[i + 1] = y * rw + w * ry + z * rx - x * rz;
    out[i + 2] = z * rw + w * rz + x * ry - y * rx;
    out[i + 3] = w * rw - x * rx - y * ry - z * rz;
  }
  return out;
}

export function retargetMirroredQuaternion(rotation, mirrored = false) {
  if (!mirrored) return rotation;
  return [-rotation[0], rotation[1], -rotation[2], rotation[3]];
}

/** 平滑插值 */
function lerp(a, b, t) {
  return a + (b - a) * Math.min(1, Math.max(0, t));
}

/** ease-in-out */
function easeInOut(t) {
  return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
}


export class MotionController {
  #vrm = null;
  #currentAction = 'idle';
  #elapsed = 0;       // 當前動作經過時間 (s)
  #bones = {};
  #hipsBaseY = 0;     // hips 初始 Y 位置
  #customAnimData = null;
  #customOptions = {};
  #customPoseTimeMs = 0;
  #customPoseAdditiveRotation = {};
  #customPoseHandOverride = {};
  #customManualCorrection = null;
  #tempQ1 = null;
  #tempQ2 = null;
  #posePreset = normalizePosePreset(DEFAULT_POSE_PRESET);
  #activeClip = null;
  #modelUrl = null;
  #mirroredPoseBasis = false;
  #mixer = null;
  #vrmaCache = new Map();
  #vrmaLoadPromises = new Map();
  #retargetedClips = new Map();
  #activeVrmaFinishedListener = null;
  #previousAction = null;
  #isVrmaActive = false;
  #idleMicroMotionEnabled = true;

  /**
   * 綁定 VRM 模型
   * @param {object} vrm
   */
  setVrm(vrm, url) {
    this.#vrm = vrm;
    this.#modelUrl = url || null;
    const restPose = vrm?.humanoid?.normalizedRestPose;
    this.#mirroredPoseBasis = restPose?.leftUpperArm?.position?.[0] > restPose?.rightUpperArm?.position?.[0];
    this.#cacheBones();
    this.#currentAction = 'idle';
    this.#elapsed = 0;
    this.#activeClip = null;
    if (this.#mixer) {
      this.#mixer.stopAllAction();
      this.#mixer = null;
    }
    this.#activeVrmaFinishedListener = null;
    this.resetToNaturalPose(0);
  }

  /** 快取骨骼節點 */
  #cacheBones() {
    const h = this.#vrm.humanoid;
    const bn = getBoneNames();
    this.#bones = {
      spine:          getHumanoidBoneNode(h, bn.Spine),
      chest:          getHumanoidBoneNode(h, bn.Chest),
      hips:           getHumanoidBoneNode(h, bn.Hips),
      leftUpperArm:   getHumanoidBoneNode(h, bn.LeftUpperArm),
      leftLowerArm:   getHumanoidBoneNode(h, bn.LeftLowerArm),
      rightUpperArm:  getHumanoidBoneNode(h, bn.RightUpperArm),
      rightLowerArm:  getHumanoidBoneNode(h, bn.RightLowerArm),
      leftHand:       getHumanoidBoneNode(h, bn.LeftHand || 'leftHand'),
      rightHand:      getHumanoidBoneNode(h, bn.RightHand || 'rightHand'),
      leftUpperLeg:   getHumanoidBoneNode(h, bn.LeftUpperLeg),
      leftLowerLeg:   getHumanoidBoneNode(h, bn.LeftLowerLeg || 'leftLowerLeg'),
      leftFoot:       getHumanoidBoneNode(h, bn.LeftFoot || 'leftFoot'),
      leftToes:       getHumanoidBoneNode(h, bn.LeftToes || 'leftToes'),
      rightUpperLeg:  getHumanoidBoneNode(h, bn.RightUpperLeg),
      rightLowerLeg:  getHumanoidBoneNode(h, bn.RightLowerLeg || 'rightLowerLeg'),
      rightFoot:      getHumanoidBoneNode(h, bn.RightFoot || 'rightFoot'),
      rightToes:      getHumanoidBoneNode(h, bn.RightToes || 'rightToes'),
      leftShoulder:   getHumanoidBoneNode(h, bn.LeftShoulder),
      rightShoulder:  getHumanoidBoneNode(h, bn.RightShoulder),
    };
    for (const names of Object.values(FINGER_BONES)) {
      for (const name of names) {
        this.#bones[name] = getHumanoidBoneNode(h, bn[name.charAt(0).toUpperCase() + name.slice(1)] || name);
      }
    }
    // 記錄 hips 初始 Y
    if (this.#bones.hips) {
      this.#hipsBaseY = this.#bones.hips.position.y;
    }
  }

  /**
   * 取得指定名稱對應的 VRMA 檔案路徑
   * @param {string} name
   * @returns {string|null}
   */
  getVrmaUrlForName(name) {
    const map = {
      // 正式 runtime 的語意動作走程序式 MotionClips / semantic pose。
      // Raw VRMA 目前只保留給 Motion Mine / Lab 預覽，避免不同來源 rest pose 讓公開展示手腳失控。
      walk: 'motions/showcase/davinci2_walking.vrma',
      walk_cycle: 'motions/showcase/davinci2_walking.vrma',
    };
    return map[name] || null;
  }

  /**
   * 取得目前模型搭配走路動畫的 3D 移動速度 (單位/秒)
   * @returns {number}
   */
  getWalkSpeed() {
    const scale = this.#hipsBaseY ? (this.#hipsBaseY / 1.0) : 1.0;
    return 0.78 * scale;
  }

  /**
   * 預先載入指定語意動作的 VRMA，避免角色已開始位移但走路動畫還在下載。
   * @param {string} name
   * @returns {Promise<boolean>}
   */
  async preloadVrmaForName(name) {
    const vrmaUrl = this.getVrmaUrlForName(name);
    if (!vrmaUrl) return false;
    const resolvedUrl = this.#resolveVrmaUrl(vrmaUrl);
    return this.playVrmaFile(resolvedUrl, {
      originalName: name,
      preloadOnly: true,
    });
  }

  /**
   * 將 VRMA 動畫軌跡重配對到目前 VRM 模型的實際骨骼節點
   * @param {THREE.AnimationClip} clip
   * @param {string} [name=''] - 原始動作名稱，用於特定動作根運動萃取 (Root Motion Extraction)
   * @returns {THREE.AnimationClip}
   */
  retargetVrmaClip(clip, name = '') {
    if (!this.#vrm || typeof THREE === 'undefined') return clip;

    const newTracks = [];
    const bn = getBoneNames();
    const allowLowerBodyTracks = isLocomotionActionName(name);

    // 建立合法的 humanoid 骨骼名稱集合，避開 getBoneNode 傳入非標準名稱導致內部 crash
    const validNames = new Set();
    if (typeof THREE !== 'undefined' && THREE.VRMHumanoidBoneName) {
      for (const val of Object.values(THREE.VRMHumanoidBoneName)) {
        if (typeof val === 'string' && val.length > 0 && val.charAt(0) === val.charAt(0).toLowerCase()) {
          validNames.add(val);
        }
      }
    } else {
      for (const val of Object.values(bn)) {
        validNames.add(val);
      }
    }

    for (const track of clip.tracks) {
      const parts = track.name.split('.');
      const nodeName = parts[0];
      const propertyName = parts[1];

      // 使用 VRMC_vrm_animation 映射表配對骨骼名稱，若無則 fallback 到首字母小寫邏輯
      let humanoidBoneName = resolveVrmaMappedBoneName(clip.userData?.nodeNameToBoneName, nodeName);
      if (!humanoidBoneName) {
        humanoidBoneName = nodeName.charAt(0).toLowerCase() + nodeName.slice(1);
      }
      if (!allowLowerBodyTracks && LOWER_BODY_RUNTIME_BONES.has(humanoidBoneName)) {
        continue;
      }

      // 只有當確定該骨骼為 validNames 中的標準骨骼時，才呼叫 getBoneNode，避免程式內部報錯，無須使用 try-catch
      let boneNode = null;
      if (validNames.has(humanoidBoneName)) {
        boneNode = getHumanoidBoneNode(this.#vrm.humanoid, humanoidBoneName);
      }

      if (boneNode) {
        let prop = propertyName;
        if (prop === 'translation') prop = 'position';
        if (prop === 'rotation') prop = 'quaternion';
        if (prop === 'scale') prop = 'scale';

        const newTrackName = `${boneNode.name}.${prop}`;
        const trackConstructor = track.constructor;
        let values = track.values;

        if (prop === 'quaternion') {
          const restRotation = this.#vrm.humanoid.restPose?.[humanoidBoneName]?.rotation;
          values = applyVrmaRestRotation(values, restRotation);
        }

        // 處理 Hips 的 position 軌跡比例縮放與位移
        if (humanoidBoneName === 'hips' && prop === 'position') {
          const initialX = clip.userData?.vrmaHipsInitialX ?? values[0];
          const initialY = clip.userData?.vrmaHipsInitialY ?? values[1];
          const initialZ = clip.userData?.vrmaHipsInitialZ ?? values[2];

          const scale = (this.#hipsBaseY && initialY) ? (this.#hipsBaseY / initialY) : 1.0;
          const isWalking = name === 'walk_cycle' || name === 'walk' || name.toLowerCase().includes('walk');

          const newValues = new Float32Array(values.length);
          for (let i = 0; i < values.length; i += 3) {
            if (isWalking) {
              newValues[i] = 0;                  // X 歸零 (原地踏步)
              newValues[i + 1] = this.#hipsBaseY + (values[i + 1] - initialY) * scale; // Y 軸依比例起伏
              newValues[i + 2] = 0;                  // Z 歸零 (原地踏步)
            } else {
              newValues[i] = (values[i] - initialX) * scale;  // 非走路時 X 位移依比例縮放
              newValues[i + 1] = this.#hipsBaseY + (values[i + 1] - initialY) * scale; // Y 軸依比例起伏 + 偏移
              newValues[i + 2] = (values[i + 2] - initialZ) * scale;  // 非走路時 Z 位移依比例縮放
            }
          }
          values = newValues;
        }

        const newTrack = new trackConstructor(newTrackName, track.times, values);
        newTracks.push(newTrack);
      }
    }

    return new THREE.AnimationClip(clip.name || 'vrma', clip.duration, newTracks);
  }

  /**
   * 停止目前的 VRMA 動畫播放並清除監聽器
   */
  #stopActiveVrma() {
    this.#isVrmaActive = false;
    if (this.#mixer) {
      this.#mixer.stopAllAction();
      if (this.#activeVrmaFinishedListener) {
        this.#mixer.removeEventListener('finished', this.#activeVrmaFinishedListener);
        this.#activeVrmaFinishedListener = null;
      }
    }
  }

  /**
   * 載入並播放指定的 VRMA 檔案，支援 Cross-fade 平滑過渡
   * @param {string} url
   * @param {object} [options]
   * @param {boolean} [options.loop=false]
   * @param {function} [options.onComplete]
   * @param {number} [options.fadeDuration=0.25] Cross-fade 過渡秒數
   */
  async playVrmaFile(url, options = {}) {
    if (this.#vrmaCache.has(url)) {
      const clip = this.#vrmaCache.get(url);
      if (!options.preloadOnly) {
        this.playVrma(clip, options);
      }
      return true;
    }

    if (this.#vrmaLoadPromises.has(url)) {
      await this.#vrmaLoadPromises.get(url);
      const clip = this.#vrmaCache.get(url);
      if (!clip) return false;
      if (!options.preloadOnly) {
        this.playVrma(clip, options);
      }
      return true;
    }

    try {
      if (typeof THREE === 'undefined' || !THREE.GLTFLoader) {
        throw new Error('THREE.GLTFLoader is not available');
      }

      // 使用 LoadingManager 攔截所有可能出現的相對路徑貼圖 Image 載入 (如 Image_0.jpg)
      // 避免 GLTFLoader 載入動畫 VRMA 時因缺少貼圖導致 InvalidStateError 崩潰
      const manager = new THREE.LoadingManager();
      manager.setURLModifier((requestUrl) => {
        if (requestUrl.match(/\.(jpg|jpeg|png|gif|webp)/i)) {
          return 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=';
        }
        return requestUrl;
      });

      const loader = new THREE.GLTFLoader(manager);
      const loadPromise = new Promise((resolve, reject) => {
        loader.load(url, resolve, undefined, reject);
      });
      this.#vrmaLoadPromises.set(url, loadPromise);
      const gltf = await loadPromise;
      this.#vrmaLoadPromises.delete(url);

      if (gltf.animations && gltf.animations.length > 0) {
        const clip = gltf.animations[0];

        // 解析 VRMC_vrm_animation 協議，建立 nodeNameToBoneName 映射
        const nodeNameToBoneName = new Map();
        try {
          const json = gltf.parser?.json || {};
          const vrmaExt = json.extensions?.VRMC_vrm_animation;
          if (vrmaExt && vrmaExt.humanoid && vrmaExt.humanoid.humanBones) {
            const humanBones = vrmaExt.humanoid.humanBones;
            for (const [boneName, boneInfo] of Object.entries(humanBones)) {
              const nodeIdx = boneInfo.node;
              const nodeObj = json.nodes?.[nodeIdx];
              if (nodeObj && nodeObj.name) {
                addVrmaNodeBoneMapping(nodeNameToBoneName, nodeObj.name, boneName);
              }
            }
          }
        } catch (e) {
          console.warn('[MotionController] Failed to parse VRMC_vrm_animation:', e);
        }

        // 從動畫軌跡中讀取 Hips 初始位置與 Z 軸移動速度
        let initialX = 0;
        let initialY = 1.0;
        let initialZ = 0;
        let speed = 0.9711;

        const hipsTrack = clip.tracks.find(t => {
          const parts = t.name.split('.');
          const nodeName = parts[0];
          const prop = parts[1];
          const isHips = resolveVrmaMappedBoneName(nodeNameToBoneName, nodeName) === 'hips' || nodeName.toLowerCase().includes('hips');
          const isTranslation = prop === 'position' || prop === 'translation';
          return isHips && isTranslation;
        });

        if (hipsTrack && hipsTrack.values && hipsTrack.values.length >= 3) {
          const values = hipsTrack.values;
          const times = hipsTrack.times;
          initialX = values[0];
          initialY = values[1];
          initialZ = values[2];

          if (times && times.length > 1) {
            const duration = times[times.length - 1] - times[0];
            if (duration > 0.05) {
              const startZ = values[2];
              const endZ = values[values.length - 1];
              const distZ = Math.abs(endZ - startZ);
              const calculatedSpeed = distZ / duration;
              if (!isNaN(calculatedSpeed) && calculatedSpeed > 0.01) {
                speed = calculatedSpeed;
              }
            }
          }
        }

        // 快取至 clip.userData
        clip.userData = clip.userData || {};
        clip.userData.nodeNameToBoneName = nodeNameToBoneName;
        clip.userData.vrmaHipsInitialX = initialX;
        clip.userData.vrmaHipsInitialY = initialY;
        clip.userData.vrmaHipsInitialZ = initialZ;
        clip.userData.vrmaSpeed = speed;

        this.#vrmaCache.set(url, clip);
        if (!options.preloadOnly) {
          this.playVrma(clip, options);
        }
        return true;
      } else {
        throw new Error('No animations in VRMA file');
      }
    } catch (err) {
      this.#vrmaLoadPromises.delete(url);
      console.warn(`[MotionController] Failed to load VRMA from ${url}:`, err);
      if (!options.preloadOnly) {
        this.#fallbackToProcedural(options.originalName || 'idle', options);
      }
      return false;
    }
  }

  /**
   * 播放已經載入的 VRMA AnimationClip，使用 Cross-fade 平滑過渡
   * @param {THREE.AnimationClip} clip
   * @param {object} [options]
   * @param {boolean} [options.loop=false]
   * @param {function} [options.onComplete]
   * @param {number} [options.fadeDuration=0.25] Cross-fade 過渡秒數
   */
  playVrma(clip, options = {}) {
    const fadeDuration = options.fadeDuration ?? 0.25;
    this.resetToNaturalPose(0);
    this.#activeClip = null;
    this.#currentAction = options.originalName || 'vrma';
    this.#isVrmaActive = true;
    this.#elapsed = 0;
    this.#clearMotionOverlay();

    if (!this.#mixer) {
      this.#mixer = new THREE.AnimationMixer(this.#vrm.scene);
    }

    let retargeted = this.#retargetedClips.get(clip);
    if (!retargeted) {
      retargeted = this.retargetVrmaClip(clip, options.originalName || clip.name);
      this.#retargetedClips.set(clip, retargeted);
    }

    const previousAction = this.#previousAction;

    if (this.#activeVrmaFinishedListener) {
      this.#mixer.removeEventListener('finished', this.#activeVrmaFinishedListener);
      this.#activeVrmaFinishedListener = null;
    }

    const action = this.#mixer.clipAction(retargeted);
    const loop = options.loop ?? false;
    action.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce);
    action.clampWhenFinished = !loop;

    if (previousAction && previousAction !== action && previousAction.isRunning()) {
      action.reset();
      action.play();
      previousAction.crossFadeTo(action, fadeDuration, true);
    } else {
      if (this.#mixer) {
        this.#mixer.stopAllAction();
      }
      action.reset();
      action.fadeIn(fadeDuration);
      action.play();
    }

    this.#previousAction = action;

    if (!loop) {
      this.#activeVrmaFinishedListener = (e) => {
        if (e.action === action) {
          if (this.#activeVrmaFinishedListener) {
            this.#mixer.removeEventListener('finished', this.#activeVrmaFinishedListener);
            this.#activeVrmaFinishedListener = null;
          }
          this.#previousAction = null;
          this.#finishTimedAction();
          options.onComplete?.();
        }
      };
      this.#mixer.addEventListener('finished', this.#activeVrmaFinishedListener);
    }
  }

  /**
   * 當 VRMA 載入失敗時的後備程序動作播放
   */
  #fallbackToProcedural(name, options = {}) {
    this.#stopActiveVrma();
    this.#previousAction = null;
    this.#currentAction = 'idle';
    this.#activeClip = null;

    if (getMotionClip(name)) {
      const clip = getMotionClip(name);
      if (clip) {
        this.resetToNaturalPose(0);
        this.#activeClip = clip;
        this.#currentAction = name;
        this.#elapsed = 0;
        this.#clearMotionOverlay();
      }
    } else {
      if (this.#currentAction !== name) {
        this.resetToNaturalPose(0);
      }
      this.#currentAction = name;
      this.#elapsed = 0;
      this.#clearMotionOverlay();
    }
    options.onComplete?.();
  }

  /**
   * 解析 VRMA 相對路徑
   */
  #resolveVrmaUrl(path) {
    if (!this.#modelUrl) return path;
    try {
      const idx1 = this.#modelUrl.lastIndexOf('/models/');
      if (idx1 !== -1) {
        return this.#modelUrl.substring(0, idx1) + '/' + path;
      }
      const idx2 = this.#modelUrl.lastIndexOf('models/');
      if (idx2 !== -1) {
        return this.#modelUrl.substring(0, idx2) + path;
      }
    } catch (e) {
      // fallback
    }
    return path;
  }

  /**
   * 播放動作
   * @param {string} name - 動作名 (idle|think|happy|presenting|warning 或 MotionClips clip name)
   */
  play(name) {
    this.#stopActiveVrma();

    if (PROCEDURAL_ACTIONS.has(name)) {
      if (this.#currentAction !== name) {
        this.resetToNaturalPose(0);
      }
      this.#activeClip = null;
      this.#currentAction = name;
      this.#elapsed = 0;
      this.#clearMotionOverlay();
      return true;
    }

    const vrmaUrl = this.getVrmaUrlForName(name);
    if (vrmaUrl) {
      this.playVrmaFile(this.#resolveVrmaUrl(vrmaUrl), {
        loop: name === 'idle' || name === 'walk_cycle' || name === 'walk',
        originalName: name
      });
      return true;
    }

    if (getMotionClip(name)) {
      return this.playClip(name);
    }

    if (this.#currentAction !== name) {
      this.resetToNaturalPose(0);
    }
    this.#activeClip = null;
    this.#currentAction = name;
    this.#elapsed = 0;
    this.#clearMotionOverlay();
    return true;
  }

  /**
   * 播放短動作 clip；clip 結束後會回到 idle 並重套自然基準姿勢。
   * @param {string} name
   * @returns {boolean} 是否成功播放
   */
  playClip(name) {
    this.#stopActiveVrma();

    const vrmaUrl = this.getVrmaUrlForName(name);
    if (vrmaUrl) {
      this.playVrmaFile(this.#resolveVrmaUrl(vrmaUrl), {
        loop: false,
        originalName: name
      });
      return true;
    }

    const clip = getMotionClip(name);
    if (!clip) return false;

    this.resetToNaturalPose(0);
    this.#activeClip = clip;
    this.#currentAction = name;
    this.#elapsed = 0;
    this.#clearMotionOverlay();
    return true;
  }

  /**
   * 播放自訂 JSON 動畫
   * @param {object} animData - JSON 動畫資料
   * @param {object} [options]
   * @param {boolean} [options.loop=false]
   * @param {function} [options.onComplete]
   */
  playCustom(animData, options = {}) {
    this.#stopActiveVrma();
    this.resetToNaturalPose(0);
    this.#activeClip = null;
    this.#currentAction = 'custom';
    this.#elapsed = 0;
    this.#customAnimData = animData;
    this.#customOptions = options;
    this.#customPoseTimeMs = 0;
    this.#customPoseAdditiveRotation = {};
    this.#customPoseHandOverride = {};
    this.#customManualCorrection = null;
  }

  /**
   * 維持自訂 JSON 動畫的單一時間點姿勢，不播放時間軸。
   * @param {object} animData
   * @param {object} [options]
   * @param {number} [options.timeMs=0]
   * @param {object} [options.additiveRotation] - 每幀在 baked pose 後疊加的校正角度（degree）
   * @param {object} [options.handPoseOverride] - 每幀覆蓋手型 preset，例如 { left: 'fist' }
   */
  holdCustomPose(animData, options = {}) {
    this.#stopActiveVrma();
    this.#activeClip = null;
    this.#currentAction = 'custom_pose';
    this.#elapsed = 0;
    this.#customAnimData = animData;
    this.#customOptions = {};
    this.#customPoseTimeMs = Math.max(0, finiteNumber(options.timeMs, 0));
    this.#customPoseAdditiveRotation = normalizeRotationOffsets(options.additiveRotation || {});
    this.#customPoseHandOverride = normalizeHandPoseOverride(options.handPoseOverride || {});
    this.#customManualCorrection = null;
    this.#applyCustomAtTime(this.#customPoseTimeMs);
  }

  /**
   * 回到自然基準姿勢，不回到 VRM bind/rest pose。
   * @param {number} [t=0]
   */
  resetToNaturalPose(t = 0) {
    if (!this.#vrm) return;
    this.#applyNaturalPose(t);
  }

  /**
   * 載入基準姿勢校準資料。rotation 使用度數，position 使用 VRM 場景單位。
   * @param {object} preset
   */
  loadPosePreset(preset = {}) {
    this.#posePreset = normalizePosePreset(preset);
    this.resetToNaturalPose(0);
    return this.getPosePreset();
  }

  /** @returns {object} 目前基準姿勢 preset（rotation 保持 degree） */
  getPosePreset() {
    return cloneJson(this.#posePreset);
  }

  /**
   * 更新單一骨骼 rotation 軸向（degree）。
   * @param {string} bone
   * @param {'x'|'y'|'z'} axis
   * @param {number} degrees
   */
  setBasePoseRotation(bone, axis, degrees) {
    assertAxis(axis);
    if (!this.#posePreset.basePose.rotation[bone]) {
      this.#posePreset.basePose.rotation[bone] = { x: 0, y: 0, z: 0 };
    }
    this.#posePreset.basePose.rotation[bone][axis] = finiteNumber(degrees, 0);
    this.resetToNaturalPose(0);
    return this.getPosePreset();
  }

  /**
   * 更新單一骨骼 position 軸向（目前主要給 hips 重心校準）。
   * @param {string} bone
   * @param {'x'|'y'|'z'} axis
   * @param {number} value
   */
  setBasePosePosition(bone, axis, value) {
    assertAxis(axis);
    if (!this.#posePreset.basePose.position[bone]) {
      this.#posePreset.basePose.position[bone] = { x: 0, y: 0, z: 0 };
    }
    this.#posePreset.basePose.position[bone][axis] = finiteNumber(value, 0);
    this.resetToNaturalPose(0);
    return this.getPosePreset();
  }

  /**
   * 重設單一骨骼校準值到預設基準。
   * @param {string} bone
   */
  resetBasePoseBone(bone) {
    const defaults = DEFAULT_POSE_PRESET.basePose;
    if (defaults.rotation[bone]) {
      this.#posePreset.basePose.rotation[bone] = cloneJson(defaults.rotation[bone]);
    } else {
      delete this.#posePreset.basePose.rotation[bone];
    }

    if (defaults.position[bone]) {
      this.#posePreset.basePose.position[bone] = cloneJson(defaults.position[bone]);
    } else {
      delete this.#posePreset.basePose.position[bone];
    }

    this.resetToNaturalPose(0);
    return this.getPosePreset();
  }

  /** 重設全部基準姿勢校準值。 */
  resetBasePoseAll() {
    this.#posePreset = normalizePosePreset(DEFAULT_POSE_PRESET);
    this.resetToNaturalPose(0);
    return this.getPosePreset();
  }

  /** 回到 idle */
  stop() {
    this.play('idle');
  }

  /** @returns {string} 當前動作名 */
  get currentAction() {
    return this.#currentAction;
  }

  get vrmaCache() { return this.#vrmaCache; }
  get retargetedClips() { return this.#retargetedClips; }
  get mixer() { return this.#mixer; }
  get vrm() { return this.#vrm; }
  get isVrmaActive() { return this.#isVrmaActive; }
  get idleMicroMotionEnabled() { return this.#idleMicroMotionEnabled; }
  set idleMicroMotionEnabled(flag) { this.#idleMicroMotionEnabled = !!flag; }
  setIdleMicroMotionEnabled(flag) { this.#idleMicroMotionEnabled = !!flag; }

  /**
   * 每幀更新
   * @param {number} dt - deltaTime (s)
   */
  update(dt) {
    if (!this.#vrm) return;
    this.#elapsed += dt;

    if (this.#isVrmaActive) {
      if (this.#mixer) {
        this.#mixer.update(dt);
      }
      return;
    }

    if (this.#activeClip) {
      this.#updateClip(this.#activeClip);
      return;
    }

    switch (this.#currentAction) {
      case 'idle':        this.#doIdle(); break;
      case 'think':       this.#doThink(); break;
      case 'happy':       this.#doHappy(); break;
      case 'presenting':  this.#doPresenting(); break;
      case 'warning':     this.#doWarning(); break;
      case 'walk':
      case 'walk_cycle':  this.#doWalkCycle(); break;
      case 'custom':      this.#doCustom(); break;
      case 'custom_pose': this.#doCustomPose(); break;
      default:            this.#doIdle(); break;
    }
  }

  // ── Idle：呼吸微動 ───────────────────────

  #doIdle() {
    const t = this.#elapsed;
    this.#applyNaturalPose(t);
    if (this.#idleMicroMotionEnabled) {
      this.#applyIdleMicroMotion(t);
    }
  }

  // ── Think：歪頭沉思 ────────────────────

  #doThink() {
    const t = this.#elapsed;
    const totalDuration = 3.0;

    if (t >= totalDuration) {
      this.#finishTimedAction();
      return;
    }

    this.#applyNaturalPose(t);
    this.#applyBreathingOverlay(t, 0.35);

    const fadeIn = Math.min(1, t / 0.4);
    const fadeOut = t > 2.4 ? 1 - (t - 2.4) / 0.6 : 1;
    const intensity = easeInOut(fadeIn) * Math.max(0, fadeOut);

    // 右手抬到下巴
    if (this.#bones.rightUpperArm) {
      this.#bones.rightUpperArm.rotation.z += -50 * DEG * intensity;
      this.#bones.rightUpperArm.rotation.x += 34 * DEG * intensity;
      this.#bones.rightUpperArm.rotation.y += -8 * DEG * intensity;
    }
    if (this.#bones.rightLowerArm) {
      this.#bones.rightLowerArm.rotation.y += 82 * DEG * intensity;
    }
    if (this.#bones.spine) {
      this.#bones.spine.rotation.x += 4 * DEG * intensity;
    }
  }

  // ── Happy：開心跳躍 ────────────────────

  #doHappy() {
    const t = this.#elapsed;
    const totalDuration = 2.0;

    if (t >= totalDuration) {
      this.#finishTimedAction();
      return;
    }

    this.#applyNaturalPose(t);

    // 雙手舉高
    const riseEnd = 0.3;
    const holdEnd = 1.5;
    let armIntensity;
    if (t < riseEnd) {
      armIntensity = easeInOut(t / riseEnd);
    } else if (t < holdEnd) {
      armIntensity = 1;
    } else {
      armIntensity = 1 - easeInOut((t - holdEnd) / (totalDuration - holdEnd));
    }

    if (this.#bones.leftUpperArm) {
      this.#bones.leftUpperArm.rotation.z += 60 * DEG * armIntensity;
      this.#bones.leftUpperArm.rotation.x += 10 * DEG * armIntensity;
    }
    if (this.#bones.rightUpperArm) {
      this.#bones.rightUpperArm.rotation.z += -60 * DEG * armIntensity;
      this.#bones.rightUpperArm.rotation.x += 10 * DEG * armIntensity;
    }

    // 小跳躍
    if (this.#bones.hips && t < holdEnd) {
      const jumpPhase = Math.sin((t - riseEnd) * 6);
      this.#bones.hips.position.y += Math.max(0, jumpPhase) * 0.03 * armIntensity;
    }

    // 身體微微後仰
    if (this.#bones.spine) {
      this.#bones.spine.rotation.x += -5 * DEG * armIntensity;
    }
  }

  // ── Presenting：看向面板並伸手介紹 ───────

  #doPresenting() {
    const t = this.#elapsed;
    const totalDuration = 3.2;

    if (t >= totalDuration) {
      this.#finishTimedAction();
      return;
    }

    this.#applyNaturalPose(t);
    this.#applyBreathingOverlay(t, 0.45);

    const fadeIn = Math.min(1, t / 0.35);
    const fadeOut = t > 2.6 ? 1 - (t - 2.6) / 0.6 : 1;
    const intensity = easeInOut(fadeIn) * Math.max(0, fadeOut);
    const accent = Math.sin(t * 4.5) * 2 * DEG * intensity;

    if (this.#bones.spine) {
      this.#bones.spine.rotation.z += 3 * DEG * intensity;
      this.#bones.spine.rotation.x += -2 * DEG * intensity;
    }
    if (this.#bones.chest) {
      this.#bones.chest.rotation.y += -10 * DEG * intensity;
    }
    if (this.#bones.rightUpperArm) {
      this.#bones.rightUpperArm.rotation.z += 18 * DEG * intensity + accent;
      this.#bones.rightUpperArm.rotation.x += -4 * DEG * intensity;
      this.#bones.rightUpperArm.rotation.y += -16 * DEG * intensity;
    }
    if (this.#bones.rightLowerArm) {
      this.#bones.rightLowerArm.rotation.y += 28 * DEG * intensity;
    }
  }

  // ── Warning：短促警示姿勢 ───────────────

  #doWarning() {
    const t = this.#elapsed;
    const totalDuration = 2.4;

    if (t >= totalDuration) {
      this.#finishTimedAction();
      return;
    }

    this.#applyNaturalPose(t);
    this.#applyBreathingOverlay(t, 0.25);

    const fadeIn = Math.min(1, t / 0.25);
    const fadeOut = t > 1.8 ? 1 - (t - 1.8) / 0.6 : 1;
    const intensity = easeInOut(fadeIn) * Math.max(0, fadeOut);
    const pulse = (Math.sin(t * 16) * 1.5 * DEG) * intensity;

    if (this.#bones.spine) {
      this.#bones.spine.rotation.x += 5 * DEG * intensity;
      this.#bones.spine.rotation.z += pulse;
    }
    if (this.#bones.chest) {
      this.#bones.chest.rotation.x += 3 * DEG * intensity;
    }
    if (this.#bones.leftUpperArm) {
      this.#bones.leftUpperArm.rotation.z += 24 * DEG * intensity;
      this.#bones.leftUpperArm.rotation.x += 16 * DEG * intensity;
    }
    if (this.#bones.rightUpperArm) {
      this.#bones.rightUpperArm.rotation.z += -24 * DEG * intensity;
      this.#bones.rightUpperArm.rotation.x += 16 * DEG * intensity;
    }
    if (this.#bones.leftLowerArm) {
      this.#bones.leftLowerArm.rotation.y += -45 * DEG * intensity;
    }
    if (this.#bones.rightLowerArm) {
      this.#bones.rightLowerArm.rotation.y += 45 * DEG * intensity;
    }
  }

  // ── Walk Cycle：公開展示用的穩定程序步態 ──

  #doWalkCycle() {
    const t = this.#elapsed;
    const cadence = 2.35;
    const phase = t * Math.PI * 2 * cadence;
    const left = Math.sin(phase);
    const right = -left;
    const leftLift = Math.max(0, left);
    const rightLift = Math.max(0, right);
    const leftPlant = Math.max(0, -left);
    const rightPlant = Math.max(0, -right);

    this.#applyNaturalPose(t);
    this.#applyBreathingOverlay(t, 0.2);

    if (this.#bones.hips) {
      this.#bones.hips.position.y += (leftLift + rightLift) * 0.006;
      this.#bones.hips.position.x += Math.sin(phase * 0.5) * 0.004;
    }
    if (this.#bones.spine) {
      this.#bones.spine.rotation.z += Math.sin(phase * 0.5 + Math.PI) * 1.8 * DEG;
      this.#bones.spine.rotation.x += Math.sin(phase * 0.5) * 0.9 * DEG;
    }
    if (this.#bones.chest) {
      this.#bones.chest.rotation.y += Math.sin(phase) * 1.4 * DEG;
    }

    this.#applyWalkLeg('left', left, leftLift, leftPlant);
    this.#applyWalkLeg('right', right, rightLift, rightPlant);

    if (this.#bones.leftUpperArm) {
      this.#bones.leftUpperArm.rotation.x += right * 9 * DEG;
      this.#bones.leftUpperArm.rotation.z += leftLift * 2 * DEG;
    }
    if (this.#bones.rightUpperArm) {
      this.#bones.rightUpperArm.rotation.x += left * 9 * DEG;
      this.#bones.rightUpperArm.rotation.z -= rightLift * 2 * DEG;
    }
    if (this.#bones.leftLowerArm) {
      this.#bones.leftLowerArm.rotation.y += Math.max(0, right) * 8 * DEG;
    }
    if (this.#bones.rightLowerArm) {
      this.#bones.rightLowerArm.rotation.y -= Math.max(0, left) * 8 * DEG;
    }
  }

  #applyWalkLeg(side, phaseValue, lift, plant) {
    const upper = this.#bones[`${side}UpperLeg`];
    const lower = this.#bones[`${side}LowerLeg`];
    const foot = this.#bones[`${side}Foot`];
    const sideSign = side === 'left' ? 1 : -1;

    if (upper) {
      upper.rotation.x += phaseValue * 17 * DEG;
      upper.rotation.z += sideSign * (1.2 + lift * 1.4) * DEG;
    }
    if (lower) {
      lower.rotation.x += (lift * 23 - plant * 7) * DEG;
    }
    if (foot) {
      foot.rotation.x += (plant * 9 - lift * 8) * DEG;
      foot.rotation.z += sideSign * Math.sin(this.#elapsed * Math.PI * 2 * 2.35) * 1.2 * DEG;
    }
  }

  // ── Utilities ──────────────────────────

  #clearMotionOverlay() {
    this.#customAnimData = null;
    this.#customOptions = {};
  }

  #finishTimedAction() {
    this.#activeClip = null;
    this.#currentAction = 'idle';
    this.#elapsed = 0;
    this.resetToNaturalPose(0);
  }

  #updateClip(clip) {
    const durationSec = Math.max(0.001, clip.duration / 1000);

    if (this.#elapsed >= durationSec) {
      this.#finishTimedAction();
      return;
    }

    this.#applyNaturalPose(this.#elapsed);
    this.#applyClipOverlay(clip, this.#elapsed / durationSec);
  }

  #applyClipOverlay(clip, progress) {
    const ctx = {
      rotate: (boneName, axes = {}) => {
        const bone = this.#bones[boneName];
        if (!bone) return;
        for (const axis of AXES) {
          const value = axes[axis];
          if (Number.isFinite(value)) {
            bone.rotation[axis] += value;
          }
        }
      },
      move: (boneName, axes = {}) => {
        const bone = this.#bones[boneName];
        if (!bone) return;
        for (const axis of AXES) {
          const value = axes[axis];
          if (Number.isFinite(value)) {
            bone.position[axis] += value;
          }
        }
      },
    };

    clip.apply(ctx, Math.max(0, Math.min(1, progress)));
  }

  #applyNaturalPose(_t = 0) {
    const basePose = this.#posePreset.basePose || {};
    const positions = basePose.position || {};
    const rotations = basePose.rotation || {};

    for (const [key, pose] of Object.entries(positions)) {
      const bone = this.#bones[key];
      if (!bone) continue;
      bone.position.x = pose.x || 0;
      bone.position.y = this.#hipsBaseY + (pose.y || 0);
      bone.position.z = pose.z || 0;
    }

    for (const [key, pose] of Object.entries(rotations)) {
      const bone = this.#bones[key];
      if (!bone) continue;
      bone.rotation.set(
        (pose.x || 0) * DEG,
        (pose.y || 0) * DEG,
        (pose.z || 0) * DEG
      );
    }
    for (const names of Object.values(FINGER_BONES)) {
      for (const name of names) {
        this.#bones[name]?.rotation.set(0, 0, 0);
      }
    }
  }

  /** 低強度呼吸（供其他動作疊加） */
  #applyBreathingOverlay(t, scale = 1) {
    if (this.#bones.spine) {
      this.#bones.spine.rotation.x += Math.sin(t * 1.4) * 0.008 * scale;
      this.#bones.spine.rotation.z += Math.sin(t * 0.7) * 0.003 * scale;
    }
    if (this.#bones.chest) {
      this.#bones.chest.rotation.x += Math.sin(t * 1.2 + 0.4) * 0.003 * scale;
    }
    if (this.#bones.hips) {
      this.#bones.hips.position.x += Math.sin(t * 0.65) * 0.001 * scale;
      this.#bones.hips.position.y += Math.sin(t * 1.4) * 0.002 * scale;
    }
  }

  /** 待機微動：只給 idle 使用，避免污染語意動作。 */
  #applyIdleMicroMotion(t) {
    const breathSpine = Math.sin(t * 1.18);
    const breathChest = Math.sin(t * 1.42 + 0.35);
    const weight = Math.sin(t * 0.55 + 0.2);
    const slow = Math.sin(t * 0.33 + 0.6);

    if (this.#bones.spine) {
      this.#bones.spine.rotation.x += breathSpine * 0.006 + slow * 0.002;
      this.#bones.spine.rotation.z += weight * 0.004;
    }
    if (this.#bones.chest) {
      this.#bones.chest.rotation.x += breathChest * 0.005;
      this.#bones.chest.rotation.y += Math.sin(t * 0.41 + 1.1) * 0.003;
    }
    if (this.#bones.hips) {
      this.#bones.hips.position.x += weight * 0.0026;
      this.#bones.hips.position.y += breathChest * 0.0024;
      this.#bones.hips.position.z += Math.sin(t * 0.37 + 0.8) * 0.001;
    }

    if (this.#bones.leftShoulder) {
      this.#bones.leftShoulder.rotation.z += Math.sin(t * 0.62 + 0.4) * 0.01;
      this.#bones.leftShoulder.rotation.x += Math.sin(t * 0.48 + 1.5) * 0.004;
    }
    if (this.#bones.rightShoulder) {
      this.#bones.rightShoulder.rotation.z += Math.sin(t * 0.58 + 2.0) * 0.01;
      this.#bones.rightShoulder.rotation.x += Math.sin(t * 0.45 + 2.4) * 0.004;
    }

    if (this.#bones.leftUpperArm) {
      this.#bones.leftUpperArm.rotation.z += Math.sin(t * 0.9) * 0.006;
      this.#bones.leftUpperArm.rotation.x += Math.sin(t * 0.52 + 0.2) * 0.003;
    }
    if (this.#bones.rightUpperArm) {
      this.#bones.rightUpperArm.rotation.z += Math.sin(t * 0.9 + 0.5) * 0.006;
      this.#bones.rightUpperArm.rotation.x += Math.sin(t * 0.5 + 1.1) * 0.003;
    }

    if (this.#bones.leftLowerArm) {
      this.#bones.leftLowerArm.rotation.y += Math.sin(t * 0.72 + 1.1) * 0.008;
      this.#bones.leftLowerArm.rotation.z += Math.sin(t * 0.43 + 0.7) * 0.004;
    }
    if (this.#bones.rightLowerArm) {
      this.#bones.rightLowerArm.rotation.y += Math.sin(t * 0.7 + 2.4) * 0.008;
      this.#bones.rightLowerArm.rotation.z += Math.sin(t * 0.44 + 2.2) * 0.004;
    }

    if (this.#bones.leftHand) {
      this.#bones.leftHand.rotation.z += Math.sin(t * 0.8 + 1.8) * 0.007;
      this.#bones.leftHand.rotation.x += Math.sin(t * 0.54 + 0.3) * 0.004;
    }
    if (this.#bones.rightHand) {
      this.#bones.rightHand.rotation.z += Math.sin(t * 0.78 + 2.7) * 0.007;
      this.#bones.rightHand.rotation.x += Math.sin(t * 0.55 + 1.3) * 0.004;
    }
  }

  #lazyInitTempQ() {
    if (!this.#tempQ1 && typeof THREE !== 'undefined') {
      this.#tempQ1 = new THREE.Quaternion();
      this.#tempQ2 = new THREE.Quaternion();
    }
  }

  /** 播放自訂 JSON 動作軌跡（插值邏輯） */
  #doCustom() {
    if (!this.#customAnimData) return;
    const durationMs = this.#customAnimData.duration_ms || 1000;
    const loop = this.#customOptions.loop ?? false;
    let timeMs = this.#elapsed * 1000;

    if (timeMs >= durationMs) {
      if (loop) {
        timeMs = timeMs % durationMs;
      } else {
        // 結束動作
        this.#finishTimedAction();
        const cb = this.#customOptions.onComplete;
        this.#customAnimData = null;
        this.#customOptions = {};
        cb?.();
        return;
      }
    }

    this.#applyCustomAtTime(timeMs);
  }

  #doCustomPose() {
    if (!this.#customAnimData) {
      this.#finishTimedAction();
      return;
    }
    this.#applyCustomAtTime(this.#customPoseTimeMs);
  }

  #applyCustomAtTime(timeMs) {
    this.#applyNaturalPose(this.#elapsed);
    this.#lazyInitTempQ();
    this.#customManualCorrection = sampleManualCorrection(this.#customAnimData?.manualCorrections, timeMs);

    // 1. 骨骼旋轉插值 (Slerp)
    const bonesData = this.#customAnimData.bones || {};
    for (const [boneName, keys] of Object.entries(bonesData)) {
      const boneNode = this.#bones[boneName];
      if (!boneNode || !keys || keys.length === 0) continue;

      let kA = keys[0];
      let kB = keys[0];

      if (timeMs <= keys[0].time_ms) {
        kA = keys[0];
        kB = keys[0];
      } else if (timeMs >= keys[keys.length - 1].time_ms) {
        kA = keys[keys.length - 1];
        kB = keys[keys.length - 1];
      } else {
        // 線性搜尋
        for (let i = 0; i < keys.length - 1; i++) {
          if (timeMs >= keys[i].time_ms && timeMs <= keys[i + 1].time_ms) {
            kA = keys[i];
            kB = keys[i + 1];
            break;
          }
        }
      }

      const denom = kB.time_ms - kA.time_ms;
      const alpha = denom > 0 ? (timeMs - kA.time_ms) / denom : 0;

      if (this.#tempQ1 && this.#tempQ2) {
        const rotA = retargetMirroredQuaternion(kA.rot, this.#mirroredPoseBasis);
        const rotB = retargetMirroredQuaternion(kB.rot, this.#mirroredPoseBasis);
        this.#tempQ1.set(rotA[0], rotA[1], rotA[2], rotA[3]);
        this.#tempQ2.set(rotB[0], rotB[1], rotB[2], rotB[3]);
        boneNode.quaternion.slerpQuaternions(this.#tempQ1, this.#tempQ2, alpha);
      }
    }
    // 2. Hips 平移插值 (Lerp)
    const hipsPosData = this.#customAnimData.hips_position || [];
    if (this.#bones.hips && hipsPosData.length > 0) {
      let kA = hipsPosData[0];
      let kB = hipsPosData[0];

      if (timeMs <= hipsPosData[0].time_ms) {
        kA = hipsPosData[0];
        kB = hipsPosData[0];
      } else if (timeMs >= hipsPosData[hipsPosData.length - 1].time_ms) {
        kA = hipsPosData[hipsPosData.length - 1];
        kB = hipsPosData[hipsPosData.length - 1];
      } else {
        for (let i = 0; i < hipsPosData.length - 1; i++) {
          if (timeMs >= hipsPosData[i].time_ms && timeMs <= hipsPosData[i + 1].time_ms) {
            kA = hipsPosData[i];
            kB = hipsPosData[i + 1];
            break;
          }
        }
      }

      const denom = kB.time_ms - kA.time_ms;
      const alpha = denom > 0 ? (timeMs - kA.time_ms) / denom : 0;

      const px = lerp(kA.pos[0], kB.pos[0], alpha);
      const py = lerp(kA.pos[1], kB.pos[1], alpha);
      const pz = lerp(kA.pos[2], kB.pos[2], alpha);

      this.#bones.hips.position.x = px;
      this.#bones.hips.position.y = this.#hipsBaseY + py;
      this.#bones.hips.position.z = pz;
    }
    this.#applyCustomHandPoses(timeMs);
    this.#applyCustomPoseAdditiveRotation();
    this.#customManualCorrection = null;
  }

  #applyCustomPoseAdditiveRotation() {
    const rotation = mergeRotationOffsets(
      this.#customManualCorrection?.boneOffsets,
      this.#customPoseAdditiveRotation
    );
    for (const [boneName, axes] of Object.entries(rotation)) {
      const bone = this.#bones[boneName];
      if (!bone) continue;
      for (const axis of AXES) {
        const value = axes[axis];
        if (Number.isFinite(value)) {
          bone.rotation[axis] += value * DEG;
        }
      }
    }
  }

  #sampleHandPose(side, timeMs) {
    const keys = this.#customAnimData?.hand_poses?.[side] || [];
    if (!keys.length) return null;
    let kA = keys[0];
    let kB = keys[0];
    if (timeMs >= keys[keys.length - 1].time_ms) {
      kA = keys[keys.length - 1];
      kB = kA;
    } else {
      for (let i = 0; i < keys.length - 1; i++) {
        if (timeMs >= keys[i].time_ms && timeMs <= keys[i + 1].time_ms) {
          kA = keys[i];
          kB = keys[i + 1];
          break;
        }
      }
    }
    const denom = kB.time_ms - kA.time_ms;
    const alpha = denom > 0 ? (timeMs - kA.time_ms) / denom : 0;
    const fallback = kA.gesture === 'fist' ? 0.85 : kA.gesture === 'open' ? 0.1 : 0.45;
    const curl = lerp(finiteNumber(kA.fingerCurl, fallback), finiteNumber(kB.fingerCurl, fallback), alpha);
    const gesture = alpha < 0.5 ? kA.gesture : kB.gesture;
    return {
      gesture,
      fingerCurl: (kA.gesture === 'relaxed' || kB.gesture === 'relaxed') ? Math.max(0.52, curl) : curl,
      fingerCurlByFinger: HAND_POSE_CURL_PRESETS[gesture] || null,
    };
  }

  #applyCustomHandPoses(timeMs) {
    for (const side of ['left', 'right']) {
      const sampled = this.#sampleHandPose(side, timeMs);
      const override = this.#customPoseHandOverride?.[side] || this.#customManualCorrection?.handPoseOverride?.[side] || null;
      const pose = override || sampled;
      if (!pose) continue;
      const sign = side === 'left' ? 1 : -1;
      for (const name of FINGER_BONES[side]) {
        const bone = this.#bones[name];
        if (!bone) continue;
        const fingerName = fingerNameFromBone(name);
        const fallbackCurl = normalizedCurl(pose.fingerCurl, sampled?.fingerCurl ?? 0);
        const curl = pose.fingerCurlByFinger
          ? normalizedCurl(pose.fingerCurlByFinger[fingerName], fallbackCurl)
          : fallbackCurl;
        const isThumb = name.includes('Thumb');
        const isDistal = name.includes('Distal');
        const amount = curl * (isThumb ? 38 : isDistal ? 34 : 64) * DEG;
        if (isThumb) {
          bone.rotation.y = amount * sign;
          bone.rotation.z = amount * 0.45 * sign;
        } else {
          bone.rotation.z = amount * sign;
        }
      }
    }
  }

  /** 清理 */
  dispose() {
    this.#stopActiveVrma();
    if (this.#mixer) {
      this.#mixer = null;
    }
    this.#vrmaCache.clear();
    this.#retargetedClips.clear();
    this.#previousAction = null;
    this.#vrm = null;
    this.#bones = {};
    this.#customAnimData = null;
    this.#customOptions = {};
    this.#customPoseTimeMs = 0;
    this.#customPoseAdditiveRotation = {};
    this.#customPoseHandOverride = {};
    this.#customManualCorrection = null;
    this.#activeClip = null;
  }
}
