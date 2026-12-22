"""Original Q comedy soundtrack cues. Time is absolute on each episode's cut."""
import re
import subprocess

import numpy as np
from scipy.io import wavfile
import score as q
from score import (RATE, PI, add, band, begin, celeste, click, exp, fade, glitter, hit,
                   hz, laugh, noise, norm, osc, pizz, ring, rush, sin, slide, splash,
                   strings, swoop, time, voice)


def bounce(name, ducks=()):
    # Let the dialogue sit in front of the instrumental. No speech is in this print.
    for start, end in ducks:
        env = np.interp(time(len(q.mix)/RATE), [start-.19, start, end, end+.28], [1, .36, .36, 1])
        q.mix *= env[:, None]
        q.space *= env[:, None]
    q.save(name)
    dest = q.OUT / (name+'.wav')
    rate, samples = wavfile.read(dest)
    x = samples.astype(float)/32768
    assert rate == RATE and x.shape == ((40 if name == 'hotpot' else 30)*RATE, 2)

    def meter(buf):
        proc = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-f','s16le',
                               '-ac','2','-ar',str(RATE),'-i','pipe:0',
                               '-af','ebur128=peak=true','-f','null','-'],
                              check=True, input=buf.tobytes(), stderr=subprocess.PIPE)
        summary = proc.stderr.decode(errors='replace').split('Summary:')[-1]
        return [float(re.search(k+r':\s+([\d.-]+)', summary)[1]) for k in ('I','Peak')]

    # Fit the measured programme loudness while reserving headroom for speech and AAC.
    loud, peak = meter(samples)
    gain = 10**((-18-loud)/20)
    for _ in range(3):
        y = .65*np.tanh(gain*x/.65)
        samples = np.rint(y*32767).astype('<i2')
        loud, peak = meter(samples)
        if abs(loud+18) <= .25:
            break
        gain *= 10**((-18-loud)/20)
    assert peak <= -3 and abs(loud+18)<.7, (name, loud, peak)
    wavfile.write(dest, RATE, samples)
    print('Master', name, len(y)/RATE, 's', loud, 'LUFS', peak, 'dBTP', flush=True)


def lute(a, key, length=.65, gain=.12, pan=-.24, bend=0):
    t = time(length)
    f = hz(key)*(1+.017*exp(-65*t)+.004*sin(29*t))*2**(bend*np.minimum(1,t/.22)**2/12)
    x = sum(osc(f*n*(1+.0002*n*n))*exp(-(2+1.22*n)*t/length)*weight
            for n,weight in enumerate((0,1,.51,.21,.32,.18,.07,.04)) if n)
    add(a,(x+.31*noise(t,540,4200)*exp(-97*t))*fade(t,.001),gain,pan,.50)


def reed(a, keys, length, vol, pan):
    t = time(length)
    f = slide(t,[hz(n) for n in keys])*(1+.014*sin(t*31))
    x = osc(f)+.31*osc(2*f)+.13*osc(3*f)
    air = noise(t,1850,5000)
    add(a, (x+.22*air)*fade(t,.074,.14)*(.86+.14*sin(18*t)),vol,pan,.66)


def flutter(a, length, pan):
    t = time(length)
    for j in (2,5,8):
        x = noise(t,615*j,1480*j)
        env = (.10+.86*abs(sin(17*t*j))**10)*fade(t,.012,.055)
        add(a,x*env,.16,pan,.17)


def clang(a, pitch, pan, strength=1):
    rush(a-.167,.185,405,6700,.34*strength,-pan,True)
    hit(a, 430,.29*strength,pan,.073)
    hit(a+.017, 1020,.21*strength,pan,.052)
    ring(a,pitch,.133*strength,pan,.82)
    ring(a+.01,pitch*1.67,.065*strength,-pan,.43)
    rush(a,.22,3110,11900,.28*strength,pan)
    hit(a, 73,.28*strength,0,.53)


