"""四格羽山頭部。造型座標以 H 的千分之一標記，匯出時統一換算。"""

import numpy as np


SKIN = '#ffd0a2'
INK = '#150e10'

# y、半寬、最前、最後。下頰比太陽穴飽滿，後腦在下顎之前先收窄。
PROFILE = np.array([
    (608, 4, 82, 73), (610, 49, 114, 35), (615, 88, 139, -6),
    (622, 115, 156, -39), (632, 138, 167, -68), (645, 154, 173, -94),
    (660, 165, 176, -115), (680, 171, 178, -134), (700, 171, 178, -150),
    (720, 168, 176, -166), (742, 167, 173, -179), (766, 170, 171, -187),
    (795, 177, 170, -192), (823, 181, 169, -193), (852, 181, 168, -190),
    (878, 177, 165, -185), (902, 170, 159, -176), (924, 158, 147, -162),
    (945, 140, 128, -143), (962, 119, 105, -124), (976, 92, 79, -98),
    (987, 65, 52, -70), (995, 39, 29, -44), (999, 17, 10, -23),
    (1000, 1, -5, -7)
]).T


def _xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def _profile(y):
    return (np.interp(y, PROFILE[0], axis) for axis in PROFILE[1:])


def _slim_cheeks(x, y, z):
    # 保留嘴角、眉眼與後髮際。臉側和腮紅沿同一條曲線內收。
    jaw = np.interp(y, [608, 645, 680, 700, 720, 742, 766, 785],
                       [.18, .19, .18, .16, .125, .08, .025, 0])
    front = np.clip((z+135)/130, 0, 1)
    return x - np.sign(x)*np.maximum(abs(x)-64, 0)*jaw*front


def _front(x, y, depth=0):
    width, front, back = _profile(y)
    t = np.maximum(0, 1 - (np.abs(x) / width)**2.55)**(1/2.55)
    return _xyz(x, y, (front+back)/2 + (front-back)/2*t + depth)


def _surface(angle, y, extra=0):
    width, front, back = _profile(y)
    s, c = np.sin(angle), np.cos(angle)
    t = np.where(c > 0, np.maximum(0, 1 - np.abs(s)**2.55)**(1/2.55), c)
    return _xyz((width+extra)*s, y, (front+back)/2 + ((front-back)/2+extra)*t)


def _grid(p, closed=False, caps=False, flip=False):
    """每列沿第一切線，列間沿第二切線。閉環共用接縫頂點。"""
    rows, cols, _ = p.shape
    i = np.arange(rows*cols).reshape(rows, cols)
    j = np.roll(i, -1, axis=1)
    end = None if closed else -1
    a, b = i[:-1, :end].ravel(), j[:-1, :end].ravel()
    faces = [np.stack((a, b, b+cols), axis=1), np.stack((a, b+cols, a+cols), axis=1)]
    for side, ring in [('start', i[0, ::-1]), ('end', i[-1])]:
        if caps is True or caps == side:
            faces.append(np.stack((ring[0].repeat(cols-2), ring[1:-1], ring[2:]), axis=1))
    f = np.concatenate(faces)
    return p.reshape(-1, 3), f[:, ::-1] if flip else f


def _part(add, name, color, pieces, hair=False, targets=None, skin='head'):
    verts, faces = [], []
    count = 0
    for p, f in pieces:
        verts.append(p)
        faces.append(f + count)
        count += len(p)
    base = np.concatenate(verts)
    morphs = {key: (np.concatenate(arrays)-base)/1000 for key, arrays in (targets or {}).items()}
    add(name, color, base/1000, np.concatenate(faces), skin,
        morphs=morphs or None, tint='hair' if hair else None)


def _angle(n):
    return np.linspace(-np.pi, np.pi, n, endpoint=False)[None, :]


