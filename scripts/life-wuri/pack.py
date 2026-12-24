"""Write Xiaohe as a self-contained VRM 1.0 from world-space rest geometry."""
from collections import defaultdict
import json
from pathlib import Path
import struct

import numpy as np


_PRESETS = set(("happy angry sad relaxed surprised aa ih ou ee oh blink blinkLeft "
                "blinkRight lookUp lookDown lookLeft lookRight neutral").split())


def _normals(v, triangles):
    # Area-weighted averages. Each part has its own vertices at hard seams.
    a, b, c = v[triangles.T]
    area = np.cross(b - a, c - a)
    normals = np.zeros_like(v)
    for column in triangles.T:
        np.add.at(normals, column, area)
    length = np.linalg.norm(normals, axis=1)
    valid = length > 1e-14
    normals[valid] /= length[valid, None]
    normals[~valid] = (0, 1, 0)
    return normals


def _skin(weights, n, ids):
    joints = np.zeros((n, 4), dtype='<u2')
    factors = np.zeros((n, 4), dtype='<f4')
    if isinstance(weights, str):
        joints[:, 0] = ids[weights]
        factors[:, 0] = 1
    else:
        if len(weights) != n:
            raise ValueError("Need one weight map per vertex")
        for i, row in enumerate(weights):
            if any(not np.isfinite(w) or w < 0 for w in row.values()):
                raise ValueError(f"Invalid influence at vertex {i}")
            # Stable order for equal weights. Leave unused joint slots at zero.
            active = sorted(((name, w) for name, w in row.items() if w > 0),
                            key=lambda pair: -pair[1])[:4]
            if not active:
                raise ValueError(f"Unbound vertex {i}")
            total = sum(w for _, w in active)
            for j, (name, weight) in enumerate(active):
                joints[i, j] = ids[name]
                factors[i, j] = weight / total
    return joints, factors


def _triangles(part):
    verts = np.asarray(part['verts'], dtype=np.float64)
    faces = np.asarray(part['faces'])
    if (verts.ndim != 2 or verts.shape[1] != 3 or not len(verts)
            or faces.ndim != 2 or faces.shape[1] != 3 or not len(faces)
            or not np.issubdtype(faces.dtype, np.integer)
            or faces.min() < 0 or faces.max() >= len(verts)):
        raise ValueError(f"Invalid geometry: {part['name']}")
    return verts, faces.astype(np.int64)


