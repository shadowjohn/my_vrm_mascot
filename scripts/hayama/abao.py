"""原味四格阿寶。頭髮、耳飾和辮子沿用 head 的千分之一 H 座標。"""

import numpy as np

import body
import head
from geometry import _curve, _frame, _loft, ellipsoid, rings, tube


SILVER = '#aaaab7'
NAVY = '#273449'
ORANGE = '#e98132'


def _face(add, tall=False):
    ear_inset = 11
    # 同步改造所有形變終點。沿臉部曲面拉長眼尾，保留瞳孔及高光的深度。
    def sculpt(name, points):
        x, y, z = (1000*points).T
        if name not in ('Face', 'Auricles', 'Concha', 'EarFolds'):
            lift = z - head._front(x, y)[:, 2]
            if name == 'Brows':
                u = np.clip((abs(x)-26)/98, 0, 1)
                arch = np.sin(np.pi*u)
                y = 847 + .59*(y-847) + 14*arch - 12*u**3 + np.where(x > 0, 5, 0)
                y += (y-864)*(arch-1)*.46
                x *= .93
            elif name in ('Sclera', 'LidBase', 'UpperLids', 'Pupils', 'EyeGlints'):
                u = (abs(x)-67)/31.5
                y_scale = .92 if tall and name in ('Pupils', 'EyeGlints') else .81
                y = 789 + y_scale*(y-789) + 6*u
                if tall and name in ('Pupils', 'EyeGlints'):
                    u *= 1.14
                x = np.sign(x)*(71+42*u)
                if name == 'UpperLids':
                    # 拉出一小筆上揚睫毛，跟著眼皮一起眨動。
                    wing = np.clip((u-.91)/.11, 0, 1)**2
                    x += np.sign(x)*12*wing
                    y += 19*wing
                    spread = np.broadcast_to(np.linspace(-2,2,9)[None,:,None], y.reshape(2,9,-1).shape)
                    y += spread.ravel()*(1-wing)
                    lift += 1
            elif name == 'CheekHatching':
                y -= 8
            elif name not in ('Nose', 'NoseLine'):
                x *= .84
                y += .044*x
            z = head._front(x, y, lift)[:,2]
        if tall:
            t_oval = np.clip((764-y)/156, 0, 1)
            x *= 1 - .34*(t_oval**1.62)
            if name not in ('Auricles', 'Concha', 'EarFolds'):
                front = np.clip((z+60)/150, 0, 1)
                z = z - 4.2*(t_oval**2)*front
        else:
            taper = np.interp(y, [608,622,645,676,720,775], [.68,.78,.85,.925,.97,1])
            x *= taper
        if name in ('Auricles', 'Concha', 'EarFolds'):
            x -= np.sign(x)*ear_inset
        else:
            x = head._slim_cheeks(x, y, z)
        return head._xyz(x, y, z)/1000

    def adapt(name, color, vertices, faces, skin, morphs=None, tint=None):
        base = sculpt(name, vertices)
        targets = {k: sculpt(name, vertices+d)-base for k,d in (morphs or {}).items()}
        if tall:
            color = {
                'Face': '#ffdfc0', 'Auricles': '#ffdfc0', 'Nose': '#ffdfc0',
                'NoseLine': '#b87660', 'Brows': '#524d5a',
                'Pupils': '#ffffff', 'Sclera': '#fffbf6', 'EyeGlints': '#fffef9',
                'CheekHatching': '#f29ca8', 'UpperLids': '#2c222a',
                'LipBase': '#f7b9a4',
            }.get(name, color)
        else:
            color = '#312329' if name == 'Brows' else color
        add(name, color, base, faces, skin, morphs=targets)

    p = head._surface(head._angle(96), head.PROFILE[0, :, None])
    head._part(adapt, 'Face', head.SKIN, [head._grid(p, closed=True, caps=True)])
    head._ears(adapt)
    head._nose_and_cheeks(adapt)
    head._eyes(adapt)
    head._mouth(adapt)
    for name, color, x, y, z, r in (
        ('StudRims', '#824123', 180, 695, -8, 10.2),
        ('GoldStuds', '#f4ad2d', 181, 695, -5, 9),
        ('StudGleam', '#fff1ac', 181, 699, 2, 3),
    ):
        head._part(add, name, color, [ellipsoid((s*(x-ear_inset),y,z), (r,r,r)) for s in (-1,1)])