def _ears(add):
    # 耳廓沿斜向的局部平面向內翻捲，讓正、側視角都能讀出內耳。
    a = _angle(32)
    for name, color, profile in (
        ('Auricles', SKIN, [(0.03, -19), (.56, -15), (.87, -9), (1, 1),
                            (.98, 11), (.86, 21), (.71, 24), (.58, 19)]),
        ('Concha', '#f8b281', [(.58, 19), (.46, 15), (.28, 14), (.02, 14)]),
    ):
        r, d = np.array(profile).T[:, :, None]
        u, v = r*np.sin(a), r*np.cos(a)
        w = 51*u * (1+.09*v) + 6*v
        pair = [_grid(_xyz(s*(180 + .69*w + .724*d), 731 + 51*v, -29 - .724*w + .69*d),
                      closed=True, caps='end' if name == 'Concha' else 'start',
                      flip=(s > 0)) for s in (-1, 1)]
        _part(add, name, color, pair)
    u = np.linspace(-1, 1, 19)[None, :]
    v = np.array([[-1], [1]])
    w = u*22
    y = 740 + 8*u - 12*u**2 + v*(2.6 - 2*u**2)
    d = 20 + 5*u**2
    _part(add, 'EarFolds', '#6d3423',
          [_grid(_xyz(s*(180 + .69*w + .724*d), y, -29 - .724*w + .69*d),
                 flip=(s < 0)) for s in (-1, 1)])


def _nose_and_cheeks(add):
    # 從平面邊緣到鼻尖的同心環讓側面維持一個小小的凸鼻。
    a = _angle(28)
    r = np.linspace(1, .02, 10)[:, None]
    nose = _front(17*r*np.cos(a), 752 + 18*r*np.sin(a), 15*(1-r**2)**1.5 - .7)
    _part(add, 'Nose', SKIN, [_grid(nose, closed=True, caps='end')])
    u, v = np.linspace(-1, 1, 17)[:, None], np.array([[-1, 1]])
    x = -8 + 3*u*u + v*(2.3 - u*u)
    y = 752 + 10*u
    _part(add, 'NoseLine', '#633422',
          [_grid(_front(x, y, 15*np.maximum(0, 1-(x/17)**2-(u*10/18)**2)**1.5 + .6))])
    blush = []
    u = np.sin(np.linspace(-1.54, 1.54, 15))[:, None]
    for s in (-1, 1):
        for i in range(3):
            x = 101 + 13*i + (4-i)*u + 3.35*v*np.sqrt(np.minimum(1, 3*(1-u*u)))
            blush.append(_grid(_front(s*x, 742 + 9*u - i*.7, 1.1), flip=(s < 0)))
    _part(add, 'CheekHatching', '#ef805d', blush)


