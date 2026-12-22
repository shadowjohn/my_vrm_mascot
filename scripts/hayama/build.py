"""Generate an original comic avatar locally. No source VRM or licensed motion is embedded."""
import argparse
import importlib
import json
import struct
from pathlib import Path

import numpy as np

from body import build_body
from hands import finger_bones
from head import HAIR_SPRINGS, build_head
from tall import TallShape
from tall_hair import SPRINGS, protect_braid
import q_hair

ROOT = Path(__file__).resolve().parents[2]
# Name, relative scalp height, torso width and face width in Hayama units.
# All actors share the joint hierarchy but have their own rest matrices.
CAST = {
    'hayama': ('羽山', 1., 1., 1.),
    'xiaohei': ('小黑', .97, .92, .97),
    'xiaomin': ('小閔', .98, .80, .90),
    'damin': ('大閔', 1.01, 1.06, 1.07),
    'mswei': ('魏小姐', .99, .82, .93),
    'abao': ('阿寶', .98, .81, .94),
    'second': ('二世', .81, .81, 1.02),
    'second-one': ('二世之一', .81, .81, 1.02),
    'zhengwei': ('正偉', 1., .85, .95),
    'xiaomi': ('小咪', 159/170, .65, .93),
}

# Scalp height in heads, crotch and knee landmarks from the comic model sheets.
# Leave the first four fitted avatars unchanged.
BOYS = ('second', 'second-one')
PROPORTIONS = {
    'mswei': (2.65, .33, .16),
    'abao': (2.68, .33, .16),
    'zhengwei': (2.70, .33, .16),
    'xiaomi': (3.10, .39, .20),
    **{actor: (2.45, .30, .14) for actor in BOYS},
}


def skeleton():
    # Bind in an upright T-pose. All local rotations are identity. +X is the actor's left.
    yield "hips", None, (0, .37, 0)
    yield "spine", "hips", (0, .43, 0)
    yield "chest", "spine", (0, .51, 0)
    yield "neck", "chest", (0, .585, 0)
    yield "head", "neck", (0, .66, 0)
    for side, s in (("left", 1), ("right", -1)):
        yield side+"Shoulder", "chest", (s*.105, .555, 0)
        yield side+"UpperArm", side+"Shoulder", (s*.212, .555, 0)
        yield side+"LowerArm", side+"UpperArm", (s*.364, .555, 0)
        yield side+"Hand", side+"LowerArm", (s*.502, .555, 0)
        yield side+"UpperLeg", "hips", (s*.111, .347, 0)
        yield side+"LowerLeg", side+"UpperLeg", (s*.111, .16, .009)
        yield side+"Foot", side+"LowerLeg", (s*.111, .055, 0)
        yield side+"Toes", side+"Foot", (s*.111, .029, .094)
    for side, s in (("left", 1), ("right", -1)):
        yield from finger_bones(side, s)


def normals(points, faces):
    a, b, c = points[faces].transpose(1, 0, 2)
    area = np.cross(b-a, c-a)
    result = np.zeros_like(points)
    for column in faces.T:
        np.add.at(result, column, area)
    lengths = np.linalg.norm(result, axis=1)
    result[lengths == 0] = [0, 1, 0]
    return result / np.where(lengths == 0, 1, lengths)[:, None]


def linear(hex_color):
    srgb = np.array(list(bytes.fromhex(hex_color.lstrip("#"))))/255
    return np.where(srgb <= .04045, srgb/12.92, ((srgb+.055)/1.055)**2.4)