def fire(a, length):
    t = time(length)
    x = 1.6*noise(t,65,523)+noise(t,400,2500)
    x += .68*noise(t,2900,8800)
    env = (.69+.31*sin(t*33))*slide(t,[.3,1,.83,.65,.52,.34,0])
    add(a,x*env*fade(t,.016,.33),.48,.52*sin(t*7))
    for i in range(32):
        hit(a+.04*i,q.rng.uniform(320,1200),.105,q.rng.uniform(-.51,.51),.04)


def hotpot():
    begin(40,507)
    # Simmering broth, with a pitched wooden spoon as the count-in.
    add(0,noise(time(4),380,4900)*fade(time(4),.20,.35),.145,.17)
    for a in q.rng.uniform(.01,3.7,118):
        f=q.rng.uniform(165,936)
        swoop(a,.042,[f*.66,f,f*1.48],.033,q.rng.uniform(-.38,.38))
    for i,n in enumerate([62,66,69,74,76,74,69,66,64,67,71,76,74,71,69]):
        a=.04+i*.228
        pizz(a,n,.135,.14,.50)
        if i%4==0:
            hit(a,295,.18,.19,.11)
            pizz(a,38 if i<8 else 40,.18,-.23,.66)
        if i%4==3:
            celeste(a,n+12,.047,-.24)
    rush(3.31,.54,100,1330,.49,0,True)
    hit(3.8,57,.53,0,1.52)
    ring(3.8,139,.172,-.21,1.62)
    rush(3.83,1.05,135,7000,.34,.23)
    # Pentatonic challenge. Plucks and bamboo answers move between the opponents.
    for i,a in enumerate([4,6,8,10,12]):
        p=(-1)**i*.48
        hit(a,75,.36,0,.83)
        strings(a,1.56,[38,45,50+i],.038,p)
        lute(a+.07,50,.89,.18,p,-.62)
        lute(a+.57,57,.73,.16,p)
        if i<4:
            hit(a+.83,140,.21,-p,.3)
            hit(a+.953,109,.23,p,.44)
            lute(a+1.19,[62,67,65,69][i],1,.145,-p,1.7)
            reed(a+.36,[[69,69,70,69],[74,72,72,69],[67,65,65,62],[69,74,77,74]][i],1.03,.077,-p)
    ring(5.25,1670,.13,.11,.81)
    glitter(5.25,[86,93],.048,.051)
    rush(7.10,.28,1620,8900,.53,.52)
    swoop(7.12,.21,[435,1440,1740],.106,.5)
    ring(7.22,1216,.13,.43,1.13)
    hit(9.24,91,.39,-.35,.56)
    rush(8.97,.31,245,1080,.39,-.35,True)
    flutter(11.14,.48,.22)
    hit(11.35,310,.15,.16,.15)
    for i in range(10):
        hit(12.17+.055*i,100,.065+i*.017,(-1)**i*.37,.24)
    # Repeated wooden attacks leave space for the metal overtones at each collision.
    beats = [12.7,13.35,14.35,15.25,16.2,17.05,17.85,18.61,19.36,19.82]
    for k,(left,right) in enumerate(zip(beats,beats[1:])):
        p=(-1)**k*.48
        if k:
            clang(left,[0,1060,790,1228,956,1490,1210,870,1570][k],p)
        for i,n in enumerate([50,57,62,65]):
            a=left+(right-left)*i/4
            lute(a,n+[0,0,3,0,5,3,0,7,12][k],.45,.13,-p)
            hit(a,72 if i%2==0 else 181,.23,0,.33)
            rush(a,.082,3600,8000,.147,p)
            if k%3==1 and i==2:
                hit(a+.028,722,.21,p,.097)
        if k in (1,3,5,7):
            reed(left,[74,72,69,69],.67,.093,-p)
    clang(19.79,954,-.31,1.13)
    swoop(19.77,.71,[255,535,755,1200],.111,-.54)
    # Time dilation in the air. One long spiral narrows to a dry catch.
    t=time(4.13)
    add(19.83,noise(t,115,1620)*fade(t,.24,.11)*(.67+.31*sin(6*t)),.237,.69*sin(t*3.8))
    strings(19.86,4,[38,45,58,62,67],.07,.45)
    for i in range(11):
        a=20.08+3.81*(1-(1-i/11)**1.47)
        celeste(a,[74,77,81,84][i%4],.07,.6*sin(a*4),.82)
    rush(23.49,.58,160,3600,.48,-.32,True)
    hit(24.05,286,.41,0,.126)
    hit(24.071,1047,.22,0,.08)
    ring(24.07,680,.103,.12,.48)
    glitter(24.41,[62,66,69,74,78,81],.097,.093)
    for i,n in enumerate([69,71,74,78,76,74,71,69,66,67,69,76,74]):
        a=24.98+i*.25
        pizz(a,n,.15,-.11,.55)
        if i%4==0:
            pizz(a,38 if i!=8 else 45,.18,.22,.91)
        if i%4==2:
            ring(a,448,.053,.33,.29)
    splash(28.29,.26)
    ring(28.32,847,.105,.03,.58)
    for i,keys in enumerate(([50,54,57,62],[47,54,59,62],[43,50,55,59])):
        strings(28.76+i*1.19,1.48,keys,.056,.27)
        glitter(28.76+i*1.19,[n+12 for n in keys],.17,.078)
    reed(29,[78,78,76,74,74,71],2.58,.074,-.20)
    voice(30.26,.35,[186,220,228,165],.27,.15,.84,'eh')
    voice(31.64,.52,[163,177,160,146],.26,.15,.85,'oh')
    rush(32.56,.32,220,3800,.24,0,True)
    swoop(32.88,.31,[340,168,90,161],.24)
    hit(32.95,113,.31,0,.29)
    # Leave the recognition beat untouched.
    hit(34.72,59,.50,0,.97)
    fire(34.72,1.89)
    voice(34.8,.87,[137,248,468,554,404],.52,-.18,.9)
    t=time(4.47)
    phase=2*PI*(np.sqrt(1+t*t)-1)/.47
    add(35.5,(noise(t,190,3100)*(.61+.47*sin(phase))+.35*osc(141+38*sin(phase)))
        *fade(t,.38,.31),.21,.63*np.cos(phase))
    for i in range(17):
        a=35.55+.244*i
        hit(a,74 if i%2==0 else 327,.205,.09,.29)
        pizz(a,[38,45,47,45][i%4],.17,-.21,.39)
        lute(a+.10,[74,78,81,83,81,78,76,74][i%8],.27,.11,.27)
        if i in (2,4,6,8):
            voice(a,.341,[196,381,322,208],.39,.36,.87,'oh')
    laugh(37.62,393,8,-.51,1.14,.35,.181)
    laugh(37.97,470,6,.55,1.21,.32,.187)
    hit(39.59,71,.32,0,.49)
    celeste(39.63,86,.133)
    bounce('hotpot')


