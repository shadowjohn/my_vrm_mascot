"""Contoured mask, smile, pointed ears and a wraparound AR visor for the Feite study."""

import numpy as np
from build import linear
from geometry import _curve, _loft, ellipsoid, rings, tube
from numpy import abs, cos, exp, pi, sin, sqrt

orange = '#ff7715'
snow = '#fffbf3'
ink = '#09131f'
aqua = '#10c7d3'


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blend(a, b, t):
    if isinstance(a, str):
        a = linear(a)
    if isinstance(b, str):
        b = linear(b)
    t = np.asarray(t)[..., None]
    return (1 - t) * a + t * b


def grid(rows, flip=False):
    p = np.array(rows)
    ny, nx, _ = p.shape
    a = np.arange(ny * nx).reshape(ny, nx)[:-1, :-1].ravel()
    f = np.vstack([np.stack([a, a + 1, a + nx], 1), np.stack([a + 1, a + nx + 1, a + nx], 1)])
    return p.reshape(-1, 3), f[:, ::-1] if flip else f


def profile(y):
    t = (y - 0.888) / 0.367
    k = sqrt(np.maximum(1.0e-8, 1 - t * t))
    # Broader cheekbones with a short rounded chin and a soft forehead.
    return 0.449 * k * (1 + 0.058 * exp(-(((t + 0.275) / 0.245) ** 2)) - 0.103 * t), 0.342 * k * (
        1 - 0.085 * t
    )


def zface(x, y):
    w, d = profile(y)
    t = x / w
    crown = np.maximum(0, 1 - abs(t) ** 2.33) ** 0.50
    muzzle = 0.049 * exp(-((x / 0.207) ** 2) - ((y - 0.742) / 0.112) ** 2) + 0.032 * exp(
        -(((abs(x) - 0.19) / 0.115) ** 2) - ((y - 0.717) / 0.088) ** 2
    )
    return d * crown + muzzle * np.maximum(0, 1 - t * t)


def shell(add):
    n = 264
    rows = []
    # Build two guide loops following the white mask so its outline stays smooth at any distance.
    b = np.arange(n) * 2 * pi / n

    def line(x):
        return (
            0.736
            + 0.051 * exp(-((x / 0.085) ** 2))
            + 0.035 * exp(-(((abs(x) - 0.241) / 0.076) ** 2))
            - 0.128 * smooth(0.245, 0.402, abs(x))
        )

    cut = np.full(n, 0.732)
    for _ in range(32):
        w, _ = profile(cut)
        cut = 0.5 * (cut + line(w * cos(b)))
    lat = np.arcsin((cut - 0.888) / 0.367)
    for a in np.vstack(
        [
            np.linspace(-np.full(n, pi / 2), lat - 0.003, 62)[1:],
            np.linspace(lat + 0.003, np.full(n, pi / 2), 95)[:-1],
        ]
    ):
        y = 0.888 + 0.367 * sin(a)
        w, d = profile(y)
        x = w * cos(b)
        z = np.where(sin(b) > 0, zface(x, y), d * sin(b))
        rows.append(np.stack([x, y, z], 1))
    p, f = _loft(rows, True)
    p[-2:, 1] = [0.521, 1.255]
    x, y, z = p.T
    # Single continuous fur surface under both cheeks. Colour follows the smile arc.
    white = smooth(0.003, -0.003, y - line(x)) * smooth(-0.012, 0.116, z)
    warm = blend('#e95008', '#ff7607', smooth(0.546, 0.874, y))
    warm = blend(warm, '#ff911a', 0.86 * smooth(0.93, 1.286, y))
    cream = blend('#e1c8b7', snow, smooth(0.505, 0.636, y))
    col = blend(warm, cream, white)
    col *= 1 - 0.174 * (smooth(0.765, 0.822, y) * smooth(1.009, 0.954, y) * smooth(0.07, 0.25, z))[:, None]
    add('Cheeks', '#ffffff', p, f, vc=col, rough=0.85)
    tufts(add)


