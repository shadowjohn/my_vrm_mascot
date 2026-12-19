"""小閔。沿用共用骨架的 T 姿座標，身高與身寬由角色匯出器統一處理。"""
import numpy as np

import body
import head
from geometry import ellipsoid, rings, tube


HAIR = '#503d33'
JACKET = '#93b89e'


def _face(add):
    def features(name, color, vertices, faces, skin, morphs=None, tint=None):
        def sculpt(v):
            result = v.copy()
            if name == 'Brows':
                # 沿原本的表情位移重畫較細的弧眉，眉尾和眉頭均收細。
                u = np.sin(np.linspace(-1.56,1.56,29))[None,:]
                t = (u+1)/2
                row = np.linspace(0,1,9)[:,None]
                original = 845+30*t+5*np.sin(np.pi*t)+row*(20+13*t)
                for sign, p in zip((-1,1),result.reshape(2,9,29,3)):
                    delta = p[...,1]*1000-original
                    y = 854+13*(1-u*u)+2*u+row*(2+10*(1-u*u)) + .72*delta
                    p[:] = head._front(sign*(77+43*u),y,2.35+.04*abs(delta))/1000
            elif name == 'CheekHatching':
                result[:,1] -= .016
            else:
                # 下顎略收，口型與接合面跟著下巴一起調整。
                amount = np.clip((.743-result[:,1])/.126,0,1)**1.7
                result[:,0] *= 1-.21*amount
                result[:,1] += .009*amount
            return result
        rest = sculpt(vertices)
        shapes = {k:sculpt(vertices+v)-rest for k,v in (morphs or {}).items()}
        add(name,color,rest,faces,skin,morphs=shapes or None,tint=tint)

    head._part(features,'Face',head.SKIN,[head._grid(
        head._surface(head._angle(96),head.PROFILE[0,:,None]),closed=True,caps=True)])
    head._ears(features)
    head._nose_and_cheeks(features)
    head._eyes(features)
    head._mouth(features)


def _buzzcut(add):
    # 前緣水平短鋸齒、兩側漸短，後腦沿頭型收至耳下。
    angle = head._angle(152)
    def crop(a,t):
        baseline = np.interp(abs(a),[0,.48,.80,.91,1.03,1.11,1.38,1.78,2.55,np.pi],
                             [922,920,910,897,861,787,773,759,688,682])
        y = baseline + (999-baseline)*t
        top = np.clip((y-870)/129,0,1)
        p = head._surface(a,y,(9+5*top)*np.sqrt(1-top**6))
        p[...,1] += 26*top**1.5
        return p

    layers = np.linspace(0,1,30)[:,None]
    cap = crop(angle,layers)
    cap[0,:,1] += np.where(np.arange(152)%2,-3.3,3.3)
    cap[0,:,:] += .5*(cap[0,:,:]-cap[1,:,:])
    root = cap[:1].copy()
    root[...,0] *= .91
    root[...,2] *= .91
    root[...,1] += 3
    head._part(add,'BuzzCut',HAIR,[head._grid(np.concatenate([root,cap]),
                closed=True,caps='end')],hair=True)

    # 短髮紋理隨頭皮弧度轉向，避免平整的帽緣。
    rng = np.random.default_rng(104)
    grain = []
    for i in range(14):
        count = int(60-2.7*i)
        for j in range(count):
            a = (j+.45*(i%2)+rng.uniform(-.19,.19))*2*np.pi/count-np.pi
            t = .055+.067*i+rng.uniform(-.012,.012)
            if t < .06 or (abs(a)<.92 and i%2):
                continue
            p = crop(a,t)
            along = crop(a,t+.002)-crop(a,t-.002)
            across = crop(a+.002,t)-crop(a-.002,t)
            n = np.cross(across,along)
            n /= np.linalg.norm(n)
            tangent = along/np.linalg.norm(along)
            lateral = np.cross(tangent,n)
            vec = tangent*.8+lateral*(.4*np.cos(a)+rng.uniform(-.25,.25))
            length = rng.uniform(3.8,6.8)
            ridge = p+n*.82
            grain.append((np.array([ridge-vec*length,ridge+1.45*lateral,
                                    ridge+vec*length,ridge-1.45*lateral]),
                          np.array([[0,1,2],[2,3,0]])))
    head._part(add,'BuzzGrain','#291f1c',grain,hair=True)