def swing(a, bars, dt, vol=1., shift=0):
    for j in range(bars):
        for i in range(4):
            key=[45,50,43,48][j%4]+shift
            beat=a+dt*(4*j+i)
            pizz(beat,key+[0,7,10,7][i],.168*vol,-.28,dt*1.81)
            rush(beat,.12,4430,11700,.091*vol,.27)
            if i%2:
                for n in (12,15 if j%4<2 else 16,22):
                    pizz(beat+.09,key+n,.065*vol,.24,.39)
                hit(beat,254,.136*vol,.25,.17)
                rush(beat,.16,1370,6600,.19*vol,.05)
            else:
                hit(beat,84,.163*vol,0,.38)
            if i!=2:
                n=key+[24,27 if j%4<2 else 28,31,34][i]
                pizz(beat,n,.118*vol,.07,.48)
                if i==3:
                    celeste(beat+.64*dt,n-3,.068*vol,.29)


def retouch():
    begin(30,841)
    swing(.08,3,.357)
    for i in range(3):
        a=2.22+.623*i
        q.chip(a,79 if i!=2 else 86,.095,.092,-.31)
    rush(4.37,.142,1150,5600,.23,0,True)
    click(4.5,-.34)
    rush(4.51,.157,170,7200,.41,-.32)
    hit(4.61,218,.219,-.32,.134)
    glitter(4.54,[76,83,86,88,91],.056,.071)
    swing(5.15,4,.391,.82,2)
    click(11.57,.15)
    for k,a in enumerate([12.4,14.5,16.8]):
        p=(-1)**k*.37
        rush(a-.35,.392,620,4700,.21,p,True)
        swoop(a-.113,.35,[316,510,886,1431],.102,p)
        hit(a,1210,.135,p,.15)
        glitter(a,[76+k*2+n for n in (0,4,7,12,16)],.067,.108)
        for j in range(3):
            pizz(a+.59+j*.285,[52,59,64][j]+2*k,.114,-p,.39)
        if k<2:
            q.chip(a+1.58,76+k*2,.102,.071,-p)
    # The third sparkle swallows the dad. The bass falls through the floor.
    swoop(17.10,.69,[1241,700,433,192,83,71],.131,.18)
    hit(17.71,78,.36,0,.71)
    voice(17.98,.424,[344,648,535,394],.33,.25,1.07,'oh')
    strings(18.09,1.31,[48,55,59,61],.046,.33)
    for a in [19.1,19.58,20.06]:
        hit(a,488,.14,.11,.109)
    for i in range(12):
        pizz(20.59+.171*i,47+i,.147,-.28,.34)
        hit(20.59+.171*i,98,.157,.08,.25)
    rush(22.38,.31,700,6200,.29,.32,True)
    hit(22.74,343,.35,-.21,.14)
    rush(22.74,.22,660,7100,.41,-.18)
    ring(22.77,1410,.084,.31,.5)
    strings(23.14,3.41,[50,57,62,66],.038,.25)
    for j,n in enumerate((74,78,81,78,74)):
        celeste(24.34+.46*j,n,.067,-.22)
    # Three sobs with a quiet delayed reflection from the far end of the room.
    hit(27.45,89,.28,0,.44)
    for a,dur,pitches in [(27.56,.42,[149,313,272,175]),(28.025,.28,[194,266,221,192]),
                          (28.356,1.39,[207,338,316,258,276,204,190,151])]:
        voice(a,dur,pitches,.40,.42,.86,'ah',.06)
        voice(a+.123,dur,pitches,.095,-.55,.83,'ah',.10)
    for j,n in enumerate([57,56,55,52]):
        lute(27.55+j*.535,n,.73,.144,-.42,-.85)
    hit(29.72,108,.272,0,.44)
    bounce('retouch',[(6.01,11.05),(22.926,26.84)])


