"""小咪。頭髮與眉框共用臉部座標，腰間配件則以皮帶環為原點。"""
import numpy as np

import head
from body import _blend
from geometry import _curve, _loft, ellipsoid, tube
from tall_face import EYES, MOUTH, Portrait
from tall_hair import FRONT, BACK, _locks

PONY = (0, 977, -158)
BEAR_CENTER = np.array([39,-65,41])


def fit_q(points, scale, proportions, head_only, part):
    # Keep the scalp and soles at the cast height. Fit the entire head (clips,
    # glasses and ponytail included) about the scalp so its profile stays round.
    heads, crotch, knee = proportions
    height = scale[1]
    if head_only:
        # The original chin is at .608 of the scalp height.
        return (points-[0,1,0])*scale/(.392*heads) + [0,height,0]

    x,y,z = np.moveaxis(points,-1,0)
    chin = 1-1/heads
    ax = abs(x)
    # Preserve the trainer and ankle heights. The extra leg length belongs
    # above the sock, with the same landmarks for the bones and garment seams.
    levels = [0,.10,.16,.33,.608,1]
    targets = [0,.10,knee,crotch,chin,1]
    fitted = points*scale
    fitted[...,1] = height*np.interp(y,levels,targets)
    fitted[...,2] *= .80
    # Armholes overlap the coat in bind space. Only the sleeves and hands
    # follow the outstretched arm. Keep cloth folds around the new elbow axis.
    sleeve = part in ('Sleeves','SleeveCrease','Sleeve3wa','Cuffs')
    arm = sleeve | (ax > .29)
    reach = np.interp(ax,[0,.212,.502,.616],[0,0,.27,.37])
    shoulder = np.interp(.555,levels,targets)
    girth = np.interp(ax,[.41,.51],[.79,.93])
    fitted[...,0] = np.where(arm,np.sign(x)*(np.minimum(ax,.212)*scale[0]+height*reach),fitted[...,0])
    fitted[...,1] = np.where(arm,height*(shoulder+(y-.555)*girth),fitted[...,1])
    fitted[...,2] = np.where(arm,height*z*girth,fitted[...,2])
    return fitted


def bear_scale(tall):
    return .54 if tall else .91


def charm_anchor(tall):
    # Follow the side seam farther around the hip on the narrower, taller rig.
    return np.array([234,336,106] if tall else [210,335,143])


def springs(tall):
    pivot = charm_anchor(tall)
    return [
        ('head', [('HairPony', PONY, 2.3, .18), ('HairTip', (59, 840, -320), 1.7, .16)],
         (103, 590, -318)),
        ('hips', [('BearSwing', pivot, 3.15, .38)], pivot+BEAR_CENTER*bear_scale(tall)),
    ]


def protect_bear(extension, joints, tall):
    # The lifted knee can reach the belt on the short rig. Keep the charm's
    # contact point at its centre, with a capsule following the actual thigh.
    radius, reach = (.061,.16) if tall else (.109,.175)
    extension['colliders'] = [
        {'node':joints['leftUpperLeg'], 'shape':{'capsule':{
            'offset':[0,-.012,0], 'tail':[0,-reach,.004], 'radius':radius}}}]
    extension['colliderGroups'] = [{'name':'Shorts', 'colliders':[0]}]
    charm = next(s for s in extension['springs'] if s['name']=='BearSwing')
    charm['colliderGroups'] = [0]
    charm['joints'][0]['hitRadius'] = .038*bear_scale(tall)


