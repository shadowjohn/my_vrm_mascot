"""Keep small accessories in their own proportions when lengthening the trunk."""
import numpy as np

from body import _COAT, _trunk


def _whole(mask, faces):
    # Workwear batches share materials with the sleeves and back. Keep only
    # connected pieces wholly inside the pocket region, as in damin._outfit.
    while mask.any():
        inside = mask[faces]
        crossing = inside.any(axis=1) & ~inside.all(axis=1)
        if not crossing.any():
            break
        mask[faces[crossing]] = False
    return mask


def _bind_to_coat(shape, rings, selected, p, skin):
    # Sample the coat's actual rings in fitted space. The pockets and belt
    # have moved vertically, and _trunk alone does not match between rings.
    levels = shape._torso(0, rings, 0)[:,1]
    rows = [_trunk(0, y, 0) for y in rings]
    weights = {bone: np.interp(p[selected,1], levels, [row.get(bone,0) for row in rows])
               for bone in ('hips','spine','chest')}
    for n, i in enumerate(np.flatnonzero(selected)):
        skin[i] = {bone: float(w[n]) for bone, w in weights.items() if w[n] > 0}


def fit_props(shape, name, points, p, faces, skin=None):
    x, y, z = points.T
    actor = shape.actor

    if actor in ('hayama','xiaohei','abao') and name.endswith(
            ('Canvas','Denim','Fold','Stitch','Ink','Snap')):
        # Cargo pockets share the fabric batch with the pant legs. Keep their
        # upper seam stationary, shortening the patch and flap together.
        side = _whole((abs(x)>.18)&(y>.18)&(y<.28), faces)
        if side.any():
            h = .266 + (y[side]-.266)*.63
            p[side] = shape._torso(x[side]+np.sign(x[side])*(h-y[side])*.16, h, z[side])

    if actor == 'xiaohei':
        # The zip, pull and stud share the pouch frame even though they are
        # batched with the strap stitching, adjuster and trouser studs.
        if name in ('WorkwearOrange', 'WorkwearBagSide', 'WorkwearSeam',
                    'WorkwearBuckle', 'WorkwearSnap'):
            bag = np.ones(len(p), bool) if name in ('WorkwearOrange','WorkwearBagSide') else z > .21
            anchor = (-.081,.402,.188)
            p[bag] = shape._torso(*anchor) + (points[bag]-anchor)*.59
            if name == 'WorkwearBuckle':
                # Turn the rectangular adjuster to the steeper strap angle.
                center = (.06044,.5168,.166)
                u, v, w = (points[~bag]-center).T
                p[~bag] = shape._torso(*center) + np.stack(
                    (.66*u-.29*v, .29*u+.66*v, .57*w-.075*v+.003), axis=-1)
        return

    if actor == 'abao':
        if name in ('ToolPouch','PouchFlap','PouchClasp','PouchRivet','FlapPiping'):
            p[:] = shape._torso(-.184,.345,.134) + (points-[-.184,.335,.134])*.49
        elif name in ('UtilityBelt','BeltBuckle','BuckleInset','leftBeltLoop','rightBeltLoop'):
            # Keep the top edge tucked under the cropped jacket; sleeker belt matches 2D sheet.
            p[:,1] = shape._torso(0,.37,0)[1] + (y-.37)*.62
            if name in ('BeltBuckle','BuckleInset'):
                p[:,0] = x*.58

    if actor == 'mswei':
        if name == 'Buckle':
            p[:,0] = x*.55
            p[:,1] = shape._torso(0,.3815,0)[1] + (y-.3815)*.87
        if name in ('Waistband','Buckle') and skin is not None:
            from mswei import _BLAZER
            _bind_to_coat(shape, _BLAZER[0], np.ones(len(p),bool), p, skin)
        if name == 'Buttons':
            front = abs(x)<.15
            p[front,1] = shape._torso(0,.390,0)[1] + (y[front]-.390)*.51
        return

    if actor not in ('hayama','abao','damin'):
        return
    if name.startswith('Wrench'):
        # The base stays hidden inside the flap. Its jaws remain circular.
        base = (.137,.504,.139)
        p[:] = shape._torso(*base) + (points-base)*.69
    if name in ('WorkwearCanvas','WorkwearFold','WorkwearStitch','WorkwearInk','WorkwearSnap'):
        pocket = _whole((abs(x)>.078)&(abs(x)<.178)&(y>.4)&(y<.51)&(z>.055), faces)
        # Re-evaluate width and depth at the raised hem. Keeping either at
        # waist level would bury the lower piping inside the fuller chest.
        h = .502 + (y[pocket]-.502)*.46
        p[pocket] = shape._torso(x[pocket], h, z[pocket])
        if actor == 'abao' and skin is not None and pocket.any():
            _bind_to_coat(shape, _COAT[0], pocket, p, skin)
    if name in ('WorkwearInk','WorkwearSnap'):
        hem = .356 + (.032*(.412-.356)/.073 if actor == 'abao' else 0)
        stud = (abs(x)>.04) & (abs(y-hem)<.011)
        p[stud,1] = shape._torso(0,hem,0)[1] + (y[stud]-hem)*.58
        buckle = (abs(x)<.04) & (abs(y-.365)<.024)
        p[buckle,1] = shape._torso(0,.365,0)[1] + (y[buckle]-.365)*.83
        p[buckle,0] = x[buckle]*.58
