"""Feite's soft, one-piece flight suit. Local bind space: Y up, +Z forward."""

import numpy as np
from geometry import _curve, ellipsoid, rings, tube

navy, rib, hem = '#0b315d', '#0b294f', '#173d65'
white, sky, orange = '#c0d2e8', '#a5c3de', '#ff7715'
sides = [(1, 'left'), (-1, 'right')]


def ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def trunk(p):
    y = p[:, 1]
    hips, chest = 1 - ease(y, 0.265, 0.359), ease(y, 0.345, 0.435)
    neck = 0.3 * ease(y, 0.468, 0.534)
    return {'hips': hips, 'spine': 1 - hips - chest, 'chest': chest - neck, 'neck': neck}


def full_skin(p):
    x, y, _ = p.T
    w = trunk(p)
    for sign, side in sides:
        leg = ease(y, 0.271, 0.15) * ease(sign * x, 0, 0.069)
        calf = 1 - ease(y, 0.092, 0.173)
        w[side + 'LowerLeg'] = leg * calf
        w[side + 'UpperLeg'] = leg * (1 - calf)
        w['hips'] -= leg
    return w


def arm_skin(p, side):
    x = abs(p[:, 0])
    shoulder = ease(x, 0.103, 0.178)
    elbow = ease(x, 0.236, 0.343)
    wrist = 0.38 * ease(x, 0.343, 0.401)
    return {
        side + 'Shoulder': 1 - shoulder,
        side + 'UpperArm': shoulder - elbow,
        side + 'LowerArm': elbow - wrist,
        side + 'Hand': wrist,
    }


def mirror(p, f, sign):
    return (p, f) if sign > 0 else (p * [-1, 1, 1], f[:, ::-1])


# Height, lateral radius, depth, forward centre.
torso = _curve(
    [
        (0.241, 0.188, 0.14, 0.008),
        (0.264, 0.188, 0.147, 0.010),
        (0.290, 0.184, 0.151, 0.011),
        (0.312, 0.182, 0.149, 0.011),
        (0.330, 0.173, 0.146, 0.010),
        (0.347, 0.174, 0.145, 0.008),
        (0.384, 0.177, 0.140, 0.006),
        (0.422, 0.174, 0.132, 0.005),
        (0.448, 0.16, 0.122, 0.004),
        (0.465, 0.141, 0.112, 0.003),
        (0.477, 0.115, 0.100, 0.002),
        (0.485, 0.088, 0.081, 0),
    ],
    3,
)


def front(x, y):
    r, d, z = (np.interp(y, torso[:, 0], col) for col in torso.T[1:])
    return z + d * np.sqrt(np.maximum(0.01, 1 - (x / r) ** 2))


