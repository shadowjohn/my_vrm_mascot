'''Four interchangeable, fully dressed travel outfits for LIFE. Same 22 body joints as Xiaohe.'''
import math as m
from math import cos, sin, pi

import numpy as np
from forms import ball, blend, curve, grid, lathe, mixbone, rgb, ribbon, smooth, tube


def _tone(col, other, amount):
    return '#' + ''.join('%02X' % round(c*255) for c in blend(rgb(col), rgb(other), amount))


def _torso(x, y, z):
    if y < .982:
        return mixbone('hips', 'spine', (y-.87)/.112)
    if y < 1.09:
        return mixbone('spine', 'chest', (y-.982)/.108)
    return mixbone('chest', 'upperChest', (y-1.09)/.095)


def dress(skin, person, look):
    '''Append an unscaled outfit in metres. Return a separate body skeleton per call.'''
    if look not in range(4):
        raise ValueError('Expected a look from 0 to 3')
    bones = {
        'hips': (None, [0,.848,0]), 'spine': ('hips', [0,.938,0]),
        'chest': ('spine', [0,1.07,0]), 'upperChest': ('chest', [0,1.168,0]),
        'neck': ('upperChest', [0,1.282,0]), 'head': ('neck', [0,1.385,0])}
    cream = '#FFF7E7'
    gold = '#F1AE52'
    main = person['color']
    accent = _tone(main, '#102038', .41)
    light = _tone(main, cream, .48)
    ink = ['#344153', '#416285', '#313644', '#887364'][look]
    for side, s in [('left',1), ('right',-1)]:
        _lower(bones, side, s, look, ink, main, accent, cream)
        _arm(bones, side, s, look, skin, main, accent, cream)
    lathe('Waist', [(.772,.001,.001),(.79,.05,.04),(.814,.075,.079),
          (.865,.12,.09),(.945,.116,.08)], ink, 'hips', n=24)
    lathe('Neck', [(1.248,.058,.056),(1.286,.05,.046),(1.317,.047,.044),
          (1.355,.048,.043),(1.39,.062,.059)], skin,
          lambda x,y,z: mixbone('neck','head',(y-1.32)/.07), n=24,
          tint=lambda x,y,z,a: rgb(skin)*(.83+.17*smooth((1.345-y)/.074)))
    if look in (0, 3):
        lathe('Shirt', [(.907,.146,.105),(.965,.14,.098),(1.06,.133,.092),
              (1.14,.15,.11),(1.195,.149,.112),(1.244,.145,.086),
              (1.266,.122,.066),(1.286,.066,.059),(1.293,.046,.043)],
              cream, _torso, steps=2, n=28)
        if look == 0:
            _crew(light)
            _cardigan(main, accent, light, cream, gold)
        else:
            _vest(main, accent, light, cream, gold)
    elif look == 1:
        _tee(main, cream)
        _crew(accent)
    else:
        _parka(main, accent, light, cream, gold)
    return bones


