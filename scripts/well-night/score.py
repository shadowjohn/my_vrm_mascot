"""The midnight well. Rebuild the 32 s stereo cue with Python, NumPy and SciPy."""
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE = 48000
OUT = Path(__file__).resolve().parents[2] / 'output' / 'well-night' / 'score.wav'
PI = np.pi
rng = np.random.default_rng(1928)
mix = np.zeros((RATE * 32, 2))
space = np.zeros_like(mix)
sin, exp = np.sin, np.exp


def time(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def osc(freq):
    return sin(np.cumsum(freq) * (2 * PI / RATE))


def hz(key):
    return 440 * 2 ** ((key - 69) / 12)


def fade(t, rise=.004, fall=.025):
    return np.minimum(t / rise, 1) * np.minimum((t[-1] - t) / fall, 1)


def band(x, lo, hi):
    return signal.sosfilt(signal.butter(2, (lo, hi), 'bandpass', fs=RATE, output='sos'), x)


def norm(x):
    return x / (1e-10 + abs(x).max())


def noise(t, lo=80, hi=8200):
    return norm(band(rng.standard_normal(len(t)), lo, hi))


def add(start, x, vol, pan=0, room=.22):
    a = int(round(start * RATE))
    x = x[:len(mix)-a] * vol
    p = (pan + 1) * PI / 4 if np.isscalar(pan) else (pan[:len(x)] + 1) * PI / 4
    for c, gain in enumerate((np.cos(p), sin(p))):
        y = x * gain
        mix[a:a+len(y), c] += y
        space[a:a+len(y), c] += y * room


def slide(t, points):
    return np.interp(t/t[-1], np.linspace(0, 1, len(points)), points)


def pizz(start, note, vol=.17, pan=0, length=.6):
    t = time(length)
    f = hz(note)
    w = 2*PI*f*(t + .00025*(1-exp(-170*t)))
    x = sin(w) + .36*sin(2.003*w)*exp(-7*t) + .2*sin(3*w)*exp(-12*t)
    x += .17*sin(w*4.016)*exp(-16*t) + .17*noise(t, 720, 4200)*exp(-90*t)
    add(start, x*exp(-5*t/length)*fade(t), vol, pan)


def celeste(start, note, vol=.09, pan=.13, room=.45):
    t = time(1.15)
    p = 2*PI*t*hz(note)
    x = .76*sin(p)+.22*sin(p*1.003)+.52*sin(2.78*p)*exp(-5*t)+.18*sin(4.1*p)*exp(-12*t)
    add(start, x*fade(t, .002)*exp(-4*t), vol, pan, room)


def swoop(start, dur, pitch, vol=.14, pan=0, room=.22, env=(0, 1, .85, .45, 0)):
    t = time(dur)
    f = slide(t, pitch)
    x = osc(f)+.2*osc(f*2)+.11*osc(f*3.01)+.12*noise(t, 800, 3100)
    add(start, x*fade(t)*slide(t, env), vol, pan, room)


def rush(start, dur, low, high, vol, pan=0, swell=False):
    t = time(dur)
    env = (t/dur)**2 if swell else exp(-4*t/dur)
    add(start, noise(t, low, high)*env*fade(t, .004, .04), vol, pan)


def hit(start, f, vol, pan=0, dur=.34):
    t = time(dur)
    v = f*(1+1.15*exp(-t*58))
    x = (osc(v)+.5*osc(v*2.42)+.22*osc(v*3.1))*exp(-t*7/dur)
    x += .67*noise(t, 570, 5300)*exp(-t*36/dur)
    add(start, x*fade(t, .0009), vol, pan, .3)


def splash(start, vol):
    rush(start, .5, 1200, 4800, vol)
    for _ in range(18):
        f = rng.uniform(450, 1750)
        swoop(start+rng.uniform(0, .21), rng.uniform(.025, .088), [f*.72, f, 1.3*f], vol*.15,
              rng.uniform(-.35, .35), .8)


def strings(start, dur, notes, vol, pan):
    t = time(dur)
    for n, key in enumerate(notes):
        f = hz(key)*rng.uniform(.992, 1.008)
        f = f * (1+.008*sin(2*PI*t*(4.3+n*.3))+.003*sin(2*PI*t*1.76))
        w = 2*PI*np.cumsum(f)/RATE
        x = sum(sin(w*k)/k**1.3 for k in range(1, 9))
        env = fade(t, dur*.58, .17) * (.65+.3*sin(t*PI*11+n*.75))
        add(start, x*env, vol, pan*(-1)**n, .58)


def voice(start, dur, pitch, vol, pan, size=1., vowel='ah', breath=.12):
    """A breathy glottal pulse through four vocal-tract resonances."""
    t = time(dur)
    u = t/dur
    jitter = rng.normal(0, .012, max(5, round(dur*80)))
    f0 = slide(t, pitch)*(1+.026*sin(t*2*PI*6.4)+slide(t, jitter))
    ph = (np.cumsum(f0)/RATE) % 1
    pulse = np.where(ph < .37, .5-.5*np.cos(PI*ph/.37),
                     np.where(ph < .58, np.cos(PI*.5*(ph-.37)/.21), 0))
    buzz = np.diff(pulse, prepend=0)*RATE/f0*.18
    gate = np.clip((u-breath)/.14, 0, 1)*np.clip((1-u)/.4, 0, 1)
    air = noise(t, 420, 9600) * (.2+.8*exp(-((u-breath*.85)/.12)**2))
    src = buzz*gate + air
    formants = {
        'ah': (845, 1420, 2870, 3860),
        'eh': (690, 2080, 3010, 4130),
        'oh': (615, 1030, 2730, 3430),
    }[vowel]
    x = np.zeros(len(t))
    for pos, bw, amp in zip(formants, (160, 220, 310, 390), (1., .68, .29, .13)):
        fc = pos*size
        x += amp*signal.lfilter(*signal.iirpeak(fc, fc/bw, fs=RATE), src)
    env = fade(t, .016, min(dur*.32, .09))*(1-.28*u)
    add(start, norm((x+.017*air)*env), vol, pan, .27)


def laugh(start, pitch, count, pan, size, vol, step):
    # Not a loop. Accelerating voiced bursts share one exhalation and a falling pitch.
    rush(start-.14, .15, 800, 3200, .095, pan, True)
    for k in range(count):
        d = step*rng.uniform(.9, 1.1)*(1.18 if k == 0 else 1.)
        r = k/max(count-1, 1)
        f = pitch*(1.02-.25*r)*rng.uniform(.95, 1.04)
        voice(start, d*1.06, [f*.91, f*1.15, f*1.05, f*.83, f*.75],
              vol*(1-.41*r), pan, size*rng.uniform(.97, 1.03),
              'eh' if k == 0 and pitch > 450 else 'ah', .14)
        start += d


# 0.00 | After dark. Cricket replies and a small TV jingle in F.
for a in (0, 2.47, 4.77, 9.42, 16.85):
    for j in range(4):
        t = time(.063)
        add(a+j*.086, osc(3760+125*sin(t*64))*fade(t, .009, .023), .009, -.71)
for pan in (-.82,.82):
    add(0, noise(time(32), 90, 790)*fade(time(32), .18, .18), .026, pan, 0)
hit(.12, 394, .12)
rush(.18, .48, 1800, 8300, .21)
swoop(.17,.29,[820,1560,1470],.055)
for j,n in enumerate([41,48,43,48,41]):
    pizz(.4+j*.8, n,.19,-.23,.72)
    for a in ([57,60,65], [55,58,64], [58,62,65], [55,58,64], [57,60,65])[j]:
        pizz(.8+j*.8, a, .064,.28,.43)
for i, n in enumerate([69, 72, 74, 0, 72, 70, 67, 0, 69, 70, 74, 77, 76, 0, 72, 0, 77, 76]):
    if n:
        pizz(.4+.2*i,n,.13,.05,.53)
        if i%4==0:
            celeste(.4+.2*i,n+12,.049)
# 4.00 | Signal loss. The well is much more reverberant than the living room.
for a in [4, 4.13, 4.32, 10.42, 14.91, 22.39]:
    rush(a,.22,640,9600,.44)
    hit(a,79,.16)
for a,f,p in [(4.48,731,-.16), (5.1,598,.17), (6.43,864,.26), (7.03,565,-.13),
              (10.28,686,-.17),(11.54,868,.14),(13.3,712,-.26)]:
    for j in range(4):
        swoop(a+j*.24,.082,[f*.55,f,f*1.8], .15*.39**j, p*(-1)**j,.95,(0,1,.4,.12,0))
strings(4.22,3.8,[38,45,53,66],.071,-.39)
strings(5.5,2.5,[74,75,86],.034,.35)
splash(5.49,.19)
for a,n in [(5.64,74),(6.1,81),(6.87,75),(7.57,68)]:
    celeste(a,n,.082,room=.8)
for a,p in [(6.34,-.14),(6.8,.14),(10.86,-.37),(11.36,.37)]:
    hit(a,195,.19,p)
    hit(a+.077,245,.104,p)
rush(7.3,.69,200,2800,.34,.17,True)
# 8.00 | Reaction cut.
hit(8,73,.32)
for n in [54,66,71,77,78]:
    pizz(8,n,.118,0,.98)
voice(8.07,.37,[170,330,373,261,247],.41,-.36,.78,'oh')
voice(8.21,.39,[311,535,611,467,420],.33,.4,1.02,'eh')
for a in [8.84,9.51,10.14,11,11.72,12.42,13.02,13.57,14.04,14.45]:
    hit(a,63,.19)
    hit(a+.16,84,.117)
strings(9.9,5.17,[38,50,57,61],.057,.33)
strings(12.8,2.3,[65,68,73,74,86],.059,.35)
for i in range(4):
    swoop(11.8+i*.55,1.1,[165+i*56,262+i*61,700+i*99],.023,(-1)**i*.54,.7)
for p in [-.6,.6]:
    rush(13.65,1.33,105,3500,.44,p,True)
for j,n in enumerate([86,81,84,77,72]):
    celeste(14.88+j*.037,n,.106,(-1)**j*.33)
hit(15.19,61,.46,dur=.53)
rush(15.19,.59,110,1100,.42)
splash(15.23,.12)
# 15.50 | The rattling chair.
voice(15.52,.84,[155,261,330,366,340,317,292,221],.48,-.43,.81,'ah')
voice(15.63,.68,[330,553,621,602,591,459,370],.38,.4,1.02,'ah')
for j in range(19):
    a = 15.58+j*.11
    hit(a,rng.uniform(155,227),.119,-.42,.123)
    if not j%3:
        swoop(a,.126,[562,747,624],.048,-.46)
for a,n in [(16.51,41),(16.91,40),(17.31,39)]:
    pizz(a,n,.17)
# 18.00 | Braid magic. A sparkle travels across the screen.
for j,n in enumerate([62,65,69,72,74,77,81,84,86,89,93,96,93,89,86,84,86]):
    celeste(18+j*.107,n,.119 if n<85 else .074,.68-j*.074)
strings(17.95,2.1,[50,57,64,65],.045,-.34)
rush(19.46,.56,400,6000,.31,.16,True)
hit(20,92,.33)
voice(20.12,1.41,[164,217,285,356,402,317,272,470],.36,-.26,.82,'oh')
for j,p in enumerate([-.7,.7]):
    rush(20+j*.24,2.37-j*.24,65,980,.71,p,True)
    rush(20.7,1.69,980,5400,.28,p,True)
    swoop(20.07+j*.1,2.29,[110,176,294,380,288,540,880,1380],.086,p,.28)
swoop(22.44,.16,[268,448,820,1282],.32,0,.26,(0,1,.6,.2,0))
# 22.50 | Twelve spins. A little circus two-step quotes the TV jingle.
for j,(bass,chord) in enumerate([(41,[57,60,65]),(48,[57,60,65]),(43,[58,62,65]),
        (48,[55,58,64]),(41,[57,60,65]),(45,[57,60,65]),(46,[58,62,65]),(47,[56,62,65]),
        (48,[55,58,64]),(43,[55,58,64]),(41,[57,60,65]),(41,[57,60,65,69])]):
    a = 22.5+j*.8
    v = .82 if 3<j<11 else 1
    hit(a,85,.157*v)
    pizz(a,bass,.219*v,-.14,.86)
    for n in chord:
        pizz(a+.39,n,.078*v,.25,.41)
    rush(a+.4,.17,2200,7600,.105*v,.27)
    for k in range(2):
        rush(a+.2+k*.4,.067,4300,8900,.059,.45)
    t = time(.8)
    wave = sin(2*PI*t/.8)
    f = (356+61*(j%3))*2**(.74*wave)
    toon = (osc(f)+.24*osc(2*f))*(.6+.31*wave)*fade(t, .1, .1)
    add(a,toon,.105 if j<3 else .042,.84*wave)
    rush(a+.37,.19,150,2200,.174,-.25)
for i,n in enumerate([69,72,74,0,72,70,67,0,69,70,74,77,76,0,72,0,69,0,72,70,69,0,65,0,
                      70,74,77,0,76,74,71,0,67,70,72,0,74,76,70,72,69,0,65,0,77,0,77]):
    if n:
        a = 22.5+i*.2
        pizz(a,n,.116 if i<12 else .078,.1,.46)
        if i%4==0:
            celeste(a,n+12,.055,-.2)
voice(23.13,.58,[198,350,242,136],.32,.08,.79,'oh')
voice(24.15,.53,[157,302,389,252,151],.31,-.09,.8,'oh')
for a,n,count in [(25.2,418,6),(26.76,487,4),(27.94,412,7),(29.65,454,5),(31,441,4)]:
    laugh(a,n,count,.49,1.08,.39,.189)
for a,n,count in [(25.61,354,5),(26.99,370,6),(28.62,412,4),(29.75,376,7)]:
    laugh(a,n,count,-.49,.957,.44,.216)
celeste(31.72,89,.15)
hit(31.72,123,.21)

# Early reflections and a damped stereo tail. Light saturation protects transients.
t = time(1.09)
for c in range(2):
    ir = band(rng.normal(size=len(t)), 240, 4900)*exp(-6*t)*fade(t,.17,.3)
    ir = ir/np.linalg.norm(ir)*.84
    for j,level in [(21,.45),(39,.32),(91,.17)]:
        ir[(j+6*c)*48] += level
    mix[:,c] += signal.fftconvolve(space[:,c]+.19*space[:,1-c], ir)[:len(mix)]
mix = signal.sosfilt(signal.butter(2,41,'highpass',fs=RATE,output='sos'), mix,axis=0)
mix = .84*np.tanh(1.46*mix)*fade(time(32),.02,.103)[:,None]
assert np.isfinite(mix).all()
OUT.parent.mkdir(parents=True,exist_ok=True)
wavfile.write(OUT, RATE, np.rint(mix*32767).astype('<i2'))
print(OUT, 'peak dBFS', round(20*np.log10(abs(mix).max()), 1))
print('RMS dBFS per second', np.round(10*np.log10((mix.reshape(32,-1)**2).mean(1)),1))
