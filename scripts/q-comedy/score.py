"""Two original Q comedy scores. Synthesis primitives adapted from well-night/score.py."""
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE = 48000
OUT = Path(__file__).resolve().parents[2] / 'output' / 'q-comedy'
PI = np.pi
rng = np.random.default_rng(1928)
mix = space = None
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

def begin(seconds, seed):
    global mix, space, rng
    mix = np.zeros((seconds*RATE, 2))
    space = np.zeros_like(mix)
    rng = np.random.default_rng(seed)


def save(name):
    t = time(.59)
    for c in range(2):
        ir = noise(t, 220, 7200) * exp(-10*t)*fade(t,.012,.14)
        ir = .62 * ir / np.linalg.norm(ir)
        for k, w in enumerate((.30,.25,.21,.14)):
            ir[round((.036+.019*k+.006*c)*RATE)] += w
        mix[:, c] += signal.fftconvolve(space[:, c]+.2*space[:,1-c], ir)[:len(mix)]
    s = signal.sosfilt(signal.butter(2,36,'highpass',fs=RATE,output='sos'),mix,axis=0)
    if name == 'bed':
        u=time(25)
        s *= np.interp(u,[0,17.38,17.75,20.15,20.63,25],[1,1,.22,.22,1,1])[:,None]
    s = .83*np.tanh(s*1.60)*fade(time(len(s)/RATE),.014,.085)[:,None]
    assert np.isfinite(s).all()
    OUT.mkdir(parents=True,exist_ok=True)
    wavfile.write(OUT/(name+'.wav'),RATE,np.rint(s*32767).astype('<i2'))
    print(name,len(s)/RATE,'peak',20*np.log10(abs(s).max()),'dBFS, RMS',10*np.log10((s*s).mean()))


def click(a,pan=0):
    hit(a,490,.28,pan,.09)
    hit(a+.036,238,.20,pan,.14)
    rush(a,.07,1700,6100,.22,pan)


def steps(a,count,dt,start,end):
    for i,p in enumerate(np.linspace(start,end,count)):
        hit(a+i*dt,121-19*(i%2),.16,p,.24)
        rush(a+i*dt+.025,.14,760,3550,.105,p)


def glitter(a,notes,dt=.085,vol=.055):
    for i,n in enumerate(notes):
        p=.5*sin(i*2)
        celeste(a+dt*i,n,vol,p,.69)
        if i%3==0:
            hit(a+dt*i,1937,.022,-p,.23)


def hum(a,dur,warm=False):
    t=time(dur)
    root=130.813 if warm else 146.832
    p=t*2*PI*root+.24*sin(11*t)
    x=sin(p)+.45*sin(2*p)+.12*sin(3*p)+.05*sin(7*p)
    x+=.04*noise(t,220,1100)
    add(a,x*fade(t,min(.49,.3*dur),.065)*(.77+.23*sin(7*t)),.078)


