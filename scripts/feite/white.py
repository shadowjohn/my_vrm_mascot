"""Official FIT four-view proportions. Coordinates in metres, +X is the fox's left."""

import numpy as np
import paws
import white_face
import white_suit
from face import blend, smooth
from geometry import _curve, _loft


def skeleton():
    yield 'hips', None, (0, 0.265, 0)
    yield 'spine', 'hips', (0, 0.381, 0)
    yield 'chest', 'spine', (0, 0.497, 0)
    yield 'neck', 'chest', (0, 0.591, 0)
    yield 'head', 'neck', (0, 0.680, 0)
    for side, s in [('left', 1), ('right', -1)]:
        yield side + 'Shoulder', 'chest', (0.104 * s, 0.55, 0)
        yield side + 'UpperArm', side + 'Shoulder', (0.159 * s, 0.55, 0)
        yield side + 'LowerArm', side + 'UpperArm', (0.267 * s, 0.55, 0)
        yield side + 'Hand', side + 'LowerArm', (0.363 * s, 0.55, 0)
        yield side + 'UpperLeg', 'hips', (0.094 * s, 0.228, 0)
        yield side + 'LowerLeg', side + 'UpperLeg', (0.126 * s, 0.149, 0.006)
        yield side + 'Foot', side + 'LowerLeg', (0.146 * s, 0.063, 0)
    yield 'tail', 'hips', (0, 0.24, -0.128)
    yield 'tailMid', 'tail', (0.235, 0.21, -0.305)
    yield 'tailTip', 'tailMid', (0.412, 0.236, -0.44)
    yield 'tailEnd', 'tailTip', (0.59, 0.144, -0.54)


def brush(add):
    # A diagonal sweep gives the tail the same low silhouette from the side and front.
    profile = _curve([
        # x      top    belly  depth  radius
        [0.000, 0.280, 0.237, 0.106, 0.027],
        [0.092, 0.313, 0.218, 0.201, 0.055],
        [0.197, 0.323, 0.128, 0.286, 0.096],
        [0.298, 0.330, 0.091, 0.360, 0.122],
        [0.373, 0.332, 0.087, 0.414, 0.121],
        [0.441, 0.316, 0.103, 0.459, 0.093],
        [0.504, 0.277, 0.136, 0.501, 0.062],
        [0.555, 0.217, 0.153, 0.532, 0.030],
        [0.590, 0.145, 0.143, 0.554, 0.001],
    ], 12)
    a = np.arange(120) * (2 * np.pi / 120)
    # Follow the scallops with two guide rings on a single surface. Both colours
    # share normals and bone weights, so the tip stays closed while wagging.
    phase = 10 * a + 1.12 * np.sin(2 * a)
    fringe = 0.422 + 0.015 * np.cos(phase) + 0.004 * np.cos(2 * phase)
    d = np.vstack([np.linspace(np.zeros_like(a), fringe - 0.001, 52),
                   np.linspace(fringe + 0.001, np.full_like(a, 0.59), 26)])
    top, bottom, depth, radius = [np.interp(d, profile[:, 0], c) for c in profile.T[1:]]
    y = (top + bottom + (top - bottom) * np.cos(a)) / 2
    offset = radius * np.sin(a)
    p, f = _loft(np.stack([d + 0.56 * offset, y, -depth + 0.83 * offset], 2))
    along = np.r_[d.ravel(), 0, 0.59]
    white = np.r_[(d > fringe).ravel(), False, True]
    orange = blend('#ef5509', '#ff8720', smooth(0.07, 0.34, p[:, 1]))
    mid, tip = smooth(0.078, 0.323, along), smooth(0.325, 0.522, along)
    skin = {'tail': 1 - mid, 'tailMid': mid - tip, 'tailTip': tip}
    add('FoxBrush', '#ffffff', p, f, skin, rough=0.85, vc=blend(orange, '#fffcf6', white.astype(float)))


def build(add):
    # Translate the whole grip path into the shorter wrist's bind space. The axes
    # and distances from the grip sockets remain identical across both outfits.
    def hand(name, color, p, f, skin, rough, morphs):
        s = 1 if skin == 'leftHand' else -1
        delta = np.array([-s * 0.101, 0.119, 0])
        add(name, color, p + delta, f, skin, rough=rough,
            morphs={key: target + delta for key, target in morphs.items()})

    white_suit.build(add)
    paws.build(hand, rounded=True)
    brush(add)
    white_face.build(add)
