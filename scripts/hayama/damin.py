"""大閔。沿用四格骨架和五官形變，頭部造型沿用 head 的千分之一 H 座標。"""

import numpy as np

import body
import head
from geometry import rings, tube


def _cheeks(points):
    p = points.copy()
    p[:, 0] *= 1 + .064*np.exp(-((p[:, 1]-.686)/.057)**2)
    return p


def _face(add):
    # 用同一形變處理靜止面與各表情終點，讓眼、唇、腮紅仍貼合厚頰。
    def sculpt(name, points):
        p = points.copy()
        x, y, z = p.T
        def front():
            return head._front(1000*x, 1000*y)[:, 2]/1000
        before = front()
        if name == 'CheekHatching':
            y -= .021
        elif name == 'Brows':
            y[:] = .878 + .91*(y-.878)
        elif name in ('Pupils', 'Sclera', 'LidBase', 'UpperLids', 'EyeGlints'):
            y[:] = .785 + .89*(y-.789)
        elif name not in ('Nose', 'NoseLine'):
            y += .084*x
        z += front()-before
        return _cheeks(p)

    def feature(name, color, vertices, faces, skin, morphs=None, tint=None):
        base = sculpt(name, vertices)
        targets = {key: sculpt(name, vertices+delta)-base for key, delta in (morphs or {}).items()}
        add(name, color, base, faces, skin, morphs=targets)

    surface = head._surface(head._angle(96), head.PROFILE[0, :, None])
    vertices, faces = head._grid(surface, closed=True, caps=True)
    add('Face', head.SKIN, _cheeks(vertices/1000), faces, 'head')
    head._ears(add)
    head._nose_and_cheeks(feature)
    head._eyes(feature)
    head._mouth(feature)


def _glasses(add):
    # 圓角矩形鏡框，框腳繞到耳廓。眼前留空以免透明鏡片遮住高光。
    frames, shine = [], []
    for s in (-1, 1):
        path = []
        for i, (u, v) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for a in np.linspace(i*np.pi/2, (i+1)*np.pi/2, 7):
                x = 78 + u*(51+v*2) + 10*np.cos(a)
                y = 785 + v*32 + 10*np.sin(a) + .024*(x-78)
                path.append((s*x, y, 190-.0009*x*x))
        frames.append(tube(path+[path[0]], 5.7, 12))
        frames.append(tube([(s*x,y,z) for x,y,z in [
            (141,810,172), (153,807,154), (180,799,110),
            (189,792,66), (190,782,11), (185,768,-39)]], 5.4, 10))
        shine.append(tube([(s*x, 830+.025*(x-78), 195-.0009*x*x)
                           for x in (32,49,69,85)], [1,1.5,1.3,.35]))
    frames.append(tube([(x,799-7*(x/16)**2,191) for x in np.linspace(-16,16,11)], 5.8, 10))
    head._part(add, 'DaminFrames', '#973d2c', frames)
    head._part(add, 'DaminRimLight', '#df8762', shine)