def _eyes(add):
    look = ('lookLeft', 'lookRight', 'lookUp', 'lookDown')
    brows = ('browLeft', 'browRight', 'browFurrow', 'browSurprise')
    half_width = 31.5

    def contour(kind, state, side):
        focus, blink, smile = state == 'focused', state == 'blink', state == 'happy'
        glint = kind == 'EyeGlints'
        u = np.sin(np.linspace(-1.56, 1.56, 15 if glint else 29))[None, :]
        v = np.linspace(0, 1, 5 if glint else 9)[:, None]
        h = np.sqrt(1-u*u)
        if kind == 'Brows':
            t = (u+1)/2
            arch = np.sin(np.pi*t)
            x = 28 + 99*t - v*(3 + 18*t**3) - 8*focus*(1-t)
            y = 845 + 30*t + 5*arch + v*(20+13*t)
            y += focus*(-22 + 10*t) + smile*(7-5*t)
            # 眉尾靠近髮際，挑眉以眉頭、眉峰為主，保留粗方的外角。
            # 專注與揚眉的位移方向相反，混合時需補回額頭弧度。
            depth = 2.35 + .6*focus
            if state == ('browLeft' if side > 0 else 'browRight'):
                y = 874 + 12*t + 10*arch + v*(22+5*t)
                depth += 2.3
            elif state == 'browFurrow':
                x -= 12*(1-t)
                y = 826 + 45*t + 4*arch + v*(22+11*t)
            elif state == 'browSurprise':
                y = 881 + 3*t + 10*arch + v*(20+6*t)
                depth += 2.3
            return x, y, depth
        x = 67 + half_width*u
        if kind == 'UpperLids':
            u = u*1.02
            x = 67 + half_width*u
            arch = np.sqrt(1 - .94*u*u)
            center = 796 + 31*arch - 3*u
            if blink:
                center = 777 + 9*u*u
            if focus:
                center = 803 + 3*u
            if smile:
                center += 3
            thickness = 3.9 if focus or blink else 1.2 + 2.9*arch
            return x, center + (2*v-1)*thickness, 3.85
        if kind in ('Sclera', 'LidBase'):
            low = 789 - 37*(1-u**2)**.39
            high = 796 + 31*h - 3*u + 3*smile
            if focus:
                high = 802 + 3*u
            y = low + v*(high-low)
            depth = 1.05 + .92*(1-u*u)*4*v*(1-v)
        else:
            # 鼻側行程短、外側長。往眼角看時略收窄，順著眼白曲面移動。
            cx, cy, rx, ry = 61, 786.5, 12.5, 26
            if state in ('lookLeft', 'lookRight'):
                outer = (state == 'lookLeft') == (side > 0)
                cx, rx, ry = (79, 12, 24) if outer else (50, 11.3, 22.7)
            elif state == 'lookUp':
                cy, ry = 801.5, 22.3
            elif state == 'lookDown':
                cy, ry = 777, 22
            elif focus:
                cy, ry = 778, 20
            if glint:
                # 兩眼共用同一入光方向，亮點隨瞳孔而非鏡射到對側。
                x = cx + rx*(.27*u - .27*side)
                y = cy + ry*(.51 + .15*h*(2*v-1))
                depth = 3.35 if not blink else 2.50
            else:
                x = cx + rx*u
                y = cy + ry*h*(2*v-1)
                depth = 2.75
        if blink:
            thickness = .16 if kind in ('Pupils', 'EyeGlints') else .4
            y = 777 + 9*((x-67)/half_width)**2 + thickness*(2*v-1)*h
        if kind == 'LidBase':
            x = x + 2*u
            y = y + 4*(2*v-1)
            depth = depth - .32 - 1.7*(u**12 + (2*v-1)**12)
        return x, y, depth

    lids = ('happy', 'focused', 'blink')
    pupils = ('focused', 'blink', *look)
    for kind, color, states in (
        ('LidBase', SKIN, lids), ('Sclera', '#fff8ef', lids),
        ('Pupils', '#140f12', pupils), ('EyeGlints', '#fff5e2', pupils),
        ('UpperLids', INK, lids), ('Brows', '#17100e', ('happy', 'focused', *brows)),
    ):
        targets = {}
        for state in (None, *states):
            pair = []
            for side in (-1, 1):
                x, y, depth = contour(kind, state, side)
                pair.append(_grid(_front(side*x, y, depth), flip=(side < 0)))
            if state is None:
                base = pair
            else:
                targets[state] = [p for p, _ in pair]
        _part(add, kind, color, base, targets=targets)


