import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { FEITE, outfits } from './FeiteModel.js';
import { CAST, TALL_CAST, BOUNDS, comicActor, comicRecipe, readComicRecipe, saveComicRecipe } from './ComicCharacterRecipe.js';
import { poseHayamaHands } from './HayamaHands.js';
import { createStudioHair } from './HayamaHair.js';
import { createStudioTorso } from './HayamaTorso.js';
import { setupPortrait } from './HayamaPortrait.js';
import { createCameraGrip, photoPose, photoDuration } from './ZhengweiCamera.js';
import { createTabletGrip } from './XiaomiTablet.js';
import { applyHayamaFace } from './HayamaFace.js';
import {
  loadComicModel, applyComicRecipe, setHayamaRest,
} from './HayamaModel.js';

const $ = id => document.getElementById(id);
const angles = { front: 0, right: -Math.PI/2, threeQuarter: -Math.PI/4, back: Math.PI, face: 0, hand: .13 };
const waveDuration = 2.2;
const usesProp = pose => pose === 'photo' || pose === 'tablet';
const query = new URLSearchParams(location.search);
// Both FIT outfits use dedicated rigs outside the paired human recipes.
const mascot = query.get('actor') === FEITE.id;
const outfit = mascot && query.get('outfit') === 'white' ? 'white' : 'navy';
const tall = !mascot && query.get('style') === 'tall';
const profile = mascot ? FEITE : comicActor(query) ?? (tall ? TALL_CAST : CAST)[0];
const auditionUrl = 'audition.html?actor='+profile.id+(tall ? '&style=tall' : '');
let unsaved = false;

function prepareCast() {
  const picker = $('cast');
  const actors = [...CAST, FEITE];
  const index = actors.findIndex(actor => actor.id === profile.id);
  for (const {id,name} of actors) picker.add(new Option(name,id));
  picker.value = profile.id;
  function switchTo(id, nextTall, nextOutfit = 'navy') {
    if (id === profile.id && tall === nextTall && outfit === nextOutfit) return;
    const change = tall === nextTall ? '角色' : '比例';
    if (unsaved && !confirm('目前造型尚未儲存。要放棄修改並切換'+change+'嗎？')) return;
    const url = new URL(location.href);
    url.searchParams.set('actor',id);
    if (id === FEITE.id && nextOutfit === 'white') url.searchParams.set('outfit','white');
    else url.searchParams.delete('outfit');
    if (nextTall && id !== FEITE.id) url.searchParams.set('style','tall');
    else url.searchParams.delete('style');
    const portrait = $('views').disabled ? query.get('view') === 'face'
      : $('views').querySelector('[data-view=face]').getAttribute('aria-pressed') === 'true';
    if (portrait) url.searchParams.set('view','face');
    else url.searchParams.delete('view');
    location.assign(url);
  }
  picker.onchange = () => {
    const next = picker.value;
    picker.value = profile.id;
    switchTo(next,tall);
  };
  if (mascot) {
    const group = $('proportions');
    group.setAttribute('aria-label','菲特服裝');
    group.replaceChildren();
    for (const [key, variant] of Object.entries(outfits)) {
      const button = document.createElement('button');
      button.textContent = variant.label;
      button.dataset.outfit = key;
      button.onclick = () => switchTo(FEITE.id,false,key);
      group.append(button);
    }
    select('proportions','outfit',outfit);
  } else {
    select('proportions','style',tall ? 'tall' : 'q');
    for (const button of $('proportions').querySelectorAll('button')) {
      const nextTall = button.dataset.style === 'tall';
      if (nextTall) button.textContent = '長身版 · '+TALL_CAST[index].heads+' 頭身';
      button.onclick = () => switchTo(profile.id,nextTall);
    }
  }
  const name = profile.name;
  const label = mascot ? name+' · '+outfits[outfit].label : tall ? name+' '+profile.heads+' 頭身' : name;
  document.title = label+' · 四格角色工房｜捏角寶';
  document.querySelector('.stage').setAttribute('aria-label',label+' 3D 預覽');
  document.querySelector('.identity h1').textContent = name;
  document.querySelector('.identity small').textContent = mascot ? 'FIT' : profile.id.toUpperCase();
  document.querySelector('.identity b').textContent = String(index+1).padStart(2,'0');
  $('loading').textContent = '正在載入'+label+'…';
  if (mascot) return;
  const link = document.querySelector('header .link');
  link.href = auditionUrl;
  link.title = '試鏡上次儲存的'+label+'造型';
  $('scripted').hidden = profile.id !== 'hayama';
  $('spikes').closest('.row').hidden = !['hayama','damin'].includes(profile.id);
  if (profile.id === 'damin') document.querySelector('label[for=spikes]').textContent = '髮頂高度';
  if (profile.id === 'xiaohei' || profile.id === 'zhengwei') $('hair-label').textContent = '帽色';
  $('camera-mode').closest('.row').hidden = !profile.defaults.camera;
  $('tablet').hidden = $('surprised').hidden = profile.id !== 'xiaomi';
  if (profile.id !== 'hayama') $('jacket-label').textContent = '上衣';
}