class Avatar:
    def fit(self, points, head_only=False, part=None):
        """Use the same rest-space landmarks for joints, skin and expression targets."""
        scale = self.head_scale if head_only else self.body_scale
        points = np.asarray(points, dtype=float)
        if self.actor == 'xiaomi':
            from xiaomi import fit_q
            return fit_q(points, scale, PROPORTIONS[self.actor], head_only, part)
        fitted = points*scale
        if self.actor not in PROPORTIONS:
            return fitted
        heads, crotch, knee = PROPORTIONS[self.actor]
        height = scale[1]
        # Extend past the scalp so that the outer hair is never flattened.
        y = points[..., 1]
        fitted[..., 1] = height*np.interp(y, [0, .16, .33, .608, 1, 1.392],
                                         [0, knee, crotch, 1-1/heads, 1, 1+1/heads])
        if not head_only:
            # A narrower torso must not shorten the reach of the T-pose. Keep
            # .27 H from shoulder to wrist and .10 H from wrist to fingertips.
            x = points[..., 0]
            arm = np.maximum(np.abs(x)-.212, 0)
            hand = np.maximum(np.abs(x)-.502, 0)
            reach = (arm-hand)*(.27/.29) + hand*(.10/.114)
            fitted[..., 0] += np.sign(x)*(height*reach - arm*scale[0])
        return fitted

    def __init__(self, actor='hayama', tall=False):
        self.actor = actor
        self.name, height, width, face = CAST[actor]
        self.tall = TallShape(actor, height, face) if tall else None
        if self.tall:
            self.name += f'・{self.tall.heads}頭身'
        self.body_scale = np.array([width, 1., 1.])*height
        self.head_scale = np.array([face, 1., 1.])*height
        springs = SPRINGS.get(actor, ()) if tall else ()
        if not tall and actor in q_hair.CHAINS:
            springs = q_hair.springs(actor)
        if actor == 'hayama':
            from q_face import spring_scale
            def shift(pt):
                return spring_scale(actor, pt) if not tall else pt
            springs = [('head', [(name, shift(pivot), stiffness, drag)], shift(tip))
                       for name, (pivot, tip, stiffness, drag) in HAIR_SPRINGS.items()]
        if actor == 'xiaomi':
            from xiaomi import springs as xiaomi_springs
            springs = xiaomi_springs(tall)
        self.data = bytearray()
        self.binds = {}
        self.joints = {}
        self.parts = set()
        self.doc = {
            "asset": {"version": "2.0", "generator": "Formi Hayama"},
            "extensionsUsed": ["VRMC_vrm", "VRMC_materials_mtoon", "VRMC_springBone"],
            "nodes": [], "scene": 0, "scenes": [{"nodes": [0]}],
            "accessors": [], "bufferViews": [], "meshes": [], "materials": [],
        }
        if not springs:
            self.doc['extensionsUsed'].remove('VRMC_springBone')
        if actor != 'hayama':
            self.doc['asset']['generator'] = 'Formi Comic Cast'
        positions = {}
        humanoid = [(name, parent, self.tall.joint(name,pos) if tall else self.fit(pos))
                    for name, parent, pos in skeleton()]
        def spring_point(point, root):
            xyz = np.asarray(point)/1000
            if root == 'hips' or (not tall and root == 'chest'):
                # Keep the charm pivot on the hip seam when the torso is lengthened.
                return self.tall.joint(root, xyz) if tall else self.fit(xyz)
            return self.tall.head(xyz) if tall else self.fit(xyz, head_only=True)
        secondary = []
        for root, chain, _ in springs:
            parent = root
            for name, pivot, _, _ in chain:
                secondary.append((name, parent, spring_point(pivot, root)))
                parent = name
        for name, parent, xyz in humanoid + secondary:
            number = len(self.joints)
            self.joints[name] = number
            positions[name] = np.array(xyz)
            node = {"name": name, "translation": (positions[name]-positions.get(parent, 0)).tolist()}
            self.doc["nodes"].append(node)
            if parent:
                self.doc["nodes"][self.joints[parent]].setdefault("children", []).append(number)
        self.human_bones = {name: {"node": self.joints[name]} for name, _, _ in humanoid}
        # Tail nodes define rest lengths. Only the parent pivots deform vertices.
        self.springs = []
        for root, chain, tip in springs:
            nodes = [{"node": self.joints[name], "stiffness": stiffness,
                      "dragForce": drag, "gravityPower": 0.}
                     for name, _, stiffness, drag in chain]
            name, pivot, _, _ = chain[-1]
            tail = len(self.doc["nodes"])
            self.doc["nodes"][self.joints[name]]["children"] = [tail]
            # Rigid accessories already specify their local length at final scale.
            if root == 'hips' or (not tall and actor == 'hayama'):
                delta = np.subtract(tip, pivot)/1000
            else:
                delta = spring_point(tip, root)-spring_point(pivot, root)
            self.doc["nodes"].append({"name": name+"Tip", "translation": delta.tolist()})
            self.springs.append({"name": chain[0][0], "joints": [*nodes, {"node": tail}]})
        # glTF stores matrices column-major. Only translation differs in this bind pose.
        inverse = np.tile(np.eye(4), (len(positions), 1, 1))
        inverse[:, 3, :3] = -np.array(list(positions.values()))
        self.doc["skins"] = [{"joints": list(self.joints.values()), "skeleton": 0,
                              "inverseBindMatrices": self.accessor(inverse, "MAT4")}]

    def accessor(self, data, kind, component=5126, bounds=False):
        dtype = {5126: "<f4", 5123: "<u2", 5121: "u1"}[component]
        array = np.ascontiguousarray(data, dtype=dtype)
        if not len(array) or not np.isfinite(array).all():
            raise ValueError("Empty or non-finite accessor")
        self.data.extend(b"\0" * (-len(self.data) % 4))
        view = {"buffer": 0, "byteOffset": len(self.data), "byteLength": array.nbytes}
        if kind != "MAT4":
            view["target"] = 34963 if kind == "SCALAR" else 34962
        self.data.extend(array.tobytes())
        acc = {"bufferView": len(self.doc["bufferViews"]), "componentType": component,
               "type": kind, "count": len(array)}
        if bounds:
            acc.update(min=array.min(axis=0).tolist(), max=array.max(axis=0).tolist())
        self.doc["bufferViews"].append(view)
        self.doc["accessors"].append(acc)
        return len(self.doc["accessors"])-1

    def paint_map(self, prim, uv, png):
        prim['attributes']['TEXCOORD_0'] = self.accessor(uv,'VEC2')
        self.data.extend(b"\0" * (-len(self.data) % 4))
        views = self.doc["bufferViews"]
        images = self.doc.setdefault("images", [])
        textures = self.doc.setdefault("textures", [])
        views.append(dict(buffer=0, byteOffset=len(self.data), byteLength=len(png)))
        self.data.extend(png)
        images.append(dict(bufferView=len(views)-1, mimeType="image/png"))
        textures.append(dict(source=len(images)-1))
        mat = self.doc["materials"][prim["material"]]
        mat["pbrMetallicRoughness"]["baseColorTexture"] = dict(index=len(textures)-1)
        mat["extensions"]["VRMC_materials_mtoon"]["shadeMultiplyTexture"] = dict(index=len(textures)-1)

    def material(self, name, color, tint, extent):
        rgb = linear(color)
        toon = {"specVersion": "1.0", "shadeColorFactor": (rgb*[.69, .64, .66]).tolist(),
                "shadingShiftFactor": -.12, "shadingToonyFactor": .72, "giEqualizationFactor": .7}
        if self.tall and name == 'Face':
            toon.update(shadeColorFactor=(rgb*[.81, .54, .48]).tolist(),
                        shadingShiftFactor=-.33, shadingToonyFactor=.32)
        if self.tall and name == 'Nose':
            # A warm contour stays legible against the face in profile.
            toon.update(shadeColorFactor=(rgb*[.78, .47, .36]).tolist(),
                        shadingShiftFactor=-.32, shadingToonyFactor=.54,
                        outlineWidthMode="worldCoordinates", outlineWidthFactor=.00145*self.tall.head_scale[1]*self.tall.height,
                        outlineColorFactor=linear('#9d5440').tolist(), outlineLightingMixFactor=0)
        # Keep the fine ink lines, eyebrows and facial overlays clear of outline shells.
        fine = ("Sclera", "EyeGlints", "CheekHatching", "Stubble", "LidBase", "SpikesGlints", "SpikesShadows",
                "WorkwearPalmCrease", "WorkwearPalmPad", "WorkwearNail", "WorkwearPleatLight", "WorkwearPleatShade",
                "BuzzGrain", "RoundFrames", "HoodStitches", "Laces", "PantsPleatShade", "PantsPleatLight",
                "BeanieRibs", "WorkwearStrap", "WorkwearBuckle", "WorkwearSeam",
                "CapSeams", "CapStitches", "CameraStrap", "CameraPiping", "ClearRim", "Lenses", "Browline",
                "FrameGleam", "PawChain", "SleeveCrease", "Gather", "HeadbandEdge")
        if extent > (.065 if self.tall else .145) and np.max(rgb) > .026 and name not in fine:
            # A full-size outline folds back through the smaller palm when the wrist twists.
            width = .0017*self.body_scale[1] if self.actor in PROPORTIONS and name == 'WorkwearSkin' else .0027
            if self.tall:
                width = self.tall.height*(.0008 if name == 'WorkwearSkin' else .00124)
            toon.update(outlineWidthMode="worldCoordinates", outlineWidthFactor=width,
                        outlineColorFactor=[.012, .008, .009], outlineLightingMixFactor=0)
        material = {
            "name": name, "doubleSided": True, "extensions": {"VRMC_materials_mtoon": toon},
            "pbrMetallicRoughness": {"baseColorFactor": [*rgb.tolist(), 1],
                                     "metallicFactor": 0, "roughnessFactor": .9},
        }
        if name in ('ClearRim', 'Lenses'):
            material['alphaMode'] = 'BLEND'
            if self.actor == 'xiaomi':
                material['pbrMetallicRoughness']['baseColorFactor'][3] = .30 if name == 'ClearRim' else .055
            else:
                material['pbrMetallicRoughness']['baseColorFactor'][3] = .56 if name == 'ClearRim' else .085
            toon['transparentWithZWrite'] = False
        if self.actor == 'xiaomi':
            from xiaomi import q_material, tall_material
            if self.tall:
                tall_material(name, rgb, toon, self.tall.height)
            else:
                q_material(name, rgb, toon)
        elif self.tall and self.actor in ('mswei', 'abao'):
            _women_material(self.actor, name, rgb, toon, self.tall.height)
        if tint:
            material["extras"] = {"hayamaTint": tint}
        self.doc["materials"].append(material)
        return len(self.doc["materials"])-1

    def weights(self, skin, count):
        joints = np.zeros((count, 4), dtype=np.uint8)
        weights = np.zeros_like(joints, dtype=float)
        if isinstance(skin, str):
            joints[:, 0], weights[:, 0] = self.joints[skin], 1
        else:
            if len(skin) != count:
                raise ValueError("Missing per-vertex skin weights")
            for i, row in enumerate(skin):
                if len(row) > 4 or min(row.values()) < 0 or abs(sum(row.values())-1) > 1e-5:
                    raise ValueError(f"Bad skin weights: {row}")
                for k, (bone, value) in enumerate(row.items()):
                    # A blend can reach zero on a garment seam. glTF expects
                    # the unused joint index to stay zero as well.
                    if value:
                        joints[i, k], weights[i, k] = self.joints[bone], value
        return self.accessor(joints, "VEC4", 5121), self.accessor(weights, "VEC4")

    def add(self, name, color, vertices, faces, skin, morphs=None, tint=None, pigment=None, *, rigid=None):
        if name in self.parts:
            raise ValueError(f"Duplicate part {name}")
        self.parts.add(name)
        v = np.asarray(vertices, dtype=float)
        f = np.asarray(faces, dtype=int)
        cloth = {}
        if rigid is not None:
            # Fit only the anchor to the torso. The camera and its optics must
            # retain a common uniform scale, including in the long-body rig.
            anchor, scale = rigid
            origin = self.tall.joint(skin, anchor) if self.tall else self.fit(anchor)
            v = origin + (v-anchor)*scale
        elif self.tall:
            if name in ('Nose','NoseLine'):
                v, f = self.tall.nose(name)
                if name == 'NoseLine' and self.actor != 'xiaomi':
                    color = '#804431'
            v, f, morphs = self.tall.portrait.fit(name, v, f, morphs)
            if name == 'UpperLids' and self.tall.portrait.women:
                self.add(*self.tall.portrait.crease(v,morphs))
            if not (self.actor == 'xiaomi' and name in (
                    'Pupils', 'NoseLine', 'CheekHatching', 'UpperLip', 'LowerLip',
                    'Face', 'Auricles', 'Nose')) and not (
                    self.tall and self.actor in ('mswei', 'abao') and name in (
                    'Pupils', 'NoseLine', 'CheekHatching', 'UpperLip', 'LowerLip',
                    'Face', 'Auricles', 'Nose', 'Brows', 'UpperLids', 'LipBase')):
                color = self.tall.portrait.color(name, color)
            if self.actor == 'xiaomi' and name == 'Face':
                from xiaomi import _paint_q_face
                pigment = _paint_q_face(v, tall=True)
            elif self.actor in ('mswei', 'abao') and name == 'Face':
                pigment = _paint_woman_face(v, self.actor)
            elif self.actor in ('mswei', 'abao') and name == 'Pupils':
                pigment = _paint_woman_iris(self.actor)
            elif self.actor in ('mswei', 'abao') and name == 'Sclera':
                from xiaomi import _paint_q_sclera
                pigment = _paint_q_sclera()
            elif pigment is None:
                pigment = self.tall.portrait.paint(name, v)
            if morphs:
                morphs = {key: delta*self.tall.head_scale*self.tall.height for key, delta in morphs.items()}
            v = self.tall.mesh(name, v, skin, f)
            v, f, skin, cloth = self.tall.bodice(name, v, f, skin)
            skin = self.tall.skin(skin, v)
        elif not self.tall:
            head_only = skin == 'head' if isinstance(skin, str) else all(row.get('head') == 1 for row in skin)
            head_only = head_only or name == 'Ponytail'
            # Hair skinning must not change the Q sculpt's head/body scale.
            if self.actor in q_hair.CHAINS and name in (
                    'SilverFringe', 'SilverWaves', 'SpikesGlints', 'BobCut', 'BobLocks'):
                head_only = True
            if self.actor == 'xiaomi':
                rest = self.fit(v, head_only, name)
                if morphs:
                    morphs = {key: self.fit(v+delta, head_only, name)-rest for key, delta in morphs.items()}
                v = rest
            else:
                from q_face import apply as apply_q_face
                def shape(pts):
                    out = apply_q_face(self.actor, name, pts, head_only, skin)
                    return out if self.actor == 'hayama' else self.fit(out, head_only, name)
                rest = shape(v)
                if morphs:
                    morphs = {key: shape(v+delta)-rest for key, delta in morphs.items()}
                v = rest
        if v.shape[1:] != (3,) or f.shape[1:] != (3,) or f.min() < 0 or f.max() >= len(v) or len(v) > 65535:
            raise ValueError(f"Invalid mesh {name}")
        j, w = self.weights(skin, len(v))
        normal = normals(v, f)
        prim = {"attributes": {"POSITION": self.accessor(v, "VEC3", bounds=True),
                               "NORMAL": self.accessor(normal, "VEC3"),
                               "JOINTS_0": j, "WEIGHTS_0": w},
                "material": self.material(name, color, tint, np.ptp(v, axis=0).max()),
                "indices": self.accessor(f.ravel(), "SCALAR", 5123)}
        if pigment is not None:
            self.paint_map(prim, *pigment)
        mesh = {"name": name, "primitives": [prim]}
        index = len(self.doc["nodes"])
        for key, delta in ((morphs or {}) | cloth).items():
            if not np.any(delta):
                continue
            if np.shape(delta) != v.shape:
                raise ValueError(f"Invalid expression shape {key} on {name}")
            targets = prim.setdefault("targets", [])
            self.binds.setdefault(key, []).append({"node": index, "index": len(targets), "weight": 1.0})
            targets.append({"POSITION": self.accessor(delta, "VEC3", bounds=True)})
            if key in cloth:
                targets[-1]["NORMAL"] = self.accessor(normals(v+delta, f)-normal, "VEC3")
            mesh.setdefault("extras", {}).setdefault("targetNames", []).append(key)
            mesh.setdefault("weights", []).append(0)
        self.doc["scenes"][0]["nodes"].append(index)
        self.doc["nodes"].append({"name": name, "mesh": len(self.doc["meshes"]), "skin": 0})
        self.doc["meshes"].append(mesh)

    def serialize(self):
        expressions = {"preset": {}, "custom": {}}
        presets = {"happy", "surprised", "blink", "aa", "ih", "ou", "ee", "oh",
                   "lookLeft", "lookRight", "lookUp", "lookDown"}
        for name, binds in self.binds.items():
            group = "preset" if name in presets else "custom"
            exp = {"morphTargetBinds": binds}
            if name in ("happy", "focused", "surprised"):
                # Keep the original full expression available to other viewers.
                # The studio can animate a vowel while retaining the eyes and brow.
                for part, brow in (("Eyes", False), ("Brow", True)):
                    subset = [b for b in binds if (self.doc["nodes"][b["node"]]["name"] == "Brows") == brow]
                    expressions["custom"][name+part] = {"morphTargetBinds": subset}
                exp["morphTargetBinds"] = binds + self.binds["mouth"+name.capitalize()]
                exp["overrideMouth"] = "blend"
            if name == "happy" and self.actor == "xiaomi":
                expressions["custom"]["happyEyes"]["overrideLookAt"] = "blend"
                exp["overrideLookAt"] = "blend"
                exp["overrideBlink"] = "blend"
            if name == "focused":
                exp["overrideBlink"] = "blend"
            if name == "blink":
                exp["overrideLookAt"] = "blend"
            expressions[group][name] = exp
        height = float(self.head_scale[1])
        look = {"type": "expression", "offsetFromHeadBone": [0, .125*height, .16*height]}
        if self.tall:
            look["offsetFromHeadBone"] = (self.tall.head_scale*height*[0,.125,.16]).tolist()
        elif self.actor in PROPORTIONS:
            eye = self.fit((0, .785, .16), True)
            look["offsetFromHeadBone"] = (eye-self.fit((0, .66, 0))).tolist()
        for axis, limit in (("HorizontalInner", 30), ("HorizontalOuter", 30),
                            ("VerticalUp", 20), ("VerticalDown", 20)):
            look["rangeMap"+axis] = {"inputMaxValue": limit, "outputScale": 1.}
        version = "1.3" if self.actor == 'hayama' else ("0.2" if self.springs else "0.1")
        self.doc["extensions"] = {"VRMC_vrm": {
            "specVersion": "1.0",
            "meta": {"name": "四格"+self.name, "version": version, "authors": ["羽山"],
                     "licenseUrl": "https://vrm.dev/licenses/1.0/",
                     "avatarPermission": "onlyAuthor", "allowRedistribution": False},
            "humanoid": {"humanBones": self.human_bones},
            "lookAt": look,
            "expressions": expressions,
        }}
        if self.springs:
            self.doc["extensions"]["VRMC_springBone"] = {"specVersion": "1.0", "springs": self.springs}
            if not self.tall and self.actor in q_hair.CHAINS:
                q_hair.protect(self.doc["extensions"]["VRMC_springBone"], self.actor,
                               self.joints, self.fit)
            elif self.actor == 'abao':
                protect_braid(self.doc["extensions"]["VRMC_springBone"], self.joints['chest'])
            if self.actor == 'xiaomi':
                from xiaomi import protect_bear
                protect_bear(self.doc["extensions"]["VRMC_springBone"], self.joints, self.tall)
        self.doc["buffers"] = [{"byteLength": len(self.data)}]
        header = json.dumps(self.doc, separators=(",", ":"), allow_nan=False).encode("utf-8")
        header += b" " * (-len(header) % 4)
        self.data.extend(b"\0" * (-len(self.data) % 4))
        return (struct.pack("<4sIII4s", b"glTF", 2, 28+len(header)+len(self.data), len(header), b"JSON")
                + header + struct.pack("<I4s", len(self.data), b"BIN\0") + self.data)


