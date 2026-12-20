"""小咪。頭髮與眉框共用臉部座標，腰間配件則以皮帶環為原點。"""
import numpy as np

import head
from body import _blend
from geometry import _curve, _loft, ellipsoid, tube
from tall_face import EYES, MOUTH, Portrait, _png
from tall_hair import FRONT, BACK, _locks

PONY = (0, 977, -158)
PONY_Q = (16, 998, -138)
BEAR_CENTER = np.array([39,-65,41])
Q_SKIN = '#ffdfc2'
Q_HAIR = '#a9713f'


def fit_q(points, scale, proportions, head_only, part):
    # Keep the scalp and soles at the cast height. Fit the entire head (clips,
    # glasses and ponytail included) about the scalp so its profile stays round.
    heads, crotch, knee = proportions
    height = scale[1]
    if head_only:
        # Wider squishy Nendoroid/chibi head in X/Z while keeping Y exact so 3.10 H holds.
        local = (points-[0,1,0])*scale/(.392*heads)
        local[...,0] *= 1.15
        local[...,2] *= 1.06
        return local + [0,height,0]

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
    # Trimmer upper sleeves drape naturally instead of puffing outward like balloons.
    girth = np.interp(ax,[.28,.41,.50],[.66,.68,.80])
    fitted[...,0] = np.where(arm,np.sign(x)*(np.minimum(ax,.212)*scale[0]+height*reach),fitted[...,0])
    fitted[...,1] = np.where(arm,height*(shoulder+(y-.555)*girth),fitted[...,1])
    fitted[...,2] = np.where(arm,height*z*girth,fitted[...,2])
    # Slight dainty overall hand scale (0.90 keeps finger bones & tablet grip aligned).
    if part in ('WorkwearSkin','WorkwearPalmCrease','WorkwearPalmPad','WorkwearNail'):
        wrist_x = .212*scale[0] + .27*height
        wrist_y = shoulder*height
        hand = ax > .495
        hx = np.sign(x)*wrist_x
        fitted[...,0] = np.where(hand, hx + (fitted[...,0]-hx)*.90, fitted[...,0])
        fitted[...,1] = np.where(hand, wrist_y + (fitted[...,1]-wrist_y)*.90, fitted[...,1])
        fitted[...,2] = np.where(hand, fitted[...,2]*.90, fitted[...,2])
    return fitted


def q_material(name, rgb, toon):
    """Warm figure-like MToon shading and softer outlines for Q-version Xiaomi."""
    skip_outline = {
        'InnerEars', 'PonyBandLine', 'BearBow', 'BearMuzzle', 'BearFace',
        'BearPads', 'BearClasp', 'CharmTab', 'BearTag', 'BearTagText',
        'ToeCaps', 'Buckle', 'BeltTab', 'Eyelets', 'Aglets', 'Drawstrings',
        'ZipTape', 'ZipTeeth', 'HeelTab', 'ShoeTrim', 'Nose', 'NoseLine',
        'Sclera', 'Pupils', 'EyeGlints', 'UpperLids', 'HappyLashes', 'Brows', 'CheekHatching',
        'LidBase', 'ClearRim', 'Lenses', 'Browline', 'FrameGleam', 'PawChain',
        'SleeveCrease', 'Gather', 'HeadbandEdge', 'HoodStitches', 'Laces',
        'Seams', 'ClipStuds', 'RibbonBow', 'PonyBand', 'WorkwearPalmCrease',
        'WorkwearPalmPad', 'WorkwearNail', 'Mouth', 'Teeth', 'TeethLine',
        'Tongue', 'TongueShade', 'UpperLip', 'LowerLip', 'LipBase',
    }
    skin_parts = {'Face', 'Auricles', 'Concha', 'EarFolds', 'WorkwearSkin'}
    hair_parts = {'ChestnutCrown', 'Fringe', 'Ponytail'}
    cloth_parts = {'Hoodie', 'Hood', 'HoodRib', 'Sleeves', 'Cuffs', 'Pockets',
                   'Socks', 'Sneakers', 'Welt'}
    bear_parts = {'BearPlush'}
    dark_parts = {'Shorts', 'Turnups', 'BlackTop', 'CatClips', 'Headband'}

    def lin(h):
        srgb = np.array(list(bytes.fromhex(h.lstrip('#'))))/255
        return np.where(srgb <= .04045, srgb/12.92, ((srgb+.055)/1.055)**2.4)

    if name in skin_parts:
        toon.update(shadeColorFactor=(rgb*[.90, .69, .64]).tolist(),
                    shadingShiftFactor=-.26, shadingToonyFactor=.52)
    elif name in hair_parts:
        toon.update(shadeColorFactor=(rgb*[.77, .60, .54]).tolist(),
                    shadingShiftFactor=-.20, shadingToonyFactor=.60)
    elif name in cloth_parts:
        toon.update(shadeColorFactor=(rgb*[.85, .82, .86]).tolist(),
                    shadingShiftFactor=-.22, shadingToonyFactor=.56)
    elif name in bear_parts:
        toon.update(shadeColorFactor=(rgb*[.84, .70, .60]).tolist(),
                    shadingShiftFactor=-.20, shadingToonyFactor=.56)
    elif name in ('Pupils', 'Sclera', 'EyeGlints', 'Lenses'):
        toon.update(shadeColorFactor=rgb.tolist(),
                    shadingShiftFactor=-.45, shadingToonyFactor=.40, giEqualizationFactor=.85)
    elif name == 'ClearRim':
        toon.update(shadeColorFactor=rgb.tolist(), shadingShiftFactor=-.35, shadingToonyFactor=.45)

    if name in skip_outline:
        toon.pop('outlineWidthMode', None)
        toon.pop('outlineWidthFactor', None)
        toon.pop('outlineColorFactor', None)
        toon.pop('outlineLightingMixFactor', None)
        return

    if name == 'WorkwearSkin':
        width, color = .00072, '#78453b'
    elif name == 'Face':
        width, color = .00095, '#864e41'
    elif name == 'Auricles':
        width, color = .00105, '#6e3d33'
    if name in hair_parts:
        # Thinner hairline outlines prevent dark wireframe webs across overlapping ponytail locks.
        width, color = (.00085 if name == 'Ponytail' else .00105), '#422318'
    elif name in bear_parts:
        width, color = .00100, '#724d35'
    elif name in dark_parts:
        width, color = .00125, '#1d1923'
    elif name in cloth_parts:
        width, color = .00135, '#594e52'
    else:
        width, color = .00120, '#443235'
    toon.update(outlineWidthMode='worldCoordinates', outlineWidthFactor=width,
                outlineColorFactor=lin(color).tolist(), outlineLightingMixFactor=0)