def _hair(add):
    a = head._angle(168)
    # 短鬢角與偏分鋸齒瀏海，側面和後腦接成一片。
    edge = np.interp(np.degrees(a),
        [-180,-135,-105,-86,-68,-55,-49,-43,-36,-34,-21.5,-19.3,-6.4,-4.3,8.6,10.7,
          23.6,25.7,38,43,49,54,67,86,105,135,180],
        [648,665,714,757,753,828,881,908,930,904,938,911,949,922,955,933,
         957,943,940,911,893,854,752,756,716,665,648])
    t = np.linspace(0,1,37)[:,None]
    cap = head._surface(a, edge+t*(1000-edge), 5+10*np.sin(np.pi*t))
    cap[...,1] += 19*t**3
    cap = np.concatenate((head._surface(a,edge+2,-2),cap))
    head._part(add, 'SpikesBase', '#49362d', [head._grid(cap,closed=True,caps='end')], hair=True)

    # 大閔前額往角色右側橫掃，兩邊髮尾向外張。所有髮束固定於頭骨。
    locks = [
        (-72, (-219,877,27),  39, 8), (-58, (-221,940,56), 47,14),
        (-43, (-195,986,62),  50,18), (-21, (-150,1025,60),54,21),
        (  4, (-86,1060,22),  59,23), ( 27, (  8,1053,12), 55,21),
        ( 43, ( 91,1031,28),  48,14), ( 49, (167,996,48),  46,17),
        ( 64, (207,940,34),   47, 9), ( 76, (217,889,-7),  34,12),
        ( 94, (188,936,-92),  50,14), (111, (167,960,-128),44,11),
        (130, (119,988,-152), 51,13), (154, ( 56,1010,-154),53,19),
        (174, (-25,1023,-142),57,20), (-159,(-102,984,-154),54,14),
        (-134,(-156,959,-137),48,19), (-108,(-198,923,-94),49,12),
        (-89, (-211,882,-72), 36,12),
    ]
    palette = {'Locks':'#49362d','Glints':'#614839','Shadows':'#34241f'}
    layers = {key:[] for key in palette}
    skins = {key:[] for key in palette}
    for angle, tip, width, bow in locks:
        root = head._surface(np.radians(angle), min(tip[1]-38,950), 5)
        head._lock(layers, skins, angle, tip, width, bow, 8, .16, root)
    for key, shapes in layers.items():
        head._part(add,'Spikes'+key,palette[key],shapes,hair=True)


def _watch(add):
    band = rings([(x,.555,0,r,r+.001) for x,r in
                  [(.444,.048),(.446,.051),(.465,.046),(.469,.042)]],axis='x')
    add('WatchBand','#302729',*band,'leftLowerArm')
    # 錶面略轉向手背和拇指之間，手臂下垂時從正面與側面都能看到。
    axis = np.array([[1,0,0],[0,.6,.8],[0,-.8,.6]])
    def detail(name, color, shape):
        v,f = shape
        add('Watch'+name,color,v@axis+[.456,.555,0],f,'leftLowerArm')
    detail('Case','#28242a',rings([(0,.041,0,.024,.024),(0,.052,0,.024,.024)]))
    detail('Dial','#f9e7c7',rings([(0,.052,0,.019,.019),(0,.054,0,.019,.019)]))
    detail('Hands','#332322',tube([(-.009,.055,-.005),(0,.055,0),(.009,.055,-.011)],.0018))


def _outfit(add):
    colors = {'Canvas':'#efb44f','Fold':'#ffc765','Stitch':'#78421e',
              'Crease':'#b77424','PleatShade':'#b77424','PleatLight':'#ffc765'}
    trousers = {'Denim':'#3f4148','PleatShade':'#302f37','PleatLight':'#53535e',
                'Stitch':'#242027','Leather':'#89583a','Sole':'#472a1c'}
    def garment(name, color, vertices, faces, skin, tint=None):
        if name.startswith('Wrench'):
            return
        key = name.removeprefix('Workwear')
        if key in ('Canvas','Fold','Stitch','Snap','Ink'):
            # 大閔只有左胸袋。按整個連通部件移除右胸袋及褲袋，保留下方布料。
            x,y,z = vertices.T
            drop = ((x<-.078)&(x>-.178)&(y>.4)&(y<.51)&(z>.055)) | ((abs(x)>.17)&(y>.18)&(y<.28))
            while True:
                boundary = drop[faces]
                crossing = boundary.any(axis=1) & ~boundary.all(axis=1)
                if not crossing.any():
                    break
                drop[faces[crossing]] = False
            faces = faces[~drop[faces].all(axis=1)]
        def piece(label, paint, group, dye=None):
            used, indices = np.unique(group,return_inverse=True)
            add(label, paint, vertices[used], indices.reshape(-1,3), [skin[i] for i in used], tint=dye)
        if key in colors and key in trousers:
            bottom = vertices[faces,1].max(axis=1)<.33
            piece('Slacks'+key,trousers[key],faces[bottom])
            faces = faces[~bottom]
        piece(name,colors.get(key,trousers.get(key,color)),faces,'jacket' if key in colors else None)
    body.build_body(garment)
    _watch(add)


def build_character(add):
    _face(add)
    _glasses(add)
    _hair(add)
    _outfit(add)
