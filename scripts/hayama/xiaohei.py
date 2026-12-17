"""Comic cast #2. Coordinates are in the common unscaled T pose."""
import numpy as np

import body
import head
from geometry import ellipsoid, rings, tube


HAIR = '#49454b'
JACKET = '#383639'
SKIN = '#edb184'


def _expression(add):
    # Reuse the face topology, tracking limits and phonemes while changing
    # the resting lids, brow peaks, jaw and asymmetric smirk. Reproject all
    # target positions too, so a morph never returns to the source cheeks.
    def adapt(name, color, vertices, faces, skin, morphs=None, tint=None):
        def sculpt(v, state=None):
            x, y, z = (v*1000).T
            if name in ('Sclera', 'LidBase', 'UpperLids', 'Pupils', 'EyeGlints', 'Brows',
                        'LowerLip', 'Tongue', 'TongueShade', 'Mouth', 'TeethLine', 'Teeth',
                        'UpperLip', 'LipBase'):
                lift = z - head._front(x, y)[:, 2]
                if name == 'Brows':
                    axis = np.abs(x)
                    u = np.clip((axis-27)/97, 0, 1)
                    peak = np.maximum(0, 1-np.abs(u-.65)/.5)
                    y = 831 + (y-845)*.68 + np.where(x > 0, 7 + 15*peak, -15*u)
                    x *= .96
                elif name in ('UpperLids', 'Sclera', 'LidBase', 'Pupils', 'EyeGlints'):
                    u = (np.abs(x)-67)/(33.5 if name == 'LidBase' else 31.5)
                    high = {'focused': 788, 'happy': 797}.get(state, 795)
                    if state == 'blink':
                        # The narrow lids still close about exactly the same curve.
                        y = 776+5*u*u+.88*(y-777-9*u*u)
                    elif name in ('UpperLids', 'Sclera', 'LidBase'):
                        # Match the upper and lower boundaries on each sampled column.
                        low = 785-30*np.maximum(0,1-u*u)**.39
                        edge = y.reshape(2,9,-1)
                        t = ((edge-edge[:,:1])/(edge[:,-1:]-edge[:,:1])).ravel()
                        if name == 'UpperLids':
                            y = high + (2*t-1)*(4.2-.75*u*u)
                        else:
                            y = low + (high-low)*t
                            if name == 'LidBase':
                                y += (2*t-1)*4
                    else:
                        # Compress the vertical travel, not the horizontal gaze.
                        if state == 'lookUp':
                            y = 782.4+(y-801.5)*.56
                        elif state == 'lookDown':
                            y = 771.5+(y-777)*.65
                        elif state == 'focused':
                            y = 772.5+(y-778)*.70
                        elif state in ('lookLeft', 'lookRight'):
                            y = 776.7+(y-786.5)*.66
                        else:
                            y = 775.5+(y-786.5)*.71
                    y += np.where(x > 0, 3+3*u, -2-2*u)
                    x = np.sign(x)*(69 + (37 if name == 'LidBase' else 35)*u)
                else:
                    y += 6*x/56 + 6*np.maximum(0, 1-(y-635)/40)
                x, y, z = head._front(x, y, lift).T
            scale = np.interp(y, [608, 622, 645, 676, 717, 763], [.78, .88, .96, 1.025, 1.04, 1])
            return head._xyz(x*scale, y, z)/1000

        base = sculpt(vertices)
        targets = {k: sculpt(vertices+d,k)-base for k,d in (morphs or {}).items()}
        add(name, SKIN if color == head.SKIN else color, base, faces, skin, morphs=targets or None)

    p = head._surface(head._angle(96), head.PROFILE[0, :, None])
    head._part(adapt, 'Face', SKIN, [head._grid(p, closed=True, caps=True)])
    head._ears(adapt)
    head._nose_and_cheeks(adapt)
    head._eyes(adapt)
    head._mouth(adapt)
    chin = []
    for x, end, lean in [(-29, 630, 5), (-15, 626, -1), (-2, 633, 3),
                         (12, 629, -2), (25, 632, -4)]:
        t = np.linspace(0, 1, 13)[:, None]
        a = x + t*lean + (2.6-2.2*t)*np.array([[-1, 1]])
        chin.append(head._grid(head._front(a, 610+t*(end-610), 1.8)))
    head._part(adapt, 'ChinStubble', '#39231b', chin)


