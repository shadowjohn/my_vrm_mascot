"""Rebind Q hair from generated VRM skin data in a clean, background Blender process.

blender --background --factory-startup --disable-autoexec --offline-mode --python-exit-code 1 \
    --python scripts/hayama/verify_q_springs.py -- abao mswei
Only output/q-springs/blender/ is written. Never export over a generated model.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import addon_utils
import bpy
import numpy as np
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'output/q-springs/blender'
HAIR = {
    'abao': {'SilverCrown', 'SilverFringe', 'SilverWaves', 'GatheredHair',
             'SideBraid', 'OrangeTie', 'BraidTail'},
    'mswei': {'BobCut', 'BobLocks'},
}
EXPECTED = {
    'abao': {'HairBangs', 'HairSweep', 'HairCurl', 'HairFlick', 'HairBraid'},
    'mswei': {'HairBangs', 'HairSweep', 'HairBobRight', 'HairBobLeft', 'HairNape'},
}


def require(condition, label):
    if not condition:
        raise ValueError(label)


def glb(path):
    raw = path.read_bytes()
    require(struct.unpack_from('<4sII', raw) == (b'glTF', 2, len(raw)), path)
    size, tag = struct.unpack_from('<I4s', raw, 12)
    require(tag == b'JSON', tag)
    doc = json.loads(raw[20:20+size])
    binary = memoryview(raw)[28+size:]

    def array(i):
        a = doc['accessors'][i]
        v = doc['bufferViews'][a['bufferView']]
        n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        dtype = np.dtype({5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']])
        offset = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        step = v.get('byteStride', n*dtype.itemsize)
        return np.ndarray((a['count'], n), dtype, binary, offset, (step, dtype.itemsize))

    return doc, array


def points(mesh):
    coords = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get('co', coords.ravel())
    return coords


def assigned(obj, names):
    columns = {name: i for i, name in enumerate(names)}
    mapping = {g.index: columns[g.name] for g in obj.vertex_groups if g.name in columns}
    rows = np.zeros((len(obj.data.vertices), len(names)), np.float32)
    for vertex in obj.data.vertices:
        for group in vertex.groups:
            if group.weight > 0:
                rows[vertex.index, mapping[group.group]] = group.weight
    return rows


def weights(attrs, array, names):
    indices = array(attrs['JOINTS_0'])
    values = array(attrs['WEIGHTS_0'])
    result = np.zeros((len(indices), len(names)), np.float32)
    np.add.at(result, (np.arange(len(indices))[:, None], indices), values)
    require(np.isfinite(result).all() and np.all(result >= 0), 'invalid source weights')
    require(np.max(np.abs(result.sum(axis=1)-1)) < 1.e-5, 'unnormalized skin')
    return result


def check_rig(doc, arm, actor):
    nodes = doc['nodes']
    sb = doc['extensions']['VRMC_springBone']
    ext = arm.data.vrm_addon_extension
    rig = ext.spring_bone1
    bones = ext.vrm1.humanoid.human_bones
    mapped = {key.value: value.node.bone_name
              for key, value in bones.human_bone_name_to_human_bone().items()
              if value.node.bone_name}
    source = doc['extensions']['VRMC_vrm']['humanoid']['humanBones']
    require(ext.spec_version == '1.0' and len(mapped) == 51 and
            mapped == {k: nodes[v['node']]['name'] for k, v in source.items()}, mapped)
    require(not list(bones.error_messages()), 'invalid humanoid')
    springs = {item.vrm_name: item for item in rig.springs}
    require(set(springs) == {s['name'] for s in sb['springs']} == EXPECTED[actor], list(springs))
    groups = {g.uuid: i for i, g in enumerate(rig.collider_groups)}
    colliders = {c.uuid: i for i, c in enumerate(rig.colliders)}
    require(len(colliders) == len(sb['colliders']) and len(groups) == len(sb['colliderGroups']),
            'collider counts changed')
    attachments = []
    for c, src in zip(rig.colliders, sb['colliders']):
        name = nodes[src['node']]['name']
        shape, = src['shape']
        radius = src['shape'][shape]['radius']
        require(c.node.bone_name == c.bpy_object.parent_bone == name and
                c.shape_type.lower() == shape and
                abs(getattr(c.shape, shape).radius-radius) < 1e-5, name)
        attachments.append(name)
    require({'head', 'chest'} <= set(attachments), attachments)
    for group, src in zip(rig.collider_groups, sb['colliderGroups']):
        require([colliders[c.collider_uuid] for c in group.colliders] == src['colliders'],
                group.vrm_name)
    chains = {}
    for src in sb['springs']:
        name = src['name']
        spring = springs[name]
        names = [joint.node.bone_name for joint in spring.joints]
        require(names == [nodes[j['node']]['name'] for j in src['joints']] and
                len(names) == (3 if name == 'HairBraid' else 2), names)
        require([groups[g.collider_group_uuid] for g in spring.collider_groups] ==
                src.get('colliderGroups', []), name)
        for parent, child in zip(names, names[1:]):
            require(arm.data.bones[child].parent.name == parent, (parent, child))
        for joint, expected in zip(spring.joints, src['joints'][:-1]):
            require(joint.gravity_power == 0, name)
            for attribute, field in [('stiffness', 'stiffness'), ('drag_force', 'dragForce'),
                                     ('hit_radius', 'hitRadius')]:
                if field in expected:
                    require(abs(getattr(joint, attribute)-expected[field]) < 1e-5, (name, field))
        chains[name] = names
    return {'humanoid': len(mapped), 'chains': chains, 'colliders': attachments}


def mesh_binding(obj, primitive, array, names, hair, rebind):
    mesh = obj.data
    attrs = primitive['attributes']
    original = array(attrs['POSITION'])[:, [0, 2, 1]].copy()
    original[:, 1] *= -1
    require(len(mesh.vertices) == len(original), (obj.name, 'vertices changed'))
    pos_error = float(np.abs(points(mesh)-original).max())
    require(pos_error < 1.e-5, (obj.name, 'positions', pos_error))
    indices = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', indices)
    require(np.array_equal(array(primitive['indices']).ravel(), indices),
            (obj.name, 'triangle order changed'))
    expected = weights(attrs, array, names)
    imported_error = float(np.abs(assigned(obj, names)-expected).max())
    require(imported_error < 1.e-5, (obj.name, 'imported weights', imported_error))
    if rebind:
        # Rebuild skin groups in Blender, keeping vertex indices, shape keys and modifier intact.
        obj.vertex_groups.clear()
        for i, name in enumerate(names):
            column = expected[:, i]
            vertices = np.flatnonzero(column)
            if len(vertices):
                group = obj.vertex_groups.new(name=name)
                for j in vertices:
                    group.add([int(j)], float(column[j]), 'REPLACE')
    actual = assigned(obj, names)
    max_error = float(np.abs(actual-expected).max())
    require(max_error < 1.e-6, (obj.name, 'bound weights', max_error))
    distribution = {}
    for name in hair:
        column = actual[:, names.index(name)]
        moving = column[column > 0]
        if len(moving):
            distribution[name] = dict(vertices=len(moving), minimum=float(moving.min()),
                                      maximum=float(moving.max()), levels=len(np.unique(moving)),
                                      partial=int((moving < .99999).sum()))
    return dict(vertices=len(original), triangles=len(indices)//3, position_error=pos_error,
                weight_error=max_error, groups=distribution)


def inspect(doc, array, actor, rebind):
    bpy.context.view_layer.update()
    arm, = [obj for obj in bpy.context.scene.objects if obj.type == 'ARMATURE']
    result = check_rig(doc, arm, actor)
    hair = [bone for chain in result['chains'].values() for bone in chain[:-1]]
    report = {}
    for n in doc['nodes']:
        if n.get('name') not in HAIR[actor] or 'mesh' not in n:
            continue
        name = n['name']
        obj = bpy.context.scene.objects[name]
        require(obj.find_armature() == arm, name)
        primitive, = doc['meshes'][n['mesh']]['primitives']
        names = [doc['nodes'][i]['name'] for i in doc['skins'][n['skin']]['joints']]
        report[name] = mesh_binding(obj, primitive, array, names, hair, rebind)
    require(set(report) == HAIR[actor], list(report))
    for name in hair:
        fields = [m['groups'][name] for m in report.values() if name in m['groups']]
        require(fields, ('unweighted spring bone', name))
        require(any(f['levels'] > 2 and f['partial'] > 0 for f in fields),
                ('missing weight gradient', name))
    result['meshes'] = report
    return arm, result


def pose_test(arm, report):
    objects = {n: bpy.context.scene.objects[n] for n in report['meshes']}
    if 'ToolPouch' in bpy.context.scene.objects:
        objects['ToolPouch'] = bpy.context.scene.objects['ToolPouch']

    def evaluated():
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        return {name: points(obj.evaluated_get(graph).data) for name, obj in objects.items()}

    # Geometry-node outlines add shell vertices. Only measure the skin modifier.
    hidden = [m for o in objects.values() for m in o.modifiers
              if m.type == 'NODES' and m.show_viewport]
    for m in hidden:
        m.show_viewport = False
    rest = evaluated()
    moved = {}
    for chain in report['chains'].values():
        for name in chain[:-1]:
            bone = arm.pose.bones[name]
            old = bone.matrix_basis.copy()
            try:
                bone.matrix_basis = old @ Quaternion((1, 0, 0), .09).to_matrix().to_4x4()
                after = evaluated()
                mm = {n: float(np.linalg.norm(after[n]-rest[n], axis=1).max()*1000)
                      for n in after}
                require(mm.get('ToolPouch', 0) < .001, 'hair controls the tool pouch')
                targets = [n for n, m in report['meshes'].items() if name in m['groups']]
                require(all(mm[n] > .001 for n in targets), (name, mm))
                moved[name] = {n: v for n, v in mm.items() if v > .001}
            finally:
                bone.matrix_basis = old
    for n, result in evaluated().items():
        require(np.max(np.abs(rest[n]-result)) < 1e-6, (n, 'failed to restore pose'))
    for m in hidden:
        m.show_viewport = True
    bpy.context.view_layer.update()
    return moved


def verify(actor, source_dir):
    src = source_dir.resolve() / f'{actor}.vrm'
    doc, array = glb(src)
    require('VRMC_springBone' in doc['extensions'], f'{src.name}: missing spring bones')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    plugin = addon_utils.enable('bl_ext.blender_org.vrm', default_set=True, persistent=True)
    require(plugin, 'Install VRM format from Blender Extensions')
    result = bpy.ops.import_scene.vrm(filepath=str(src), use_addon_preferences=False,
                                      extract_textures_into_folder=False,
                                      enable_mtoon_outline_preview=False)
    require('FINISHED' in result, result)
    arm, report = inspect(doc, array, actor, rebind=True)
    motion = pose_test(arm, report)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    path = OUT / f'{actor}.blend'
    result = bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    require('FINISHED' in result, result)
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    _, reloaded = inspect(doc, array, actor, rebind=False)
    require(reloaded == report, 'bindings changed after reopening .blend')
    require(not bpy.data.libraries and all(i.packed_file for i in bpy.data.images
            if i.source == 'FILE' and i.users), 'external dependency')
    report.update(blender=bpy.app.version_string, vrm=src.name, blend=path.name,
                  vrm_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                  blend_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  pose_max_mm=motion, reopened=True)
    (OUT / f'{actor}.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print('Validated', path.name, report['chains'], flush=True)


if __name__ == '__main__':
    require(bpy.app.background, 'Use an isolated Blender background process')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path, default=ROOT / 'models')
    parser.add_argument('actors', nargs='+', choices=sorted(HAIR))
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    OUT.mkdir(exist_ok=True, parents=True)
    for actor in args.actors:
        verify(actor, args.source_dir)
