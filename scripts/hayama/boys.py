"""二世與二世之一的日常服。骨點與頭身變換由匯出器統一套用。"""
import numpy as np

import body
import head
import xiaomin
from geometry import ellipsoid, rings, tube


HAIR = '#493b36'
TEAL = '#3f7070'
YELLOW = '#f5be47'
GRAPE = '#583c61'


def _face(add, little):
    def shape(name, vertices):
        x, y, z = (vertices*1000).T
        if name in ('Auricles', 'Concha', 'EarFolds'):
            # 耳根往前轉，放大耳廓和耳摺，仍保留與頭部的交疊。
            cx = np.sign(x)*180
            return head._xyz(cx+1.24*(x-cx), 720+1.16*(y-731), 1.2*z+28)/1000
        if name != 'Face':
            d = z-head._front(x,y)[:,2]
            if name == 'Brows':
                # 用同一條弧線映射各表情的相對升降，避免挑眉時回到成人眉型。
                t = (np.sin(np.linspace(-1.56,1.56,29))[None,:]+1)/2
                v = np.linspace(0,1,9)[:,None]
                arch = np.sin(np.pi*t)
                base = 845+30*t+5*arch+v*(20+13*t)
                pair = []
                for s,p in zip((-1,1),vertices.reshape(2,9,29,3)):
                    delta = p[...,1]*1000-base
                    if little:
                        line = 850+10*t+21*arch
                    elif s>0:
                        line = 851+17*t+15*arch
                    else:
                        line = 840-6*t-3*arch
                    weight = 5+14*arch**.72 if little or s>0 else 14+4*arch
                    pts = head._front(s*(31+91*t-v*5*t),line+v*weight+.71*delta,2.5+.04*abs(delta))
                    pair.append(pts)
                return np.asarray(pair).reshape(-1,3)/1000
            if name in ('Sclera','LidBase','UpperLids','Pupils','EyeGlints'):
                # 二世右眼略瞇，另一位兩眼圓睜。瞳孔、高光和閉眼都跟著眼皮壓縮。
                u = (abs(x)-67)/31.5
                half = (x<0) & (not little)
                y = np.where(half,786+.7*(y-789)-2*u+10*u*u,792+1.04*(y-789))
                x = np.sign(x)*(72+(39 if little else 36)*u)
            elif name == 'CheekHatching':
                y -= 10
                x *= 1.05
            elif name in ('Nose','NoseLine'):
                x *= .84
                y = 750+.8*(y-752)
                d *= .82
            else:
                # 即時語音停頓時都要閉嘴，笑容用嘴角弧度和寬度區分。
                x *= 1.02 if little else .84
                y = 691+.88*(y-685) + (6*(x/65)**2 if little else .055*x)
            z = head._front(x,y,d)[:,2]
        roundness = np.interp(y,[608,622,645,680,704,746,785],
                               [.76,.86,.96,1.038,1.06,1.01,1])
        return head._xyz(x*roundness,y,z)/1000

    def features(name,color,vertices,faces,skin,morphs=None,tint=None):
        rest = shape(name,vertices)
        targets = {key:shape(name,vertices+d)-rest for key,d in (morphs or {}).items()}
        add(name,color,rest,faces,skin,morphs=targets or None)

    face = head._surface(head._angle(96),head.PROFILE[0,:,None])
    head._part(features,'Face',head.SKIN,[head._grid(face,closed=True,caps=True)])
    head._ears(features)
    head._nose_and_cheeks(features)
    head._eyes(features)
    head._mouth(features)

    def crop(name,color,v,f,skin,morphs=None,tint=None):
        # 頭頂的短髮稍微蓬起，髮粒和底髮一起抬高。
        v = v.copy()
        v[:,1] += np.interp(v[:,1],[.93,.98,1.013,1.025],[0,.005,.008,.004])
        add(name,HAIR if name=='BuzzCut' else '#302524',v,f,skin,tint=tint)
    xiaomin._buzzcut(crop)