def _paint_q_face(points):
    # Airbrushed glowing peach-pink chibi cheeks, soft lower-lid warmth, and gentle chin blush.
    x, y, z = (points*1000).T
    u = np.where(z > 0, .5 + x/400, .5 + np.sign(x)*.495)
    uv = np.column_stack((u, (1004-y)/400))
    v_grid, u_grid = np.mgrid[0:256, 0:256] + .5
    px = np.abs(400*u_grid/256 - 200)
    py = 1004 - 400*v_grid/256
    blush = np.exp(-((px-116)/45)**2 - ((py-696)/27)**2)
    cheek_core = np.exp(-((px-114)/24)**2 - ((py-695)/15)**2)
    under_eye = np.exp(-((px-80)/44)**2 - ((py-718)/10)**2)
    orbit = np.exp(-((px-81)/49)**2 - ((py-798)/20)**2)
    nose_tip = np.exp(-(px/14)**2 - ((py-714)/9)**2)
    hairline = np.clip((py-880)/86, 0, 1)**1.35
    chin = np.exp(-(px/40)**2 - ((py-624)/22)**2)
    shade = np.ones((256, 256, 3))
    shade -= blush[..., None]*[.01, .28, .22]
    shade -= cheek_core[..., None]*[.0, .12, .10]
    shade -= under_eye[..., None]*[.01, .08, .06]
    shade -= orbit[..., None]*[.04, .11, .10]
    shade -= nose_tip[..., None]*[.02, .15, .13]
    shade -= hairline[..., None]*[.07, .14, .15]
    shade -= chin[..., None]*[.01, .10, .09]
    return uv, _png(shade)


def _paint_q_sclera():
    v, u = np.mgrid[0:9, 0:29]
    uv = np.tile(np.column_stack((u.ravel()/28, v.ravel()/8))*.96+.02, (2, 1))
    t, x = (np.mgrid[0:64, 0:64]+.5)/64
    # glTF image row 0 (t=0) maps to mesh bottom (v=0), so shade near t=1 (upper lid).
    top = np.exp(-((1-t-.02)/.095)**2) * (.55 + .45*np.sin(np.pi*x))
    shade = 1 - top[..., None]*[.14, .21, .21]
    return uv, _png(shade)


def _paint_q_iris():
    # Painted in full RGB with baseColorFactor=#ffffff so golden amber never crushes dark.
    t = np.linspace(0, 1, 9)[:, None]
    gx = np.sin(np.linspace(-1.56, 1.56, 29))
    gy = (1-2*t)*np.sqrt(1-gx*gx)
    # Mirror horizontal UV for the viewer-right eye so both catchlights share one light direction.
    uv_r = np.column_stack((np.tile(gx, len(t)), gy.ravel()))*.475+.5
    uv_l = np.column_stack((np.tile(-gx, len(t)), gy.ravel()))*.475+.5
    uv = np.vstack((uv_r, uv_l))
    # Image y: -1 is top (upper eyelid), +1 is bottom (amber crescent).
    iy, ix = (np.mgrid[0:256, 0:256]+.5-128)/(256*.475)
    r = np.sqrt(ix*ix + iy*iy)
    theta = np.arctan2(iy, ix)
    # Rich dark espresso upper -> warm chestnut mid -> luminous honey-amber lower crescent.
    outer = np.array([.030, .011, .006])
    upper = np.array([.045, .016, .008])
    mid = np.array([.195, .078, .026])
    amber = np.array([.820, .410, .095])
    glow = np.array([1.00, .680, .240])
    fibers = .5 + .5*np.sin(theta*28 + .6*np.sin(theta*5))
    body = mid*(1-.24*fibers[..., None])
    vert = np.clip((iy+.05)/.90, 0, 1)
    body = upper*(1-vert[..., None]) + body*vert[..., None]
    crescent = np.clip((iy-.12)/.62, 0, 1)**1.55 * np.clip((.90-r)*7, 0, 1)
    inner_glow = np.exp(-((ix)/.52)**2 - ((iy-.56)/.24)**2)
    iris = body*(1-crescent[..., None]) + amber*crescent[..., None]
    iris = iris*(1-.62*inner_glow[..., None]) + glow*(.62*inner_glow[..., None])
    # Dark outer limbal ring & crisp cute oval pupil.
    ring = np.clip((r-.77)/.18, 0, 1)**1.3
    col = iris*(1-ring[..., None]) + outer*ring[..., None]
    pr = np.sqrt((ix/.40)**2 + ((iy+.03)/.48)**2)
    pupil = np.clip((1.0-pr)*7, 0, 1)
    col = col*(1-pupil[..., None]) + np.array([.018, .007, .005])*pupil[..., None]
    # Deeper upper-eyelid shadow band across the top of the iris.
    lid = np.clip((-iy-.05)/.42, 0, 1)**1.25
    col *= (1 - .55*lid[..., None])
    # Crisp layered anime catchlights: big upper-left shine + small lower-right sparkle + rim gleam.
    c1 = np.clip((1 - np.sqrt(((ix+.31)/.25)**2 + ((iy+.33)/.23)**2))*8, 0, 1)
    c2 = np.clip((1 - np.sqrt(((ix-.30)/.11)**2 + ((iy-.28)/.11)**2))*8, 0, 1)
    c3 = np.clip((1 - np.sqrt(((ix+.04)/.06)**2 + ((iy+.47)/.06)**2))*8, 0, 1)
    c4 = np.clip((1 - np.sqrt(((ix-.16)/.16)**2 + ((iy-.56)/.055)**2))*6, 0, 1)*.55
    col = col + (1-col)*np.clip(c1 + .94*c2 + .75*c3 + c4, 0, 1)[..., None]
    return uv, _png(col)