function select(group, key, value) {
  for (const button of $(group).querySelectorAll('button')) {
    button.setAttribute('aria-pressed', String(button.dataset[key] === value));
  }
}

// The normalized rig faces +Z. Offset the hips by the ankle displacement,
// measured in parent space, so the two flat soles stay on the floor at any scale.
function squat(bone) {
  const hips = bone('hips');
  const ankle = () => hips.parent.worldToLocal(bone('rightFoot').getWorldPosition(new T.Vector3()));
  const before = ankle();
  for (const side of ['left', 'right']) {
    bone(side+'UpperLeg').rotation.x = -.68;
    bone(side+'LowerLeg').rotation.x = 1.18;
    bone(side+'Foot').rotation.x = -.50;
    bone(side+'UpperArm').rotation.x = -.52;
  }
  hips.position.add(before.sub(ankle()));
  bone('spine').rotation.x = .16;
  bone('head').rotation.x = -.10;
}

function poseCharacter(vrm, pose, seconds, hand, follow = false) {
  setHayamaRest(vrm);
  const bone = name => vrm.humanoid.getNormalizedBoneNode(name);
  let lift = 0, reach = 0;
  if (pose === 'hand') {
    // Share the palm-up twist with the forearm. Twisting the wrist alone
    // folds the skin across the back of the hand in close-up.
    const roll = 1.12;
    bone('rightUpperArm').rotation.set(0, .22, -.18);
    bone('rightLowerArm').rotation.set(-roll, 0, .18-Math.PI/2, 'ZYX');
    bone('rightHand').rotation.set(roll-Math.PI/2, 0, 0);
  } else if (pose === 'wave') {
    const t = Math.max(0, Math.min(1, seconds/.4, (waveDuration-seconds)/.45));
    lift = t*t*(3-2*t);
    const swing = Math.sin((seconds-.4)*10);
    reach = lift*(.86+.14*swing);
    const upper = bone('rightUpperArm').rotation;
    upper.z += (.04 - upper.z + .045*swing)*lift;
    upper.y += .2*lift;
    const elbow = bone('rightLowerArm').rotation;
    elbow.z += (-1.48 + .21*swing)*lift;
    // Turn the palm toward the camera and let the wrist lead each change of direction.
    const wrist = bone('rightHand').rotation;
    wrist.set(wrist.x + (-1.37-wrist.x)*lift, 0, .31*Math.sin((seconds-.34)*10)*lift, 'ZYX');
    // Redistribute the roll without changing the final orientation of the palm.
    const roll = new T.Quaternion().setFromAxisAngle(new T.Vector3(1, 0, 0), -.59*lift);
    bone('rightLowerArm').quaternion.multiply(roll);
    bone('rightHand').quaternion.premultiply(roll.invert());
    bone('head').rotation.z = -.065*lift;
    if (follow) {
      // The shoulder leads the greeting. A small answering tilt of the head
      // lets the fringe and the shoulder braid respond at different times.
      const sway = Math.sin((seconds-.45)*5);
      bone('chest').rotation.set(-.022*lift, (.072+.032*sway)*lift, -.031*lift);
      bone('neck').rotation.y = -.04*lift;
      bone('head').rotation.x = .055*lift*Math.sin((seconds-.23)*5);
      bone('head').rotation.y = -.07*lift*Math.sin((seconds-.31)*5);
      bone('head').rotation.z -= .048*lift*sway;
    }
  } else if (pose === 'elbow') {
    bone('rightLowerArm').rotation.set(0, Math.PI/2, 0);
  } else if (pose === 'turn') {
    if (follow) {
      bone('chest').rotation.y = -.12;
      bone('neck').rotation.y = -.11;
      bone('head').rotation.y = -.43;
    } else bone('head').rotation.y = -.66;
  } else if (pose === 'squat') {
    squat(bone);
  }
  if (hand === 'auto') poseHayamaHands(vrm, 'wave', lift);
  else poseHayamaHands(vrm, hand);
  return reach;
}

