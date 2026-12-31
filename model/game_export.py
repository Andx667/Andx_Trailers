"""What every export for the game needs: reads the open model, writes detail levels, skeletons, colliders and .fbx files, collects the manifest. Taken over from the LKW 2t mil. `from game_export import *` in the script of a trailer"""
import bpy, bmesh, json, math, os, re, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import camo_pattern as CP, manifest
OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Trailers'); os.makedirs(os.path.join(HERE, 'export'), exist_ok=True)
O, sc, T = bpy.data.objects, bpy.context.scene, Matrix.Translation; SRC = list(bpy.data.collections['Trailer'].objects); bpy.context.view_layer.update()
P = {o.name[2:]: o.matrix_world.translation.copy() for o in O if o.type == 'EMPTY' and o.name.startswith('P_')}; MAN = {}; LEVELS = 5; PAINT = 40      # number of the painted parts among the swatches
METAL, TYRE, LENS = 'metal_1mm_BF7032579F3C450F', 'rubber_tire_4mm_min_C2BF4F9689827271', 'glass_4mm_979682359EDD197C'
material = lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n); DG = bpy.context.evaluated_depsgraph_get()
# colours of the parts that are not painted; the order must match WHAT in make_surfaces.py. Names of materials with a picture of their own. What falls away earlier
SWATCH = ('Rubber', 'Dark_Steel', 'Plate_White', 'Light_Blue', 'Lamp', 'Light_Red', 'Light_Orange', 'Chrome', 'Alu', 'Seat', 'Pad', 'Lining', 'Mat_Brown', 'Mat', 'Flap_Blue', 'Button_Yellow', 'Pack', 'Headlining', 'Brass', 'Inside', 'Frame_White', 'Floor_Grey', 'Vinyl_Brown', 'Stretcher_Cloth', 'Blanket', 'Tape_Blue', 'Lever_Orange', 'Extinguisher', 'Blind', 'Emblem_White', 'Mirror_Glass', 'Convoy_Tan', 'Bed_Floor', 'Seat_Foam', 'Strap_Olive', 'Label_White', 'Reflector_Orange', 'Gun_Black', 'Gun_Steel', 'Gun_Brass', '', 'Cooler_Grey', 'Bag_Blue', 'Box_Brown', 'Case_Beige', 'Cover_Green', 'Mint', 'Panel_Brown', 'Kit_Olive', 'Cream', 'Kit_Green', 'Crate_Brown', 'Burlap', 'Signal_Red', 'Drawer_Wood', 'Warn_Yellow', 'Warn_Red')


PICTURE = re.compile(r'(Glass(_Blue|_Orange)?|Dials|Emblem|Net|Number_Plate|Plate_Digit\d|Sign_\w+|Radio|Stencil)$')


INSIDE = re.compile(r'(In_|Room_|Door_In_|Steering_|Needle_)')


def outward(me):
    """turns closed pieces the right way round: mirrored parts come out of the model with their inside to the outside"""
    b = bmesh.new(); b.from_mesh(me); seen, wrong = set(), []
    for f in b.faces:
        if f in seen: continue
        stack, piece, closed = [f], [], True; seen.add(f)
        while stack:
            q = stack.pop(); piece.append(q)
            for e in q.edges:
                closed &= len(e.link_faces) == 2
                for g in e.link_faces:
                    if g not in seen: seen.add(g); stack.append(g)
        if closed and sum(q.verts[0].co.dot(q.verts[i].co.cross(q.verts[i + 1].co)) for q in piece for i in range(1, len(q.verts) - 1)) < -1e-9: wrong += piece
    if wrong: bmesh.ops.reverse_faces(b, faces=wrong); b.to_mesh(me)
    b.free()


def bb(n): return [(min(v.co[i] for v in MESH[n].vertices), max(v.co[i] for v in MESH[n].vertices)) for i in range(3)]


def coll(n): c = bpy.data.collections.new(n); sc.collection.children.link(c); return c