def _paint_q_hair(glints):
    # Rich warm milk-tea chestnut with visible silky angel-ring sheen and strand depth.
    t, x = (np.mgrid[:192, :160]+.5)/np.array([192, 160])[:, None, None]
    x = (x-.5)/.47
    t = (t-.025)/.95
    # Deeper cocoa-brown body lets baseColorFactor=#c88f59 reveal a true silky angel-ring sheen.
    strand = .095*np.sin(x*16 + .25*np.sin(t*6)) + .045*np.sin(x*37 + .9)
    shade = .55 + strand - .24*x**4 - .19*np.clip((t-.64)/.36, 0, 1) - .20*np.exp(-((t-.05)/.14)**2)
    base = np.clip(shade, .24, .78)[..., None]*np.array([1.0, .89, .80])
    if not glints:
        return _png(base)
    arc = t - .36 - .055*x*x
    tiles = [base]
    for sign in (1, -1):
        u = x*sign + arc*1.6
        # Soft silky curved anime halo highlight band + gentle lower sheen.
        band = np.exp(-(arc/.078)**2)*np.clip(1-.85*u*u, 0, 1)
        sheen = np.exp(-((arc-.008)/.030)**2)*(.55+.45*np.cos(u*8.5))*np.clip(1-.75*u*u, 0, 1)
        lower = np.exp(-((t-.68)/.055)**2)*np.clip(1-x*x, 0, 1)*.22
        tint = np.clip(.42*band + .58*sheen + lower, 0, .88)
        cream = np.array([1.0, .93, .84])
        tiles.append(base*(1-tint[..., None]) + cream*tint[..., None])
    return _png(np.hstack(tiles))


def _paint_q_crown(a_len, t_len):
    # Rich gradient crown cap with matching warm angel-ring sheen.
    v = np.repeat(np.linspace(0, 1, t_len+1), a_len)
    u = np.tile(np.linspace(0, 1, a_len), t_len+1)
    uv = np.column_stack((u, v))
    ty, tx = (np.mgrid[:128, :128]+.5)/128
    strand = .06*np.cos(tx*np.pi*28)
    ring = np.exp(-((ty-.56)/.088)**2)*(.55+.45*np.cos(tx*np.pi*18))
    shade = .46 + .16*ty + strand - .16*(1-ty)**2
    col = np.clip(shade, .26, .74)[..., None]*np.array([1.0, .88, .79])
    col = col*(1-.62*ring[..., None]) + np.array([1.0, .93, .83])*(.62*ring[..., None])
    return uv, _png(col)


def bear_scale(tall):
    return .54 if tall else .94


def charm_anchor(tall):
    # Follow the side seam farther around the hip on the narrower, taller rig.
    return np.array([234,336,106] if tall else [206,333,143])