def tufts(add):
    for s in [-1, 1]:
        for j in range(2):
            r = np.array(
                [
                    [0.322, 0.775, 0.024, 0.106, 0.132],
                    [0.386, 0.787, 0.028, 0.084, 0.112],
                    [0.442, 0.807, 0.032, 0.047, 0.071],
                    [0.492, 0.825, 0.035, 0.021, 0.032],
                    [0.541, 0.858, 0.036, 0.001, 0.001],
                ]
            )
            if j:
                r[:, 0] *= 0.987
                r[:, 1] -= 0.062
                r[:, 2] -= 0.042
                r[:, 3:] *= 0.82
            p, f = rings(_curve(r, 6), 28, axis='x')
            p[:, 0] *= s
            add(f'CheekTuft{s}_{j}', orange, p, f if s > 0 else f[:, ::-1], rough=0.88)
    p, f = rings(
        _curve(
            [
                [0.008, 1.217, 0.041, 0.043, 0.047],
                [0.004, 1.246, 0.052, 0.032, 0.044],
                [-0.006, 1.271, 0.057, 0.025, 0.033],
                [-0.031, 1.299, 0.047, 0.015, 0.021],
                [-0.054, 1.316, 0.035, 0.001, 0.001],
            ],
            6,
        ),
        32,
    )
    add('Forelock', '#ff8a12', p, f)


def ears(add):
    # Front and back form one tapered shell. A depressed inner bowl shares the rim.
    r = _curve(
        [
            [0.23, 1.022, -0.047, 0.148, 0.086],
            [0.243, 1.121, -0.049, 0.169, 0.099],
            [0.27, 1.224, -0.054, 0.151, 0.084],
            [0.302, 1.346, -0.059, 0.116, 0.061],
            [0.335, 1.472, -0.045, 0.071, 0.04],
            [0.358, 1.532, -0.033, 0.029, 0.023],
            [0.368, 1.546, -0.024, 0.015, 0.012],
            [0.37, 1.55, -0.019, 0.001, 0.001],
        ],
        13,
    )
    for s in [-1, 1]:
        b = np.arange(112) * 2 * pi / 112
        rows = []
        colors = []
        for cx, y, cz, w, d in r:
            u = cos(b)
            inner = 1 - (u / 0.815) ** 2 - ((y - 1.27) / 0.22) ** 4
            inn = smooth(0.013, 0.17, inner) * smooth(0.1, 0.27, sin(b))
            depth = sin(b) * d - 0.073 * smooth(0.0, 0.95, inner) * smooth(0.02, 0.27, sin(b))
            rows.append(np.stack([s * (cx + u * w), np.full(len(b), y), cz + depth - 0.24 * u * w], 1))
            c = blend('#ff8216', ink, smooth(1.329, 1.355, y - 0.066 * u))
            c = blend(c, blend('#f2b195', snow, smooth(0, 0.47, inner)), inn)
            colors.append(c)
        p, f = _loft(rows, reverse=s > 0)
        c = np.vstack([*colors, linear(orange), linear(ink)])
        add('Ear' + str(s), '#ffffff', p, f, vc=c, rough=0.83)


def mouth(add):
    # Lip-to-lip contours are strips with a shared smile parameter at each corner.
    def sheet(lo, hi, push, expression=0):
        rows = []
        t = np.linspace(-1.566, 1.566, 76)
        u = sin(t)
        x = (0.122 + 0.008 * expression) * u
        base = 0.743 - 0.021 * cos(t) ** 1.45
        for r in np.linspace(lo, hi, 18):
            y = base - (0.113 + 0.023 * expression) * cos(t) ** 1.28 * r + 0.012 * expression * u * u
            z = zface(x, y) + push
            rows.append(np.stack([x, y, z], 1))
        return grid(rows, True)

    def narrow(p):
        q = p.copy()
        q[:, 0] = 0.454 * p[:, 0]
        t = np.clip(q[:, 0] / 0.0554, -0.99999, 0.99999)
        q[:, 1] = 0.725 - 0.045 * sqrt(1 - t * t) + 0.038 * (p[:, 1] - 0.721)
        q[:, 2] = zface(*q[:, :2].T) + 0.0007
        return q

    theta = np.linspace(-pi / 2, pi / 2, 44)
    x = 0.057 * sin(theta)
    y = 0.725 - 0.045 * cos(theta)
    z = zface(x, y) + 0.0046
    p, f = tube(np.stack([x, y, z], 1), 0.0056, 12)
    target = p.copy()
    target[:, 1] -= 0.012
    target[:, 2] -= 0.065
    add('SoftSmile', '#271423', p, f, morphs={'happy': target, 'aa': target})
    for s in (-1, 1):
        p, f = ellipsoid((0.057 * s, 0.725, z[0]), (0.0056,) * 3, 20, 10)
        target = p - [0, 0.01, 0.065]
        add('Dimple' + str(s), '#271423', p, f, morphs={'happy': target, 'aa': target})
    p, f = sheet(0, 1, 0.0038)
    x, y, z = p.T
    col = blend('#ca2335', '#620f21', smooth(0.602, 0.723, y))
    add(
        'OpenSmile',
        '#ffffff',
        narrow(p),
        f,
        vc=col,
        rough=0.58,
        morphs={'happy': p, 'aa': sheet(0, 1, 0.0038, 1)[0]},
    )
    for kind, w, color in [('Tongue', 0.072, '#ff5f6b'), ('Teeth', 0.094, '#fffcf4')]:

        def patch(q, w=w, kind=kind):
            rows = []
            u = sin(np.linspace(-1.555, 1.555, 64))
            x = (1 + q * 0.055) * w * u
            base = (
                0.743
                - 0.021 * (1 - (x / (0.122 + q * 0.008)) ** 2) ** 0.725
                + 0.012 * q * (x / (0.122 + q * 0.008)) ** 2
            )
            if kind == 'Teeth':
                high = base - 0.001
                low = high - 0.024 * (1 - u * u) ** 0.78
            else:
                low = base - (0.113 + q * 0.023) * (1 - (x / (0.122 + q * 0.008)) ** 2) ** 0.64 + 0.003
                high = low + 0.041 * (1 - u * u) ** 0.77
            for r in np.linspace(0, 1, 11):
                y = low + (high - low) * r
                z = zface(x, y) + 0.006 + 0.004 * sin(pi * r) * (1 - u * u)
                rows.append(np.stack([x, y, z], 1))
            return grid(rows)

        p, f = patch(0)
        flat = narrow(p)
        flat[:, 2] -= 0.006
        add(kind, color, flat, f, rough=0.43, morphs={'happy': p, 'aa': patch(1)[0]})
    p, f = ellipsoid((0, 0.787, 0.387), (0.044, 0.027, 0.022), 44, 24)
    p[:, 0] *= 1 + 9 * (p[:, 1] - 0.787)
    add('ButtonNose', '#151525', p, f, rough=0.29)
    add('NoseLight', snow, *ellipsoid((-0.01, 0.798, 0.4068), (0.012, 0.0037, 0.0028), 24, 12), rough=0.25)


