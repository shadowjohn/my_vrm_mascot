"""One continuous four-digit mitt with an opposable thumb, plus wrist-space sockets."""

import numpy as np
from geometry import _curve, _loft, tube


def clearance(mesh, s):
    p, f = mesh
    axis = np.array([0.515 * s, 0.372])
    delta = p[:, :2] - axis
    r = np.linalg.norm(delta, axis=1)
    # A light contact patch follows the cylinder. Leave enough room for rigid bar motion.
    p[:, :2] = axis + delta * (np.maximum(0.0202, r) / r)[:, None]
    return p, f


def joined(s, hold):
    # Lengthwise sections perpendicular to the centre line, bending around the grip axis.
    # Four shallow scallops keep a single outer contour in a long shot.
    a = np.arange(80) * 2 * np.pi / 80
    zn = np.sin(a)
    yn = np.cos(a)
    sections = []
    for dist, thick, wide in _curve(
        [
            [-0.046, 0.036, 0.041],
            [0.002, 0.044, 0.052],
            [0.033, 0.044, 0.066],
            [0.061, 0.039, 0.069],
            [0.089, 0.035, 0.069],
            [0.115, 0.031, 0.065],
            [0.134, 0.026, 0.056],
            [0.149, 0.018, 0.041],
            [0.156, 0.009, 0.029],
            [0.159, 0.002, 0.008],
        ],
        6,
    ):
        progress = np.clip((dist - 0.08) / 0.064, 0, 1)
        z = zn * wide
        crease = 0.5 + 0.5 * np.cos(4 * np.pi * z / 0.064)
        rib = 1 - (0.077 if hold else 0.047) * progress * crease**2
        h = yn * thick * rib
        u = dist - 0.00175 * progress * crease**2
        # A nearly circular grip with the fingers wrapping from the palm around the shaft.
        angle = np.clip((u - 0.051) * 25.5, 0, 2.756)
        hh = np.where(h > 0, h * 0.92, h * 0.616)
        x = 0.051 + np.sin(angle) * (0.046 + hh)
        y = -0.059 + (0.046 + hh) * np.cos(angle)
        x = np.where(angle == 0, u, x)
        y = np.where(angle == 0, hh - 0.013 * np.clip(u / 0.051, 0, 1), y)
        if not hold:
            x = u * 0.878 + 0.007 * (z / 0.07) * progress
            y = h + 0.001 - 0.003 * progress
        sections.append(np.column_stack([s * (0.464 + x), 0.431 + y, z]))
    return clearance(_loft(sections, reverse=s < 0), s)


def thumb(s, hold):
    curve = _curve(
        [
            [0.003, 0.004, 0.015, 0.025],
            [0.018, 0.002, 0.043, 0.033],
            [0.034, -0.002, 0.066, 0.034],
            [0.052, 0.001, 0.084, 0.031],
            [0.068, 0.002, 0.095, 0.026],
            [0.079, 0.003, 0.101, 0.016],
            [0.083, 0.003, 0.103, 0.002],
        ]
        if not hold
        else [
            [0.01, 0.003, 0.026, 0.022],
            [0.004, -0.02, 0.042, 0.028],
            [0.005, -0.051, 0.041, 0.026],
            [0.012, -0.078, 0.039, 0.024],
            [0.021, -0.089, 0.037, 0.019],
            [0.029, -0.094, 0.036, 0.011],
            [0.032, -0.096, 0.036, 0.002],
        ],
        9,
    )
    p, f = tube(curve[:, :3], curve[:, 3], 32)
    p[:, 0] = s * (p[:, 0] + 0.464)
    p[:, 1] += 0.431
    return clearance((p, f if s > 0 else f[:, ::-1]), s)


def build(add, *, rounded=False):
    for side, s in [('left', 1), ('right', -1)]:
        for name, fn in [('Mittens', joined), ('Thumb', thumb)]:
            p, f = fn(s, False)
            g, f2 = fn(s, True)
            assert np.array_equal(f, f2)
            if rounded:
                # Tuck the opposable thumb into a short, plump mitten at rest.
                # Shape the open endpoint before interpolating around the handle.
                x, y, z = p.T
                x[:] = 0.464 * s + (x - 0.464 * s) * 0.92
                if name == 'Thumb':
                    z *= 0.52
                    y[:] = 0.431 + (y - 0.431) * 0.78
                else:
                    y[:] = 0.44 + (y - 0.431) * 1.39
                    z *= 0.94
                p, f = clearance((p, f), s)
            bends = {side + 'Grip': g}
            # Move the thumb pad around the handle, following the shortest arc in wrist space.
            axis = np.array([0.515 * s, 0.372])

            def polar(v, axis=axis, s=s):
                delta = (v[:, :2] - axis) * [s, 1]
                return np.linalg.norm(delta, axis=1), np.arctan2(delta[:, 1], delta[:, 0])

            r0, a = polar(p)
            r1, b = polar(g)
            delta = (b - a + np.pi) % (2 * np.pi) - np.pi
            if name == 'Thumb':
                delta = np.where(delta < -0.5, delta + np.pi * 2, delta)
            for step in range(1, 4):
                t = step / 4
                v = (1 - t) * p + t * g
                r = np.maximum((1 - t) * r0 + t * r1, 0.0206 / np.cos(delta / 8))
                phase = a + t * delta
                v[:, :2] = axis + np.stack([s * r * np.cos(phase), r * np.sin(phase)], 1)
                bends[side + 'Grip' + str(step * 25)] = v
            add(side + name, '#ff7913', p, f, side + 'Hand', rough=0.81, morphs=bends)
