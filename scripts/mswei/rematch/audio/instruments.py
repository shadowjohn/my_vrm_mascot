"""All instruments are synthesized here. Coordinates are in seconds or MIDI notes."""
from functools import lru_cache
import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d

RATE = 48000
LENGTH = RATE * 60
TAU = 2 * np.pi
rng = np.random.default_rng(12093)
sin, exp = np.sin, np.exp


def blank():
    return np.zeros((LENGTH, 2), np.float32)


def times(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def smooth(t):
    return (1 - np.cos(np.pi * np.clip(t, 0, 1))) * .5


def pitch(n):
    return 440 * 2 ** ((n - 69) / 12)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], fs=RATE, btype='bandpass', output='sos'), x, axis=0)


def noise(t, lo, hi, order=2):
    y = bp(rng.normal(size=len(t)), lo, hi, order)
    return y / max(np.std(y), .00001)


def env(t, rise=.002, fall=.037):
    return smooth(t / rise) * smooth((t[-1] - t) / fall)


def hit_phase(t, lo, hi, k):
    return TAU * (lo * t + (hi - lo) * (1 - exp(-k * t)) / k)


def put(bus, ts, x, vol=1., pan=0.):
    start = round(ts * RATE)
    a, b = max(0, -start), min(len(x), len(bus) - start)
    if b <= a:
        return
    if x.ndim == 1:
        p = np.asarray(pan)
        if p.ndim:
            p = p[a:b]
        angle = (.5 + .5 * np.clip(p, -1., 1.)) * np.pi / 2
        gains = np.stack([np.cos(angle), sin(angle)], axis=-1)
        x = x[a:b, None] * gains
    else:
        x = x[a:b]
    bus[start+a:start+b] += vol * x


def room(bus, amount, size=.46, early=.016):
    """A short, decorrelated rooftop reflection and diffuse late field."""
    t = times(size)
    for ch in (0, 1):
        ir = noise(t, 170, 6600) * exp(-5 * t / size) * smooth((t - early) / .010)
        ir *= .72 / np.linalg.norm(ir)
        for j, v in enumerate([.51, .34, -.19, .30]):
            delay = early + .0055 * ch + .012 * j + .001 * j ** 2
            ir[round(RATE * delay)] += v
        wet = signal.oaconvolve(.76 * bus[:, ch] + .24 * bus[:, 1-ch],
                                 ir.astype('f'), mode='full')[:LENGTH]
        bus[:, ch] += amount * wet


def delay(bus, amount, secs=.375):
    dry = bp(bus, 480, 5100).astype('f')
    for k in range(1, 4):
        k0 = round(RATE * secs * k)
        bus[k0:] += dry[:-k0, ::-1 if k % 2 else 1] * amount * .39 ** (k - 1)


def duck(sidechain, look=.011, decay=.066):
    # Peak follower with lookahead and exponential release.
    peak = np.max(np.abs(sidechain), axis=-1)
    n = max(1, round(look * RATE))
    peak = maximum_filter1d(peak, 2 * n + 1)
    shape = exp(-np.arange(int(5 * decay * RATE)) / (decay * RATE))
    f = signal.oaconvolve(peak, (shape / shape.sum()).astype('f'), mode='full')[:LENGTH]
    f = np.maximum(peak, .92 * f)
    return signal.oaconvolve(f, np.ones(n, 'f')/n, mode='same')


@lru_cache(None)
def drum(name, seed=0):
    if name == 'bd':
        t = times(.41)
        x = sin(hit_phase(t, 50, 173, 56) + .83 * sin(101 * t) * exp(-20 * t))
        x = x * (exp(-9 * t) + .26 * exp(-24 * t))
        x += .22 * sin(hit_phase(t, 83, 970, 171)) * exp(-100 * t)
        x += .26 * noise(t, 1050, 4920) * exp(-159 * t)
        return np.tanh(1.54 * x) * env(t, .0005, .071)
    if name == 'sn':
        t = times(.38)
        x = .66 * sin(hit_phase(t, 174 + 3*seed, 328, 100)) * exp(-18*t)
        x += .26 * sin(hit_phase(t, 317, 511, 95)) * exp(-28*t)
        x += .56 * noise(t, 660, 10500) * exp(-17*t)
        x += .35 * noise(t, 3400, 9800) * exp(-42*t)
        x += .24 * noise(t, 850, 1700) * exp(-31*t)
        return np.tanh(1.65 * x) * env(t, .00032)
    if name in ['hh', 'oh', 'sh']:
        t = times({'hh': .15, 'oh': .52, 'sh': .12}[name])
        x = noise(t, 6300, 15500, 4)
        x += .26 * noise(t, 3200, 5500)
        for f in (3676, 5915, 8377, 9682, 11285):
            x += .22 * sin(f * TAU * t + 2 * sin(981 * t))
        k = {'hh': 57, 'oh': 9.7, 'sh': 37}[name]
        return .52 * x * (exp(-k*t)+.24*exp(-117*t)) * env(t, .013 if name=='sh' else .0007)
    if name == 'cr':
        t = times(1.9)
        x = .45 * noise(t, 2900, 14500) + .46 * noise(t, 6500, 16400)
        for n in range(14):
            f = rng.uniform(720, 8900)
            x += .04 * sin(TAU*f*t + 1.4*sin(TAU*t*rng.uniform(2, 24)))
        return x * (exp(-2.4*t) + .4 * exp(-17*t)) * env(t, .003, .26)
    if name == 'rim':
        t = times(.16)
        x = .55 * sin(hit_phase(t, 510, 850, 140)) + .47 * sin(t*TAU*1001)
        return (x+.32*noise(t, 1680, 7040)) * exp(-44*t) * env(t,.00048)
    if name == 'clap':
        t = times(.34)
        a = (np.mod(81*t,1) < .5) * (t < .035)
        return noise(t, 980, 6800) * (.75*a + .48*exp(-18*t)) * env(t,.001)
    t = times(.93)
    f = {'low': 68, 'mid': 100, 'high': 139}[name] + seed
    x = .65 * sin(hit_phase(t, f, f*1.85, 58)) * exp(-6*t)
    x += .49 * sin(hit_phase(t, f*1.48, f*3.12, 77)) * exp(-9*t)
    x += .31 * sin(hit_phase(t, f*1.95, f*3.03, 57)) * exp(-13*t)
    x += .33 * noise(t, 560, 3140) * exp(-56*t)
    return np.tanh(x*1.57)*env(t,.001)


