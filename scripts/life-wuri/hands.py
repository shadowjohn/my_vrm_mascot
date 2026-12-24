"""Xiaohe's original parametric hands. Local profiles use millimetres."""
from math import cos, sin, tau
import numpy as np


def _unit(v):
    return v / np.linalg.norm(v)


def _loft(centres, sections, up, n):
    """Cap both ends and keep the radial basis aligned with the nail."""
    verts, faces = [], []
    for j, ((a, b), p) in enumerate(zip(sections, centres)):
        t = _unit(centres[min(j+1, len(centres)-1)] - centres[max(j-1, 0)])
        across = _unit(np.cross(t, up))
        dorsal = np.cross(across, t)
        for i in range(n):
            phi = tau*i/n
            verts.append(p + a*cos(phi)*dorsal + b*sin(phi)*across)
            if j:
                v, w = n*(j-1)+i, n*(j-1)+(i+1)%n
                faces.extend([(v, w, v+n), (w, w+n, v+n)])
    end = len(verts)-n
    for i in range(1, n-1):
        faces.extend([(0, i+1, i), (end, end+i, end+i+1)])
    return np.asarray(verts), np.asarray(faces, dtype=int)


def _blend(parent, child, t):
    if t <= 0:
        return {parent: 1.0}
    if t >= 1:
        return {child: 1.0}
    return {parent: 1-t, child: t}


def add_hands(bones, parts):
    """Add 30 VRM 1.0 finger joints in a front-facing open T pose, thumbs up."""
    for side, sign in [('left', 1), ('right', -1)]:
        hand = side+'Hand'
        wrist = np.asarray(bones[hand][1], dtype=float)
        # Design profiles in a palm-down frame. Supinate the entire hand,
        # including every finger joint, so both palms face the +Z camera.
        def world(v):
            return wrist + np.asarray(v)[..., [0, 2, 1]] * [sign*.001, .001, -.001]

        def emit(name, centres, radii, weights, n=10, up=(0, 1, 0), color='#F6BB98'):
            verts, faces = _loft(np.asarray(centres), radii, up, n)
            parts.append(dict(name=side+name, color=color, verts=world(verts),
                              faces=faces if sign > 0 else faces[:, ::-1].copy(),
                              weights=weights if isinstance(weights, str)
                              else [w for w in weights for _ in range(n)]))

        # x, y, z, thickness radius, width radius, wrist influence
        palm = [
            (-17, 0, 0, 21, 26, 0), (-7, 0, 0, 24, 28, .25),
            (0, 0, 0, 24, 29, .5), (9, -.2, .8, 22, 30, .82),
            (23, -1, 1.8, 20.2, 33, 1), (39, -1.5, 1.6, 18.2, 35.8, 1),
            (57, -.5, 0, 15.9, 37.5, 1), (70, 0, -.5, 14.5, 36, 1),
            (78, -.8, -.1, 12, 34, 1), (83, -1.7, 2.5, 8, 30, 1),
            (86, -2.5, 4, 3.5, 17, 1)]
        emit('Palm', [r[:3] for r in palm], [r[3:5] for r in palm],
             [_blend(side+'LowerArm', hand, r[5]) for r in palm], n=16)

        # Base, intermediate, distal joint, fingertip. Keep five separate
        # silhouettes in the front-view modelling reference.
        digits = [
            ('Index', 8.1, [(75, -2, 24), (108, -2, 32), (130, -3, 37), (148, -5, 41)]),
            ('Middle', 8.4, [(81, -1, 8), (114, -1, 10), (137, -2, 11), (157, -4, 12)]),
            ('Ring', 7.8, [(78, -2, -9.5), (109, -2, -13), (131, -4, -16), (149, -6, -18)]),
            ('Little', 6.6, [(69, -3, -24), (94, -3, -32), (111, -5, -38), (126, -8, -43)]),
            ('Thumb', 10.4, [(18, -5, 15), (39, -9, 38), (54, -12, 57), (72, -15, 72)])]
        for digit, radius, knots in digits:
            thumb = digit == 'Thumb'
            up = (0, .75, .66) if thumb else (0, 1, 0)
            labels = ('Metacarpal', 'Proximal', 'Distal') if thumb else ('Proximal', 'Intermediate', 'Distal')
            chain = [hand] + [side+digit+l for l in labels]
            knots = np.asarray(knots, dtype=float)
            for a, b, p in zip(chain, chain[1:], knots):
                bones[b] = (a, world(p).tolist())

            rings, radii, weights = [], [], []
            for k, section in enumerate([
                    [(-.22, .86), (0, 1.07), (.21, 1), (.67, .87), (.84, .9)],
                    [(0, .94), (.22, .875), (.58, .81), (.82, .82)],
                    [(0, .835), (.24, .79), (.55, .76), (.75, .68), (.89, .53), (.97, .31), (.996, .10)]]):
                for u, r in section:
                    rings.append(knots[k]+u*(knots[k+1]-knots[k]))
                    f = radius*r*(1.35 if thumb and k == 0 else 1)
                    radii.append((f, f*.96))
                    if k < 2 and u > .7:
                        weights.append(_blend(chain[k+1], chain[k+2], (u-.7)/.6))
                    else:
                        weights.append(_blend(chain[k], chain[k+1], .5+u*2.25))
            emit(digit, rings, radii, weights, up=up)

            # Slightly domed nail embedded in the distal phalanx.
            tangent = _unit(knots[-1]-knots[-2])
            normal = np.cross(_unit(np.cross(tangent, up)), tangent)
            centre = knots[-2] + .54*(knots[-1]-knots[-2]) + normal*(radius*.635)
            offsets = [-.63, -.48, -.2, .22, .45, .57]
            caps = [.21, .8, 1, .94, .7, .2]
            emit(digit+'Nail', [centre+radius*(x*tangent-.14*x*normal) for x in offsets],
                 [(radius*.18*f, radius*.51*f) for f in caps], chain[-1],
                 n=8, up=up, color='#FFD2B9')

def round_palms(parts,cache):
    from pathlib import Path
    import subprocess, json, os, hashlib
    blender=Path(os.environ.get('BLENDER_EXE','C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'))
    source=Path(__file__).with_name('fuse.py')
    cache.mkdir(parents=True,exist_ok=True)
    raw=[p for p in parts if p['name'].startswith('left') and not p['name'].endswith('Nail')]
    assert len(raw)==6
    blob=json.dumps(raw,default=lambda a:a.tolist()).encode()
    key=hashlib.sha256(blob+source.read_bytes()).hexdigest()[:16]
    origin=cache/(key+'.json')
    result=cache/(key+'-joined.json')
    if not result.exists():
        origin.write_bytes(blob)
        subprocess.run([str(blender),'--background','--factory-startup','--python-exit-code','1','--python',str(source),'--',str(origin),str(result)],check=True)
    fused=json.loads(result.read_bytes())
    parts[:]=[p for p in parts if not (p['name'].startswith(('left','right')) and not p['name'].endswith('Nail'))]
    for side,sign in [('left',1),('right',-1)]:
        f=np.array(fused['faces'])
        parts.append(dict(name=side+' palm',verts=np.array(fused['verts'])*[sign,1,1],faces=f if sign==1 else f[:,::-1],
                     color='#F6BB98',weights=[{k.replace('left',side):v for k,v in row.items()} for row in fused['weights']]))