def springs(tall):
    pivot = charm_anchor(tall)
    if not tall:
        return [
            ('head', [('HairPony', PONY_Q, 2.2, .18), ('HairTip', (88, 848, -286), 1.65, .16)],
             (156, 588, -264)),
            ('hips', [('BearSwing', pivot, 3.15, .38)], pivot+BEAR_CENTER*bear_scale(tall)),
        ]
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
                if tall:
                    return head._xyz(x-14*s, 735+.82*(y-731), z+13)/1000
                # Lower, slightly rounder cute ears tucked beside the plump cheeks.
                return head._xyz(x-16*s, 718+.78*(y-731), z+2)/1000
            if name != 'Face':
                lift = z-head._front(x, y)[:,2]
                if name in EYES:
                    u = (abs(x)-67)/31.5
                    closed = state in ('happy','blink')
                    ey = 789 if tall else 758
                    if name in ('Pupils','EyeGlints'):
                        # Enlarge the iris about its own centre, preserving the travel of the gaze.
                        cx = 61 if state not in ('lookLeft','lookRight') else np.where(
                            (state == 'lookLeft') == (s > 0), 79, 50)
                        if tall:
                            u = (abs(x)-cx)*.045 + (cx-65)*.027
                            y = ey+(y-786.5)*1.09
                        else:
                            u = (abs(x)-cx)*.044 + (cx-64)*.028
                            y = ey+(y-786.5)*1.27
                        if state == 'surprised':
                            u *= .72 if not tall else .76
                            y = ey+(y-ey)*(.70 if not tall else .73)
                        if name == 'EyeGlints' and not tall:
                            # Align crisp tiny upper-left glint cleanly with iris paint (consistent light dir).
                            u = (cx-64)*.028 + .32*s + (u-(cx-64)*.028)*.36
                            y = ey + 14 + (y-ey-14)*.36
                            lift = np.full_like(x, 3.65)
                        if closed:
                            y = np.full_like(x, 787. if tall else ey-1.)
                            lift = np.full_like(x, 1.8)
                    else:
                        row = np.tile(np.repeat(np.linspace(-1,1,9),29),2)
                        if name == 'LidBase':
                            u *= .955
                        arch = np.maximum(0, 1-.96*u*u)**(.48 if not tall else .50)
                        top = (793 if tall else 763) + (34 if tall else 40)*arch
                        if state == 'focused':
                            top = (802 if tall else 772)+2*u
                        elif state == 'surprised':
                            top += (7 if tall else 8)*arch
                        bottom = (788 if tall else 758) - (41 if state == 'surprised' else (36 if tall else 40))*arch
                        y = bottom+(top-bottom)*(.5+.5*row)
                        if name == 'UpperLids':
                            if tall:
                                wing = np.clip((u-.91)/.11, 0, 1)
                                y = top + row*(4.8+1.6*u)
                                u += .24*wing
                                y += 12*wing
                                lift += 1.1
                            else:
                                # Smooth lush anime upper lash line with cute gentle outer flick.
                                wing = np.clip((u-.72)/.28, 0, 1)**1.6
                                taper = .55 + .45*np.maximum(0, 1-.75*u*u)
                                y = top + row*(5.8*taper + 1.5*wing) + 5.2*wing
                                u += .16*wing
                                lift += 1.25
                        if closed:
                            if tall:
                                y = 787+row*(4.2 if name == 'UpperLids' else .22)
                            else:
                                y = (ey-1)+row*(4.8 if name == 'UpperLids' else .22)
                        if name == 'LidBase':
                            y += 3*row
                    if closed:
                        if tall:
                            y += 12-19*u*u if state == 'happy' else 7*u*u-8
                        else:
                            y += 15-22*u*u if state == 'happy' else 7*u*u-7
                    y += (4.8 if tall else 2.8)*u
                    x = s*((71 if tall else 79)+(40 if tall else 43.5)*u)
                elif name == 'Brows':
                    u = np.tile(np.sin(np.linspace(-1.56,1.56,29)),18)
                    t = (u+1)*.5
                    row = np.tile(np.repeat(np.linspace(0,1,9),29),2)
                    move = y-(845+30*t+5*np.sin(np.pi*t)+row*(20+13*t))
                    if tall:
                        x = s*(71+41*u)
                        y = 853+10*(1-u*u)+3*u+.69*move+(row-.5)*(3+7*(1-u*u))
                    else:
                        x = s*(80+40*u)
                        y = 824+9*(1-u*u)+2.5*u+.65*move+(row-.5)*(2.8+5.0*(1-u*u))
                elif name == 'CheekHatching':
                    if tall:
                        y -= 13
                    else:
                        # Softer slimmer rosy strokes nestled inside the glowing blush cloud.
                        x = x*1.04 + s*10
                        y = 695 + (y-742)*.62
                elif name == 'Nose' and not tall:
                    lift *= .46
                    y -= 40
                elif name == 'NoseLine' and not tall:
                    # Delicate tiny warm-coral dot tucked closely between eyes & mouth.
                    x *= .55
                    y = 712 + (y-752)*.42
                    lift = np.full_like(x, 6.2)
                elif name in MOUTH:
                    if tall:
                        x *= .87
                        if state == 'mouthSurprised':
                            x *= .81
                    else:
                        # Compact joyful chibi smile tucked close above the soft rounded chin.
                        x *= .95
                        y = 668 + (y-695)*.92
                        if state == 'mouthSurprised':
                            x *= .74
                            y = 669 + (y-668)*.88
                        if state == 'mouthHappy':
                            x *= 1.05
                            y = 664 + .88*(y-664)
                z = head._front(x,y,lift)[:,2]
            if tall:
                # Rounded cheeks and a small chin. Keep all expression end points on the same surface.
                x *= 1-.24*np.clip((750-y)/142,0,1)**1.5
                return head._xyz(head._slim_cheeks(x,y,z),y,z)/1000
            # Nendoroid-style squishy chibi face: wide soft baby cheeks peaking around
            # blush height (y~718), smoothly rounding into a compact short cute chin
            # with subtle 3D plush fullness (not flat or pinched).
            x = head._slim_cheeks(x,y,z)
            cheek = .110*np.exp(-((y-718)/56)**2)
            taper_t = np.clip((716-y)/108, 0, 1)
            taper = .275*(taper_t**1.65)
            x_new = x * (1 + cheek - taper)
            front = np.clip((z+60)/150, 0, 1)
            chin_arc = 12*(np.minimum(abs(x_new)/155, 1)**1.6)*(taper_t**1.25)*front
            # Smooth continuous 3D cheek puff + gentle lower-chin tuck for vinyl-figure fullness.
            cheek_puff = 9.5*np.exp(-((abs(x_new)-96)/60)**2 - ((y-708)/46)**2)*front
            jaw_tuck = np.interp(y, [608, 628, 650, 675, 705, 740, 775], [20, 16, 10, 5, 1.5, 0, 0])
            z_new = z + cheek_puff - jaw_tuck*front
            y_new = y + chin_arc
            return head._xyz(x_new, y_new, z_new)/1000

        poses = {key:vertices+d for key,d in (morphs or {}).items()}
        if name in EYES:
            poses.update(happy=poses['blink'], surprised=vertices)
        elif name == 'Brows':
            poses['surprised'] = poses['browSurprise']
        elif name in MOUTH:
            poses['mouthSurprised'] = poses['oh']
        base = sculpt(vertices)
        targets = {k:sculpt(v,k)-base for k,v in poses.items()}
        if tall:
            color = {'Brows':'#633820', 'Pupils':'#7c4a21', 'CheekHatching':'#ef8890',
                     'UpperLids':'#30171c'}.get(name,color)
            pigment = None
        else:
            color = {
                'Face': Q_SKIN, 'Auricles': Q_SKIN, 'Nose': Q_SKIN,
                'Concha': '#f5b79f', 'EarFolds': '#b87661',
                'NoseLine': '#b86c52', 'Brows': '#64371f',
                'Pupils': '#ffffff', 'Sclera': '#fffbf6', 'EyeGlints': '#fffef9',
                'CheekHatching': '#f4a0ad', 'UpperLids': '#2d161b',
                'LowerLip': '#5a272b', 'UpperLip': '#5a272b',
                'TeethLine': '#d6aea6', 'Mouth': '#732c33',
                'Tongue': '#f69288', 'TongueShade': '#df6f70',
                'LipBase': Q_SKIN,
            }.get(name, color)
            if name == 'Face':
                pigment = _paint_q_face(base)
            elif name == 'Pupils':
                pigment = _paint_q_iris()
            elif name == 'Sclera':
                pigment = _paint_q_sclera()
            else:
                pigment = None
        add(name,color,base,faces,skin,morphs=targets or None,pigment=pigment)

    face = head._surface(head._angle(96), head.PROFILE[0,:,None])
    head._part(feature,'Face',head.SKIN,[head._grid(face,closed=True,caps=True)])
    head._ears(feature)
    head._nose_and_cheeks(feature)
    head._eyes(feature)
    neutral = (55,695,10,9,26,.68,.25,.48,0) if tall else (51,697,15,8,26,.62,.18,.58,0)
    head._mouth(feature,neutral=neutral,samples=33)
    if not tall:
        _happy_lashes(feature)


