"""Place either packed V9 hand in a T-pose. Coordinates in metres, Y up, +Z front."""
from pathlib import Path
import hashlib
import json
import numpy as np

V9_SHA256 = '5b950368c56b72539b9988d21a74ad756c8325c4dc8ebbf12e0a6c25a987a009'


def _ring(f, v):
    # Keep the oriented half-edges. A connecting strip must traverse this rim in reverse.
    edges = np.column_stack((f.ravel(), np.roll(f, -1, axis=1).ravel()))
    _, first, counts = np.unique(np.sort(edges, axis=1), axis=0, return_index=True, return_counts=True)
    rim = edges[first[counts == 1]]
    if len(rim) != 80 or counts.max() != 2:
        raise ValueError('Expected one open V9 wrist')
    nxt = dict(rim)
    i = rim[np.argmax(v[rim[:, 0], 1]), 0]
    walk = [i]
    for _ in range(len(rim) - 1):
        walk.append(nxt[walk[-1]])
    if len(set(walk)) != len(rim) or nxt[walk[-1]] != i:
        raise ValueError('Wrist not a single directed ring')
    return np.array(walk, dtype=np.int32)


def _smooth(x, a=0., b=1.):
    t = np.clip((x - a)/(b - a), 0., 1.)
    return t*t*(3.-2.*t)


def make_hand(directory, side, wrist, length=.175, thickness=1., width=1., open_wrist=False, wrist_u=None):
    """Return one independent hand. side is the character's 'left' (+X) or 'right' (-X).

    length is the wrist to middle fingertip extent in X. thickness and width scale
    the wrist about the pivot along Y and Z and fade out before reaching the thumb.
    open_wrist=True gives an exposed rim for vertex-for-vertex arm stitching.
    wrist_u optionally sets the entire rim to one skin swatch at UV (wrist_u, .14).
    Leave it unset to keep all the original V9 UVs including baked cuff occlusion.
    names[0] is the existing LowerArm, names[1] the Hand. Build only indices 1:.
    z_axes are rest axes in armature space; convert to Blender by (x, -z, y).
    """
    if side not in ('left', 'right'):
        raise ValueError('side must be left or right')
    sign = 1 if side == 'left' else -1
    wrist = np.asarray(wrist, dtype=float)
    if wrist.shape != (3,) or not np.isfinite(wrist).all():
        raise ValueError('wrist must have three finite coordinates in metres')
    if not np.isfinite([length, thickness, width]).all() or min(length, thickness, width) <= 0:
        raise ValueError('Use positive finite length, thickness and width')
    if wrist_u is not None and not 0 <= wrist_u <= 1:
        raise ValueError('wrist_u must be a texture coordinate between 0 and 1')

    root = Path(directory).resolve()
    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf8'))
    asset = root / 'v9_hands.npz'
    texture = root / 'peach.png'
    if (manifest['source_sha256'] != V9_SHA256
            or hashlib.sha256(asset.read_bytes()).hexdigest() != manifest['npz_sha256']):
        raise ValueError('Unexpected V9 source or modified hand data')
    with np.load(asset, allow_pickle=False) as d:
        if (d['source_sha256'].item() != V9_SHA256
                or hashlib.sha256(texture.read_bytes()).hexdigest() != d['texture_sha256'].item()
                or manifest['texture_sha256'] != d['texture_sha256'].item()):
            raise ValueError('Hand atlas does not match V9')
        cols = np.flatnonzero(np.char.startswith(d['names'], side))
        names = d['names'][cols].tolist()
        parent = d['parent'][cols].tolist()
        heads, tails, z_axes = [d[k][cols] for k in ('heads', 'tails', 'z_axes')]
        base = heads[1].copy()
        vertices = d['v']
        x = sign*(vertices[:, 0] - base[0])
        select = sign*vertices[:, 0] > 0
        scale = length / x[select].max()
        if open_wrist:
            # In the donor's rest mesh an intact ring exists 21.25 mm above the wrist.
            select &= x > -.023
        triangles = d['f']
        active = select[triangles].all(1)
        local = np.cumsum(select, dtype=np.int32) - 1
        f = local[triangles[active]]
        uv = d['uv'][active]
        w = d['w'][select][:, cols]
        v = vertices[select] - base
        # Keep the distinct thenar pad, finger directions and authored thumb axes.
        amount = 1 - _smooth(x[select], -.015, .019)
        v[:, 1] *= 1 + (thickness-1)*amount
        v[:, 2] *= 1 + (width-1)*amount
        if wrist_u is not None:
            u = uv[..., 0]
            u += (wrist_u - u) * (1 - _smooth(x[select][f], -.021, .025))
        v = wrist + scale*v
        heads = wrist + scale*(heads - base)
        tails = wrist + scale*(tails - base)

    if names[:2] != [side+'LowerArm', side+'Hand'] or len(names) != 17:
        raise ValueError('Unexpected rig layout')
    if not np.allclose(w.sum(1),1) or not np.all(w>=0) or (w>0).sum(1).max()>4:
        raise ValueError('Invalid hand weights')
    result = dict(v=v, f=f, uv=uv, w=w, names=names, parent=parent, heads=heads,
                  tails=tails, z_axes=z_axes, texture=str(texture), scale=scale)
    if open_wrist:
        rim = _ring(f,v)
        first = np.unique(f.ravel(),return_index=True)[1]
        result.update(rim=rim, rim_uv=uv.reshape(-1,2)[first[rim]])
    return result