def _lower(bones, side, s, look, ink, main, accent, cream):
    hip, low, foot, toes = [side+part for part in ('UpperLeg','LowerLeg','Foot','Toes')]
    bones.update({hip: ('hips',[s*.088,.834,0]), low: (hip,[s*.101,.446,.013]),
                  foot: (low,[s*.114,.08,0]), toes: (foot,[s*.114,.031,.124])})

    def leg(x,y,z):
        if y > .786:
            return mixbone(hip, 'hips', (y-.786)/.113)
        if y < .19:
            return mixbone(foot, low, (y-.08)/.09)
        return mixbone(low, hip, (y-.356)/.15)

    # The shared waistband is built as two half-ellipses, tapered into separate legs.
    def crease(x,y,z,a):
        f = (.0024*cos(6*a+.64*y)-.0016*sin(a*9+.5))*smooth((.83-y)/.16)
        if y > .7:
            height = [.7,.776,.812,.84,.87,.91,.939]
            u = float(smooth((y-.703)/.119))
            radius = np.interp(y,height,[.181,.181,.18,.178,.173,.162,.153])
            deep = np.interp(y,height,[.093,.108,.111,.112,.111,.106,.098])
            t = (1+s*sin(a))*.5
            shell = deep*(1-t**2)**.5*m.copysign(1,cos(a))
            x, z = blend(x,s*radius*t,u), blend(z,shell,u)
        return [x+f*sin(a),y,z+f*cos(a)]

    def shade(x,y,z,a):
        return rgb(ink)*(.81+.23*smooth((y-.13)/.53)+.038*cos(10*a+2*y)-.09*m.exp(-((y-.82)/.05)**2))

    # Cotton slacks, rolled denim, tapered joggers, and a longer, pressed trouser leg.
    hem = [.144,.184,.12,.103][look]
    r = [.068,.061,.044,.072][look]
    x = s*.114
    rings = [(hem,.038,.044,x,0),(hem+.004,r,r+.006,x,0),
             (hem+.035,r+.001,r+.008,x,0),(hem+.055,r+.002,r+.009,x,0),
             (hem+.081,.07,.075,x,.002),(.33,.072,.084,s*.11,.005),
             (.408,.071,.079,s*.106,.008),(.442,.074,.080,s*.104,.008),
             (.475,.072,.083,s*.103,.009),(.61,.082,.095,s*.097,.004),
             (.719,.089,.101,s*.094,-.001),(.79,.09,.108,s*.09,0),
             (.835,.086,.112,s*.086,0),(.875,.081,.104,s*.083,0),
             (.902,.067,.092,s*.078,0),(.934,.058,.073,s*.077,0)]
    lathe('Trousers', rings, ink, leg, n=24, steps=2, power=.88, modify=crease, tint=shade)
    if look != 3:
        cuff = [_tone(ink,cream,.10), '#829BB7', '#222735'][look]
        lathe('Pant cuff', [(hem,r,r+.006,x,0),(hem+.003,r+.005,r+.012,x,0),
              (hem+.034,r+.005,r+.012,x,0),(hem+.037,r+.001,r+.008,x,0)],
              cuff, leg, n=24, power=.88, modify=crease)
        if look == 1:
            lathe('Topstitch', [(hem+h,r+.0058,r+.0128,x,0) for h in (.028,.03)],
                  '#E5C193', leg, n=24, power=.88, modify=crease)
        if look == 2:
            line = [crease(cx+s*(a+.0015), y,z, s*pi/2) for y,a,d,cx,z in curve(rings,2)
                    if .164 < y < .876]
            ribbon('Side stripe', line, .007,.003,main,leg,n=6,steps=1,ref=(1,0,0))
    lathe('Socks', [(y,a,a,x,0) for y,a in [(.052,.039),(.088,.041),(.123,.037),(.21,.043)]],
          cream if look != 3 else ink, leg, n=16)
    if look in (0,1):
        for y,col in [(.119,accent),(.13,main)]:
            lathe('Sock stripe', [(v,.04,.04,x,0) for v in (y,y+.005)], col, leg, n=16)

    def shoe(name, prof, color):
        def sole(X,y,z,a):
            return (X+(X-x)*(.10*sin(3*a+.2)*s+.09*cos(a)),y+.008*max((z-.132)/.045,0)**2,z)
        lathe(name, [(y,a,d,x,z) for y,a,d,z in prof], color, foot, n=20,power=.78,modify=sole)

    leather = look == 3
    shoe('Sole', [(0,0,0,.052),(0,.051,.115,.052),(.002,.056,.12,.052),
         (.012,.056,.121,.052),(.014,.054,.117,.052)], '#332632' if leather else '#AF7750')
    shoe('Foxing', [(.011,.055,.119,.052),(.014,.057,.12,.052),
         (.03,.056,.121,.052),(.035,.054,.118,.052),(.036,.047,.112,.052)],
         '#50332B' if leather else cream)
    shoe('Uppers', [(.031,.054,.118,.052),(.045,.053,.116,.052),(.055,.051,.106,.046),
         (.062,.047,.089,.037),(.076,.046,.073,.019),(.092,.045,.06,.006),
         (.1,.044,.054,-.002),(.101,.036,.049,-.002)], [cream,main,accent,'#734736'][look])
    shoe('Heel', [(.089,.046,.058,.003),(.097,.046,.057,0),(.104,.044,.053,-.002),
         (.105,.038,.048,-.002)], [main,accent,main,'#53372F'][look])
    for i in range(4):
        y = .069+i*.007
        z = .112-i*.014
        ribbon('Laces', [(x-.022,y-.005,z),(x,y,z+.002),(x+.022,y-.005,z)],.0033,.004,
               ['#DEBC92',cream,cream,'#402627'][look],foot,n=6,steps=1)
    if not leather:
        for dx in (-1,1):
            ribbon('Shoe panel', [(x+(.044-dx*s*.003)*dx,.066,.012),
                   (x+(.052-dx*s*.005)*dx,.047,.045),(x+(.052-dx*s*.003)*dx,.048,.076)],
                   .008,.005, [main,cream,main][look], foot, n=6, ref=(1,0,0),steps=2)


