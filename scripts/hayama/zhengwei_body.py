"""Zhengwei's open overshirt, straight chinos and canvas trainers."""
import numpy as np

import body
from geometry import ellipsoid, rings, tube


_SHIRT = {
    'Canvas': '#a24935', 'BreastPocket': '#aa4d39', 'Flap': '#bb5941',
    'Fold': '#b8563e', 'Stitch': '#49251f', 'Crease': '#743121',
    'PleatShade': '#743121', 'PleatLight': '#c26347',
}
_COLORS = dict(body._COLORS, **_SHIRT, Cotton='#faedcf', Rib='#d5bda1',
               Button='#d59162', Rim='#582e21', Denim='#767550',
               PantsPleatShade='#514d36', PantsPleatLight='#898960',
               TrouserSeam='#403c2b', Sole='#fffaef', Foxing='#39312e',
               Sneakers='#f2e9dc', Laces='#fffcf3')


def _overshirt(put, line, tall):
    # The camera strap shares this cross section and the same spine blend.
    bind = body._trunk
    coat = [body._jacket_row(y, rx, rz, gap*.88) for y,rx,rz,gap in body._COAT.T]
    folds = [(4,3,(0,.21,.40,.63,1),.84), (5,5,(1,.64,.32,0),.66)]
    opposite = [(j,45-k-len(path),path[::-1],depth) for j,k,path,depth in folds]
    body._tailor(put, 'Canvas', body._loft(coat, ribbon=True), bind, len(coat[0]), folds+opposite)
    line('Stitch', coat[0][:45], .002, bind)
    line('Crease', coat[7][10:35], .0019, bind)
    put('Cotton', rings([(0,.356,0,.168,.138), (0,.361,0,.186,.147)] +
                        [(0,y,0,.90*rx,rz-.007) for y,rx,rz,_ in body._COAT.T[2:]],
                        n=36, power=body._POWER), bind)
    put('Skin', rings([(0,.558,.047,.053,.049), (0,.581,.044,.077,.076),
                       (0,.610,.014,.081,.085), (0,.672,0,.087,.085)]),
        lambda x,y,z: body._blend('neck','head',y,.594,.66))
    line('Rib', [body._front(x,.556+4*x*x,-.006) for x in np.linspace(-.058,.058,15)],
         .0032, bind)
    stand = [body._jacket_row(*row) for row in [
        (.591,.146,.115,.065), (.609,.123,.105,.061), (.62,.103,.095,.06)]]
    put('Fold', body._loft(stand, ribbon=True), bind)
    line('Stitch', stand[-1][:45], .0019, bind)

    for s in (-1,1):
        def project(x, y, z):
            return body._front(s*x,y,z)

        def panel(key, rows, rise, edge):
            put(key, body._panel(rows, project, rise), bind)
            path = [(a,y) for y,a,b in rows] + [(b,y) for y,a,b in rows[::-1]]
            line('Stitch', [project(x,y,rise) for x,y in path+[path[0]]], edge, bind)

        def button(x, y, lift):
            # Keep the press-studs round when the torso is stretched vertically.
            r = .003 if tall else .0067
            for name, scale, dz in (('Rim',1,0), ('Button',.67,.002)):
                put(name, ellipsoid(project(x,y,lift+dz),
                                    (.0067*scale,r*scale,.0036*scale),12,6), bind)

        for offset, radius, ink in ((0,.0023,'Stitch'), (.024,.0013,'Crease')):
            line(ink, [project(gap*.88+offset,y,.001) for y,rx,rz,gap in body._COAT.T[:11]],
                 radius, bind)
        for y in (.362,.419,.476,.533):
            x = np.interp(y,body._COAT[0],body._COAT[3])*.88 + .012
            if s == 1:
                button(x,y,.0015)
            else:
                line('Crease', [project(x,y+d,.001) for d in (-.005,.005)], .0017, bind)
        # Open pointed collar and a pair of rounded button-flap patch pockets.
        panel('Fold', [(.526,.129,.132),(.54,.104,.13),(.553,.075,.126),
                       (.56,.048,.123),(.575,.051,.118),(.596,.058,.101),
                       (.608,.062,.079)], .013, .0021)
        def pocket(key, rows, rise):
            # Scale before projecting to keep the upper pocket flat against the chest.
            if tall:
                rows = [(.503+(y-.503)*.55,l,r) for y,l,r in rows]
            panel(key, rows, rise, .0018)
        pocket('BreastPocket', [(.432,.117,.136),(.436,.102,.151),(.443,.094,.159),
                                (.454,.089,.164),(.478,.089,.164),(.501,.089,.164)], .009)
        pocket('Flap', [(.472,.125,.129),(.478,.09,.163),(.481,.086,.167),
                        (.501,.086,.167),(.503,.089,.164)], .017)
        button(.126,.495 if tall else .488,.018)


