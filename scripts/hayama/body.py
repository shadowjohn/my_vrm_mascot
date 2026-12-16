"""Hayama's T-pose work clothes and body. Dimensions are fractions of scalp height."""
import numpy as np

from geometry import ellipsoid, rings, tube
from hands import add_fingers, add_forearm


_COLORS = {
    'Canvas': '#365e9f', 'Fold': '#416bb2', 'Denim': '#345999',
    'Stitch': '#14223f', 'Crease': '#263f70', 'Cotton': '#fff8ef',
    'Rib': '#e4d7d0', 'Skin': '#ffd0a2', 'Leather': '#504342',
    'PalmCrease': '#da885d', 'PalmPad': '#ffc395', 'Nail': '#ffe5c7',
    'Sole': '#342c2d', 'Ink': '#1b1416', 'Snap': '#ede6db',
    'WrenchSteel': '#d9d6d4', 'WrenchEdge': '#29212a', 'WrenchGlint': '#fffbf4',
}


def _blend(a, b, value, low, high):
    t = min(1., max(0., (value - low) / (high - low)))
    t = t*t*(3 - 2*t)
    return {a: 1.} if t == 0 else {b: 1.} if t == 1 else {a: 1.-t, b: t}


def _trunk(x, y, z):
    # Spread the lean across the jacket, keeping the lining, detailing and
    # pockets on the same surface. The belt itself stays fixed to the hips.
    torso = float(np.interp(y, [.343,.375,.411,.472,.521], [0,.17,.48,.91,1]))
    chest = float(np.interp(y, [.408,.521], [0,1]))
    weights = {'hips': 1-torso, 'spine': torso*(1-chest), 'chest': torso*chest}
    return {joint: weight for joint,weight in weights.items() if weight > 0}


def _sleeve_bind(x, y, z):
    side = 'left' if x > 0 else 'right'
    d = abs(x)
    if d < .14:
        return _blend('chest', side+'Shoulder', d, .096, .14)
    # A single rolled cuff follows the upper arm, independent of elbow flexion.
    t = min(1., (d-.14)/.144)
    if t == 0:
        return {side+'Shoulder': 1.}
    return {side+'UpperArm': 1.} if t == 1 else {
        side+'Shoulder': 1-t, side+'UpperArm': t}


def _arm(x, y, z):
    side = 'left' if x > 0 else 'right'
    d = abs(x)
    upper, lower = side + 'UpperArm', side + 'LowerArm'
    if d < .31:
        return _sleeve_bind(x,y,z)
    if d < .45:
        return _blend(upper, lower, d, .309, .415)
    return _blend(lower, side+'Hand', d, .48, .524)


def _leg(x, y, z):
    side = 'left' if x > 0 else 'right'
    thigh, shin = side + 'UpperLeg', side + 'LowerLeg'
    if y > .22:
        # The inner seam reaches full hip influence before both sides meet.
        inside = max(0., 1-abs(x)/.092)
        # The back stretches on a high step while the front folds below the
        # belt. Keep the fold together instead of crushing each row equally.
        level = y+.021*inside
        rows = [.220,.230,.260,.287,.310,.325,.346]
        rear = np.interp(level, rows, [0,.08,.25,.48,.70,.83,1])
        front = np.interp(level, rows, [0,.07,.26,.595,.63,.69,1])
        hip = float(rear + (front-rear)*min(1., max(0., (z+.024)/.076)))
        if 0 < hip < 1:
            return {thigh: 1-hip, 'hips': hip}
        return {'hips' if hip else thigh: 1.}
    # Let the cuff travel with the boot. A shin-only hem cuts across the
    # outsole as the ankle points down during toe-off.
    foot = float(np.interp(y, [.052,.119], [1,0]))
    # Carry the back of the fold farther with the shin. The front follows
    # the kneecap earlier to spread the stretch over the full bend.
    rows = [.098,.120,.139,.159,.181,.205,.218]
    front = np.interp(y, rows, [0,.115,.32,.53,.76,.96,1])
    rear = np.interp(y, rows, [0,.05,.21,.44,.68,.89,1])
    knee = float(front + (rear-front)*min(1., max(0., (.02-z)/.074)))
    weights = {side+'Foot':foot, shin:1-foot-knee, thigh:knee}
    return {bone:w for bone,w in weights.items() if w > 0}