def _women_material(actor, name, rgb, toon, height):
    """Warm figure-like MToon shading and finer scaled outlines for tall Ms. Wei and Abao."""
    def lin(h):
        srgb = np.array(list(bytes.fromhex(h.lstrip('#'))))/255
        return np.where(srgb <= .04045, srgb/12.92, ((srgb+.055)/1.055)**2.4)
    skip = {
        'Nose', 'NoseLine', 'Sclera', 'Pupils', 'EyeGlints', 'UpperLids',
        'LidCrease', 'LidBase', 'Brows', 'CheekHatching', 'Mouth', 'Teeth',
        'TeethLine', 'Tongue', 'TongueShade', 'UpperLip', 'LowerLip', 'LipBase',
        'WorkwearPalmCrease', 'WorkwearPalmPad', 'WorkwearNail',
        'WorkwearStitch', 'WorkwearCrease', 'CollarLine', 'Placket',
        'StudGleam', 'PouchRivet', 'FlapPiping',
    }
    skin = {'Face', 'Auricles', 'Concha', 'EarFolds', 'WorkwearSkin'}
    hair = {'BobCut', 'BobLocks', 'BobEnds', 'SilverCrown', 'SilverFringe',
            'SilverWaves', 'GatheredHair', 'SideBraid', 'BraidTail'}
    light_cloth = {'Blouse', 'Collar', 'WorkwearCotton'}
    if name in skin:
        toon.update(shadeColorFactor=(rgb*[.90, .69, .64]).tolist(),
                    shadingShiftFactor=-.26, shadingToonyFactor=.52)
    elif name in hair:
        mul = [.80, .77, .82] if actor == 'abao' else [.76, .55, .60]
        toon.update(shadeColorFactor=(rgb*mul).tolist(),
                    shadingShiftFactor=-.20, shadingToonyFactor=.58)
    elif name in light_cloth:
        toon.update(shadeColorFactor=(rgb*[.85, .83, .87]).tolist(),
                    shadingShiftFactor=-.22, shadingToonyFactor=.56)
    elif name in ('Pupils', 'Sclera', 'EyeGlints'):
        toon.update(shadeColorFactor=rgb.tolist(),
                    shadingShiftFactor=-.45, shadingToonyFactor=.40, giEqualizationFactor=.85)
    if name in skip:
        for k in ('outlineWidthMode', 'outlineWidthFactor', 'outlineColorFactor', 'outlineLightingMixFactor'):
            toon.pop(k, None)
        return
    if name == 'WorkwearSkin':
        w, c = .00070, '#78453b'
    elif name == 'Face':
        w, c = .00090, '#864e41'
    elif name == 'Auricles':
        w, c = .00100, '#6e3d33'
    elif name in hair:
        w, c = (.00086, '#46414d') if actor == 'abao' else (.00092, '#401b2a')
    elif name in ('Hoops', 'GoldStuds', 'TriangleClip', 'Buckle', 'BeltBuckle'):
        w, c = .00068, '#6e4c23'
    elif name in light_cloth:
        w, c = .00110, '#5a5056'
    else:
        w, c = .00108, '#231c28'
    toon.update(outlineWidthMode='worldCoordinates',
                outlineWidthFactor=round(w*.58*height, 6),
                outlineColorFactor=lin(c).tolist(), outlineLightingMixFactor=0)