def sleep():
    begin(25,834)
    for p in (-.91,.91):
        add(0,noise(time(25),164,1370)*fade(time(25),.13,.44),.018,p,0)
    for a in (.04,2.7,3.68,6.2,8.47,9.23,11.94,15.28,19.03,20.41):
        for i in range(3):
            t=time(.072)
            add(a+.097*i,osc(3520+170*sin(54*t))*fade(t,.013,.024),.010,-.72)
    # A rocking six-eight phrase, treble doubled by a little glass bell.
    steps(.06,4,.39,.76,.31)
    for i,n in enumerate([76,79,81,84,83,79,76,0,74,72,0,69,71,76,74,0,69,67]):
        if not n:
            continue
        a=.06+i*.173
        pizz(a,n,.119,.06,.47)
        if i%3==0:
            celeste(a,n+12,.048,-.35)
    for i,n in enumerate((48,45,41,43,48,36)):
        a=.06+i*.519
        pizz(a,n,.162,-.23,.64)
        for m in ((55,60),(57,60),(57,60),(55,59),(55,60),(55,64))[i]:
            pizz(a+.21,m,.063,.2,.37)
    for a in [3.30,6.75,9.10]:
        click(a,.64)
    # A cold lamp winks into life.
    hum(4.49,2.25)
    swoop(4.44,.62,[247,291,542,798,855],.075,.06,.65)
    glitter(4.54,[62,69,74,78,81,86,90],.145,.084)
    glitter(5.75,[90,93,86,81,78],.104,.047)
    strings(4.63,2.13,[50,57,61,66],.031,-.16)
    hit(7.02,156,.34,0,.20)
    rush(7.01,.09,2300,6400,.27)
    # A rasping inhalation with a fluttering soft palate, then a whistled exhale.
    t=time(.80)
    r=2*PI*(15*t+4*t*t)
    breath=noise(t,79,1130)*(.16+.84*np.maximum(0,sin(r)))
    x=breath+.50*osc(88+11*sin(r)+51*t)*(.7+.3*sin(r))
    add(7.18,x*fade(t,.43,.09),.30,-.04)
    swoop(8.03,.77,[276,580,622,601,434,358],.084)
    rush(8.04,.65,500,2150,.13)
    pizz(8.12,40,.19,.25)
    pizz(8.47,52,.096,.24)
    hum(9.80,4.43)
    glitter(9.85,[62,69,74,78,81,86,90],.074,.083)
    laugh(10.41,181,3,.04,.81,.36,.175)
    steps(11.53,6,.39,.76,.17)
    for i,n in enumerate([42,44,47,49,51,54]):
        pizz(11.56+i*.39,n,.19,-.19,.53)
        pizz(11.73+i*.39,n+12,.057,.25,.39)
    swoop(13.90,.27,[270,360,665,934],.098)
    hit(14.20,892,.32,.08,.10)
    hit(14.22,147,.21,0,.19)
    hum(14.42,6.68,True)
    glitter(14.42,[60,64,67,71,74,76,79,83],.110,.087)
    strings(14.52,2.54,[48,55,60,64,67],.036,.30)
    for i,n in enumerate([72,67,76,72,79,76,84,79]):
        pizz(14.55+.24*i,n,.096,-.23,.58)
    voice(16.55,.52,[309,533,595,465],.40,.55,1.18,'oh')
    voice(16.70,.52,[362,483,533,387],.32,-.57,1.25,'oh')
    celeste(17.22,79,.1)
    strings(17.38,2.71,[48,55,67],.032,.37)
    pizz(20.47,48,.14)
    for a,n in zip([21.05,21.42,21.79,22.16],[84,79,76,72]):
        swoop(a,.16,[hz(n)*1.21,hz(n),hz(n)*.72],.13)
        hit(a,389,.13,0,.10)
        pizz(a,n-24,.13,.08,.30)
    celeste(22.63,91,.149)
    celeste(22.63,79,.117,-.18)
    glitter(22.69,[84,88,91],.11,.065)
    laugh(23.37,416,6,.56,1.08,.39,.18)
    laugh(23.63,356,5,-.54,1.15,.38,.20)
    laugh(23.81,223,3,.01,.89,.23,.182)
    for i,n in enumerate((60,67,72,79,84)):
        pizz(23.56+i*.197,n,.14,-.05)
    hit(24.51,149,.24)
    celeste(24.54,84,.11)
    save('bed')

def chip(a,n,dur,vol,pan=0,duty=.5):
    t=time(dur)
    ph=hz(n)*t
    # Band-limited pulse oscillator.
    v=sum(sin(2*PI*i*ph)*np.sin(PI*i*duty)/i
          for i in range(1,min(15,int(14000/hz(n)))))
    add(a,v*fade(t,.002,.026)*(.58+.42*exp(-20*t)),vol,pan,.09)


