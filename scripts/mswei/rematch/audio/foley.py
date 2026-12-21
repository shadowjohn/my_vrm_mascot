"""Frame-locked synthesized cloth, soles, camera, impacts, bell and bubble tea."""
from instruments import (blank, put, room, noise, hit_phase, sin, exp, env, TAU,
                         np, times, smooth, pitch, bp)


def sounds(events):
    bus=blank()
    rand=np.random.default_rng(204)
    for j,ev in enumerate(events):
        at, kind, pan = ev['t'],ev['type'],ev.get('pan',0.)
        vel=ev.get('gain',1.)
        scale=rand.uniform(.89,1.11)
        def play(offset,sound,level,pos=pan):
            put(bus,at+offset,sound,vel*level,pos)

        if kind in ('whoosh','dash','jump'):
            length={'whoosh':.23,'dash':.49,'jump':.39}[kind]
            t=times(length)
            q=t/length
            onset=.48 if kind=='whoosh' else .28
            sweep=exp(-((q-onset)/(.21 if kind=='whoosh' else .26))**2)
            # A filtered cloth flap and displaced air, travelling across the strike.
            air=noise(t,156,515*scale,3) + .48*noise(t,590,1460) + .23*noise(t,2250,6200)
            phase=hit_phase(t,126*scale,512*scale,10) if kind!='jump' else TAU*(117*t+423*t*t)
            x=.39*air+.29*sin(phase)+.17*sin(phase*1.24)
            p=np.sign(pan or (-1)**j)
            play(0, x*sweep*env(t,.007,.034), .451,pan+.9*p*(onset-q))
            if kind!='whoosh':
                play(.018, noise(t,56,166)*exp(-10*t)*env(t,.005),.23)
                play(0, noise(t,2900,8500)*exp(-20*t)*env(t,.001),.13)
            continue
        if kind in ('step','land','hit','block','kick','punch','clash','heavy'):
            # Main crack starts at contact. The lower drum and rattle follow it.
            fundamental,reach,crack,thump,sizzle = {
                'step':(107,.28,.074,.223,.059),'land':(76,.43,.13,.34,.145),
                'hit':(89,.37,.201,.49,.131),'block':(139,.30,.258,.386,.169),
                'punch':(94,.37,.236,.46,.169),'kick':(72,.44,.253,.55,.145),
                'clash':(79,.64,.287,.61,.252),'heavy':(52,.93,.263,.73,.218)
            }[kind]
            t=times(reach)
            f=fundamental*scale
            a=env(t,.00045)
            ring=sin(hit_phase(t,f,4.24*f,78))+ .37*sin(hit_phase(t,2*f,3.6*f,44))
            ring += .28*noise(t,91,272)
            snap=noise(t,710,9400)*exp(-94*t)+.69*noise(t,2200,3700)*exp(-144*t)
            snap+=1.09*noise(t,327,1250)*exp(-44*t)
            fizz=noise(t,1400,8070)*exp(-42*t)+.76*noise(t,176,1600)*exp(-21*t)
            play(0,a*np.tanh(.88*snap*1.82),crack*1.9)
            play(.003,a*np.tanh(ring*1.1)*exp(-5.55*t/reach),thump*1.42)
            play(.015,a*fizz,sizzle)
            if kind=='block':
                play(.001, a*sin(hit_phase(t,493*scale,2040,204))*exp(-66*t),.298)
                play(.011, a*sin(1516*TAU*t*scale)*exp(-24*t),.093)
            if kind in ('step','land'):
                play(.05, env(t,.009)*noise(t,1250,5100)*exp(-22*t),.174)
                play(.062,a*ring*exp(-33*t),thump*.44)
            if kind in ('clash','heavy','kick'):
                delay=.029 if kind=='kick' else .056
                x=sin(hit_phase(t,38*scale,97,13))+.48*noise(t,47,219)
                play(delay,x*exp(-5.4*t/reach)*env(t,.011,.108),.289)
            if kind=='clash':
                for k,freq in enumerate([492,767,1112,2365,3121,3730]):
                    play(.007,a*sin(t*TAU*scale*freq)*exp(-t*(7.4+k*1.31)),.118/(k+1)**.43)
                if at<22:
                    for k,n in enumerate([81,86]):
                        play(.025+.066*k,a*sin(t*TAU*pitch(n))*exp(-8*t),.123,.2-.4*k)
            if kind=='heavy':
                for pos in [-.67,.67]:
                    play(.038,env(t,.022)*noise(t,110,1900)*exp(-6*t),.191,pos)
                if at>=55:
                    play(.075,env(t,.067)*noise(t,4900,11800)*exp(-3.88*t),.096)
            continue
        if kind=='bell':
            t=times(1.81)
            x=np.zeros_like(t)
            for ratio,amp in [(1,.46),(1.012,.32),(1.481,.19),(2.34,.34),(3.2,.235),(4.07,.123),(5.7,.12)]:
                x+=amp*sin(t*TAU*ratio*587.33)*exp(-(2.99+ratio*.43)*t)
            play(0,env(t,.00052,.29)*(x+.69*noise(t,530,7630)*exp(-81*t)),.37)
            continue
        if kind=='shutter':
            for offset,k in [(0,1),(.023,.64),(.094,.97),(.133,.38)]:
                t=times(.126)
                x=noise(t,700,8000)+sin(hit_phase(t,289*k,1540,78))
                play(offset, np.tanh(x)*env(t,.00031,.023)*exp(-70*t),.574*k)
            t=times(.167)
            play(.137,env(t,.002)*sin(1012*TAU*t)*exp(-12*t),.079)
            continue
        if kind=='finish':
            # Fizzy bubbles pop from left to right as the tea appears.
            for j,n in enumerate([74,78,81,86]):
                t=times(.74)
                f=pitch(n)
                x=sin(hit_phase(t,f,f*.54,83))+.34*sin(2.035*TAU*f*t)
                play(.069*j,env(t,.002)*x*exp(-7.44*t),.26,-.38+.25*j)
            for j in range(11):
                t=times(.11)
                f=rand.uniform(340,900)
                play(.048*j,env(t,.002)*sin(hit_phase(t,f,f*.34,69))*exp(-32*t),.161,rand.uniform(-.7,.7))
            continue
        raise ValueError(kind)
    room(bus,.182,.59)
    return bus


def rooftop_wind():
    t=times(60.)
    bus=blank()
    for i in range(2):
        y=.012*noise(t,74,508)+.0031*noise(t,720,5500)
        y+=.003*sin(TAU*(111+.35*i)*t+.4*sin(2.5*t))
        y*=.61+.21*sin(1.49*t+i)+.12*sin(2.623*t+.627*i)
        bus[:,i]=y*env(t,.124,.57)
    return bus
