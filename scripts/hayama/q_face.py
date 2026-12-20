"""Shared Nendoroid-inspired Q-version face shaping for the other nine comic cast members.

Only called when tall=False and actor != 'xiaomi', so all tall models and approved Xiaomi
stay byte-for-byte unchanged. Keeps (x=0, y=608) and y=1000 exact for proportions.csv checks.
"""
import numpy as np

import head
from tall_face import EYES, MOUTH

# (head_x, head_z, dy_eye, dy_brow, dy_nose, dy_mouth, dy_blush,
#  cheek_amp, cheek_y, cheek_w, taper_amp, taper_y, puff, tuck)
# Women/kids get rounder lower-set chibi proportions matching approved Xiaomi;
# adult men stay slightly longer and firmer while gaining soft 3D cheek volume & tucked chin.
PRESETS = {
    'mswei':      (1.10, 1.05, -17, -13, -19, -18, -18, .085, 722, 54, .30, 720, 8.0, 18),
    'abao':       (1.12, 1.05, -20, -15, -22, -21, -21, .095, 720, 54, .29, 718, 8.5, 19),
    'second':     (1.11, 1.05, -16, -12, -18, -18, -17, .095, 720, 54, .26, 716, 8.5, 17),
    'second-one': (1.11, 1.05, -16, -12, -18, -18, -17, .095, 720, 54, .26, 716, 8.5, 17),
    'hayama':     (1.06, 1.04, -10,  -8, -11, -11, -11, .062, 722, 58, .19, 714, 6.5, 14),
    'xiaohei':    (1.06, 1.04, -10,  -8, -11, -11, -11, .060, 724, 58, .22, 716, 6.5, 15),
    'xiaomin':    (1.06, 1.04, -11,  -9, -12, -12, -12, .064, 722, 56, .24, 718, 6.5, 15),
    'damin':      (1.05, 1.03,  -9,  -7, -10, -10, -10, .068, 720, 60, .18, 712, 6.0, 13),
    'zhengwei':   (1.06, 1.04, -10,  -8, -11, -11, -11, .058, 722, 56, .16, 710, 6.5, 14),
}

_EARS = {'Auricles', 'Concha', 'EarFolds', 'Hoops', 'StudRims', 'GoldStuds', 'StudGleam'}
_GLASSES = {'RoundFrames', 'DaminFrames', 'DaminRimLight'}
_FEATURES = set(EYES) | set(MOUTH) | {'Brows', 'Nose', 'NoseLine', 'CheekHatching'}
_FACE_MESHES = _FEATURES | {'Face', 'ChinStubble'}


def spring_scale(actor, point):
    if actor not in PRESETS:
        return point
    hx, hz = PRESETS[actor][:2]
    x, y, z = point
    return (x*hx, y, z*hz)


def apply(actor, name, points, head_only, skin=None):
    preset = PRESETS.get(actor)
    if preset is None:
        return points
    (hx, hz, dy_eye, dy_brow, dy_nose, dy_mouth, dy_blush,
     cheek_amp, cheek_y, cheek_w, taper_amp, taper_y, puff, tuck) = preset
    p = np.asarray(points, dtype=float).copy()

    if not head_only:
        # Keep Abao's shoulder braid welded to her widened hair root while staying on her chest.
        if name == 'SideBraid' and isinstance(skin, list):
            hw = np.array([row.get('head', 0.) for row in skin])
            p[:, 0] *= 1 + (hx-1)*hw
            p[:, 2] *= 1 + (hz-1)*hw
        return p

    x, y, z = (p*1000).T
    if name in _EARS:
        y = y + dy_eye*.55
    elif name in _GLASSES:
        y = y + dy_eye
    elif name in _FEATURES:
        if name in EYES:
            dy = dy_eye
        elif name == 'Brows':
            dy = dy_brow
        elif name in ('Nose', 'NoseLine'):
            dy = dy_nose
        elif name == 'CheekHatching':
            dy = dy_blush
            # Keep the blush strokes cleanly proud of the wider puffed cheek triangles.
            z = z + 1.4
        else:
            dy = dy_mouth
        # Re-project shifted overlays along the shared head curvature so nothing floats or sinks.
        z = z + (head._front(x, y+dy)[:, 2] - head._front(x, y)[:, 2])
        y = y + dy

    if name in _FACE_MESHES:
        cheek = cheek_amp*np.exp(-((y-cheek_y)/cheek_w)**2)
        taper_t = np.clip((taper_y-y)/(taper_y-608.), 0, 1)
        taper = taper_amp*(taper_t**1.6)
        x_new = x*(1 + cheek - taper)
        front = np.clip((z+60)/150, 0, 1)
        chin_arc = 10*(np.minimum(abs(x_new)/155, 1)**1.6)*(taper_t**1.25)*front
        cheek_puff = puff*np.exp(-((abs(x_new)-95)/58)**2 - ((y-714)/48)**2)*front
        jaw_tuck = np.interp(y, [608, 635, 665, 700, 740, 775],
                             [tuck, tuck*.78, tuck*.48, tuck*.20, tuck*.04, 0])
        x, y, z = x_new, y + chin_arc, z + cheek_puff - jaw_tuck*front

    return np.column_stack((x*hx, y, z*hz))/1000
