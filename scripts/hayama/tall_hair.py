"""長身四格的偏分髮束。控制點沿用頭模的千分之一 H，末兩欄為半寬、半厚。"""
import numpy as np

from body import _blend
from geometry import _curve, _frame
from head import _angle, _grid
from tall_face import _png


# 同一個點用於辮身末端、髮圈中心及第二節彈性骨，避免改衣服時三者分離。
BRAID_TIE = (176,254,336)


# 父骨、沿髮束的各個旋轉節點（名稱、中心、剛度、阻尼）、末端。
# 辮身從肩膀前方開始擺動，第二節在髮圈處，兩節共用一條 VRM 彈性骨鏈。
SPRINGS = {
    'mswei': [
        ('head', [('HairBangs', (-22,948,183), 2.45,.08)], (-108,830,166)),
        ('head', [('HairSweep', (-136,909,151), 2.8,.095)], (-208,761,89)),
        ('head', [('HairBobRight', (-224,825,30), 1.55,.075)], (-225,623,16)),
        ('head', [('HairBobLeft', (224,825,30), 1.7,.08)], (225,633,16)),
        ('head', [('HairFlipRight', (-246,799,38), 1.12,.068)], (-307,642,10)),
        ('head', [('HairFlipLeft', (246,808,38), 1.24,.066)], (307,660,10)),
        ('head', [('HairNape', (0,815,-211), 2.1,.096)], (0,604,-154)),
    ],
    'abao': [
        ('head', [('HairBangs', (-10,963,181), 2.65,.072)], (-86,841,171)),
        ('head', [('HairSweep', (-173,864,140), 2.25,.085)], (-179,705,61)),
        ('head', [('HairCurl', (-204,875,97), 1.35,.07)], (-256,749,69)),
        ('head', [('HairFlick', (148,946,95), 1.55,.075)], (263,886,66)),
        ('chest', [('HairBraid', (186,483,201), 1.14,.08),
                   ('HairTassel', BRAID_TIE, 1.52,.09)], (207,116,351)),
    ],
}


def protect_braid(extension, chest):
    # 沿胸骨局部空間的左衣襟分成肩線、胸前兩段，髮圈可沿斜面向外滑。
    seam = [[.054,.058,.016], [.054,.000,.053], [.054,-.055,.058]]
    extension['colliders'] = [
        {'node':chest, 'shape':{'capsule':{'offset':a, 'tail':b, 'radius':.050}}}
        for a,b in zip(seam,seam[1:])]
    extension['colliderGroups'] = [{'name':'Jacket', 'colliders':[0,1]}]
    braid = next(s for s in extension['springs'] if s['name']=='HairBraid')
    braid['colliderGroups'] = [0]
    braid['joints'][0]['hitRadius'] = .011
    braid['joints'][1]['hitRadius'] = .012


def _paint(silver, glints):
    # Silky strand depth and curved angel-ring sheen (cool silver-platinum or burgundy-rose).
    t, x = (np.mgrid[:192,:160]+.5)/np.array([192,160])[:,None,None]
    x = (x-.5)/.47
    t = (t-.025)/.95
    strand = .09*np.sin(x*16 + .25*np.sin(t*6)) + .042*np.sin(x*36 + .8)
    shade = .58 + strand - .22*x**4 - .17*np.clip((t-.66)/.34, 0, 1) - .18*np.exp(-((t-.05)/.13)**2)
    tint_body = np.array([.95, .94, 1.00]) if silver else np.array([1.00, .82, .88])
    base = np.clip(shade, .26, .80)[...,None]*tint_body
    if not glints:
        return _png(base)
    arc = t - .37 - .052*x*x
    tiles = [base]
    cream = np.array([.98, .98, 1.00]) if silver else np.array([1.00, .86, .91])
    for sign in (1, -1):
        u = x*sign + arc*1.8
        band = np.exp(-(arc/.074)**2)*np.clip(1-.88*u*u, 0, 1)
        sheen = np.exp(-((arc-.008)/.028)**2)*(.58+.42*np.cos(u*8.5))*np.clip(1-.78*u*u, 0, 1)
        lower = np.exp(-((t-.68)/.055)**2)*np.clip(1-x*x, 0, 1)*.18
        glow = np.clip(.40*band + .56*sheen + lower, 0, .85)
        tiles.append(base*(1-glow[...,None]) + cream*glow[...,None])
    return _png(np.hstack(tiles))


def _painted_hair(add, name, color, pieces, uv, paint, skin='head'):
    vertices, faces = zip(*pieces)
    offsets = np.cumsum([0]+[len(v) for v in vertices[:-1]])
    indices = np.concatenate([f+offset for f,offset in zip(faces,offsets)])
    add(name,color,np.concatenate(vertices)/1000,indices,skin,tint='hair',
        pigment=(np.concatenate(uv),paint))


