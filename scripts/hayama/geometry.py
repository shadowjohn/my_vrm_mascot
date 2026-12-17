"""Small mesh constructors. Y up, forward +Z, actor's left +X."""
import numpy as np


def _loft(layers, reverse=False):
    vertices = np.asarray(layers, dtype=float)
    levels, n, _ = vertices.shape
    grid = np.arange(levels*n).reshape(levels, n)
    a, b = grid[:-1].ravel(), np.roll(grid[:-1], -1, axis=1).ravel()
    c, d = a+n, b+n
    # Use one shared edge loop per section for smooth skinning over joints.
    lower, upper = grid[0], grid[-1]
    faces = np.concatenate((
        np.column_stack((a, b, c)), np.column_stack((b, d, c)),
        np.column_stack((np.full(n, levels*n), np.roll(lower, -1), lower)),
        np.column_stack((np.full(n, levels*n+1), upper, np.roll(upper, -1))),
    ))
    ends = vertices[[0, -1]].mean(axis=1)
    return np.vstack((vertices.reshape(-1, 3), ends)), faces[:, ::-1] if reverse else faces


def rings(rows, n=24, power=1.0, axis="y"):
    """Sections are (x, y, z, radius across, radius deep), in ascending axis order."""
    rows = np.asarray(rows, dtype=float)
    angle = np.arange(n) * (2*np.pi/n)
    unit = np.column_stack((np.cos(angle), np.sin(angle)))
    unit[np.abs(unit) < 1e-12] = 0
    unit = np.sign(unit) * np.abs(unit)**power
    layers = np.repeat(rows[:, None, :3], n, axis=1)
    layers[:, :, [0 if axis == "y" else 1, 2]] += rows[:, None, 3:] * unit
    return _loft(layers, reverse=axis == "y")


def ellipsoid(center, radii, n=20, steps=12):
    x, y, z = center
    a, b, c = radii
    angles = np.linspace(-np.pi/2, np.pi/2, steps+1)[1:-1]
    points, faces = rings([(x, y+b*np.sin(t), z, a*np.cos(t), c*np.cos(t)) for t in angles], n)
    points[-2:, 1] = [y-b, y+b]
    return points, faces


def tube(points, radius, n=8):
    """Transport the previous cross section along a path to avoid twisting seams."""
    path = np.asarray(points, dtype=float)
    radii = np.broadcast_to(radius, (len(path),))
    tangents = np.gradient(path, axis=0)
    tangents /= np.linalg.norm(tangents, axis=1)[:, None]
    normal = np.eye(3)[np.argmin(np.abs(tangents[0]))]
    angles = (np.arange(n) * (2*np.pi/n))[:, None]
    sections = []
    for p, t, r in zip(path, tangents, radii):
        normal = normal - t*np.dot(t, normal)
        norm = np.linalg.norm(normal)
        if norm < 1e-8:
            normal = np.cross(t, np.eye(3)[np.argmin(np.abs(t))])
            norm = np.linalg.norm(normal)
        normal /= norm
        sections.append(p + r*(np.cos(angles)*normal + np.sin(angles)*np.cross(t, normal)))
    return _loft(sections)


def box(center, size):
    # Split corners so the normals stay flat across each panel.
    corners = np.array([[-1,-1,-1], [1,-1,-1], [1,1,-1], [-1,1,-1],
                        [-1,-1,1], [1,-1,1], [1,1,1], [-1,1,1]])
    quads = [[3,2,1,0], [4,5,6,7], [0,1,5,4], [2,3,7,6], [1,2,6,5], [3,0,4,7]]
    vertices = center + corners[np.ravel(quads)] * (np.array(size)/2)
    faces = np.vstack([np.array([[0,1,2], [0,2,3]])+i*4 for i in range(6)])
    return vertices, faces


def _curve(rows, steps=6):
    """以控制點插出連續的中心線和截面半徑。"""
    p = np.asarray(rows, float)
    d = np.gradient(p, axis=0)
    t = np.linspace(0,1,steps,endpoint=False)[:,None]
    sections = [(1-t)**2*((1+2*t)*a+t*u) + t**2*((3-2*t)*b-(1-t)*v)
                for a,b,u,v in zip(p,p[1:],d,d[1:])]
    return np.vstack(sections+[p[-1]])


def _frame(path, reference):
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    across = np.cross(reference, tangent)
    across /= np.linalg.norm(across, axis=1, keepdims=True)
    return across, np.cross(tangent, across)