def _arm(bones, side, s, look, skin, main, accent, cream):
    shoulder, up, low, hand = [side+p for p in ('Shoulder','UpperArm','LowerArm','Hand')]
    bones.update({shoulder: ('upperChest',[s*.069,1.252,0]),up: (shoulder,[s*.158,1.254,0]),
                  low: (up,[s*.437,1.254,-.004]),hand: (low,[s*.697,1.254,0])})

    def wt(x,y,z):
        d = abs(x)
        if d < .107:
            return mixbone('upperChest',shoulder,(d-.055)/.052)
        if d < .25:
            return mixbone(shoulder,up,(d-.107)/.132)
        if d < .568:
            return mixbone(up,low,(d-.375)/.124)
        return mixbone(low,hand,(d-.665)/.052)

    def sleeve(name, prof, c, steps=1, tint=None):
        tube(name, [(s*x,1.254+h,0,r,d) for x,h,r,d in prof], c, wt, n=18, steps=steps, tint=tint)

    wrist = [(.612,0,.035,.03),(.677,0,.031,.025),(.699,0,.029,.024),(.705,0,.027,.023)]
    cap = [(.065,-.018,.049,.056),(.125,-.014,.061,.066),(.158,-.011,.067,.071),
           (.194,-.009,.069,.07),(.241,-.009,.067,.068),(.32,-.011,.062,.064)]
    if look == 1:
        sleeve('Forearm', [(.264,0,.049,.048),(.367,0,.043,.043),(.437,0,.041,.039),
               (.477,.001,.044,.043),(.56,.001,.04,.036)]+wrist,skin,steps=2)
        sleeve('Tee sleeve',cap+[(.344,-.011,.063,.065),(.345,-.011,.039,.038)],cream,2)
        for a,b in ((.266,.282),(.304,.338)):
            sleeve('Tee stripe',[(a,-.01,.061,.062),(a,-.01,.069,.07),
                   (b,-.01,.067,.068),(b,-.01,.061,.062)],main)
        return
    sleeve('Wrist',wrist,skin)
    color = [main,cream,main,cream][look]

    def knit(u,a):
        return rgb(color)*(.96+.055*cos(a*7+4*u)*sin(pi*u)+.042*sin(31*u))

    sleeve('Sleeve',cap+[(.38,-.011,.059,.059),(.419,-.015,.06,.06),(.44,-.011,.057,.058),
           (.463,-.012,.058,.059),(.50,-.01,.054,.056),(.557,-.009,.057,.055),
           (.59,-.009,.056,.054),(.607,-.006,.052,.05),(.615,-.003,.049,.05),
           (.623,-.002,.05,.051),(.633,0,.043,.045),(.637,0,.03,.026)],color,2,knit)
    sleeve('Cuff', [(.616,-.002,.051,.052),(.62,-.002,.053,.053),(.653,0,.044,.044),
           (.657,0,.043,.043),(.658,0,.03,.029)], cream if look == 3 else accent, 2)
    if look == 0:
        for a,r in [(.628,.0524),(.638,.050)]:
            sleeve('Cuff trim',[(a-.001,-.001,r-.002,r-.002),(a,-.001,r,r),
                   (a+.0033,-.001,r-.0005,r-.0005),(a+.004,-.001,r-.0025,r-.0025)],cream)
    elif look == 2:
        sleeve('Bicep panel',[(.204,-.009,.070,.071),(.295,-.010,.066,.068)],accent)
        sleeve('Reflective trim',[(.278,-.010,.068,.07),(.285,-.010,.068,.07)],cream)
    else:
        ball('Cufflink',(s*.642,1.254,.047),(.005,.005,.003),accent,wt,n=8,h=5)


def _crew(color):
    lathe('Crew collar',[(1.272,.101,.073),(1.283,.082,.069),(1.296,.061,.056),
          (1.296,.044,.044)],color,_torso,n=24,steps=2,
          modify=lambda x,y,z,a:(x,y-.016*max(0,cos(a))**2,z+.011*max(0,cos(a))))