def eyes(add):
    # Both eyes have a small crescent notch at camera-left and a low turquoise catchlight.
    # Bind blink and joy to the same lid topology; the happy expression overrides blink.
    for s in [-1, 1]:
        u, v = np.meshgrid(np.linspace(-1, 1, 39), sin(np.linspace(-1.564, 1.564, 67)))
        q = sqrt(1 - v * v)
        notch = 0.016 * np.maximum(0.0, 1 - ((v + 0.094) / 0.191) ** 2) ** 0.53
        x = 0.149 * s + 0.051 * q * u + notch * (1 - u) * 0.5
        y = 0.894 + 0.066 * v
        base = np.stack([x, y, zface(x, y) + 0.007], 2)
        p, f = grid(base)
        # Track corners and move inwards towards the same closed lid.
        t = np.clip(0.865 * u + 0.135 * u * q, -1, 1)
        smileX = 0.149 * s + 0.057 * t
        smileY = 0.853 + 0.062 * (1 - t * t) + 0.004 * t * s + v * (0.0037 + 0.009 * (1 - t * t) ** 0.53)
        shut = np.stack([smileX, smileY, zface(smileX, smileY) + 0.007], 2).reshape(-1, 3)
        add('OvalEye' + str(s), '#031426', p, f, rough=0.85, morphs={'blink': shut, 'happy': shut})
        p, f = ellipsoid((0.149 * s + 0.011, 0.871, 0), (0.018, 0.025, 0.0022), 32, 18)
        p[:, 2] += zface(*p[:, :2].T) + 0.008
        closed = p.copy()
        closed[:, 0] = 0.149 * s + 0.14 * (p[:, 0] - 0.149 * s)
        closed[:, 1] = 0.917 + 0.018 * (p[:, 1] - 0.871)
        closed[:, 2] = zface(*closed[:, :2].T) + 0.001
        add('IrisLight' + str(s), '#256271', p, f, rough=0.71, morphs={'blink': closed, 'happy': closed})
        p, f = ellipsoid((0, 0, 0), (0.025, 0.0125, 0.005), 28, 16)
        p[:, 1] -= p[:, 0] * s * 0.39
        p[:, 0] += 0.146 * s
        p[:, 1] += 0.981
        p[:, 2] += zface(*p[:, :2].T) + 0.001
        raised = p.copy()
        raised[:, 1] += 0.021
        raised[:, 2] += zface(*raised[:, :2].T) - zface(*p[:, :2].T)
        add('Brow' + str(s), '#211922', p, f, rough=0.82, morphs={'happy': raised})


