"""Portrait sculpt in the head builder's thousandths of bind height."""
import struct
import zlib

import numpy as np

from head import _front, _grid


EYES = ('LidBase', 'Sclera', 'Pupils', 'EyeGlints', 'UpperLids')
MOUTH = ('LowerLip', 'Tongue', 'TongueShade', 'Mouth', 'TeethLine', 'Teeth', 'UpperLip', 'LipBase')
FEATURES = (*EYES, *MOUTH, 'Brows', 'CheekHatching', 'Nose', 'NoseLine', 'ChinStubble')


class Portrait:
    def __init__(self, actor):
        self.actor = actor
        self.wei = actor == 'mswei'
        self.women = actor in ('mswei', 'abao', 'xiaomi')
        self.child = actor in ('second', 'second-one')
        self.eye = 77 if self.wei else 71 if actor in ('abao', 'xiaomi') else 72 if self.child else 67

    def face(self, points):
        # Retain each character's own contours at the hairline and around the
        # ears. Only the lower rings need extra rows to describe the relief.
        rings = (points*1000).reshape(-1,96,3)
        rows = []
        for a, b in zip(rings, rings[1:]):
            steps = int(np.ceil((b[0,1]-a[0,1])/7)) if a[0,1] < 878 else 1
            rows.extend(np.linspace(a, b, steps, endpoint=False))
        surface = np.array([*rows,rings[-1]])
        x, y, z = surface.transpose(2,0,1)
        front = np.clip((z+16)/110, 0, 1)
        # Narrow the mandible most at the chin. Keep a fuller cheek on Abao.
        if self.women:
            taper = np.interp(y, [608,615,632,645,660,680,700,720,744,766],
                              [.41,.41,.30,.24,.18,.115,.056,.018,0,0])
            x *= 1-taper*(.155 if self.wei else .105)*np.clip((z+96)/112,0,1)
        elif not self.child:
            x *= 1-np.interp(y,[608,622,645,680,720],[.16,.10,.064,.026,0])*front
        u = abs(x)
        def mound(cx, cy, rx, ry):
            return np.exp(-((u-cx)/rx)**2-((y-cy)/ry)**2)

        # Brow, orbit, malar pad and the slight hollow below the cheekbone.
        orbit = mound(self.eye,791,49,32)
        cheek = mound(96,736,50,32)
        relief = 4.8*mound(79,836,65,20) - 14*orbit + 9.5*cheek
        relief -= 4*mound(112,688,42,34)
        # Bring the chin pad back out below the lip fold. Recede the corners
        # of the jaw in profile without pushing the teeth through the lips.
        jaw = np.interp(y,[608,621,635,648,660,677,691,715,740],
                        [-32,-20,-15,-14,-11,-6,-4,-5,0])
        relief += jaw + 4*mound(0,642,51,16) - 1.7*mound(0,663,41,12)
        relief -= (14 if self.women else 7)*mound(112,662,70,69)
        z += front*relief*(.69 if self.women else .55 if self.child else 1)

        # Cache horizontal cross sections for attaching the feature meshes.
        # All facial endpoints use this same surface, including the blink.
        self.levels = y[:,0].copy()
        axis = np.arange(201)
        self.depth = np.array([np.interp(axis, row[48:73,0], row[48:73,2]) for row in surface])
        return _grid(surface/1000, closed=True, caps=True)

    def project(self, x, y, lift):
        u = np.minimum(abs(x),199)
        i = u.astype(int)
        row = np.interp(y,self.levels,np.arange(len(self.levels)))
        j = np.minimum(row.astype(int),len(self.levels)-2)
        def at(k):
            return self.depth[k,i]*(1-(u-i)) + self.depth[k,i+1]*(u-i)
        return np.stack((x,y,at(j)+(row-j)*(at(j+1)-at(j))+lift),axis=-1)/1000

    def lips(self, xyz, lift):
        # The inner ring follows the existing outer edge of the ink line.
        # Sweep a rounded lip from there to the skin, tapering into the corners.
        ring = xyz[:len(xyz)//2]
        x,y,_ = ring.T
        n = len(ring)
        top = np.arange(n) >= n//2
        width = max(abs(x))
        u = abs(x)/width
        shape = np.maximum(0, 1-u*u)
        cupid = 1 + .27*np.exp(-((u-.29)/.19)**2)-.14*np.exp(-(u/.15)**2)
        amount = .38 if self.women or self.child else .54
        rise = np.where(top, 8.2*cupid, -11.3)*shape**1.25*amount
        t = np.linspace(0,1,8)[:,None]
        d = lift[:n]*(1-t)-1.15*t
        d += amount*shape*np.sin(np.pi*t)**.82*np.where(top,4.1,5.7)
        # Continue around the commissures even at the most rounded vowel.
        return self.project(x+.9*t*x/width, y+rise*t, d)

    def pose(self, name, points, key=None):
        xyz = points*1000
        x,y,z = xyz.T
        lift = z-_front(x,y)[:,2]
        if name in MOUTH:
            if key in ('mouthHappy','aa'):
                amount = .10 if self.child else .19 if self.wei else .145
                y -= np.maximum(y-642,0)*amount*(.48 if key == 'aa' else 1.)
                if self.women:
                    # Leave a little more space beneath the nose on a smile.
                    if key == 'mouthHappy':
                        x *= .965
                        y[:] = 680 + (y-680)*.91
                    else:
                        y[:] = 679 + (y-679)*.90
            # Project the whole oral lining together, including occluded bands.
            lift += (3.3 if self.women else 2.5)*np.maximum(0,1-(x/62)**2)
            if name == 'LipBase':
                return self.lips(xyz,lift)
        elif name in EYES:
            if self.women:
                if name in ('Pupils','EyeGlints'):
                    center = x.reshape(2,-1).mean(axis=1, keepdims=True)
                    x[:] = (center + (x.reshape(2,-1)-center)*(1.105 if name == 'Pupils' else 1.30)).ravel()
                    x += np.sign(x)*2
                    if name == 'EyeGlints':
                        lift += .7
                if self.wei and name in ('LidBase','Sclera','UpperLids') and key not in ('blink','focused'):
                    u = (abs(x)-77)/38
                    arch = np.maximum(0, 1-u*u)
                    t = 1 if name == 'UpperLids' else np.tile(np.linspace(0,1,9).repeat(29),2)
                    y += 1.8*arch*t
                if name == 'UpperLids':
                    # Keep the lash line fine at the tear duct, flared at the tail.
                    row = y.reshape(2,9,29)
                    row[:] = row[:,4:5] + (row-row[:,4:5])*np.interp(
                        np.arange(29), [0,6,15,23,28], [.16,.68,1,1.22,.68])
                    lift += .8
                if name == 'Pupils' and key != 'blink':
                    lift += .45
            # The eyeball sits a little proud of the recessed orbital wall.
            lift += 3.5*np.exp(-((abs(x)-self.eye)/42)**2-((y-788)/32)**2)
            if name == 'LidBase':
                lift -= 4*np.clip(-lift,0,1)
        elif name == 'CheekHatching':
            if self.women:
                x *= .99
                y[:] = 734+(y-731)*.88
            lift = np.full_like(x,1.4)
        return self.project(x,y,lift)

    def crease(self, lids, morphs):
        # Follow the upper eyelid through a blink, with a finer tapered stroke.
        def shape(points):
            line = points.reshape(2,9,29,3)[:,4,5:23]*1000
            t = np.linspace(-1,1,line.shape[1])
            x,y,_ = line.transpose(2,0,1)
            y = y + 13 + 1.6*(1-t*t)
            edge = (1.02-.95*t*t)*np.array([[-1],[1]])
            Y = y[:,None,:]+edge
            return self.project(np.broadcast_to(x[:,None,:],Y.shape),Y,1.6)
        base = shape(lids)
        l,f = _grid(base[0],flip=True)
        r,g = _grid(base[1])
        deltas = {key:(shape(lids+d)-base).reshape(-1,3) for key,d in morphs.items()}
        return 'LidCrease','#eaac89',np.vstack((l,r)),np.vstack((f,g+len(l))),'head',deltas

    def fit(self, name, points, faces, morphs):
        if name == 'Face':
            v,f = self.face(points)
            return v,f,None
        if name not in FEATURES:
            return points,faces,morphs
        base = self.pose(name,points)
        targets = {k:(self.pose(name,points+d,k)-base).reshape(-1,3) for k,d in (morphs or {}).items()}
        if name == 'LipBase':
            base,faces = _grid(base,closed=True,flip=True)
        return base,faces,targets

    def color(self, name, initial):
        if name == 'Pupils':
            return {'mswei':'#5e3634','abao':'#664435','xiaomi':'#7c4a21'}.get(self.actor, '#5b3931')
        if self.women and name == 'CheekHatching':
            return '#ee876c'
        if name == 'LipBase':
            if self.women:
                return '#ffb59a' if self.wei else '#ffb691'
            return '#c1856c' if self.actor == 'xiaohei' else '#ea9f81'
        if name in ('UpperLip','LowerLip') and self.women:
            return '#39171b' if self.wei else '#381c1b'
        return initial


    def paint(self, name, points):
        # Supply the same map to the lit and shade colours. The workshop's
        # MToon loader ignores vertex colours, especially visible on the iris.
        if name == 'Face':
            x,y,z = (points*1000).T
            # The back half of the head samples the white border.
            u = np.where(z>0, .5+x/400, .5+np.sign(x)*.495)
            uv = np.column_stack((u, (1004-y)/400))
            v,u = np.mgrid[0:256,0:256]+.5
            x = abs(400*u/256-200)
            y = 1004-400*v/256
            blush = np.exp(-((x-103)/38)**2-((y-734)/22)**2)
            orbit = np.exp(-((x-self.eye)/46)**2-((y-811)/22)**2)
            strength = .50 if self.women else .42
            shade = 1-strength*(blush[...,None]*[0,.35,.22]+orbit[...,None]*[.12,.35,.31])
        elif self.women and name == 'Sclera':
            # A soft lid shadow and a very light rim below the eye. UVs stay
            # on the rows of the eyelid so the shadow closes with the eye.
            v,u = np.mgrid[0:9,0:29]
            uv = np.tile(np.column_stack((u.ravel()/28,v.ravel()/8))*.96+.02,(2,1))
            t,x = (np.mgrid[0:64,0:64]+.5)/64
            edge = np.exp(-((t-.021)/.034)**2) * (.34+.66*x)
            shade = 1-edge[...,None]*[.39,.54,.5]-t[...,None]**5*[.27,.38,.4]
        elif name == 'Pupils':
            # The iris and the reflected crescent move with the pupil grid.
            t = np.linspace(0,1,9)[:,None]
            x = np.sin(np.linspace(-1.56,1.56,29))
            y = (1-2*t)*np.sqrt(1-x*x)
            uv = np.tile(np.column_stack((np.tile(x,len(t)),y.ravel()))*.475+.5,(2,1))
            y,x = (np.mgrid[0:128,0:128]+.5-64)/(128*.475)
            r = x*x+y*y
            iris = np.clip((.94-r)*8,0,1)*np.clip((r-.15)*8,0,1)*np.maximum(0,.5+.49*y)**1.55
            gold = np.exp(-((x-.16)/.36)**2-((y-.68)/.13)**2)
            shine = np.exp(-((x-.43)**2+(y-.44)**2)/.010)
            shade = [.043,.056,.09]+iris[...,None]*[.86,.86,.86]+gold[...,None]*[.4,.49,.32]
            shade += shine[...,None]*[.82,.78,.73]
        elif self.women and name == 'LipBase':
            x = points[:,0]/abs(points[:,0]).max()
            top = np.tile(np.arange(len(x)//8)>=len(x)//16,8)
            t = np.repeat(np.linspace(0,1,8),len(x)//8)
            uv = np.column_stack((.5+.48*x,.04+.42*t+.5*top))
            t,x = (np.mgrid[0:64,0:128]+.5)/np.array([64,128])[:,None,None]
            light = np.exp(-((x-.43)/.12)**2-((t-.23)/.054)**2)
            shade = [.98,.93,.92]-(t>.5)[...,None]*[.05,.10,.06]+light[...,None]*[.2,.48,.42]
        else:
            return None
        return uv, _png(shade)


def _png(linear):
    """Pack the small RGB lookup maps without adding a build dependency."""
    height,width,_ = linear.shape
    rgb = np.rint(255*(1.055*np.clip(linear,0,1)**(1/2.4)-.055)).astype('u1')
    scanlines = b''.join(b'\0'+row.tobytes() for row in rgb)
    def chunk(tag, data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    header = struct.pack('>IIBBBBB',width,height,8,2,0,0,0)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(scanlines))
            +chunk(b'IEND',b''))
