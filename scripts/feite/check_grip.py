"""Check the clearance of every grip transition around an 18.5 mm radius prop."""

from itertools import pairwise

import numpy as np
from make import paws

RADIUS = 0.0185


def edge_distance(a, b):
    delta = b - a
    t = np.clip(-np.sum(a * delta, axis=1) / np.maximum(1e-15, np.sum(delta * delta, axis=1)), 0, 1)
    return np.linalg.norm(a + t[:, None] * delta, axis=1).min()


def cross(a, b):
    return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]


def clearance(vertices, faces, axis):
    # The handle is parallel to Z. Check the projected triangles, including
    # their interiors, rather than just the distance to individual vertices.
    a, b, c = (vertices[:, :2] - axis)[faces].transpose((1, 0, 2))
    signs = np.sign(np.stack([cross(a, b), cross(b, c), cross(c, a)]))
    if np.any(np.abs(signs.sum(axis=0)) == 3):
        return 0.0
    return min(edge_distance(a, b), edge_distance(b, c), edge_distance(a, c))


def check(rounded):
    results = {}

    def verify(name, color, points, faces, skin, *, morphs, **kwargs):
        side = skin.removesuffix('Hand')
        key = side + 'Grip'
        axis = [(0.515 if side == 'left' else -0.515), 0.372]
        stages = [points, *[morphs[key + str(i)] for i in [25, 50, 75]], morphs[key]]
        minima = []
        for start, end in pairwise(stages):
            minima.append(
                min(clearance((1 - t) * start + t * end, faces, axis) for t in np.linspace(0, 1, 16))
            )
        print(name, 'min mm per transition', np.round(np.array(minima) * 1000, 3))
        results[name] = np.all(np.array(minima) >= RADIUS)

    paws.build(verify, rounded=rounded)
    expected = {s + part for s in ('left', 'right') for part in ('Mittens', 'Thumb')}
    if set(results) != expected or not all(results.values()):
        raise RuntimeError(
            f'Expected both hands to clear a {RADIUS * 1000} mm radius handle, got {results}'
        )


if __name__ == '__main__':
    for style in ('navy', 'white'):
        print(style)
        check(rounded=style == 'white')