def _loft(rows, ribbon=False):
    """Join closed contours, capping both ends with fans."""
    m, n = len(rows), len(rows[0])
    verts = np.array(rows, float).reshape(-1, 3)
    faces = []
    if ribbon:
        # Wide open lapels must be capped along their curve, not across the opening.
        for i in range(n//2-1):
            j = n-i-1
            caps = [(i,i+1,j), (i+1,j-1,j)]
            faces.extend(caps)
            faces.extend(tuple((m-1)*n+k for k in cap[::-1]) for cap in caps)
    else:
        verts = np.vstack([verts, verts[:n].mean(axis=0), verts[-n:].mean(axis=0)])
    for i in range(n):
        j = (i+1) % n
        if not ribbon:
            faces += [(m*n, i, j), (m*n+1, (m-1)*n+j, (m-1)*n+i)]
        for k in range(0, (m-1)*n, n):
            faces += [(k+i, k+i+n, k+j), (k+j, k+i+n, k+j+n)]
    return verts, np.array(faces)


def _panel(rows, project, top, base=-.002, segments=6):
    """Raised cloth with turned edges, laid against a curved surface."""
    contours = []
    for y, left, right in rows:
        xs = np.linspace(left, right, segments+1)
        front = [project(x, y, top) for x in xs]
        back = [project(x, y, base) for x in xs[::-1]]
        contours.append(front + back)
    return _loft(contours, ribbon=True)


_PLEAT_COLORS = {'PleatShade': 'Crease', 'PleatLight': 'Fold'}


def _tailor(put, material, shape, bind, stride, folds):
    """Replace neighbouring quads with a tapered pleat on the same skin.

    Each path runs between two rings. Its end points are existing vertices,
    so the ridge terminates without a T-junction or a loose overlay.
    """
    points, faces = shape
    a, b, c = points[faces].transpose(1,0,2)
    if (a*np.cross(b,c)).sum() < 0:
        faces = faces[:,::-1]
    keep = np.ones(len(faces), dtype=bool)
    verts = list(points)
    lanes = {material: [], 'PleatShade': [], 'PleatLight': []}
    for row, column, path, scale in folds:
        lower = row*stride + column + np.arange(len(path))
        upper = lower + stride
        # Only the triangles between these two rows are re-cut.
        patch = np.isin(faces, np.r_[lower, upper]).all(axis=1)
        if patch.sum() != 2*(len(path)-1) or not keep[patch].all():
            raise ValueError('Overlapping or incomplete clothing pleat')
        keep[patch] = False
        i, j = lower[:2]
        # The hem direction is reversed on the opposite side of the body.
        forward = any((i,j) in zip(tri,(tri[1],tri[2],tri[0])) for tri in faces[patch])
        mid = (points[lower]+points[upper])/2
        across = points[upper]-points[lower]
        normal = np.cross(np.gradient(mid,axis=0),across)
        normal *= (1 if forward else -1) / np.linalg.norm(normal,axis=1)[:,None]
        strips = []
        for k,(lo,hi,t) in enumerate(zip(lower,upper,path)):
            if k in (0,len(path)-1):
                strips.append([lo]+[lo if t == 0 else hi]*3+[hi])
                continue
            # The narrow shadow turns sharply into the softer upper plane.
            amount = scale*np.sin(np.pi*k/(len(path)-1))**.78
            half = min(.007*amount/np.linalg.norm(across[k]), .92*t, .92*(1-t))
            start = len(verts)
            for u, depth in ((t-half*.85,-.0014),(t,.0036),(t+half,.0004)):
                verts.append(points[lo]+across[k]*u+normal[k]*amount*depth)
            strips.append([lo,start,start+1,start+2,hi])
        for left,right in zip(strips,strips[1:]):
            for k, name in enumerate((material,'PleatShade','PleatLight',material)):
                a,b,c,d = left[k],right[k],left[k+1],right[k+1]
                for tri in ((a,b,c),(b,d,c)):
                    if len(set(tri)) == 3:
                        lanes[name].append(tri if forward else tri[::-1])
    points = np.asarray(verts)
    for name, triangles in lanes.items():
        group = np.asarray(triangles)
        if name == material:
            group = np.vstack((faces[keep],group))
        # Shared positions are evaluated by the very same bind function on
        # both sides of every material boundary, including asymmetric knees.
        indices, local = np.unique(group.ravel(), return_inverse=True)
        put(name, (points[indices], local.reshape(-1,3)), bind)


# y, half width, depth, centre front opening. The undershirt continues under the coat.
_COAT = np.array([
    [.339, .219, .152, .061], [.343, .224, .157, .061],
    [.367, .222, .155, .059], [.375, .218, .153, .058],
    [.393, .209, .151, .056], [.43, .208, .148, .052],
    [.482, .208, .144, .047], [.521, .216, .142, .044],
    [.546, .220, .139, .045], [.568, .212, .133, .054],
    [.585, .187, .121, .064], [.601, .147, .098, .071],
    [.610, .105, .082, .073]
]).T
_POWER = .79


def _front(x, y, delta=0):
    rx, rz = (np.interp(y, _COAT[0], row) for row in _COAT[1:3])
    return (x, y, delta + rz * max(0, 1-abs(x/rx)**(2/_POWER))**(_POWER/2))


def _jacket_row(y, rx, rz, gap):
    a = np.arccos((gap/rx)**(1/_POWER))
    angle = np.linspace(a, -np.pi-a, 45)
    def curve(values):
        return np.sign(values) * abs(values)**_POWER
    x, z = rx*curve(np.cos(angle)), rz*curve(np.sin(angle))
    return list(zip(x, np.full_like(x, y), z)) + list(zip(
        x[::-1]*.93, np.full_like(x, y), z[::-1]*.90))


def _jacket(put, line, stud):
    coat = [_jacket_row(*row) for row in _COAT.T]
    # Gather the waist above the welt and tension the side seam under each arm.
    paths = [(4,3,(0,.18,.29,.45,.69,1),.86),
             (5,5,(1,.63,.36,0),.66),
             (4,12,(1,.58,.34,.23,0),.77)]
    mirrored = [(row,len(coat[0])//2-col-len(path),path[::-1],scale)
                for row,col,path,scale in paths]
    _tailor(put,'Canvas',_loft(coat,ribbon=True),_trunk,len(coat[0]),paths+mirrored)
    put('Cotton', rings([(0,.364,0,.169,.129), (0,.378,0,.178,.138)] +
                        [(0, y, 0, rx*.89, rz-.007) for y, rx, rz, _ in
                         _COAT.T[4:]], n=32, power=_POWER), _trunk)
    put('Skin', rings([(0, .558, .047, .053, .049), (0, .581, .044, .077, .076),
                       (0, .610, .014, .081, .085), (0, .672, 0, .087, .085)]),
        lambda x, y, z: _blend('neck', 'head', y, .594, .66))
    line('Rib', [_front(x, .561+4.3*x*x, -.006) for x in np.linspace(-.068,.068,15)],
         .0032, _trunk)
    for i in (0, 3):
        line('Stitch', coat[i][:45], .0020, _trunk)
    # Back yoke and twin box pleats.
    collar = [_jacket_row(*row) for row in [
        (.596,.131,.109,.070),(.602,.133,.110,.067),
        (.619,.116,.099,.064),(.624,.102,.094,.062)]]
    put('Fold', _loft(collar, ribbon=True), _trunk)
    line('Stitch', collar[1][:45], .002, _trunk)
    line('Stitch', collar[-1][:45], .002, _trunk)
    for i, r in ((7, .0022), (8, .0012)):
        line('Stitch', coat[i][10:35], r, _trunk)
    for s in (-1, 1):
        def project(x, y, z):
            return _front(s*x, y, z)
        def back(x, y, z):
            u, v, w = project(x, y, z)
            return (u, v, -w)
        for x in (.095, .105):
            line('Stitch', [back(x,y,.0004) for y in _COAT[0,3:8]], .0017, _trunk)
        put('Fold', _panel([(.344,.079,.164), (.35,.072,.165), (.363,.071,.166),
                            (.369,.078,.164)], back, .005), _trunk)
        for x in (.088, .137):
            stud(back(x,.356,.006), _trunk)
        for offset, r in ((0,.0026), (.024,.0014)):
            line('Stitch', [project(gap+offset,y,.0006)
                            for y,rx,rz,gap in _COAT.T[:10]], r, _trunk)
        # Notched lapels. The tip stands clear of the shirt and breast pockets.
        lapel = [(.517,.041,.044), (.542,.045,.088), (.552,.049,.078),
                 (.556,.050,.086), (.557,.051,.132), (.571,.055,.126),
                 (.584,.061,.119), (.601,.068,.111), (.608,.072,.093)]
        put('Fold', _panel(lapel, project, .012, -.005), _trunk)
        edge = [(l,y) for y,l,r in lapel]+[(r,y) for y,l,r in lapel[::-1]]
        line('Stitch', [project(x,y,.012) for x,y in edge], .0024, _trunk)
        stud(project(.074,.356,.004), _trunk)
        if s < 0:
            for y in (.405,.461,.509):
                gap = np.interp(y, _COAT[0], _COAT[3])
                put('Stitch', ellipsoid(project(gap+.012,y,.001),(.004,.004,.003),10,6), _trunk)
        _pocket(put, line, stud, project, _trunk)
    _wrench(put, line)


def _pocket(put, line, stud, project, bind, base=-.002):
    # Local coordinates also apply on the outside of each thigh.
    pocket = [(.411,.10,.154), (.413,.090,.163), (.420,.086,.168),
              (.451,.085,.169), (.478,.084,.170), (.501,.084,.170)]
    flap = [(.468,.126,.128), (.475,.087,.167), (.478,.082,.172),
            (.502,.082,.172), (.505,.086,.168)]
    for part, material, depth in ((pocket,'Canvas',.012),(flap,'Fold',.021)):
        put(material, _panel(part, project, depth, base), bind)
        edge = [(l,y) for y,l,r in part] + [(r,y) for y,l,r in part[::-1]]
        line('Stitch', [project(x,y,depth) for x,y in edge+[edge[0]]], .0022, bind)
    stud(project(.127,.487,.023), bind)


def _wrench(put, line):
    # Rotated U-shaped head, open between both jaws. The lower shaft ends inside the flap.
    def blade(u, v, z):
        return (.137+.945*u+.326*v, .504+.945*v-.326*u, .139-.44*u+z)
    shaft = [(-.006,-.011,.011), (.012,-.012,.012), (.019,-.017,.017),
             (.025,-.023,.023), (.035,-.027,.027)]
    def make(rows):
        put('WrenchSteel', _panel(rows, blade, .004, -.007, 3), 'chest')
    make(shaft)
    for s in (-1,1):
        jaw = [(.034,.011,.027), (.040,.010,.028), (.049,.010,.027),
               (.058,.010,.022), (.064,.011,.016), (.065,.012,.014)]
        make([(v,*sorted((l*s,r*s))) for v,l,r in jaw])
        edge = [(s*r,v) for v,l,r in shaft[:-1]+jaw] + [(s*l,v) for v,l,r in jaw[::-1]]
        line('WrenchEdge', [blade(u,v,.004) for u,v in edge], .0022, 'chest')
    line('WrenchEdge', [blade(u,v,.004) for u,v in [(-.011,.034),(0,.032),(.011,.034)]],
         .0021, 'chest')
    line('WrenchGlint', [blade(-.018,.027,.005), blade(-.023,.038,.005),
                         blade(-.019,.053,.005)], .0018, 'chest')


def _sleeve(put, line, s):
    def sleeve(rows, color, power=.95):
        # Number both sleeves from shoulder to cuff so the lit side of each
        # crease stays on the same side when the arm is mirrored.
        mesh = rings([(s*x,y,0,ry,rz) for x,y,ry,rz in rows], n=24, power=power, axis='x')
        if color == 'Canvas':
            paths = [(4,5,(1,.63,.32,0),.91), (5,7,(1,.48,0),.57),
                     (4,15,(0,.33,.61,1),.74)]
            _tailor(put,color,mesh,_sleeve_bind,24,paths)
        else:
            put(color,mesh,_arm if color == 'Skin' else _sleeve_bind)
    sleeve([(.118,.55,.043,.071), (.161,.549,.057,.094),
            (.192,.548,.069,.099), (.213,.548,.074,.098),
            (.23,.548,.075,.096), (.256,.549,.074,.09), (.284,.55,.071,.082),
            (.303,.552,.065,.074), (.326,.552,.065,.07)], 'Canvas')
    sleeve([(.285,.552,.066,.075), (.292,.552,.076,.085), (.30,.551,.077,.086),
            (.309,.552,.074,.081), (.314,.552,.078,.082), (.326,.553,.077,.081),
            (.334,.554,.072,.076), (.336,.554,.064,.068), (.337,.554,.052,.054)], 'Fold')
    for x,y,ry,rz,col in [(.291,.552,.076,.085,'Stitch'),(.312,.552,.075,.082,'Crease'),
                          (.335,.554,.071,.075,'Stitch'),(.224,.548,.075,.097,'Crease')]:
        line(col, [(s*x, y+ry*np.cos(a), rz*np.sin(a))
                   for a in np.linspace(0,np.pi*2,25)], .002, _sleeve_bind)
    # Keep palm and forearm on one surface. The wrist twists through 90
    # degrees when waving, exposing any overlapping end caps.
    add_forearm(put, s, _arm, [(.306,.555,.061,.062),(.33,.554,.062,.063),(.349,.554,.058,.06),
            (.363,.555,.055,.056),(.38,.556,.055,.055),(.404,.556,.055,.053),
            (.44,.556,.048,.047),(.465,.555,.041,.042),(.477,.555,.036,.038),
            (.486,.555,.034,.036),(.495,.555,.034,.036),(.502,.555,.034,.037),
            (.510,.555,.033,.037),(.518,.554,.031,.039),(.526,.553,.031,.042),
            (.535,.552,.031,.046),(.545,.55,.027,.049),(.554,.549,.021,.047),
            (.56,.548,.012,.037)])
    add_fingers(put, s)


def _trousers(put, line, stud):
    put('Sole', rings([(0,y,0,rx,rz) for y,rx,rz in
                        [(.345,.187,.132),(.35,.197,.142),(.379,.197,.145),
                         (.383,.185,.141)]], n=32, power=.75), 'hips')
    buckle = [(-.031,.348),(.031,.348),(.031,.381),(-.031,.381),(-.031,.348)]
    line('Snap', [(x,y,.147) for x,y in buckle], .004, 'hips')
    line('Snap', [(0,.365,.148),(.032,.365,.148)], .002, 'hips')
    # Gradually flatten both inseams onto the same plane. Both sides use
    # identical hip weights at that seam so the crotch stays closed in a squat.
    leg = np.array([
        (.064,.111,.065,.071), (.070,.111,.080,.081), (.082,.113,.084,.084),
        (.095,.111,.083,.084), (.109,.112,.092,.088), (.120,.114,.094,.087),
        (.139,.112,.090,.094), (.159,.111,.091,.096), (.181,.112,.092,.096),
        (.205,.111,.093,.099), (.23,.11,.097,.105), (.26,.11,.102,.112),
        (.287,.109,.102,.121), (.31,.108,.105,.129), (.325,.107,.107,.131),
        (.338,.105,.101,.132), (.356,.100,.094,.128), (.373,.094,.089,.123)
    ]).T
    angle = np.linspace(0, np.pi*2, 28, endpoint=False)
    c = np.sign(np.cos(angle))*abs(np.cos(angle))**.8
    d = np.sign(np.sin(angle))*abs(np.sin(angle))**.8
    for s in (-1,1):
        contours = []
        for y,cx,rx,rz in leg.T:
            blend = np.clip((y-.303)/.022, 0, 1)
            x = (1-blend)*(cx+rx*c) + blend*(cx+rx)*np.maximum(0,(c+.67)/1.67)
            z = d*rz + .009*np.exp(-((y-.16)/.054)**2)
            z += blend * (np.sign(d)*rz - d*rz)*np.clip((-c+.02)*1.4,0,1)
            # Redistribute inside vertices along the flat seam.
            z = np.where(c < -.67, (1-blend)*z + blend*rz*d/.89, z)
            contours.append(np.stack([s*x, np.full_like(x,y),z],axis=1))
        # Front tension above the knee, shorter breaks both below and behind it.
        _tailor(put,'Denim',_loft(contours),_leg,len(angle),[
            (9,6,(0,.22,.42,.7,1),1.06),
            (6,4,(1,.52,.34,0),.84),
            (7,20,(1,.64,.41,.26,0),.85),
        ])
        # The two-bone blend loses most of its depth near 150 degrees of knee
        # flexion. A buried fold fills that hollow without enlarging the T pose.
        thigh = ('left' if s > 0 else 'right')+'UpperLeg'
        put('Denim', ellipsoid((s*.111,.162,.012),(.081,.058,.082), n=20, steps=10), thigh)
        line('Stitch', [contour[0] for contour in contours[1:]], .0016, _leg)
        line('Stitch', list(contours[1])+[contours[1][0]], .0023, _leg)
        def side(u,v,h):
            # Keep the pocket between the knee and groin folds. The flap sits
            # farther out on the side so it clears the jacket on high steps.
            y = .194+(v-.411)*.80
            cx,rx,rz = (np.interp(y, leg[0], row) for row in leg[1:])
            a = .058-(u-.127)*10.8
            return (s*(cx+(rx+h+.006)*np.cos(a)**.8), y,
                    .004+(rz+h+.006)*np.sign(np.sin(a))*abs(np.sin(a))**.8)
        # The reinforced flap and its button must move as one piece. Follow
        # the denim at the centre of the pocket, not individual skin vertices.
        pocket_bind = _leg(s*.18,.241,.02)
        def side_stud(center, bind):
            stud(center, bind, normal=(s*.96, 0, .28))
        _pocket(put, line, side_stud, side, lambda x,y,z: pocket_bind, base=-.017)
        _boot(put, line, s)
    line('Stitch', [(0,.325,.128),(0,.333,.132),(0,.347,.134)], .0016, 'hips')


def _boot(put, line, s):
    foot = ('left' if s > 0 else 'right')+'Foot'
    # Wide toe box, slight turnout, separate welt and outsole.
    def frame(x,y,z):
        return (s*(.111 + x*.938+z*.347), y, z*.938-x*.347)
    def leather(color, rows):
        v,f = rings([(0,y,z,rx,rz) for y,z,rx,rz in rows], n=24,power=.75)
        put(color, (np.array([frame(*p) for p in v]),f), foot)
    leather('Sole', [(0,.024,.068,.081),(.003,.024,.074,.085),
                     (.021,.024,.074,.085),(.024,.024,.072,.084)])
    leather('Ink', [(.019,.024,.074,.085),(.023,.024,.075,.086),(.025,.024,.073,.085)])
    leather('Leather', [(.023,.024,.073,.084),(.031,.024,.073,.084),(.041,.024,.071,.081),
                        (.052,.018,.067,.076),(.061,.011,.064,.067),
                        (.072,.002,.061,.06),(.094,0,.057,.054)])
    line('Ink', [frame(.065*np.sin(a), .026+.025*np.cos(a), .091-.027*abs(np.sin(a)))
                 for a in np.linspace(-1.56,1.56,15)], .0019, foot)
    for y,z in [(.054,.091),(.059,.082),(.064,.075)]:
        line('Ink', [frame(x,y-.002*abs(x/.032),z-.003*abs(x/.032))
                     for x in np.linspace(-.032,.032,7)], .0031, foot)


def build_body(add):
    """Batch components by material while retaining individual skin weights."""
    batches = {}

    def put(material, shape, bind):
        v,f = (np.asarray(a) for a in shape)
        # Open crease faces inherit the parent surface's winding in _tailor.
        a,b,c = v[f].transpose(1,0,2)
        if material not in _PLEAT_COLORS and (a*np.cross(b,c)).sum() < 0:
            f = f[:,::-1]
        verts,faces,skin = batches.setdefault(material, ([],[],[]))
        faces.extend(f+len(verts))
        verts.extend(v)
        if isinstance(bind,str):
            skin.extend([{bind: 1.}]*len(v))
        else:
            skin.extend(bind(*p) for p in v)

    def line(material, path, width, bind, n=6):
        put(material, tube(path, width, n=n), bind)

    def stud(center, bind, normal=None):
        # Align the rim and cap with the pocket instead of offsetting all
        # buttons towards the camera, including the ones on the side seams.
        if normal is None:
            normal = (0, 0, np.sign(center[2]))
        x, _, z = normal
        basis = np.array([[z,0,-x], [0,1,0], [x,0,z]])
        for material, radius, offset in [('Ink',.009,0),('Snap',.0068,.003)]:
            verts, faces = ellipsoid((0,0,offset),(radius,radius,.005),n=12,steps=6)
            put(material, (verts @ basis + center, faces), bind)

    _jacket(put, line, stud)
    _trousers(put, line, stud)
    for s in (-1,1):
        _sleeve(put, line, s)

    for material,(verts,faces,skin) in batches.items():
        name = material if material.startswith('Wrench') else 'Workwear'+material
        paint = _PLEAT_COLORS.get(material,material)
        tint = 'jacket' if paint in {'Canvas','Fold','Denim','Crease','Stitch'} else None
        add(name,_COLORS[paint],np.array(verts),np.array(faces),skin,tint=tint)
