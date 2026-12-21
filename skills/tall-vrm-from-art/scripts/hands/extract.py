from pathlib import Path
import argparse
import hashlib
import json
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from handkit import V9_SHA256


def read(seq, prop, k, dtype='f'):
    data = np.empty(len(seq) * k, dtype)
    seq.foreach_get(prop, data)
    return data.reshape(-1, k)


def y_up(points):
    return np.asarray(points, dtype='d')[:, [0, 2, 1]] * [1, 1, -1]


def extract(source, out):
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Start an isolated Blender process with factory settings')
    if out == here.parents[1] or here.parents[1] in out.parents:
        raise ValueError('Choose a new output directory outside this skill')
    if out.exists():
        raise FileExistsError(out)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != V9_SHA256:
        raise ValueError('Expected the approved Xiaomi V9 Blender source, got SHA256 ' + digest)
    if 'FINISHED' not in bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False):
        raise RuntimeError('Could not load the V9 Blender file')

    obj = bpy.data.objects['Xiaomi • Hands']
    arm = obj.parent
    mesh = obj.data
    if (arm.type != 'ARMATURE' or len(mesh.materials) != 1 or mesh.shape_keys
            or len(mesh.polygons) * 3 != len(mesh.loops)
            or not all(np.allclose(np.array(o.matrix_world), np.eye(4)) for o in (arm, obj))):
        raise ValueError('Unexpected V9 rest mesh')
    nodes = mesh.materials[0].node_tree.nodes
    img = nodes['Mtoon1BaseColorTexture.Image'].image
    if not img.packed_file or img != nodes['Mtoon1ShadeMultiplyTexture.Image'].image:
        raise ValueError('Expected one packed V9 hand atlas')
    texture = img.packed_file.data

    v = y_up(read(mesh.vertices, 'co', 3))
    f = read(mesh.loops, 'vertex_index', 1, 'i').reshape(-1, 3)
    uv = read(mesh.uv_layers.active.data, 'uv', 2).reshape(-1, 3, 2)
    names = [g.name for g in obj.vertex_groups]
    bones = [arm.data.bones[n] for n in names]
    heads = y_up([b.head_local[:] for b in bones])
    tails = y_up([b.tail_local[:] for b in bones])
    # matrix_local is in armature space, including authored roll on all six thumb bones.
    axes = y_up([b.matrix_local.to_3x3().col[2][:] for b in bones])
    weights = np.zeros((len(v), len(names)), dtype='f')
    for i, vertex in enumerate(mesh.vertices):
        for group in vertex.groups:
            weights[i, group.group] = group.weight
    if (weights.shape != (19684, 34) or len(f) != 39360 or not np.allclose(weights.sum(1), 1)
            or (weights < 0).any() or (weights > 0).sum(1).max() > 4
            or np.max(np.abs(((tails - heads) * axes).sum(1))) >= 1e-6
            or not (v[f, 0].min(1) * v[f, 0].max(1) > 0).all()):
        raise ValueError('Unexpected V9 skin, topology or joint axes')

    out.mkdir(parents=True, exist_ok=False)
    texhash = hashlib.sha256(texture).hexdigest()
    (out / 'peach.png').write_bytes(texture)
    asset = out / 'v9_hands.npz'
    np.savez_compressed(asset, v=v, f=f, uv=uv, w=weights, names=names,
                        parent=[b.parent.name for b in bones], heads=heads, tails=tails,
                        z_axes=axes, source_sha256=digest, texture_sha256=texhash)
    report = dict(source='Xiaomi V9', source_sha256=digest, texture_sha256=texhash,
                  blender=bpy.app.version_string, npz_sha256=hashlib.sha256(asset.read_bytes()).hexdigest(),
                  vertices=len(v), triangles=len(f))
    (out / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf8')
    print(json.dumps(report))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Extract Xiaomi V9 hands from the packed Blender source')
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    extract(args.source.resolve(strict=True), args.out.resolve())