def _hoodie(put):
    def cloth(name,color,mesh,tint='jacket'):
        put(name,color,mesh,body._trunk,tint)
    fabric = xiaomin._fabric
    seam = '#223f43'
    hood = [(.437,-.130,.018,.011),(.460,-.137,.075,.019),
            (.502,-.143,.135,.033),(.544,-.124,.162,.056),
            (.581,-.108,.157,.065),(.608,-.090,.113,.053)]
    cloth('Hoodie',TEAL,rings([(0,y,z,x,d) for y,z,x,d in hood],n=32))
    cloth('HoodStitches',seam,tube([(0,y,z-d) for y,z,x,d in hood],.0018))
    cloth('HoodLining','#243b3c',rings([(0,.563,0,.121,.102),(0,.609,0,.10,.094)]))
    cloth('Undershirt','#fff6e6',body._panel([(.531,-.006,.006),(.572,-.079,.079),
               (.59,-.068,.068)],fabric,.009),None)
    pocket = [(.336,-.117,.117),(.343,-.124,.124),(.361,-.126,.126),
              (.39,-.106,.106),(.421,-.089,.089),(.438,-.082,.082)]
    cloth('TangerinePocket','#f78c2f',body._panel(pocket,fabric,.011,segments=16),None)
    cloth('PocketWelt','#d76e22',body._panel(pocket[:2],fabric,.012,segments=16),None)
    for s in (-1,1):
        edge = [(s*x,y,z) for x,y,z in [(0,.527,.119),(.039,.561,.110),
                (.085,.583,.092),(.13,.595,.052),(.138,.59,-.018),
                (.121,.579,-.092),(.065,.579,-.139),(0,.574,-.144)]]
        cloth('HoodFold','#538684',tube(edge,[.010,.023,.033,.038,.039,.036,.033,.03],16))
        fold = [(s*x,y,z) for x,y,z in [(0,.53,.13),(.037,.546,.13),
                (.078,.558,.122),(.112,.564,.107),(.133,.568,.082),(.157,.565,.059)]]
        cloth('HoodStitches',seam,tube(fold,.0026))
        cloth('HoodStitches',seam,tube([(s*x,y,z) for x,y,z in [(0,.53,.131),
              (.023,.557,.13),(.044,.579,.115),(.066,.597,.108)]],.0026))
        cloth('HoodStitches',seam,tube([fabric(s*r,y,.011) for y,l,r in pocket],.002))
        cord = [(s*x,y,z) for x,y,z in [(.052,.56,.135),(.053,.533,.147),
                (.053,.506,.148),(.054,.474,.148),(.054,.456,.149)]]
        cloth('Eyelets',seam,ellipsoid(cord[0],(.010,.010,.007),12,6))
        cloth('Drawstrings','#487e7b',tube(cord,.0053))
        cloth('Aglets',seam,tube(cord[-2:],.0058))
    # 拉鍊藏在一整片橘袋後方，前後衣襬用同一組蒙皮。
    for lo,hi in [(.307,.337),(.437,.531)]:
        path = [fabric(0,y,.003) for y in np.linspace(lo,hi,12)]
        cloth('ZipperTape',seam,tube(path,.008))
        cloth('Zipper','#fff6e6',tube([(x,y,z+.005) for x,y,z in path],.005),None)
    cloth('ZipperPull','#fff8e9',rings([(0,.494,.148,.012,.004),
          (0,.499,.148,.014,.005),(0,.532,.143,.008,.005)],power=.57),None)
    cloth('ZipperEye','#493d39',ellipsoid((0,.504,.153),(.003,.003,.002),12,6),None)


