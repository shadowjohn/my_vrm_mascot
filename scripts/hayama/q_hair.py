"""Secondary hair for the two Q comic rigs, in their original 1000-unit sculpt space."""
import numpy as np

from body import _blend
from q_face import spring_scale


# The shoulder carries the plait below the ear. Use torso scale here, even
# though the roots of the three interwoven strands are bound to the scalp.
TIE = (144, 482, 175)
CHAINS = {
    'abao': [
        ('head', [('HairBangs', (-9, 955, 174), 2.4, .08)], (-92, 839, 166)),
        ('head', [('HairSweep', (-124, 899, 147), 2., .19)], (-184, 722, 49)),
        ('head', [('HairCurl', (-200, 866, 87), 1.25, .18)], (-241, 755, 43)),
        ('head', [('HairFlick', (166, 922, 80), 1.4, .10)], (246, 874, 48)),
        ('chest', [('HairBraid', (157, 581, 169), 1.05, .22),
                   ('HairTassel', TIE, 1.4, .26)], (163, 407, 180)),
    ],
    'mswei': [
        ('head', [('HairBangs', (-22, 948, 183), 2.2, .09)], (-99, 843, 157)),
        ('head', [('HairSweep', (-135, 909, 149), 2.5, .10)], (-206, 788, 93)),
        ('head', [('HairBobRight', (-224, 825, 30), 1.4, .21)], (-209, 618, 18)),
        ('head', [('HairBobLeft', (224, 825, 30), 1.5, .205)], (209, 618, 18)),
        ('head', [('HairNape', (0, 815, -211), 1.9, .18)], (0, 604, -154)),
    ],
}


def springs(actor):
    result = []
    for root, chain, end in CHAINS[actor]:
        if root == 'head':
            chain = [(bone, spring_scale(actor, p), k, drag) for bone, p, k, drag in chain]
            end = spring_scale(actor, end)
        result.append((root, chain, end))
    return result


def protect(extension, actor, joints, fit):
    # Both offsets are relative to the actual bone bind, not the model origin.
    # Centre the chest guard under the strands, on the front of the jacket.
    head = fit((0, .807, -.010)) - fit((0, .66, 0))
    chest = [.106, -.018, .048] if actor == 'abao' else [0., .021, 0.]
    extension['colliders'] = [
        {'node': joints[bone], 'shape': {'sphere': {'offset': list(offset), 'radius': radius}}}
        for bone, offset, radius in [('head', head, .168 if actor == 'abao' else .165),
                                     ('chest', chest, .09)]
    ]
    extension['colliderGroups'] = [{'name': 'Head and chest', 'colliders': [0, 1]}]
    for spring in extension['springs']:
        spring['colliderGroups'] = [0]
        radius = .012 if spring['name'] == 'HairBraid' else .008
        for joint in spring['joints'][:-1]:
            joint['hitRadius'] = radius


def strand(bone, t):
    # Hold the buried first third. Ease through 30% and 70% into a free tip.
    if bone is None:
        return {'head': 1.}
    return _blend('head', bone, t, .32, 1.)


def silver_weights(pieces, bones):
    # The two end caps are appended after the 24-vertex cross sections.
    result = []
    for (points, _), bone in zip(pieces, bones, strict=True):
        rings, remainder = divmod(len(points)-2, 24)
        if remainder:
            raise ValueError('Unexpected silver lock topology')
        for t in np.linspace(0, 1, rings):
            result.extend([strand(bone, t)]*24)
        result.extend((strand(bone, 0.), strand(bone, 1.)))
    return result


def bob_shell(layers):
    # Blend the outer curl into the nape along the rear diagonals.
    skin = []
    for layer in layers:
        row = []
        for x, y, z in layer[:len(layer)//2]:
            side = 'HairBobLeft' if x > 0 else 'HairBobRight'
            back = _blend(side, 'HairNape', -z-abs(x)*.79, -8, 108)
            weights = _blend('head', side, 871-y, 0, 264)
            w = weights.pop(side, 0.)
            if w:
                weights.update({name: a*w for name, a in back.items()})
            row.append(weights)
        skin.extend(row)
        # The hidden lining sits under the scalp. Pin it close to the skull,
        # retaining the same angular blend as the outer sweep.
        for group in reversed(row):
            inside = {name: w*.26 for name, w in group.items() if name != 'head'}
            skin.append(dict(inside, head=1.-sum(inside.values())))
    return skin
