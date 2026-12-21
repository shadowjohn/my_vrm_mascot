"""Rooftop relay. Eight nine-beat exchanges, a halftime reset and the last reversal."""
from instruments import (blank, put, drum, room, delay, bass, pluck, keys, flute,
                         brass, gong, env, noise, times, exp, sin, TAU, np, smooth, RATE)


CHORD = {
    'd': (38, [53, 60, 64, 69]), 'bb': (34, [53, 57, 62, 65]),
    'a': (33, [55, 58, 61, 64]), 'c': (36, [55, 58, 62, 64]),
    'g': (31, [53, 58, 62, 69]), 'f': (41, [52, 57, 60, 67]),
    'eb': (39, [55, 58, 62, 65]), 'd6': (38, [54, 59, 64, 69]),
}
# Sixteenth-note offsets. Variable gaps leave space for the attack and reply.
LINES = [
    [(0,69,2), (3,72,1), (4,74,5), (10,69,1), (12,65,2), (15,67,1),
     (16,69,3), (21,65,1), (22,62,2), (26,60,1), (28,62,3)],
    [(0,65,3), (5,62,1), (6,65,2), (10,69,3), (14,72,1), (16,73,3),
     (20,69,1), (22,67,1), (23,64,2), (27,61,1), (28,57,3)],
    [(0,74,2), (3,77,1), (6,79,2), (8,81,4), (14,74,1), (16,77,2),
     (19,74,2), (22,72,4), (28,69,1), (30,72,1), (32,74,2)],
    [(2,74,1), (4,70,2), (7,67,2), (11,65,1), (12,67,3),
     (16,69,3), (19,73,2), (22,76,2)],
    [(0,62,3), (4,65,2), (7,67,1), (8,69,4), (14,65,1), (16,72,3),
     (21,70,1), (22,67,1), (24,64,3), (28,60,2), (31,62,3)],
    [(0,65,3), (3,67,1), (6,69,2), (8,74,4), (13,69,2), (16,67,4),
     (21,64,1), (22,67,2), (26,73,2), (29,76,2), (32,73,3)],
    [(0,74,2), (3,77,1), (4,81,5), (10,77,1), (12,74,2), (15,72,1),
     (16,70,3), (21,69,1), (22,65,2), (26,62,1), (28,65,3), (32,69,2)],
    [(0,70,3), (4,74,2), (7,77,2), (11,79,1), (12,77,3), (16,76,3),
     (20,73,1), (22,69,2), (25,67,1), (26,64,1), (27,61,1), (28,57,2)],
]


