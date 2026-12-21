"""小咪的貓步 / Pawstep. Original eight-bar instrumental, 120 BPM.
Run python -B pawstep.py to rebuild Dance.wav. Requires numpy and scipy.
The optional --stems argument prints separate, pre-master stereo stems to disk.
"""
import argparse
import json
from pathlib import Path
import wave

import numpy as np
from numpy import sin, exp, pi, tanh
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
STEP = .125  # one sixteenth
N = 128 * int(STEP*SR)
rng = np.random.default_rng(2588)
root = Path(__file__).resolve().parent
tracks = {name:np.zeros((N,2)) for name in ('kick','percussion','bass','rhodes','guitar','lead','sparkle')}
tau = pi * 2

def clock(length):
    return np.arange(round(length * SR))/SR

def edge(t,a=.004,r=.025):
    return np.sin(.5*pi*np.clip(t/a,0.,1.))**2 * np.sin(.5*pi*np.clip((t[-1]-t)/r,0.,1.))**2

def filt(x,hz,kind='lowpass',order=2):
    return sosfilt(butter(order,hz,fs=SR,btype=kind,output='sos'),x,axis=0)

def noise(t,lo,hi):
    x=filt(rng.standard_normal(len(t)),[lo,hi],'bandpass')
    return x/np.std(x)

def put(track,k,x,a,pan=0,offset=0):
    # A restrained swing on odd sixteenths, while the quarter notes stay on the frame.
    pos = round((k*STEP + (.009 if k%2 == 1 else 0.) + offset)*SR)
    assert 0<=pos<N
    x=x[:N-pos]
    theta=(1+pan)*.25*pi
    tracks[track][pos:pos+len(x)] += (x*a)[:,None]*[np.cos(theta),np.sin(theta)]

def hz(n):
    return 440*2**((n-69)/12)

def kick(k,a=1.):
    t=clock(.41)
    x=sin(tau*(52*t+1.89*(1-exp(-47*t))+.48*(1-exp(-260*t))))
    hit=.12*noise(t,780,6100)*exp(-410*t)
    put('kick',k,(tanh(1.5*x)*exp(-11.8*t)+hit)*edge(t,.00036),a*.95)

def snare(k,a=1.):
    t=clock(.32)
    body=(.72*sin(tau*(184*t+.78*(1-exp(-84*t))))+.32*sin(tau*337*t))*exp(-28*t)
    wire=.37*noise(t,1200,9200)*exp(-17*t)
    put('percussion',k,(body+wire)*edge(t,.0008),a*.48,offset=.007)
    for j in range(2):
        clap=noise(t,730,3000)
        env=sum(exp(-r*np.maximum(t-d,0))*(t>=d) for d,r in [(0,280),(.009,260),(.018,180),(.025,22)])
        put('percussion',k,clap*env*edge(t,.0008),a*.126,(-.56,.6)[j],-.003+j*.004)

def hat(k,a,open_hat=False):
    t=clock(.26 if open_hat else .107)
    x=noise(t,6600,13400)+.25*noise(t,3800,7900)
    y=sin(tau*5900*t)*sin(tau*2420*t)*sin(tau*1188*t)
    put('percussion',k,(x+.7*y)*exp(-t*(12 if open_hat else 49))*edge(t,.001),a*.097,.34)

def shaker(k,a):
    t=clock(.074)
    put('percussion',k,noise(t,5460,11600)*edge(t,.021,.053),a*.047,-.52,offset=-.016)

def tom(k,n,a,pan):
    t=clock(.28)
    x=.95*sin(tau*(hz(n)*t+.92*(1-exp(-54*t))))+.16*noise(t,250,7200)*exp(-130*t)
    put('percussion',k,x*exp(-14*t)*edge(t,.0005),a*.4,pan)

def cymbal(k,amp):
    t=clock(1.38)
    for p in [-.56,.53]:
        s=noise(t,4800,14500)+.27*noise(t,1700,8900)
        put('percussion',k,s*edge(t,.002)*exp(-4.3*t),amp*.083,p)