def _linear(part, n):
    if 'colors' in part:
        c = np.asarray(part['colors'], dtype=np.float64)
        if c.shape != (n, 3):
            raise ValueError(f"Need RGB per vertex: {part['name']}")
    else:
        rgb = bytes.fromhex(part['color'].removeprefix('#'))
        c = np.broadcast_to(np.array(list(rgb)) / 255., (n, 3))
    c = np.clip(c, 0., 1.)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def write(path, bones, parts, *, title=None):
    """Pack a +Y-up, +Z-facing humanoid in metres. Bone rotations are identity.

    bones[name] = (parent, absolute rest position). Each part has name, verts,
    faces, color, weights and optionally colors, roughness, metallic and morphs.
    Morph vectors are world-axis deltas in the rest pose.
    """
    data = bytearray()
    nodes, meshes, materials, views, accessors = [], [], [], [], []
    ids = {name: i for i, name in enumerate(bones)}
    bind = np.tile(np.eye(4), (len(ids), 1, 1))
    for name, (parent, coord) in bones.items():
        world = np.asarray(coord, dtype=np.float64)
        if world.shape != (3,) or not np.isfinite(world).all():
            raise ValueError(f"Invalid rest coordinate: {name}")
        bind[ids[name], 3, :3] = -world  # glTF stores matrices column-major.
        local = world if parent is None else world - bones[parent][1]
        nodes.append(dict(name=name, translation=local.tolist()))
    for name, (parent, _) in bones.items():
        if parent is not None:
            nodes[ids[parent]].setdefault('children', []).append(ids[name])
        elif name != 'hips':
            raise ValueError('Expected hips as the sole root bone')
        seen = {name}
        while parent is not None:
            if parent in seen:
                raise ValueError(f"Cyclic bone chain: {name}")
            seen.add(parent)
            parent = bones[parent][0]

    def accessor(array, kind, dtype='<f4', target=None, bounds=False):
        arr = np.asarray(array, dtype=dtype)
        if not np.isfinite(arr).all():
            raise ValueError(f"Non-finite {kind} data")
        data.extend(b'\0' * (-len(data) % 4))
        view = dict(buffer=0, byteOffset=len(data), byteLength=arr.nbytes)
        if target is not None:
            view['target'] = target
        acc = dict(bufferView=len(views), count=len(arr), type=kind,
                   componentType={'<f4': 5126, '<u2': 5123, '<u4': 5125}[dtype])
        if bounds:
            acc.update(min=arr.min(axis=0).tolist(), max=arr.max(axis=0).tolist())
        data.extend(arr.tobytes())
        views.append(view)
        accessors.append(acc)
        return len(accessors) - 1

    scene = [ids['hips']]
    skin = dict(name=title or 'Xiaohe', joints=list(ids.values()), skeleton=ids['hips'],
                inverseBindMatrices=accessor(bind, 'MAT4'))
    groups = defaultdict(list)
    for p in parts:
        rough, metal = float(p.get('roughness', .82)), float(p.get('metallic', 0))
        if not (0 <= rough <= 1 and 0 <= metal <= 1):
            raise ValueError(f"Invalid material: {p['name']}")
        groups[rough, metal, bool(p.get('morphs'))].append(p)
    if not groups:
        raise ValueError("Empty avatar")
    bindings = defaultdict(list)
    material_ids = {}
    for (rough, metal, animated), group in groups.items():
        label = ('Face' if animated else 'Costume') + f'_{len(meshes):02d}'
        if (rough, metal) not in material_ids:
            material_ids[rough, metal] = len(materials)
            materials.append(dict(name='Mat_' + label, doubleSided=True,
                                  pbrMetallicRoughness=dict(roughnessFactor=rough, metallicFactor=metal)))
        attrs, tris = defaultdict(list), []
        targets = sorted({k for p in group for k in p.get('morphs', {})})
        deltas, normal_deltas = defaultdict(list), defaultdict(list)
        start = 0
        for p in group:
            v, f = _triangles(p)
            n = _normals(v, f)
            j, w = _skin(p['weights'], len(v), ids)
            attrs['POSITION'].append(v)
            attrs['NORMAL'].append(n)
            attrs['COLOR_0'].append(_linear(p, len(v)))
            attrs['JOINTS_0'].append(j)
            attrs['WEIGHTS_0'].append(w)
            tris.append(f + start)
            start += len(v)
            for key in targets:
                delta = np.asarray(p['morphs'].get(key, np.zeros_like(v)), dtype=np.float64)
                if delta.shape != v.shape:
                    raise ValueError(f"Invalid morph {key}: {p['name']}")
                deltas[key].append(delta)
                normal_deltas[key].append(_normals(v + delta, f) - n)

        attributes = {}
        for k, arrays in attrs.items():
            attributes[k] = accessor(np.concatenate(arrays), 'VEC' + str(arrays[0].shape[1]),
                                     '<u2' if k == 'JOINTS_0' else '<f4', 34962, k == 'POSITION')
        indices = accessor(np.concatenate(tris).ravel(), 'SCALAR',
                           '<u2' if start < 65536 else '<u4', 34963)
        primitive = dict(attributes=attributes, indices=indices, material=material_ids[rough, metal])
        mesh = dict(name=label, primitives=[primitive])
        if targets:
            mesh.update(weights=[0.] * len(targets), extras={'targetNames': targets})
            primitive['targets'] = []
            for i, key in enumerate(targets):
                bindings[key].append(dict(node=len(nodes), index=i, weight=1.))
                primitive['targets'].append(dict(
                    POSITION=accessor(np.concatenate(deltas[key]), 'VEC3', target=34962, bounds=True),
                    NORMAL=accessor(np.concatenate(normal_deltas[key]), 'VEC3', target=34962)))
        scene.append(len(nodes))
        nodes.append(dict(name=label, mesh=len(meshes), skin=0))
        meshes.append(mesh)

    meta = dict(name=title or '小禾 / Xiaohe', version='1.0', authors=['3WA / LIFE-TC'],
                licenseUrl='https://vrm.dev/licenses/1.0/', avatarPermission='onlyAuthor',
                commercialUsage='personalNonProfit', allowRedistribution=False,
                modification='prohibited', creditNotation='required')
    vrm = dict(specVersion='1.0', meta=meta,
               humanoid=dict(humanBones={k: dict(node=i) for k, i in ids.items()}))
    if bindings:
        expr = {}
        for key, refs in bindings.items():
            group = 'preset' if key in _PRESETS else 'custom'
            expr.setdefault(group, {})[key] = dict(isBinary=False, morphTargetBinds=refs)
        vrm['expressions'] = expr
    data.extend(b'\0' * (-len(data) % 4))
    doc = dict(asset=dict(version='2.0', generator='My VRM Mascot / LIFE-TC'),
               extensionsUsed=['VRMC_vrm'], extensions={'VRMC_vrm': vrm},
               scene=0, scenes=[dict(nodes=scene)], nodes=nodes, skins=[skin],
               meshes=meshes, materials=materials, accessors=accessors,
               bufferViews=views, buffers=[dict(byteLength=len(data))])
    payload = json.dumps(doc, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode('utf-8')
    payload += b' ' * (-len(payload) % 4)
    header = struct.pack('<4sIII4s', b'glTF', 2, 28 + len(payload) + len(data), len(payload), b'JSON')
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(header + payload + struct.pack('<I4s', len(data), b'BIN\0') + data)
