"""VRM 1.0 hands, palm down in bind pose. Joint positions and skin share a path."""
import numpy as np

from geometry import rings, tube


# Name, knuckle x, offset across the palm, length, half-width.
FINGERS = (
    ('Index',  .554,  .035,  .056, .0118),
    ('Middle', .556,  .0115, .060, .0120),
    ('Ring',   .554, -.012,  .056, .0115),
    ('Little', .550, -.034,  .046, .0102),
)


def _digits(side, sign):
    for name, x, z, length, radius in FINGERS:
        path = np.array([(sign*(x+length*t), .548, z) for t in (0, .44, .74, 1)])
        yield [side+name+k for k in ('Proximal', 'Intermediate', 'Distal')], path, radius
    thumb = np.array([(sign*x, y, z) for x, y, z in (
        (.515, .548, .023), (.535, .541, .048), (.552, .537, .061), (.573, .535, .067))])
    yield [side+'Thumb'+k for k in ('Metacarpal', 'Proximal', 'Distal')], thumb, .015


def finger_bones(side, sign):
    for names, path, _ in _digits(side, sign):
        for name, parent, pivot in zip(names, [side+'Hand', *names], path):
            yield name, parent, pivot


def _inlay(put, color, surface, row, col, bind, rise=.00042):
    """Follow the actual two triangles in each skin cell, including the thumb."""
    row, col = np.broadcast_arrays(row, col)
    i, j = np.floor(row).astype(int), np.floor(col).astype(int)
    u, v = (row-i)[..., None], (col-j)[..., None]
    j %= surface.shape[1]
    k = (j+1) % surface.shape[1]
    a, b = surface[i, j], surface[i, k]
    c, d = surface[i+1, j], surface[i+1, k]
    p = np.where(u+v <= 1, a+(c-a)*u+(b-a)*v, d+(b-d)*(1-u)+(c-d)*(1-v))
    axes = surface.mean(axis=1)
    normal = p - (axes[i]*(1-u) + axes[i+1]*u)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)

    # Turn the edges into the skin so a grazing view never sees a floating decal.
    grid = np.arange(row.size).reshape(row.shape)
    m, n = row.shape
    a = grid[:-1, :-1].ravel()
    top = np.vstack((np.stack((a, a+1, a+n), axis=1),
                     np.stack((a+1, a+n+1, a+n), axis=1)))
    edge = np.r_[grid[0, :-1], grid[:-1, -1], grid[-1, :0:-1], grid[:0:-1, 0]]
    end = np.roll(edge, -1)
    faces = np.vstack((top, top[:, ::-1]+m*n,
                       np.stack((end, edge, edge+m*n), axis=1),
                       np.stack((edge+m*n, end+m*n, end), axis=1)))
    vertices = np.vstack((p+rise*normal, p-.0012*normal)).reshape(-1, 3)
    put(color, (vertices, faces), bind)


def add_forearm(put, sign, bind, rows):
    """Sculpt the heel and thumb pad on the continuous wrist-to-palm surface."""
    rows = np.asarray(rows)
    # Retain the original arm sections. Subdivide only the palm.
    x = rows[:, 0]
    detail = np.linspace(.495, .56, 27)
    xs = np.unique(np.r_[x, detail])
    xs = xs[np.r_[True, np.diff(xs) > .00025]]
    cy, ry, rz = (np.interp(xs, x, values) for values in rows[:, 1:].T)
    n = 36
    skin, faces = rings(np.stack((sign*xs, cy, xs*0, ry, rz), axis=1),
                        n=n, power=.9, axis='x')
    surface = skin[:-2].reshape(-1, n, 3)
    x, y, z = surface.transpose(2, 0, 1)
    palm = np.clip((cy[:, None]-y)/ry[:, None], 0, 1)
    def mound(cx, cz, length, width):
        return np.exp(-((sign*x-cx)/length)**2-((z-cz)/width)**2)

    y -= palm*(.0068*mound(.52, .022, .016, .015) + .0038*mound(.52, -.023, .019, .015)
               - .0028*mound(.531, -.003, .016, .019))
    for _, base, center, _, radius in FINGERS:
        bulge = mound(base-.008, center, .010, radius*.79)
        y += (.0019-.0042*palm)*bulge
    put('Skin', (skin, faces), bind)

    # Palm-down bind pose. Across the heel the ring runs from +Z to -Z.
    def mark(color, x, z, rise=.00042):
        row = np.interp(x, xs, np.arange(len(xs)))
        offset = z/np.interp(x, xs, rz)
        col = n/2 - n/(2*np.pi)*np.arcsin(np.sign(offset)*np.abs(offset)**(1/.9))
        _inlay(put, color, surface, row, col, bind, rise)

    t = np.linspace(-1, 1, 15)[:, None]
    cross = np.linspace(-1, 1, 7)[None, :]
    # Short, asymmetric cel shadows follow the slopes of the two heel mounds.
    taper = np.sqrt(1.015-t*t)
    mark('PalmPad', .519+.014*t, .017+.008*t+.006*t*t+.005*cross*taper, .00048)
    mark('PalmPad', .519+.013*t, -.031-.006*t+.004*t*t+.004*cross*taper, .00048)
    stroke = np.array([[-1, 1]]) * (.001-.00078*t*t)
    mark('PalmCrease', .518+.0135*t, .004+.004*t+.011*t*t+stroke)
    mark('PalmCrease', .538+.003*t+.003*t*t+stroke, -.010+.024*t)
    mark('PalmCrease', .53-.003*t+.001*t*t+.72*stroke, -.018+.012*t)


