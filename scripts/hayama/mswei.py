"""魏小姐。頭髮與五官以千分之一 H 塑形，衣物沿用共用骨架的 T 姿座標。"""
import numpy as np

import body
import head
from geometry import ellipsoid, rings, tube


HAIR = '#713849'
JACKET = '#6d3659'
GOLD = '#e6bc54'
SKIN = '#ffdbb9'


def _face(add, tall=False):
    ear_inset = 11
    # 把眼線、唇線與每個表情的終點一起重投影，側看時仍貼合臉部。
    def feature(name, color, vertices, faces, skin, morphs=None, tint=None):
        def sculpt(v, state=None):
            x, y, z = (v*1000).T
            if name in ('Auricles', 'Concha', 'EarFolds'):
                x = np.sign(x)*(181 + .85*(abs(x)-180))
                y = 742 + .89*(y-731)
                z += 74
            elif name != 'Face':
                depth = z-head._front(x, y)[:, 2]
                s = np.sign(x)
                if name == 'Brows':
                    u = np.tile(np.sin(np.linspace(-1.56, 1.56, 29)), 18)
                    t = (u+1)/2
                    row = np.tile(np.repeat(np.linspace(0, 1, 9), 29), 2)
                    delta = y-(845+30*t+5*np.sin(np.pi*t)+row*(20+13*t))
                    x = s*((75 if tall else 78)+49*u)
                    y = 859 + 18*(1-u*u) + 4*u + 3*s + .75*delta
                    y += (row-.5)*(1.8+7*(1-u*u))
                elif name in ('Sclera', 'LidBase', 'UpperLids', 'Pupils', 'EyeGlints'):
                    u = (abs(x)-67)/(33.5 if name == 'LidBase' else 31.5)
                    upper = {'focused': 799, 'happy': 812}.get(state, 808)
                    if name in ('Sclera', 'LidBase', 'UpperLids'):
                        row = np.tile(np.repeat(np.linspace(0, 1, 9), 29), 2)
                        high = upper - 4*u*u
                        if name == 'UpperLids':
                            # 睫毛末端往外收成一個上挑的尖角，閉眼時跟著眼尾走。
                            wing = np.clip((u-.88)/.14, 0, 1)
                            y = 781+7*u*u if state == 'blink' else high
                            y += (2*row-1)*(4.5+u)*(1-.91*wing) + 9*wing
                            u += .46*wing
                        elif state == 'blink':
                            y = 781+7*u*u+(2*row-1)*.3
                        else:
                            low = 785-(31 if tall else 29)*np.maximum(0, 1-u*u)**.39
                            y = low+(high-low)*row
                        if name == 'LidBase':
                            y += (2*row-1)*4
                    elif state == 'blink':
                        y = 781+7*u*u+(y-777-9*u*u)
                    else:
                        if tall:
                            cx = 64
                            u = (abs(x)-cx)*.038 + (cx-67)*.030
                            y = 784+(y-786.5)*.94
                        else:
                            y = 783+(y-786.5)*.81
                        if state == 'lookUp':
                            y = 789+(y-795)*.91
                    ex = 74 if tall else 77
                    x = s*(ex+(40 if name == 'LidBase' else 38)*u)
                    y += 2.4*u
                elif name == 'CheekHatching':
                    y -= 12
                elif name not in ('Nose', 'NoseLine'):
                    x *= .90
                    y += 4+.10*x
                z = head._front(x, y, depth)[:, 2]
            if tall:
                t_oval = np.clip((764-y)/156, 0, 1)
                x *= 1 - .36*(t_oval**1.65)
                if name not in ('Auricles', 'Concha', 'EarFolds'):
                    front = np.clip((z+60)/150, 0, 1)
                    z = z - 4.5*(t_oval**2)*front
            else:
                chin = np.clip((743-y)/135, 0, 1)**1.6
                x *= 1-.22*chin
            if name in ('Auricles', 'Concha', 'EarFolds'):
                x -= np.sign(x)*ear_inset
            else:
                x = head._slim_cheeks(x, y, z)
            return head._xyz(x, y, z)/1000

        rest = sculpt(vertices)
        targets = {key: sculpt(vertices+delta, key)-rest for key, delta in (morphs or {}).items()}
        if tall:
            color = {
                'Face': '#ffdfbe', 'Auricles': '#ffdfbe', 'Nose': '#ffdfbe',
                'NoseLine': '#b87660', 'Brows': '#592836',
                'Pupils': '#ffffff', 'Sclera': '#fffbf6', 'EyeGlints': '#fffef9',
                'CheekHatching': '#f29ca8', 'UpperLids': '#2c151c',
                'LipBase': '#f7b8a3',
            }.get(name, color)
        else:
            color = SKIN if color == head.SKIN else color
        add(name, color, rest, faces, skin, morphs=targets or None)

    face = head._surface(head._angle(96), head.PROFILE[0, :, None])
    head._part(feature, 'Face', head.SKIN, [head._grid(face, closed=True, caps=True)])
    head._ears(feature)
    head._nose_and_cheeks(feature)
    head._eyes(feature)
    head._mouth(feature)

    a = np.linspace(0, np.pi*2, 41)
    head._part(add, 'Hoops', GOLD, [tube(head._xyz(s*(185-ear_inset+11*np.sin(a)),
               689+16*np.cos(a), 72-4*np.sin(a)), 4.2, 10) for s in (-1, 1)])