def _face(add, tall):
    portrait = Portrait('xiaomi')

    def feature(name, color, vertices, faces, skin, morphs=None, tint=None):
        def sculpt(points, state=None):
            x, y, z = (points*1000).T
            s = np.sign(x)
            if name in ('Auricles', 'Concha', 'EarFolds'):
                return head._xyz(x-14*s, 735+.82*(y-731), z+13)/1000
            if name != 'Face':
                lift = z-head._front(x, y)[:,2]
                if name in EYES:
                    u = (abs(x)-67)/31.5
                    closed = state in ('happy','blink')
                    if name in ('Pupils','EyeGlints'):
                        # Enlarge the iris about its own centre, preserving the travel of the gaze.
                        cx = 61 if state not in ('lookLeft','lookRight') else np.where(
                            (state == 'lookLeft') == (s > 0), 79, 50)
                        u = (abs(x)-cx)*(.045 if tall else .049) + (cx-65)*.027
                        y = 789+(y-786.5)*1.09
                        if state == 'surprised':
                            u *= .76
                            y = 789+(y-789)*.73
                        if closed:
                            y = np.full_like(x, 787.)
                            lift = np.full_like(x, 1.8)
                    else:
                        row = np.tile(np.repeat(np.linspace(-1,1,9),29),2)
                        if name == 'LidBase':
                            u *= .955
                        arch = np.maximum(0, 1-.96*u*u)**.50
                        top = 793 + 34*arch
                        if state == 'focused':
                            top = 802+2*u
                        elif state == 'surprised':
                            top += 7*arch
                        bottom = 788 - (41 if state == 'surprised' else 36)*arch
                        y = bottom+(top-bottom)*(.5+.5*row)
                        if name == 'UpperLids':
                            wing = np.clip((u-.91)/.11, 0, 1)
                            y = top + row*(4.8+1.6*u)
                            u += .24*wing
                            y += 12*wing
                            lift += 1.1
                        if closed:
                            y = 787+row*(4.2 if name == 'UpperLids' else .22)
                        if name == 'LidBase':
                            y += 3*row
                    if closed:
                        y += 12-19*u*u if state == 'happy' else 7*u*u-8
                    y += 4.8*u
                    x = s*(71+40*u)
                elif name == 'Brows':
                    u = np.tile(np.sin(np.linspace(-1.56,1.56,29)),18)
                    t = (u+1)*.5
                    row = np.tile(np.repeat(np.linspace(0,1,9),29),2)
                    move = y-(845+30*t+5*np.sin(np.pi*t)+row*(20+13*t))
                    x = s*(71+41*u)
                    y = 853+10*(1-u*u)+3*u+.69*move+(row-.5)*(3+7*(1-u*u))
                elif name == 'CheekHatching':
                    y -= 13
                elif name in MOUTH:
                    x *= .87
                    if state == 'mouthSurprised':
                        x *= .81
                    if state == 'mouthHappy' and not tall:
                        y = 683+.9*(y-683)
                z = head._front(x,y,lift)[:,2]
            # Rounded cheeks and a small chin. Keep all expression end points on the same surface.
            x *= 1-.24*np.clip((750-y)/142,0,1)**1.5
            return head._xyz(head._slim_cheeks(x,y,z),y,z)/1000

        poses = {key:vertices+d for key,d in (morphs or {}).items()}
        if name in EYES:
            poses.update(happy=poses['blink'], surprised=vertices)
        elif name == 'Brows':
            poses['surprised'] = poses['browSurprise']
        elif name in MOUTH:
            poses['mouthSurprised'] = poses['oh']
        base = sculpt(vertices)
        targets = {k:sculpt(v,k)-base for k,v in poses.items()}
        color = {'Brows':'#633820', 'Pupils':'#7c4a21', 'CheekHatching':'#ef8890',
                 'UpperLids':'#30171c'}.get(name,color)
        pigment = portrait.paint(name,base) if not tall and name in ('Face','Pupils','Sclera') else None
        add(name,color,base,faces,skin,morphs=targets or None,pigment=pigment)

    face = head._surface(head._angle(96), head.PROFILE[0,:,None])
    head._part(feature,'Face',head.SKIN,[head._grid(face,closed=True,caps=True)])
    head._ears(feature)
    head._nose_and_cheeks(feature)
    head._eyes(feature)
    head._mouth(feature,neutral=(55,695,10,9,26,.68,.25,.48,0),samples=33)