def _knit(main, accent, closed):
    # Cut from the back around to the two front edges. The vest closes below the V.
    cut = 0 if closed else .25
    profile = [(.902,.16,.107,cut),(.912,.171,.118,cut),
               (.948,.168,.119,cut),(.969,.163,.117,cut),(1.035,.157,.112,cut),
               (1.09,.157,.117,cut),(1.133,.166,.126,cut),
               (1.184,.173,.125,.178 if closed else .327),
               (1.229,.179,.108,.33 if closed else .383),(1.257,.172,.092,.45),
               (1.278,.139,.075,.556),(1.29,.109,.065,.675),
               (1.298,.069,.057,1.0),(1.294,.054,.052,1.3)]
    body = curve(profile,3)
    body[:,3] = np.maximum(0,body[:,3])

    def pt(row,a,inflate=0):
        y,r,d,_ = row
        f = .0022*cos(13*a+3*y)*smooth((1.22-y)/.21)+inflate
        return [(r+f)*sin(a),y,(d+f)*cos(a)]

    def at(y,a,inflate=0):
        return pt([y]+[np.interp(y,body[:-3,0],body[:-3,j]) for j in (1,2,3)],a,inflate)

    rows, colors = [], []
    for row in body:
        y,r,d,a = row
        angles = np.linspace(a,2*pi-a,41)
        rows.append([pt(row,u) for u in angles])
        color = rgb(accent if y < .948 else main)
        colors.append([color*(.96+.06*sin(u*7+6*y)+.05*cos(13*u)*smooth((1.23-y)/.09)) for u in angles])
    grid('Vest' if closed else 'Cardigan',rows,main,_torso,closed=False,colors=colors)
    return body,pt,at


def _cardigan(main, accent, light, cream, gold):
    body,pt,at = _knit(main,accent,False)
    for s in (-1,1):
        placket = [pt(row,s*row[-1],.001) for row in body]
        ribbon('Button band',placket,.011,.0065,accent,_torso,n=8,steps=1)
        ribbon('Binding',[pt(row,s*(row[-1]-.046),.004) for row in body[:-6]],
               .002,.0025,cream,_torso,n=6,steps=1)
        for row in body[[5,12,18,24]]:
            x,y,z = pt(row,s*(row[-1]+.023),.009)
            if s == 1:
                ball('Button',(x,y,z),(.0063,.0063,.0032),gold,_torso,n=8,h=5)
            else:
                ribbon('Button loop',[(x-.004,y,z),(x+.004,y,z)],.0014,.0014,
                       '#113F45',_torso,n=6,steps=1)
        line = [at(1.042-(u-.55)*.076,s*u,.004) for u in np.linspace(.55,1.28,12)]
        ribbon('Welt pocket',line,.006,.004,accent,_torso,steps=1)
        ribbon('Welt piping',[(x,y+.004,z+.002) for x,y,z in line],.0014,.002,light,_torso,steps=1)
    for i in range(3):
        ball('Leaf',at(1.19+.006*(i%2),.524+i*.061,.004),(.0045,.009,.003),
             cream if i==1 else gold,_torso,n=8,h=6,rot=.65-i*.65)


def _tee(main, cream):
    # Repeated ring heights give the woven stripes a sharp edge without coplanar decals.
    profile = np.array([(.866,.166,.11),(.872,.179,.12),(.899,.178,.122),
                        (.921,.175,.119),(.976,.17,.116),(1.06,.16,.108),
                        (1.14,.17,.121),(1.195,.165,.121),(1.244,.159,.1),
                        (1.266,.14,.08),(1.286,.066,.059),(1.293,.046,.043)])
    stripes = [(.877,.887),(.936,.956),(.984,1.004),(1.032,1.052),
               (1.08,1.1),(1.128,1.148),(1.176,1.196)]
    ys = sorted(set(profile[:,0]) | {h+delta for pair in stripes for h in pair for delta in (-.0005,.0005)})
    rings = [(y,np.interp(y,profile[:,0],profile[:,1]),np.interp(y,profile[:,0],profile[:,2])) for y in ys]

    def stripe(x,y,z,a):
        color = main if any(lo < y < hi for lo,hi in stripes) else cream
        return rgb(color)*(.96+.04*cos(9*a+3*y))

    lathe('Breton',rings,cream,_torso,n=32,tint=stripe)