def visor(add):
    # One cylindrical lens including the narrow, raised nose bridge.
    def lens(t, v):
        a = 1.19 * t
        r = 0.46 + 0.009 * sin(pi * v)
        corner = 0.027 * (1 - sqrt(np.maximum(0, 1 - smooth(0.86, 1, abs(t)) ** 2)))
        bottom = 0.800 + 0.048 * exp(-((t / 0.155) ** 2)) + 0.027 * t * t + corner
        top = 1.004 - 0.024 * t * t - corner
        return np.stack([r * sin(a), bottom + v * (top - bottom), 0.417 * cos(a) + 0.007 * sin(pi * v)], -1)

    t = np.linspace(-1, 1, 221)
    v = np.linspace(0, 1, 53)
    p, f = grid(lens(t[None, :], v[:, None]))
    x, y, _ = p.T
    u = x - 0.465 * (y - 0.88)
    shine = np.zeros(len(x))
    for center, width, k in [
        (-0.286, 0.022, 0.43),
        (-0.248, 0.006, 0.30),
        (0.231, 0.026, 0.34),
        (0.277, 0.006, 0.42),
        (0.349, 0.009, 0.27),
    ]:
        shine += k * smooth(width + 0.004, width - 0.003, abs(u - center))
    shine *= smooth(0.797, 0.978, y)
    tint = blend('#049dc7', '#00ccdd', smooth(0.812, 1.0, y))
    rgb = blend(tint, '#edffff', shine)
    # Optical window is less reflective right over the eyes.
    eyezone = exp(-(((abs(x) - 0.163) / 0.093) ** 4) - ((y - 0.91) / 0.105) ** 4)
    rgba = np.column_stack([rgb, 0.73 + 0.147 * smooth(0.807, 0.991, y) + 0.32 * shine - 0.39 * eyezone])
    add('ARLens', '#ffffff', p, f, alpha=0.84, rough=0.31, metal=0.06, vc=rgba)
    for k in (0, 1):
        add(
            'AquaRim' + str(k),
            '#059eaf',
            *tube(lens(t, np.full(t.size, k)), 0.006, 12),
            rough=0.28,
            metal=0.19,
        )
        add(
            'EdgeShine' + str(k),
            '#68fffb',
            *tube(lens(t, np.full(t.size, k)) + [0, 0.001, 0.005], 0.00175, 8),
            rough=0.23,
            emit=0.26,
        )
    for s in (-1, 1):
        add('LensEdge' + str(s), '#00a7b4', *tube(lens(np.full(v.size, s), v), 0.009, 12), rough=0.28)
        for j, (cx, cz, rx, ry, rz, paint) in enumerate(
            [
                (0.435, 0.099, 0.04, 0.108, 0.095, '#0c818e'),
                (0.459, 0.093, 0.035, 0.105, 0.091, '#1eceda'),
                (0.479, 0.096, 0.026, 0.092, 0.08, '#c4f3f4'),
                (0.494, 0.102, 0.014, 0.078, 0.066, '#2ab8c7'),
                (0.501, 0.105, 0.009, 0.063, 0.054, '#13a4b6'),
            ]
        ):
            p, f = ellipsoid((0, 0, 0), (rx, ry, rz), 36, 22)
            p[:, 0] += cx
            p[:, 1] += 0.891
            p[:, 2] += cz
            p[:, 0] *= s
            add(f'Comms{s}_{j}', paint, p, f if s > 0 else f[:, ::-1], rough=0.29, metal=0.17)
        add(
            'RelayLight' + str(s),
            '#c9ffff',
            *ellipsoid((s * 0.509, 0.893, 0.109), (0.004, 0.034, 0.029)),
            rough=0.25,
            emit=0.7,
        )
        t = np.linspace(-0.26, pi / 2 + 0.025, 62)
        y = 0.897 - 0.025 * sin(t)
        w, d = profile(y)
        bridge = np.stack([s * (w + 0.004) * cos(t), y, -(d + 0.003) * sin(t)], 1)
        add('RelayBand' + str(s), '#0e6280', *tube(bridge, 0.021, 12), rough=0.53)
        add('RelayTrim' + str(s), '#11c6da', *tube(bridge + [0, 0.018, 0], 0.006, 10), rough=0.35)
    add(
        'Antenna',
        '#67cbd5',
        *tube([[0.463, 0.947, 0.056], [0.445, 1.109, 0.036], [0.435, 1.181, 0.024]], 0.0085, 12),
        metal=0.46,
        rough=0.36,
    )
    add('Beacon', '#43f7fe', *ellipsoid((0.435, 1.18, 0.023), (0.011, 0.019, 0.011)), emit=0.4)


def face(add):
    shell(add)
    ears(add)
    mouth(add)
    eyes(add)
    visor(add)