def armature(name, col, bones=None):
    a = O.new(name + '_Armature', bpy.data.armatures.new(name + '_Skeleton')); col.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
    for b, p, m in bones or BONES:
        e = a.data.edit_bones.new(b); e.head = (0, 0, 0); e.tail = (0, .1, 0); e.matrix = m; e.length = .1; e.parent = a.data.edit_bones.get(p) if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); return a


def link(o, col, arm=None, b='v_body'):
    m = o.matrix_world.copy(); col.objects.link(o)
    if arm: o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = b; bpy.context.view_layer.update(); o.matrix_world = m


def join(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); return bpy.context.view_layer.objects.active


def lod(name, parts, k, col, arm=None, inv=Matrix(), only=None, of=None, as_=None):
    """one mesh per detail level: small parts fall away, the rest is thinned out; every part weighted 100 % to its bone. Pictures (Mark_) and wires (_Basket) join after the thinning, which would tear them. as_: thinned out like this level"""
    level, k = k, k if as_ is None else as_
    tmp, marks = [], []; size = lambda n: O[n].get('size', Vector(b - a for a, b in bb(n)).length) * (.6 if k > 1 and INSIDE.match(n) else 1); parts = [n for n in parts if MESH[n].polygons]
    for n in [n for n in parts if size(n) >= (0, .12, .30, .6, 1)[k]] or [max(parts, key=size)]:
        me = MESH[n].copy(); me.transform(inv); o = O.new('tmp', me); col.objects.link(o); (marks if n.startswith('Mark_') or n.endswith('_Basket') else tmp).append(o)
        if arm: o.vertex_groups.new(name=of(n)).add(range(len(me.vertices)), 1, 'REPLACE')
    o = join(tmp); o.name = f'{name}_LOD{level}'; me = o.data; me.name = o.name
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.dissolve_degenerate(b, dist=.0002, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces, ngon_method='EAR_CLIP'); b.to_mesh(me); b.free()
    if k: q = o.modifiers.new('d', 'DECIMATE'); q.ratio = (1, .5, .28, .14, .07)[k]; bpy.ops.object.modifier_apply(modifier='d')
    if marks: o = join([o, *marks]); me = o.data; b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
    drawn = [tuple(q.uv) for q in me.uv_layers['dial'].data] if 'dial' in me.uv_layers else None      # places on pictures
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    for u in ('UVMap', 'UV_Metres'): me.uv_layers.new(name=u)
    u, w = (me.uv_layers[q].data for q in ('UVMap', 'UV_Metres')); sw = me.attributes.new('swatch', 'INT', 'FACE').data; used = [m.name.partition('@') for m in me.materials]; back = inv.inverted(); new = []; final = []
    for p in me.polygons:
        i, j = ((1, 2), (0, 2), (0, 1))[max(range(3), key=lambda q: abs(p.normal[q]))]; m, _, s = used[p.material_index]; at = [me.vertices[c].co for c in p.vertices]; painted = m in ('Paint', 'Plain'); c0 = back @ p.center; pat = CP.OF.get(s, CP.T15); f = CP.place_on(pat, pat.view(c0, p.normal) if m == 'Paint' else 'P', p.normal)
        if not (painted or PICTURE.match(m) or m in SWATCH): raise SystemExit(f'{name}: material {m} has no swatch')
        sw[p.index].value = PAINT if painted else SWATCH.index(m) if m in SWATCH else 0; z = only or (m if PICTURE.match(m) else ('Paint_' if painted else 'Parts_') + s)
        if z not in final: final.append(z)
        new.append(final.index(z))
        for l, c in zip(p.loop_indices, at): u[l].uv = (c[i] / 2.5, c[j] / 2.5) if only else drawn[l] if drawn and PICTURE.match(m) and not m.startswith('Glass') else f(back @ c); w[l].uv = (c[i], c[j])
    me.materials.clear()
    for z in final: me.materials.append(material(z))
    me.polygons.foreach_set('material_index', new); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    if arm: o.parent = arm; o.modifiers.new('Armature', 'ARMATURE').object = arm
    print('LOD', o.name, len(me.polygons), 'tris', final)


def collider(name, me, col, usage, gm=METAL, arm=None, b='v_body'):
    me.materials.clear(); me.materials.append(material(gm)); o = O.new(name, me); link(o, col, arm, b); o['usage'] = usage