def _mouth(add, neutral=None, *, samples=49):
    # 半寬、中心高、嘴角上揚、上下開度、弧度指數、露齒與舌頭比例、噘唇量。
    # 表情和母音分開，說話時眼眉可以保留原本的情緒。
    poses = {
        None:           (52,685, 13, 0, 0,.74, 0,   0,   0),
        'mouthFocused': (43,689,-11, 0, 0,.54, 0,   0,   0),
        'mouthHappy':   (76,725,  5, 0,85,.56,.21, .61,  0),
        'aa':           (52,694,  1,23,45,.56,.19, .49,  0),
        'ih':           (61,692, 11, 5,10,.67,.70, .05,  0),
        'ou':           (20,684, -1,14,18,.49, 0,  .14,  3),
        'ee':           (58,696,  5,11,25,.66,.32, .32,  0),
        'oh':           (30,685,  0,27,32,.49,.055,.20,1.5),
    }
    if neutral:
        poses['mouthClosed'] = poses[None]
        poses[None] = neutral
    colors = [('LowerLip', INK), ('Tongue', '#f69b83'), ('TongueShade', '#e67f69'),
              ('Mouth', '#562522'), ('TeethLine', INK), ('Teeth', '#fffaf3'),
              ('UpperLip', INK), ('LipBase', SKIN)]
    t = np.sin(np.linspace(-1.54, 1.54, samples))[None,:]

    def make(state):
        width, center, lift, up, down, power, white, pink, pout = poses[state]
        x = width*t
        axis = center + lift*(1-(1-t*t)**(.54 if state == 'mouthFocused' else .88))
        if state == 'mouthFocused':
            axis += 4*t
        # 內外弧共用橫座標。圓唇的外弧延伸至嘴角，補上只畫上下唇時的缺口。
        radius = (1-t*t)**power
        rim = 1-min(.15, 3.2/width)
        opening = np.maximum(0,1-(t/rim)**2)**power
        top, bottom = axis + up*opening, axis - down*opening
        gap = top-bottom
        lip = (2.7 if down else 2.25)*(.47+.53*radius)
        # 齒列在兩側收進嘴角。舌面略偏左，暗部沿弧線向下壓。
        teeth = gap*white*np.clip(2.4*opening-.48,0,1)
        tongue = gap*pink*opening*(.96+.24*t)
        bounds = [axis-down*radius-lip, bottom, bottom+tongue*(.69-.09*t),
                  bottom+tongue, top-teeth-np.minimum(2.5,.13*teeth),
                  top-teeth, top, axis+up*radius+lip*(1.35 if down else 1)]
        # 即使閉口也留極小的間距，避免 float32 下齒列和舌面的三角形退化。
        edges = [y+i*.012 for i,y in enumerate(bounds)]
        bands = []
        for low, high in zip(edges, edges[1:]):
            y = np.linspace(low, high, 5)[:,0,:]
            # 下唇沿下巴彎折。大笑轉為噘嘴時，兩側沿弦向內收得最多。
            depth = 1.75 + .15*np.maximum(0,662-y) + .85*(x/70)**2 + 4.3*(x/76)**4
            bands.append(_front(x,y,depth+pout*(1-.56*t*t)))

        # 直接接合唇外緣到皮膚。側看時沒有浮空的唇片，膚色面也不穿過口內。
        strip = np.concatenate([bands[0]]+[band[1:] for band in bands[1:]])
        ring = np.vstack((strip[0],strip[1:-1,-1],strip[-1,::-1],strip[-2:0:-1,0]))
        px, py, _ = ring.T
        dx = 5*px/width
        dy = np.r_[-np.ones(t.size), np.zeros(len(strip)-2),
                    np.ones(t.size), np.zeros(len(strip)-2)]*5
        edge = _front(px+dx,py+dy,-1.8)
        return [_grid(band) for band in bands]+[
            _grid(np.stack((ring,edge)),closed=True,flip=True)]

    shapes = {state: make(state) for state in poses}
    for i,(name,color) in enumerate(colors):
        targets = {k: [parts[i][0]] for k,parts in shapes.items() if k is not None}
        _part(add,name,color,[shapes[None][i]],targets=targets)


def _hairline(angle):
    a = np.abs(np.degrees(angle))
    return np.interp(a, [0, 8, 22, 36, 43, 55, 72, 95, 135, 180],
                     [918, 929, 931, 927, 921, 902, 888, 875, 866, 861])


def _temple(angle):
    a = np.abs(np.degrees(angle))
    return np.interp(a, [0, 39, 47, 53, 56, 59, 66, 84, 98, 113, 128, 147, 180],
                     [935, 932, 910, 875, 846, 835, 743, 742, 714, 676, 648, 642, 635])


# Pivot and resting tip in the same millimetres as the lock profiles.
# Stiffer side locks stay close to the undercut. The crown trails the fringe.
HAIR_SPRINGS = {
    'HairFront':     ((0, 960,   90), (0, 1096, 0), 4.1, .25),
    'HairCrown':     ((0, 968,   -6), (0, 1070, -103), 2.45, .18),
    'HairBack':      ((0, 927, -148), (0, 1027, -171), 4.3, .28),
    'HairLeft':      ((135, 940, 54), (149, 1040, 3), 6.1, .36),
    'HairRight':     ((-135, 940, 54), (-158, 1040, 3), 6.1, .36),
    'HairLeftBack':  ((130, 921, -87), (126, 1018, -145), 5.0, .3),
    'HairRightBack': ((-130, 921, -87), (-126, 1018, -145), 5.0, .3),
}


