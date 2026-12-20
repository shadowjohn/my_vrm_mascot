"""Fit the original comic parts to a second humanoid bind pose in scalp-height units."""
import numpy as np

from head import _front, _grid
from tall_face import Portrait
from tall_hair import BRAID_TIE
from tall_props import fit_props


# Heads, shoulder joint separation, waist and leg girth, sleeve girth.
# Keep the characters' silhouette differences even after fitting the longer limbs.
MEASUREMENTS = {
    'hayama':     (7,   .247, .494, .503, .554),
    'xiaohei':    (7,   .224, .492, .468, .506),
    'xiaomin':    (7,   .188, .400, .422, .432),
    'damin':      (7,   .252, .537, .533, .563),
    'zhengwei':   (7,   .221, .474, .456, .490),
    'mswei':      (6,   .186, .399, .445, .424),
    'xiaomi':     (6,   .186, .399, .445, .424),
    'abao':       (7,   .188, .422, .432, .456),
    'second':     (5.5, .195, .446, .455, .468),
    'second-one': (5.5, .195, .446, .455, .468),
}


class TallShape:
    def __init__(self, actor, height, face):
        self.heads, shoulders, self.waist, self.leg, self.sleeve = MEASUREMENTS[actor]
        self.actor = actor
        self.portrait = Portrait(actor)
        self.height = height
        self.child = self.heads == 5.5
        self.fitted = actor in ('mswei', 'abao', 'xiaomi')
        # Xiaomin's sculpt lifts the chin by .009 before fitting the head.
        span = .383 if actor == 'xiaomin' else .392
        self.head_scale = np.array([.94*face, 1., .96])/(span*self.heads)
        self.chin = 1-1/self.heads
        self.shoulder = shoulders/2
        # Raise shoulders on the three fitted women to match each collar height cleanly.
        neck_drop = {'xiaomi': .046, 'mswei': .053, 'abao': .059}.get(actor, .071)
        self.arm_y = self.chin - neck_drop
        self.crotch = .432 if self.child else .467
        self.knee = .236 if self.child else .259
        self.hip_x = max(.046, self.leg*.111)
        self.reach = .303 if self.child else .326

    def head(self, points):
        return ((np.asarray(points)-[0,1,0])*self.head_scale + [0,1,0])*self.height

    def nose(self, name):
        """A continuous bridge, tip and two alae, with short marks on the underside."""
        # Source units are thousandths of H, before the head is resized. Blend
        # the outer rows into the cheek and keep the tip clear of the upper lip.
        breadth, projection = {
            'hayama': (1.03, 1.0), 'xiaohei': (1.12, .91), 'damin': (1.04, .94),
            'xiaomin': (.85, .92), 'mswei': (.84, .84), 'abao': (.88, .87),
            'zhengwei': (1.02, .98), 'xiaomi': (.82, .84),
        }.get(self.actor, (.82, .65))
        profile = np.array([
            # y, half width, tip depth, wing depth
            (728,16,-2,0), (731,21,9,3), (734,26,23,9), (737,29,32,14),
            (741,30,38,16), (746,30,41,15), (751,29,41,12), (756,28,39,8),
            (763,26,33,3), (774,24,25,0), (786,23,18,0), (798,23,11,0),
            (808,24,6,0), (818,27,2,0), (827,29,-2,0)
        ]).T

        def surface(u, y, lift=0):
            width, center, wing = (np.interp(y, profile[0], col) for col in profile[1:])
            crest = center*(1-u*u)**2.25
            sides = wing*np.exp(-((abs(u)-.67)/.18)**2)
            depth = projection*(crest+sides)-1.4*u*u+lift
            h = 747+(y-747)*(.74 if self.child else 1) + 5*u*u*np.clip((755-y)/21,0,1)
            return _front(u*width*breadth, h, depth)/1000

        if name == 'Nose':
            return _grid(surface(np.linspace(-1,1,41)[None,:],profile[0,:,None]))
        t = np.linspace(-1,1,15)[None,:]
        v = np.array([[-1],[1]])
        u = .56+.20*t
        h = 736+1.6*t+2.2*(1-t*t)+v*(1.75-1.55*t*t)
        left, faces = _grid(surface(u,h,1.6))
        right = left*[-1,1,1]
        return np.vstack((left,right)), np.vstack((faces,faces[:,::-1]+len(left)))

    def _torso(self, x, y, z):
        # Coat, shirt and pocket boundaries must share this mapping at each seam.
        hip, shoulder = self.crotch, self.arm_y
        levels = [0,.055,.064,.082,.116,.139,.16,.23,.33,.37,.43,.51,.555,.61,.636,.672]
        target = [0,.044,.055,.077,.111,self.knee-.066,self.knee,self.knee+.100,hip,hip+.058,
                  hip+.136,shoulder-.060,shoulder,shoulder+.037,shoulder+.053,self.chin+.027]
        h = np.interp(y, levels, target)
        girth = np.interp(y, [.33,.37,.41,.49,.555,.61,.672],
                          [self.waist*1.07,self.waist,self.waist*(.91 if self.fitted else .99),
                           self.shoulder/.211,self.shoulder/.212,self.shoulder/.22,.39])
        depth = np.interp(y, [.33,.40,.5,.55,.61,.672],
                          [self.waist*.98,self.waist*.94,self.waist*1.09,
                           self.waist*1.02,.376,.35])
        if self.actor == 'xiaohei':
            fullness = np.exp(-((y-.431)/.070)**2)
            girth += .032*fullness
            depth += np.where(z>0, .094, .017)*fullness
        elif self.actor in ('hayama','damin'):
            depth += .039*np.exp(-((y-.504)/.055)**2)
        # Preserve a closed inseam at the hip. Lower on the leg, taper each
        # trouser tube around its own axis instead of moving both feet inward.
        span = np.interp(y, [.064,.109,.135,.16,.23,.295,.325], [.98,.85,.93,.82,.96,1.04,1])
        leg_x = np.sign(x)*self.hip_x + (x-np.sign(x)*.111)*self.leg*span
        leg_z = z*self.leg*np.interp(y,[.064,.109,.139,.16,.23,.31], [1.07,.95,1.02,.86,.99,1.04])
        blend = np.clip((y-.257)/.068, 0, 1)
        return np.stack((leg_x+(x*girth-leg_x)*blend, h, leg_z+(z*depth-leg_z)*blend), axis=-1)

    def bodice(self, name, points, faces, skin):
        """Cut only the shirt and coat panels, keeping details on the same surface."""
        if not self.fitted or isinstance(skin, str):
            return points, faces, skin, {}
        jacket = ('Blazer','Lapels','Blouse','Placket','WorkwearSeam','Collar','CollarLine')
        if self.actor == 'xiaomi':
            jacket = ('Hoodie','Hood','HoodRib','Drawstrings','Eyelets','Aglets',
                      'ZipTape','ZipTeeth','HoodStitches','BlackTop','Pockets')
        workwear = ('WorkwearCanvas','WorkwearPleatShade','WorkwearPleatLight','WorkwearCotton',
                    'WorkwearRib','WorkwearStitch','WorkwearFold','WorkwearInk','WorkwearSnap')
        if name not in (workwear if self.actor == 'abao' else jacket):
            return points, faces, skin, {}

        # A single comic panel can span the entire chest. Bisect its long
        # vertical edges before shaping, sharing the new vertex across faces.
        peak = self.arm_y - .086
        above, below = .108, .115
        verts = list(points/self.height)
        rows = list(skin)
        trunk = [row.keys() <= {'hips','spine','chest'} for row in skin]
        midpoints, triangles = {}, []

        def split(a, b, c):
            edges = ((a,b,c), (b,c,a), (c,a,b))
            for i, j, k in sorted(edges, key=lambda e: -abs(verts[e[0]][1]-verts[e[1]][1])):
                p, q = verts[i], verts[j]
                if (abs(p[1]-q[1]) >= .021 and max(p[2],q[2]) > .004 and
                        min(p[1],q[1]) < peak+above and max(p[1],q[1]) > peak-below and
                        trunk[i] and trunk[j]):
                    break
            else:
                triangles.append((a,b,c))
                return
            key = min(i,j), max(i,j)
            if key not in midpoints:
                midpoints[key] = len(verts)
                verts.append((p+q)*.5)
                left, right = rows[i], rows[j]
                rows.append({bone: (left.get(bone,0)+right.get(bone,0))*.5
                             for bone in (left | right)})
                trunk.append(True)
            m = midpoints[key]
            split(i,m,k)
            split(m,j,k)

        for face in faces:
            split(*face)
        p = np.array(verts)
        x, y, z = p.T

        def ease(t):
            t = np.clip(t, 0, 1)
            return t*t*(3-2*t)

        # Let the fabric bridge the darts with a broad, gently raised centre.
        h = y - peak
        profile = ease(1-abs(h)/np.where(h>0, above, below))
        front = ease((z-.004)/.036)*ease((.095-abs(x))/.042)
        drape = 1-.22*np.exp(-(x/.022)**2)
        depth = .030 if self.actor == 'abao' else .033
        if self.actor == 'xiaomi' and name != 'BlackTop':
            # Let the roomy fleece fall past the chest instead of tracing it.
            depth = .017
        z += depth*profile*front*drape*trunk
        if name == 'Placket':
            # Keep the fine button rims proud of the shirt and tuck the base into the belt.
            z += .00075*ease((y-.555)/.033)
        # Evaluate the same displacement at each seam on both layers, down
        # to the shirt buttons and pocket piping. Keep sleeves and hem pinned.
        panel = front*trunk
        rib = panel*profile
        side = np.clip(x/.052,-1,1)
        reach = panel*ease((.021-x)/.080)*ease(1-abs(h-.012)/.098)
        fold = np.sin((h-.43*x)*96)*ease(1-abs(h+.025)/.068)
        flex = 1 if self.actor == 'abao' else .82

        def offset(mask, dx, dy, dz):
            return np.column_stack(np.broadcast_arrays(dx,dy,dz))*mask[:,None]*self.height

        # Inhale expands the ribs. Shoulder tension pulls diagonally toward
        # the waving arm. Compression spreads the lower fold on landing.
        shapes = {
            'torsoBreath': offset(rib, .0013*side, .0024, .0032*drape),
            'torsoReach': offset(reach, -.0023, .0055, .0013*fold-.0006),
            'torsoRise': offset(rib*flex, -.00065*side, .007, .0008+.0006*fold),
            'torsoFall': offset(rib*flex, .00085*side, -.0065, -.00065-.0007*fold),
        }
        return p*self.height, np.array(triangles), rows, shapes

    def _arm(self, x, y, z):
        d = abs(x)
        length = np.interp(d, [0,.212,.364,.502,.616,.65],
                           [0,self.shoulder,self.shoulder+self.reach*.53,
                            self.shoulder+self.reach,self.shoulder+self.reach+.102,
                            self.shoulder+self.reach+.132])
        radius = self.sleeve*np.interp(d,[.115,.21,.32,.364,.394,.45,.495,.546,.616],
                                       [1,1.05,.97,.93,1.04,.90,.87,1.03,1.1])
        return np.stack((np.sign(x)*length, self.arm_y+(y-.555)*radius, z*radius),axis=-1)

    def _shoe(self, x, y, z):
        # Toe box and heel keep their depth while the ankle becomes narrower.
        center = np.sign(x)
        return np.stack((center*self.hip_x+(x-center*.111)*.46,
                         np.interp(y,[0,.055,.085,.119],[0,.044,.062,.108]),
                         z*np.interp(y,[0,.040,.077,.119],[.86,.83,.61,.46])),axis=-1)

    def joint(self, name, xyz):
        if name == 'head':
            return self.head(xyz)
        if name.endswith(('Foot','Toes')):
            return self._shoe(*xyz)*self.height
        if name.startswith(('left','right')) and not name.endswith('Leg'):
            return self._arm(*xyz)*self.height
        return self._torso(*xyz)*self.height

    def skin(self, rows, points):
        """Limit knee blending to the joint instead of bowing the long shins."""
        if isinstance(rows, str):
            return rows
        result = list(rows)
        for i, row in enumerate(rows):
            if len(row) < 2:
                continue
            side = 'left' if points[i,0] > 0 else 'right'
            upper, lower = side+'UpperLeg', side+'LowerLeg'
            if upper not in row:
                continue
            if lower in row:
                y, z = points[i,1:]/self.height
                # A slightly earlier transition on the kneecap than on the fold.
                t = np.clip(.5+(y-self.knee+.095*z)/.107, 0, 1)
                weight = float(t*t*(3-2*t))
                row = {lower: 1-weight, upper: weight}
            elif 'hips' in row:
                # Keep the inseam closed, but carry the upper trouser leg
                # farther forward before it starts blending into the pelvis.
                t = row['hips']
                weight = t*t*(2-t)
                row = {upper: 1-weight, 'hips': weight}
            else:
                continue
            result[i] = {key: w for key, w in row.items() if w}
        return result

    def mesh(self, name, points, skin, faces):
        # The head includes the spring-bound hair and all expression endpoints.
        head_only = skin == 'head' if isinstance(skin, str) else all(row.get('head') == 1 for row in skin)
        if name in ('DaminFrames', 'DaminRimLight', 'RoundFrames'):
            # Leave room for the bridge and alae while keeping the temple
            # hinges fixed at the ears. Lift the heavy square rims a little.
            x, y, z = points.T
            rim = np.clip((z-.115)/.05, 0, 1)
            lift = (.010 if self.actor == 'damin' else .004)*rim
            spread = np.interp(abs(x), [0,.016,.058,.14], [0,.011,.003,0])
            points = np.stack((x+np.sign(x)*spread*rim, y+lift, z+.009*rim), axis=-1)
        if head_only or name.startswith('Spikes') or name in (
                'SideBraid', 'BobLocks', 'BobEnds', 'SilverFringe', 'SilverWaves', 'Ponytail'):
            return self.head(points)
        x,y,z = points.T
        p = self._torso(x,y,z)
        if name in ('OrangeTie', 'BraidTail'):
            # Centre the original ring on the plait and ease the loose ends
            # forward over the pocket flap. Keep the ring itself circular.
            pivot = self.head(np.array(BRAID_TIE)/1000)
            offset = (points-[.144,.482,.175])*[.394,.68,.412]
            if name == 'BraidTail':
                offset[:,2] += np.interp(y,[.410,.477],[.004,0])
            return pivot+offset*self.height
        if isinstance(skin, str):
            if skin.endswith('Foot'):
                return self._shoe(x,y,z)*self.height
            if skin.endswith('Arm'):
                arm = self._arm(x,y,z)
                if name.startswith('Watch'):
                    wrist = self._arm(.456,.555,0)[0]
                    arm[:,0] = wrist+(x-.456)*self.sleeve
                return arm*self.height
            fit_props(self, name, points, p, faces)
            return p*self.height

        # Batches can contain a collar and sleeves, or a belt and soles. Separate
        # them by their actual joint bindings, never by material or paint colour.
        arms = np.array([any(k.endswith(('Shoulder','Arm','Hand')) for k in row) for row in skin])
        arms |= (abs(x) > .49)
        feet = np.array([len(row)==1 and next(iter(row)).endswith('Foot') for row in skin])
        if arms.any():
            p[arms] = self._arm(x[arms],y[arms],z[arms])
        if feet.any():
            p[feet] = self._shoe(x[feet],y[feet],z[feet])
        if name.endswith('Denim'):
            # The tucked-in knee pad is rigid on the thigh. Lengthening it
            # with the shin would expose a spike during a high step.
            pad = (y<.221) & np.array([len(row)==1 and next(iter(row)).endswith('UpperLeg') for row in skin])
            p[pad,1] = self.knee + (y[pad]-.162)*self.leg
            p[pad,2] *= .88
        if name == 'WorkwearSkin':
            neck = (y>.5) & (abs(x)<.115)
            nx = .265 if self.actor in ('mswei','abao') else (.31 if self.fitted else .345)
            nz = .29 if self.actor in ('mswei','abao') else .34
            p[neck,0] = x[neck]*nx
            p[neck,2] = z[neck]*nz
        fit_props(self, name, points, p, faces, skin)
        return p*self.height
