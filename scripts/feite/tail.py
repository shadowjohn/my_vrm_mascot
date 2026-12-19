"""Feite's brush, modelled in bind space (Y up, front +Z)."""

import numpy as np
from geometry import _curve, _loft


def _skin(vertices):
    # All locks share the same falloff so their roots stay attached when wagging.
    def fade(a, b):
        u = np.clip((-vertices[:, 0] - a) / (b - a), 0.0, 1.0)
        return u * u * (3 - 2 * u)

    mid, tip = fade(0.158, 0.384), fade(0.390, 0.605)
    return {'tail': 1.0 - mid, 'tailMid': mid - tip, 'tailTip': tip}


def _brush(add, name, color, rows, n=40):
    points, faces = _loft(_curve(rows, 5).reshape(-1, n, 3), reverse=True)
    add(name, color, points, faces, _skin(points), rough=0.86)


def build(add):
    # Distance, top contour, belly contour, depth centre, thickness and slope.
    profile = _curve(
        [
            [0.000, 0.273, 0.193, -0.125, 0.040, 0.000],
            [0.085, 0.259, 0.129, -0.176, 0.057, -0.010],
            [0.178, 0.268, 0.078, -0.196, 0.082, -0.008],
            [0.273, 0.311, 0.055, -0.204, 0.114, 0.002],
            [0.365, 0.372, 0.061, -0.208, 0.132, 0.012],
            [0.456, 0.420, 0.105, -0.211, 0.124, 0.019],
            [0.531, 0.449, 0.184, -0.215, 0.101, 0.024],
            [0.595, 0.462, 0.286, -0.214, 0.072, 0.023],
            [0.661, 0.462, 0.386, -0.211, 0.036, 0.012],
            [0.713, 0.453, 0.451, -0.210, 0.001, 0.000],
        ],
        18,
    )
    n = 80
    a = np.arange(n) * 2 * np.pi / n
    u, v = np.cos(a), np.sin(a)
    # Let the white marking reach farther over the back of the brush.
    phase = a * 10 + 0.84 * np.sin(3 * a + 0.5)
    fringe = 0.566 - 0.034 * u + 0.013 * np.cos(phase) - 0.004 * np.cos(2 * phase)

    def section(d):
        top, low, z, rz, lean = [np.interp(d, profile[:, 0], col) for col in profile.T[1:]]
        wave = 1.0 + 0.009 * np.cos(8 * a + d * 4.0) + 0.004 * np.sin(14 * a)
        return np.column_stack((-d + u * lean, (top + low + (top - low) * u * wave) / 2, z + v * rz * wave))

    # Identical loops of vertices and weights on both sides of the colour join.
    # Keep the join open internally to avoid an inward-facing cap at the fringe.
    base = np.linspace(0.0, 0.44, 38)[:, None] + np.zeros(n)
    cap = np.linspace(0.663, 0.713, 10)[:, None] + np.zeros(n)
    orange = np.vstack((base[:-1], np.linspace(base[-1], fringe, 16)))
    white = np.vstack((np.linspace(fringe, cap[0], 15), cap[1:]))
    for name, color, distances, end in (
        ('FoxBrush', '#ff7715', orange, -1),
        ('FoxBrushSnow', '#fffbf3', white, -2),
    ):
        p, f = _loft([section(d) for d in distances], reverse=True)
        seam = len(p) + end
        f = f[np.all(f != seam, axis=1)]
        f[f > seam] -= 1
        p = np.delete(p, seam, axis=0)
        add(name, color, p, f, _skin(p), rough=0.86)

    # Two swept locks break up the outline without hiding the white tip.
    for name, color, keys in (
        (
            'FoxBrushCrest',
            '#ff8119',
            [
                (-0.335, 0.303, -0.202, 0.041, 0.062),
                (-0.417, 0.376, -0.205, 0.044, 0.069),
                (-0.492, 0.435, -0.212, 0.027, 0.050),
                (-0.553, 0.460, -0.214, 0.013, 0.024),
                (-0.604, 0.472, -0.217, 0.001, 0.001),
            ],
        ),
        (
            'FoxBrushFlick',
            '#fff9ed',
            [
                (-0.543, 0.305, -0.182, 0.030, 0.028),
                (-0.583, 0.318, -0.176, 0.032, 0.037),
                (-0.624, 0.337, -0.181, 0.019, 0.027),
                (-0.657, 0.370, -0.193, 0.001, 0.001),
            ],
        ),
    ):
        theta = np.arange(40) * (2 * np.pi / 40)
        rows = [
            np.column_stack((np.full(40, x), y + ry * np.cos(theta), z + rz * np.sin(theta))).ravel()
            for x, y, z, ry, rz in keys
        ]
        _brush(add, name, color, rows)