def _bob(add, tall):
    # 髮尾在頸後收進，向上逐漸掀開兩鬢露耳，頭頂偏分往左梳。
    # (高度，半寬，前後半徑，前緣開口角)
    rows = [(607,146,141,81), (612,185,166,78), (624,214,184,73), (648,238,202,72),
            (684,253,222,80), (730,257,233,85), (775,248,231,76), (808,234,225,46),
            (847,220,218,40), (890,205,207,33), (928,183,185,24), (954,161,163,12),
            (966,150,152,1), (987,130,131,.5), (1004,109,110,.5), (1020,84,83,.5),
            (1030,59,60,.5), (1037,30,33,.5), (1040,3,8,.5)]
    layers = []
    for y, rx, rz, gap in rows:
        a = np.linspace(np.radians(gap), 2*np.pi-np.radians(gap), 88)
        crown = np.clip((y-856)/176, 0, 1)
        if tall:
            # 讓外層髮尾有分岔的空間，內層仍包住後頸。
            rx *= np.interp(y, [607,730,910], [.80,.87,1])
            rz *= np.interp(y, [607,730,910], [.90,.94,1])
        x = 24*crown + rx*np.sin(a)
        z = -26 + rz*np.cos(a)
        edge = np.clip((718-y)/100, 0, 1)
        h = y + 8*edge*np.sin(10*a)
        layers.append(np.vstack([head._xyz(x,h,z), head._xyz(.62*x,h+3,.58*z)[::-1]]))
    v, f = body._loft(layers, ribbon=True)
    from q_hair import bob_shell
    head._part(add, 'BobCut', '#542839' if tall else HAIR, [(v,f[:,::-1])], hair=True,
               skin='head' if tall else bob_shell(layers))

    if tall:
        from tall_hair import bob_locks
        bob_locks(add)
    else:
        _short_locks(add)
    _clip(add, tall)


