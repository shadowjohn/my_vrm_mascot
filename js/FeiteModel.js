import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { VRMLoaderPlugin } from '@pixiv/three-vrm';

const { PI, sin, cos } = Math;

export const FEITE = Object.freeze({ id: 'feite', name: '菲特', modelFile: 'feite.vrm' });
export const modelUrl = new URL('../models/' + FEITE.modelFile, import.meta.url);

export async function loadFeite() {
  const loader = new GLTFLoader().register((parser) => new VRMLoaderPlugin(parser));
  const vrm = (await loader.loadAsync(modelUrl.href)).userData.vrm;
  const expressions = ['happy', 'blink', 'aa'];
  for (const side of ['left', 'right']) {
    for (const step of ['25', '50', '75', '']) expressions.push(side + 'Grip' + step);
    if (!vrm?.scene.getObjectByName(side + 'GripSocket')) throw new Error('feite.vrm 缺少握柄節點');
  }
  if (
    vrm?.meta?.name !== '菲特 Feite' ||
    !vrm.humanoid ||
    !expressions.every((key) => vrm.expressionManager?.getExpression(key))
  ) {
    throw new Error('請使用工房版 feite.vrm');
  }
  vrm.scene.traverse((o) => {
    if (o.isSkinnedMesh) o.frustumCulled = false;
  });
  return vrm;
}

export function createFeitePerformance(vrm) {
  const bone = (name) => vrm.humanoid.getNormalizedBoneNode(name);
  const tail = vrm.scene.getObjectByName('tail');
  const baseTail = tail?.rotation.clone();

  // Orient the raised paw in camera-facing space, then express the rotations up the arm chain.
  function salute(amount, beat) {
    const arm = bone('rightUpperArm'),
      low = bone('rightLowerArm'),
      hand = bone('rightHand');
    const axis = new T.Vector3(-1, 0, 0);
    const top = new T.Quaternion().setFromUnitVectors(axis, new T.Vector3(-0.843, -0.51, 0.23).normalize());
    const fore = new T.Quaternion().setFromUnitVectors(
      axis,
      new T.Vector3(-0.709 + 0.036 * beat, 0.622, 0.356).normalize()
    );
    const palm = new T.Quaternion().setFromEuler(new T.Euler(-1.5, -0.23, -1.14 + 0.218 * beat, 'ZYX'));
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
        bone(side + 'UpperArm').rotation.set(0, -s * 0.138, -s * (0.997 + 0.018 * breath), 'ZYX');
        bone(side + 'LowerArm').rotation.set(0, -s * 0.27, 0, 'ZYX');
        bone(side + 'Hand').rotation.set(0.84, -s * 0.04, -s * 0.25, 'ZYX');
      }
      if (wave) salute(1, sin(6.74 * t));
    }
    for (const [side, s] of [
      ['right', -1],
      ['left', 1],
    ]) {
      const hold = pose === side + 'Grip';
      grips[side].visible = hold;
      const strength = hold ? grip : pose === 'rest' ? 0.18 : 0;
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
    vrm.expressionManager.setValue('aa', mood === 'aa' ? 1 : 0);
    vrm.expressionManager.setValue(
      'blink',
      mood === 'blink' ? 1 : autoBlink ? blink * blink * (3 - 2 * blink) : 0
    );
    vrm.update(0);
  };
}