def game(start,count,dt=.15,level=1):
    for i in range(count):
        a=start+dt*i
        if i%2==0:
            hit(a,70 if i%4==0 else 167,.24*level,0,.26)
            if i%4:
                rush(a,.19,1000,7800,.26*level)
        rush(a+.025,.078,5900,11500,.14*level,.37)
        chord=(45,41,48,43)[(i//8)%4]
        chip(a,chord+(7 if i%2 else 0),dt,.14*level,-.28,.36)
        n=(76,0,76,79,81,0,84,83,81,77,0,76,72,77,81,0,
           79,76,72,0,79,84,0,88,86,83,79,0,74,79,83,86)[i%32]
        if n:
            chip(a,n,dt*.94,.138*level,.19,.25)
        if i%3:
            hit(a+.06,477,.08*level,(-1)**i*.68,.089)


def ring(a,f,vol,pan,dur):
    t=time(dur)
    y=sum(sin(2*PI*f*k*t)*exp(-t*k*5/dur)/k for k in (1,1.41,2.33,3.19))
    add(a,y*fade(t,.001),vol,pan,.55)


def rage():
    begin(30,671)
    game(.01,32)
    for a in (.18,1.58,3.57):
        swoop(a,.19,[235,540,1020],.081,-.56)
    for j,n in enumerate((76,81,84,88,93)):
        chip(4.55+j*.097,n,.15,.129,.26)
        chip(4.55+j*.097,n-12,.15,.115,-.26)
    # Sudden shift from the console to a distant heavy presence.
    rush(5.07,.15,80,3500,.25,-.45,True)
    hit(5.20,67,.57,.13,1.16)
    rush(5.23,.67,80,610,.44)
    ring(5.22,282,.108,.29,1.25)
    strings(5.27,1.43,[30,36,43,52],.07,.35)
    steps(5.79,2,.46,.72,.38)
    for i in range(36):
        a=6.61+i*.084
        p=(i%4)*.5-.75
        chip(a,92-i,.07,.087,p,.30)
        if i%9==0:
            hit(a,94,.33,p,.41)
            swoop(a,.51,[670,481,154,91],.114,p)
    strings(6.56,3.03,[35,42,53],.047,.4)
    # Energy builds in successively shorter pulses.
    t=time(2.07)
    y=osc(57+826*(t/2.07)**3)+.24*osc(113+1630*(t/2.07)**3)
    add(9.73,y*(t/2.07)**.66*fade(t),.158)
    rush(9.79,2.01,120,4300,.52,0,True)
    strings(9.72,2.08,[39,45,52,58],.056,.49)
    for i in range(28):
        a=9.76+2.01*(1-(1-i/28)**1.51)
        chip(a,59+i,.062,.095,np.cos(i)*.34,.37)
    hit(11.8,56,.61,.07,1.16)
    hit(11.83,132,.39,-.15,.63)
    rush(11.8,.84,180,7650,.72)
    ring(11.81,710,.166,.22,1.13)
    for i in range(3):
        a=12.44+.067*i
        t=time(.49)
        pan=(-1)**i*slide(t,[-.52,.68])
        rush(a,.49,360,5100,.37,pan,True)
        swoop(a,.46,[280,632,738,1290],.082,pan)
    # A three-part chores montage. Faders move the foley across the room.
    for j in range(3):
        start=[13,15.4,17.9][j]
        dt=[.15,.15625,.153][j]
        for i,n in enumerate((69,73,76,81,80,76,73,0,71,74,78,83,81,76,73,0)):
            a=start+dt*i
            if n:
                pizz(a,n+[0,3,5][j],.128,-.17,.37)
            if i%4==0:
                hit(a,85,.195,0,.22)
                pizz(a,[45,48,50][j]+int(i>=8)*2,.21,-.25,.46)
            elif i%2==0:
                hit(a,499,.135,.35,.119)
                pizz(a,[64,67,69][j],.114,.23,.26)
            rush(a,.081,4600,7700,.116,.20)
    for i in range(6):
        a=13+i*.388
        t=time(.35)
        env=sin(PI*t/.35)**1.8*(.9+.1*sin(103*t))
        pan=slide(t,[-.74,.39])*(-1)**i
        add(a,(noise(t,540,7600)+.65*noise(t,340,1300))*env,.32,pan)
        hit(a+.29,182,.094,.24,.112)
    t=time(2.45)
    add(15.4,noise(t,1800,8550)*fade(t,.08,.16),.204,-.28)
    for j in range(4):
        a=15.45+j*.60
        splash(a,.24)
        ring(a+.29,840+j*102,.104,.03,.37)
        ring(a+.34,1245+j*115,.071,-.41,.29)
    for i in range(7):
        a=17.94+i*.333
        t=time(.23)
        f=slide(t,[789,1533,1032] if i%2==0 else [1224,628,876])
        add(a,(osc(f+34*sin(171*t))+.23*osc(2*f)+.66*noise(t,950,4600))*
            sin(PI*t/.23)**1.79,.098,-.36)
        rush(a,.21,1160,6400,.183,-.28)
    game(20.35,13,level=.68)
    laugh(20.73,193,5,.32,.81,.46,.20)
    # Draw the blade and let three inharmonic partials hang in the sudden silence.
    rush(22.45,.32,2850,9900,.58)
    for f,v in ((1180,.142),(1824,.073),(2771,.051)):
        ring(22.53,f,v,-.27,1.28)
    swoop(22.45,.24,[590,1403,1632],.112,-.2)
    hit(22.58,54,.50,0,1.2)
    voice(23.64,.26,[183,385,298],.33,.28,.81,'oh')
    # Swivel: a quadratic run-up reaches one turn per 550 ms.
    t=time(5.90)
    phase=2*PI*np.where(t<1.60,t*t/3.20,t-.80)/.55
    proximity=(1+sin(phase))/2
    x=noise(t,199,2830)*(.12+proximity**4)
    x+=.16*osc(81+np.minimum(t,1.6)*51+13*sin(phase))
    add(24.10,x*fade(t,.46,.14),.239,.59*np.cos(phase))
    for i in range(8):
        a=25.7+.55*i
        if i<7:
            swoop(a,.466,[374,606,889,444,250],.080,-.29)
        if i<4:
            voice(a+.106,.371,[193,278,329,243,188],.42,.29,.83,'oh')
    swoop(24.1,1.54,[121,160,227,324,583],.126)
    for j in range(21):
        a=24.11+j*.275
        hit(a,117 if j%2==0 else 362,.169,.04,.21)
        pizz(a,[45,52,47,52][j%4],.172,-.23,.431)
        pizz(a+.10,[69,73,76,78,81,78,76,73][j%8],.096,.28,.32)
    laugh(28.03,416,6,-.41,1.06,.41,.188)
    laugh(28.30,239,5,.52,.87,.36,.208)
    hit(29.69,82,.38)
    celeste(29.73,88,.11)
    save('rage')


if __name__=='__main__':
    sleep()
    rage()