@lru_cache(None)
def bass(note, dur, slide=0, slap=False):
    t = times(dur + .023)
    f = pitch(note)
    bend = 1 + (2**(slide/12)-1)*smooth((t-dur+.064)/.057)
    p = np.cumsum(bend)*(TAU*f/RATE) + .25*(1-exp(-80*t))
    x = sin(p) + .48 * sin(2.003*p) * exp(-4*t)
    x += .33 * sin(3.007*p) * exp(-8*t) + .09 * sin(4.021 * p) * exp(-14*t)
    for k in [5, 6, 9, 12, 15]:
        x += (.19 if slap else .085) * sin(p*k*.9997) * exp(-1.7*k*t)
    x += (.24 if slap else .08) * noise(t, 430, 2800) * exp(-71*t)
    return np.tanh(1.62*x*exp(-3.28*t))*env(t,.0016,.039)


@lru_cache(None)
def pluck(n, dur, bend=0, style='silk'):
    """Two unison strings, pick noise, stretched partials, vibrato and portamento."""
    t = times(dur + .055)
    f = pitch(n)
    bend_curve = (2**(bend/12)-1) * exp(-32*t)
    vibrato = .004 * sin(33*t) * smooth((t-.1)/.18)
    phase = np.cumsum(1+bend_curve+vibrato+.011*exp(-118*t)) * (f*TAU/RATE)
    x = np.zeros(len(t))
    for k in range(1,min(int(12300/f),22)):
        # Shorter high partials and two differently tuned courses.
        b = .00019 if style=='silk' else .000046
        p = phase * (k * np.sqrt(1+b*k*k))
        wt = .83 * sin(k*(.69 if style=='silk' else .41)) * k**(-.93)
        decay = 2.55 + k * (.82 if style=='silk' else 1.3)
        x += wt * (sin(p) + .55 * sin(p*1.0036 + k*.17)) * exp(-decay*t)
    x += .089 * noise(t, 2400, 9200) * exp(-150*t)
    x += .16 * bp(x, 940, 1650)
    x += .096 * sin(phase * .5) * exp(-9*t)
    return np.tanh(1.54*x)*env(t,.001,.078)


@lru_cache(None)
def flute(n, dur, slide=-.8):
    t = times(dur+.045)
    f = pitch(n)
    vibrato = .0065*sin(35*t)*smooth((t-.043)/.16)
    inflect = .058 * slide * exp(-35*t) + vibrato - .019*smooth((t-dur+.029)/.065)
    p = f*TAU/RATE*np.cumsum(1+inflect)
    pressure = .86 + .11 * sin(19*t) * smooth(t/.11)
    breath = noise(t, 460, 5100) * (.047 + .17*exp(-45*t))
    x = sin(p) + .27*sin(2.004*p-.29) + .19*sin(3*p) + .09*sin(4*p)
    return (x*pressure+breath)*env(t,.019,.067)


@lru_cache(None)
def brass(n, dur, scoop):
    t = times(dur+.042)
    f = pitch(n)
    x=np.zeros_like(t)
    vol=env(t,.019,.062)
    for detune, shift in ((1,0),(.996,.18),(1.006,-.36)):
        p = f*TAU*detune*(t-.0014*scoop*(1-exp(-47*t))+ .000073*sin(32*t+shift)) + shift
        for k in range(1,min(14,int(10900/f))):
            amp = np.exp(-.28*k) * (.71 + .36*np.exp(-((f*k-1220)/610)**2))
            x += amp*sin(p*k)*(1+(.73-.03*k)*exp(-25*t))
    return np.tanh(.38*x)*vol*(.44+.56*exp(-5*t))


@lru_cache(None)
def keys(n,dur):
    t=times(dur+.13)
    p=TAU*t*pitch(n)
    x=sin(p+1.82*sin(p*3.006)*exp(-9*t))+.42*sin(.996*p)+.28*sin(2.007*p)*exp(-3*t)
    return .7*x*env(t,.007,.15)*exp(-2.4*t)


@lru_cache(None)
def gong(n):
    t=times(3.7)
    p=hit_phase(t,pitch(n),pitch(n)*1.09,9)
    x=np.zeros(len(t))
    for k,wt in ((1,.8),(1.507,.57),(2.003,.43),(2.75,.28),(3.41,.24),(4.84,.19),
                 (6.72,.18),(7.21,.11),(8.991,.10),(11.73,.091),(17.22,.05)):
        x += wt*sin(p*k+.2*sin(17*t*k))*exp(-(1.25+.31*k)*t)
    return env(t,.009,.42)*(x+.28*noise(t,1500,8600)*exp(-10*t))