def _raglan(put):
    # 從前領口沿腋下繞到背領。先取同一排輪廓再分配材質，接縫不會張開。
    levels = xiaomin._CHEST.T[2:].copy()
    levels[0,1:] *= .98
    split = np.array([1.31]*6+[.96,.68,.54,.45,.46])
    pieces = []
    for (y,rx,rz),a in zip(levels,split):
        arc = np.r_[np.linspace(0,a,10,endpoint=False),np.linspace(a,np.pi-a,12,endpoint=False),
                    np.linspace(np.pi-a,np.pi,11)]
        x = rx*np.sin(arc)**.8
        c = np.cos(arc)
        z = rz*np.sign(c)*abs(c)**.8
        pieces.append(np.column_stack([x,np.full_like(x,y),z]))
    for s in (-1,1):
        p = np.array(pieces)*[s,1,1]
        for name,color,part in [('RaglanShirt',YELLOW,p[:6]),('RaglanShirt',YELLOW,p[5:,:11]),
                                ('RaglanShirt',YELLOW,p[5:,22:]),('GrapeSleeves',GRAPE,p[5:,10:23])]:
            put(name,color,head._grid(part,flip=s<0),body._trunk,'jacket' if color==YELLOW else None)
        for k in (10,22):
            put('RaglanSeam','#392540',tube(p[5:,k],.0021),body._trunk)
    # 圓領的前緣順著胸口的立體輪廓走，再往後繞到頸背。
    a = np.linspace(-np.pi/2,np.pi/2,41)
    inner = np.array([xiaomin._fabric(.090*np.sin(t),.592-.027*np.cos(t),.008) for t in a])
    outer = np.array([xiaomin._fabric(.119*np.sin(t),.588-.052*np.cos(t),.008) for t in a])
    cuff = np.linspace(outer,inner,7)
    cuff[:,:,2] += .003*np.sin(np.linspace(0,np.pi,7))[:,None]
    put('CrewNeck',GRAPE,head._grid(cuff),body._trunk)
    neckline = np.array([(x,.607,.084-.012*(x/.09)**2) for x in inner[:,0]])
    put('WorkwearSkin',head.SKIN,head._grid(np.linspace(inner,neckline,5)),body._trunk)
    for edge in (outer,inner):
        put('CrewStitch','#392540',tube(edge,.0024),body._trunk)
    back = np.column_stack([.106*np.sin(a),.589+.006*np.cos(a),.064-.17*np.cos(a)])
    put('CrewBack',GRAPE,tube(back,.017,12),body._trunk)


def _shirt(put,little):
    color = YELLOW if little else TEAL
    if little:
        _raglan(put)
    else:
        put('Hoodie',color,rings([(0,y,0,x,z) for y,x,z in xiaomin._CHEST.T[2:]],
                                n=36,power=.8),body._trunk,'jacket')
        _hoodie(put)
    put('Ribbing','#eaa634' if little else '#365f61',rings([(0,y,0,x,z)
        for y,x,z in xiaomin._CHEST.T[:3]]+[(0,.335,0,.182,.120)],n=36,power=.8),
        body._trunk,'jacket')
    put('WorkwearSkin',head.SKIN,rings([(0,.553,.025,.081,.089),
        (0,.602,.007,.085,.092),(0,.66,0,.082,.087)]),
        lambda x,y,z:body._blend('neck','head',y,.595,.66))

    def hands(name,mesh,bind):
        if name not in ('Skin','PalmPad','PalmCrease','Nail'):
            return
        v,f = mesh
        if name=='Skin':
            v = v.copy()
            scale = np.interp(abs(v[:,0]),[.44,.478],[.55,1])
            v[:,1] = .555+(v[:,1]-.555)*scale
            v[:,2] *= scale
        put('Workwear'+name,body._COLORS[name],(v,f),bind)

    for s in (-1,1):
        def sleeve(rows):
            return rings([(s*x,.555,0,y,z) for x,y,z in rows],axis='x')
        dye = None if little else 'jacket'
        put('GrapeSleeves' if little else 'Hoodie',GRAPE if little else color,sleeve([
            (.115,.039,.063),(.15,.052,.084),(.179,.059,.086),(.195,.063,.086),
            (.212,.066,.084),(.23,.068,.082),(.247,.068,.078),(.265,.067,.076),
            (.281,.065,.072),(.324,.063,.071),(.35,.064,.073),(.363,.064,.068),
            (.384,.068,.071),(.403,.07,.07),(.419,.068,.067),(.447,.062,.06),(.46,.053,.052),
            (.467,.047,.046)]),body._arm,dye)
        put('WristRibs','#49304f' if little else '#365f61',sleeve([
            (.449,.053,.053),(.455,.057,.057),(.482,.049,.049),(.486,.042,.043)]),
            body._arm,dye)
        body._sleeve(hands,lambda *args:None,s)