def _lock(layers, skins, degrees, tip, width, bow, sweep, gleam, root=None):
    """從髮際沿弧線向上梳。迎光面、挑光、背光面使用相同邊界。"""
    angle = np.radians(degrees)
    s, c = np.sin(angle), np.cos(angle)
    normal = np.array([s, 0, c])
    across = np.array([c, 0, -s])
    start = _surface(angle, _hairline(angle) - 1, 2.5) if root is None else np.asarray(root)
    t = np.linspace(0, 1, 16)[:, None, None]
    center = start + (np.asarray(tip)-start)*t + 4*t*(1-t)*(bow*normal+sweep*across)
    if root is None:
        center += 14*np.sin(np.pi*t)**.7*(1-t)**3*normal
    # 髮根窄，前段張開，後段逐漸收尖。尖端保留極小截面，避免三角形退化。
    span = width*(.58 + .55*(1-(1-t)**7))*(1-.996*t**1.55)
    streak = np.sin(np.pi*t)**2.2
    ridge = -.27 + .24*t
    positions = [-1+0*t, -.76+.18*t, -.52+.18*t, ridge,
                 ridge + .025 + gleam*streak, .45+.13*t, .93+.04*t, 1+0*t]
    u = np.concatenate(positions, axis=1)
    # 截面在兩緣收成薄片，整束有厚度，轉到側背時也能看到弧形脊線。
    front = center + span*(u*across - .33*u**2*normal)
    back = center + span*(u*across - (1.74-1.41*u**2)*normal)
    back[:, (0, -1)] = front[:, (0, -1)]
    # Weight whole sections together so the three materials stay welded
    # through a bend. Keep the lower third and all roots on the skull.
    joint = min(HAIR_SPRINGS, key=lambda k: np.linalg.norm(np.subtract(tip, HAIR_SPRINGS[k][1])))
    amount = np.clip((t.ravel()-.36)/.64, 0, 1)
    amount = amount**2*(3-2*amount)*np.clip((center[:, 0, 1]-901)/64, 0, 1)
    weights = [{k: v for k, v in (('head', 1-w), (joint, w)) if v > 0} for w in amount]

    def strip(name, points, flip=False):
        layers[name].append(_grid(points, flip=flip))
        skins[name].extend(weight for weight in weights for _ in range(points.shape[1]))

    strip('Locks', front[:, 1:4])
    strip('Glints' if gleam else 'Locks', front[:, 3:5])
    strip('Locks', front[:, 4:7])
    strip('Shadows', front[:, :2])
    strip('Shadows', front[:, 6:])
    strip('Shadows', back, flip=True)
    for row in (0, -1):
        ring = np.concatenate((front[row], back[row, -2:0:-1]))
        if row == 0:
            ring = ring[::-1]
        k = np.arange(1, len(ring)-1)
        layers['Shadows'].append((ring, np.stack((k*0, k, k+1), axis=1)))
        skins['Shadows'].extend([weights[row]]*len(ring))