def _short_locks(add):
    # 每束沿三次曲線掃出扁圓截面，迎光處用同一曲面上的細色帶。
    from q_hair import strand
    locks, light, skin, glint_skin = [], [], [], []
    def lock(bone, controls, width, depth, shine=False):
        def bezier(t):
            return np.column_stack(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3)) @ controls
        def surface(t, a):
            tangent = bezier(t+.001) - bezier(t-.001)
            tangent /= np.linalg.norm(tangent, axis=1)[:, None]
            lateral = np.cross(tangent, [0, 0, 1])
            lateral /= np.linalg.norm(lateral, axis=1)[:, None]
            outward = np.cross(lateral, tangent)
            size = (.021+np.sin(np.pi*t)**.65)[:, None, None]
            return bezier(t)[:,None,:] + size*(
                width*np.sin(a)[...,None]*lateral[:,None,:] +
                depth*np.cos(a)[...,None]*outward[:,None,:])
        t = np.linspace(0, 1, 30)
        locks.append(head._grid(surface(t, head._angle(24)), closed=True, caps=True))
        skin.extend(strand(bone,u) for u in t for _ in range(24))
        if shine:
            t = np.linspace(.29, .51, 10)
            glint_skin.extend(strand(bone,u) for u in t for _ in range(2))
            a = .03+np.sin(np.linspace(.10, 3.04, 10))[:,None]*np.array([[-.12,.12]])
            p = surface(t, a)
            p += .05*(p-bezier(t)[:,None,:])
            light.append(head._grid(p))

    for s in (-1, 1):
        side = 'HairBobRight' if s < 0 else 'HairBobLeft'
        lock(side, [(s*142,971,4),(s*211,889,35),(s*310,679,54),(s*161,611,34)], 38, 59)
        lock(side, [(s*160,936,-31),(s*191,845,-89),(s*332,735,0),(s*268,654,-32)], 30, 51)
        lock(side, [(s*188,872,-89),(s*237,798,-151),(s*285,637,-106),(s*197,598,-62)], 34, 48)
        lock('HairNape', [(s*60,977,-126),(s*119,861,-230),(s*206,618,-183),(s*86,600,-166)], 51, 36)
    lock('HairSweep', [(52,978,103),(-1,1084,87),(-158,955,131),(-206,788,93)], 46, 42)
    lock('HairSweep', [(43,967,112),(-12,1069,176),(-131,844,186),(-203,806,72)], 31, 32, True)
    lock('HairBangs', [(53,974,108),(6,1045,159),(-17,897,191),(-99,843,157)], 25, 29, True)
    lock(None, [(33,960,102),(104,1052,146),(135,877,176),(200,797,74)], 43, 47, True)
    lock('HairNape', [(33,1018,-32),(4,990,-251),(-202,701,-276),(-59,597,-150)], 63, 41)
    lock('HairNape', [(32,1008,-49),(123,915,-208),(145,671,-313),(6,602,-171)], 59, 45)
    lock('HairNape', [(30,1021,-43),(45,954,-219),(-110,802,-312),(71,644,-211)], 62, 39)
    head._part(add, 'BobLocks', HAIR, locks, hair=True, skin=skin)
    head._part(add, 'SpikesGlints', '#9d5365', light, hair=True, skin=glint_skin)


def _clip(add, tall):
    # +X 是角色左側。將鏤空髮夾貼在偏分較短的一邊。
    corners = np.array([[112,895], [169,920], [164,850]])
    path = []
    for i, vertex in enumerate(corners):
        for t in np.linspace(0,1,6):
            x, y = .84*vertex+.16*((1-t)**2*corners[i-1]+2*t*(1-t)*vertex+t*t*corners[(i+1)%3])
            if tall:
                # 外角跟著新瀏海往後收，背面的深色夾座貼著髮束。
                z = 180+.10*(y-890)-.28*(x-120)-.008*max(885-y,0)**2
            else:
                z = 185+.34*(y-885)-.010*(x-139)**2
            path.append((x,y,z))
    path = np.array(path+[path[0]])
    head._part(add, 'ClipEdge', '#321722', [tube(path-[0,0,5], 9, 12)])
    head._part(add, 'TriangleClip', GOLD, [tube(path, 6.7, 12)])


# 在腰部收窄，衣襬順著高腰褲向兩側打開。前開口要留出皮帶與襯衫的位置。
_BLAZER = np.array([
    (.261,.246,.154,.135), (.269,.25,.158,.132), (.299,.241,.158,.115),
    (.329,.228,.156,.098), (.364,.213,.149,.080), (.393,.201,.142,.067),
    (.414,.195,.138,.066), (.451,.192,.136,.063), (.489,.198,.136,.064),
    (.525,.21,.137,.064), (.551,.216,.132,.064), (.579,.20,.12,.068),
    (.601,.138,.101,.075), (.61,.093,.083,.074),
]).T