def _legs(put,little):
    colors = {'Denim':'#51494c','PleatShade':'#393338','PleatLight':'#655a5f'} if little else {
              'Denim':'#ad966d','PleatShade':'#806a4a','PleatLight':'#c4ae84'}
    def pants(material,mesh,bind):
        if material not in colors:
            return
        v,f = mesh
        v = v.copy()
        w = np.interp(v[:,1],[.08,.18,.25,.308],[.73,.77,.82,1])
        v[:,0] = np.sign(v[:,0])*.111*(1-w)+v[:,0]*w
        v[:,0] *= np.interp(v[:,1],[.26,.306,.345],[1,.85,.81])
        v[:,2] *= .77
        put('Pants'+material,colors[material],(v,f),bind)
    body._trousers(pants,lambda *args:None,lambda *args,**kwargs:None)
    for s in (-1,1):
        put('TrouserCuffs','#706467' if little else '#c1aa7c',rings([
            (s*.111,y,.002,r,r) for y,r in [(.074,.066),(.078,.074),
            (.086,.076),(.108,.078),(.115,.074),(.116,.065)]],power=.78),body._leg)
        foot = ('left' if s>0 else 'right')+'Foot'
        def place(points):
            return points@np.array([[s*.96,0,-.28],[0,1,0],[s*.28,0,.96]])+[s*.111,0,0]
        def shoe(name,color,rows):
            v,f = rings([(0,y,z,x,d) for y,z,x,d in rows],power=.78)
            # 鞋頭稍微外八，鞋底和鞋面一起跟隨腳掌轉動。
            put(name,color,(place(v),f),foot)
        shoe('WorkwearSole','#fff5e8',[(0,.024,.067,.075),(.005,.024,.07,.079),
             (.022,.024,.07,.079),(.026,.024,.067,.077)])
        shoe('Foxing','#362d30',[(.023,.024,.069,.078),(.026,.024,.069,.078)])
        shoe('Sneakers','#493e45' if little else '#f7eade',[(.025,.023,.067,.076),
             (.038,.022,.065,.074),(.051,.019,.063,.069),(.065,.008,.057,.06),
             (.078,.001,.052,.054),(.087,0,.048,.05)])
        shoe('ToeCaps','#fff8ee',[(.026,.073,.059,.027),(.038,.070,.058,.028),
             (.051,.062,.05,.028),(.057,.056,.035,.027)])
        for i in range(3):
            path = [[x,.055+.008*i,.088-.012*i-.2*abs(x)] for x in np.linspace(-.036,.036,9)]
            put('Laces','#fffaf2' if little else '#534a49',tube(place(path),.0032),foot)
        for side in (-1,1):
            stripe = [[side*x,y,z] for x,y,z in [(.065,.026,.047),(.063,.04,.043),
                      (.057,.053,.038),(.05,.066,.027),(.04,.072,.02)]]
            put('ShoeStripe','#f8ebdd' if little else '#574747',tube(place(stripe),.007),foot)


def build_character(add,actor):
    if actor not in ('second','second-one'):
        raise ValueError(actor)
    little = actor=='second-one'
    _face(add,little)
    groups = {}

    def put(name,color,mesh,bind,tint=None):
        v,f = mesh
        if name not in ('PantsPleatLight','PantsPleatShade','RaglanShirt') and bind!=body._trunk:
            a,b,c = v[f].transpose(1,0,2)
            if (a*np.cross(b,c)).sum()<0:
                f = f[:,::-1]
        vs,fs,skin = groups.setdefault((name,color,tint),([],[],[]))
        fs.extend(f+len(vs))
        vs.extend(v)
        skin.extend([{bind:1.}]*len(v) if isinstance(bind,str) else [bind(*p) for p in v])

    _shirt(put,little)
    _legs(put,little)
    for (name,color,tint),(v,f,skin) in groups.items():
        add(name,color,np.asarray(v),np.asarray(f),skin,tint=tint)
