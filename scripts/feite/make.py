"""Build the approved FIT fox rig in bind space (Y up, +Z forward)."""

import argparse
import json
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "output" / "feite-build" / "feite.vrm"

# The existing Hayama exporter and geometry helpers use sibling imports.
sys.path.insert(0, str(ROOT / 'scripts' / 'hayama'))
import paws
import suit
import tail
from build import Avatar, linear, normals
from face import face


def skeleton():
    yield 'hips', None, (0, 0.235, 0)
    yield 'spine', 'hips', (0, 0.315, 0)
    yield 'chest', 'spine', (0, 0.411, 0)
    yield 'neck', 'chest', (0, 0.485, 0)
    yield 'head', 'neck', (0, 0.564, 0)
    for side, x in [('left', 1), ('right', -1)]:
        yield side + 'Shoulder', 'chest', (0.105 * x, 0.431, 0)
        yield side + 'UpperArm', side + 'Shoulder', (0.162 * x, 0.431, 0)
        yield side + 'LowerArm', side + 'UpperArm', (0.324 * x, 0.431, 0)
        yield side + 'Hand', side + 'LowerArm', (0.464 * x, 0.431, 0)
        yield side + 'UpperLeg', 'hips', (0.096 * x, 0.223, 0)
        yield side + 'LowerLeg', side + 'UpperLeg', (0.123 * x, 0.133, 0.006)
        yield side + 'Foot', side + 'LowerLeg', (0.143 * x, 0.059, 0)
    yield 'tail', 'hips', (0, 0.23, -0.125)
    yield 'tailMid', 'tail', (-0.273, 0.197, -0.2)
    yield 'tailTip', 'tailMid', (-0.494, 0.32, -0.209)
    yield 'tailEnd', 'tailTip', (-0.713, 0.452, -0.21)