def _frames(add):
    # Upper brow and clear lower wire share the same junction, with the bridge above the nose.
    black, rim, lenses, glints = [], [], [], []
    def depth(x):
        return 197 - .00131*x*x
    for s in (-1,1):
        def contour(angle, radius=1.):
            u,v = np.cos(angle),np.sin(angle)
            x = 75 + radius*59*np.sign(u)*abs(u)**.81
            y = 790 + radius*51*np.sign(v)*abs(v)**.82 + .042*(x-75)
            return head._xyz(s*x,y,depth(x))
        black.append(tube(contour(np.linspace(-.14,np.pi+.09,27)),5.1,10))
        rim.append(tube(contour(np.linspace(np.pi+.07,2*np.pi-.12,27)),2.5))
        glass = contour(np.linspace(0,2*np.pi,42,endpoint=False)[None,:],
                        np.linspace(1,.02,4)[:,None])
        lenses.append(head._grid(glass,closed=True,caps='end',flip=s<0))
        black.append(tube(_curve([(133*s,797,173),(157*s,798,147),(181*s,787,58),
                                  (179*s,770,0),(173*s,744,-19)],steps=3),4.6))
        glints.append(ellipsoid((135*s,803,178),(4,2.3,1.6),10,6))
        glints.append(tube([(s*x, y, depth(x)+3) for x,y in [(119,812),(124,801)]],1.6,6))
    black.append(tube([(-18,795,196),(-10,799,199),(0,800,200),(10,799,199),(18,795,196)],4.2))
    head._part(add,'Browline','#18141d',black)
    head._part(add,'ClearRim','#9db2c7',rim)
    head._part(add,'Lenses','#dfedff',lenses)
    head._part(add,'FrameGleam','#fffaf0',glints)


