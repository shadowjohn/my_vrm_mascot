"""FIT's official white jumpsuit and left-tied neckerchief. Bind space is Y up, +Z forward."""

import numpy as np
from build import linear
from geometry import _curve, _loft, ellipsoid, rings
from suit import ease, mirror, sides

WHITE = '#fdfdfd'
BLUE = '#0189ff'
ORANGE = '#fe8222'

# One profile for the skin and the printing, from the top of the inseam to inside the chin.
# Height, half width, half depth, forward offset.
TORSO = _curve(
    [
        (0.270, 0.206, 0.154, 0.010),
        (0.315, 0.206, 0.167, 0.014),
        (0.368, 0.203, 0.171, 0.015),
        (0.432, 0.193, 0.164, 0.010),
        (0.491, 0.180, 0.151, 0.005),
        (0.539, 0.177, 0.138, 0.003),
        (0.575, 0.171, 0.129, 0.001),
        (0.603, 0.153, 0.117, 0.000),
        (0.622, 0.132, 0.105, 0.000),
        (0.658, 0.119, 0.102, 0.000),
    ],
    4,
)


def profile(y):
    return (np.interp(y, TORSO[:, 0], col) for col in TORSO.T[1:])


def body_skin(p):
    x, y, _ = p.T
    hips = 1 - ease(y, 0.29, 0.392)
    chest = ease(y, 0.39, 0.486)
    neck = 0.24 * ease(y, 0.567, 0.641)
    skin = {'hips': hips, 'spine': 1 - hips - chest, 'chest': chest - neck, 'neck': neck}
    for sign, side in sides:
        leg = ease(y, 0.289, 0.176) * ease(sign * x, 0, 0.070)
        calf = leg * ease(y, 0.188, 0.109)
        foot = 0.24 * calf * ease(y, 0.103, 0.069)
        skin[side + 'UpperLeg'] = leg - calf
        skin[side + 'LowerLeg'] = calf - foot
        skin[side + 'Foot'] = foot
        skin['hips'] -= leg
    return skin