def _happy_lashes(feature):
    # Cute Nendoroid-style radiating outer eyelash flicks that emerge only on happy smile.
    # Rest vertices tuck behind Face along the closed happy curve; morph brings them forward.
    def build_lashes(depth_offset):
        pieces = []
        for s in (-1, 1):
            for u0, du, dy, rad in [(.38, .12, 12.5, 2.5), (.66, .16, 11.0, 2.6), (.88, .19, 8.0, 2.3)]:
                x0 = s*(79 + 43.5*u0)
                y0 = 757 + 15 - 22*u0*u0 + 2.8*u0
                x1 = s*(79 + 43.5*(u0+du))
                y1 = y0 + dy
                pts = head._front(np.array([x0, (x0+x1)*.5, x1]),
                                  np.array([y0, (y0+y1)*.5 + 1.5, y1]), depth_offset)
                pieces.append(tube(pts, [rad, rad*.72, .45], 6))
        return pieces

    hidden = build_lashes(-4.5)
    shown = build_lashes(5.1)
    verts = np.concatenate([p for p, _ in hidden])
    faces, count = [], 0
    for p, f in hidden:
        faces.append(f + count)
        count += len(p)
    shown_verts = np.concatenate([p for p, _ in shown])
    feature('HappyLashes', '#2d161b', verts/1000, np.concatenate(faces), 'head',
            morphs={'happy': (shown_verts - verts)/1000})


