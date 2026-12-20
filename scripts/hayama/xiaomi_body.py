"""Xiaomi's hooded jacket, belted shorts and platform trainers in comic bind space."""
import numpy as np

import body
import head
from geometry import ellipsoid, rings, tube
from hands import FINGERS, _digits, _inlay, add_fingers, add_forearm
from tall_face import _png


_JACKET = {
    'Hoodie': '#f5f2ec', 'Hood': '#f5f2ec', 'HoodRib': '#dedbd8',
    'Sleeves': '#f5f2ec', 'Cuffs': '#e6e1db', 'HoodStitches': '#a39792',
    'Pockets': '#fbf9f4', 'SleeveCrease': '#c2b8af', 'Gather': '#c0b6b1',
}
_COLORS = dict(body._COLORS, **_JACKET, BlackTop='#1f2937', ZipTape='#393a44',
               ZipTeeth='#d0cecc', Drawstrings='#fffdfa', Eyelets='#222631', Aglets='#f97316',
               Shorts='#1f2937', Turnups='#303949', Seams='#505767', Belt='#14141c',
               Buckle='#eee0c8', BeltTab='#f97316', Socks='#f8f4ee', Welt='#f0ebe7',
               WorkwearSole='#f97316', Sneakers='#fffdf8', ToeCaps='#161923',
               Laces='#fffdfa', ShoeTrim='#333644', HeelTab='#f97316')
_Q_COLORS = dict(_COLORS, Skin='#ffdfc2', HoodStitches='#cdc4be',
                 SleeveCrease='#d9d1cb', Gather='#d7cfc9', HoodRib='#e8e4df',
                 Cuffs='#eeeae4', Buckle='#f2e4ce', Shorts='#212836',
                 Turnups='#333d4f', BlackTop='#1f2735', Socks='#fbf8f3',
                 PalmCrease='#e7ae97', PalmPad='#f8cdb6', Nail='#ffece8')


# Oversized shell over a fitted black tank. The waist gathers above a narrower,
# lower rib band, opening at the front and dropping a little farther at the back.
_COAT = np.array([
    (.300,.222,.166,.137), (.305,.231,.171,.135), (.329,.234,.170,.126),
    (.336,.253,.183,.122), (.350,.268,.194,.119), (.371,.272,.196,.113),
    (.398,.266,.192,.097), (.43,.266,.190,.084), (.48,.252,.185,.074),
    (.516,.245,.179,.071), (.549,.243,.16,.073), (.572,.225,.15,.077),
    (.59,.184,.135,.085), (.604,.135,.112,.089),
]).T


def _drape(x,y,z):
    # The shell, pocket opening, binding and zip all use this same folded surface.
    low = np.clip((.485-y)/.15,0,1)
    a = np.arctan2(x,z)
    gather = np.exp(-((y-.35)/.037)**2)
    fold = .009*gather*np.sin(17*a+28*y) + .005*low*np.cos(9*a-13*y)
    sag = (.015*np.cos(a)+.004*np.sin(5*a)+.004*np.sin(a))*low
    return head._xyz(x+fold*np.sin(a),y+sag,z+fold*np.cos(a))