def _paint_woman_face(points, actor):
    from tall_face import _png
    x, y, z = (points*1000).T
    u = np.where(z > 0, .5 + x/400, .5 + np.sign(x)*.495)
    uv = np.column_stack((u, (1004-y)/400))
    vg, ug = np.mgrid[0:256, 0:256] + .5
    px = np.abs(400*ug/256 - 200)
    py = 1004 - 400*vg/256
    bx = 100 if actor == 'mswei' else 99
    blush = np.exp(-((px-bx)/42)**2 - ((py-734)/23)**2)
    core = np.exp(-((px-(bx-2))/22)**2 - ((py-733)/12)**2)
    under_eye = np.exp(-((px-74)/44)**2 - ((py-758)/10)**2)
    orbit = np.exp(-((px-74)/49)**2 - ((py-814)/20)**2)
    nose = np.exp(-(px/14)**2 - ((py-744)/9)**2)
    hairline = np.clip((py-892)/86, 0, 1)**1.35
    chin = np.exp(-(px/34)**2 - ((py-640)/18)**2)
    strength = .82 if actor == 'mswei' else .76
    shade = np.ones((256, 256, 3))
    shade -= strength*(blush[..., None]*[.01, .26, .21] + core[..., None]*[.0, .11, .09])
    shade -= under_eye[..., None]*[.01, .06, .05]
    shade -= orbit[..., None]*[.04, .10, .09]
    shade -= nose[..., None]*[.02, .12, .11]
    shade -= hairline[..., None]*[.06, .12, .13]
    shade -= chin[..., None]*[.01, .06, .05]
    return uv, _png(shade)