def flight_suit():
    # One continuous shell from ankle to collar, including a shared inseam.
    pts, faces, lookup = [], [], {}

    def point(x, y, z):
        key = (round(x, 7), round(y, 7), round(z, 7))
        if key not in lookup:
            lookup[key] = len(pts)
            pts.append((x, y, z))
        return lookup[key]

    def bridge(lo, hi, sign=1):
        for j in range(len(lo)):
            a, b, c, d = lo[j - 1], lo[j], hi[j - 1], hi[j]
            if sign > 0:
                faces.extend(((a, c, b), (b, c, d)))
            else:
                faces.extend(((a, b, c), (b, d, c)))

    half, inner = 32, 24
    a = np.linspace(-np.pi / 2, np.pi / 2, half + 1)
    b = np.linspace(np.pi / 2, 3 * np.pi / 2, inner + 1)[1:-1]
    phi = np.r_[a, b]
    for sign, _ in sides:
        prev = None
        for h, x, r, d, z in _curve(
            [
                (0.073, 0.139, 0.071, 0.076, 0),
                (0.082, 0.138, 0.081, 0.085, 0.003),
                (0.109, 0.13, 0.081, 0.089, 0.006),
                (0.122, 0.126, 0.087, 0.093, 0.006),
                (0.135, 0.123, 0.096, 0.099, 0.006),
                (0.144, 0.121, 0.098, 0.103, 0.006),
            ],
            3,
        ):
            row = [point(sign * (x + r * np.cos(t)), h, z + d * np.sin(t)) for t in phi]
            if prev is None:
                bridge([point(sign * x, h, z)] * len(row), row, sign)
                faces[:] = [f for f in faces if len(set(f)) == 3]
            else:
                bridge(prev, row, sign)
            prev = row
        start = np.array([pts[k] for k in row])
        join = np.array(
            [(sign * 0.188 * np.cos(t), 0.241, 0.008 + 0.14 * np.sin(t)) for t in a]
            + [(0.0, 0.185 + 0.056 * np.sin(t) ** 4, 0.008 + 0.14 * np.sin(t)) for t in b]
        )
        for q in np.linspace(0.1, 1, 10):
            qx = q + (0.44 * q * (1 - q) * (1 - 2 * q)) * (np.cos(phi) > 0)
            qy = q + 0.25 * q * (1 - q) * np.minimum(0.0, np.cos(phi)) ** 2
            delta = join - start
            row = [point(*v) for v in start + delta * np.column_stack((qx, qy, np.full(len(qx), q)))]
            bridge(prev, row, sign)
            prev = row
    prev = None
    for y, r, d, z in torso:
        row = [point(r * np.cos(t), y, z + d * np.sin(t)) for t in np.arange(half * 2) * np.pi / half]
        if prev is not None:
            bridge(prev, row)
        prev = row
    center = point(0, torso[-1, 0], 0)
    faces.extend((row[j], row[j - 1], center) for j in range(len(row)))
    return np.array(pts), np.array(faces)


def foot():
    p, f = rings(
        _curve(
            [
                (0.146, 0.000, 0.019, 0.063, 0.075),
                (0.147, 0.003, 0.019, 0.076, 0.089),
                (0.148, 0.012, 0.020, 0.087, 0.103),
                (0.148, 0.030, 0.022, 0.093, 0.107),
                (0.147, 0.051, 0.021, 0.093, 0.105),
                (0.145, 0.070, 0.012, 0.086, 0.089),
                (0.142, 0.084, 0.004, 0.077, 0.080),
                (0.140, 0.098, 0.003, 0.067, 0.068),
                (0.139, 0.104, 0.002, 0.051, 0.051),
            ],
            3,
        ),
        n=56,
        power=0.91,
    )
    x, y, z = p.T
    toes = (1 + np.cos((x - 0.148) * 112)) * 0.5
    p[:, 2] += 0.013 * toes * ease(z, 0.081, 0.127)
    p[:, 1] += 0.010 * toes * ease(z, 0.075, 0.114) * ease(y, 0.026, 0.059)
    p[:, 2] -= 0.15 * (x - 0.148)
    return p, f