def _progress(path):
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    return length/length[-1]


def _locks(add, name, color, guides, bindings, silver=False, *, sides=24, steps=5):
    # Each guide selects an outward vector and a signed highlight position.
    # Measure along the curve so highlights keep their width through a bend.
    painted = any(flash for _,flash,_ in guides)
    charts = 3 if painted else 1
    pieces, uv, weights = [], [], []
    angle = _angle(sides)
    for (outward,flash,rows), binding in zip(guides,bindings,strict=True):
        curve = _curve(rows, steps=steps)
        path = curve[:,:3]
        side, normal = _frame(path,outward)
        width = side*curve[:,3,None]
        depth = normal*curve[:,4,None]
        p = path[:,None]+width[:,None]*np.cos(angle)[...,None]+depth[:,None]*np.sin(angle)[...,None]
        pieces.append(_grid(p, closed=True, caps=True))
        t = _progress(path)
        # 髮根和夾住的髮束留在頭骨。每圈共用權重，亮面跟著同一曲面彎曲。
        for distance in t:
            if binding:
                joint, start, strength = binding
                blend = _blend('head',joint,distance,start,1.)
                w = strength*blend.get(joint,0.)
                row = {'head':1-w, joint:w}
            else:
                row = {'head':1.}
            weights.extend([row]*angle.size)
        if flash:
            t = np.interp(t,[0,abs(flash),1],[0,.4,1])
        tile = 0 if not flash else 1 if flash>0 else 2
        u = (tile+.5+.47*np.cos(angle))/charts
        uv.append(np.column_stack((np.tile(u[0],len(t)),np.repeat(.025+.95*t,angle.size))))
    _painted_hair(add,name,color,pieces,uv,_paint(silver,painted),weights)


FRONT = (0,0,1)
BACK = (0,0,-1)


def bob_locks(add):
    # 魏小姐。偏分處有兩個高低不同的髮峰，小束跨過眉尾，另一側留出髮夾。
    fringe = [
        (FRONT,.48,[(55,967,91,8,8),(23,1009,110,31,31),(-29,1006,144,45,32),
                    (-89,973,155,53,35),(-137,912,153,51,36),(-173,851,133,39,31),
                    (-203,807,106,22,21),(-208,761,89,1,1)]),
        (FRONT,-.58,[(48,955,110,6,6),(23,982,158,20,17),(-13,954,181,27,23),
                     (-40,902,195,25,18),(-66,863,190,16,13),(-108,830,166,1,1)]),
        (FRONT,-.44,[(22,958,95,7,8),(71,996,126,35,27),(114,968,135,40,31),
                     (144,918,136,38,29),(169,865,121,33,27),(205,825,92,24,22),
                     (222,783,65,1,1)]),
        (FRONT,0,[(42,960,100,6,6),(78,948,145,15,12),(110,901,160,18,12),
                  (144,865,143,14,13),(187,838,111,1,1)]),
    ]
    _locks(add,'BobLocks','#944156',fringe,[
        ('HairSweep',.49,.78), ('HairBangs',.32,.84), None, None])

    # 三段髮尾分別向內收、繞耳、向外掠過。最外束留出可見的負空間。
    ends, bindings = [], []
    for s in (-1,1):
        d = 9*s
        side = 'Left' if s>0 else 'Right'
        bob = 'HairBob'+side
        bindings.extend([(bob,.48,.58), (bob,.42,.92), ('HairFlip'+side,.33,1.),
                         (bob,.44,.84), ('HairNape',.44,.8)])
        ends.extend([
            ((s*.38,0,1),0,[(s*77,958,77,8,8),(s*175,907,101,36,30),
                (s*210,827,81,36,37),(s*232,752,70,32,36),(s*222,678,63,31,27),
                (s*183,630,54,21,17),(s*130,617,47,1,1)]),
            ((s*.32,0,1),0,[(s*61,982,32,15,20),(s*174,924,45,43,41),
                (s*208,852,45,45,48),(s*246,769+d,33,37,40),(s*260,704+d,26,30,35),
                (s*245,649+d,29,20,25),(s*204,614+d,27,1,1)]),
            (FRONT,0,[(s*140,910,21,9,12),(s*208,851,34,27,34),
                (s*252,794+d,38,30,32),(s*302,741+d,29,24,26),
                (s*321,694+d,18,14,16),(s*307,651+d,10,1,1)]),
            ((s,0,-.45),0,[(s*75,988,-75,18,21),(s*155,929,-99,52,37),
                (s*212,826,-94,57,40),(s*248,729,-77,54,37),
                (s*228,647,-61,41,29),(s*173,608,-43,1,1)]),
            (BACK,0,[(24,1016,-38,14,16),(s*76,961,-163,63,34),
                (s*138,858,-202,65,40),(s*157,731,-211,69,38),
                (s*130,646,-196,51,36),(s*76,605,-139,1,1)]),
        ])
    ends.append((BACK,0,[(23,1011,-40,13,14),(9,962,-174,58,30),(-17,837,-240,71,36),
                         (-25,701,-245,73,33),(7,629,-211,42,26),(61,599,-164,1,1)]))
    bindings.append(('HairNape',.43,.95))
    _locks(add,'BobEnds','#86364b',ends,bindings)