def lift(k,beats):
    t=clock(beats*.5)
    rise=t/t[-1]
    for p in [-.69,.71]:
        x=noise(t,1680,7400)*(.5+.5*sin(tau*4*t))
        put('sparkle',k,x*edge(t,.024,.042)*rise**2,.091,p)

def bass(k,n,d,amp=1.,slide=0):
    t=clock(d*STEP+.023)
    f=hz(n)
    phase=tau*f*(t+.00062*(1-exp(-102*t)) + .037*(2**(slide/12)-1)*(1-exp(-t/.037)))
    pluck=exp(-19*t)
    x=sin(phase + (.08+.48*pluck)*sin(2*phase))+.26*sin(2*phase)+.19*pluck*sin(4*phase)
    x+=.052*noise(t,650,3600)*exp(-100*t)
    put('bass',k,tanh(x*1.38)*(.6+.4*exp(-8*t))*edge(t,.002,.024),amp*.533)

def keys(k,notes,d,amp=1.):
    t=clock(d*STEP+.21)
    for j,n in enumerate(notes):
        phase=tau*hz(n)*t
        vel=.82+.16*rng.random()
        mod=(.18+.7*exp(-7*t))*sin(2.005*phase)
        x=sin(phase+mod)+.28*sin(phase*.997+.3)+.16*sin(phase*4.01)*exp(-7*t)
        x+=.048*sin(phase*9.02)*exp(-19*t)
        y=x*(.16+.84*exp(-2.6*t)) * edge(t,.004,.206)
        put('rhodes',k,y,amp*.118*vel,.27+.13*sin(j*2.4),offset=.004*j+.002)

def guitar(k,notes,d=.61,amp=1.):
    t=clock(d*STEP+.027)
    for i,n in enumerate(reversed(notes)):
        p=tau*hz(n)*t
        x=sum(sin(j*p*(1+.00007*j*j))*.84**j*sin(1.1*j)*exp(-j*t*3.7) for j in range(1,10))
        pick=noise(t,430,5900)*exp(-111*t)
        put('guitar',k,edge(t,.001,.026)*(.17*pick+x)*exp(-10*t),amp*.16,-.64+.07*i,offset=.005*i)

def hook(k,n,d,amp=1.,bend=0.,p=0):
    # A short breathy reed layered with the rounded edge of a synth bell.
    t=clock(d*STEP+.071)
    f=hz(n)
    vib=.0044*sin(tau*5.7*t)*np.clip((t-.085)/.16,0,1)
    det=.006*exp(-123*t)+(2**(bend/12)-1)*exp(-42*t)
    phase=tau*f*np.cumsum(1.+vib+det)/SR
    chime=exp(-10*t)
    x=sin(phase+.32*chime*sin(phase*3.009))+.18*sin(phase*2)+.105*sin(3*phase)
    x+=.27*sin(phase*.996+.4)+.22*sin(phase*1.005-.47)
    x+=.08*chime*sin(phase*4.004)+.06*noise(t,900,5800)*exp(-145*t)
    env=(.39+.56*exp(-5*t))*edge(t,.006,.067)
    put('lead',k,x*env,amp*.28,p)

def ping(k,n,a=1.,p=0):
    t=clock(.71)
    phase=tau*hz(n)*t
    hit=sin(phase+.8*exp(-15*t)*sin(phase*2))+.23*sin(phase*2.014)*exp(-9*t)
    put('sparkle',k,hit*exp(-7*t)*edge(t,.003,.064),.192*a,p)

def purr(k,n,p):
    t=clock(.245)
    v=t/t[-1]
    shape=np.interp(v,[0,.19,.45,.82,1],[-3,1,.67,-2,-3])
    phase=tau*np.cumsum(hz(n+shape))/SR
    y=sin(phase)+.32*sin(phase*2)+.11*sin(phase*3)
    put('sparkle',k,y*edge(t,.02,.16),.21,p)