def build(add):
    def shape(name, color, mesh, skin, rough=0.77):
        p, f = mesh
        # Soft occlusion under fabric hems, on the inseam and in the paw grooves.
        x, y, z = p.T
        u = abs(x)
        shade = None
        if name == 'Coverall':
            shade = 1 - 0.34 * ease(y, 0.37, 0.492) - 0.19 * ease(y, 0.153, 0.115)
            shade -= 0.22 * ease(u, 0.082, 0.031) * ease(y, 0.244, 0.189)
            shade -= 0.13 * np.exp(-(((y - 0.332) / 0.012) ** 2))
            shade -= 0.09 * np.exp(-((x / 0.010) ** 2)) * ease(z, 0.083, 0.133)
        if name.endswith('Sleeve'):
            shade = 1 - 0.24 * ease(u, 0.226, 0.135) - 0.18 * ease(u, 0.318, 0.351)
        if name.endswith('Foot'):
            shade = 1 - 0.35 * ease(y, 0.056, 0.086) - 0.36 * ease(y, 0.021, 0.0)
            shade -= 0.08 * (1 - np.cos((u - 0.148) * 112)) * ease(z, 0.079, 0.114)
        vc = np.repeat(shade[:, None], 3, axis=1) if shade is not None else None
        add('Flight' + name, color, p, f, skin(p) if callable(skin) else skin, rough=rough, vc=vc)

    shape('Coverall', navy, flight_suit(), full_skin)
    shape(
        'Collar',
        rib,
        rings(
            _curve(
                [
                    (0, 0.456, 0, 0.114, 0.093),
                    (0, 0.466, 0, 0.136, 0.111),
                    (0, 0.478, 0, 0.14, 0.118),
                    (0, 0.506, 0, 0.139, 0.116),
                    (0, 0.514, 0, 0.133, 0.113),
                    (0, 0.516, 0, 0.118, 0.104),
                ],
                4,
            ),
            48,
        ),
        trunk,
    )
    shape(
        'CollarEdge',
        hem,
        rings(
            [
                (0, y, 0, r, d)
                for y, r, d in [
                    (0.5, 0.139, 0.115),
                    (0.503, 0.141, 0.118),
                    (0.509, 0.140, 0.117),
                    (0.511, 0.136, 0.112),
                ]
            ],
            48,
        ),
        trunk,
    )
    shape('Neck', '#fff6e4', rings([(0, 0.48, 0, 0.118, 0.104), (0, 0.563, 0, 0.132, 0.105)], 40), trunk)
    # A separate tailored shell leaves space at the belly and a real folded hem.
    jacket = _curve(
        [
            (0.205, 0.206, 0.164, 0.008),
            (0.208, 0.216, 0.176, 0.008),
            (0.218, 0.219, 0.179, 0.008),
            (0.245, 0.217, 0.181, 0.007),
            (0.301, 0.208, 0.179, 0.005),
            (0.346, 0.206, 0.174, 0.004),
            (0.400, 0.209, 0.161, 0.003),
            (0.441, 0.202, 0.144, 0.002),
            (0.470, 0.186, 0.126, 0.001),
            (0.492, 0.157, 0.109, 0.001),
            (0.499, 0.129, 0.101, 0),
        ],
        5,
    )

    def surface(x, y):
        a, b, z = [np.interp(y, jacket[:, 0], u) for u in jacket.T[1:]]
        return b * np.maximum(0.002, 1 - abs(x / a) ** 2.19) ** (1 / 2.19) + z

    p, f = rings([(0, y, z, r, d) for y, r, d, z in jacket], 84, power=2 / 2.19)
    x, y, z = p.T
    shade = (
        1.0
        - 0.22 * ease(y, 0.398, 0.49)
        - 0.24 * ease(y, 0.232, 0.204)
        - 0.13 * np.exp(-(((x - 0.008) / 0.009) ** 2)) * ease(z, 0.11, 0.17)
    )
    add('OfficerCoat', '#0c345e', p, f, trunk(p), vc=np.repeat(shade[:, None], 3, 1), rough=0.79)
    for j, (y, c, r) in enumerate([(0.216, '#061e3c', 0.0025), (0.222, '#315882', 0.0011)]):
        a = np.linspace(0, 2 * np.pi, 121)
        u = np.cos(a)
        v = np.sin(a)
        pts = np.stack(
            [0.219 * np.sign(u) * abs(u) ** 0.913, 0 * u + y, 0.008 + 0.179 * np.sign(v) * abs(v) ** 0.913],
            1,
        )
        shape('HemCord' + str(j), c, tube(pts, r, 8), trunk)
    ys = np.linspace(0.218, 0.365, 28)
    shape(
        'FrontOverlap',
        '#051c39',
        tube(np.stack([ys * 0 + 0.012, ys, surface(0.012, ys) + 0.001], 1), 0.0023, 10),
        trunk,
    )

    def fitting(n, x, y, c, sx, sy, sz, dz, rough):
        p, f = ellipsoid((x, y, 0), (sx, sy, sz), 22, 13)
        p[:, 2] += surface(p[:, 0], p[:, 1]) + dz
        add(n, c, p, f, trunk(p), rough=rough, metal=0.44)

    for j, y in enumerate((0.308, 0.256)):
        fitting('ButtonBase' + str(j), -0.004, y, '#061934', 0.013, 0.013, 0.004, 0.002, 0.61)
        fitting('SilverButton' + str(j), -0.004, y, '#bacfe0', 0.009, 0.009, 0.004, 0.006, 0.25)
    fitting('Zip', 0, 0.351, '#a3bdcf', 0.013, 0.010, 0.005, 0.013, 0.36)
    fitting('ZipPull', 0, 0.335, '#d1e3f0', 0.006, 0.013, 0.003, 0.018, 0.32)
    fitting('ZipEye', 0, 0.331, '#2a425b', 0.0025, 0.003, 0.002, 0.020, 0.58)

    def bibfront(x, y):
        return surface(x, y) + 0.007

    def patch(n, color, rows):
        p = np.asarray(rows)
        m, k = p.shape[:2]
        q = np.arange(k * m).reshape(m, k)[:-1, :-1].ravel()
        f = np.vstack((np.stack([q, q + 1, q + k], 1), np.stack([q + k, q + 1, q + k + 1], 1)))
        p = p.reshape((-1, 3))
        add('FIT_' + n, color, p, f, trunk(p), rough=0.72, double=True)

    for layer, (name, w, bottom, c, depth) in enumerate(
        [('Piping', 0.145, 0.345, '#041b3a', 0), ('Blue', 0.139, 0.355, '#0069dc', 0.003)]
    ):
        rows = []
        for t in np.linspace(0.002, 1, 43):
            u = np.linspace(-1, 1, 66)
            x = u * w * (t**1.09)
            y = bottom + t * (0.496 - bottom) + 0.009 * u * u * t
            rows.append(np.stack([x, y, bibfront(x, y) + depth], 1))
        patch(name, c, rows)
    for s in (-1, 1):
        t = np.linspace(0.001, 1, 34)
        x = s * 0.14 * t**1.09
        y = 0.351 + t * 0.154
        shape(
            'ScarfEdge' + str(s),
            '#062244',
            tube(np.stack([x, y, bibfront(x, y) + 0.003], 1), 0.003, 8),
            trunk,
        )
    # Letter strokes share the garment curvature, so the logotype remains readable obliquely.
    for name, x0, x1, y0, y1 in [
        ('FBar', -0.049, -0.041, -0.018, 0.018),
        ('FTop', -0.049, -0.011, 0.010, 0.018),
        ('FMid', -0.049, -0.017, -0.004, 0.003),
        ('I', -0.004, 0.004, -0.018, 0.018),
        ('T', 0.026, 0.034, -0.018, 0.018),
        ('TBar', 0.011, 0.049, 0.01, 0.018),
    ]:
        rows = []
        for h in np.linspace(y0, y1, 6):
            x = np.linspace(x0, x1, 8) + 0.21 * h
            y = 0.431 + h + 0.005 * (x / 0.1) ** 2
            rows.append(np.stack([x, y, bibfront(x, y) + 0.0056], 1))
        patch(name, '#f3feff', rows)

    # Curved panels are cut separately at the gorge so the notched lapels cast a distinct edge.
    for sign, side in sides:
        for label, c, pts in [
            ('Lapel', '#1f5486', [(0.006, 0.329), (0.157, 0.409), (0.119, 0.419), (0.102, 0.46)]),
            ('Roll', '#245c92', [(0.069, 0.418), (0.174, 0.431), (0.135, 0.494), (0.117, 0.491)]),
            ('Pocket', '#061e39', [(0.082, 0.261), (0.172, 0.281), (0.172, 0.309), (0.082, 0.289)]),
            ('Flap', '#194575', [(0.083, 0.265), (0.173, 0.285), (0.173, 0.305), (0.083, 0.285)]),
        ]:
            data = []
            for t in np.linspace(0, 1, 18):
                a = (1 - t) * np.array(pts[0]) + t * np.array(pts[3])
                b = (1 - t) * np.array(pts[1]) + t * np.array(pts[2])
                x, y = np.linspace(a, b, 24).T
                x *= sign
                relief = {'Lapel': 0.014, 'Roll': 0.018, 'Pocket': 0.0025, 'Flap': 0.005}[label]
                data.append(np.stack([x, y, surface(x, y) + relief + 0.002 * np.sin(t * np.pi)], 1))
            if sign < 0:
                data = [p[::-1] for p in data]
            patch(side + label, c, data)
            if label in ('Lapel', 'Roll'):
                shape(side + label + 'Trim', '#072a50', tube(np.array(data[0]), 0.0026, 8), trunk)
                shape(
                    side + label + 'Seam',
                    '#5b8cb7',
                    tube(np.array(data[2]) + [0, 0, 0.0007], 0.00096, 8),
                    trunk,
                )

    sleeve = rings(
        _curve(
            [
                (0.101, 0.422, 0, 0.053, 0.060),
                (0.135, 0.424, 0, 0.076, 0.081),
                (0.165, 0.427, 0, 0.086, 0.093),
                (0.193, 0.43, 0, 0.085, 0.089),
                (0.232, 0.431, 0, 0.084, 0.085),
                (0.269, 0.431, 0, 0.082, 0.079),
                (0.285, 0.431, 0, 0.078, 0.079),
                (0.31, 0.431, 0, 0.076, 0.077),
                (0.339, 0.431, 0, 0.065, 0.066),
                (0.352, 0.431, 0, 0.062, 0.064),
                (0.368, 0.431, 0, 0.059, 0.06),
                (0.381, 0.431, 0, 0.052, 0.052),
                (0.389, 0.431, 0, 0.048, 0.048),
            ],
            3,
        ),
        32,
        axis='x',
    )
    boot = foot()
    for sign, side in sides:

        def arm(n, c, item, skin=None, side=side, sign=sign):
            shape(side + n, c, mirror(*item, sign), skin or (lambda p: arm_skin(p, side)))

        def leg(n, c, item, skin=None, side=side, sign=sign):
            shape(side + n, c, mirror(*item, sign), skin or full_skin)

        arm('Sleeve', navy, sleeve)
        leg('Foot', orange, boot, side + 'Foot')
        for i, (a, b, r, c) in enumerate(
            [
                (0.338, 0.393, 0.069, rib),
                (0.345, 0.351, 0.071, white),
                (0.356, 0.362, 0.0706, sky),
                (0.367, 0.373, 0.0702, white),
                (0.382, 0.39, 0.0658, hem),
            ]
        ):
            rows = [
                (x, 0.431, 0, d, d + 0.001)
                for x, d in [
                    (a, r - 0.003),
                    (a + 0.001, r),
                    (b - 0.001, r - 0.064 * (b - a)),
                    (b, r - 0.003 - 0.064 * (b - a)),
                ]
            ]
            arm('Cuff' + str(i), c, rings(rows, 32, axis='x'))
        for i, (a, b, c, r) in enumerate(
            [
                (0.076, 0.123, rib, 0.088),
                (0.080, 0.085, white, 0.090),
                (0.092, 0.097, sky, 0.090),
                (0.104, 0.109, white, 0.090),
                (0.114, 0.122, hem, 0.088),
            ]
        ):
            rows = [
                (
                    0.139 - 0.255 * (y - 0.073),
                    y,
                    0.002 + 0.08 * (y - 0.073),
                    d,
                    d + 0.005 + 0.104 * (y - 0.073),
                )
                for y, d in [(a, r - 0.003), (a + 0.001, r), (b - 0.001, r), (b, r - 0.003)]
            ]
            leg('Hem' + str(i), c, rings(rows, 40))