function framing(recipe, aspect, zoom) {
  // Preserve a shared baseline. The 14% of H above the fixed hairline
  // and the extended arm during a wave define the two limiting dimensions.
  const scale = profile.height*recipe.height/100;
  const crown = scale*(1 + (.1 + Math.max(0, recipe.spikes-100)*.0014)*profile.headScale);
  // The taller rig raises the wrist above its crown during a wave.
  const top = tall ? Math.max(1.14,scale*1.14) : Math.max(1.17,crown+.075);
  const reach = scale*recipe.build/100*(tall ? .52 : .62);
  const halfHeight = Math.max((top+.09)/2, reach/aspect);
  const center = (top-.09)/2;
  // As the user zooms in, keep the face in view instead of framing the zipper.
  const targetY = center + Math.max(0, 1-1/zoom)*(crown-.06*profile.headScale-center);
  return {halfHeight, targetY};
}

// One transparent decal for the floor, including the darker contact patches
// below each boot. Its footprint follows the model through every camera angle.
function studioFloor() {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 1024;
  const ctx = canvas.getContext('2d');
  ctx.translate(512, 512);
  ctx.scale(1024, 1024);
  function shade(x, z, size, alpha) {
    const fill = ctx.createRadialGradient(x, z, 0, x, z, size);
    fill.addColorStop(0, 'rgba(74, 42, 21, '+alpha+')');
    fill.addColorStop(1, 'rgba(74, 42, 21, 0)');
    ctx.fillStyle = fill;
    ctx.fillRect(-.5, -.5, 1, 1);
  }
  ctx.beginPath();
  ctx.arc(0, 0, .425, 0, Math.PI*2);
  ctx.fillStyle = '#dfc49452';
  ctx.fill();
  ctx.lineWidth = .003;
  ctx.strokeStyle = '#a46c386b';
  ctx.stroke();
  shade(0, -.03, tall ? .24 : .38, .22);
  const stance = tall ? .05 : .12;
  for (const x of [-stance, stance]) shade(x, .025, tall ? .096 : .156, .58);
  const mesh = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({
    map: new T.CanvasTexture(canvas), transparent: true, depthWrite: false,
  }));
  mesh.rotation.x = -Math.PI/2;
  mesh.position.y = -.001;
  return mesh;
}