# Gmaj9 / A13 / F#m7 / Bm9 / Gmaj9 / A13 / Em9 A13 / D6/9
voicings = [
    (31,[54,57,59,62],[59,62,69,74]),
    (33,[55,59,61,66],[61,66,67,71]),
    (30,[52,57,61,64],[61,64,69,73]),
    (35,[54,57,61,62],[62,66,69,73]),
    (31,[54,57,59,62],[59,62,69,74]),
    (33,[55,59,61,66],[61,66,67,71]),
    (28,[54,55,59,62],[59,62,67,71]),
    (38,[54,57,59,64,69],[62,66,71,76]),
]
def arrange():
    for bar,(root_note,ep,strings) in enumerate(voicings):
        i=16*bar
        if bar==7:
            kick(i,1.04)
            snare(i,.74)
            cymbal(i,.77)
            bass(i,root_note,8,.95,2)
            keys(i,ep,12,1.15)
            guitar(i,strings,2.7,1.3)
            break
        for h in range(16):
            if bar==6 and h>=12:break
            if h%2==0:
                op=h==6 and bar in (0,2,5) or h==14 and bar in (1,4)
                hat(i+h,[(.48,.7,.37,.88)[h//2%4],.65][int(op)],op)
            if h%2==1 and not(bar in (1,3) and h>=13):
                shaker(i+h,(.55,.79,.43,.86)[h//2%4])
        for h in [0,4,8,12]:
            if bar==6 and h==12:continue
            kick(i+h,1 if h%8==0 else .85)
            if h%8==4:snare(i+h)
        if bar in (0,4): kick(i+11,.56)
        if bar in (2,5): snare(i+10,.24)
        if bar in (3,6): tom(i+12,50,.8,-.36)
        if bar==1:
            snare(i+14,.48)
            snare(i+15,.7)
        if bar==3:
            tom(i+14,48,.8,.05)
            tom(i+15,43,1.,.38)
        if bar==6:
            tom(i+13,45,.75,.08)
            tom(i+14,40,1.05,.43)
        # Root, fifth, and octave pops, with a pickup into each new chord.
        r=root_note
        top=voicings[bar+1][0]
        bass(i,r,2.5,1.,2 if bar in (0,4) else 0)
        bass(i+3,r+12,.68,.7)
        bass(i+5,r+7,.83,.59)
        bass(i+6,r+12,1.21,.71)
        if bar==6:
            bass(i+8,33,1.71,.98,-2)
            bass(i+10,45,1,.74)
        elif bar%2:
            bass(i+8,r,1.6)
            bass(i+10,r+12,1.48,.73)
            bass(i+13,r+7,.78,.62)
            bass(i+14,top+1,1.45,.82)
        else:
            bass(i+8,r,2.38)
            bass(i+11,r+7,1.31,.74)
            bass(i+14,top-1,1.51,.84,1)
        keys(i,ep,2.55)
        keys(i+3,ep,1,.62)
        keys(i+6,ep,1.15,.77)
        guitar(i+2,strings,.8)
        guitar(i+5,strings,.43,.48)
        if bar==6:
            _,ep,strings=voicings[1]
            keys(i+8,ep,3.1)
            guitar(i+10,strings,1.,1.)
        else:
            keys(i+8,ep,2.42,.77)
            keys(i+11,ep,1.27,.9)
            guitar(i+10,strings,.91)
            guitar(i+13,strings,.39,.47)
            if bar%2==0:
                guitar(i+14,strings,1.13,.97)
    # Each tuple describes sixteenth offset, MIDI note, length, velocity, bend.
    notes=[
        [(0,74,2.2,1,-2),(3,73,.81,.85),(4,71,1.45),(6,69,2.21),(9,66,.8,.86),(10,69,1.23),(12,71,2.9,1,-1)],
        [(0,73,2.2,1,-2),(3,74,.76,.86),(4,76,1.45),(6,78,2.48),(9,76,2.42,.94,-2),(13,73,.8,.91),(14,69,1.32)],
        [(0,73,1.18,1,-2),(2,76,1.24),(6,73,1.73),(8,69,1.25),(10,66,1.45)],
        [(0,71,1.18,1,-2),(2,74,1.24),(6,73,1.62),(8,71,1.25),(10,69,1.4),(12,66,2.84,.9,-2)],
        [(0,74,2.14,1,-3),(3,73,.81,.8),(4,71,1.54),(6,69,2.2),(9,71,.73),(10,74,1.4),(12,76,2.7,1,-2)],
        [(0,78,3.05,1,-2),(4,76,1.25),(6,73,1.69),(8,76,1.42),(10,78,1.44),(12,81,2.86,.95,-3)],
        [(0,79,1.5),(2,78,1.55),(4,76,1.55),(6,74,1.56),(8,73,2.35,.97,-2),(11,69,1.11),(13,73,1.49)],
        [(0,74,5.83,1.06,-3)]
    ]
    for bar,seq in enumerate(notes):
        for k,*n in seq:hook(16*bar+k,*n)
    for b in [0,16,64]:
        ping(b+2,81,.47,-.4)
        ping(b+6,85 if b==16 else 83,.4,.45)
    purr(36,73,-.36)
    purr(44,76,.39)
    purr(52,78,-.36)
    ping(54,78,.5,.29)
    ping(58,73,.51,.46)
    lift(56,2)
    cymbal(0,.4)
    cymbal(64,.8)
    for i,n in enumerate([71,74,78,81,83,81,78,74,73,76,78,81,85,81,78,76]):
        ping(64+2*i,n,.31+.1*(i%2),.76*np.cos(i*pi/4))
    lift(88,2)
    cymbal(96,.54)
    for i,n in enumerate([74,78,81,86,90]):
        ping(112+.86*i,n,1-.081*i,(i-2)*.31)

def master():
    # Keep the bass transparent under kick attacks without pumping the melody.
    side=np.ones(N)
    for k in range(0,113,4):
        if k==108: continue
        z=clock(.22)
        j=int(k*STEP*SR)
        side[j:j+len(z)]-=.51*exp(-z*12)*edge(z,.002)
    tracks['bass']*=side[:,None]
    tracks['rhodes']*=.64+.36*side[:,None]
    for name,lo,hi in [('guitar',430,6900),('lead',160,6900),('rhodes',167,6300),('sparkle',370,9400)]:
        tracks[name]=filt(tracks[name],[lo,hi],'bandpass')
    # A subtle run of stereo echoes at the dotted eighth and dotted quarter.
    for name in ('sparkle','lead','guitar'):
        dry=tracks[name]
        echo=filt(dry,[480,4600],'bandpass')
        for d,a,pan in [(.375,.16,[1,.4]),(.75,.11,[.35,1]),(1.125,.05,[1,.34])]:
            j=round(d*SR)
            dry[j:]+=echo[:-j,::-1]*a*pan
    mix=sum(tracks.values())
    # Early room reflections on clap, keys and lead. Diffuse tail above 300 Hz.
    send=(tracks['percussion']*.47+tracks['guitar']*.56+tracks['lead']
          +tracks['sparkle']*.83+tracks['rhodes']*.69)
    t=clock(1.45)
    for j in range(2):
        ir=noise(t,310,6700)*exp(-5.6*t)*edge(t,.045,.13)*(t>.018)
        ir/=np.linalg.norm(ir)
        mix[:,j]+=fftconvolve(send[:,j],ir)[:N]*.143
    mix=filt(mix,32,'highpass')
    mix=.845*tanh(1.04*mix)
    mix*=edge(clock(16),.001,.29)[:,None]
    assert np.all(np.isfinite(mix))
    return mix

def write(path,mix):
    pcm=np.rint(np.clip(mix,-1,1)*32767).astype('<i2')
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,SR,N,'NONE','PCM'))
        f.writeframes(pcm.tobytes())
    with wave.open(str(path),'rb') as f:
        assert f.getparams()[:4]==(2,2,SR,N)
        assert f.readframes(N)==pcm.tobytes()

if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--stems',action='store_true')
    args=args.parse_args()
    arrange()
    out=master()
    write(root/'Dance.wav',out)
    if args.stems:
        for name,track in tracks.items():
            write(root/(name+'.wav'),track*.65)
    print('Samples x channels',out.shape,'peak (dBFS)',20*np.log10(np.max(abs(out))))
    print('RMS dB by bar',np.round(10*np.log10(np.mean(out.reshape(8,-1,2)**2,axis=(1,2))),2))
    print('Stereo correlation',np.corrcoef(out.T)[0,1])