def _beanie(add):
    # Dark sideburns under a heathered fold. The back hangs lower than the
    # forehead, and the rib lines follow both the roll and the soft crown.
    a = head._angle(144)
    lo = np.interp(np.abs(np.degrees(a)), [0, 43, 51, 61, 71, 91, 118, 145, 180],
                   [925, 920, 875, 761, 784, 780, 731, 690, 681])
    t = np.linspace(0, 1, 25)[:, None]
    hair = head._surface(a, lo+t*(946-lo), 3.6)
    head._part(add, 'Sideburns', '#362923', [head._grid(hair, closed=True)])

    # Section heights are measured above the rolled edge. Only the lower
    # rows lean with the band. The top stays at 1.04 H for both profiles.
    def surface(rows):
        radius, center, fall, shift = np.asarray(rows).T[:, :, None]
        h = center + fall*(.76*np.cos(a)+.24*np.sin(a))
        return head._xyz(radius*np.sin(a)+shift, h, (radius+2)*np.cos(a)-10)

    brim = surface([(179,840,86,0), (199,839,86,0), (208,844,86,0),
                    (213,858,85,0), (214,888,78,-1), (212,909,70,-2),
                    (207,918,67,-2), (191,918,67,-2)])
    crown = surface([(199,895,68,0),(199,915,66,-1),(193,933,60,-3),
                     (180,958,49,-7),(157,985,35,-11),(127,1007,20,-17),
                     (96,1023,11,-20),(58,1034,5,-23),(28,1039,2,-25),(3,1040,0,-25)])
    head._part(add, 'BeanieFold', HAIR, [head._grid(brim, closed=True)], hair=True)
    head._part(add, 'BeanieCrown', '#454248',
               [head._grid(crown, closed=True, caps='end')], hair=True)
    ribs = []
    for j in range(0, 144, 8):
        ribs.append(tube(brim[1:-1, j], 1.3, 6))
        if j % 16 == 0:
            ribs.append(tube(crown[1:-1, j], np.linspace(1.3, .45, len(crown)-2), 6))
    for row in (brim[1], brim[-2]):
        ribs.append(tube(np.vstack((row, row[0])), 2.15, 8))
    head._part(add, 'BeanieRibs', '#2d292d', ribs, hair=True)


def _coat(put, line):
    torso = body._trunk
    coat = [body._jacket_row(y, rx, rz, gap*.8) for y,rx,rz,gap in body._COAT.T]
    put('Canvas', body._loft(coat[2:], ribbon=True), torso)
    put('Ribbing', body._loft(coat[:3], ribbon=True), torso)
    put('Cotton', rings([(0,.339,0,.171,.145), (0,.352,0,.175,.146)] +
                        [(0,y,0,.89*rx,rz-.007) for y,rx,rz,_ in body._COAT.T[2:]],
                        n=32, power=body._POWER), torso)
    put('Skin', rings([(0,.558,.047,.053,.049), (0,.581,.044,.077,.076),
                       (0,.610,.014,.081,.085), (0,.672,0,.087,.085)]),
        lambda x,y,z: body._blend('neck','head',y,.594,.66))
    collar = [body._jacket_row(*row) for row in
              [(.570,.157,.136,.04), (.588,.15,.134,.046),
               (.607,.131,.119,.054), (.618,.106,.103,.055)]]
    put('Ribbing', body._loft(collar,ribbon=True), torso)
    line('Seam', collar[-1][:45], .0024, torso)
    line('Seam', coat[2][:45], .0024, torso)
    line('Rib', [body._front(x,.563+4*x*x,-.006) for x in np.linspace(-.064,.064,15)], .003, torso)
    for sign in (-1, 1):
        line('Seam', [body._front(sign*gap*.8,y,.001) for y,_,_,gap in body._COAT.T], .0026, torso)
        path = [body._front(sign*(.164-.034*u),.402+.073*u,.003) for u in np.linspace(0,1,9)]
        line('Seam', path, .0074, torso)
        line('Ribbing', np.asarray(path)+[0,0,.003], .0054, torso)
        # Keep the existing fingers, palm markings and wrist weights. Cover
        # the forearms with long sleeves, each bound through the elbow.
        def expose_skin(material, shape, bind):
            if material in ('Skin', 'Nail', 'PalmPad', 'PalmCrease'):
                put(material, shape, bind)
        body._sleeve(expose_skin, lambda *args: None, sign)
        for material, profile in (
            ('Canvas', [(.128,.048,.074),(.174,.062,.094),(.216,.075,.100),
                        (.254,.077,.094),(.298,.076,.086),(.331,.074,.079),
                        (.351,.069,.073),(.371,.071,.071),(.403,.070,.069),
                        (.425,.067,.065),(.441,.062,.061),(.450,.052,.054)]),
            ('Ribbing', [(.438,.052,.053),(.444,.057,.058),(.451,.055,.054),
                         (.471,.049,.049),(.475,.044,.044)])):
            put(material, rings([(sign*x, .552, 0, ry, rz) for x,ry,rz in profile],
                                n=28, axis='x'), body._arm)
        for x, r in ((.446,.057), (.473,.047)):
            line('Seam', [(sign*x,.552+r*np.cos(a),r*np.sin(a))
                          for a in np.linspace(0, np.pi*2, 29)], .0019, body._arm)


