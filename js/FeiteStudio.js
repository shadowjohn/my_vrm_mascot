import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { createFeitePerformance, loadFeite, outfits } from './FeiteModel.js';

const $ = (id) => document.getElementById(id);
const { PI, cos, sin } = Math;

export async function runFeiteStudio({ angles, select, outfit, face }) {
  const white = outfit === 'white';
  const variant = outfits[outfit];
  const panel = document.querySelector('.editor');
  panel.classList.add('feite-editor');
  panel.replaceChildren($('feite-tools').content.cloneNode(true));
  if (white) {
    document.querySelector('.stage').classList.add('white-suit');
    // Show the side with the antenna, like the official turnaround.
    angles = { ...angles, right: PI / 2, threeQuarter: PI / 4 };
    $('views').querySelector('[data-view=right]').textContent = '左側';
    for (const [key, text] of [['blinkRight', '眨右眼'], ['blinkLeft', '眨左眼'], ['relaxed', '開心']]) {
      const button = document.createElement('button');
      button.dataset.expression = key;
      button.textContent = text;
      $('expressions').append(button);
    }
  } else {
    $('feite-prompt').href = 'docs/feite/avatar_prompt-navy.md';
  }
  const art = panel.querySelector('.feite-art');
  const refs = white
    ? [['official/fit-four-views.png', '正式四視圖'], ['official/fit-smile.jpg', '站著微笑'], ['official/fit-laugh.jpg', '瞇眼笑']]
    : [['feite-2d.png', '跳躍設定稿'], ['feite-3d.png', '揮手設定稿'], ['feite-rain.png', '撐傘設定稿']];
  art.classList.toggle('official', white);
  for (const [file, label] of refs) {
    const ref = document.createElement('a');
    ref.href = 'docs/feite/' + file;
    ref.target = '_blank';
    ref.rel = 'noopener';
    const image = new Image();
    image.alt = '菲特' + label;
    image.src = ref.href;
    ref.append(image);
    art.append(ref);
  }
  document.querySelector('.activity').remove();
  const link = document.querySelector('header .link');
  link.href = variant.url.href;
  link.download = variant.file;
  link.textContent = '下載 VRM ↓';
  link.title = '下載菲特 · ' + variant.label;
  link.style.marginLeft = 'auto';
  $('save').remove();
  const pause = $('audition');
  pause.textContent = '暫停動作';
  const host = $('viewport');
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.domElement.setAttribute('aria-label', '菲特試鏡，可旋轉縮放');
  host.appendChild(renderer.domElement);
  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(22, 1, 0.035, 24);
  const orbit = new OrbitControls(camera, renderer.domElement);
  orbit.enablePan = false;
  orbit.minPolarAngle = 0.48;
  orbit.maxPolarAngle = 1.58;
  orbit.target.set(0, 0.775, 0);
  const environment = new RoomEnvironment();
  const pmrem = new T.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(environment, 0.064).texture;
  scene.environmentIntensity = white ? 0.24 : 0.38;
  pmrem.dispose();
  environment.dispose();
  scene.add(new T.HemisphereLight(0xfff6ec, white ? 0xe1ecff : 0xffe5d7, white ? 1.32 : 1.08));
  function softbox(color, intensity, x, y, z) {
    const lamp = new T.DirectionalLight(color, white ? 0.72 * intensity : intensity);
    lamp.position.set(x, y, z);
    scene.add(lamp);
  }
  softbox(0xffefde, 1.35, -3, 4.5, 4);
  softbox(0xc9eaff, 0.78, 4, 2, 3.8);
  softbox(0xfff6e8, 1.94, 2.6, 4, -4);

  function gradient(size, center, edge, x, y) {
    const c = document.createElement('canvas');
    c.width = c.height = size;
    const g = c.getContext('2d'),
      r = g.createRadialGradient(size * x, size * y, 1, size * x, size * y, size * 0.5);
    r.addColorStop(0, center);
    r.addColorStop(1, edge);
    g.fillStyle = r;
    g.fillRect(0, 0, size, size);
    const texture = new T.CanvasTexture(c);
    texture.colorSpace = T.SRGBColorSpace;
    return texture;
  }
  const contact = gradient(256, '#322841', '#32284100', 0.5, 0.5);
  function shadow(x, z, w, d, opacity) {
    const mesh = new T.Mesh(
      new T.PlaneGeometry(w, d),
      new T.MeshBasicMaterial({
        map: contact,
        transparent: true,
        opacity,
        depthWrite: false,
        side: T.DoubleSide,
      })
    );
    mesh.rotation.x = -PI / 2;
    mesh.position.set(x, -0.001, z);
    scene.add(mesh);
  }
  shadow(0, -0.03, 1.19, 0.96, 0.19);
  if (white) shadow(0.34, -0.38, 0.64, 0.39, 0.14);
  else shadow(-0.31, -0.22, 0.64, 0.42, 0.12);
  for (const s of [-1, 1]) {
    shadow(0.143 * s, 0.019, 0.365, 0.46, 0.26);
    shadow(0.143 * s, 0.019, 0.229, 0.302, 0.46);
  }

  const vrm = await loadFeite(outfit);
  scene.add(vrm.scene);
  const poseAt = createFeitePerformance(vrm);
  let pose = white ? 'rest' : 'wave',
    mood = 'open',
    view = face ? 'face' : 'front',
    seconds = 0,
    playing = true,
    prev = performance.now();
  const pressure = $('pressure');
  const gripView = $('views').querySelector('[data-view=hand]');
  gripView.textContent = '握柄特寫';

  function draw() {
    poseAt(seconds, pose, mood, pressure.valueAsNumber / 100);
    renderer.render(scene, camera);
  }
  function animate(ms) {
    seconds += Math.max(0, Math.min(0.1, (ms - prev) / 1000));
    prev = ms;
    draw();
  }
  pause.onclick = () => {
    playing = !playing;
    pause.textContent = playing ? '暫停動作' : '繼續動作';
    prev = performance.now();
    renderer.setAnimationLoop(playing ? animate : null);
  };
  function frame(yaw = orbit.getAzimuthalAngle()) {
    const w = host.clientWidth,
      h = host.clientHeight;
    if (!w || !h) return;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    const close = view === 'hand',
      portrait = view === 'face';
    const height = close ? 0.51 : portrait ? 1.14 : 1.83;
    const width = close ? 0.58 : portrait ? 1.42 : 1.63;
    const distance = Math.max(height, width / camera.aspect) / 2 / Math.tan((camera.fov * PI) / 360);
    orbit.minDistance = close ? 0.58 : 1.56;
    orbit.maxDistance = distance * 1.5;
    orbit.target.set(0, portrait ? (white ? 1.057 : 0.943) : 0.775, 0);
    if (close) {
      poseAt(seconds, pose, mood, pressure.valueAsNumber / 100);
      vrm.scene
        .getObjectByName((pose === 'leftGrip' ? 'left' : 'right') + 'GripSocket')
        .getWorldPosition(orbit.target);
    }
    camera.position.set(distance * sin(yaw), distance * 0.064, distance * cos(yaw)).add(orbit.target);
    orbit.update();
    draw();
  }
  function setView(value) {
    view = value;
    select('views', 'view', view);
    // Approach from the side of the selected hand to keep the visor behind the grip.
    frame(view === 'hand' ? (pose === 'leftGrip' ? 0.84 : -0.84) : angles[view]);
  }
  function setPose(value) {
    pose = value;
    select('poses', 'pose', pose);
    pressure.closest('.row').hidden = !pose.endsWith('Grip');
    if (view === 'hand') setView(pose.endsWith('Grip') ? 'hand' : 'front');
    else draw();
  }
  for (const b of $('poses').querySelectorAll('button')) b.onclick = () => setPose(b.dataset.pose);
  for (const b of $('expressions').querySelectorAll('button'))
    b.onclick = () => {
      mood = b.dataset.expression;
      select('expressions', 'expression', mood);
      draw();
    };
  for (const b of $('views').querySelectorAll('button'))
    b.onclick = () => {
      if (b === gripView && !pose.endsWith('Grip')) setPose('rightGrip');
      setView(b.dataset.view);
    };
  pressure.oninput = () => {
    $('pressure-value').textContent = pressure.value + '%';
    draw();
  };
  orbit.addEventListener('change', () => {
    if (!playing) draw();
  });
  orbit.addEventListener('start', () =>
    select('views', 'view', view === 'hand' || view === 'face' ? view : null)
  );
  function resize() {
    renderer.setSize(host.clientWidth, host.clientHeight, false);
    frame();
  }
  new ResizeObserver(resize).observe(host);
  resize();
  setPose(pose);
  setView(view);
  select('expressions', 'expression', mood);
  for (const id of ['views', 'poses', 'expressions', 'audition']) $(id).disabled = false;
  $('status').textContent = variant.label + ' · 選擇左右手握柄可調整握力';
  $('loading').hidden = true;
  renderer.setAnimationLoop(animate);
}
