"""Test trailer with a turntable: boxes and bones, no surfaces. Never published.

blender -b --factory-startup -P experiments/turntable/model.py      -> addon/Assets/TurntableTest/TT_Chassis.fbx, manifest.json
Sizes of the 7 t trailer, estimates, see model/TURNTABLE.md. x right, y ahead, z up; origin between the axles, on the ground."""
import bpy, json, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
OUT = os.path.join(HERE, 'addon', 'Assets', 'TurntableTest'); os.makedirs(OUT, exist_ok=True)
T, NAME = Matrix.Translation, 'TT_Chassis'
WHEELBASE, TRACK, RADIUS = 4.05, 2.0, .51                  # wheel of the 1.5 t trailer
HEIGHT, HINGE, DRAWBAR = .90, .90, 3.45                    # drawbar: height of its hinge, from the middle of the turntable to hinge and eye
FRONT, REAR = WHEELBASE / 2, -WHEELBASE / 2; EYE = FRONT + DRAWBAR
METAL = 'metal_1mm_BF7032579F3C450F'
bpy.ops.wm.read_factory_settings(use_empty=True); O = bpy.data.objects; C = bpy.data.collections.new(NAME); bpy.context.scene.collection.children.link(C)
material = lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n)
# ---- bones: the kingpin axis of the prefab is v_turntable, upright in the middle of the turntable
BONES = [('v_root', None, (0, 0, 0)), ('v_body', 'v_root', (0, 0, 1)), ('v_turntable', 'v_body', (0, FRONT, HEIGHT)), ('v_drawbar', 'v_turntable', (0, FRONT + HINGE, HEIGHT))]
for i, y, parent in ((1, FRONT, 'v_turntable'), (2, REAR, 'v_body')):
    for s, side in ((-1, 'l'), (1, 'r')): p = (s * TRACK / 2, y, RADIUS); BONES += [(f'v_suspension_{side}0{i}', parent, p), (f'v_wheel_{side}0{i}', f'v_suspension_{side}0{i}', p)]
A = O.new(NAME + '_Armature', bpy.data.armatures.new(NAME + '_Skeleton')); C.objects.link(A); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode='EDIT')
for n, parent, p in BONES:
    e = A.data.edit_bones.new(n); e.head = (0, 0, 0); e.tail = (0, .1, 0); e.matrix = T(p); e.length = .1; e.parent = A.data.edit_bones.get(parent) if parent else None
bpy.ops.object.mode_set(mode='OBJECT')
# ---- what one sees: middle and size of every box, angle around the upright axis, bone
reach = EYE - FRONT - HINGE
side = math.hypot(.45, reach - .15); slant = math.degrees(math.atan2(.45, reach - .15))
BOXES = [((0, 0, 1.33), (2.5, 6.25, .14), 0, 'v_body'), ((0, 3.05, 1.65), (2.4, .05, .5), 0, 'v_body'), ((-.45, 0, 1.17), (.1, 6.0, .18), 0, 'v_body'), ((.45, 0, 1.17), (.1, 6.0, .18), 0, 'v_body'),
         ((0, REAR, RADIUS), (TRACK - .3, .12, .12), 0, 'v_body'), ((0, FRONT, 1.03), (1.0, 1.0, .08), 0, 'v_turntable'), ((0, FRONT, RADIUS), (TRACK - .3, .12, .12), 0, 'v_turntable'),
         ((0, FRONT + HINGE / 2, HEIGHT), (.9, HINGE, .08), 0, 'v_turntable'), ((0, EYE - .08, HEIGHT), (.1, .16, .05), 0, 'v_drawbar')]
BOXES += [((s * .225, FRONT + HINGE + (reach - .15) / 2, HEIGHT), (.07, side, .07), s * slant, 'v_drawbar') for s in (-1, 1)]
CORNERS = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]; FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def box(at, size, turn=0): m = T(at) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Diagonal((*size, 1)); return [m @ Vector(c) for c in CORNERS]


def mesh(name, boxes, mat):
    verts, faces = [], []
    for b in boxes: n = len(verts); verts += b; faces += [tuple(n + i for i in f) for f in FACES]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], [t for f in faces for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]); me.materials.append(material(mat)); me.validate(); me.update(); return me


me = mesh(NAME + '_LOD0', [box(at, size, turn) for at, size, turn, _ in BOXES], 'Parts_T15')
for layer in ('UVMap', 'UV_Metres'):
    uv = me.uv_layers.new(name=layer).data
    for p in me.polygons:
        i, j = ((1, 2), (0, 2), (0, 1))[max(range(3), key=lambda q: abs(p.normal[q]))]
        for l, v in zip(p.loop_indices, p.vertices): uv[l].uv = (me.vertices[v].co[i] / 8, me.vertices[v].co[j] / 8)
o = O.new(me.name, me); C.objects.link(o); o.parent = A; o.modifiers.new('Armature', 'ARMATURE').object = A
for n in sorted({b[3] for b in BOXES}): o.vertex_groups.new(name=n).add([8 * k + c for k, b in enumerate(BOXES) if b[3] == n for c in range(8)], 1, 'REPLACE')


def hang(o, bone='v_body'): m = o.matrix_world.copy(); C.objects.link(o); o.parent = A; o.parent_type = 'BONE'; o.parent_bone = bone; bpy.context.view_layer.update(); o.matrix_world = m


# ---- what stops things. The drawbar has none yet: one that moves comes with the real model
for n, at, size in (('Bed', (0, 0, 1.33), (2.5, 6.25, .14)), ('Front', (0, 3.05, 1.65), (2.4, .05, .5)), ('Frame', (0, 0, 1.17), (1.0, 6.0, .18))):
    for pre, usage in (('UCX_', 'Vehicle'), ('UCX_FG_', 'FireGeo')): c = O.new(pre + n, mesh(pre + n, [box(at, size)], METAL)); c['usage'] = usage; hang(c)
for n, at, bone in (('eye', (0, EYE, HEIGHT), 'v_drawbar'), ('COM_Trailer', (0, 0, 1.3), 'v_body')): e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = T(at); hang(e, bone)
bpy.context.view_layer.update(); fbx = os.path.join(OUT, NAME + '.fbx')
bpy.ops.export_scene.fbx(filepath=fbx, collection=NAME, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH', 'OTHER', 'EMPTY', 'ARMATURE'}, use_custom_props=True, add_leaf_bones=False, bake_anim=False)      # as model/game_export.py
r = lambda v: [round(q, 4) for q in v]
json.dump({NAME: {'materials': ['Parts_T15'], 'colliders': {o.name: {'usage': o['usage'], 'materials': [METAL]} for o in C.objects if o.name.startswith('UCX_')}, 'bones': {b.name: r(b.matrix_local.translation) for b in A.data.bones}},
           'size': {'wheelbase': WHEELBASE, 'track': TRACK, 'radius': RADIUS, 'height': HEIGHT, 'hinge': HINGE, 'drawbar': DRAWBAR, 'front': FRONT}}, open(os.path.join(HERE, 'manifest.json'), 'w'), indent=1)
print('EXPORT DONE', fbx, os.path.getsize(fbx))
