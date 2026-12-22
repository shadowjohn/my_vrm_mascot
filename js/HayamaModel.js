import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { VRMLoaderPlugin } from '@pixiv/three-vrm';
import { CAST, TALL_CAST, comicRecipe } from './ComicCharacterRecipe.js';
import { hasHayamaFingers } from './HayamaHands.js';
import { FACE_KEYS, XIAOMI_FACE_KEYS } from './HayamaFace.js';
export { readHayamaRecipe, saveHayamaRecipe } from './ComicCharacterRecipe.js';

const base = new WeakMap();

export async function loadComicModel(profile) {
  if (!CAST.includes(profile) && !TALL_CAST.includes(profile)) throw new Error('未知的四格角色');
  const file = profile.modelFile;
  const MODEL = new URL('../models/'+file, import.meta.url);
  const loader = new GLTFLoader().register(parser => new VRMLoaderPlugin(parser));
  const { userData: { vrm } } = await loader.loadAsync(MODEL.href).catch(cause => {
    throw new Error('無法載入 models/'+file+'，請確認模型已建置', {cause});
  });
  const expressions = profile.id === 'xiaomi' ? XIAOMI_FACE_KEYS : FACE_KEYS;
  if (!vrm?.humanoid || vrm.meta?.name !== profile.metaName || !hasHayamaFingers(vrm) || !vrm.lookAt ||
      !expressions.every(name => vrm.expressionManager?.getExpression(name))) {
    throw new Error(profile.name+'模型的骨架或表情不符，請重建 '+file);
  }
  if (['hayama','xiaomi','abao','mswei'].includes(profile.id) && !vrm.springBoneManager?.joints.size) {
    throw new Error(profile.name+'缺少髮束彈性骨，請重建 '+file);
  }
  const spikes = [], dyes = [], camera = [];
  vrm.scene.traverse(mesh => {
    if (!mesh.isSkinnedMesh) return;
    mesh.frustumCulled = false;
    if (profile.id === 'zhengwei' && mesh.name.startsWith('Camera')) camera.push(mesh);
    if (mesh.name.startsWith('Spikes')) {
      const pos = mesh.geometry.attributes.position;
      spikes.push({pos, original:pos.array.slice()});
    }
    for (const mat of [].concat(mesh.material)) {
      if (mat.isOutline) continue;
      const key = mat.userData.hayamaTint;
      if (!key) continue;
      dyes.push({mat, key, part:mesh.name, color:mat.color.clone(), shade:mat.shadeColorFactor?.clone()});
    }
  });
  base.set(vrm, {spikes, dyes, profile, camera});
  setHayamaRest(vrm);
  return vrm;
}

export function setHayamaRest(vrm) {
  vrm.humanoid.resetNormalizedPose();
  const profile = base.get(vrm)?.profile;
  const drop = profile?.style === 'tall' ? 1.32 : profile?.id === 'xiaomi' ? 1.18 : 1.07;
  for (const [side, sign] of [['left', 1], ['right', -1]]) {
    vrm.humanoid.getNormalizedBoneNode(side+'UpperArm').rotation.set(-.08, 0, -sign*drop);
    vrm.humanoid.getNormalizedBoneNode(side+'LowerArm').rotation.set(0, -sign*.1, 0, 'XYZ');
    vrm.humanoid.getNormalizedBoneNode(side+'Hand').rotation.x = -.45;
  }
}

export const loadHayama = () => loadComicModel(CAST[0]);
export const applyHayamaRecipe = applyComicRecipe;

export function applyComicRecipe(vrm, raw) {
  const {spikes, dyes, profile, camera} = base.get(vrm);
  const recipe = comicRecipe(raw,profile);
  for (const mesh of camera) mesh.visible = recipe.camera !== 'off';
  const height = recipe.height / 100, width = recipe.build / 100;
  // Resize the skeleton and clothing together, then decouple the head width.
  vrm.scene.scale.set(width * height, height, height);
  vrm.humanoid.getRawBoneNode('head').scale.x = recipe.faceWidth / 100 / width;
  const hairline = profile.height * (1-.04*profile.headScale);
  for (const {pos, original} of spikes) {
    // Only the tips change. The undercut and forehead share the original hairline.
    for (let i = 1; i < original.length; i += 3) {
      pos.array[i] = original[i] + Math.max(0, original[i] - hairline) * (recipe.spikes / 100 - 1);
    }
    pos.needsUpdate = true;
  }
  for (const {mat, key, part, color, shade} of dyes) {
    // Tint in linear light while retaining each seam and lock's relative value.
    const ref = new THREE.Color(profile.defaults[key]);
    const paint = new THREE.Color(recipe[key]);
    const value = c => .2126*c.r + .7152*c.g + .0722*c.b;
    const ratio = value(color) / value(ref);
    if (recipe[key] === profile.defaults[key]) mat.color.copy(color);
    else if (key === 'hair') {
      // Leave room for the dark rim and lit ridge at both ends of the picker.
      const peak = Math.max(paint.r, paint.g, paint.b);
      if (peak > .52) paint.multiplyScalar(.52/peak);
      const lift = Math.max(0, .009 - peak);
      for (const channel of ['r', 'g', 'b']) {
        const dye = paint[channel] + lift;
        // A close shave still shows skin, even with jet black hair.
        mat.color[channel] = part === 'Undercut'
          ? color[channel] + .76*(dye-ref[channel])
          : dye * (part === 'Stubble' ? .58 : ratio);
      }
    } else mat.color.copy(paint).multiplyScalar(ratio);
    if (shade) {
      mat.shadeColorFactor.copy(shade);
      if (recipe[key] !== profile.defaults[key]) {
        mat.shadeColorFactor.copy(mat.color).multiplyScalar(value(shade) / value(color));
      }
    }
  }
  vrm.scene.updateMatrixWorld(true);
  return recipe;
}