def _hair(add):
    a = _angle(144)
    low, high = _temple(a), _hairline(a)
    t = np.linspace(0, 1, 25)[:, None]
    buzz = _surface(a, low + t*(high+19-low), 3.2)
    _part(add, 'Undercut', '#9b775f', [_grid(buzz, closed=True)], hair=True)
    # 讓每列錯開半格，髮根隨後腦勺曲率轉向。
    dots = []
    rng = np.random.default_rng(365)
    for row, y in enumerate(range(655, 914, 24)):
        for j in range(-25, 25):
            angle = (j + (row%2)*.5 + rng.uniform(-.19, .19)) * np.pi/25
            if _temple(angle)+10 < y < _hairline(angle)-6:
                u = np.linspace(-1, 1, 6)[:, None]
                w = np.array([[-1, 1]]) * np.sqrt(1.03-u*u)
                theta = angle + .009*w - u*.009*np.sin(angle)
                dots.append(_grid(_surface(theta, y+rng.uniform(-4, 4)+5*u, 4.35)))
    _part(add, 'Stubble', '#51382e', dots, hair=True)
    fringe = high + 2*np.sin(21*a) - 1.5*np.cos(37*a)
    cap = _surface(a, fringe + t*(1000-fringe), 5 + np.sin(np.pi*t)*10)
    cap[..., 1] += 26*t**2
    cap = np.concatenate((_surface(a, fringe+1.5, -2), cap))
    _part(add, 'SpikesBase', '#3e2b23', [_grid(cap, closed=True, caps='end')], hair=True)

    # 髮根方位、髮尖位置、半寬、弧高、側彎、挑光寬度。冠部偏向角色右側，
    # 鬢角往後梳，較長的後髮穿插在短髮間，以免側背面出現等距平行的鋸齒。
    locks = [
        (-59, (-200, 957,   3), 39, 12, -10, 0),
        (-41, (-174,1018,  46), 52, 21,  10, .21),
        (-25, (-125,1066,  17), 55, 25,  16, .28),
        ( -6, ( -63,1093, -20), 60, 34,  17, .15),
        ( 10, (  14,1100,   2), 48, 38,  11, .22),
        ( 27, (  91,1072,  68), 54, 20,   5, .16),
        ( 43, ( 154,1025,  39), 44, 17,  -6, .25),
        ( 59, ( 186, 974,  -8), 43, 14,  -4, 0),
        ( 77, ( 205, 929, -65), 35,  9, -10, .22),
        ( 89, ( 181, 986,-101), 43, 15,  -8, .18),
        (105, ( 145,1033,-122), 54, 20, -15, .24),
        (119, ( 141, 948,-167), 38, 12,  -7, 0),
        (139, ( 100, 997,-188), 52, 18, -10, .25),
        (151, (  62,1029,-150), 57, 18, -14, .15),
        (163, (  38, 932,-219), 42, 12,   7, .14),
        (178, ( -30,1014,-164), 62, 21,  -8, .14),
        (-171,( -51, 980,-202), 51, 17, -12, 0),
        (-158,( -97,1024,-159), 59, 19, -17, .15),
        (-144,(-117, 929,-194), 42, 12,  -8, .18),
        (-129,(-146, 983,-154), 46, 21, -12, .23),
        (-113,(-179, 944,-112), 43, 14,  11, 0),
        ( -99,(-148,1017,-100), 52, 22,   6, .17),
        ( -85,(-202, 917, -45), 34,  8,   5, .22),
        ( -73,(-187, 978, -64), 42, 14,   9, .15),
        # 頂層從前往後掠，填滿兩側之間的髮冠，尖端沿後腦逐步降低。
        (  -2,(-41,1084,-104), 81, 35,  10, 0, ( -8,932, 77)),
        (   6,( 43,1047,-163), 79, 31,  -8, 0, ( 39,924, 27)),
        ( -19,(-62,1022,-181), 75, 35, -10, 0, (-27,918, 17)),
        (  74,( 31,1073, -68), 63, 27,  -4, .12, (115,925, 78)),
        (  85,(112,1041,-107), 55, 23,   0, .21, (151,922, 47)),
        (  92,(150, 986,-134), 48, 16,  -1, .14, (167,899, 15)),
        ( -68,(-74,1058, -76), 60, 31,   4, .18, (-117,924, 84)),
        ( -85,(-116,1032,-126),54, 23,   8, .14, (-146,912, 41)),
        ( -95,(-141, 984,-161),49, 19,   3, .11, (-162,902, -5)),
    ]
    palette = {'Locks': '#50392e', 'Glints': '#694936', 'Shadows': '#38251e'}
    layers = {name: [] for name in palette}
    skins = {name: [] for name in palette}
    for lock in locks:
        _lock(layers, skins, *lock)
    for name, pieces in layers.items():
        _part(add, 'Spikes'+name, palette[name], pieces, hair=True, skin=skins[name])


def build_head(add):
    y = PROFILE[0, :, None]
    _part(add, 'Face', SKIN, [_grid(_surface(_angle(96), y), closed=True, caps=True)])
    _ears(add)
    _nose_and_cheeks(add)
    _eyes(add)
    _mouth(add)
    _hair(add)