def make_arm(directory, side, wrist, elbow, cuff, length=.175, *, radius_y=.036, radius_z=.038,
             overlap=.025, thickness=.91, width=.86):
    """Return the handkit dictionary for the forearm + hand in metres, Y up.

    cuff is the centre of the sleeve exit, elbow is the bend pivot. The rounded
    termination sits overlap metres inside the sleeve. Bone table 0=LowerArm,
    1=Hand, 2:17=fingers, 17=UpperArm. Use 1:17 to construct new bones. The
    last row names the upstream influence; its head is only an orientation hint.
    """
    sign = 1 if side == 'left' else -1
    wrist, elbow, cuff = (np.asarray(p, dtype='d') for p in (wrist, elbow, cuff))
    if not all(p.shape==(3, ) and np.isfinite(p).all() for p in (wrist, elbow, cuff)):
        raise ValueError('Pass three finite coordinates for each arm landmark')
    if not (sign*wrist[0]>sign*cuff[0]>sign*elbow[0]):
        raise ValueError('Expected elbow, cuff then wrist in outward T-pose order')
    ry, rz = radius_y, radius_z
    if not (np.isfinite([ry, rz, overlap]).all() and min(ry, rz, overlap)>0):
        raise ValueError('Need positive finite forearm radii and cuff depth')
    h = make_hand(directory, side, wrist, length, thickness, width, open_wrist=True, wrist_u=.88)
    rim = h.pop('rim')
    rim_uv = h.pop('rim_uv')
    v0 = h['v'][rim]
    n = len(rim)
    centre = (v0.min(0) + v0.max(0))*.5
    half = (v0.max(0) - v0.min(0))*.5
    span = sign*(centre[0] - cuff[0])
    if span < .05:
        raise ValueError('Wrist too close to the rolled cuff for this hand size')
    # Carry the authored, mildly asymmetric wrist cross-section into the shaft.
    # Per-sample angles preserve the exact handedness and avoid seam faceting.
    norm = (v0[:, 1:] - centre[1:])/half[1:]
    circle = norm/np.linalg.norm(norm, axis=1, keepdims=True)
    a, b = circle.T
    arrays = [h['v']]
    weights = [np.pad(h['w'], ((0, 0), (0, 1)))]
    faces = [h['f']]
    uv = [h['uv']]
    cursor = len(h['v'])
    last = rim
    last_uv = rim_uv
    # Dense rings at the wrist follow the original weight gradient. The cap
    # keeps the mesh closed and stays inside the cuff through elbow flexion.
    nshaft = max(18, min(96, int(round(span/.0058))))
    depths = np.r_[np.linspace(0, span, nshaft + 1)[1:], span + overlap*np.array([.19, .40, .62, .78, .90, .962, .989])]
    for d in depths:
        t = min(1., d/span)
        cap = max(0., (d - span)/overlap)
        point = centre+(cuff - centre)*_smooth(t)
        point[0] = centre[0] - sign*d
        point[1:] += np.array([-.0013, .0010])*np.sin(np.pi*t)**2
        # Flexor side grows more strongly than the dorsal surface. Advance Z
        # taper later than Y to retain a slightly flattened distal silhouette.
        blend = _smooth(t)
        smooth_xz = _smooth((t - .045)/.955)
        section = norm+(circle - norm)*_smooth(t/.38)
        size = half[1:]+(np.array([ry, rz]) - half[1:])*[blend, smooth_xz]
        size[0] += .00068*np.sin(2*np.pi*t)*np.sin(np.pi*t)
        size[1] -= .0012*np.sin(np.pi*t)**2
        bulge = np.sin(np.pi*t)**2*(.015*a*b - .011*a + .017*(2*a*a - 1)*b)
        if cap > 0:
            size *= np.sqrt(1-(max(0., cap - .39)/.61)**2)
        p = point + np.column_stack((np.zeros(n), section*size*(1 + bulge[:, None])))
        arrays.append(p)
        # Match the exact wrist ring weight at d=0, then settle into LowerArm.
        # Preserve a little elbow support behind the cuff. Blend over the cap
        # by plane, avoiding a pinched apex under large elbow rotations.
        w = np.zeros((n, 18), 'f')
        w[:, 1] = h['w'][rim, 1]*max(0, 1 - d/(.0235*h['scale']))**2
        elbow_dist = (point[0] - elbow[0])*sign
        w[:, 17] = .5*(1 - _smooth(elbow_dist/.081))
        w[:, 0] = 1 - w[:, 1] - w[:, 17]
        weights.append(w)
        # Reuse the low, nail-free strip of the peach texture. Occlusion
        # decays quickly outside the rolled sleeve; there is no dark wrist line.
        shade = _smooth(t/.26)*(.037*a - .025*a*a - .01*b)
        occlusion = .30*np.exp(-max(0, span - d)/.009) + .07*cap
        tex = np.column_stack((.88 + shade - occlusion, np.full(n, .14)))
        nxt = np.arange(cursor, cursor + n, dtype=np.int32)
        j = np.roll(last, -1)
        m = np.roll(nxt, -1)
        faces.append(np.vstack((np.column_stack((j, last, nxt)), np.column_stack((j, nxt, m)))))
        u = np.roll(last_uv, -1, axis=0)
        uv.append(np.vstack((np.stack((u, last_uv, tex), 1), np.stack((u, tex, np.roll(tex, -1, axis=0)), 1))))
        last = nxt
        last_uv = tex
        cursor += n
    # Cap fan at maximum depth. Only the hidden elbow end has a pole.
    pole = cuff - np.array([sign*overlap, 0, 0])
    arrays.append(pole[None, :])
    weights.append(weights[-1][:1])
    faces.append(np.column_stack((np.roll(last, -1), last, np.full(n, cursor, 'i'))))
    uv.append(np.stack((np.roll(last_uv, -1, axis=0), last_uv, np.tile([.51, .14], (n, 1))), axis=1))
    h.update(v=np.vstack(arrays), w=np.vstack(weights), f=np.vstack(faces).astype('i'), uv=np.vstack(uv).astype('f'))
    h['names'].append(side+'UpperArm')
    h['parent'].append(side+'Shoulder')
    h['heads'][0] = elbow
    h['tails'][0] = wrist
    h['heads'] = np.vstack((h['heads'], elbow - np.array([sign*.22, 0., 0.])))
    h['tails'] = np.vstack((h['tails'], elbow))
    direction = (wrist - elbow)/np.linalg.norm(wrist - elbow)
    up = np.array([0., 1., 0.]) - direction*direction[1]
    h['z_axes'][0] = up/np.linalg.norm(up)
    h['z_axes'] = np.vstack((h['z_axes'], [0., 1., 0.]))
    h['seam'] = rim
    h['cuff'] = len(h['v']) - 1 - 8 * n + np.arange(n)
    if not np.allclose(h['w'].sum(1), 1.) or np.min(h['w']) < 0 or not np.isfinite(h['v']).all():
        raise ValueError('Invalid forearm fit')
    return h