def _lock(rows, glints=None, wrap=False):
    curve = _curve(rows)
    path = curve[:,:3]
    side, normal = _frame(path, path-[0,827,-6] if wrap else (0,0,1))
    width = side * curve[:,3,None]
    depth = normal * curve[:,4,None]
    if glints is not None:
        for start, end, offset, amount in glints[1]:
            section = slice(start, end+1)
            t = np.linspace(0,1,end-start+1)[:,None,None]
            a = offset+.24*t + amount*np.sin(.06+3*t)**.65*np.array([[[-1.],[1.]]])
            band = path[section,None] + width[section,None]*a
            band += depth[section,None]*np.sqrt(1-a*a) + .9*normal[section,None]
            glints[0].append(head._grid(band))
    angle = head._angle(24).T
    return _loft(path[:,None]+width[:,None]*np.cos(angle)+depth[:,None]*np.sin(angle))


def _hair(add, tall):
    a = head._angle(156)
    edge = np.interp(np.degrees(a),
        [-180,-146,-102,-92,-76,-63,-52,-36,-19,1,16,25,39,52,64,74,91,110,142,180],
        [655,664,738,770,767,777,856,897,935,960,958,939,898,869,758,765,779,730,653,655])
    if tall:
        # 把平直的鬢角收到瀏海下，留出耳朵上緣。
        angle = abs(np.degrees(a))
        edge = np.where((angle>52)&(angle<94),
                        np.interp(angle,[52,63,73,83,94],[864,819,802,789,768]),edge)
    t = np.linspace(0,1,39)[:,None]
    y = edge+t*(1000-edge)
    # 側後髮的稜線向左後方髮根收束，髮際藏入頭皮。
    back = (1-np.cos(a))/2
    arc = a-t*.55+.13*np.sin(np.pi*t)
    volume = (9+back*14 + (12+4*np.cos(10*arc))*np.sin(np.pi*t))*(1-t**6)
    cap = head._surface(a, y, volume)
    cap[...,1] += 24*t**2
    cap = np.concatenate((head._surface(a,edge+11,-10),cap))
    crown = '#9d98a3' if tall else '#9c9ba9'
    head._part(add,'SilverCrown',crown,[head._grid(cap,closed=True,caps='end')],hair=True)

    if tall:
        from tall_hair import silver_fringe
        silver_fringe(add)
    else:
        _short_fringe(add)

    # 從側髮繞過後腦，在左耳下方交疊收束，遮住三股辮的起點。
    gathered = [
        _lock([(35,991,92,13,8),(-63,1000,55,38,15),(-141,968,24,49,16),
               (-195,905,-20,51,17),(-185,847,-105,50,17),(-116,801,-181,49,18),
               (-20,769,-208,40,15),(63,731,-183,36,16),(123,686,-127,12,10)],wrap=True),
        _lock([(66,977,94,14,10),(137,955,78,37,18),(191,913,16,45,17),
               (209,864,-49,46,16),(187,805,-108,45,17),(151,752,-136,40,18),
               (109,700,-155,21,11)],wrap=True),
        _lock([(-158,829,100,13,9),(-194,827,31,35,12),(-191,793,-51,38,17),
               (-142,750,-137,43,16),(-55,705,-173,39,17),(46,686,-156,36,19),
               (116,663,-114,24,14),(143,657,-91,8,7)],wrap=True),
        _lock([(64,1003,16,14,9),(22,1005,-81,43,19),(-5,966,-154,59,18),
               (9,905,-202,65,21),(63,819,-216,60,24),(107,742,-180,45,25),
               (132,702,-154,39,26),(147,674,-128,27,15)],wrap=True),
    ]
    head._part(add,'GatheredHair','#a3a1ae',gathered,hair=True)