def fans(a, dur, weight):
    for p in (-.87,.88):
        t=time(dur)
        x=noise(t,510,2690)*(.50+.23*sin(8*t)+.18*sin(13*t))
        add(a,x*fade(t,.19,.37),weight,p,.53)
        for _ in range(int(dur*11)):
            start=a+q.rng.uniform(0,dur-.22)
            rush(start,.112,430,5500,weight*.72,p)
            hit(start,q.rng.uniform(390,765),weight*.31,p,.077)
        for _ in range(4):
            start=a+q.rng.uniform(0,dur-.55)
            f=q.rng.uniform(585,1024)
            swoop(start,.55,[f*.41,f*.81,f,f*.72],weight*.12,p)


def sign():
    begin(30,347)
    # Fan club chant and handclaps. Quieter under the two boys.
    fans(.01,6.4,.225)
    for i in range(32):
        a=.04+i*.199
        y=1 if i<6 else .87
        n=[48,43,45,41][i//8]
        pizz(a,n+(7 if i%2 else 0),.157*y,-.18,.4)
        if i%2==0:
            hit(a,73,.24*y,0,.35)
        if i%4==2:
            for k in range(4):
                rush(a+.012*k,.14,920,4300,.23*y,.28*(-1)**k)
            hit(a,231,.19*y,.04,.22)
        rush(a+.043,.082,7100,12000,.128*y,.54)
        if i%8 in [0,1,4,6]:
            q.chip(a,n+24+(i%4)*2,.161,.097*y,.22,.29)
    strings(6.62,1.89,[48,55,60,64],.068,.26)
    glitter(6.78,[60,64,67,72,76,79,84],.157,.091)
    voice(7.34,.55,[158,197,230,182],.30,.13,.84,'oh')
    swoop(8.55,.42,[100,240,741,1103],.12)
    click(8.94,-.19)
    ring(9.01,1018,.13,-.18,.77)
    glitter(9.03,[79,83,86,91],.065,.097)
    fans(9.03,1.79,.18)
    for a in [9.36,9.86,10.13]:
        click(a,.34*sin(a*13))
    swing(10.8,4,.32,1.04,5)
    for k in range(8):
        a=10.8+.634*k
        p=.39*(-1)**k
        t=time(.41)
        pen=noise(t,1124,6450)*(.22+.78*abs(sin(t*28))**3)
        pen+=.19*osc(1270+535*sin(43*t)+138*sin(101*t))
        add(a,pen*fade(t,.012,.026),.18,p)
        flutter(a+.38,.215,-p)
        hit(a+.53,253,.151,p,.112)
    rush(16.08,.92,100,1270,.31,.33,True)
    # Bad grades in three progressively lower keys, half a beat of disbelief after each.
    for i,a in enumerate([17.1,18.8,20.5]):
        hit(a,74-10*i,.45,0,.91)
        hit(a,331,.21,.14,.152)
        ring(a,462-44*i,.092,.27,.77)
        swoop(a+.078,.689,[580-i*65,410-i*50,285-i*44,216-i*50],.128,-.19)
        pizz(a+.83,46-i*4,.178,-.31,.47)
        hit(a+1.176,137,.138,.26,.27)
    hit(22.03,56,.54,0,1.07)
    rush(22.04,1.37,77,545,.514,.27)
    strings(22.08,4.45,[34,40,46,52,58],.057,.34)
    for j in range(6):
        a=22.39+.84*j-.047*j*j
        hit(a,63,.299,0,.57)
        hit(a+.128,80,.218,0,.29)
    rush(25.54,1.05,208,5320,.39,0,True)
    voice(25.67,.336,[178,281,206],.34,-.2,.86,'oh')
    # The lenses crack, then fall in two distinct pieces.
    for a in [26.6,26.672,26.727]:
        rush(a,.079,2030,10800,.413,.27)
        hit(a,1495,.223,-.16,.08)
    for i in range(15):
        ring(26.604+i*.019,q.rng.uniform(1260,4400),.055,.57*sin(3*i),.41)
    for k in (0,1):
        p=.49*(-1)**k
        swoop(26.83+.165*k,.562,[681,455,220,153],.086,p)
        for j in range(3):
            a=27.38+.166*k+.139*j
            ring(a,1241+340*k+120*j,.106/(j+1),p,.41)
            hit(a,341,.174/(j+1),p,.13)
    for i,n in enumerate([65,64,63,60]):
        a=28.11+.355*i
        lute(a,n,.62,.169,-.26,-.51)
        pizz(a,n-24,.146,.17,.66)
    voice(28.47,.59,[151,196,145,113],.287,.26,.83,'eh')
    hit(29.55,108,.29,0,.41)
    celeste(29.59,84,.102)
    bounce('sign',[(1.28,6.62)])


if __name__ == '__main__':
    hotpot()
    retouch()
    sign()