def coverall(add):
    # Each thigh ends in half the belly loop and half a shared curved inseam.
    # Weld these coincident loops before computing normals and joint weights.
    n = 56
    phi = np.arange(n) * (2 * np.pi / n) - np.pi / 2
    u, v = np.cos(phi), np.sin(phi)
    h, r, d, z = TORSO[0]
    seam = np.where(u < 0, 0.218 + (h - 0.218) * v**4, h)
    join = np.column_stack((r * np.maximum(u, 0), seam, z + d * v))
    layers, stripe_loops = [], []
    # Closely spaced loops give sharp stripe boundaries without extra floating meshes.
    heights = [0.072, 0.076, 0.080, 0.087, 0.088, 0.101, 0.102,
               0.109, 0.110, 0.123, 0.124, 0.136, 0.150, 0.168]
    for y in heights:
        if 0.088 <= y <= 0.101 or 0.110 <= y <= 0.123:
            stripe_loops.append(len(layers))
        x = 0.143 - 0.261 * (y - 0.076)
        rad = 0.088 + 0.087 * (y - 0.076) - 0.006 * ease(y, 0.078, 0.072)
        layers.append(np.column_stack((x + rad * u, y + 0.013 * u, 0.004 + (rad + 0.005) * v)))
    last = layers[-1]
    for t in np.linspace(0.1, 1, 10):
        delta = t * (join - last)
        delta[:, 0] *= 1 + 0.28 * (1 - t) * (1 - 2 * t) * np.maximum(u, 0)
        layers.append(last + delta)
    leg, lf = _loft(layers, reverse=True)
    body, bf = rings([(0, y, z, r, d) for y, r, d, z in TORSO], n)
    # Keep only the ankle and neck caps.
    leg, lf = leg[:-1], lf[:-n]
    bf = np.vstack([bf[:-2 * n], bf[-n:]])
    body[-2] = body[-1]  # Weld the unused bottom cap centre away with the seam vertices.
    other, of = mirror(leg, lf, -1)
    p, remap = np.unique(np.round(np.vstack([leg, other, body]), 8), axis=0, return_inverse=True)
    remap = remap.ravel()
    f = remap[np.vstack([lf, of + len(leg), bf + 2 * len(leg)])]

    # Relax the transition from two circular legs to one belly loop.
    src, dst = f.ravel(), np.roll(f, 1, axis=1).ravel()
    degree = np.bincount(src)[:, None]
    weight = 0.5 * ease(p[:, 1], 0.138, 0.182) * ease(p[:, 1], 0.325, 0.273)
    for _ in range(10):
        total = np.zeros_like(p)
        np.add.at(total, src, p[dst])
        p += weight[:, None] * (total / degree - p)

    x, y, _ = p.T
    shade = 1 - 0.21 * ease(y, 0.490, 0.628)
    shade -= 0.15 * ease(abs(x), 0.084, 0.028) * ease(y, 0.270, 0.200)
    vc = np.repeat(shade[:, None], 3, axis=1)
    stripe = np.isin(np.arange(len(leg)) // n, stripe_loops)
    vc[remap[:2 * len(leg)][np.tile(stripe, 2)]] = linear(BLUE) / linear(WHITE)
    add('WhiteCoverall', WHITE, p, f, body_skin(p), rough=0.81, vc=vc)


def limbs(add):
    sleeve = rings(
        _curve(
            [
                (0.092, 0.535, 0, 0.055, 0.064),
                (0.131, 0.542, 0, 0.073, 0.084),
                (0.169, 0.547, 0, 0.074, 0.081),
                (0.225, 0.549, 0, 0.070, 0.075),
                (0.267, 0.550, 0, 0.067, 0.071),
                (0.327, 0.550, 0, 0.064, 0.069),
                (0.378, 0.550, 0, 0.061, 0.068),
                (0.388, 0.550, 0, 0.060, 0.067),
                (0.392, 0.550, 0, 0.057, 0.064),
                (0.391, 0.550, 0, 0.052, 0.058),
            ],
            4,
        ),
        40,
        axis='x',
    )
    # Curve the hem away from the thumb pad for both the open mitt and the grip.
    x, _, z = sleeve[0].T
    x -= 0.017 * ease(x, 0.296, 0.388) * ease(z, 0.002, 0.050)
    foot = rings(
        _curve(
            [
                (0.151, 0.000, 0.018, 0.056, 0.072),
                (0.151, 0.004, 0.018, 0.073, 0.087),
                (0.150, 0.015, 0.018, 0.084, 0.100),
                (0.149, 0.034, 0.018, 0.090, 0.107),
                (0.147, 0.055, 0.014, 0.090, 0.104),
                (0.144, 0.076, 0.007, 0.085, 0.091),
                (0.140, 0.091, 0.004, 0.076, 0.081),
                (0.138, 0.100, 0.004, 0.058, 0.061),
            ],
            4,
        ),
        48,
        power=0.96,
    )
    for sign, side in sides:
        prefix = 'White' + side.title()
        p, f = mirror(*sleeve, sign)
        x = abs(p[:, 0])
        arm = ease(x, 0.114, 0.195)
        forearm = ease(x, 0.210, 0.321)
        wrist = 0.64 * ease(x, 0.326, 0.392)
        skin = {
            side + 'Shoulder': 1 - arm,
            side + 'UpperArm': arm - forearm,
            side + 'LowerArm': forearm - wrist,
            side + 'Hand': wrist,
        }
        shade = 1 - 0.14 * ease(x, 0.217, 0.124)
        add(prefix + 'Sleeve', WHITE, p, f, skin, rough=0.81, vc=np.repeat(shade[:, None], 3, 1))
        p, f = mirror(*foot, sign)
        calf = 0.58 * ease(p[:, 1], 0.042, 0.094)
        skin = {side + 'Foot': 1 - calf, side + 'LowerLeg': calf}
        shade = 1 - 0.22 * ease(p[:, 1], 0.060, 0.091) - 0.23 * ease(p[:, 1], 0.021, 0)
        add(prefix + 'Foot', ORANGE, p, f, skin, rough=0.78, vc=np.repeat(shade[:, None], 3, 1))


def scarf(add):
    # A single wrapped cloth. The offset point and knot are on opposite sides.
    theta = np.linspace(-np.pi, np.pi, 144, endpoint=False)
    u, v = np.sin(theta), np.cos(theta)
    hem = 0.465 + np.where(u < -0.26, 0.174, 0.104) * abs(u + 0.26)
    hem = np.where(v > 0, hem, 0.596 + 0.010 * v)
    layers = []
    for t, offset in [(0.0, -0.004), (0.0, 0.008), (0.015, 0.014)] + [
        (t, 0.016) for t in np.linspace(0.035, 1, 30)
    ]:
        y = hem + t * (0.646 - hem)
        r, d, z = profile(y)
        layers.append(np.column_stack(((r + offset) * u, y, z + (d + offset) * v)))
    p, f = _loft(layers)
    shade = np.ones_like(p)
    shade[:2 * len(u)] *= 0.38
    shade[2 * len(u):3 * len(u)] *= 0.72
    add('WhiteScarf', BLUE, p, f, body_skin(p), rough=0.75, vc=shade)

    def print_on_cloth(name, color, x0, x1, y0, y1, offset):
        x, y = np.meshgrid(np.linspace(x0, x1, 12), np.linspace(y0, y1, 8))
        x += 0.225 * (y - 0.55)
        r, d, z = profile(y)
        z = z + (d + offset) * np.sqrt(1 - (x / (r + offset)) ** 2)
        p = np.column_stack((x.ravel(), y.ravel(), z.ravel()))
        w = x.shape[1]
        i = np.arange(x.size).reshape(x.shape)[:-1, :-1].ravel()
        f = np.vstack((np.column_stack((i, i + 1, i + w)), np.column_stack((i + w, i + 1, i + 1 + w))))
        add('White' + name, color, p, f, body_skin(p), rough=0.75)

    print_on_cloth('ChestTab', BLUE, -0.111, -0.022, 0.445, 0.478, 0.0025)
    for name, x0, x1, y0, y1 in [
        ('F', -0.093, -0.081, 0.530, 0.580),
        ('FTop', -0.081, -0.047, 0.570, 0.580),
        ('FMid', -0.081, -0.052, 0.550, 0.559),
        ('I', -0.039, -0.027, 0.530, 0.580),
        ('T', -0.002, 0.010, 0.530, 0.570),
        ('TTop', -0.020, 0.028, 0.570, 0.580),
    ]:
        print_on_cloth('FIT' + name, WHITE, x0, x1, y0, y1, 0.0185)

    p, f = ellipsoid((0.154, 0.605, 0.075), (0.030, 0.025, 0.029), 24, 14)
    add('WhiteScarfKnot', '#087ce2', p, f, body_skin(p))
    # One end curls over the shoulder, the other drapes in front.
    upper = [
        (0.157, 0.606, 0.071, 0.010, 0.015),
        (0.184, 0.623, 0.026, 0.013, 0.025),
        (0.211, 0.623, -0.031, 0.016, 0.029),
        (0.233, 0.607, -0.081, 0.016, 0.015),
        (0.250, 0.594, -0.100, 0.003, 0.006),
    ]
    lower = [
        (0.154 + 0.074 * t, 0.597 - 0.046 * t, 0.080 + 0.014 * t, r, 0.57 * r)
        for t, r in [(0, 0.008), (0.32, 0.016), (0.57, 0.019), (0.84, 0.014), (1, 0.003)]
    ]
    for name, rows, color in [('Upper', upper, BLUE), ('Lower', lower, '#006bce')]:
        p, f = rings(_curve(rows, 5), 24, axis='x')
        add('WhiteScarf' + name, color, p, f, body_skin(p))


def build(add):
    coverall(add)
    limbs(add)
    scarf(add)