def _short_fringe(add):
    from q_hair import silver_weights, strand
    # 額前主束向角色右邊掠過眉梢。另一側露出耳釘和側辮。
    highlights = []
    streaks = [(14,20,-.34,.19),(16,20,.06,.12),(18,21,.36,.07)]
    fringe = [
        _lock([(49,958,114,7,8),(37,986,130,25,22),(-8,990,145,47,35),
               (-66,955,154,53,36),(-124,899,147,44,35),(-189,845,113,35,32),
               (-213,794,85,24,25),(-207,748,60,14,17),(-184,722,49,1,2)],
              (highlights,streaks)),
        _lock([(41,953,139,6,5),(20,973,154,19,13),(-9,955,174,25,22),
               (-34,911,179,21,20),(-60,865,172,13,14),(-92,839,166,1,1)]),
        _lock([(29,960,121,8,8),(67,967,136,33,26),(117,935,136,43,30),
               (158,885,117,43,29),(188,846,82,31,26),(193,800,59,16,18),
               (178,770,51,1,1)], (highlights,[(9,13,.11,.18),(11,15,-.25,.095)])),
    ]
    head._part(add,'SilverFringe',SILVER,fringe,hair=True,
               skin=silver_weights(fringe, ['HairSweep', 'HairBangs', None]))
    sides = [
        _lock([(-26,983,78,28,24),(-105,968,103,37,33),(-161,916,98,45,32),
               (-200,866,87,38,33),(-238,821,68,20,21),(-249,781,57,10,13),
               (-241,755,43,1,1)]),
        _lock([(55,977,95,17,12),(106,966,98,36,33),(166,922,80,39,33),
               (203,879,62,22,25),(225,866,61,10,12),(246,874,48,1,1)]),
    ]
    head._part(add,'SilverWaves','#92919e',sides,hair=True,
               skin=silver_weights(sides, ['HairCurl','HairFlick']))
    # Match the three highlight ribbons to the same rings as their parent lock.
    last_ring = (len(fringe[0][0])-2)//24 - 1
    shine = [strand('HairSweep', row/last_ring) for first,last,_,_ in streaks
             for row in range(first,last+1) for _ in range(2)]
    shine.extend([{'head': 1.}]*sum(len(p) for p,_ in highlights[len(streaks):]))
    head._part(add,'SpikesGlints','#ddd9dc',highlights,hair=True,skin=shine)


def _short_braid(add):
    # 從左後腦繞過肩膀。三束各錯開三分之一週，穿過中央時輪流在外層。
    # Keep the plaits on the outside of the jaw as the head turns over
    # the stationary shoulder. The front lock returns to the original tie.
    curve = _curve([(113,734,-121,23),(172,663,-127,25),(219,627,-61,24),
                    (237,620,27,22),(201,619,134,22),(150,580,168,24),
                    (140,534,175,21),(143,487,174,14)], steps=14)
    path = curve[:,:3]
    normal, across = _frame(path,(1,0,0))
    size = curve[:,3,None]
    plaits = []
    weights = []
    for i in range(3):
        phase = np.linspace(0,5*np.pi,len(path))[:,None] + i*2*np.pi/3
        center = path + size*(np.cos(phase)*across + .57*np.sin(2*phase)*normal)
        points, faces = tube(center, .94*size[:,0], 16)
        plaits.append((points, faces))
        # 髮根跟隨頭骨，繞肩後由胸部帶動，轉頭時辮尾不會穿過領口。
        for x,y,z in points:
            base = body._blend('chest','head', y-.36*z, 610,740)
            # Preserve the original scalp contribution used by q_face.apply.
            w = base.pop('chest', 0.)
            if w:
                swing = body._blend('chest','HairBraid', 621-y, 0, 111)
                base.update({bone: w*a for bone,a in swing.items()})
            weights.append(base)
    head._part(add,'SideBraid','#a09ca8',plaits,hair=True,skin=weights)


