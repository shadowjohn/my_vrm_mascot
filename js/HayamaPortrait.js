import * as T from 'three';
import { applyHayamaFace, scanEyes, VOWELS } from './HayamaFace.js';
import { DURATION, LINE, sampleSpeech } from './HayamaSpeech.js';
import { createVoice } from './HayamaVoice.js';
import { poseIdle, sampleIdle } from './HayamaIdle.js';

const $ = id => document.getElementById(id);

export function setupPortrait(vrm, canvas, camera, select, redraw, headScale=1) {
  const audio = $('speech'), play = $('speak'), slider = $('speech-time');
  const head = vrm.humanoid.getRawBoneNode('head');
  const poseHead = vrm.humanoid.getNormalizedBoneNode('head');
  const words = [];
  for (const char of LINE) {
    const span = document.createElement('span');
    span.textContent = char;
    $('line').append(span);
    if (!'，。？！'.includes(char)) words.push(span);
  }

  let portrait = false, expression = 'neutral', brow = 'auto', vowel = null;
  let gaze = 'follow', pointer = null, scanStart = 0, last = 0, tracking = 0;
  let talking = false, playing = false, cursor = 0, current = -1;
  const eyes = new T.Vector2();
  const idle = $('idle');
  let idleStart = null;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) idle.value = 'still';
  idle.onchange = () => { idleStart = null; redraw(); };
  slider.max = DURATION;

  function showTime(t) {
    cursor = t;
    slider.value = t;
    slider.style.setProperty('--fill', (100*t/DURATION)+'%');
    $('speech-clock').textContent = t.toFixed(2)+' / '+DURATION.toFixed(2);
  }
  function pause() {
    audio.pause();
    playing = false;
    play.textContent = cursor >= DURATION ? '重播台詞' : cursor ? '繼續播放' : '播放台詞';
  }
  function stop() {
    talking = false;
    showTime(0);
    pause();
  }
  function clearMouth() {
    if (expression === 'aa') {
      expression = 'neutral';
      select('expressions','expression',expression);
    }
    vowel = null;
    select('vowels','vowel',null);
  }
  function trial(time) {
    voice.stop();
    talking = true;
    clearMouth();
    showTime(time);
    redraw();
  }
  function failed() {
    pause();
    $('voice-note').textContent = '無法播放試音，可拖曳預覽嘴型';
    redraw();
  }
  audio.onerror = failed;
  audio.onpause = () => {
    if (playing && audio.paused && !audio.ended) {
      showTime(Math.min(audio.currentTime,DURATION));
      pause();
      redraw();
    }
  };
  audio.onended = () => {
    talking = false;
    showTime(DURATION);
    pause();
    redraw();
  };
  play.onclick = () => {
    if (playing) { audio.pause(); return; }
    if (audio.error) audio.load();
    trial(cursor >= DURATION ? 0 : cursor);
    audio.currentTime = cursor;
    playing = true;
    play.textContent = '暫停';
    $('voice-note').textContent = '台灣華語 · 合成試音';
    audio.play().catch(error => {
      if (error.name !== 'AbortError' && playing) failed();
    });
  };
  slider.oninput = () => {
    trial(slider.valueAsNumber);
    if (playing) audio.currentTime = cursor;
    else pause();
  };
  stop();

  const mic = $('mic'), file = $('file-play'), picker = $('voice-file'), level = $('level');
  const demo = $('demo-voice');
  const voice = createVoice((kind, message) => {
    mic.setAttribute('aria-pressed',String(kind === 'mic'));
    mic.querySelector('span').textContent = kind === 'mic' ? '停止收音' : '開啟麥克風';
    file.setAttribute('aria-pressed',String(kind === 'file'));
    file.querySelector('span').textContent = kind === 'file' ? '停止音檔' : '選擇音檔';
    demo.setAttribute('aria-pressed',String(kind === 'demo'));
    demo.textContent = kind === 'demo' ? '停止試音' : '共用試音';
    $('live-stop').hidden = !kind;
    $('live-stop').textContent = kind === 'mic' ? '停止收音' : kind === 'demo' ? '停止試音' : '停止音檔';
    $('live-note').textContent = message || '等待音源';
    level.value = 0;
    redraw();
  });
  function startVoice(source) {
    if (!portrait || document.hidden) return;
    stop();
    clearMouth();
    voice.start(source);
  }
  $('live').disabled = false;
  $('live-stop').onclick = () => voice.stop();
  mic.onclick = () => voice.kind === 'mic' ? voice.stop() : startVoice();
  demo.onclick = () => voice.kind === 'demo' ? voice.stop() : startVoice('demo');
  file.onclick = () => {
    const wasPlaying = voice.kind === 'file';
    voice.stop();
    if (!wasPlaying) picker.click();
  };
  picker.onchange = () => {
    const source = picker.files[0];
    picker.value = '';
    if (source) startVoice(source);
  };
  function background() {
    voice.stop();
    if (playing) audio.pause();
    idleStart = null;
  }
  window.addEventListener('pagehide', background);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) background();
    else redraw();
  });

  function listen(group, key, choose) {
    const controls = $(group);
    controls.disabled = false;
    for (const button of controls.querySelectorAll('button')) {
      button.onclick = () => {
        choose(button.dataset[key]);
        select(group, key, button.dataset[key]);
        redraw();
      };
    }
  }
  listen('expressions', 'expression', value => {
    expression = value;
    if (value === 'aa') { voice.stop(); stop(); }
    vowel = null;
    select('vowels','vowel',value === 'aa' ? 'aa' : null);
  });
  listen('brows', 'brow', value => { brow = value; });
  listen('vowels', 'vowel', value => {
    voice.stop();
    stop();
    clearMouth();
    vowel = value === 'closed' ? {} : {[value]:1};
  });
  listen('gaze','gaze',value => {
    gaze = value;
    scanStart = performance.now();
    pointer = null;
  });
  $('playback').disabled = false;

  let touchRelease;
  function follow(event) {
    if (gaze !== 'follow' || !event.isPrimary) return;
    clearTimeout(touchRelease);
    const r = canvas.getBoundingClientRect();
    pointer = new T.Vector2(2*(event.clientX-r.left)/r.width-1, 1-2*(event.clientY-r.top)/r.height);
    redraw();
  }
  const release = () => { clearTimeout(touchRelease); pointer = null; redraw(); };
  canvas.addEventListener('pointerdown', follow);
  canvas.addEventListener('pointermove', event => { if (!event.buttons) follow(event); });
  canvas.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') release(); });
  canvas.addEventListener('pointercancel', release);
  canvas.addEventListener('pointerup', e => {
    if (e.pointerType === 'touch' && e.isPrimary) touchRelease = setTimeout(release,650);
  });

  function target() {
    if (!pointer || gaze !== 'follow') return new T.Vector2();
    // Reconstruct the cursor on a plane just ahead of the eyes, then work
    // in head space so orbiting and turning the head preserve direction.
    const eye = vrm.lookAt.offsetFromHeadBone;
    const screen = head.localToWorld(eye.clone()).project(camera);
    const point = new T.Vector3(pointer.x,pointer.y,screen.z).unproject(camera);
    point.addScaledVector(camera.getWorldDirection(new T.Vector3()), -.12*headScale);
    head.worldToLocal(point).sub(eye);
    return new T.Vector2(point.x/(.19*headScale),point.y/(.14*headScale)).clampLength(0,1);
  }

  function draw(now, handView, resting) {
    const dt = Math.min(100,Math.max(0,now-last));
    last = now;
    if (playing) showTime(Math.min(audio.currentTime,DURATION));
    const line = talking ? sampleSpeech(cursor) : null;
    const live = voice.sample(dt/1000);
    if (live) level.value = live.level;
    // Keep pose inspections and the seekable line frame-exact. Natural
    // idle and breathing only layer on top of the restored standing rig.
    idle.disabled = !resting;
    const animate = resting && !line && idle.value !== 'still' && !document.hidden;
    const natural = animate && idle.value === 'natural';
    let movement, breath = 0;
    if (animate) {
      idleStart ??= now;
      const sample = sampleIdle((now-idleStart)/1000);
      breath = sample.breath;
      poseIdle(vrm, sample, 1, natural ? (live ? .38 : 1) : 0);
      if (natural) movement = sample;
    } else idleStart = null;
    if (line) {
      poseHead.rotation.x += line.nod;
      poseHead.rotation.z += line.tilt;
    }
    const scanning = portrait && gaze === 'scan';
    const scan = scanning ? scanEyes(Math.max(0,now-scanStart)/1000) : null;
    const goal = scan ? new T.Vector2(scan.x,scan.y) : target();
    // Crossfade the scripted glances as the pointer enters or leaves.
    // With no pointer, a scrub still samples the exact scripted pose.
    const mix = 1-Math.exp(-dt/48);
    const override = Number(Boolean(pointer));
    eyes.lerp(goal,mix);
    tracking += (override-tracking)*mix;
    const moving = eyes.distanceToSquared(goal) > .00001 || Math.abs(override-tracking) > .003;
    if (!moving) {
      eyes.copy(goal);
      tracking = override;
    }
    const next = line?.word ?? -1;
    if (next !== current) {
      words[current]?.classList.remove('current');
      words[next]?.classList.add('current');
      current = next;
    }
    const mouth = live?.mouth ?? line?.mouth ?? vowel ?? (expression === 'aa' ? {aa:1} : null);
    if (portrait) {
      for (const b of $('vowels').querySelectorAll('button')) {
        const key = b.dataset.vowel;
        const active = key === 'closed' ? VOWELS.every(k=>!(mouth?.[k]>.1)) : mouth?.[key]>.1;
        b.toggleAttribute('data-speaking', Boolean((line || live) && active));
      }
    }
    const automatic = line ?? movement;
    const glance = gaze === 'follow' ? (1-tracking)*(live ? .38 : 1) : 0;
    const autoBrow = brow === 'auto' && automatic;
    applyHayamaFace(vrm, {
      x:handView ? 0 : eyes.x + (automatic?.x ?? 0)*glance,
      y:handView ? 0 : eyes.y + (automatic?.y ?? 0)*glance,
      mouth,
      happy:Number(expression === 'happy'), focused:Number(expression === 'focused'),
      surprised:Number(expression === 'surprised'),
      blink:Math.max(Number(expression === 'blink'), line?.blink ?? 0, scan?.blink ?? movement?.blink ?? 0),
      brow:autoBrow ? automatic.brow : brow,
      browWeight:autoBrow ? automatic.browWeight : 1,
    });
    if (moving || playing || scanning || live || animate) redraw();
    // Scrubbing the recorded line must restore the same head and hair pose.
    return {motion:line ? null : animate ? 'idle' : 'still', breath};
  }

  function setPortrait(enabled) {
    if (!enabled && portrait) {
      voice.stop();
      stop();
      brow = 'auto';
      vowel = null;
      select('brows','brow',brow);
      select('vowels','vowel',expression === 'aa' ? 'aa' : null);
    }
    portrait = enabled;
    pointer = null;
    tracking = 0;
    eyes.set(0,0);
    document.querySelector('main').classList.toggle('portrait',enabled);
    $('face-toggle').textContent = enabled ? '回到全身' : '眼神與嘴型 ↗';
  }
  return {draw, setPortrait};
}
