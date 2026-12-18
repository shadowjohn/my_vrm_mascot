import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { VRMLoaderPlugin } from '@pixiv/three-vrm';

const { PI, sin, cos } = Math;

export const FEITE = Object.freeze({ id: 'feite', name: '菲特', modelFile: 'feite.vrm' });
export const modelUrl = new URL('../models/' + FEITE.modelFile, import.meta.url);
export const outfits = {
  navy: { label: '深藍制服', file: FEITE.modelFile, url: modelUrl, meta: '菲特 Feite' },
  white: {
    label: '白色連身服',
    file: 'feite-white.vrm',
    url: new URL('../models/feite-white.vrm', import.meta.url),
    meta: '菲特 FIT · 白色連身服',
  },
};

// Existing films use loadFeite() and the original navy bind pose.
export async function loadFeite(outfit = 'navy') {
  if (!Object.hasOwn(outfits, outfit)) throw new Error('找不到菲特服裝');
  const { file, url, meta } = outfits[outfit];
  const loader = new GLTFLoader().register((parser) => new VRMLoaderPlugin(parser));
  const vrm = (await loader.loadAsync(url.href)).userData.vrm;
  const expressions = ['happy', 'blink', 'aa'];
  if (outfit === 'white') expressions.push('blinkRight', 'blinkLeft', 'relaxed');
  for (const side of ['left', 'right']) {
    for (const step of ['25', '50', '75', '']) expressions.push(side + 'Grip' + step);
    if (!vrm?.scene.getObjectByName(side + 'GripSocket')) throw new Error(file + ' 缺少握柄節點');
  }
  if (
    vrm?.meta?.name !== meta ||
    !vrm.humanoid ||
    !expressions.every((key) => vrm.expressionManager?.getExpression(key))
  ) {
    throw new Error('請使用工房版 ' + file);
  }
  vrm.scene.traverse((o) => {
    if (o.isSkinnedMesh) o.frustumCulled = false;
  });
  return vrm;
}