def _tie_and_tail(add):
    tie = rings([(144,y,175,r,.82*r) for y,r in [(472,23),(475,29),(488,30),(492,24)]])
    head._part(add,'OrangeTie',ORANGE,[tie],skin='HairBraid')
    tail = [_lock([(144,477,174,17,15),(141,458,177,29,21),(147,431,178,28,21),
                   (166,414,179,17,14),(194,412,180,8,7),(209,422,181,1,1)]),
            _lock([(138,466,175,11,9),(123,447,176,16,14),(126,421,177,14,11),
                   (138,406,176,8,6),(155,399,176,1,1)])]
    # 髮圈下緣留一段固定長度，末梢才跟隨第二節。
    skin = [body._blend('HairTassel','HairBraid',y,413,465)
            for points,_ in tail for x,y,z in points]
    head._part(add,'BraidTail',SILVER,tail,hair=True,skin=skin)


def _pouch(add):
    # 包身與包蓋共用右髖的局部坐標，避開手臂和大腿前面的活動範圍。
    basis = np.array([[.8,0,.6],[0,1,0],[-.6,0,.8]])
    def part(name, color, mesh):
        points, faces = mesh
        add(name,color,points@basis+[-.184,.335,.134],faces,'hips')
    part('ToolPouch',ORANGE,rings([(0,y,0,w,d) for y,w,d in [
        (-.054,.045,.020),(-.050,.055,.028),(-.042,.061,.032),
        (.032,.061,.032),(.048,.056,.029),(.051,.048,.025)]], power=.43))
    part('PouchFlap','#f69940',rings([(0,y,z,w,d) for y,z,w,d in [
        (.004,.033,.046,.004),(.009,.032,.060,.006),(.017,.030,.063,.009),
        (.043,.023,.062,.015),(.054,.005,.060,.029),(.057,.003,.051,.025)]],power=.44))
    part('PouchClasp','#4b332e',rings([(0,y,.039,w,.006) for y,w in [
        (-.016,.010),(-.014,.014),(.021,.014),(.023,.010)]],power=.42))
    part('PouchRivet','#ffd898',ellipsoid((0,.007,.045),(.005,.005,.002)))
    part('FlapPiping','#994016',tube([(-.061,.036,.028),(-.060,.014,.031),(-.050,.006,.036),
            (0,.005,.037),(.050,.006,.036),(.060,.014,.031),(.061,.036,.028)],.0023))


def _boot_trim(add, s, side):
    # 與工作鞋相同的外八角，鞋面補片與鞋底的止滑刻紋全由腳掌帶動。
    def place(x,y,z):
        return (s*(.111+.938*x+.347*z),y,.938*z-.347*x)

    p,f = rings([(0,.036,.024,.074,.084),(0,.040,.024,.073,.083),
                 (0,.049,.018,.070,.080),(0,.059,.012,.067,.069)],power=.75)
    p[:,1] -= .016*np.clip((p[:,2]-.039)/.044,0,1)
    p[:,2] -= .005
    add(side+'LeatherBand','#76594e',np.array([place(*v) for v in p]),
        f if s > 0 else f[:,::-1],side+'Foot')

    cuts = []
    for t in np.linspace(-1.46,1.46,8):
        x = .074*np.sign(t)*abs(np.sin(t))**.75
        z = .024+.085*np.cos(t)**.75
        cuts.append(tube([place(x,.002,z),place(x,.013,z)],[.0032,.0022]))
    points, faces = zip(*cuts)
    add(side+'Tread','#120f15',np.concatenate(points),
        np.concatenate([f+i*len(points[0]) for i,f in enumerate(faces)]),side+'Foot')


