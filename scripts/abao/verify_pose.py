"""Read-only verification of a reopened Abao map pose against its static GLB.
blender --background --disable-autoexec --python-exit-code 1 /path/Abao-Map-v8.blend --python /path/scripts/abao/verify_pose.py
Optional: append -- path/to/alternate.glb. The report goes only to stdout.
"""
import json
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

PROPS = {'A7 Folded map': 'leftHand', 'A7 Pencil': 'rightHand'}
BODY = 'Abao C • Outfit'
SMILE = 'Abao Smile'
NAMES = {*PROPS, SMILE, BODY, 'Abao Eyes', 'Abao Details'}
MAX_GAP = 0.002  # Hand vertices must approach the prop surface within 2 mm.
EPS = 0.00002  # 0.02 mm, allows float32 evaluation and export rounding.


def require(test, message):
    if not test:
        raise RuntimeError(message)


def transform(points, m):
    a = np.asarray(m, dtype=np.float64)
    return points @ a[:3, :3].T + a[:3, 3]


def node_matrix(node):
    if 'matrix' in node:
        return Matrix(np.array(node['matrix']).reshape(4, 4).T.tolist())
    x, y, z, w = node.get('rotation', (0, 0, 0, 1))
    return Matrix.LocRotScale(Vector(node.get('translation', (0, 0, 0))),
                              Quaternion((w, x, y, z)),
                              Vector(node.get('scale', (1, 1, 1))))


def read_glb(path):
    b = path.read_bytes()
    magic, version, size, n, kind = struct.unpack_from('<4sIII4s', b)
    require((magic, version, size, kind) == (b'glTF', 2, len(b), b'JSON'), 'Invalid GLB header')
    g = json.loads(b[20:20+n])
    size, kind = struct.unpack_from('<I4s', b, 20+n)
    data = memoryview(b)[28+n:]
    require(kind == b'BIN\0' and size == len(data), 'Expected a single binary chunk')
    result = {}

    def accessor(index, pos=False):
        a = g['accessors'][index]
        view = g['bufferViews'][a['bufferView']]
        require(view['buffer'] == 0 and 'sparse' not in a, 'Unsupported GLB accessor')
        if pos:
            require((a['type'], a['componentType']) == ('VEC3', 5126), 'Expected POSITION float3')
            dtype, width = np.dtype('<f4'), 3
        else:
            require(a['type'] == 'SCALAR', 'Expected index buffer')
            dtype = np.dtype({5121: 'u1', 5123: '<u2', 5125: '<u4'}[a['componentType']])
            width = 1
        return np.ndarray((a['count'], width), dtype, data,
                          view.get('byteOffset', 0) + a.get('byteOffset', 0),
                          (view.get('byteStride', width * dtype.itemsize), dtype.itemsize))

    def visit(idx, parent):
        node = g['nodes'][idx]
        world = parent @ node_matrix(node)
        name = node.get('name', '').removesuffix(' • Still')
        if 'mesh' in node:
            require(name not in result and 'skin' not in node, f'Expected a single frozen mesh for {name}')
            parts, triangles = [], 0
            for prim in g['meshes'][node['mesh']]['primitives']:
                require(prim.get('mode', 4) == 4 and not prim.get('targets'), f'Non-static triangles for {name}')
                xyz = accessor(prim['attributes']['POSITION'], pos=True)
                count = len(xyz)
                if 'indices' in prim:
                    indices = accessor(prim['indices']).ravel()
                    count = len(indices)
                    xyz = xyz[np.unique(indices)]
                require(count > 0 and count % 3 == 0, f'Invalid indices for {name}')
                triangles += count // 3
                parts.append(xyz)
            result[name] = (transform(np.concatenate(parts), world), triangles)
        for child in node.get('children', []):
            visit(child, world)

    for root in g['scenes'][g.get('scene', 0)]['nodes']:
        visit(root, Matrix.Identity(4))
    require(result.keys() == NAMES, f'Unexpected or missing GLB meshes: {result.keys() ^ NAMES}')
    return result


def points(mesh):
    xyz = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get('co', xyz.ravel())
    return xyz


def directed_error(source, target):
    # Export may split vertices at UV/material boundaries or change their order.
    tree = KDTree(len(target))
    for i, point in enumerate(target):
        tree.insert(point, i)
    tree.balance()
    return max(tree.find(point)[2] for point in source)