export function createFeitePerformance(vrm) {
  const white = vrm.meta.name === outfits.white.meta;
  const bone = (name) => vrm.humanoid.getNormalizedBoneNode(name);
  const tail = vrm.scene.getObjectByName('tail');
  const baseTail = tail?.rotation.clone();

  // Orient the raised paw in camera-facing space, then express the rotations up the arm chain.
  function salute(amount, beat) {
    const arm = bone('rightUpperArm'),
      low = bone('rightLowerArm'),
      hand = bone('rightHand');
    const axis = new T.Vector3(-1, 0, 0);
    // The official shorter arms must reach out past the cheek before turning up.
    const upper = white ? [-0.98, -0.26, 0.17] : [-0.843, -0.51, 0.23];
    const lower = white ? [-0.92, 0.15, 0.36] : [-0.709 + 0.036 * beat, 0.622, 0.356];
    const top = new T.Quaternion().setFromUnitVectors(axis, new T.Vector3(...upper).normalize());
    const fore = new T.Quaternion().setFromUnitVectors(axis, new T.Vector3(...lower).normalize());
    const angle = white ? -0.78 + 0.19 * beat : -1.14 + 0.218 * beat;
    const palm = new T.Quaternion().setFromEuler(new T.Euler(-1.5, -0.23, angle, 'ZYX'));
    top.multiply(new T.Quaternion().setFromAxisAngle(axis, 0.32));
    fore.multiply(new T.Quaternion().setFromAxisAngle(axis, 0.9));
    arm.quaternion.slerp(top, amount);
    low.quaternion.slerp(top.clone().invert().multiply(fore), amount);
    hand.quaternion.slerp(fore.clone().invert().multiply(palm), amount);
  }
  // The preview prop is detachable. The VRM exports the two wrist sockets and grip expressions.
  const grips = {};
  function makeHook(side, s) {
    const target = vrm.scene.getObjectByName(side + 'GripSocket');
    const prop = new T.Group();
    target.add(prop);
    const main = new T.MeshStandardMaterial({ color: 0x152738, roughness: 0.48 });
    const metal = new T.MeshStandardMaterial({ color: 0x71c0d2, metalness: 0.55, roughness: 0.22 });
    const pts = [new T.Vector3(0, 0, 0.106), new T.Vector3(0, 0, 0), new T.Vector3(0, 0, -0.113)];
    for (let k = 1; k <= 20; k++)
      pts.push(
        new T.Vector3(
          s * 0.053 * (1 - Math.cos((Math.PI * k) / 20)),
          0,
          -0.113 - 0.053 * Math.sin((Math.PI * k) / 20)
        )
      );
    const geo = new T.TubeGeometry(new T.CatmullRomCurve3(pts), 64, 0.0185, 20, false);
    prop.add(new T.Mesh(geo, main));
    const end = new T.Mesh(new T.SphereGeometry(0.0185, 20, 12), main);
    end.position.copy(pts.at(-1));
    prop.add(end);
    function rod(radius, h, z, mat) {
      const part = new T.Mesh(new T.CylinderGeometry(radius, radius, h, 24), mat);
      part.rotation.x = Math.PI / 2;
      part.position.z = z;
      prop.add(part);
    }
    rod(0.013, 0.148, 0.177, main);
    rod(0.019, 0.017, 0.109, metal);
    rod(0.014, 0.012, 0.251, metal);
    grips[side] = prop;
  }
  makeHook('right', -1);
  makeHook('left', 1);

  return function poseAt(t, pose, mood = 'open', grip = 1, autoBlink = true) {
    vrm.humanoid.resetNormalizedPose();
    const wave = pose === 'wave',
      breath = sin(t * 3.1);
    if (pose !== 'tpose') {
      bone('chest').rotation.x = -0.012 * breath;
      bone('head').rotation.set(
        -0.032 + 0.015 * breath,
        wave ? -0.066 + 0.021 * sin(t * 2) : 0,
        wave ? -0.116 + 0.038 * sin(t * 2.4) : 0.016 * sin(t * 1.8)
      );
      for (const [side, s] of [
        ['left', 1],
        ['right', -1],
      ]) {
        const relaxed = white ? 0.727 : 0.997;
        bone(side + 'UpperArm').rotation.set(0, -s * 0.138, -s * (relaxed + 0.018 * breath), 'ZYX');
        bone(side + 'LowerArm').rotation.set(0, -s * 0.27, 0, 'ZYX');
        bone(side + 'Hand').rotation.set(white ? 0.32 : 0.84, -s * 0.04, -s * (white ? 0.11 : 0.25), 'ZYX');
      }
      if (wave) salute(1, sin(6.74 * t));
    }
    for (const [side, s] of [
      ['right', -1],
      ['left', 1],
    ]) {
      const hold = pose === side + 'Grip';
      grips[side].visible = hold;
      const strength = hold ? grip : !white && pose === 'rest' ? 0.18 : 0;
      for (const d of [25, 50, 75, 100]) {
        const key = side + 'Grip' + (d === 100 ? '' : d);
        vrm.expressionManager.setValue(key, Math.max(0, 1 - Math.abs(strength * 100 - d) / 25));
      }
      if (hold) {
        const axis = new T.Vector3(s, 0, 0);
        const top = new T.Quaternion().setFromUnitVectors(
          axis,
          new T.Vector3(0.59 * s, -0.43, 0.74).normalize()
        );
        const fore = new T.Quaternion().setFromUnitVectors(
          axis,
          new T.Vector3(0.149 * s, 0.453, 0.925).normalize()
        );
        const palm = new T.Quaternion().setFromEuler(new T.Euler(-PI / 2, -s * 0.63, 0, 'YXZ'));
        // Tilt the handle away from the chin on the shorter rig.
        if (white) palm.premultiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(1, 0, 0), 0.30));
        bone(side + 'UpperArm').quaternion.copy(top);
        bone(side + 'LowerArm').quaternion.copy(top.clone().invert().multiply(fore));
        bone(side + 'Hand').quaternion.copy(fore.clone().invert().multiply(palm));
      }
    }
    if (tail) {
      tail.rotation.copy(baseTail);
      if (pose !== 'tpose') tail.rotation.z += 0.064 * sin(3.5 * t);
    }
    const blink = Math.max(0, 1 - Math.abs(((t + 1.4) % 3.55) - 2.67) / 0.11);

    vrm.expressionManager.setValue('happy', mood === 'happy' ? 1 : 0);
    const wink = white && (mood === 'blinkLeft' || mood === 'blinkRight');
    if (white) {
      for (const key of ['blinkLeft', 'blinkRight', 'relaxed'])
        vrm.expressionManager.setValue(key, mood === key ? 1 : 0);
    }
    vrm.expressionManager.setValue('aa', mood === 'aa' || wink || mood === 'relaxed' ? 1 : 0);
    vrm.expressionManager.setValue(
      'blink',
      mood === 'blink' ? 1 : autoBlink && !wink ? blink * blink * (3 - 2 * blink) : 0
    );
    vrm.update(0);
  };
}
