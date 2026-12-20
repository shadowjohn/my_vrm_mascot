"""Xiaomi's hooded jacket, belted shorts and platform trainers in comic bind space."""
import numpy as np

import body
import head
from geometry import ellipsoid, rings, tube
from hands import add_fingers, add_forearm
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
    line('HoodStitches', shell[2,:len(shell[2])//2], .0019, bind)
    put('BlackTop', rings([(0,y,0,w,d) for y,w,d in [
        (.356,.163,.12),(.378,.168,.125),(.43,.166,.126),(.48,.17,.128),
        (.516,.173,.125),(.55,.177,.118),(.572,.163,.11),(.59,.135,.095),(.604,.104,.076)]],
        n=16 if tall else 28,power=body._POWER), bind)
    put('Skin', rings([(0,.553,.051,.052,.053), (0,.575,.041,.065,.071),
                       (0,.604,.014,.079,.083), (0,.669,0,.083,.084)]),
        lambda x,y,z: body._blend('neck','head',y,.594,.66))

    # The dropped hood tapers to a centre seam behind the shoulder blades.
    hood = [(.415,-.186,.027,.012), (.429,-.191,.092,.03), (.465,-.181,.146,.045),
            (.512,-.163,.18,.061), (.543,-.148,.184,.077), (.562,-.136,.17,.086),
            (.58,-.122,.163,.083), (.598,-.109,.135,.065), (.606,-.098,.106,.041)]
    put('Hood', rings([(0,y,z,w,d) for y,z,w,d in hood],n=20), bind)
    line('HoodStitches', [(0,y,z-d) for y,z,w,d in hood], .002, bind)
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
        line('HoodStitches', [front(x,y,.011) for y,x,_ in pocket[1:]], .0028, bind)
        # Pleats fan out from the ribbing and soften along the pocket edges.
        for a,b in [((.15,.33),(.189,.372)), ((.196,.33),(.226,.353)),
                    ((.108,.401),(.147,.433))]:
            path = [front(*v,.011) for v in np.linspace(a,b,6)]
            line('Gather',path,[.0006,.0026,.003,.0024,.0016,.0004],bind)
        collar = [(s*x,y,z) for x,y,z in [
            (.074,.534,.148),(.092,.564,.134),(.122,.586,.101),(.137,.599,.024),
            (.14,.595,-.05),(.13,.578,-.128),(.087,.57,-.161),(0,.565,-.181)]]
        put('Hood', tube(collar,[.02,.038,.048,.053,.054,.052,.048,.044],12),bind)
        line('HoodStitches', [(s*x,y,z) for x,y,z in [
            (.074,.536,.169),(.093,.582,.168),(.122,.621,.132),(.137,.649,.043),
            (.14,.647,-.045),(.13,.619,-.157),(.087,.595,-.203),(0,.584,-.221)]],
            .0019,bind)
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


def _sleeve(put, s):
    # The armhole sits below the shoulder. Release the fullness at the elbow
    # and gather it again into the short ribbing just above the wrist.
    p,f = rings([(s*x,.555,0,ry,rz) for x,ry,rz in _SLEEVE.T],n=24,axis='x')
    sleeve = p[:-2].reshape(-1,24,3)
    x = _SLEEVE[0,:,None]
    angle = np.arange(24)*np.pi/12
    gather = np.interp(x,[.375,.418,.458,.472,.478],[0,.3,1,.75,0])
    fold = np.sin(6*angle + 18*(x-.44)) + .33*np.sin(3*angle-.7)
    sleeve[:,:,1:] += (.009*gather*fold)[:,:,None]*np.stack((np.cos(angle),np.sin(angle)),axis=1)
    sleeve[:,:,0] += s*.005*gather*np.cos(3*angle-.5)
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
        ridge = path+.0024*normal
        put('SleeveCrease',head._grid(np.stack((ridge-edge,ridge+edge))),body._arm)

    stroke(5,np.arange(-9,10),.0018)
    stroke([12,12,13,13,13,14,15],np.arange(8,1,-1),.0027)
    stroke([15,16,17,18,19,20,21],[9,8,7,6,6,5,5],.0024)
    stroke([17,18,19,20,21,22],[4,3,3,3,2,2],.002)
    cuff = [(.465,.054,.056),(.47,.063,.063),(.478,.062,.061),
            (.494,.052,.051),(.498,.045,.046)]
    put('Cuffs',rings([(s*x,.555,0,ry,rz) for x,ry,rz in cuff],axis='x'),body._arm)
    add_forearm(put,s,body._arm,[
        (.45,.555,.033,.034),(.477,.555,.035,.036),(.495,.555,.034,.036),
        (.502,.555,.034,.037),(.51,.555,.033,.037),(.518,.554,.031,.039),
        (.526,.553,.031,.042),(.535,.552,.031,.046),(.545,.55,.027,.049),
        (.554,.549,.021,.047),(.56,.548,.012,.037)])
    add_fingers(put,s)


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
    angle = (u-.22)*1.42
    x = .299+(v-.5)*(.032 if tall else .068)
    ry,rz = (np.interp(x,_SLEEVE[0],row)+.0028 for row in _SLEEVE[1:])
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
    dy = .005 if tall else .012
    line('Buckle',[(x,.368+y,.14) for x,y in [
        (-.036,-dy),(.036,-dy),(.036,dy),(-.036,dy),(-.036,-dy)]],
        .0024 if tall else .004, 'hips')
    line('Buckle',[(0,.368,.142),(.036,.368,.142)], .0015 if tall else .0025, 'hips')
    for s in (-1,1):
        put('BeltTab' if s>0 else 'Turnups',
            rings([(s*.082,y,.134,.009,.007) for y in (.35,.384)],n=12,power=.58),'hips')
        put('Turnups',rings([(s*.1,y,.001,w,d) for y,w,d in [
            (.243,.088,.1),(.246,.096,.107),(.261,.098,.111),(.266,.094,.109)]],
            power=.8),body._leg)
        line('Seams', [(s*x,y,0) for x,y in [(.198,.247),(.199,.264),(.194,.286),
                                            (.196,.31),(.196,.325),(.184,.348)]],
             .002, body._leg)
        put('Skin', rings([(s*.111,y,z,w,d) for y,z,w,d in [
            (.067,0,.037,.041),(.092,0,.04,.043),(.11,-.004,.05,.055),
            (.13,-.003,.054,.058),(.148,.003,.053,.056),(.16,.009,.053,.057),
            (.178,.008,.055,.059),(.21,.005,.065,.071),(.24,.003,.076,.083),
            (.265,.002,.08,.09),(.281,0,.075,.084)]]),body._leg)
        put('Socks', rings([(s*.111,y,0,w,w+.004) for y,w in [
            (.066,.041),(.085,.045),(.097,.048),(.104,.05),(.108,.055),(.111,.053)]]),
            body._leg)


def _shoes(put, line, s):
    foot = ('left' if s>0 else 'right')+'Foot'
    def local(x,y,z):
        return s*(.111+.969*x+.247*z),y,.969*z-.247*x

    def layer(key, rows):
        v,f = rings([(0,y,z,w,d) for y,z,w,d in rows],power=.78)
        put(key,(np.array([local(*p) for p in v]),f),foot)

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


def build_body(add, tall=False):
    batches = {}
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
        _sleeve(put,s)
        _shoes(put,line,s)
    for key,(p,f,skin) in batches.items():
        name = 'Workwear'+key if key in ('Skin','PalmCrease','PalmPad','Nail') else key
        add(name,_COLORS[key],np.asarray(p),np.asarray(f),skin,
            tint='jacket' if key in _JACKET else None)
    _badge(add,tall)