def _hair(add):
    a = head._angle(76)
    edge = np.interp(abs(np.degrees(a)), [0,30,54,64,76,96,124,155,180],
                     [941,909,858,787,764,778,703,662,645])
    t = np.linspace(0,1,19)[:,None]
    y = edge+t*(1000-edge)
    extra = (11+(15+3.2*np.cos(16*a+.8*np.sin(a)*t))*np.sin(np.pi*t))*(1-t**5)
    cap = head._surface(a,y,extra)
    cap[...,1] += 27*t**2
    cap = np.concatenate((head._surface(a,edge+12,-14),cap))
    head._part(add,'ChestnutCrown','#92552e',[head._grid(cap,closed=True,caps='end')],hair=True)

    # A high side part, an uneven fan across the forehead, and two long wisps around the ears.
    fringe = [
        (FRONT, .45, [(27,992,67,19,19),(-28,986,127,51,40),(-87,949,153,55,36),
                       (-136,892,144,41,35),(-170,857,112,19,23),(-181,819,102,2,2)]),
        (FRONT, .51, [(29,990,103,14,12),(-12,977,159,38,31),(-43,930,184,36,20),
                       (-75,894,182,25,17),(-110,860,159,1,1)]),
        (FRONT, -.4, [(29,974,126,9,9),(22,954,178,23,15),(10,912,187,21,14),
                       (-18,874,185,13,9),(-48,851,176,1,1)]),
        (FRONT,-.45, [(13,990,81,15,17),(63,983,129,39,35),(106,944,149,46,31),
                       (145,877,140,33,24),(180,818,92,1,1)]),
        (FRONT,-.49, [(23,968,133,7,8),(47,941,177,21,16),(68,903,183,22,14),
                       (86,885,174,14,9),(115,863,149,1,1)]),
    ]
    for s in (-1,1):
        fringe.extend([
            ((s*.7,0,1), s*.35, [(s*83,963,96,22,18),(s*154,910,110,34,33),
                                  (s*181,837,94,35,28),(s*183,751,95,25,24),
                                  (s*168,673+9*s,106,18,16),(s*186,620+14*s,122,1,1)]),
            ((s,0,.6),0, [(s*154,869,66,20,16),(s*194,809,55,26,18),
                           (s*195,726,46,19,18),(s*217,684,49,10,11),(s*212,654,66,1,1)]),
        ])
    _locks(add,'Fringe','#dba265',fringe,[None]*len(fringe),sides=14,steps=4)

    band = [ellipsoid(PONY,(60,53,51),20,10)]
    head._part(add,'PonyBand','#292331',band)
    head._part(add,'PonyBandLine','#f88a30',[ellipsoid((0,982,-162),(62,54,42),20,9)])
    pony = [
        ((-.45,0,-1),-.48,[(0,973,-156,27,28),(6,1023,-224,77,69),
                           (12,979,-297,91,76),(26,873,-330,89,82),
                           (30,767,-324,79,77),(65,659,-298,62,62),
                           (110,603,-284,43,40),(147,588,-317,1,1)]),
        ((1,0,-.2),.46,[(27,985,-153,16,16),(81,1000,-218,59,58),
                        (129,935,-256,59,62),(143,850,-264,56,61),
                        (165,765,-267,52,58),(215,704,-257,35,30),(247,718,-242,1,1)]),
        ((1,0,-.4),0,[(52,930,-244,31,30),(115,865,-279,60,47),
                      (128,746,-303,53,52),(179,666,-306,33,35),
                      (222,647,-298,16,15),(244,663,-279,1,1)]),
        ((-1,0,-.3),.41,[(-31,965,-184,11,17),(-61,964,-260,55,57),
                          (-70,879,-307,51,56),(-88,780,-298,33,31),
                          (-120,737,-282,14,18),(-144,729,-247,1,1)]),
        (BACK,.44,[(50,902,-363,20,13),(65,792,-376,43,40),(54,693,-376,42,36),
                   (63,592,-363,27,22),(113,538,-372,1,1)]),
    ]

    def ponytail(name, color, points, faces, skin, **kwargs):
        # Keep the root tucked into the band. Bend the tips about a second joint.
        weights = [_blend('HairTip','HairPony',y,.712,.936) if y<.94 or z<-.214
                   else _blend('HairPony','head',z,-.214,-.152) for x,y,z in points]
        add(name,color,points,faces,weights,**kwargs)
    _locks(ponytail,'Ponytail','#cc894f',pony,[None]*len(pony),sides=16,steps=4)


def _clips(add):
    # Construct the band, clip feet and padded triangles on a common arc. Each
    # foot follows the slope of the hair instead of cutting straight across it.
    def band(angle, rise=0, depth=0):
        tuck = np.clip((abs(angle)-1.23)/.38,0,1)**2
        return head._xyz((219+rise-28*tuck)*np.sin(angle),839+(198+rise)*np.cos(angle),
                         53+depth+14*np.cos(angle))

    arc = np.linspace(-1.61,1.61,45)
    ribbon = [tube(band(arc),13,9)]
    edge = [tube(band(arc,4,12),2.5,6)]
    shell, white, buttons = [],[],[]
    for s in (-1,1):
        # Keep the tips closer to upright than the normal of the headband.
        def ear(rows):
            t,width,d,z = np.array(rows).T[:,:,None]
            a = head._angle(18)
            theta = s*(.735-.11*t+width*np.cos(a))
            v = band(theta,0,z+d*np.sin(a))
            v += head._xyz(s*37*t,t*105,-t*14)
            return _loft(v,reverse=s<0)
        shell.append(ear([(0,.26,15,0),(.07,.307,21,0),(.2,.315,23,0),
                          (.76,.122,18,0),(.95,.053,10,0),(1,.022,5,0)]))
        white.append(ear([(.21,.195,4,21),(.25,.214,6,21),(.7,.064,5,18),(.815,.009,2,15)]))
        foot = s*np.linspace(.42,1.07,15)
        ribbon.append(tube(band(foot,3,17),[7]+[11]*13+[7],10))
        edge.append(tube(band(foot,0,28),2,6))
        for loc in (.49,1.01):
            buttons.append(ellipsoid(band(s*loc,3,29),(6,6,4),10,6))
        # Small snap barrettes tuck into the hair above the temples.
        clasp = np.linspace(1.07,1.29,9)
        ribbon.append(tube(band(s*clasp,1,8),[10,11,12,12,12,11,9,8,5]))
        edge.append(tube(band(s*clasp,7,16),2,6))
    head._part(add,'Headband','#211f2c',ribbon)
    head._part(add,'HeadbandEdge','#777785',edge)
    head._part(add,'CatClips','#201f2a',shell)
    head._part(add,'InnerEars','#fff8eb',white)
    head._part(add,'ClipStuds','#ccd4dc',buttons)

    chain = []
    path = _curve([band(1.01,3,29),(213,942,100),(231,909,110),(236,876,115)],steps=4)
    chain.append(tube(path,1.8,6))
    for point in path[::2]:
        chain.append(ellipsoid(point,(4.6,4.6,4.6),8,5))
    chain.append(tube([(236,876,115),(236,849,115)],2.6,6))
    chain.append(ellipsoid((236,843,115),(15,12,6),14,7))
    for x,y in [(-18,11),(-7,20),(7,20),(18,11)]:
        chain.append(ellipsoid((236+x,843+y,115),(5.8,7.8,5),10,6))
    head._part(add,'PawChain','#8795b0',chain)