def cube(name, x, y, z, col, usage, gm=METAL, arm=None, b='v_body'):
    q = bmesh.new(); bmesh.ops.create_cube(q, size=1, matrix=T([(a[0] + a[1]) / 2 for a in (x, y, z)]) @ Matrix.Diagonal((*(abs(a[1] - a[0]) for a in (x, y, z)), 1))); me = bpy.data.meshes.new(name); q.to_mesh(me); q.free(); collider(name, me, col, usage, gm, arm, b)


def raw(ns, inv=Matrix()):
    b = bmesh.new()
    for n in ns: me = MESH[n].copy(); me.transform(inv); b.from_mesh(me)
    return b


def hull(b, y=(-9, 9), z=(-9, 9)):
    for co, no in (((0, y[0], 0), (0, -1, 0)), ((0, y[1], 0), (0, 1, 0)), ((0, 0, z[0]), (0, 0, -1)), ((0, 0, z[1]), (0, 0, 1))): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    vs = [v.co.copy() for v in b.verts]; b.free(); b = bmesh.new()
    for v in vs: b.verts.new(v)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.05); r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS'); bmesh.ops.dissolve_limit(b, angle_limit=math.radians(4), verts=b.verts, edges=b.edges); vs = [v.co.copy() for v in b.verts]; b.free(); b = bmesh.new(); [b.verts.new(v) for v in vs]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(b, faces=b.faces); me = bpy.data.meshes.new('c'); b.to_mesh(me); b.free(); return me


def tri(b): bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.dissolve_degenerate(b, dist=.0005, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces); me = bpy.data.meshes.new('c'); b.to_mesh(me); b.free(); return me


def point(name, p, col, arm=None, turn=0): e = O.new(name, None); e.empty_display_size = .1; e.matrix_world = T(p) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); link(e, col, arm)


def save(col, folder='', lift=0):
    """lift: height of the model's origin, for parts that hang on a bone"""
    f = os.path.join(OUT, folder, col.name + '.fbx'); os.makedirs(os.path.dirname(f), exist_ok=True); bpy.context.view_layer.update()
    for o in col.all_objects:      # free the plain name for this file
        clean = re.sub(r'\.\d{3}$', '', o.name)
        if clean != o.name:
            if clean in O: O[clean].name = clean + '_used'
            o.name = clean
    bpy.ops.export_scene.fbx(filepath=f, collection=col.name, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH', 'OTHER', 'EMPTY', 'ARMATURE'}, use_custom_props=True, add_leaf_bones=False, bake_anim=False)
    manifest.no_user_name(f); m = MAN[col.name] = {'meshes': {}, 'colliders': {}, 'materials': [], 'points': {}, 'bones': {}}
    for o in sorted(col.all_objects, key=lambda x: x.name):
        if o.type == 'ARMATURE': m['bones'] = {b.name: [round(v, 4) for v in b.matrix_local.translation] for b in o.data.bones}
        elif o.type == 'EMPTY': m['points'][o.name] = [round(v, 4) for v in o.matrix_world.translation]
        elif o.name.startswith('BOXVOL_'): pass
        elif re.match(r'(UCX|UTM)_', o.name): m['colliders'][o.name] = {'usage': o['usage'], 'materials': [s.material.name for s in o.material_slots]}
        else: m['meshes'][o.name] = len(o.data.polygons); m['materials'] = sorted(set(m['materials']) | {s.material.name for s in o.material_slots})
    low = [o.name for o in col.all_objects if o.get('usage') == 'Vehicle' and 'Wreck' not in col.name and min((o.matrix_world @ v.co).z for v in o.data.vertices) + lift < .8]
    if low: raise SystemExit(f'colliders too close to the ground: {low}')
    print('FBX', col.name, round(os.path.getsize(f) / 1e6, 2), 'MB', len(m['colliders']), 'colliders')


MESH = {o.name: bpy.data.meshes.new_from_object(o.evaluated_get(DG)) for o in SRC if o.type == 'MESH'}
for n, me in MESH.items(): me.transform(O[n].matrix_world); outward(me)