def _paint_woman_iris(actor):
    from tall_face import _png
    t = np.linspace(0, 1, 9)[:, None]
    gx = np.sin(np.linspace(-1.56, 1.56, 29))
    gy = (1-2*t)*np.sqrt(1-gx*gx)
    uv = np.vstack((
        np.column_stack((np.tile(gx, len(t)), gy.ravel()))*.475+.5,
        np.column_stack((np.tile(-gx, len(t)), gy.ravel()))*.475+.5,
    ))
    iy, ix = (np.mgrid[0:256, 0:256]+.5-128)/(256*.475)
    r = np.sqrt(ix*ix + iy*iy)
    theta = np.arctan2(iy, ix)
    if actor == 'mswei':
        outer, upper, mid, rim, glow = (
            np.array([.026,.010,.016]), np.array([.042,.015,.024]),
            np.array([.220,.068,.098]), np.array([.720,.260,.310]),
            np.array([.980,.580,.540]))
    else:
        outer, upper, mid, rim, glow = (
            np.array([.022,.018,.024]), np.array([.036,.028,.036]),
            np.array([.170,.128,.138]), np.array([.580,.430,.300]),
            np.array([.940,.810,.610]))
    fibers = .5 + .5*np.sin(theta*26 + .6*np.sin(theta*5))
    body = mid*(1-.24*fibers[..., None])
    vert = np.clip((iy+.05)/.90, 0, 1)
    body = upper*(1-vert[..., None]) + body*vert[..., None]
    crescent = np.clip((iy-.14)/.60, 0, 1)**1.55 * np.clip((.90-r)*7, 0, 1)
    inner_glow = np.exp(-((ix)/.50)**2 - ((iy-.56)/.23)**2)
    iris = body*(1-crescent[..., None]) + rim*crescent[..., None]
    iris = iris*(1-.58*inner_glow[..., None]) + glow*(.58*inner_glow[..., None])
    ring = np.clip((r-.77)/.18, 0, 1)**1.3
    col = iris*(1-ring[..., None]) + outer*ring[..., None]
    pr = np.sqrt((ix/.39)**2 + ((iy+.03)/.47)**2)
    pupil = np.clip((1.0-pr)*7, 0, 1)
    col = col*(1-pupil[..., None]) + np.array([.014,.008,.012])*pupil[..., None]
    lid = np.clip((-iy-.05)/.42, 0, 1)**1.25
    col *= (1 - .52*lid[..., None])
    c1 = np.clip((1 - np.sqrt(((ix+.31)/.22)**2 + ((iy+.33)/.20)**2))*8, 0, 1)
    c2 = np.clip((1 - np.sqrt(((ix-.29)/.10)**2 + ((iy-.27)/.10)**2))*8, 0, 1)
    c3 = np.clip((1 - np.sqrt(((ix-.15)/.15)**2 + ((iy-.55)/.05)**2))*6, 0, 1)*.50
    col = col + (1-col)*np.clip(c1 + .90*c2 + c3, 0, 1)[..., None]
    return uv, _png(col)


def build_actor(actor, tall=False):
    avatar = Avatar(actor, tall)
    if actor == 'hayama':
        build_body(avatar.add)
        build_head(avatar.add)
    elif actor in BOYS:
        from boys import build_character
        build_character(avatar.add, actor)
    else:
        # Avatar validates the module name against the fixed cast above.
        build = importlib.import_module(actor).build_character
        if actor in ('mswei', 'abao', 'zhengwei', 'xiaomi'):
            build(avatar.add, tall=tall)
        else:
            build(avatar.add)
    return avatar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--actor", choices=CAST, default='hayama')
    parser.add_argument("--style", choices=('q','tall'), default='q')
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    tall = args.style == 'tall'
    args.output = args.output or ROOT / 'models' / (args.actor+('-tall' if tall else '')+'.vrm')
    avatar = build_actor(args.actor, tall)
    raw = avatar.serialize()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(raw)
    print(f"{args.output}: {len(raw)} bytes, {len(avatar.parts)} meshes, {len(avatar.joints)} bones, "
          f"expressions {', '.join(avatar.binds)}")


if __name__ == "__main__":
    main()
