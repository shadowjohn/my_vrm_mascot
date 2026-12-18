import bpy, math
from mathutils import Vector

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

def mat(name, rgb, rough=0.75, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*(c**2.2 for c in rgb), 1)
    bsdf.inputs['Roughness'].default_value = rough
    if alpha < 1:
        bsdf.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'DITHERED'
    return m

ORANGE = mat('fur_orange', (0.976, 0.451, 0.086))
WHITE  = mat('fur_white', (1, 1, 1))
BLACK  = mat('black', (0.05, 0.05, 0.07))
NAVY   = mat('jumpsuit_navy', (0.055, 0.13, 0.26))
STRIPE = mat('stripe_lightblue', (0.55, 0.82, 0.96))
TEAL   = mat('visor_teal', (0.1, 0.85, 0.78), rough=0.15, alpha=0.5)
RED    = mat('mouth_red', (0.72, 0.05, 0.08))
PINK   = mat('tongue_pink', (0.98, 0.45, 0.5))

parts = []  # (obj, bone_name)
def add(obj, material, bone):
    if material: obj.data.materials.append(material)
    parts.append((obj, bone))
    return obj

def sphere(name, loc, scale, material, bone):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=24, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    return add(o, material, bone)

def cone(name, loc, r1, r2, depth, scale, rot, material, bone):
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    return add(o, material, bone)

def capsule(name, loc, radius, length, rot, material, bone):
    # cylinder + end spheres merged visually (separate objects ok)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=length, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth()
    add(o, material, bone)
    d = Vector((0, 0, length/2))
    from mathutils import Euler
    d.rotate(Euler(rot))
    sphere(name+'_a', Vector(loc)+d, (radius,)*3, material, bone)
    sphere(name+'_b', Vector(loc)-d, (radius,)*3, material, bone)
    return o

def torus(name, loc, major, minor, rot, material, bone, scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
        major_segments=32, minor_segments=12, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    return add(o, material, bone)

# ---------- HEAD ----------
sphere('head', (0, 0, 0.88), (0.30, 0.27, 0.285), ORANGE, 'head')
# white muzzle / cheeks
sphere('muzzle', (0, -0.20, 0.76), (0.17, 0.13, 0.13), WHITE, 'head')
sphere('cheek_l', (0.20, -0.13, 0.78), (0.13, 0.11, 0.14), WHITE, 'head')
sphere('cheek_r', (-0.20, -0.13, 0.78), (0.13, 0.11, 0.14), WHITE, 'head')
sphere('chin', (0, -0.16, 0.68), (0.15, 0.11, 0.10), WHITE, 'head')
# ears
for s, sx in (('l', 1), ('r', -1)):
    tilt = math.radians(-14*sx)
    cone(f'ear_{s}', (0.17*sx, 0.02, 1.22), 0.13, 0.012, 0.34, (1, 0.62, 1), (0, tilt, 0), ORANGE, 'head')
    cone(f'ear_inner_{s}', (0.175*sx, -0.045, 1.20), 0.075, 0.008, 0.26, (1, 0.35, 1), (0, tilt, 0), WHITE, 'head')
    cone(f'ear_tip_{s}', (0.205*sx, 0.02, 1.335), 0.045, 0.010, 0.12, (1, 0.55, 1), (0, tilt, 0), BLACK, 'head')
# visor: curved band from cylinder segment
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.315, depth=0.17, location=(0, 0.01, 0.94))
visor = bpy.context.object; visor.name = 'visor'
# keep only front arc by deleting back faces
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
me = visor.data
import bmesh
bm = bmesh.new(); bm.from_mesh(me)
kill = [f for f in bm.faces if f.calc_center_median().y > 0.02]
bmesh.ops.delete(bm, geom=kill, context='FACES')
bm.to_mesh(me); bm.free()
visor.scale = (1.02, 0.94, 1)
bpy.ops.object.transform_apply(scale=True)
sol = visor.modifiers.new('solid', 'SOLIDIFY'); sol.thickness = 0.012
bpy.ops.object.modifier_apply(modifier='solid')
bpy.ops.object.shade_smooth()
add(visor, TEAL, 'head')
# visor side pods
sphere('visor_pod_l', (0.315, -0.02, 0.94), (0.045, 0.07, 0.085), TEAL, 'head')
sphere('visor_pod_r', (-0.315, -0.02, 0.94), (0.045, 0.07, 0.085), TEAL, 'head')
# eyes (happy arcs approximated by flattened dark spheres), nose, mouth
sphere('eye_l', (0.115, -0.255, 0.93), (0.045, 0.02, 0.055), BLACK, 'head')
sphere('eye_r', (-0.115, -0.255, 0.93), (0.045, 0.02, 0.055), BLACK, 'head')
sphere('nose', (0, -0.315, 0.845), (0.035, 0.025, 0.028), BLACK, 'head')
sphere('mouth', (0, -0.30, 0.72), (0.09, 0.05, 0.07), RED, 'head')
sphere('tongue', (0, -0.325, 0.695), (0.05, 0.03, 0.032), PINK, 'head')