class Feite:
    accessor = Avatar.accessor

    def __init__(self, style='navy'):
        self.white = style == 'white'
        if self.white:
            from white import skeleton as rig
        else:
            rig = skeleton
        self.doc = {
            'asset': {'version': '2.0', 'generator': '3WA Feite Studio'},
            'nodes': [],
            'meshes': [],
            'materials': [],
            'scene': 0,
            'scenes': [{'nodes': [0]}],
            'accessors': [],
            'bufferViews': [],
            'extensionsUsed': ['VRMC_vrm'],
        }
        self.data = bytearray()
        self.joints = {}
        pos = {}
        self.mats = {}
        self.tris = 0
        self.binds = {}
        for i, (name, parent, p) in enumerate(rig()):
            self.joints[name] = i
            pos[name] = np.array(p)
            self.doc['nodes'].append(
                {'name': name, 'translation': (pos[name] - pos.get(parent, 0)).tolist()}
            )
            if parent:
                self.doc['nodes'][self.joints[parent]].setdefault('children', []).append(i)
        self.human = {name: {'node': i} for name, i in self.joints.items() if not name.startswith('tail')}
        matrix = np.tile(np.eye(4), (len(pos), 1, 1))
        matrix[:, 3, :3] = -np.array(list(pos.values()))
        for side, s in [('left', 1), ('right', -1)]:
            parent = self.doc['nodes'][self.joints[side + 'Hand']]
            parent['children'] = [len(self.doc['nodes'])]
            self.doc['nodes'].append({'name': side + 'GripSocket', 'translation': [s * 0.051, -0.059, 0]})
        self.doc['skins'] = [
            {
                'joints': list(self.joints.values()),
                'skeleton': 0,
                'inverseBindMatrices': self.accessor(matrix, 'MAT4'),
            }
        ]

    def add(
        self,
        name,
        color,
        points,
        faces,
        skin='head',
        rough=0.68,
        metal=0.0,
        alpha=1.0,
        vc=None,
        double=False,
        emit=0.0,
        morphs=None,
    ):
        p = np.array(points, float, copy=True)
        f = np.asarray(faces, int)
        if not self.white and isinstance(skin, str) and skin == 'head':
            scale, shift = np.array([1.013, 1.021, 1.01]), np.array([0, -0.044, 0])
            p = p * scale + shift
            if morphs:
                morphs = {k: v * scale + shift for k, v in morphs.items()}
        if not self.white and name.startswith(('Flightleft', 'Flightright')) and any(
            k in name for k in ['Sleeve', 'Cuff', 'Paw']
        ):
            ax = abs(p[:, 0])
            p[:, 0] += np.sign(p[:, 0]) * np.clip((ax - 0.162) * 0.253, 0, 0.061)
        assert len(p) < 65536 and f.min() >= 0 and f.max() < len(p) and np.isfinite(p).all(), name
        ids = np.zeros((len(p), 4), dtype=np.uint8)
        ws = np.zeros((len(p), 4))
        if isinstance(skin, str):
            skin = {skin: np.ones(len(p))}
        for key, w in skin.items():
            w = np.broadcast_to(w, (len(p),))
            used = w > 1e-7
            slot = (ws > 0).sum(axis=1)[used]
            ids[used, slot] = self.joints[key]
            ws[used, slot] = w[used]
        assert np.max(abs(ws.sum(axis=1) - 1)) < 0.0001, name
        normal = normals(p, f)
        attr = {
            'POSITION': self.accessor(p, 'VEC3', bounds=True),
            'NORMAL': self.accessor(normal, 'VEC3'),
            'JOINTS_0': self.accessor(ids, 'VEC4', 5121),
            'WEIGHTS_0': self.accessor(ws, 'VEC4'),
        }
        if vc is not None:
            attr['COLOR_0'] = self.accessor(np.clip(vc, 0.0, 1.0), 'VEC' + str(vc.shape[1]))
        key = (color, rough, metal, alpha, double, emit)
        if key not in self.mats:
            self.mats[key] = len(self.mats)
            albedo = linear(color)
            mat = {
                'name': name,
                'pbrMetallicRoughness': {
                    'baseColorFactor': [*albedo, alpha],
                    'roughnessFactor': rough,
                    'metallicFactor': metal,
                },
            }
            if double:
                mat['doubleSided'] = True
            if alpha < 1:
                mat['alphaMode'] = 'BLEND'
            if emit:
                mat['emissiveFactor'] = (albedo * emit).tolist()
            self.doc['materials'].append(mat)
        self.tris += len(f)
        prim = {
            'attributes': attr,
            'indices': self.accessor(f.ravel(), 'SCALAR', 5123),
            'material': self.mats[key],
        }
        node = len(self.doc['nodes'])
        mesh = {'name': name, 'primitives': [prim]}
        if morphs:
            targets = []
            for idx, (label, to) in enumerate(morphs.items()):
                self.binds.setdefault(label, []).append({'node': node, 'index': idx, 'weight': 1.0})
                targets.append(
                    {
                        'POSITION': self.accessor(to - p, 'VEC3', bounds=True),
                        'NORMAL': self.accessor(normals(to, f) - normal, 'VEC3'),
                    }
                )
            prim['targets'] = targets
            mesh['weights'] = [0.0] * len(morphs)
            mesh['extras'] = {'targetNames': list(morphs)}
        self.doc['scenes'][0]['nodes'].append(node)
        self.doc['nodes'].append({'name': name, 'mesh': len(self.doc['meshes']), 'skin': 0})
        self.doc['meshes'].append(mesh)

    def export(self, output: Path):
        meta = {
            'name': '菲特 FIT · 白色連身服' if self.white else '菲特 Feite',
            'version': '1.0-white' if self.white else '0.2-studio',
            'authors': ['羽山', 'Muse (小咪)'],
            'licenseUrl': 'https://vrm.dev/licenses/1.0/',
            'avatarPermission': 'onlyAuthor',
            'commercialUsage': 'personalNonProfit',
            'allowRedistribution': False,
            'modification': 'prohibited',
        }
        expressions = {'preset': {}, 'custom': {}}
        for k, v in self.binds.items():
            expressions['custom' if 'Grip' in k else 'preset'][k] = {'morphTargetBinds': v}
        expressions['preset']['happy'].update(overrideBlink='blend', overrideMouth='blend')
        self.doc['extensions'] = {
            'VRMC_vrm': {
                'specVersion': '1.0',
                'meta': meta,
                'humanoid': {'humanBones': self.human},
                'expressions': expressions,
            }
        }
        self.doc['buffers'] = [{'byteLength': len(self.data)}]
        js = json.dumps(self.doc, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf8')
        js += b' ' * (-len(js) % 4)
        self.data.extend(b'\0' * (-len(self.data) % 4))
        glb = struct.pack('<4sIII4s', b'glTF', 2, len(js) + len(self.data) + 28, len(js), b'JSON') + js
        glb += struct.pack('<I4s', len(self.data), b'BIN\0') + self.data
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(glb)
        print(
            f"Feite {len(self.human)} human bones, {len(self.doc['meshes'])} meshes, "
            f"{self.tris} triangles, {len(glb)} bytes -> {output}"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--style', choices=['navy', 'white'], default='navy')
    parser.add_argument(
        '--output',
        type=Path,
        help='VRM destination (default: output/feite-build/feite[-white].vrm)',
    )
    args = parser.parse_args()
    default = DEFAULT_OUTPUT.with_name('feite-white.vrm') if args.style == 'white' else DEFAULT_OUTPUT
    output = (args.output or default).resolve()
    if output.suffix.lower() != '.vrm' or output.is_dir():
        parser.error('--output must be a .vrm file')
    if (ROOT / 'models').resolve() in output.parents:
        parser.error('Build outside models/ to protect the workshop avatars.')
    model = Feite(args.style)
    if model.white:
        import white

        white.build(model.add)
    else:
        suit.build(model.add)
        paws.build(model.add)
        tail.build(model.add)
        face(model.add)
    model.export(output)


if __name__ == '__main__':
    main()