def _glasses(put):
    # 鏡腳先繞過鬢角，再沿耳廓後側向下折。
    for s in (-1,1):
        a = np.linspace(0,np.pi*2,49)
        x = .076+.061*np.cos(a)
        path = np.column_stack([s*x,.788+.054*np.sin(a),.194-.17*(x-.015)])
        put('RoundFrames','#211c1d',tube(path,.0034,8),'head')
        temple = [(s*x,y,z) for x,y,z in [(.136,.789,.173),(.148,.788,.168),
                  (.165,.785,.126),(.18,.781,.067),(.186,.78,.008),(.19,.774,-.028),
                  (.19,.758,-.047)]]
        put('RoundFrames','#211c1d',tube(temple,.0043,8),'head')
        put('RoundFrames','#211c1d',ellipsoid(temple[0],(.006,.007,.005),12,6),'head')
    put('RoundFrames','#211c1d',tube([(x,.793-27*x*x,.194)
        for x in np.linspace(-.016,.016,10)],.0036,8),'head')


_CHEST = np.array([
    (.306,.181,.120),(.312,.186,.125),(.33,.186,.126),
    (.339,.193,.13),(.348,.199,.134),(.366,.197,.134),
    (.414,.184,.128),(.471,.180,.122),(.511,.183,.119),
    (.548,.197,.121),(.57,.185,.116),(.589,.142,.10),(.60,.079,.071),
]).T


def _fabric(x,y,z):
    rx,rz = (np.interp(y,_CHEST[0],row) for row in _CHEST[1:])
    return (x,y,z+rz*(1-abs(x/rx)**2.5)**.4)


def _hoodie(put):
    seam, rib = '#476657','#80a78e'
    def cloth(name,color,mesh):
        put(name,color,mesh,body._trunk,'jacket')
    def stitch(path,r=.0016):
        cloth('HoodStitches',seam,tube(path,r,7))
    def torso(rows):
        return rings([(0,y,0,x,z) for y,x,z in rows],n=36,power=.8)
    cloth('Hoodie',JACKET,torso(_CHEST.T[2:]))
    cloth('Ribbing',rib,torso(_CHEST.T[:4]))
    # 下垂的帽兜與帽口分開，背面有尖角及中縫。
    hood = [(.441,-.129,.012,.012),(.454,-.138,.047,.017),
            (.485,-.144,.105,.026),(.522,-.139,.147,.041),
            (.554,-.123,.163,.057),(.579,-.108,.157,.063),
            (.599,-.095,.124,.047),(.61,-.089,.10,.04)]
    cloth('Hoodie',JACKET,rings([(0,y,z,rx,rz) for y,z,rx,rz in hood],n=32))
    stitch([(0,y,z-rz) for y,z,rx,rz in hood])
    cloth('HoodLining','#628975',rings([(0,.545,0,.115,.096),
         (0,.58,0,.118,.093),(0,.613,0,.099,.087)],n=32))
    put('WorkwearSkin',head.SKIN,rings([(0,.557,.035,.069,.071),
        (0,.602,.014,.077,.084),(0,.658,0,.082,.087)]),
        lambda x,y,z:body._blend('neck','head',y,.595,.66))
    pocket = [(.337,-.112,.112),(.343,-.128,.128),(.359,-.133,.133),
              (.382,-.114,.114),(.409,-.094,.094),(.43,-.083,.083)]
    cloth('Hoodie',JACKET,body._panel(pocket,_fabric,.009,segments=14))
    stitch([_fabric(x,.43,.009) for x in np.linspace(-.083,.083,16)])
    for s in (-1,1):
        stitch([_fabric(s*r,y,.009) for y,l,r in pocket],.0023)
        collar = [(s*x,y,z) for x,y,z in [(0,.532,.116),(.044,.555,.107),
                  (.092,.581,.082),(.126,.599,.033),(.134,.597,-.025),
                  (.125,.586,-.091),(.085,.578,-.131),(0,.578,-.145)]]
        cloth('Hoodie',JACKET,tube(collar,[.014,.024,.033,.037,.037,.034,.032,.031],16))
        stitch([(s*x,y,z) for x,y,z in [(0,.533,.132),(.043,.555,.131),
                (.094,.58,.115),(.13,.602,.068),(.157,.61,.001)]],.0024)
        path = [(s*x,y,z) for x,y,z in [(.049,.544,.13),(.051,.53,.14),
                (.051,.504,.143),(.052,.479,.144),(.051,.46,.143)]]
        put('Eyelets','#27362f',ellipsoid(path[0],(.011,.011,.007),12,6),body._trunk)
        put('Drawstrings','#fffaf0',tube(path,.0058,10),body._trunk)
        put('Aglets','#dedad3',rings([(s*.051,.448,.143,.005,.005),
            (s*.051,.462,.143,.008,.008),(s*.051,.466,.143,.007,.007)],n=12),body._trunk)

        def sleeve(rows):
            return rings([(s*x,.555,0,ry,rz) for x,ry,rz in rows],axis='x',n=24)
        put('Hoodie',JACKET,sleeve([(.119,.043,.069),(.156,.053,.076),
            (.202,.063,.079),(.237,.066,.075),(.275,.064,.073),
            (.321,.064,.07),(.345,.068,.071),(.361,.064,.067),
            (.383,.071,.072),(.415,.069,.067),(.446,.061,.059),
            (.456,.055,.053),(.469,.047,.046)]),body._arm,'jacket')
        put('Ribbing',rib,sleeve([(.449,.05,.05),(.455,.056,.056),
            (.481,.047,.047),(.486,.042,.043)]),body._arm,'jacket')


