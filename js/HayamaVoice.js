import { createLipSync } from './HayamaLipSync.js';

// Each request owns its audio graph. A permission prompt can outlive the
// portrait or a newer request, so never attach a late stream to another graph.
export function createVoice(onChange) {
  let active = null;
  function stop(message = '') {
    const s = active;
    if (!s) return;
    active = null;
    s.stream?.getTracks().forEach(track => track.stop());
    if (s.audio) {
      s.audio.pause();
      s.audio.removeAttribute('src');
      s.audio.load();
      if (s.url) URL.revokeObjectURL(s.url);
    }
    s.source?.disconnect();
    s.analyser?.disconnect();
    s.context?.close().catch(() => {});
    onChange('', message);
  }

  async function start(file = null) {
    stop();
    const demo = file === 'demo';
    const s = {kind: demo ? 'demo' : file ? 'file' : 'mic'};
    active = s;
    const fail = message => { if (s === active) stop(message); };
    if (!window.AudioContext) return fail('此瀏覽器不支援音訊分析');
    if (!file && !navigator.mediaDevices?.getUserMedia) {
      return fail('收音需要支援麥克風的瀏覽器及 localhost 或 HTTPS');
    }
    onChange(s.kind, file ? '正在開啟音檔…' : '等待麥克風授權…');
    try {
      const ctx = s.context = new AudioContext();
      const analyser = s.analyser = ctx.createAnalyser();
      // Keep the analysis window close to 43 ms on typical devices.
      analyser.fftSize = 2 ** Math.round(Math.log2(ctx.sampleRate * .043));
      analyser.smoothingTimeConstant = 0;
      s.wave = new Float32Array(analyser.fftSize);
      s.bins = new Float32Array(analyser.frequencyBinCount);
      s.sync = createLipSync(ctx.sampleRate, analyser.fftSize);
      await ctx.resume();
      if (s !== active) return;
      if (file) {
        s.audio = new Audio();
        if (!demo) s.url = URL.createObjectURL(file);
        s.audio.onended = () => { if (s === active) stop(); };
        s.audio.onerror = () => fail('無法播放，請換一個音檔');
        s.audio.src = demo ? new URL('../data/comic/cast-test.wav',import.meta.url).href : s.url;
        s.source = ctx.createMediaElementSource(s.audio);
        s.source.connect(analyser);
        analyser.connect(ctx.destination);
        await s.audio.play();
      } else {
        const stream = await navigator.mediaDevices.getUserMedia({audio: {
          echoCancellation:true, noiseSuppression:true, autoGainControl:true,
        }});
        if (s !== active) {
          stream.getTracks().forEach(track => track.stop());
          return;
        }
        s.stream = stream;
        const track = stream.getAudioTracks()[0];
        if (!track || track.readyState === 'ended') return fail('麥克風已中斷');
        track.onended = () => fail('麥克風已中斷');
        s.source = ctx.createMediaStreamSource(stream);
        // Analyze only. Never monitor the microphone through the speakers.
        s.source.connect(analyser);
      }
      if (s !== active) return;
      s.ready = true;
      onChange(s.kind, demo ? '共用試音 · 台灣華語合成' : file ? '音檔播放中' : '正在收音，請說話');
    } catch (error) {
      if (file) return fail('無法播放，請換一個音檔');
      const messages = {
        NotAllowedError: '未取得麥克風權限，可改用音檔',
        NotFoundError: '找不到麥克風，可改用音檔',
        NotReadableError: '麥克風忙碌或無法使用',
      };
      fail(messages[error.name] || '無法啟動麥克風，請重試');
    }
  }

  function sample(dt) {
    const s = active;
    if (!s?.ready) return null;
    s.analyser.getFloatTimeDomainData(s.wave);
    s.analyser.getFloatFrequencyData(s.bins);
    return s.sync.sample(s.wave, s.bins, dt);
  }
  return {start, stop, sample, get kind() { return active?.kind; }};
}