def _blazer(put):
    def drape(x,y,z):
        # 衣襬正面與褲管一起抬起。後中心沒有分衩，逐漸收回髖骨權重。
        if y >= .346:
            return body._trunk(x,y,z)
        influence = min(1.,abs(x)/.14)*np.interp(z,[-.124,-.02,.085],[.18,.60,1])
        leg = body._leg(x,y,z)
        thigh = ('left' if x > 0 else 'right')+'UpperLeg'
        t = influence*leg.get(thigh,0)
        return {thigh:t, 'hips':1-t}

    def cloth(name, color, shape):
        put(name, color, shape, drape, 'jacket')

    def edge(points):
        cloth('WorkwearSeam', '#39152d', tube(points, .0022))

    def surface(x,y,z):
        rx, rz = (np.interp(y, _BLAZER[0], row) for row in _BLAZER[1:3])
        return x, y, z+rz*max(0,1-abs(x/rx)**(2/body._POWER))**(body._POWER/2)

    shell = [body._jacket_row(*row) for row in _BLAZER.T]
    cloth('Blazer', JACKET, body._loft(shell, ribbon=True))
    edge(shell[0][:45])
    edge([(0,y,-rz) for y,rx,rz,gap in _BLAZER.T])
    put('Blouse','#fffafb',rings([(0,y,0,rx*.90,rz-.010)
        for y,rx,rz,gap in _BLAZER.T[4:]], n=36, power=body._POWER),body._trunk)
    put('WorkwearSkin',SKIN,rings([(0,.519,.11,.012,.022), (0,.567,.055,.066,.073),
        (0,.61,.016,.072,.082), (0,.67,0,.083,.081)]),
        lambda x,y,z: body._blend('neck','head',y,.595,.66))
    put('Placket','#c3b0b9',tube([surface(0,y,-.009) for y in _BLAZER[0,5:10]],.0017),body._trunk)
    for y in (.427,.468,.505):
        put('Placket','#c3b0b9',ellipsoid(surface(.012,y,-.009),(.004,.004,.003),12,8),body._trunk)
    for s in (-1,1):
        def project(x,y,z):
            return surface(s*x,y,z)
        edge([project(gap,y,.001) for y,rx,rz,gap in _BLAZER.T[:7]])
        lapel = [(.402,.063,.066),(.45,.06,.084),(.489,.06,.103),
                 (.54,.06,.13),(.55,.06,.092),(.56,.061,.129),
                 (.584,.066,.11),(.606,.074,.09)]
        cloth('Lapels','#804062',body._panel(lapel,project,.01,-.005))
        edge([project(x,y,.011) for y,x,r in lapel]+
             [project(x,y,.011) for y,l,x in lapel[::-1]])
        collar = [(.512,.078,.081),(.537,.032,.08),(.545,.025,.078),
                  (.562,.041,.074),(.581,.052,.072),(.603,.061,.067)]
        put('Collar','#fffafb',body._panel(collar,project,.019,-.015),body._trunk)
        put('CollarLine','#422537',tube([project(x,y,.019) for y,x,r in collar]+
            [project(r,y,.019) for y,l,r in collar[::-1]],.0019),body._trunk)
        put('CollarLine','#422537',tube([project(x,y,z) for x,y,z in
            [(0,.513,-.009),(.014,.534,-.001),(.029,.55,.011)]],.0019),body._trunk)
        pocket = [(.313,.158,.177),(.318,.112,.18),(.335,.108,.178),(.341,.11,.125)]
        cloth('Lapels','#804062',body._panel(pocket,project,.006))
        edge([project(x,y,.006) for y,x,r in pocket]+
             [project(x,y,.006) for y,l,x in pocket[::-1]]+[project(.158,.313,.006)])
        put('Buttons','#411d34',ellipsoid(project(.091,.390,.004),(.007,.007,.004)),body._trunk)


def _sleeves(put):
    # 袖摺與手臂一起收窄，腕部以前逐漸接回指骨底模。
    palette = {'Canvas': JACKET, 'Fold':'#804062', 'Crease':'#52213f',
               'Stitch':'#381929', 'PleatShade':'#52213f','PleatLight':'#804062'}

    def sleeve(name,mesh,bind):
        v,f = mesh
        v = v.copy()
        inset = np.interp(abs(v[:,0]),[.118,.235,.40,.486],[.93,.83,.81,1])
        v[:,1] = .555+(v[:,1]-.555)*inset
        v[:,2] *= inset
        color = palette.get(name,SKIN if name == 'Skin' else body._COLORS.get(name))
        put('Workwear'+name,color,(v,f),bind,'jacket' if name in palette else None)
    for s in (-1,1):
        body._sleeve(sleeve,lambda k,path,r,bind: sleeve(k,tube(path,r),bind),s)
        put('Buttons','#411d34',ellipsoid((s*.318,.554,.068),(.007,.007,.004)),body._sleeve_bind)