async function run() {
  prepareCast();
  if (mascot) {
    const { runFeiteStudio } = await import('./FeiteStudio.js');
    return runFeiteStudio({angles, select, outfit, face: query.get('view') === 'face'});
  }
  const host = $('viewport');
  const renderer = new T.WebGLRenderer({antialias: true, alpha: true});
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  const vrm = await loadComicModel(profile);
  const holdCamera = profile.defaults.camera ? createCameraGrip(vrm, tall) : null;
  const holdTablet = profile.id === 'xiaomi' ? createTabletGrip(vrm, tall, profile.height) : null;
  const qHair = !tall && ['mswei','abao'].includes(profile.id);
  const hair = ['xiaomi','mswei','abao'].includes(profile.id)
    ? createStudioHair(vrm, {useModelSettings: qHair}) : null;
  const torso = tall && hair ? createStudioTorso(vrm) : null;
  const scene = new T.Scene();
  const floor = studioFloor();
  const key = new T.DirectionalLight(0xfff2e9, 1.65);
  const rim = new T.DirectionalLight(0xffe3bb, 1.22);
  key.position.set(-3, 5, 5);
  rim.position.set(3, 4, -4);
  scene.add(key, rim, new T.HemisphereLight(0xfffbf7, 0xd8c2ae, 1.76), floor, vrm.scene);
  // Isolate the hand and forearm in the detail view. Orbiting behind the
  // fingers would otherwise put the face between the hand and the camera.
  const surroundings = [floor];
  const handParts = new Set(['WorkwearSkin', 'WorkwearPalmCrease', 'WorkwearPalmPad', 'WorkwearNail']);
  vrm.scene.traverse(mesh => {
    if (mesh.isSkinnedMesh && mesh.visible && !handParts.has(mesh.name)) surroundings.push(mesh);
  });
  host.appendChild(renderer.domElement);
  renderer.domElement.setAttribute('aria-label', profile.name+'預覽，可拖曳旋轉或縮放');

  const camera = new T.OrthographicCamera(-1, 1, 1, -1, .1, 12);
  const orbit = new OrbitControls(camera, renderer.domElement);
  orbit.enablePan = false;
  orbit.minPolarAngle = 1.24;
  orbit.maxPolarAngle = 1.52;
  orbit.minZoom = .8;
  orbit.maxZoom = 2.6;

  let recipe, pose = 'rest', hand = 'auto', poseStart = 0, frame = 0;
  let handView = false, faceView = false;
  const portrait = setupPortrait(vrm, renderer.domElement, camera, select, requestDraw,
    tall ? profile.height*profile.headScale : 1);
  function requestDraw() {
    if (!frame) frame = requestAnimationFrame(draw);
  }
  function draw(now) {
    frame = 0;
    const seconds = Math.max(0, now-poseStart)/1000;
    if ((pose === 'wave' && seconds >= waveDuration) || (pose === 'photo' && seconds >= photoDuration)) {
      pose = 'rest';
      select('poses', 'pose', pose);
    }
    const reach = poseCharacter(vrm, handView ? 'hand' : pose, seconds, hand, Boolean(hair));
    const idle = (pose === 'rest' || pose === 'tablet') && !handView;
    const resting = portrait.draw(now, handView, idle);
    holdTablet?.(pose === 'tablet' && !handView && hand === 'auto');
    if (holdCamera) {
      const photo = pose === 'photo' ? photoPose(seconds) : null;
      const hold = recipe.camera === 'hold' && !handView && hand === 'auto' && pose === 'rest';
      holdCamera({hold:hold || Boolean(photo), photo});
      if (photo) applyHayamaFace(vrm, {focused:.73*photo.lift, happy:photo.smile, blink:photo.press});
    }
    if (hair) {
      let motion = null;
      if (!handView && !document.hidden) {
        if (idle) motion = resting.motion;
        else if (pose === 'turn' || pose === 'wave') motion = pose;
      }
      torso?.(now, motion, resting.breath, reach);
      if (hair(now, motion, recipe)) requestDraw();
    } else vrm.update(0);
    renderer.render(scene, camera);
    if (pose === 'wave' || pose === 'photo') requestDraw();
  }

  function fit() {
    const width = Math.max(1, host.clientWidth);
    const height = Math.max(1, host.clientHeight);
    const aspect = width/height;
    const scale = profile.height*recipe.height/100;
    let {halfHeight, targetY} = framing(recipe, aspect, camera.zoom);
    const target = new T.Vector3(0, targetY, 0);
    if (handView) {
      poseCharacter(vrm, 'hand', 0, hand);
      vrm.update(0);
      vrm.humanoid.getRawBoneNode('rightHand').getWorldPosition(target);
      const handScale = scale*(tall ? .102/.114 : 1);
      target.y += .043 * handScale;
      halfHeight = .105 * handScale * Math.max(1, recipe.build/100/aspect);
    } else if (faceView) {
      const compact = height < 500;
      const extra = Math.max(0,recipe.spikes-100)*.00065;
      // The two rigs share the scalp as their fixed point, not the chin.
      const faceScale = scale*profile.headScale;
      target.y = scale - ((compact ? .212 : .194) - extra)*faceScale;
      halfHeight = Math.max((compact ? .366 : .347) + extra, recipe.faceWidth/100*(tall ? .28 : .264)/aspect)*faceScale;
    }
    camera.top = halfHeight;
    camera.bottom = -halfHeight;
    camera.right = halfHeight*aspect;
    camera.left = -camera.right;
    camera.updateProjectionMatrix();
    camera.position.sub(orbit.target).add(target);
    orbit.target.copy(target);
    orbit.update();
    requestDraw();
  }
  function resize() {
    renderer.setSize(Math.max(1, host.clientWidth), Math.max(1, host.clientHeight), false);
    fit();
  }
  function setView(view) {
    const yaw = angles[view];
    handView = view === 'hand';
    faceView = view === 'face';
    portrait.setPortrait(faceView);
    for (const mesh of surroundings) {
      mesh.visible = !handView && !(recipe.camera === 'off' && mesh.name.startsWith('Camera'));
    }
    // The opposite arm shares the same skin mesh.
    camera.near = handView ? 3.7 : .1;
    camera.far = handView ? 4.3 : 12;
    if (faceView || (handView && (pose === 'wave' || usesProp(pose)))) pose = 'rest';
    select('poses', 'pose', handView ? null : pose);
    camera.zoom = 1;
    camera.position.set(Math.sin(yaw)*4, .43, Math.cos(yaw)*4).add(orbit.target);
    fit();
    select('views', 'view', view);
    requestDraw();
  }
  let previousZoom = camera.zoom;
  orbit.addEventListener('change', () => {
    if (camera.zoom !== previousZoom) {
      previousZoom = camera.zoom;
      fit();
    }
    requestDraw();
  });
  orbit.addEventListener('start', () => select('views', 'view', handView ? 'hand' : faceView ? 'face' : null));
  $('face-toggle').onclick = () => setView(faceView ? 'front' : 'face');
  for (const button of $('views').querySelectorAll('button')) {
    button.onclick = () => setView(button.dataset.view);
  }
  for (const button of $('poses').querySelectorAll('button')) {
    button.onclick = () => {
      if (handView || (faceView && usesProp(button.dataset.pose))) setView('front');
      pose = button.dataset.pose;
      if (usesProp(pose)) {
        hand = 'auto';
        select('hands','hand',hand);
      }
      poseStart = performance.now();
      select('poses', 'pose', pose);
      requestDraw();
    };
  }
  for (const button of $('hands').querySelectorAll('button')) {
    button.onclick = () => {
      if (usesProp(pose)) {
        pose = 'rest';
        select('poses','pose',pose);
      }
      hand = button.dataset.hand;
      select('hands', 'hand', hand);
      requestDraw();
    };
  }

  function status(message, state = '') {
    if (state !== 'error') unsaved = state === 'dirty';
    $('status').textContent = message;
    $('status').dataset.state = state;
  }
  function apply(raw) {
    recipe = comicRecipe(raw,profile);
    applyComicRecipe(vrm, recipe);
    if (recipe.camera) {
      $('camera-mode').value = recipe.camera;
      $('photo').hidden = recipe.camera !== 'hold';
      if ($('photo').hidden && pose === 'photo') {
        pose = 'rest';
        select('poses','pose',pose);
      }
      if (handView) for (const mesh of surroundings) mesh.visible = false;
    }
    floor.scale.setScalar(profile.height*recipe.height/100);
    for (const [key, [min, max]] of Object.entries(BOUNDS)) {
      const input = $(key);
      input.min = min;
      input.max = max;
      input.value = recipe[key];
      input.style.setProperty('--fill', (recipe[key]-min)*100/(max-min)+'%');
      $(key+'-value').textContent = recipe[key]+'%';
    }
    for (const key of ['hair', 'jacket']) {
      $(key).value = recipe[key];
      $(key+'-value').textContent = recipe[key];
    }
    fit();
  }
  $('camera-mode').onchange = () => {
    apply({...recipe, camera:$('camera-mode').value});
    status('造型尚未儲存', 'dirty');
  };
  for (const key of [...Object.keys(BOUNDS), 'hair', 'jacket']) {
    $(key).oninput = () => {
      apply({...recipe, [key]: key in BOUNDS ? $(key).valueAsNumber : $(key).value});
      status('造型尚未儲存', 'dirty');
    };
  }
  $('reset').onclick = () => {
    apply(profile.defaults);
    setView('front');
    status('已還原原始造型，尚未儲存', 'dirty');
  };
  function save(audition) {
    try {
      saveComicRecipe(profile,recipe);
    } catch {
      status('儲存失敗，造型仍保留在本頁。請確認瀏覽器允許儲存。', 'error');
      return;
    }
    status('已儲存到這個瀏覽器');
    if (audition) location.assign(auditionUrl);
  }
  $('save').onclick = () => save(false);
  $('audition').onclick = () => save(true);
  apply(readComicRecipe(profile));
  resize();
  setView(new URLSearchParams(location.search).get('view') === 'face' ? 'face' : 'front');
  new ResizeObserver(resize).observe(host);
  for (const key of ['fields', 'views', 'face-toggle', 'hands', 'poses', 'reset', 'save', 'audition']) {
    $(key).disabled = false;
  }
  $('loading').hidden = true;
  status('造型儲存在這個瀏覽器，表情、手型與動作僅供預覽');
}

run().catch(error => {
  $('loading').textContent = '無法載入'+profile.name+'，請檢查模型與網路後重新整理。';
  $('status').textContent = error.message?.includes(profile.modelFile) ? '預覽未就緒，'+error.message : '預覽未就緒';
  $('status').dataset.state = 'error';
  console.error(error);
});
