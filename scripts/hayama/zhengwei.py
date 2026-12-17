"""Zhengwei's camera hangs from his left shoulder. +Z faces the subject."""
import numpy as np

from body import _front, _trunk
from geometry import _loft, box, ellipsoid, rings, tube
from zhengwei_body import build_body
from zhengwei_head import build_head


def _strap(add, anchor):
    # Route over the collar and around the far side of the coat, not the arm.
    x0, y0, z0 = anchor
    path = [_front((x0+.063)*(1-t) + .137*t, (y0+.015)*(1-t) + .582*t,
                   np.interp(t, [0, .32, .67, 1], [.047, .036, .020, .016]))
            for t in np.linspace(0, 1, 22)]
    path.extend([(.135,.601,.082), (.133,.615,.051), (.131,.619,0),
                 (.130,.613,-.051), (.126,.600,-.086)])
    # Keep the return loop under the moving arm, then rise to the near lug.
    waist = .431 + (y0-.412)*.28
    for t in np.linspace(0, 1, 29):
        x,y,z = _front(.124-.314*t,.584*(1-t)+waist*t,.012)
        path.append((x,y,-z))
    path.extend([(-.207,waist-.009,-.060), (-.216,waist-.014,-.025),
                 (-.217,waist-.016,.017), (-.21,waist-.013,.062),
                 (-.193,waist-.006,.100), (-.17,(waist+y0)*.5,.143),
                 (x0-.081,y0,z0-.006)])
    path = np.asarray(path)
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    normal = path - [0,.58,0]
    normal[:,1] = np.maximum(0, normal[:,1])*3
    normal[:,0] *= .43
    across = np.cross(normal, tangent)
    across /= np.linalg.norm(across, axis=1, keepdims=True)
    normal = np.cross(tangent, across)

    def strap(name, color, mesh):
        v, f = mesh
        add(name, color, v, f, [_trunk(*p) for p in v])

    border = [path+u*across+v*normal for u,v in
              [(-.015,-.004),(.015,-.004),(.015,.004),(-.015,.004)]]
    strap('CameraStrap', '#30272a', _loft(np.stack(border,axis=1)))
    edges = [tube(path+u*across+.004*normal,.00142) for u in (-.0115,.0115)]
    strap('CameraPiping', '#926b4d', (np.vstack([v for v,f in edges]),
                                    np.vstack((edges[0][1],edges[1][1]+len(edges[0][0])))))
    k = 11
    center = path[k]+.007*normal[k]
    buckle = [center+.018*u*across[k]+.012*w*tangent[k] for u,w in
              [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
    strap('CameraBuckle', '#ada693', tube(buckle,.0035))


def _camera(add, tall, anchor):
    # The silver top, leatherette grip and stepped lens all share one mount.
    def part(name, color, mesh):
        v, f = mesh
        add('Camera'+name, color, v+anchor, f, 'spine', rigid=(anchor,.54 if tall else 1.))

    def case(y0, y1, w, d):
        return rings([(0,y0,0,w-.005,d-.005), (0,y0+.004,0,w,d),
                      (0,y1-.004,0,w,d), (0,y1,0,w-.004,d-.004)], n=40, power=.26)

    def lens(z, end, radius):
        # Cylindrical sections along the optical axis, bevelled at both ends.
        v, f = rings([(0,t,0,r,r) for t,r in
                      [(z,radius-.001),(z+.001,radius),(end-.001,radius),(end,radius-.001)]], n=48)
        return v[:,[0,2,1]]*[1,-1,1]+[.012,-.008,0], f

    part('Body', '#24232a', case(-.055,.055,.094,.034))
    part('Top', '#c9c5b9', case(.024,.054,.094,.035))
    part('Base', '#777778', case(-.055,-.044,.091,.034))
    part('Grip', '#3b3230', rings([(-.072,y,.030,.023,d) for y,d in
                                 [(-.05,.006),(-.045,.019),(.019,.019),(.025,.01)]],power=.5))
    part('Shutter', '#bd4231', rings([(-.066,.054,0,.012,.012),(-.066,.061,0,.011,.011)]))
    part('Dial', '#403d3f', rings([(.053,.054,0,.017,.017),(.053,.063,0,.017,.017)]))
    part('Finder', '#1d2028', box((.057,.039,.035),(.044,.023,.005)))
    part('Window', '#769ca8', box((.057,.039,.038),(.030,.014,.002)))
    part('Mount', '#14151b', lens(.032,.044,.052))
    part('SilverRing', '#c8c9bf', lens(.043,.052,.049))
    part('Barrel', '#282830', lens(.051,.070,.044))
    part('Bezel', '#98999b', lens(.069,.074,.042))
    part('Lens', '#121e2c', lens(.073,.078,.038))
    part('Glass', '#264e63', lens(.077,.081,.029))
    part('Iris', '#152334', lens(.080,.084,.021))
    part('Glint', '#ace0e8', ellipsoid((.001,.005,.084),(.008,.007,.0016)))
    part('Spark', '#f4fbff', ellipsoid((.011,.011,.084),(.003,.003,.001)))


def build_character(add, tall=False):
    build_body(add, tall=tall)
    build_head(add)
    # The short rig folds its knees almost to the chest at peak stride.
    anchor = np.array([-.036,.454,.202] if tall else [0,.522,.200])
    _strap(add, anchor)
    _camera(add, tall, anchor)
