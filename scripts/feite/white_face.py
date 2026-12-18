"""FIT's official mask, shaped eye expressions and frameless headset."""

import numpy as np
from numpy import cos, exp, pi, sin, sqrt
from build import linear
from face import blend, grid, mouth, profile, smooth, tufts, zface
from geometry import _curve, _loft, ellipsoid, rings, tube


def cheeks(add):
    # Solve the white border once per meridian. Two loops follow the border so
    # the orange/white colour change stays crisp around the sides of the snout.
    b = np.arange(264) * (2 * pi / 264)
    lo, hi = np.full_like(b, 0.521), np.full_like(b, 0.80)
    for _ in range(22):
        y = (lo + hi) / 2
        w, d = profile(y)
        x = abs(w * cos(b))
        limit = 0.74 + 0.047 * exp(-(x / 0.085)**2) + 0.049 * exp(-((x - 0.211) / 0.086)**2)
        outside = ((y - 0.64) / (limit - 0.64))**2 + (x / 0.323)**6 > 1
        outside |= d * sin(b) < 0.041
        lo, hi = np.where(outside, lo, y), np.where(outside, y, hi)
    cut = np.arcsin((np.maximum(lo, 0.53) - 0.888) / 0.367)
    lat = np.vstack([np.linspace(-pi/2, cut - 0.003, 54)[1:],
                     np.linspace(cut + 0.003, pi/2, 97)[:-1]])
    y = 0.888 + 0.367 * sin(lat)
    w, d = profile(y)
    x = w * cos(b)
    z = np.where(sin(b) > 0, zface(x, y), d * sin(b))
    p, f = _loft(np.stack([x, y, z], 2), True)
    p[-2:, 1] = [0.521, 1.255]
    x, y, z = p.T
    white = np.r_[(lat < cut).ravel(), 1., 0.] * smooth(0.036, 0.159, z)
    coat = blend('#f66809', '#ff861c', smooth(0.57, 1.24, y))
    add('Cheeks', '#ffffff', p, f, vc=blend(coat, '#fffcf8', white), rough=0.87)
    def locks(name, color, p, f, **options):
        if name.startswith('CheekTuft'):
            # Place the tips in front of the headset, not through the ear pads.
            p[:, 2] = 0.105 + 0.61 * (p[:, 2] - (0.025 if name.endswith('_0') else -0.02))
            p[:, 1] += 0.014
            p[:, 0] *= 1.013
        add(name, color, p, f, **options)

    tufts(locks)


def ears(add):
    r = _curve([
        [0.227, 1.021, -0.039, 0.154, 0.077],
        [0.250, 1.115, -0.058, 0.185, 0.090],
        [0.278, 1.225, -0.061, 0.166, 0.080],
        [0.308, 1.349, -0.058, 0.122, 0.054],
        [0.331, 1.426, -0.049, 0.073, 0.036],
        [0.344, 1.471, -0.037, 0.032, 0.022],
        [0.346, 1.482, -0.031, 0.015, 0.011],
        [0.347, 1.485, -0.029, 0.001, 0.001],
    ], 12)
    a = np.arange(120) * 2 * pi / 120
    u, v = cos(a), sin(a)
    for s in [-1, 1]:
        rows, colors = [], []
        for cx, y, cz, w, d in r:
            inner = 1 - (u / 0.775)**2 - ((y - 1.229) / 0.203)**6
            front = smooth(0.05, 0.28, v)
            depression = 0.047 * smooth(0, 0.95, inner) * front
            z = cz + d * v - depression - 0.162 * u * w
            rows.append(np.column_stack([s * (cx + w * u), np.full_like(a, y), z]))
            dark = smooth(1.258, 1.273, y - 0.078 * u)
            rim = 1 - smooth(-0.28, 0.015, inner) * (1 - front)
            c = blend('#ff8119', '#09101b', dark * rim)
            bowl = blend('#eed7c7', '#fffdfb', smooth(0, 0.4, inner))
            colors.append(blend(c, bowl, front * smooth(0.00, 0.08, inner)))
        p, f = _loft(rows, reverse=s > 0)
        c = np.vstack([*colors, linear('#ff8119'), linear('#09101b')])
        add('Ear' + str(s), '#ffffff', p, f, vc=c, rough=0.86)