# ---------- BODY ----------
sphere('torso', (0, 0, 0.47), (0.215, 0.175, 0.24), NAVY, 'chest')
sphere('hips_mesh', (0, 0, 0.33), (0.20, 0.165, 0.15), NAVY, 'hips')
sphere('belly', (0, -0.10, 0.44), (0.16, 0.10, 0.18), NAVY, 'spine')
# zipper line
capsule('zipper', (0, -0.185, 0.50), 0.012, 0.26, (0, 0, 0), STRIPE, 'chest')

# arms T-pose horizontal
for s, sx in (('l', 1), ('r', -1)):
    capsule(f'upperarm_{s}', (0.30*sx, 0, 0.60), 0.075, 0.16, (0, math.radians(90), 0), NAVY, f'{ "left" if sx>0 else "right"}UpperArm')
    torus(f'sleeve_stripe_{s}', (0.385*sx, 0, 0.60), 0.078, 0.016, (0, math.radians(90), 0), STRIPE, f'{"left" if sx>0 else "right"}LowerArm')
    capsule(f'forearm_{s}', (0.45*sx, 0, 0.60), 0.065, 0.12, (0, math.radians(90), 0), NAVY, f'{"left" if sx>0 else "right"}LowerArm')
    sphere(f'paw_{s}', (0.545*sx, 0, 0.60), (0.075, 0.07, 0.08), ORANGE, f'{"left" if sx>0 else "right"}Hand')

# legs + feet
for s, sx in (('l', 1), ('r', -1)):
    capsule(f'leg_{s}', (0.105*sx, 0, 0.20), 0.085, 0.16, (0, 0, 0), NAVY, f'{"left" if sx>0 else "right"}UpperLeg')
    torus(f'leg_stripe_{s}', (0.105*sx, 0, 0.115), 0.088, 0.015, (0, 0, 0), STRIPE, f'{"left" if sx>0 else "right"}LowerLeg')
    sphere(f'foot_{s}', (0.105*sx, -0.045, 0.045), (0.085, 0.115, 0.05), ORANGE, f'{"left" if sx>0 else "right"}Foot')

# tail: curved stack of spheres behind, white tip
tail_pts = [(0, 0.16, 0.30, 0.11), (0, 0.30, 0.34, 0.145), (0, 0.40, 0.46, 0.16),
            (0, 0.44, 0.62, 0.155), (0, 0.42, 0.78, 0.13)]
for i, (x, y, z, r) in enumerate(tail_pts):
    sphere(f'tail_{i}', (x, y, z), (r, r, r*1.15), ORANGE, 'tail')
sphere('tail_tip', (0, 0.40, 0.92), (0.105, 0.105, 0.13), WHITE, 'tail')

# ---------- ARMATURE ----------
bpy.ops.object.armature_add(location=(0, 0, 0))
arm = bpy.context.object; arm.name = 'Armature'
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
for b in list(eb): eb.remove(b)
def bone(name, head, tail, parent=None):
    b = eb.new(name); b.head = head; b.tail = tail
    if parent: b.parent = eb[parent]
    return b
bone('hips', (0, 0, 0.36), (0, 0, 0.46))
bone('spine', (0, 0, 0.46), (0, 0, 0.56), 'hips')
bone('chest', (0, 0, 0.56), (0, 0, 0.68), 'spine')
bone('neck', (0, 0, 0.68), (0, 0, 0.76), 'chest')
bone('head', (0, 0, 0.76), (0, 0, 1.05), 'neck')
for side, sx in (('left', 1), ('right', -1)):
    bone(f'{side}Shoulder', (0.10*sx, 0, 0.62), (0.22*sx, 0, 0.60), 'chest')
    bone(f'{side}UpperArm', (0.22*sx, 0, 0.60), (0.40*sx, 0, 0.60), f'{side}Shoulder')
    bone(f'{side}LowerArm', (0.40*sx, 0, 0.60), (0.52*sx, 0, 0.60), f'{side}UpperArm')
    bone(f'{side}Hand', (0.52*sx, 0, 0.60), (0.60*sx, 0, 0.60), f'{side}LowerArm')
    bone(f'{side}UpperLeg', (0.105*sx, 0, 0.32), (0.105*sx, 0, 0.18), 'hips')
    bone(f'{side}LowerLeg', (0.105*sx, 0, 0.18), (0.105*sx, 0, 0.07), f'{side}UpperLeg')
    bone(f'{side}Foot', (0.105*sx, 0, 0.07), (0.105*sx, -0.10, 0.03), f'{side}LowerLeg')
bone('tail', (0, 0.14, 0.32), (0, 0.40, 0.85), 'hips')
bpy.ops.object.mode_set(mode='OBJECT')

# rigid skinning
for obj, bone_name in parts:
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(range(len(obj.data.vertices)), 1.0, 'REPLACE')
    mod = obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    obj.parent = arm

bpy.ops.object.select_all(action='DESELECT')
for obj, _ in parts: obj.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath='/home/hatch/workspace/vrm-cast/feite/feite.glb',
    export_format='GLB', export_yup=True, use_selection=True)
print('EXPORTED feite.glb parts=', len(parts))