def _outfit(add, tall=False):
    shell = {'Canvas':NAVY, 'Fold':'#394966', 'Crease':'#1a2232',
             'Stitch':'#10101a', 'PleatShade':'#1b2132', 'PleatLight':'#405570'}
    cargo = {'Denim':'#4a4247', 'Fold':'#605156', 'Canvas':'#50474a',
             'Stitch':'#261e23', 'PleatShade':'#322a30', 'PleatLight':'#625259',
             'Sole':'#302529', 'Leather':'#dec7b0'}

    def garment(name, color, vertices, faces, skin, tint=None):
        if name.startswith('Wrench'):
            return
        key = name.removeprefix('Workwear')
        if tall and key in ('Skin', 'PalmCrease', 'PalmPad', 'Nail'):
            vertices = vertices.copy()
            t = np.clip((np.abs(vertices[:,0])-.34)/.16, 0, 1)
            vertices[:,1] = .555 + (vertices[:,1]-.555)*(1-.18*t)
            vertices[:,2] *= 1-.14*t
        if tall and key == 'Skin':
            color = '#ffdfc0'

        def piece(label, paint, group, dye=None):
            used, indices = np.unique(group,return_inverse=True)
            add(label,paint,vertices[used],indices.reshape(-1,3),[skin[i] for i in used],tint=dye)

        if key == 'Stitch':
            fly = (abs(vertices[:,0])<.004)&(vertices[:,1]<.35)
            faces = faces[~fly[faces].all(axis=1)]
        bottom = vertices[faces,1].max(axis=1) < .33
        if key == 'Sole':
            # 原工作服以鞋底材質畫皮帶，橘腰帶另作一層。
            faces = faces[bottom]
        elif key == 'Snap':
            faces = faces[abs(vertices[faces,0]).max(axis=1) > .04]
        elif key in shell and key in cargo:
            piece('Pants'+key,cargo[key],faces[bottom])
            faces = faces[~bottom]
        if key in shell or key in ('Snap','Ink'):
            # 縮短外套與裾邊五金，橘色腰帶整圈露出，避免穿破兩側衣襬。
            y = vertices[:,1]
            hem = (y>.331)&(y<.412)
            y[hem] += .032*(.412-y[hem])/.073
            if tall:
                # Relax the denim jacket slightly open at the hem & collar to match 2D 長身.webp.
                flare = np.clip((.51-y)/.16, 0, 1) * np.clip((vertices[:,2]+.02)/.14, 0, 1)
                mask = y >= .33
                vertices[mask,0] += np.sign(vertices[mask,0])*.011*flare[mask]
                vertices[mask,2] += .008*flare[mask]
                collar = np.clip((y-.555)/.045, 0, 1) * np.clip((.13-np.abs(vertices[:,0]))/.06, 0, 1)
                y[mask] -= .014*collar[mask]
                front_c = collar * np.clip(vertices[:,2]/.10, 0, 1)
                vertices[mask,2] += .007*front_c[mask]
        piece(name,shell.get(key,cargo.get(key,color)),faces,'jacket' if key in shell else None)

    body.build_body(garment)
    belt = rings([(0,y,0,w,d) for y,w,d in [
        (.33,.213,.148),(.334,.218,.154),(.364,.218,.154),(.371,.21,.15)]], n=36,power=.76)
    add('UtilityBelt',ORANGE,*belt,'hips')
    buckle = [(-.032,.333,.164),(.032,.333,.164),(.032,.365,.164),
              (-.032,.365,.164),(-.032,.333,.164)]
    add('BeltBuckle','#e9d9b8',*tube(buckle,.005,10),'hips')
    add('BuckleInset','#71442c',*rings([(0,y,.161,.026,.004) for y in (.337,.361)],power=.42),'hips')
    for s, side in ((-1,'right'),(1,'left')):
        loop = rings([(s*.083,y,.156,.011,.01) for y in (.326,.372)],power=.56)
        add(side+'BeltLoop','#cb6120',*loop,'hips')
        _boot_trim(add,s,side)
    _pouch(add)


def build_character(add, tall=False):
    _face(add, tall)
    _hair(add, tall)
    if tall:
        from tall_hair import shoulder_braid
        shoulder_braid(add)
    else:
        _short_braid(add)
    _tie_and_tail(add)
    _outfit(add, tall)