def silver_fringe(add):
    # 阿寶。長側翻過耳朵，短側順著分線往外翹，避免把兩側做成鏡像。
    fringe = [
        (FRONT,.43,[(52,960,91,9,7),(26,1005,103,29,36),(-21,1008,133,45,42),
                    (-83,970,159,54,39),(-140,903,161,50,33),(-190,846,128,37,31),
                    (-220,789,103,27,24),(-216,738,86,17,17),(-179,705,61,1,1)]),
        (FRONT,0,[(42,962,113,5,6),(17,984,154,17,16),(-11,963,181,23,20),
                  (-32,910,193,21,17),(-51,869,188,14,12),(-86,841,171,1,1)]),
        (FRONT,-.49,[(31,950,111,9,8),(73,981,133,29,27),(119,953,144,41,30),
                     (154,908,134,41,27),(179,867,114,35,25),(194,826,91,20,18),
                     (174,790,65,1,1)]),
        (FRONT,0,[(30,951,111,6,9),(75,938,157,16,15),(111,889,157,20,14),
                  (156,850,131,16,13),(184,818,104,1,1)]),
        ((.5,0,1),0,[(172,874,69,5,6),(181,828,78,24,23),(181,802,72,18,17),
                     (166,771,74,1,1)]),
    ]
    _locks(add,'SilverFringe','#d7d4de',fringe,[
        ('HairSweep',.55,.86), ('HairBangs',.33,.85), None, None, None],silver=True)
    sides = [
        (FRONT,.37,[(-10,994,47,12,21),(-101,975,84,39,38),(-168,923,105,45,39),
                    (-211,871,97,39,37),(-255,827,86,26,22),(-270,783,73,14,15),
                    (-256,749,69,1,1)]),
        (FRONT,0,[(-174,880,40,10,10),(-208,818,49,28,25),(-216,765,43,23,23),
                  (-197,721,42,13,14),(-161,709,23,1,1)]),
        (FRONT,-.43,[(46,971,73,13,16),(104,974,97,35,35),(164,935,95,38,34),
                    (208,887,88,24,26),(237,872,76,13,15),(263,886,66,1,1)]),
    ]
    _locks(add,'SilverWaves','#c7c4cf',sides,[
        ('HairCurl',.49,1.), ('HairSweep',.36,.74), ('HairFlick',.38,.93)],silver=True)


def shoulder_braid(add):
    # 先在長身版的肩線上編辮子。末端對準胸前髮圈，再以同一截面的中心分配權重，
    # 避免頭部轉動時把相鄰的三股分別拉向頭和胸。
    guide = _curve([(114,733,-127,24),(154,676,-120,27),(187,621,-58,30),
                    (198,582,26,30),(196,541,126,30),(186,483,201,29),
                    (169,414,251,26),(161,337,296,22),(*BRAID_TIE,14)],steps=14)
    path = guide[:,:3]
    depth, side = _frame(path,(1,0,0))
    size = guide[:,3,None]
    t = _progress(path)
    angle = _angle(20)
    weights = []
    for x,y,z in path:
        row = (_blend('chest','head',y-.24*z,510,708) if y>=510 else
               _blend('HairBraid','chest',y,366,510))
        weights.extend([row]*angle.size)
    pieces, uv = [], []
    for i in range(3):
        phase = (t*4.3+i*2/3)[:,None]*np.pi
        center = path + size*(np.cos(phase)*side + .75*np.sin(2*phase)*depth)
        sections = center[:,None]+size[:,None]*(
            side[:,None]*np.cos(angle)[...,None]+.97*depth[:,None]*np.sin(angle)[...,None])
        pieces.append(_grid(sections,closed=True,caps=True,flip=True))
        # 橫跨每股的明暗隨交叉點收暗，正背面都能讀出編織順序。
        u = np.tile(.5+.47*np.cos(angle[0]),len(path))
        v = np.repeat(.5+.47*np.cos(4*phase),angle.size)
        uv.append(np.column_stack((u,v)))
    y,x = (np.mgrid[:64,:128]+.5)/np.array([64,128])[:,None,None]
    strand = .055*np.sin(x*np.pi*22)
    light = np.clip(.88 + strand - .38*(2*x-1)**2 - .22*y, .28, .96)
    _painted_hair(add,'SideBraid','#bcb9c7',pieces,uv,_png(light[...,None]*[.96,.95,1]),weights*3)