def add_fingers(put, sign):
    side = 'left' if sign > 0 else 'right'
    for names, path, radius in _digits(side, sign):
        _digit(put, [side+'Hand', *names], path, radius)


def _digit(put, chain, path, radius):
    # Keep loops on both sides of each hinge. The root overlaps the palm
    # and the final three sections round off the fingertip.
    centers, radii = [], []
    for i, profile in enumerate((
        [(-.36, 1.17), (0, 1.14), (.37, 1.06), (.68, 1.), (.88, 1.02)],
        [(0, 1.03), (.26, .97), (.55, .93), (.8, .95)],
        [(0, .96), (.32, .92), (.55, .85), (.77, .69), (.94, .40), (1, .17)],
    )):
        for t, size in profile:
            centers.append(path[i] + t*(path[i+1]-path[i]))
            radii.append(radius*size)
    # Project onto the length of this digit, including the angled thumb.
    axis = path[-1]-path[0]
    axis /= np.linalg.norm(axis)
    stops = path @ axis
    widths = .44*np.minimum(np.diff(stops), np.diff(stops)[[0, 0, 1]])

    def bind(x, y, z):
        distance = np.dot((x, y, z), axis)
        for i, width in enumerate(widths):
            t = .5 + (distance-stops[i])/(2*width)
            if t <= 0:
                return {chain[i]: 1.}
            if t < 1:
                t = t*t*(3-2*t)
                return {chain[i]: 1-t, chain[i+1]: t}
        return {chain[-1]: 1.}

    n = 20
    thumb = 'Thumb' in chain[1]
    skin, faces = tube(centers, radii, n=n)
    surface = skin[:-2].reshape(-1, n, 3)
    # Flatten the nails slightly, and leave a rounded fingertip on the palm side.
    if not thumb:
        y = surface[9:, :, 1]
        y[:] -= np.maximum(0, y-.554)*.24
        y[1:5] -= np.maximum(0, .545-y[1:5])*.09
    put('Skin', (skin, faces), bind)

    # The thumb nail faces sideways when the other four face up.
    radial = surface-np.asarray(centers)[:, None, :]
    def mark(color, row, angle, direction, rise=.00042):
        phase = np.unwrap(np.arctan2(radial[:, n//4] @ direction, radial[:, 0] @ direction))
        col = (np.interp(row, np.arange(len(phase)), phase)+angle)*n/(2*np.pi)
        _inlay(put, color, surface, row, col, bind, rise)

    nail = (0, .42, 1) if thumb else (0, 1, 0)
    palm = (0, -1, -.35) if thumb else (0, -1, 0)
    t = np.linspace(-1, 1, 13)[:, None]
    cross = np.linspace(-1, 1, 7)[None, :]
    rounded = np.sqrt(1.015-t**4)
    mark('Nail', 11.26+1.48*t, .62*cross*rounded, nail)
    width = np.array([[-1, 1]])*(.15-.125*t*t)
    mark('PalmCrease', 5+.17*t*t+width, t*.62, palm)
    mark('PalmCrease', 9+.25*t*t+.85*width, t*.50, palm)
    mark('PalmCrease', 5.12-.16*t*t+width*.78, t*.45, nail)