def _trousers(put):
    put('Waistband','#392a30',rings([(0,y,0,rx,rz) for y,rx,rz in [
        (.361,.182,.131),(.366,.192,.139),(.397,.185,.135),(.4,.178,.133)]],
        power=.79,n=36), 'hips')
    put('Buckle',GOLD,tube([(x,y,.143) for x,y in [
        (-.027,.369),(.027,.369),(.027,.394),(-.027,.394),(-.027,.369)]],.0048,10),'hips')

    def slacks(name,mesh,bind):
        if name not in ('Denim','PleatShade','PleatLight'):
            return
        v,f = mesh
        # 將褲腳撐寬，保留膝窩、臀下與胯部的原始網格連接。
        x,y,z = v.T
        bend = np.interp(y,[.064,.070,.082,.095,.109,.12,.139,.159,.181,.205,.23],
                         [1.41,1.28,1.23,1.24,1.12,1.10,1.13,1.11,1.09,1.06,1])
        x += np.sign(x)*(abs(x)-.111)*(bend-1)
        z *= .85
        y += np.interp(y,[.064,.082,.16,.325,.373],[.023,.016,0,0,.012])
        color = {'Denim':'#443940','PleatShade':'#392d33','PleatLight':'#51444b'}[name]
        put('Pants'+name,color,(v,f),bind)

    body._trousers(slacks,lambda *args:None,lambda *args,**kwargs:None)


def _shoes(put):
    for s in (-1,1):
        foot = ('left' if s>0 else 'right')+'Foot'
        def shoe(name, color, rows):
            v,f = rings([(0,y,z,rx,rz) for y,z,rx,rz in rows],power=.87)
            x,y,z = v.T
            points = head._xyz(s*(.111+.928*x+.373*z),y,.928*z-.373*x)
            put(name,color,(points,f),foot)
        # 鞋頭與鞋跟分開著地，鞋底頂點交給試鏡台逐幀取樣。
        shoe('WorkwearSole','#231c22',[(0,-.033,.022,.016),(.026,-.03,.028,.022)])
        shoe('WorkwearSole','#231c22',[(0,.058,.048,.041),(.006,.057,.051,.044),
             (.012,.052,.053,.049),(.023,.033,.055,.062),(.027,.021,.054,.071)])
        shoe('Heels','#3c3034',[(.010,.054,.052,.046),(.022,.028,.055,.074),
             (.031,.022,.056,.074),(.039,.006,.052,.059),(.054,-.014,.046,.037)])
        shoe('WorkwearSkin',SKIN,[(.025,.02,.045,.062),(.041,.015,.044,.054),
             (.063,.005,.039,.038),(.119,0,.042,.041)])


def build_character(add, tall=False):
    _face(add, tall)
    _bob(add, tall)
    groups = {}

    def put(name,color,mesh,bind,tint=None):
        v,f = mesh
        if tall and name in ('WorkwearSkin','WorkwearPalmCrease','WorkwearPalmPad','WorkwearNail'):
            v = v.copy()
            t = np.clip((np.abs(v[:,0])-.34)/.16, 0, 1)
            v[:,1] = .555 + (v[:,1]-.555)*(1-.18*t)
            v[:,2] *= 1-.14*t
        if tall and color == SKIN:
            color = '#ffdfbe'
        a,b,c = v[f].transpose(1,0,2)
        if 'Pleat' not in name and (a*np.cross(b,c)).sum()<0:
            f = f[:,::-1]
        vs,fs,skin = groups.setdefault((name,color,tint),([],[],[]))
        fs.extend(f+len(vs))
        vs.extend(v)
        skin.extend([{bind:1.}]*len(v) if isinstance(bind,str) else [bind(*p) for p in v])

    _blazer(put)
    _sleeves(put)
    _trousers(put)
    _shoes(put)
    for (name,color,tint),(v,f,skin) in groups.items():
        add(name,color,np.asarray(v),np.asarray(f),skin,tint=tint)
