"""正偉的方下顎、短髮與六片式棒球帽。建模座標沿用 head 的千分之一 H。"""

import numpy as np

import head
from geometry import box, ellipsoid, tube


CAP = '#415941'
HAIR = '#342724'


def _face(add):
    # 下顎在嘴角外才展平。保留嘴唇、眼窩的投影面，長身版也能沿用。
    face = head._surface(head._angle(96), head.PROFILE[0, :, None])
    x, y, z = face.transpose(2, 0, 1)
    width = np.interp(y, [608, 610, 615, 622, 632, 645, 660, 680, 700, 720],
                         [4, 54, 92, 126, 148, 153, 158, 162, 165, 168])
    old = head.PROFILE[1, :, None]
    core = np.minimum(75, .56*old)
    side = np.clip((abs(x)-core)/(old-core), 0, 1)*np.clip((720-y)/20, 0, 1)
    x += np.sign(x)*side*(width-old)
    z += side*np.interp(y, [608, 622, 645, 680], [0, 22, 8, 0])
    head._part(add, 'Face', head.SKIN, [head._grid(face, closed=True, caps=True)])

    def feature(name, color, vertices, faces, skin, morphs=None, tint=None):
        def sculpt(points):
            x, y, z = (points*1000).T
            lift = z-head._front(x, y)[:, 2]
            if name == 'Brows':
                # 眉峰比羽山低且接近水平，驚訝時也要留在帽簷下。
                t = np.clip((abs(x)-26)/102, 0, 1)
                y = 841 + .82*(y-845) - 12*t
                x *= 1.04
            elif name in ('LidBase', 'UpperLids', 'Pupils', 'EyeGlints', 'Sclera'):
                x = np.sign(x)*(67 + 1.06*(abs(x)-67))
                y = 789 + .89*(y-789) - .04*(abs(x)-67)
            elif name == 'CheekHatching':
                y -= 4
            elif name not in ('Nose', 'NoseLine'):
                y += .044*x
            return head._front(x, y, lift)/1000

        rest = sculpt(vertices)
        targets = {k: sculpt(vertices+d)-rest for k,d in (morphs or {}).items()}
        add(name, color, rest, faces, skin, morphs=targets or None)

    head._ears(add)
    head._nose_and_cheeks(feature)
    head._eyes(feature)
    head._mouth(feature)


def _hair(add):
    # 鬢角在耳前收尖，後頸留小撮鋸齒狀髮尾。帽後的調節孔下也有髮面。
    a = head._angle(180)
    edge = np.interp(abs(np.degrees(a)),
        [0, 17, 35, 44, 52, 56, 62, 69, 77, 88, 105, 116, 126, 136, 146, 154, 162, 171, 180],
        [925, 923, 919, 891, 860, 846, 768, 744, 787, 790, 767, 737, 690, 679, 641, 660, 633, 648, 640])
    t = np.linspace(0, 1, 36)[:, None]
    p = head._surface(a, edge+t*(970-edge), 5+5*np.sin(t*np.pi))
    p = np.vstack((head._surface(a, edge+2, -2), p))
    head._part(add, 'ShortHair', HAIR, [head._grid(p, closed=True)])

    # 帽簷中央探出兩撮瀏海；側邊的層次由前往後、向外翻翹。
    locks = [(-5, (-7, 885, 174), 18, 8), (4, (37, 892, 173), 19, 7)]
    for s in (-1, 1):
        for angle, x, y, z, width in [
            (57, 180, 843, 83, 19), (70, 209, 815, 11, 22),
            (83, 220, 803, -51, 29), (96, 207, 785, -89, 24),
            (112, 178, 749, -127, 27), (128, 143, 702, -140, 22),
        ]:
            locks.append((s*angle, (s*x, y, z), width, 9))
    palette = {'Locks': HAIR, 'Glints': '#513831', 'Shadows': '#231b19'}
    layers = {k: [] for k in palette}
    weights = {k: [] for k in palette}
    for angle, tip, width, bow in locks:
        root = head._surface(np.radians(angle), tip[1]+58, 4)
        head._lock(layers, weights, angle, tip, width, bow, 3, .12, root)
    for key, pieces in layers.items():
        head._part(add, 'Short'+key, palette[key], pieces)