def _vest(main, accent, light, cream, gold):
    body,pt,at = _knit(main,accent,True)
    for s in (-1,1):
        line = [pt(row,s*row[-1],.003) for row in body[18:]]
        ribbon('V neck',line,.009,.006,accent,_torso,steps=1)
        # Folded lapels run across the V opening and over its binding.
        rows = [[(s*.004,1.281,.074),(s*.046,1.309,.04),(s*.076,1.282,.028)],
                [(s*.026,1.247,.098),(s*.055,1.258,.097),(s*.081,1.268,.081)],
                [(s*.055,1.211,.123),(s*.069,1.228,.115),(s*.084,1.259,.09)]]
        grid('Oxford collar', rows, '#E1DACC', _torso, closed=False, flip=s>0)
        for i in range(3):
            a = s*(.23+.53*i)
            for offset, col in [(0,light),(.08,accent)]:
                y = 1.048+offset
                # Drape each diamond over the chest instead of cutting across it.
                uv = np.linspace(0,1,5)
                patch = [[at(y+.038*(1-u-v),a+.205*(u-v),.0028) for u in uv] for v in uv]
                grid('Argyle',patch,col,_torso,closed=False,flip=True)
    lathe('Stand collar',[(1.277,.066,.062),(1.302,.061,.056),(1.314,.056,.051),
          (1.314,.045,.042)],cream,_torso,n=24)
    for y,z in ((1.18,.113),(1.221,.102),(1.26,.078)):
        ball('Shirt button',(0,y,z),(.004,.004,.003),gold,_torso,n=8,h=5)


def _parka(main, accent, light, cream, gold):
    profile = curve([(.854,.164,.112),(.865,.18,.121),(.894,.18,.123),
                     (.91,.187,.129),(.96,.182,.128),(1.046,.174,.121),
                     (1.126,.179,.132),(1.174,.185,.134),(1.225,.189,.115),
                     (1.257,.179,.098),(1.279,.145,.082),(1.3,.08,.074),
                     (1.307,.058,.056),(1.307,.045,.043)],2)

    def point(y,a,extra=.003):
        r,d = [np.interp(y,profile[:,0],profile[:,i])+extra for i in (1,2)]
        return (r*sin(a),y,d*cos(a))

    def trim(x,y,z,a):
        color = accent if y < .904 or y > 1.21 else main
        return rgb(color)*(.97+.045*cos(9*a+7*y))

    lathe('Windbreaker',profile,main,_torso,n=32,tint=trim)
    line = [(0,y,d+.002) for y,r,d in profile[:-1]]
    ribbon('Zip tape',line,.009,.005,accent,_torso,n=8,steps=1)
    ribbon('Zip',[(0,y,z+.004) for x,y,z in line],.002,.002,cream,_torso,n=6,steps=1)
    ball('Pull tab',point(1.254,0,.011),(.006,.018,.004),gold,_torso,n=8,h=6)
    # Low folded hood with a shadowed opening on the back.
    lathe('Hood',[(1.116,.005,.008,0,-.12),(1.14,.071,.041,0,-.119),
          (1.209,.127,.064,0,-.104),(1.265,.144,.061,0,-.089),
          (1.298,.119,.049,0,-.073),(1.304,.106,.038,0,-.072),
          (1.277,.104,.024,0,-.093),(1.246,.055,.008,0,-.095)],
          main,_torso,n=28,steps=2,tint=lambda x,y,z,a:rgb(accent if z>-.09 else main))
    for s in (-1,1):
        line = [point(y,s*(.45+(y-.934)*5.6),.003) for y in np.linspace(.934,1.057,12)]
        ribbon('Pocket zip',line,.009,.004,accent,_torso,n=8,steps=1)
        ribbon('Pocket detail',[(x,y,z+.003) for x,y,z in line],.002,.002,light,_torso,n=6,steps=1)
        end = 1.159+.012*s
        cord = [point(y,s*(.28+max(y-1.25,0)*6),.005) for y in np.linspace(end,1.289,12)]
        ribbon('Hood cord',cord,.003,.003,cream,_torso,n=6,steps=1)
        ball('Cord end',cord[0],(.005,.009,.005),accent,_torso,n=8,h=5)