def _frames(add, tall=False):
    # Upper brow and clear lower wire share the same junction, with the bridge above the nose.
    black, rim, lenses, glints = [], [], [], []
    if tall:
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
        return

    # Sleeker, wider Wellington browline glasses lowered to match the chibi eyes.
    def depth(x):
        return 198 - .00122*x*x
    for s in (-1,1):
        def contour(angle, radius=1.):
            u,v = np.cos(angle),np.sin(angle)
            x = 84 + radius*63*np.sign(u)*abs(u)**.74
            y = 760 + radius*46*np.sign(v)*abs(v)**.78 + .055*(x-84)
            return head._xyz(s*x,y,depth(x))
        ang_top = np.linspace(-.12, np.pi+.07, 29)
        t_bar = np.linspace(0, 1, 29)
        bar_r = 6.2 - 1.9*np.sin(np.pi*t_bar*.5) - .6*t_bar**3
        black.append(tube(contour(ang_top), np.maximum(3.7, bar_r), 10))
        rim.append(tube(contour(np.linspace(np.pi+.05, 2*np.pi-.10, 29)), 1.45, 7))
        glass = contour(np.linspace(0, 2*np.pi, 42, endpoint=False)[None,:],
                        np.linspace(1, .02, 4)[:, None])
        lenses.append(head._grid(glass, closed=True, caps='end', flip=s<0))
        black.append(tube(_curve([(146*s,769,172),(167*s,769,144),(186*s,758,56),
                                  (182*s,742,0),(175*s,718,-19)], steps=3), 4.0))
        glints.append(ellipsoid((146*s, 775, 178), (4.2, 2.2, 1.5), 10, 6))
        glints.append(tube([(s*x, y, depth(x)+2.8) for x,y in [(126,784),(134,771)]], 1.4, 6))
    # Delicate tiny lens gleam positioned inside her right lens glass (clear of black bar at 45°).
    glints.append(ellipsoid((-110, 782, 194), (6.5, 1.0, .9), 8, 5))
    glints.append(ellipsoid((-110, 782, 194), (1.0, 6.5, .9), 8, 5))
    black.append(tube([(-21,767,197),(-11,771,200),(0,772,201),(11,771,200),(21,767,197)], 3.6))
    head._part(add,'Browline','#211d29',black)
    head._part(add,'ClearRim','#dde7f3',rim)
    head._part(add,'Lenses','#e9f4ff',lenses)
    head._part(add,'FrameGleam','#fffdf6',glints)


def _hair(add, tall=False):
    a = head._angle(76)
    edge = np.interp(abs(np.degrees(a)), [0,30,54,64,76,96,124,155,180],
                     [941,909,858,787,764,778,703,662,645])
    t = np.linspace(0,1,19)[:,None]
    y = edge+t*(1000-edge)
    extra = (11+(15+3.2*np.cos(16*a+.8*np.sin(a)*t))*np.sin(np.pi*t))*(1-t**5)
    cap = head._surface(a,y,extra)
    cap[...,1] += (27 if tall else 32)*t**2
    cap = np.concatenate((head._surface(a,edge+12,-14),cap))
    if tall:
        head._part(add,'ChestnutCrown','#92552e',[head._grid(cap,closed=True,caps='end')],hair=True)
    else:
        v_cap, f_cap = head._grid(cap, closed=True, caps='end')
        uv_cap, png_cap = _paint_q_crown(a.size, len(t))
        add('ChestnutCrown', '#c88f59', v_cap/1000, f_cap, 'head', tint='hair', pigment=(uv_cap, png_cap))

    if tall:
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
        return

    # Q-version fluffy layered milk-tea chestnut bangs & cheek-hugging side locks.
    def q_hair_add(name, color, points, faces, skin, tint=None, pigment=None):
        uv, _ = pigment
        add(name, color, points, faces, skin, tint=tint, pigment=(uv, _paint_q_hair(True)))

    fringe = [
        # Outer sweeping side frames over temples
        (FRONT, .46, [(24,1000,72,22,20),(-34,992,130,52,40),(-92,946,157,54,36),
                      (-140,878,148,42,33),(-174,834,118,22,22),(-185,788,108,2,2)]),
        (FRONT, .50, [(28,996,104,17,14),(-12,976,162,38,29),(-44,920,186,34,20),
                      (-78,864,184,22,15),(-108,828,166,1,1)]),
        # Airy feathered centre bangs grazing softly over the lower chibi brows
        (FRONT, -.36, [(22,982,126,11,10),(14,952,180,22,15),(-2,898,191,20,13),
                       (-28,848,189,12,9),(-54,822,179,1,1)]),
        (FRONT, .32, [(34,984,128,10,9),(40,950,178,19,14),(36,898,188,18,12),
                      (22,852,187,11,8),(4,824,178,1,1)]),
        (FRONT, -.44, [(12,998,84,18,18),(64,986,132,40,34),(110,938,154,46,30),
                       (148,866,144,34,24),(180,796,104,1,1)]),
        (FRONT, -.48, [(26,976,134,10,9),(52,938,178,22,16),(74,890,184,22,14),
                       (94,854,176,14,9),(122,824,154,1,1)]),
        # Soft brow-peek inner strand on viewer left
        (FRONT, .38, [(-4,982,130,9,8),(-24,946,180,20,14),(-52,890,187,18,12),
                      (-74,847,181,9,7),(-94,818,169,1,1)]),
    ]
    for s in (-1,1):
        fringe.extend([
            # Fuller cheek-hugging front locks curving softly inward with bouncy tapering
            ((s*.72,0,1), s*.34, [(s*84,968,94,26,20),(s*158,912,108,41,34),
                                  (s*188,832,96,42,30),(s*188,742,100,32,26),
                                  (s*172,668+6*s,116,20,17),(s*182,618+8*s,132,1,1)]),
            # Bouncy playful outer curl inspired by the Nendoroid wavy kick-out
            ((s,0,.55), 0, [(s*154,876,62,24,18),(s*196,812,50,31,22),
                            (s*202,732,48,25,20),(s*232,684,60,15,13),(s*254,672,78,1,1)]),
            # Tiny airy upper temple flick wisp adding dynamic silhouette charm
            ((s*.8,0,.6), 0, [(s*150,916,80,15,13),(s*194,864,78,20,16),
                              (s*226,826,80,12,10),(s*252,824,84,1,1)]),
        ])
    _locks(q_hair_add,'Fringe','#cb925c',fringe,[None]*len(fringe),sides=16,steps=5)

    band = [ellipsoid(PONY_Q,(58,50,48),20,10)]
    head._part(add,'PonyBand','#262030',band)
    head._part(add,'PonyBandLine','#f97b24',[ellipsoid((16,1003,-141),(60,51,40),20,9)])
    # Big fluffy high wavy S-curve ponytail visibly framing the side even from front view.
    pony = [
        # Main voluminous central plume with smooth rounded peak
        ((-.32,0,-1), -.46, [(16,994,-138,28,28),(34,1046,-202,78,68),
                             (56,1010,-278,92,76),(82,906,-310,88,80),
                             (106,796,-298,78,74),(132,684,-270,62,58),
                             (168,616,-256,42,38),(204,592,-280,1,1)]),
        # Prominent side sweep visible right past her left temple & cat-ear clip
        ((1,0,-.15), .45, [(42,1006,-132,20,20),(108,1034,-186,62,56),
                           (164,970,-224,62,58),(192,882,-234,58,56),
                           (212,792,-234,52,52),(246,718,-220,34,28),(272,728,-202,1,1)]),
        # Lower bouncy outer curl
        ((1,0,-.35), .35, [(80,948,-216,32,30),(148,886,-248,60,48),
                           (174,774,-266,54,50),(214,686,-266,34,32),
                           (252,656,-254,18,16),(274,672,-234,1,1)]),
        # Soft side wave balancing the right contour
        ((-1,0,-.28), .40, [(-18,988,-164,16,18),(-44,1008,-232,56,54),
                            (-48,918,-280,52,52),(-58,816,-274,36,32),
                            (-88,760,-258,18,18),(-114,746,-226,1,1)]),
        # High bouncy top flick curl (smoothly tucked into main plume)
        ((.35,0,-1), .48, [(36,1010,-154,22,18),(80,1054,-214,48,40),
                           (126,1036,-266,46,38),(160,958,-282,36,32),
                           (196,892,-266,18,16),(216,888,-246,1,1)]),
        # Back flowing wave lock
        (BACK, .42, [(78,936,-330,24,18),(104,820,-346,48,42),(102,712,-344,46,38),
                     (118,608,-328,30,24),(162,554,-336,1,1)]),
        # Extra soft cheek-height ribbon curl tucked forward on left side
        ((.9,0,.2), .36, [(68,918,-178,24,20),(136,834,-186,42,34),
                          (168,750,-176,34,28),(194,686,-160,16,14),(214,674,-138,1,1)]),
    ]

    def ponytail(name, color, points, faces, skin, **kwargs):
        uv, _ = kwargs.pop('pigment')
        # Keep the root tucked into the band. Bend the tips about a second joint.
        weights = [_blend('HairTip','HairPony',y,.725,.956) if y<.96 or z<-.194
                   else _blend('HairPony','head',z,-.194,-.132) for x,y,z in points]
        add(name,color,points,faces,weights,pigment=(uv, _paint_q_hair(True)),**kwargs)
    _locks(ponytail,'Ponytail','#c88f59',pony,[None]*len(pony),sides=20,steps=6)