def _crown(add):
    # 向後傾斜的帽圈漸收至頂扣，後孔由同一面向上拱出。
    a = head._angle(144)
    s, c = np.sin(a), np.cos(a)
    cut = np.sqrt(np.maximum(0, 1-((180-abs(np.degrees(a)))/19)**2))
    rows = [
        (185, 855, 60, 70), (196, 855, 60, 70), (199, 859, 60, 70),
        (201, 872, 60, 65), (202, 894, 59, 55), (200, 915, 55, 43),
        (195, 936, 48, 32), (184, 958, 40, 19), (166, 981, 29, 8),
        (142, 1000, 19, 2), (113, 1015, 12, 0), (77, 1026, 6, 0),
        (42, 1032, 2, 0), (10, 1034, 0, 0),
    ]
    radius, height, slope, rise = np.array(rows).T[:, :, None]
    dome = head._xyz(radius*s, height+slope*c+rise*cut,
                     (radius+4)*c-10+10*np.maximum(c,0)*s*s)
    # 內沿收進前額，避免反面描邊透過帽帶下緣。
    front = np.maximum(c[0],0)**2
    dome[0,:,2] -= 40*front
    dome[0,:,1] += 8*front
    head._part(add, 'CapCrown', CAP, [head._grid(dome, closed=True, caps='end')], hair=True)
    head._part(add, 'CapButton', '#374c36',
               [ellipsoid((0,1034,-10), (13,7,13), n=24)], hair=True)

    seams = [tube(np.vstack((dome[2],dome[2,0])), 1.8)]
    for i in range(0, 144, 24):
        seams.append(tube(dome[2:, i], 1.25))
    head._part(add, 'CapSeams', '#2b3d2e', seams, hair=True)
    a = np.linspace(-.36, .36, 32)
    strap = head._xyz(199*np.sin(a), 810+np.array([[-12],[12]]), -10-203*np.cos(a))
    head._part(add, 'CapStrap', '#354936', [head._grid(strap, flip=True)], hair=True)
    loop = [box((40,y,0), (30,4,7)) for y in (796,824)]
    loop += [box((x,810,0), (4,26,7)) for x in (27,53)]
    for v,_ in loop:
        v[:,2] -= 10+203*np.sqrt(1-(v[:,0]/199)**2)
    head._part(add, 'CapBuckle', '#a29472', loop)


def _visor(add):
    # 簷面沿前額彎曲，越靠兩側越窄。讓上下兩層共用一個有厚度的包邊。
    u = np.sin(np.linspace(-1.47,1.47,73))[None,:]
    t = np.linspace(0,1,17)[:,None]
    reach = np.sqrt(1-u*u)
    top = head._xyz(163*u + 10*t*u, 927-32*u*u+29*t*reach+3*np.sin(t*np.pi),
                    133-43*u*u+t*(125*reach+20+23*reach**2))
    bottom = top-[0,11,0]
    head._part(add, 'CapVisor', '#496449', [head._grid(top,flip=True)], hair=True)
    head._part(add, 'CapUnder', '#2d432e', [head._grid(bottom)], hair=True)
    edge = np.concatenate((top[0],top[1:,-1],top[-1,-2::-1],top[-2:0:-1,0]))
    band = np.stack((edge-[0,11,0],edge))
    head._part(add, 'CapBand', '#364c37', [head._grid(band,closed=True,flip=True)], hair=True)
    stitches = [tube(row[3:-3]+[0,.6,0], .84, n=6) for row in top[-3:-1]]
    head._part(add, 'CapStitches', '#6d805c', stitches, hair=True)


def build_head(add):
    _face(add)
    _hair(add)
    _crown(add)
    _visor(add)