def _legs(put):
    def trousers(material,mesh,bind):
        if material not in ('Denim','PleatShade','PleatLight'):
            return
        v,f = mesh
        v = v.copy()
        # 主褲管與折面做相同的漸縮，保留褲襠接合與膝部蒙皮。
        width = np.interp(v[:,1],[.07,.17,.27,.319],[.60,.63,.69,1])
        v[:,0] = np.sign(v[:,0])*.111*(1-width) + v[:,0]*width
        v[:,0] *= np.interp(v[:,1],[.264,.306,.345],[1,.816,.78])
        v[:,2] *= .69+.2*(width-.60)
        color = {'Denim':'#424144','PleatLight':'#505054','PleatShade':'#303033'}[material]
        put('Pants'+material,color,(v,f),bind)
    body._trousers(trousers,lambda *args:None,lambda *args,**kwargs:None)
    for s in (-1,1):
        bind = ('left' if s>0 else 'right')+'Foot'
        def foot(x,y,z):
            return (s*(.111+.967*x+.255*z),y,.967*z-.255*x)
        def shoe(name,color,rows):
            v,f = rings([(0,y,z,rx,rz) for y,z,rx,rz in rows],n=24,power=.77)
            put(name,color,(np.array([foot(*p) for p in v]),f),bind)
        shoe('WorkwearSole','#f3f2f4',[(0,.023,.062,.075),(.004,.023,.066,.078),
             (.021,.023,.065,.078),(.025,.023,.063,.077)])
        shoe('Foxing','#494447',[(.02,.023,.066,.079),(.024,.023,.066,.079)])
        shoe('Sneakers','#ebe8e6',[(.024,.023,.064,.077),(.036,.024,.063,.074),
             (.046,.021,.061,.07),(.057,.012,.058,.061),(.071,.002,.05,.054),
             (.085,0,.047,.049)])
        for i in range(3):
            put('Laces','#ffffff',tube([foot(x,.053+.006*i,.082-.009*i-.18*abs(x))
                for x in np.linspace(-.025,.025,7)],.0036,8),bind)


def build_character(add):
    _face(add)
    _buzzcut(add)
    groups = {}
    def put(name,color,mesh,bind,tint=None):
        v,f = mesh
        if name not in ('PantsPleatShade','PantsPleatLight'):
            a,b,c = v[f].transpose(1,0,2)
            if (a*np.cross(b,c)).sum()<0:
                f = f[:,::-1]
        vs,fs,skin = groups.setdefault((name,color,tint),([],[],[]))
        fs.extend(f+len(vs))
        vs.extend(v)
        skin.extend([{bind:1.}]*len(v) if isinstance(bind,str) else [bind(*p) for p in v])
    _glasses(put)
    _hoodie(put)
    _legs(put)
    def hands(name,mesh,bind):
        if name in ('Skin','PalmPad','PalmCrease','Nail'):
            if name == 'Skin':
                # 長袖下收窄手臂，保留袖口下方的原有腕掌輪廓。
                v,f = mesh
                v = v.copy()
                inset = np.interp(abs(v[:,0]),[.445,.477],[.56,1])
                v[:,1] = .555+(v[:,1]-.555)*inset
                v[:,2] *= inset
                mesh = v,f
            put('Workwear'+name,body._COLORS[name],mesh,bind)
    for s in (-1,1):
        body._sleeve(hands,lambda *args:None,s)
    for (name,color,tint),(v,f,skin) in groups.items():
        add(name,color,np.asarray(v),np.asarray(f),skin,tint=tint)