def _bear(add, tall):
    # Use a single scale for the whole plush so its face stays round on both rigs.
    anchor = charm_anchor(tall)/1000
    def group(name,color,parts):
        vertices,faces = zip(*parts)
        offsets = np.cumsum([0]+[len(p) for p in vertices[:-1]])
        f = np.vstack([tri+off for tri,off in zip(faces,offsets)])
        add(name,color,anchor+np.vstack(vertices)/1000,f,'BearSwing',
            rigid=(anchor,bear_scale(tall)))

    # The woven loop is sewn into the hip seam and stays fixed as the clasp swings.
    tab = [anchor+[-.018,.012,-.039],anchor+[-.004,.007,-.010],anchor]
    add('CharmTab','#bf601f',*tube(tab,.0075),'hips')
    def ball(x,y,z,w,h,d):
        return ellipsoid(BEAR_CENTER+[x,y+4,z],(w,h,d),12,8)
    a = np.linspace(0,2*np.pi,19)
    loop = tube(head._xyz(6+7*np.cos(a),-5+12*np.sin(a),7+9*np.cos(a)),2.5)
    group('BearClasp','#956139',[loop,tube([(10,-9,14),(27,-16,32),(39,-30,41)],2.8)])
    fur = [ball(0,8,0,33,28,22),ball(0,-25,0,25,26,18)]
    accents, pads, eyes = [], [], []
    for s in (-1,1):
        fur.extend([ball(s*25,29,-1,12,12,8),ball(s*27,-22,3,10,15,10),
                    ball(s*16,-44,10,13,12,12)])
        accents.append(ball(s*25,30,5,7,7,3))
        pads.append(ball(s*16,-44,20,8,7,4))
        eyes.append(ball(s*13,10,20,3.4,4.3,3.4))
    group('BearPlush','#ead4b1',fur)
    group('BearPads','#c58453',pads+accents)
    group('BearMuzzle','#fffcf0',[ball(0,2,21,12,9,6)])
    group('BearFace','#392029',eyes+[ball(0,5,27,4.5,3,2.5)])
    group('BearBow','#ff771c',[ball(-7,-16,18,8,6,4),ball(7,-16,18,8,6,4),ball(0,-16,21,4,4,4)])


def build_character(add, tall=False):
    from xiaomi_body import build_body
    _face(add,tall)
    _frames(add)
    _hair(add)
    _clips(add)
    build_body(add,tall)
    _bear(add,tall)