def score():
    kit, low, comp, lead, air = [blank() for _ in range(5)]
    rand = np.random.default_rng(2149)

    def drumhit(at, name, vol, pan=0):
        put(kit, at, drum(name, int(rand.integers(3))), vol, pan)

    def kitbar(at, var, vol=1., chop=16, fill=False):
        kmain = ([0, 6, 10], [0, 3, 8, 10], [0, 7, 10, 13], [0, 6, 8, 11])[var%4]
        for i in range(chop):
            # Let the hats lean back a little against the straight quarter note.
            tm = at+i/8
            if i%2:
                tm += .010
            h = tm + rand.uniform(-.003,.003)
            if i in kmain:
                drumhit(tm,'bd',.47*vol*(1 if i==0 else .83))
            if i in (4,12):
                drumhit(h+.005,'sn',.375*vol,-.035)
                drumhit(h+.008,'clap',.118*vol,.16)
            elif i in ([3,9,15],[7,10,14],[2,11],[7,9])[var%4]:
                drumhit(h,'sn',.094*vol,-.16)
            if i == 14 and var%3!=0:
                drumhit(h,'oh',.096*vol,.33)
            elif i%2==0 or i in (3,11,15):
                drumhit(h,'hh',vol*(.118,.051,.091,.071)[i%4],.28)
            if i%2==1:
                drumhit(h-.006,'sh',vol*(.066 if i%4==1 else .102),-.42)
            if i in [3, 6, 13] and var%2:
                drumhit(h,'rim',vol*.129,-.32)
            if fill and i >= 11:
                drumhit(h, ('sn','high','high','mid','low')[i-11], (i-8)*vol*.043, .45-.23*(i-11))

    def stab(at, key, dur, gain, horn=False):
        for i,n in enumerate(CHORD[key][1]):
            p = (i-1.5)*.26
            sound = brass(n,dur,1.) if horn else keys(n,dur)
            put(comp,at+.003*i,sound,gain,p)

    def groove(at, key, variant, vol=1., chop=16):
        root = CHORD[key][0]
        # Push the octave slap ahead of the backbeat. Release low notes before the next kick.
        riff = (
            [(0,0,3),(3,12,1),(6,0,2),(9,7,1),(10,12,2),(14,7,1),(15,10,1)],
            [(0,0,4),(5,7,1),(6,12,1),(8,0,2),(10,0,1),(13,7,2)],
            [(0,0,2),(3,0,2),(7,12,2),(10,7,2),(13,12,1),(15,10,1)],
            [(0,0,3),(4,7,2),(6,0,1),(8,12,2),(11,0,2),(14,12,1)]
        )[variant%4]
        for i,step,length in riff:
            if i >= chop:break
            if key in ['a','d6','f','bb','eb'] and step==10:
                step=7
            n=root+step
            h=at+i/8+(.011 if i%2 else .005)
            put(low,h,bass(n,.119*min(chop-i,length),-2 if i==13 else 0,step>=10),
                vol*(.31 if not i else .249 if step<10 else .211))
        for i in ([3,10,14],[2,6,13],[3,7,12],[0,6,11,14])[variant%4]:
            if i<chop:
                stab(at+i/8,key,.115 if i!=0 else .22,.081*vol)
        if variant%3 != 2:
            for i in [2,6,9,14]:
                if i<chop:
                    n=CHORD[key][1][int(rand.integers(4))]
                    put(comp,at+i/8-.004,pluck(n,.095,style='wire'),.099*vol,-.47)

    def motif(at, line, flavor='silk', volume=1.):
        for i,(tick,n,dur) in enumerate(line):
            ts=at+tick/8+(.008 if tick%2 else 0)
            d=round(dur*.119,3)
            bend=-1.9 if dur>=3 and i%2==0 else 0
            if flavor=='silk':
                put(lead,ts,pluck(n,d,bend),.229*volume,-.085)
                put(lead,ts+.009,pluck(n-12,d,bend,'wire'),.122*volume,.235)
                if dur>=4:
                    put(lead,ts+.039,flute(n,d-.073),.082*volume,.05)
            elif flavor=='horn':
                put(lead,ts,brass(n-12,d,1),.279*volume,.074)
                put(lead,ts+.007,brass(n,d,.6),.159*volume,-.155)
                put(lead,ts,pluck(n,d),.086*volume,-.41)
            else:
                put(lead,ts,flute(n,d,bend or -.6),.134*volume,.073)
                put(lead,ts+.004,pluck(n-12,d,bend),.206*volume,-.06)
                if dur>=3:
                    put(lead,ts+.035,pluck(n,d-.034,0),.075*volume,-.24)

    def rise(t0,duration,amp):
        t=times(duration)
        x=sin(TAU*82*(t + 2*t*t/duration)+.4*sin(TAU*7*t))
        x=.28*x+.56*noise(t,410,4600)+.12*noise(t,6200,12400)
        put(air,t0,x*env(t,.036,.023)*(t/duration)**2,amp)

    # Skyline reveal. A struck low gong and a breath echo the later hook.
    put(air,0,gong(38),.247)
    drumhit(.018,'low',.31)
    stab(.023,'d',1.9,.064)
    for i,n in enumerate([50,57,62,65,69]):
        put(lead,.2+.055*i,pluck(n,1.35),.122,-.56+.22*i)
    motif(.98,[(0,74,3),(4,69,3),(7,67,1),(8,65,3),(12,62,4)],'flute',.76)
    for i in [0,3,6,9,10,11,12,13]:
        drumhit(2+.125*i,'mid' if i%3==0 else 'high',.09+.014*i,(-1)**i*.36)
    rise(2.55,1.18,.159)

    # Rotate instrumentation for the eight opponents. Each ninth beat cues the next entry.
    changes=[('d','d'),('bb','a'),('d','f'),('g','a'),('d','c'),('bb','a'),('d','bb'),('g','a')]
    for i,(h1,h2) in enumerate(changes):
        at=4+i*4.5
        shape=(1.,1.,.92,.94,1.,.98,1.,1.04)[i]
        for j,key in enumerate([h1,h2]):
            stop = 4 if i==3 and j else 14 if i==7 and j else 16
            kitbar(at+2*j, 2*i+j, shape, stop, i in [1,5,6] and bool(j))
            groove(at+2*j,key,2*i+j,shape,stop)
        if i in [0,2,4,6,7]:
            drumhit(at,'cr',.158,-.21*(1 if i%4 else -1))
        if i not in [3,7]:
            for k,kind in enumerate(['low','high','sn','mid']):
                if k!=1 or i%2:
                    drumhit(at+4+k*.125,kind,[.32,.14,.17,.24][k],.37-.24*k)
            put(low,at+4,bass(CHORD[h2][0],.22,-3),.236)
        if i in [0,1,4,5,7]:
            stab(at,h1,.349,.095,True)
        if i in [0,2,4,5,6]:
            stab(at+2.755,h2,.19,.099,True)
        flavor = ('silk','horn','flute','silk','horn','silk','flute','horn')[i]
        motif(at,LINES[i],flavor)
    # Freeze on the brothers' fist bump. The camera shutter gets the silence.
    rise(19.66,.815,.146)
    put(lead,20.55,pluck(74,.67,-1),.18,.06)
    stab(20.55,'d',.51,.092,True)
    drumhit(20.55,'cr',.111,.3)
    drumhit(21.752,'rim',.152,-.125)
    rise(30.14,.845,.092)
    rise(37.85,1.08,.175)
    drumhit(39,'low',.339)
    stab(39,'a',.289,.13,True)
    # Heavy challenger. Drums thin out under the footsteps. Two forced stops follow.
    put(air,40.1,gong(33),.302)
    put(lead,40.1,brass(39,1.3,1.7),.33,-.09)
    put(lead,40.1,brass(46,1.1,1.9),.222,.18)
    for at in [41.25,42,42.72]:
        drumhit(at,'low',.30)
        drumhit(at+.167,'mid',.148,-.25)
    motif(41.26,[(0,58,3),(6,57,3),(12,55,2),(15,52,1),(16,49,2)],'horn',.94)
    rise(42.38,1.365,.176)
    for t0,key in [(44,'d'),(46,'eb')]:
        drumhit(t0,'cr',.155,.23)
        kitbar(t0,3,1.,11)
        groove(t0,key,0,1.,11)
    motif(44,[(0,74,2),(3,77,1),(4,81,4),(9,77,1)],'silk',1.09)
    stab(45.5,'eb',.329,.134,True)
    motif(46,[(0,70,2),(3,67,1),(4,63,3),(7,62,1),(8,58,2),(11,55,1)],'horn')
    drumhit(47.8,'low',.436)
    put(air,47.8,gong(31),.176)
    # A rising low string rebounds into a denser 16th-note coda.
    for j,n in enumerate([45,52,57,61,64,67]):
        put(lead,48.61+.128*j,pluck(n,.69),.129+.018*j,-.43+.17*j)
    rise(48.6,.85,.15)
    for j,key in enumerate(['d','bb','a']):
        at=49.5+2*j
        stop=16 if j<2 else 8
        kitbar(at,j+1,1.04,stop,j==1)
        groove(at,key,j,1.0,stop)
        stab(at,key,.251,.097,True)
    drumhit(49.5,'cr',.14,.35)
    motif(49.5,LINES[6][:7],'silk',1.05)
    motif(51.5,[(0,70,3),(4,72,2),(7,74,2),(10,77,2),(12,81,3)],'flute',1.11)
    motif(53.5,[(0,76,2),(3,73,1),(4,69,2),(6,67,1)],'horn')
    rise(53.42,1.16,.193)
    for j in range(5):
        drumhit(54+.105*j,'mid' if j%2 else 'sn',.148+.032*j, .34-.19*j)
    drumhit(55,'low',.406)
    put(air,55,gong(38),.189)
    stab(55,'d',.44,.09,True)
    # Picardy third and a six-nine voicing for the drink gag and photo.
    for i,ts in enumerate([56.,56.375,56.75,57.375,57.5,57.75,58]):
        name=['low','mid','high','rim','sn','mid','bd'][i]
        drumhit(ts,name,.246)
        put(low,ts,bass(38 if i%2==0 else 45,.189),.275)
    motif(56,[(0,62,2),(3,66,2),(6,69,3),(10,71,1),(11,73,1),(12,74,1),(14,76,1),(16,78,5)],'horn',.92)
    stab(56.,'d6',.486,.102)
    stab(58.,'d6',1.35,.108,True)
    drumhit(58.,'cr',.16,-.21)
    put(lead,58.754,pluck(74,.74,-1),.232)
    # Leave the music naturally decaying below the last shutter.
    room(kit,.154,.385)
    room(comp,.156,.52)
    room(lead,.28,.76)
    delay(lead,.165)
    room(air,.278,.83)
    return dict(drums=kit,bass=low,harmony=comp,lead=lead,swells=air)