def _chinos(put, line):
    # Keep the joined inseam, knee folds and ankle weights of the rig, but
    # taper the straight leg about its own axis and omit the cargo attachments.
    def leg(key, shape, bind):
        if key not in ('Denim','PleatShade','PleatLight','TrouserSeam'):
            return
        v, f = shape
        x,y,z = v.T
        w = np.interp(y,[.07,.12,.23,.28,.321],[.87,.81,.813,.86,1])
        x = (x*w+np.sign(x)*.111*(1-w))*np.interp(y,[.27,.325,.37],[1,.92,.91])
        z = z*np.interp(y,[.07,.16,.31,.37],[.82,.79,.91,.97])
        # A diagonal break above each ankle, fading out at the calf.
        side = np.sign(x)
        u = (abs(x)-.111)/.072
        y = y + np.interp(y,[.064,.082,.095,.12],[.002,.007,.01,0])*u
        tuck = np.interp(y,[.07,.084,.094,.111,.12],[0,.005,-.004,.003,0])
        x += side*u*tuck
        z += tuck*z/.067
        put('Pants'+key if key in body._PLEAT_COLORS else key,
            (np.column_stack((x,y,z)),f), bind)

    def seam(key, path, radius, bind):
        if bind is body._leg:
            leg('TrouserSeam', tube(path,radius,6),bind)
    body._trousers(leg,seam,lambda *args,**kwargs: None)
    line('TrouserSeam', [(0,.326,.119),(0,.338,.125),(0,.356,.126)],.002,'hips')


def _shoe(put, line, sign):
    foot = ('left' if sign > 0 else 'right')+'Foot'
    def local(x,y,z):
        return (sign*(.111+.959*x+.284*z), y, .959*z-.284*x)

    def layer(key, rows):
        v,f = rings([(0,y,z,rx,rz) for y,z,rx,rz in rows],n=28,power=.78)
        put(key, (np.asarray([local(*p) for p in v]),f),foot)
    layer('Sole', [(0,.023,.062,.072),(.003,.023,.069,.078),
                   (.02,.023,.069,.078),(.024,.023,.067,.076)])
    layer('Foxing', [(.019,.023,.069,.078),(.022,.023,.070,.079),(.024,.023,.068,.077)])
    upper = np.array([(.023,.023,.067,.075),(.036,.023,.066,.073),(.043,.021,.064,.07),
                      (.052,.016,.061,.066),(.064,.01,.054,.059),(.074,0,.052,.053),
                      (.088,0,.047,.049)])
    layer('Sneakers', upper)
    # The rubber toe seam and lace ends follow the same superellipse as the upper.
    def vamp(x, y):
        z,rx,rz = (np.interp(y,upper[:,0],col) for col in upper.T[1:])
        return local(x,y,z + rz*(1-abs(x/rx)**(2/.78))**.39)
    line('Foxing',[vamp(.057*np.sin(a),.025+.019*np.cos(a))
                   for a in np.linspace(-1.56,1.56,21)],.0019,foot)
    for i in range(3):
        path = [vamp(x,.0505+.008*i-.002*(x/.029)**2) for x in np.linspace(-.029,.029,9)]
        line('Foxing',path,.0048,foot)
        line('Laces',np.asarray(path)+[0,.0016,.0022],.0033,foot)


def build_body(add, tall=False):
    batches = {}
    def put(key, shape, bind):
        v,f = shape
        if not tall and bind in (body._sleeve_bind, body._arm):
            # Taper the sleeve, its trim and the forearm around the T-pose
            # axis. Ease out before the palm so the camera grip stays intact.
            x,y,z = v.T
            girth = np.interp(abs(x), [.118,.23,.405,.495], [1,.93,.91,1])
            v = np.column_stack((x, .555+(y-.555)*girth, z*girth))
        a,b,c = v[f].transpose(1,0,2)
        if 'Pleat' not in key and (a*np.cross(b,c)).sum() < 0:
            f = f[:,::-1]
        vertices, faces, weights = batches.setdefault(key, ([],[],[]))
        faces.extend(f+len(vertices))
        vertices.extend(v)
        weights.extend([{bind:1.}]*len(v) if isinstance(bind,str) else [bind(*p) for p in v])

    def line(key, path, radius, bind):
        put(key, tube(path,radius,7), bind)

    _overshirt(put, line, tall)
    _chinos(put, line)
    for s in (-1,1):
        body._sleeve(put, line, s)
        put('Rim', ellipsoid((s*.319,.554,.081),(.008,.008,.004),12,6),body._sleeve_bind)
        put('Button', ellipsoid((s*.319,.554,.084),(.005,.005,.003),12,6),body._sleeve_bind)
        _shoe(put,line,s)
    for key,(vertices,faces,weights) in batches.items():
        add('Workwear'+key,_COLORS[key],np.asarray(vertices),np.asarray(faces),weights,
            tint='jacket' if key in _SHIRT else None)