def compare(xyz, triangles, ref, ref_triangles):
    # Blender Z-up -> glTF Y-up, both in metres.
    actual = xyz[:, (0, 2, 1)] * (1., 1., -1.)
    require(np.isfinite(actual).all() and np.isfinite(ref).all(), 'Non-finite geometry')
    bbox = np.array([actual.min(0), actual.max(0)])
    refbox = np.array([ref.min(0), ref.max(0)])
    box_error = float(np.abs(bbox - refbox).max())
    a, b = np.unique(actual, axis=0), np.unique(ref, axis=0)
    forward, backward = (0., 0.) if np.array_equal(a, b) else (directed_error(a, b), directed_error(b, a))
    return dict(vertices=[len(actual), len(ref)], triangles=[triangles, ref_triangles],
                bbox_error_mm=box_error*1000, blend_to_glb_mm=forward*1000, glb_to_blend_mm=backward*1000,
                ok=triangles == ref_triangles and max(box_error, forward, backward) <= EPS)


def triangle_tree(mesh, xyz):
    # Both trees use evaluated triangles in the same world space, even for transformed objects.
    faces = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
    mesh.loop_triangles.foreach_get('vertices', faces.ravel())
    return BVHTree.FromPolygons(xyz.tolist(), faces.tolist(), all_triangles=True)


def grip(obj, rig, body, world, trees):
    hand = PROPS[obj.name]
    mods = [m for m in obj.modifiers if m.type == 'ARMATURE' and m.show_viewport]
    bound = (len(mods) == 1 and mods[0].object == rig and mods[0].use_vertex_groups
             and mods[0].show_render and rig.data.bones[hand].use_deform)
    group = obj.vertex_groups[hand].index
    weighted = all([(g.group, g.weight) for g in v.groups if g.weight > 0] == [(group, 1.)]
                   for v in obj.data.vertices)
    # Rebuild expected rigid motion independently of the evaluated armature modifier.
    matrix = rig.matrix_world @ rig.pose.bones[hand].matrix @ rig.data.bones[hand].matrix_local.inverted()
    expected = transform(points(obj.data), matrix @ rig.matrix_world.inverted() @ obj.matrix_world)
    error = float(np.linalg.norm(world[obj.name] - expected, axis=1).max())
    prefix = hand.removesuffix('Hand')
    digits = tuple(prefix + part for part in ('Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Little'))
    groups = {g.index for g in body.vertex_groups if g.name.startswith(digits)}
    ids = [v.index for v in body.data.vertices if any(g.group in groups and g.weight > 0 for g in v.groups)]
    require(ids, f'No hand vertices: {hand}')
    tree = trees[obj.name]
    intersections = len(trees[BODY].overlap(tree))
    gaps = np.array([tree.find_nearest(point)[3] for point in world[BODY][ids]])
    close = int((gaps < MAX_GAP).sum())
    return dict(hand=hand, armature=bound, rigid_weights=weighted, rigid_error_mm=error*1000,
                closest_mm=float(gaps.min()*1000), samples_within_2mm=close, intersections=intersections,
                ok=bound and weighted and error <= EPS and close > 0 and intersections == 0)


def main():
    require(bpy.app.background and bpy.data.filepath, 'Run in background with the saved .blend open')
    path = Path(bpy.data.filepath).resolve()
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    glb = Path(args[0]).resolve() if args else path.with_suffix('.glb')
    ref = read_glb(glb)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    objects = bpy.context.scene.objects
    names = {o.name for o in objects if o.type == 'MESH'}
    require(names == NAMES, f'Unexpected or missing Blender meshes: {names ^ NAMES}')
    rig = objects['Abao • Humanoid']
    ah = objects[SMILE].data.shape_keys.key_blocks['Ah'].value
    world, meshes, trees = {}, {}, {}
    for name in sorted(NAMES):
        evaluated = objects[name].evaluated_get(dg)
        world[name] = transform(points(evaluated.data), evaluated.matrix_world)
        meshes[name] = compare(world[name], len(evaluated.data.loop_triangles), *ref[name])
        if name == BODY or name in PROPS:
            trees[name] = triangle_tree(evaluated.data, world[name])
    grips = {name: grip(objects[name], rig, objects[BODY], world, trees) for name in PROPS}
    errors = [name for name, r in meshes.items() if not r['ok']]
    errors.extend(name + ' grip' for name, r in grips.items() if not r['ok'])
    if abs(ah - 1.) > 1e-6:
        errors.append('Ah != 1')
    report = dict(blend=str(path), glb=str(glb), frame=bpy.context.scene.frame_current, Ah=ah,
                  tolerance_mm=EPS*1000, meshes=meshes, grips=grips, errors=errors, ok=not errors)
    print('VERIFY_POSE', json.dumps(report), flush=True)
    require(not errors, 'Pose verification failed: ' + ', '.join(errors))


if __name__ == '__main__':
    main()