def _jacket(put, line, tall):
    bind = body._trunk
    shell = np.array([body._jacket_row(*row) for row in _COAT.T])
    if tall:
        shell = shell.reshape(len(shell),2,45,3)[:,:,::2].reshape(len(shell),46,3)
    shell = _drape(*shell.transpose(2,0,1))
    put('Hoodie', body._loft(shell[2:], ribbon=True), bind)
    put('HoodRib', body._loft(shell[:3], ribbon=True), bind)
    line('HoodStitches', shell[2,:len(shell[2])//2], .0019 if tall else .0013, bind)
    top_rows = [
        (.356,.163,.12),(.378,.168,.125),(.43,.166,.126),(.48,.17,.128),
        (.516,.173,.125),(.55,.177,.118),(.572,.163,.11),(.59,.135,.095),(.604,.104,.076)]
    if not tall:
        top_rows = [
            (.356,.158,.116),(.378,.162,.121),(.43,.160,.121),(.48,.163,.123),
            (.516,.164,.120),(.548,.164,.112),(.568,.148,.102),(.582,.118,.085),(.589,.095,.072)]
    put('BlackTop', rings([(0,y,0,w,d) for y,w,d in top_rows],
        n=16 if tall else 28,power=body._POWER), bind)
    neck_rows = ([(0,.553,.051,.052,.053), (0,.575,.041,.065,.071),
                  (0,.604,.014,.079,.083), (0,.669,0,.083,.084)] if tall else
                 [(0,.548,.034,.041,.043), (0,.572,.024,.047,.050),
                  (0,.604,.010,.053,.056), (0,.669,0,.057,.059)])
    put('Skin', rings(neck_rows),
        lambda x,y,z: body._blend('neck','head',y,.594,.66))

    # The dropped hood tapers to a centre seam behind the shoulder blades.
    hood = [(.415,-.186,.027,.012), (.429,-.191,.092,.03), (.465,-.181,.146,.045),
            (.512,-.163,.18,.061), (.543,-.148,.184,.077), (.562,-.136,.17,.086),
            (.58,-.122,.163,.083), (.598,-.109,.135,.065), (.606,-.098,.106,.041)]
    if not tall:
        hood = [(.428,-.175,.030,.012), (.442,-.182,.094,.030), (.474,-.173,.142,.044),
                (.514,-.158,.168,.058), (.542,-.144,.166,.070), (.558,-.133,.152,.074),
                (.571,-.121,.138,.066), (.583,-.110,.114,.050), (.590,-.102,.088,.034)]
    put('Hood', rings([(0,y,z,w,d) for y,z,w,d in hood],n=20), bind)
    line('HoodStitches', [(0,y,z-d) for y,z,w,d in hood], .002 if tall else .0013, bind)
    for s in (-1,1):
        def front(x, y, lift):
            rx, rz = (np.interp(y,_COAT[0],p) for p in _COAT[1:3])
            z = rz*max(0,1-abs(x/rx)**(2/body._POWER))**(body._POWER/2)
            return _drape(s*x,y,z) + [0,0,lift]

        # Both zip strips meet along the same ridge. Sample at the coat rings
        # and in between, so the fitted chest doesn't engulf the metal edging.
        levels = np.unique(np.r_[_COAT[0,:12],np.linspace(.30,.572,22)])
        gaps = np.interp(levels,_COAT[0],_COAT[3])
        for key,l,r in [('ZipTape',-.001,.010), ('ZipTeeth',-.006,-.001)]:
            grid = [[front(gap+l,y,.005),front(gap+r,y,.005)]
                    for gap,y in zip(gaps,levels)]
            put(key,head._grid(np.array(grid),flip=s<0),bind)
        pocket = [(.345,.145,.196), (.35,.131,.207), (.37,.128,.213),
                  (.394,.138,.216), (.427,.173,.216), (.438,.194,.208)]
        put('Pockets', body._panel(pocket,front,.009), bind)
        line('HoodStitches', [front(x,y,.011) for y,x,_ in pocket[1:]], .0028 if tall else .0016, bind)
        # Pleats fan out from the ribbing and soften along the pocket edges.
        for a,b in [((.15,.33),(.189,.372)), ((.196,.33),(.226,.353)),
                    ((.108,.401),(.147,.433))]:
            path = [front(*v,.011) for v in np.linspace(a,b,6)]
            line('Gather',path,[.0006,.0026,.003,.0024,.0016,.0004],bind)
        if tall:
            collar = [(s*x,y,z) for x,y,z in [
                (.074,.534,.148),(.092,.564,.134),(.122,.586,.101),(.137,.599,.024),
                (.14,.595,-.05),(.13,.578,-.128),(.087,.57,-.161),(0,.565,-.181)]]
            put('Hood', tube(collar,[.02,.038,.048,.053,.054,.052,.048,.044],12),bind)
            line('HoodStitches', [(s*x,y,z) for x,y,z in [
                (.074,.536,.169),(.093,.582,.168),(.122,.621,.132),(.137,.649,.043),
                (.14,.647,-.045),(.13,.619,-.157),(.087,.595,-.203),(0,.584,-.221)]],
                .0019,bind)
        else:
            # Lower, open collar framing a visible sliver of Xiaomi's neck.
            collar = [(s*x,y,z) for x,y,z in [
                (.082,.528,.140),(.104,.552,.122),(.130,.569,.088),(.142,.578,.018),
                (.140,.576,-.052),(.126,.564,-.122),(.084,.558,-.154),(0,.555,-.172)]]
            put('Hood', tube(collar,[.018,.030,.037,.040,.041,.039,.036,.033],12),bind)
            line('HoodStitches', [(s*x,y,z) for x,y,z in [
                (.082,.530,.156),(.104,.565,.146),(.130,.593,.112),(.142,.612,.032),
                (.140,.610,-.048),(.126,.590,-.142),(.084,.578,-.182),(0,.570,-.198)]],
                .0013,bind)
        # Slightly uneven cords with orange dipped ends, proud of both panels.
        end = (.48 if tall else .45)+.007*s
        cord = [front(.09,.551,.027),front(.101,.54,.02),front(.102,.52,.018),
                front(.098,end,.013)]
        put('Eyelets', ellipsoid(cord[0],(.012,.006 if tall else .011,.008),10,5),bind)
        line('Drawstrings',cord,.005,bind)
        tip = np.array(cord[-1])
        line('Aglets',[tip,tip-[0,.009 if tall else .016,0]],.006,bind)


_SLEEVE = np.array([
    (.117,.045,.076),(.156,.059,.092),(.185,.071,.106),(.212,.082,.116),
    (.231,.09,.116),(.248,.091,.109),(.258,.096,.111),(.271,.098,.11),
    (.29,.1,.108),(.31,.1,.105),(.329,.098,.102),(.343,.098,.103),
    (.354,.096,.098),(.363,.092,.092),(.375,.098,.097),(.387,.105,.103),
    (.403,.111,.106),(.421,.112,.11),(.439,.109,.11),(.452,.103,.106),
    (.46,.095,.097),(.466,.085,.081),(.47,.068,.066),(.472,.054,.053),
]).T


def _sleeve(put, s, tall=False):
    # The armhole sits below the shoulder. Release the fullness at the elbow
    # and gather it again into the short ribbing just above the wrist.
    profile = _SLEEVE.copy()
    if not tall:
        # Slimmer upper arm, gentle blouson taper above the wrist cuff.
        profile[1:] *= np.interp(profile[0], [.12, .25, .36, .43, .472], [.90, .86, .84, .90, .88])
    p,f = rings([(s*x,.555,0,ry,rz) for x,ry,rz in profile.T],n=24,axis='x')
    sleeve = p[:-2].reshape(-1,24,3)
    x = profile[0,:,None]
    angle = np.arange(24)*np.pi/12
    gather = np.interp(x,[.375,.418,.458,.472,.478],[0,.3,1,.75,0])
    fold = np.sin(6*angle + 18*(x-.44)) + .33*np.sin(3*angle-.7)
    amp = .009 if tall else .0065
    sleeve[:,:,1:] += (amp*gather*fold)[:,:,None]*np.stack((np.cos(angle),np.sin(angle)),axis=1)
    sleeve[:,:,0] += s*(.005 if tall else .0035)*gather*np.cos(3*angle-.5)
    put('Sleeves',(p,f),body._arm)

    # Trace a dropped shoulder seam and three tapered creases along the
    # actual ring edges. Their endpoints remain inside the puffed silhouette.
    def stroke(rows, columns, width):
        path = sleeve[rows,columns]
        path[1:-1] = .25*(path[:-2]+2*path[1:-1]+path[2:])
        normal = path.copy()
        normal[:,0] = 0
        normal[:,1] -= .555
        normal /= np.linalg.norm(normal,axis=1,keepdims=True)
        across = np.cross(normal,np.gradient(path,axis=0))
        across /= np.linalg.norm(across,axis=1,keepdims=True)
        taper = .14+.86*np.sin(np.linspace(0,np.pi,len(path)))
        edge = width*taper[:,None]*across
        ridge = path+(.0024 if tall else .0022)*normal
        put('SleeveCrease',head._grid(np.stack((ridge-edge,ridge+edge))),body._arm)

    sw = 1. if tall else .72
    stroke(5,np.arange(-9,10),.0018*sw)
    stroke([12,12,13,13,13,14,15],np.arange(8,1,-1),.0027*sw)
    stroke([15,16,17,18,19,20,21],[9,8,7,6,6,5,5],.0024*sw)
    stroke([17,18,19,20,21,22],[4,3,3,3,2,2],.002*sw)
    cuff = ([(.465,.054,.056),(.47,.063,.063),(.478,.062,.061),
             (.494,.052,.051),(.498,.045,.046)] if tall else
            [(.466,.046,.048),(.471,.054,.054),(.479,.052,.052),
             (.494,.041,.041),(.498,.035,.037)])
    put('Cuffs',rings([(s*x,.555,0,ry,rz) for x,ry,rz in cuff],axis='x'),body._arm)
    if tall:
        add_forearm(put,s,body._arm,[
            (.45,.555,.033,.034),(.477,.555,.035,.036),(.495,.555,.034,.036),
            (.502,.555,.034,.037),(.51,.555,.033,.037),(.518,.554,.031,.039),
            (.526,.553,.031,.042),(.535,.552,.031,.046),(.545,.55,.027,.049),
            (.554,.549,.021,.047),(.56,.548,.012,.037)])
        add_fingers(put,s)
    else:
        _q_hand(put,s,body._arm)


def _q_hand(put, sign, bind):
    """Dainty feminine wrist, soft oval palm, slender tapered fingers and almond nails."""
    side = 'left' if sign > 0 else 'right'
    # Slender wrist gracefully flaring into a soft compact oval palm, thinner toward knuckles.
    rows = np.array([
        (.450, .555, .027, .029), (.476, .555, .026, .028), (.492, .555, .023, .027),
        (.501, .554, .022, .028), (.510, .553, .023, .031), (.520, .552, .024, .035),
        (.531, .551, .023, .038), (.541, .550, .020, .039), (.549, .549, .016, .037),
        (.555, .548, .013, .034), (.560, .548, .009, .027),
    ])
    xs_src = rows[:, 0]
    xs = np.unique(np.r_[xs_src, np.linspace(.495, .560, 27)])
    xs = xs[np.r_[True, np.diff(xs) > .00025]]
    cy, ry, rz = (np.interp(xs, xs_src, values) for values in rows[:, 1:].T)
    n = 36
    skin, faces = rings(np.stack((sign*xs, cy, xs*0, ry, rz), axis=1),
                        n=n, power=.94, axis='x')
    surface = skin[:-2].reshape(-1, n, 3)
    px, py, pz = surface.transpose(2, 0, 1)
    palm = np.clip((cy[:, None]-py)/ry[:, None], 0, 1)
    def mound(cx, cz, length, width):
        return np.exp(-((sign*px-cx)/length)**2 - ((pz-cz)/width)**2)
    # Soft pillowy thumb pad & pinky heel; gentle smooth dorsal arch (no hard knuckle ledges).
    py -= palm*(.0046*mound(.520, .020, .016, .014) + .0025*mound(.520, -.020, .017, .014)
                - .0016*mound(.532, -.002, .015, .016))
    for _, base, center, _, _ in FINGERS:
        py += (.0009-.0020*palm)*mound(base-.007, center*.88, .010, .008)
    put('Skin', (skin, faces), bind)

    # Ultra-soft blush pad shading & just two delicate hairline palm creases.
    def mark(color, x, z, rise=.00024):
        row = np.interp(x, xs, np.arange(len(xs)))
        offset = np.clip(z/np.interp(x, xs, rz), -.98, .98)
        col = n/2 - n/(2*np.pi)*np.arcsin(np.sign(offset)*np.abs(offset)**(1/.94))
        _inlay(put, color, surface, row, col, bind, rise)

    t = np.linspace(-1, 1, 13)[:, None]
    cross = np.linspace(-1, 1, 5)[None, :]
    taper = np.sqrt(1.015-t*t)
    mark('PalmPad', .519+.012*t, .015+.006*t+.005*t*t+.004*cross*taper, .00022)
    mark('PalmPad', .519+.011*t, -.024-.004*t+.003*t*t+.003*cross*taper, .00022)
    stroke = np.array([[-1, 1]]) * (.00058-.00046*t*t)
    mark('PalmCrease', .518+.012*t, .005+.003*t+.009*t*t+stroke, .00018)
    mark('PalmCrease', .536+.002*t+.002*t*t+stroke, -.006+.018*t, .00018)

    # Slimmer, softly tapered fingers along the exact bone pivots so rigging stays exact.
    slim = {'Index': .0089, 'Middle': .0091, 'Ring': .0086, 'Little': .0076, 'Thumb': .0102}
    # Slightly closer-set finger centerlines at the tips read softer and more feminine.
    for names, path, _ in _digits(side, sign):
        key = next(k for k in slim if k in names[0])
        is_thumb = key == 'Thumb'
        chain = [side+'Hand', *names]
        # Blend vertices smoothly to bone axes while drawing narrower graceful shafts.
        r0 = slim[key]
        p_mesh = path.copy()
        if not is_thumb:
            # Draw fingers softly closer together toward the middle finger.
            p_mesh[:, 2] = path[0, 2]*.88 + .0014*np.sign(-path[0, 2])*np.array([0, .4, .75, 1])
            p_mesh[:, 0] += sign*np.array([0, .001, .002, .003])
        else:
            # Slightly softer graceful thumb resting nearer the palm edge.
            p_mesh[:, 2] -= np.array([.002, .005, .006, .006])
        centers, radii = [], []
        for i, profile in enumerate((
            [(-.42, 1.08), (0, 1.00), (.38, .93), (.70, .89), (.90, .88)],
            [(0, .87), (.28, .82), (.58, .79), (.82, .77)],
            [(0, .76), (.34, .71), (.60, .63), (.80, .50), (.94, .31), (1, .14)],
        )):
            for u, size in profile:
                centers.append(p_mesh[i] + u*(p_mesh[i+1]-p_mesh[i]))
                radii.append(r0*size)
        axis = path[-1]-path[0]
        axis /= np.linalg.norm(axis)
        stops = path @ axis
        widths = .44*np.minimum(np.diff(stops), np.diff(stops)[[0, 0, 1]])
        def digit_bind(x, y, z, stops=stops, widths=widths, axis=axis, chain=chain):
            distance = np.dot((x, y, z), axis)
            for idx, w in enumerate(widths):
                u = .5 + (distance-stops[idx])/(2*w)
                if u <= 0:
                    return {chain[idx]: 1.}
                if u < 1:
                    u = u*u*(3-2*u)
                    return {chain[idx]: 1-u, chain[idx+1]: u}
            return {chain[-1]: 1.}
        dn = 20
        dskin, dfaces = tube(centers, radii, n=dn)
        dsurf = dskin[:-2].reshape(-1, dn, 3)
        # Slightly ovalize fingers flatter (wider in Z than Y) for a delicate sculpted look.
        c_arr = np.asarray(centers)[:, None, :]
        rel = dsurf - c_arr
        if not is_thumb:
            rel[..., 1] *= .84
            rel[..., 2] *= 1.06
        else:
            rel[..., 1] *= .90
        dsurf[:] = c_arr + rel
        if not is_thumb:
            yy = dsurf[9:, :, 1]
            yy[:] -= np.maximum(0, yy-.552)*.26
        put('Skin', (dskin, dfaces), digit_bind)

        # Dainty rosy-shell rounded almond nails, skipping harsh knuckle crease rings.
        radial = dsurf - c_arr
        def dmark(color, row, angle, direction, rise=.00026):
            phase = np.unwrap(np.arctan2(radial[:, dn//4] @ direction, radial[:, 0] @ direction))
            col = (np.interp(row, np.arange(len(phase)), phase)+angle)*dn/(2*np.pi)
            _inlay(put, color, dsurf, row, col, digit_bind, rise)
        nail_dir = (0, .42, 1) if is_thumb else (0, 1, 0)
        palm_dir = (0, -1, -.35) if is_thumb else (0, -1, 0)
        tt = np.linspace(-1, 1, 13)[:, None]
        cc = np.linspace(-1, 1, 7)[None, :]
        almond = np.sqrt(np.maximum(.01, 1.01-tt**2)) * (1 - .14*tt)
        dmark('Nail', 11.45+1.38*tt, .46*cc*almond, nail_dir, .00024)
        # Very faint delicate single joint crease on the inner side only.
        hw = np.array([[-1, 1]]) * (.085 - .070*tt*tt)
        dmark('PalmCrease', 5.05+.12*tt*tt+hw, tt*.42, palm_dir, .00016)


def _badge(add, tall):
    # Custom lettering keeps the patch reproducible without installed fonts.
    y,x = np.mgrid[0:128,0:256]+.5
    rgb = np.zeros((*x.shape,3)) + [.005605,.009134,.020289]  # #111827, linear
    edge = np.minimum(np.minimum(x,256-x),np.minimum(y,128-y))
    rgb[(edge>6)&(edge<9)] = [.16,.18,.21]
    rgb[(y>118)&(y<123)&(x>161)&(x<227)] = [1,.173,.008]

    def ink(path):
        for (a,b),(c,d) in zip(path,path[1:]):
            t = np.clip(((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2),0,1)
            rgb[(x-a-t*(c-a))**2+(y-b-t*(d-b))**2 <= 7**2] = 1

    ink([(32,35),(42,29),(56,29),(66,34),(70,43),(68,51),(61,58),(49,61),
         (62,63),(71,69),(74,78),(71,89),(63,96),(48,98),(37,95),(29,89)])
    ink([(92,49),(106,97),(124,54),(141,97),(156,49)])
    arc = np.linspace(0,2*np.pi,36)
    ink(list(zip(196+22*np.cos(arc),74+23*np.sin(arc))))
    ink([(219,50),(219,97)])

    # Positive X is her left upper arm. Read across +Y and down +X once
    # the arm drops. The longer limb needs a shorter patch in source space.
    v,u = np.mgrid[0:7,0:17]/np.array([6,16])[:,None,None]
    angle = (u-.22)*(1.42 if tall else 1.24)
    x = .299+(v-.5)*(.032 if tall else .056)
    profile = _SLEEVE.copy()
    if not tall:
        profile[1:] *= np.interp(profile[0], [.12, .25, .36, .43, .472], [.90, .86, .84, .90, .88])
    ry,rz = (np.interp(x,profile[0],row)+.0028 for row in profile[1:])
    p,f = head._grid(np.stack((x,.555+ry*np.sin(angle),rz*np.cos(angle)),axis=-1),flip=True)
    uv = np.column_stack((u.ravel(),v.ravel()))
    add('Sleeve3wa','#ffffff',p,f,[body._arm(*point) for point in p],pigment=(uv,_png(rgb)))


def _shorts(put, line, tall):
    # Retain the common joined inseam and pelvis weights above the cuffs.
    def crop(key, shape, bind):
        if key != 'Denim':
            return
        p,f = shape
        faces = f[(p[f,1]>=.26).all(axis=1)]
        if not len(faces):
            return
        used, indices = np.unique(faces,return_inverse=True)
        v = p[used]*[.91,1,.96]
        put('Shorts',(v,indices.reshape(-1,3)),bind)
    body._trousers(crop,lambda *args: None,lambda *args,**kwargs: None)
    put('Belt',rings([(0,y,0,w,d) for y,w,d in [
        (.352,.179,.13),(.357,.189,.137),(.379,.185,.136),(.383,.18,.133)]],
        n=32,power=.76),'hips')
    dy = .005 if tall else .009
    line('Buckle',[(x,.368+y,.14) for x,y in [
        (-.036 if tall else -.030,-dy),(.036 if tall else .030,-dy),
        (.036 if tall else .030,dy),(-.036 if tall else -.030,dy),
        (-.036 if tall else -.030,-dy)]],
        .0024 if tall else .003, 'hips')
    line('Buckle',[(0,.368,.142),(.036 if tall else .030,.368,.142)], .0015 if tall else .002, 'hips')
    for s in (-1,1):
        put('BeltTab' if s>0 else 'Turnups',
            rings([(s*.082,y,.134,.009,.007) for y in (.35,.384)],n=12,power=.58),'hips')
        put('Turnups',rings([(s*.1,y,.001,w,d) for y,w,d in [
            (.243,.088,.1),(.246,.096,.107),(.261,.098,.111),(.266,.094,.109)]],
            power=.8),body._leg)
        line('Seams', [(s*x,y,0) for x,y in [(.198,.247),(.199,.264),(.194,.286),
                                            (.196,.31),(.196,.325),(.184,.348)]],
             .002, body._leg)
        leg_rows = ([( .067,0,.037,.041),(.092,0,.04,.043),(.11,-.004,.05,.055),
                     (.13,-.003,.054,.058),(.148,.003,.053,.056),(.16,.009,.053,.057),
                     (.178,.008,.055,.059),(.21,.005,.065,.071),(.24,.003,.076,.083),
                     (.265,.002,.08,.09),(.281,0,.075,.084)] if tall else
                    [(.067,0,.035,.039),(.094,.001,.040,.043),(.115,.000,.047,.051),
                     (.138,.002,.050,.054),(.158,.005,.051,.055),(.178,.005,.055,.059),
                     (.21,.004,.064,.069),(.24,.002,.074,.081),(.265,.001,.079,.087),
                     (.281,0,.074,.082)])
        put('Skin', rings([(s*.111,y,z,w,d) for y,z,w,d in leg_rows]),body._leg)
        put('Socks', rings([(s*.111,y,0,w,w+.004) for y,w in [
            (.066,.041),(.085,.045),(.097,.048),(.104,.05),(.108,.055),(.111,.053)]]),
            body._leg)


def _shoes(put, line, s, tall=False):
    foot = ('left' if s>0 else 'right')+'Foot'
    def local(x,y,z):
        return s*(.111+.969*x+.247*z),y,.969*z-.247*x

    def layer(key, rows):
        v,f = rings([(0,y,z,w,d) for y,z,w,d in rows],power=.78)
        put(key,(np.array([local(*p) for p in v]),f),foot)

    if tall:
        layer('WorkwearSole',[(0,.026,.069,.083),(.003,.026,.076,.09),(.012,.026,.076,.09)])
        layer('Welt',[(.009,.026,.075,.088),(.013,.026,.078,.091),
                      (.026,.026,.078,.09),(.031,.026,.074,.088)])
        upper = np.array([(.029,.026,.073,.086),(.036,.026,.072,.085),(.045,.024,.071,.081),
                          (.055,.019,.067,.074),(.064,.013,.061,.066),(.076,.003,.056,.059),
                          (.088,0,.054,.055),(.092,0,.05,.053)])
        layer('Sneakers',upper)
        layer('ToeCaps',[(.029,.077,.063,.039),(.035,.077,.064,.039),(.045,.071,.059,.04),
                         (.054,.063,.044,.035),(.057,.062,.035,.031)])
        layer('ShoeTrim',[(.027,.026,.075,.09),(.031,.026,.075,.09)])
        for i in range(3):
            def vamp(x):
                y = .058+.008*i-.003*(x/.029)**2
                z,w,d = (np.interp(y,upper[:,0],row) for row in upper.T[1:])
                return local(x,y,z + d*(1-abs(x/w)**(2/.78))**.39)
            path = [vamp(x) for x in np.linspace(-.03,.03,9)]
            line('ShoeTrim',path,.005,foot)
            line('Laces',np.array(path)+[0,.0019,.003],.0036,foot)
        line('HeelTab',[local(0,y,z) for y,z in [
            (.056,-.053),(.08,-.056),(.096,-.062),(.099,-.054),(.089,-.05)]],.007,foot)
        line('ShoeTrim',[local(x,y,z) for x,y,z in [
            (.068,.031,.061),(.065,.046,.055),(.061,.056,.042),(.054,.072,.014)]],.006,foot)
        return

    # Chunkier sculpted streetwear trainers with flared sole and layered panels.
    layer('WorkwearSole',[(0,.024,.072,.088),(.004,.023,.080,.096),(.014,.023,.081,.097)])
    layer('Welt',[(.012,.022,.079,.094),(.018,.020,.083,.099),
                  (.030,.021,.081,.096),(.036,.024,.076,.090)])
    upper = np.array([(.034,.025,.074,.087),(.042,.024,.072,.084),(.051,.021,.069,.079),
                      (.060,.016,.064,.072),(.069,.010,.059,.064),(.079,.003,.055,.058),
                      (.089,0,.053,.054),(.093,0,.049,.052)])
    layer('Sneakers',upper)
    layer('ToeCaps',[(.034,.079,.062,.036),(.040,.078,.063,.036),(.049,.072,.057,.035),
                     (.056,.065,.042,.030),(.059,.063,.033,.026)])
    layer('ShoeTrim',[(.032,.025,.076,.091),(.036,.025,.076,.091)])
    # Sculpted side accent arch and orange collar highlight (kept off rear heel).
    for side in (-1, 1):
        line('ShoeTrim',[local(side*x,y,z) for x,y,z in [
            (.073,.036,.056),(.070,.052,.047),(.064,.062,.026),
            (.059,.065,-.006),(.060,.056,-.022)]],.0052,foot)
        line('HeelTab',[local(side*x,y,z) for x,y,z in [
            (.079,.022,-.018),(.081,.024,.008),(.078,.023,.032)]],.0042,foot)
    for i in range(3):
        def vamp(x):
            y = .061+.0078*i-.0026*(x/.028)**2
            z,w,d = (np.interp(y,upper[:,0],row) for row in upper.T[1:])
            return local(x,y,z + d*(1-abs(x/w)**(2/.78))**.39)
        path = [vamp(x) for x in np.linspace(-.028,.028,9)]
        line('ShoeTrim',path,.0042,foot)
        line('Laces',np.array(path)+[0,.0018,.0028],.0036,foot)
    line('HeelTab',[local(0,y,z) for y,z in [
        (.054,-.054),(.078,-.058),(.095,-.064),(.098,-.055),(.088,-.050)]],.0072,foot)


def build_body(add, tall=False):
    batches = {}
    palette = _COLORS if tall else _Q_COLORS
    def put(key, shape, bind):
        p,f = shape
        a,b,c = p[f].transpose(1,0,2)
        if (a*np.cross(b,c)).sum()<0:
            f = f[:,::-1]
        vertices,faces,weights = batches.setdefault(key,([],[],[]))
        faces.extend(f+len(vertices))
        vertices.extend(p)
        weights.extend([{bind:1.}]*len(p) if isinstance(bind,str) else [bind(*v) for v in p])

    def line(key, path, width, bind):
        put(key,tube(path,width,6),bind)

    _jacket(put,line,tall)
    _shorts(put,line,tall)
    for s in (-1,1):
        _sleeve(put,s,tall)
        _shoes(put,line,s,tall)
    for key,(p,f,skin) in batches.items():
        name = 'Workwear'+key if key in ('Skin','PalmCrease','PalmPad','Nail') else key
        add(name,palette[key],np.asarray(p),np.asarray(f),skin,
            tint='jacket' if key in _JACKET else None)
    _badge(add,tall)
