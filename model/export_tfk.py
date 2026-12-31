"""Export of the field kitchen TFK 250 for the game: chassis with skeleton and body, walls and corner cloths of the roof, worktops, lids, oven doors, lamps, wreck. Uses game_export.py.
Run after tfk.py: blender -b --factory-startup model/tfk.blend -P model/export_tfk.py   -> export/tfk_export.blend, bake that one next (-- tfk).
The rest pose is the one on the road: roof shut, support wheel wound in and folded back below the front"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_export import *
from bodies import TFK, TFK_FAN
LEAVES = {**TFK, **TFK_FAN}
K = 'TFK_'; part = lambda n: O[n]['part']; by = {}; [by.setdefault(part(n), []).append(n) for n in MESH]
ROOF = re.compile(r'(Wing|Corner|Fan|Roof|Cowl)_'); STEEL = re.compile(r'(Lid|Well|Water|Top|Table|Oven)_|Top$')
for n, me in MESH.items():      # three sheets: roof of cloth, steel of the kitchen, body with chassis and wheel. Camouflage on what one sees from outside
    s = 'TFKRoof' if ROOF.match(n) else 'TFKTop' if STEEL.match(n) else 'TFK'
    for i, m in enumerate(list(me.materials)):
        k = ('Paint' if re.match(r'(Body|Front|Mid|Burner|Low|Oven_[LR]_(Door|Latch|Lever)|Wing_\w_(Cloth|Welt|Flap)|Corner_\w+_0|Fan_\w+_0|Roof_(Cloth|Gable_\w0|Welt)|Cowl_Cap|Loop)', n) else 'Plain') if m.name == 'Paint_Green' else m.name
        if not PICTURE.match(k): me.materials[i] = material(f'{k}@{s}')
(tx0, tx1), _, (z0, z1) = bb('Tyre_R1'); TX, RADIUS, SKID, LIFT, FOLD = round((tx0 + tx1) / 2, 3), .388, .123, .165, 90
OUT = r'Support_(Inner|Fork|Yoke|Tyre|Rim|Axle)'; SP = P['support']; BACK = T(SP) @ Matrix.Rotation(math.radians(-FOLD), 4, 'X') @ T(-SP)
for n in MESH:
    if n.startswith('Support_'): MESH[n].transform(BACK @ T((0, 0, LIFT * bool(re.match(OUT, n)))))
BONES = [('v_root', None, Matrix()), ('v_body', 'v_root', T((0, 0, 1))), ('v_support', 'v_body', BACK @ T(SP)), *((f'v_support_{n}', 'v_support', BACK @ T((SP.x, SP.y, z))) for n, z in (('crank', .860), ('wheel', .30))), ('eye', 'v_body', T(P['eye']))]
BONES += [('v_tfk_' + n, 'v_tfk_wing_' + n[-1] if n.startswith('corner') else 'v_body', T(p)) for n, p in TFK.items()]
FEET = (-.95, SKID + .11)      # rollers for the ground supports: 6 cm above the ground with the spring let out by 5, so that they stay clear behind the higher KAT1
for i, y, r, x in ((1, 0, RADIUS, TX), (2, SP.y, SKID, .36), (3, *FEET, .80)):
    for s, side in ((-1, 'l'), (1, 'r')): m = T((s * x, y, r)); BONES += [(f'v_suspension_{side}0{i}', 'v_body', m), (f'v_wheel_{side}0{i}', f'v_suspension_{side}0{i}', m)]
bone = lambda n: 'v_support_crank' if n == 'Support_Crank' else 'v_support_wheel' if re.match(OUT, n) else 'v_support' if n.startswith('Support_') else 'v_body'
# ---- chassis with body, column and middle of the roof
C = coll(K + 'Chassis'); A = armature(K + 'Chassis', C, BONES)
for k in range(LEVELS): lod(K + 'Chassis', by['chassis'], k, C, A, of=bone)
SOLID = {'Body': ((-1.06, 1.06), (-1.02, 1.00), (.81, .98)), 'Column': ((-.105, .105), (-.083, .083), (.98, 2.45)), 'Bar': ((-.055, .055), (1.955, 2.60), (.852, .96)), **{f'Post_{n}{q}': ((s * 1.018 - .03, s * 1.018 + .03), (e * .955 - .042, e * .955 + .018), (.98, 2.37)) for s, n in ((-1, 'L'), (1, 'R')) for e, q in ((-1, 'A'), (1, 'F'))}}
SHOT = {'Body': ((-1.06, 1.06), (-1.0, .985), (.52, .98)), 'Low_F': ((-1.06, 1.06), (.50, .80), (.37, .52)), 'Low_A': ((-1.06, 1.06), (-.80, -.50), (.37, .52)), 'Fronts_R': bb('Front_Cover_R'), 'Fronts_L': bb('Front_Cover_L'), 'Tube': ((-.05, .05), (.98, 1.60), (.44, .54)), **{n: r for n, r in SOLID.items() if n != 'Body'}}
for n, r in SOLID.items(): cube('UCX_' + n, *r, C, 'Vehicle', arm=A)
for n, r in SHOT.items(): cube('UCX_FG_' + n, *r, C, 'FireGeo', arm=A)
for s, n in ((-1, 'L'), (1, 'R')):
    for pre, u in (('UCX_', 'Vehicle'), ('UCX_FG_', 'FireGeo')):
        b = bmesh.new(); [b.verts.new((x, y, z)) for y in (-1.054, 1.021) for x, z in ((s * 1.096, 2.33), (s * 1.096, 2.392), (0, 2.47), (0, 2.532))]; collider(f'{pre}Roof_{n}', hull(b), C, u, arm=A)
collider('UCX_FG_Arm', hull(raw(['Bar_Arm'])), C, 'FireGeo', arm=A); collider('UCX_FG_Support', hull(raw(['Support_Post', 'Support_Tyre'])), C, 'FireGeo', arm=A, b='v_support')
for s, side in ((-1, 'l'), (1, 'r')): cube(f'UCX_MT_wheel_{side}01', (s * TX - .13, s * TX + .13), (-.33, .33), (.02, .75), C, 'MineTrigger', 'rubber_tire_8F1BCCA995D7FA4B', A)
for n, p in (('eye', 'eye'), ('COM_Trailer', 'com')): point(n, P[p], C, A)
save(C)
# ---- wheel
C = coll(K + 'Wheel'); inv = T((-TX, 0, -RADIUS))
for k in range(LEVELS): lod(K + 'Wheel', by['wheel'], k, C, inv=inv)
for n, u in (('VC', 'VehicleComplex'), ('FG', 'FireGeo')): collider(f'UCX_{n}_Wheel', hull(raw(['Tyre_R1'], inv)), C, u, TYRE)
save(C)
# ---- what moves, origin = hinge. The corner cloths have no colliders
name = lambda p: '_'.join(q.capitalize() if i == 0 else q.upper() for i, q in enumerate(p.split('_')))
for p, o in LEAVES.items():
    C = coll(K + name(p)); inv = T(-Vector(o))
    for k in range(LEVELS): lod(K + name(p), by[p], k, C, inv=inv)
    if not p.startswith(('corner', 'fan')):
        a, b = p.split('_'); B = b.upper() if a != 'lid' else b; main = {'wing': f'Wing_{B}_Frame', 'table': f'Table_{B}', 'lid': f'Lid_{b}_Shell', 'oven': f'Oven_{B}_Door'}[a]; r = [(u - o[j], v - o[j]) for j, (u, v) in enumerate(bb(main))]
        if a == 'wing': j = 0 if b in 'lr' else 1; r[j] = tuple(sorted((0, math.copysign(.045, -o[j])))) ; r[2] = (r[2][0], -.03)
        cube('UCX_FG_Leaf', *r, C, 'FireGeo')
        if a != 'oven': cube('UCX_Leaf', *r, C, 'Vehicle')      # too close to the ground, and the body behind it is solid
    save(C, lift=o[2])
# ---- lamps: thin shells over the lenses
for s in 'LR':
    for n, q in (('Indicator_R', 'Rear_Indicator_'), ('Rear_', 'Rear_Tail_'), ('Brake_', 'Rear_Brake_')):
        nm = f'{K}Light_{n}{s}'; C = coll(nm); b = raw([q + s]); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.normal_update()
        for v in b.verts: v.co += v.normal * .0015
        bmesh.ops.triangulate(b, faces=b.faces); me = bpy.data.meshes.new(nm); b.to_mesh(me); b.free(); me.materials.append(material('Glow_' + O[q + s].data.materials[0].name)); me.uv_layers.new(name='UV_Metres'); C.objects.link(O.new(nm + '_LOD0', me)); r = bb(q + s); mid = [round((a + b_) / 2, 4) for a, b_ in r]
        cube('UCX_FG_Light', *r, C, 'FireGeo', LENS); point('interaction_point', mid, C); save(C, 'Lights'); MAN[nm]['centre'] = mid
# ---- burnt: on the rims, the cloth gone, its frame still shut
GONE = re.compile(r'Tyre|^Mark_|Lamp|Lens|Reflector|Rear_(Tail|Brake|Indicator)|^Marker|^Fog|^Fire|Number|Hose|Label|Bolts|Nuts|Screws|Rivets|Seal|Chain|Spring|Bellows|Knob|Bung|Holes|_(Cloth|Lining|Welt|Straps|Buckles|Flap)|Roof_Gable|Corner_|Fan_')
d = .213 - RADIUS; DN = T((0, 0, d)) @ Matrix.Rotation(math.radians(1.2), 4, 'Y')
for n in [n for n in by['wheel'] if re.match('Rim|Hub_R', n)]: me = MESH[n].copy(); me.transform(Matrix.Rotation(math.pi, 4, 'Z')); O.new(n + '_Left', me)['part'] = 'wheel'; MESH[n + '_Left'] = me; by['wheel'].append(n + '_Left')
burnt = [n for q in ('chassis', 'wheel', *LEAVES) for n in by[q] if not GONE.search(n) and Vector(b - a for a, b in bb(n)).length > .12]; C = coll(K + 'Wreck')
for i in range(1, LEVELS): lod(K + 'Wreck', burnt, i - 1, C, inv=DN, only='Wreck_Burnt', as_=i)
for n, (x, y, z) in {**{q: r for q, r in SOLID.items() if q != 'Body'}, 'Body': SHOT['Body']}.items(): cube('UCX_' + n, x, y, (z[0] + d, z[1] + d), C, 'Vehicle'); cube('UCX_FG_' + n, x, y, (z[0] + d, z[1] + d), C, 'FireGeo')
save(C); v3 = lambda v: [round(q, 4) for q in v]
MAN['tfk'] = {'eye': v3(P['eye']), 'support': v3(SP), 'skid': SKID, 'feet': FEET, 'track': TX, 'axle': 0, 'radius': RADIUS, 'rear': -1.0, 'fold': FOLD, 'lift': LIFT, 'wreck': [round(d, 4), 1.2]}
MAN['lift'] = {K + 'Wheel': RADIUS, **{K + name(p): round(o[2], 4) for p, o in LEAVES.items()}}; MAN['places'] = {K + name(p): v3(o) for p, o in LEAVES.items()}
manifest.merge(MAN, ('lift', 'places')); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', 'tfk_export.blend'), compress=False); print('EXPORT DONE')
