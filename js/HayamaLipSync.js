// Estimate a blend of VRM mouth shapes from one live analysis window.
// No phoneme transcript or stored audio is needed.
const clamp = x => Math.max(0, Math.min(1,x));
function ramp(x, low, high) {
  const t = clamp((x-low)/(high-low));
  return t*t*(3-2*t);
}

export function createLipSync(sampleRate, fftSize) {
  const hz = sampleRate/fftSize;
  const start = Math.ceil(175/hz), end = Math.min(fftSize/2, Math.ceil(3400/hz));
  // A second, gently tilted spectrum keeps the roll-off of room noise
  // from masquerading as a strong low resonance.
  const tilt = Float32Array.from({length:end},(_,i)=>13*Math.log10(Math.max(i*hz,1)/1000));
  let mouth, level;
  function reset() {
    mouth = {aa:0, ih:0, ou:0, ee:0, oh:0};
    level = 0;
  }
  reset();

  function sample(waveform, spectrum, dt) {
    let sum = 0, energy = 0;
    for (const v of waveform) {
      sum += v;
      energy += v*v;
    }
    // Subtract the DC component before applying the input gate.
    const power = energy/fftSize - (sum/fftSize)**2;
    const db = 10*Math.log10(Math.max(1e-12,power));
    let volume = 0, wide = 0, mid = 0, front = 0;
    if (db > -53) {
      let peak = -130, peakIndex = 0, total = 0, bass = -130;
      let tiltedPeak = -130, tiltedTotal = 0;
      let low = -130, high = -130, back = -130, forward = -130;
      for (let i=1; i<start; i++) if (spectrum[i]>bass) bass = spectrum[i];
      for (let i=start; i<end; i++) {
        const f = i*hz;
        const d = Number.isFinite(spectrum[i]) ? Math.max(-130,spectrum[i]) : -130;
        total += d;
        tiltedTotal += d+tilt[i];
        tiltedPeak = Math.max(tiltedPeak,d+tilt[i]);
        if (d>peak) { peak = d; peakIndex = i; }
        if (f<610) low = Math.max(low,d);
        else if (f<1030) high = Math.max(high,d);
        if (f>=665 && f<1570) back = Math.max(back,d);
        if (f>=1570 && f<2900) forward = Math.max(forward,d);
      }
      // Hiss has little spectral contrast. A lone whistle or electrical hum
      // lacks a second peak outside the main lobe of the analysis window.
      let second = -130, weight = 0, moment = 0;
      const open = ramp(high-low,-2,5);
      for (let i=start; i<end; i++) {
        const f = i*hz, d = spectrum[i];
        if (!Number.isFinite(d)) continue;
        if (Math.abs(i-peakIndex)>3) second = Math.max(second,d);
        if (f>=1030) continue;
        // The first resonance controls jaw opening. Reduce contamination
        // from the second resonance of rounded vowels around 800 Hz.
        const w = 10**((d-peak)/9)*f*(f<610 ? 1 : open);
        weight += w;
        moment += f*w;
      }
      const f1 = moment/Math.max(1e-12,weight);
      wide = ramp(f1,570,770);
      mid = ramp(f1,330,495);
      front = ramp(forward-back,-8,6) * ramp(forward-peak,-36,-23);
      const contrast = Math.min(peak-total/(end-start), tiltedPeak-tiltedTotal/(end-start));
      const voiced = ramp(contrast,13,19) * ramp(second-peak,-34,-19);
      const inBand = ramp(peak-db,-40,-30) * ramp(peak-bass,-15,-8) * ramp(Math.max(low,high)-peak,-17,-6);
      volume = ramp(db,-53,-19) * voiced * inBand;
    }

    // Crossfade with the same coefficient on every channel. That preserves
    // the sum of weights even while switching vowels at varying frame rates.
    const blend = 1-Math.exp(-clamp(Number.isFinite(dt) ? dt : 0)/(volume>level ? .021 : .033));
    const narrow = (1-wide)*(1-mid), medium = (1-wide)*mid;
    const shape = {aa:wide, ih:narrow*front, ou:narrow*(1-front), ee:medium*front, oh:medium*(1-front)};
    level += (volume-level)*blend;
    if (level<.006) reset();
    else {
      for (const key in shape) shape[key] = mouth[key] + (volume*shape[key]-mouth[key])*blend;
      mouth = shape;
    }
    return {mouth,level};
  }
  return {sample,reset};
}