def eyes(add):
    u, v = np.meshgrid(np.linspace(-1, 1, 33), sin(np.linspace(-1.562, 1.562, 65)))
    q = sqrt(1 - v * v)
    notch = 0.021 * np.maximum(0, 1 - ((v + 0.02) / 0.209)**2)**0.53
    for s in [-1, 1]:
        cx = 0.122 * s
        x = cx + 0.067 * q * u + notch * (1 - u) / 2
        y = 0.845 + 0.084 * v
        p, f = grid(np.stack([x, y, zface(x, y) + 0.007], 2))
        wink = 'blinkLeft' if s > 0 else 'blinkRight'
        # The horizontal dozy lid and the pinched laughing lid are different
        # silhouettes. Keep both on the same surface as the open eye.
        x = cx + 0.075 * u
        y = 0.834 + (0.010 - 0.004 * u**6) * v + 0.004 * s * u
        closed = np.stack([x, y, zface(x, y) + 0.007], 2).reshape(-1, 3)
        x = cx + s * (0.087 * abs(v) - 0.045) + 0.030 * u * (0.12 + 0.88 * q**0.36)
        y = 0.841 + 0.047 * v - s * 0.34 * (x - cx)
        happy = np.stack([x, y, zface(x, y) + 0.007], 2).reshape(-1, 3)
        add('OvalEye' + str(s), '#002731', p, f, rough=0.89,
            morphs={'blink': closed, 'happy': happy, wink: happy})
        p, f = ellipsoid((cx + 0.005, 0.82, 0), (0.024, 0.035, 0.002), 32, 18)
        p[:, 2] += zface(*p[:, :2].T) + 0.009
        hidden = p - [0, 0, 0.046]
        bright = p + [0, 0.055, 0]
        bright[:, 2] += zface(*bright[:, :2].T) - zface(*p[:, :2].T)
        add('IrisLight' + str(s), '#affff2', p, f, rough=0.7, emit=0.15,
            morphs={'blink': hidden, 'happy': hidden, wink: hidden, 'relaxed': bright})
        p, f = ellipsoid((0, 0, 0), (0.032, 0.021, 0.005), 28, 16)
        p[:, 1] -= p[:, 0] * s * 0.40
        p[:, 0] += 0.154 * s
        p[:, 1] += 0.964
        p[:, 2] += zface(*p[:, :2].T) + 0.003
        raised = p.copy()
        raised[:, 1] += 0.014
        raised[:, 2] += zface(*raised[:, :2].T) - zface(*p[:, :2].T)
        add('Brow' + str(s), '#002d31', p, f, rough=0.82,
            morphs={'happy': raised, wink: raised, 'relaxed': raised})


def visor(add):
    t, v = np.meshgrid(np.linspace(-1, 1, 169), np.linspace(0, 1, 43))
    side = smooth(0.57, 1, abs(t))
    bottom = 0.717 + 0.098 * exp(-(t / 0.182)**2) + 0.071 * side
    top = 1.009 - 0.006 * t**2 - 0.074 * side
    y = bottom + (top - bottom) * v
    # A continuous arc keeps the lens free of the underlying muzzle's ridges.
    x = 0.456 * sin(1.326 * t) + 0.012 * side**3 * t
    z = (0.404 - 0.055 * v**2) * sqrt(1 - (abs(x) / 0.466)**2.36)
    z = np.maximum(z, zface(x, y) + 0.012)
    p, f = grid(np.stack([x, y, z], 2))
    x, y, _ = p.T
    tint = blend('#88ffff', '#00ab87', smooth(0.726, 0.820, y))
    tint = blend(tint, '#00cd94', 0.48 * smooth(0.93, 1.015, y))
    add('ARLens', '#ffffff', p, f, alpha=0.56, vc=tint, rough=0.51)
    # Nested, rounded rectangular modules. A single antenna on FIT's left.
    for s in [-1, 1]:
        for j, (cx, ry, rz, depth, color) in enumerate([
            (0.438, 0.137, 0.104, 0.025, '#00c8d3'),
            (0.466, 0.113, 0.085, 0.032, '#4a6776'),
            (0.478, 0.104, 0.077, 0.029, '#bdd7df'),
            (0.506, 0.080, 0.052, 0.012, '#00d8dd'),
        ]):
            a = np.linspace(-1.558, 1.558, 26)
            radius = cos(a)**0.56
            rows = np.column_stack([cx + depth * sin(a), np.full_like(a, 0.837),
                                    np.full_like(a, 0.014 if j == 0 else -0.021), ry * radius, rz * radius])
            p, f = rings(rows, 48, power=0.48, axis='x')
            p[:, 0] *= s
            add(f'Comms{s}_{j}', color, p, f if s > 0 else f[:, ::-1],
                metal=0.13, rough=0.39, emit=0.12 if j == 3 else 0)
    add('Antenna', '#74929a', *tube([[0.485, 0.904, 0.008], [0.485, 1.118, 0.008]], 0.014, 20),
        metal=0.28, rough=0.44)
    add('Beacon', '#05ecdc', *ellipsoid((0.485, 1.119, 0.008), (0.028,)*3, 32, 18), emit=0.42)


def build(add):
    # Use the common face profile for all surface-mounted parts and morph keys.
    # Scale *after* projection so moving lips and eyelids stay on the cheeks.
    def mounted(name, color, points, faces, morphs=None, **options):
        def fit(p, target=False):
            if name in ('SoftSmile', 'OpenSmile', 'Dimple1', 'Dimple-1', 'Tongue', 'Teeth'):
                x, y, z = p.T
                if target and name in ('OpenSmile', 'Tongue', 'Teeth'):
                    nx, ny = 1.083 * x, y - 0.009
                else:
                    nx, ny = 1.69 * x, 0.694 + 0.747 * (y - 0.721)
                p = np.column_stack([nx, ny, z - zface(x, y) + zface(nx, ny)])
            return p * [0.956, 0.978, 1.] + [0, 0.11146, 0]

        targets = {k: fit(v, True) for k, v in morphs.items()} if morphs else None
        add(name, color, fit(points), faces, morphs=targets, **options)

    cheeks(mounted)
    ears(mounted)
    mouth(mounted)
    eyes(mounted)
    visor(mounted)