def _clips(add, tall=False):
    # Construct the band, clip feet and padded triangles on a common arc. Each
    # foot follows the slope of the hair instead of cutting straight across it.
    if tall:
        def band(angle, rise=0, depth=0):
            tuck = np.clip((abs(angle)-1.23)/.38,0,1)**2
            return head._xyz((219+rise-28*tuck)*np.sin(angle),839+(198+rise)*np.cos(angle),
                             53+depth+14*np.cos(angle))

        arc = np.linspace(-1.61,1.61,45)
        ribbon = [tube(band(arc),13,9)]
        edge = [tube(band(arc,4,12),2.5,6)]
        shell, white, buttons = [],[],[]
        for s in (-1,1):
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
        return

    # Slimmer headband tucked further back so bangs stay airy and cat ears look like cute clips.
    def band(angle, rise=0, depth=0):
        tuck = np.clip((abs(angle)-1.23)/.38,0,1)**2
        return head._xyz((217+rise-28*tuck)*np.sin(angle),842+(196+rise)*np.cos(angle),
                         34+depth+12*np.cos(angle))

    arc = np.linspace(-1.58, 1.58, 45)
    ribbon = [tube(band(arc), 6.8, 9)]
    edge = [tube(band(arc, 3, 6), 1.6, 6)]
    shell, white, buttons = [], [], []
    for s in (-1, 1):
        # Shorter, slightly wider/plumper feline ears tilted gently outward.
        def ear(rows):
            t, width, d, z = np.array(rows).T[:, :, None]
            a = head._angle(20)
            theta = s*(.72 - .07*t + width*np.cos(a))
            v = band(theta, 0, z+d*np.sin(a))
            v += head._xyz(s*48*t, t*82, -t*10)
            return _loft(v, reverse=s<0)
        shell.append(ear([(0,.29,15,0),(.08,.335,21,0),(.22,.325,22,0),
                          (.72,.135,17,0),(.93,.065,10,0),(1,.028,5,0)]))
        white.append(ear([(.20,.215,5,21),(.26,.225,6,21),(.68,.075,5,18),(.82,.014,2,15)]))
        foot = s*np.linspace(.44, 1.06, 15)
        ribbon.append(tube(band(foot, 2, 13), [6]+[8.5]*13+[6], 10))
        edge.append(tube(band(foot, 0, 21), 1.5, 6))
        for loc in (.51, 1.01):
            buttons.append(ellipsoid(band(s*loc, 2, 22), (4.6, 4.6, 3.2), 10, 6))
        clasp = np.linspace(1.06, 1.27, 9)
        ribbon.append(tube(band(s*clasp, 1, 6), [7, 8, 9, 9, 9, 8.5, 7.5, 6.5, 4]))
        edge.append(tube(band(s*clasp, 5, 12), 1.4, 6))
    head._part(add,'Headband','#272333',ribbon)
    head._part(add,'HeadbandEdge','#888b9b',edge)
    head._part(add,'CatClips','#262231',shell)
    head._part(add,'InnerEars','#fff7e8',white)
    head._part(add,'ClipStuds','#dce3ec',buttons)

    # Cute delicate silver ribbon bow + bead chain + cat paw charm on her left clip.
    anchor = band(1.01, 2, 22)
    bow = [
        ellipsoid(anchor+[-9, -6, 6], (9, 5.5, 3.8), 10, 6),
        ellipsoid(anchor+[9, -6, 6], (9, 5.5, 3.8), 10, 6),
        ellipsoid(anchor+[0, -6, 8], (4.2, 4.2, 3.2), 8, 5),
    ]
    head._part(add, 'RibbonBow', '#d3dae5', bow)

    chain = []
    path = _curve([anchor+[0,-9,4],(214,938,84),(232,906,96),(236,876,102)],steps=4)
    chain.append(tube(path,1.5,6))
    for point in path[::2]:
        chain.append(ellipsoid(point,(3.8,3.8,3.8),8,5))
    chain.append(tube([(236,876,102),(236,851,102)],2.0,6))
    chain.append(ellipsoid((236,845,102),(14,11.5,5.5),14,7))
    for x,y in [(-16,10),(-6,18.5),(6,18.5),(16,10)]:
        chain.append(ellipsoid((236+x,845+y,102),(5.2,7.0,4.5),10,6))
    head._part(add,'PawChain','#c7d0de',chain)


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
    if tall:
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
        return

    # Fluffier round-cheeked cream teddy bear + tiny black 3wa tag matching the design sheet.
    fur = [ball(0,9,0,35,30,24), ball(0,-24,0,27,26,20)]
    accents, pads, eyes = [], [], []
    for s in (-1,1):
        fur.extend([ball(s*26,31,-1,13,13,9), ball(s*29,-21,3,11,16,11),
                    ball(s*17,-44,10,13.5,12.5,12.5)])
        accents.append(ball(s*26,31,6,7.5,7.5,3.2))
        pads.append(ball(s*17,-44,21,8.5,7.2,4.2))
        eyes.append(ball(s*13,11,21,3.2,4.1,3.2))
    group('BearPlush','#f2e1c5',fur)
    group('BearPads','#c98f61',pads+accents)
    group('BearMuzzle','#fffaf0',[ball(0,2,22,12.5,9.5,6.2)])
    group('BearFace','#351d24',eyes+[ball(0,5,28,4.6,3.1,2.6)])
    group('BearBow','#f97316',[ball(-7.5,-15,19,8.5,6,4),ball(7.5,-15,19,8.5,6,4),ball(0,-15,22,4.2,4.2,4)])
    # Tiny crisp black hang-tag neatly in front of the bear's left hip.
    tag = [ball(39,-31,22,11,15,1.6)]
    group('BearTag','#141822',tag)
    y_t, x_t = np.mgrid[0:32, 0:64]+.5
    tag_rgb = np.zeros((32, 64, 3)) + [.006, .01, .022]
    def stroke(path):
        for (a0,b0),(c0,d0) in zip(path,path[1:]):
            tt = np.clip(((x_t-a0)*(c0-a0)+(y_t-b0)*(d0-b0))/((c0-a0)**2+(d0-b0)**2),0,1)
            tag_rgb[(x_t-a0-tt*(c0-a0))**2+(y_t-b0-tt*(d0-b0))**2 <= 2.6**2] = 1
    stroke([(7,8),(17,8),(18,14),(12,16),(19,19),(17,24),(7,24)])
    stroke([(23,12),(27,24),(31,14),(35,24),(39,12)])
    aa = np.linspace(0,2*np.pi,18)
    stroke(list(zip(48+5.5*np.cos(aa),19+5.5*np.sin(aa))))
    stroke([(54,12),(54,24)])
    v_f = np.array([[28.5,-24,23.9],[49.5,-24,23.9],[49.5,-38,23.9],[28.5,-38,23.9]]) + BEAR_CENTER + [0,4,0]
    f_f = np.array([[0,2,1],[0,3,2]])
    uv_f = np.array([[0,0],[1,0],[1,1],[0,1]], dtype=float)
    add('BearTagText','#ffffff',anchor+v_f/1000,f_f,'BearSwing',
        pigment=(uv_f,_png(tag_rgb)),rigid=(anchor,bear_scale(tall)))


def build_character(add, tall=False):
    from xiaomi_body import build_body
    _face(add,tall)
    _frames(add,tall)
    _hair(add,tall)
    _clips(add,tall)
    build_body(add,tall)
    _bear(add,tall)