def _bag(put, line):
    # From the actor's right hip, over the left shoulder and around the
    # back to the far end of the bag. The strap never takes any arm weight.
    path = []
    for t in np.linspace(0, 1, 19):
        x, y = -.052+.182*t, .408+.178*t
        path.append(body._front(x,y,.018))
    path += [(.133,.605,.080),(.135,.617,.048),(.134,.621,0),
             (.134,.616,-.052),(.128,.603,-.088)]
    for t in np.linspace(0, 1, 27):
        x, y, d = body._front(.126-.319*t,.587-.176*t,.012)
        path.append((x,y,-d))
    path += [(-.21,.403,-.063),(-.217,.398,-.031),(-.218,.395,0),
             (-.217,.391,.04),(-.205,.388,.08),(-.184,.385,.113),(-.151,.385,.159)]
    path = np.asarray(path)
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    normal = path - [0,.45,0]
    normal[:,1] = np.maximum(0, normal[:,1]-.125)*2.7
    normal[:,0] *= .4
    across = np.cross(normal, tangent)
    across /= np.linalg.norm(across, axis=1, keepdims=True)
    normal = np.cross(tangent, across)
    belt = [path+u*across+v*normal for u,v in
            [(-.019,-.005),(.019,-.005),(.019,.005),(-.019,.005)]]
    put('Strap', body._loft(np.stack(belt,axis=1)), body._trunk)
    for edge in belt[2:]:
        line('Seam', edge, .002, body._trunk)
    c = path[11]+.008*normal[11]
    buckle = [c+.025*u*across[11]+.017*v*tangent[11] for u,v in
              [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
    line('Buckle', buckle, .0045, body._trunk)
    # Rigid little pouch. Its zipper and pull share the same waist weights.
    def local(x,y,z):
        return (-.081+.97*x-.243*y, .402+.243*x+.97*y, .188+z)
    bind = body._trunk(0,.402,0)
    def lock(*_):
        return bind
    for material, shift, w, d, height in (('BagSide',-.016,.093,.035,1),
                                          ('Orange',.012,.087,.027,.97)):
        contour = [(-.066,.69),(-.063,.83),(-.055,.94),(-.039,1),
                   (.039,1),(.055,.94),(.063,.83),(.066,.69)]
        p,f = rings([(0,y*height,shift,w*k,d*k) for y,k in contour], n=32, power=.48)
        put(material, (np.array([local(*v) for v in p]), f), lock)
    line('Seam', [local(x,.018,.039-.004*(x/.077)**4)
                  for x in np.linspace(-.077,.077,17)], .0057, lock)
    line('Buckle', [local(-.053,.018,.045),local(-.059,-.013,.048)], .006, lock)
    put('Snap', ellipsoid(local(-.053,.018,.048),(.006,.005,.003)), lock)


def build_character(add):
    _expression(add)
    _beanie(add)
    palette = dict(body._COLORS, Canvas=JACKET, Ribbing='#464247', Strap='#403d3e',
                   Seam='#1e1b1e', Buckle='#5d5752', BagSide='#c45917', Orange='#ec721c',
                   Skin=SKIN, PalmCrease='#bc6848', PalmPad='#e7a276', Nail='#ffdab1',
                   Cotton='#ece6de', Denim='#77734d', PleatShade='#524f35',
                   PleatLight='#89845b', Fold='#817c52', Stitch='#463f31',
                   Sole='#fff9ef', Leather='#413d40', Ink='#252226', Snap='#b8ad94')
    batches = {}
    def put(material, mesh, bind):
        v, f = mesh
        a,b,c = v[f].transpose(1,0,2)
        if material not in body._PLEAT_COLORS and np.sum(a*np.cross(b,c)) < 0:
            f = f[:,::-1]
        verts, faces, weights = batches.setdefault(material, ([],[],[]))
        faces.extend(f+len(verts))
        verts.extend(v)
        weights.extend([{bind:1.}]*len(v) if isinstance(bind,str) else [bind(*p) for p in v])

    def line(material, path, radius, bind):
        if bind == 'hips' and material in ('Ink', 'Snap'):
            return
        if material == 'Ink' and radius > .003:
            material = 'Sole'
        put(material, tube(path,radius,n=8),bind)

    def stud(center, bind, normal=None):
        put('Snap',ellipsoid(center,(.006,.006,.005),n=12,steps=6),bind)

    _coat(put, line)
    _bag(put, line)
    def cargo(material, shape, bind):
        # The utility pocket on the original work trousers shares the coat
        # textile. It belongs to the olive trousers on this outfit instead.
        if material == 'Canvas':
            material = 'Denim'
        if material == 'Sole' and bind == 'hips':
            material = 'Stitch'
        put(material, shape, bind)
    body._trousers(cargo, line, stud)
    for s, side in ((1,'left'),(-1,'right')):
        # Rounded rubber toe cap meets the sole and stops before the laces.
        p,f = rings([(0,.021,.078,.060,.035), (0,.030,.078,.058,.035),
                     (0,.038,.078,.052,.032), (0,.044,.078,.042,.027),
                     (0,.047,.078,.031,.022), (0,.048,.078,.012,.019)], n=24)
        toe = [(s*(.111+x*.938+z*.347), y, z*.938-x*.347) for x,y,z in p]
        put('Sole', (np.array(toe),f),side+'Foot')
    for key, (vertices, faces, weights) in batches.items():
        add('Workwear'+key,palette[key],np.asarray(vertices),np.asarray(faces),weights,
            tint='jacket' if key in ('Canvas','Ribbing') else None)
