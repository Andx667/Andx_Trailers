"""Export of the trailer 1.5 t for the game: chassis with skeleton, body, boards, warning boards, lamps, wrecks. Uses game_export.py.
Run after t15.py: blender -b --factory-startup model/t15.blend -P model/export_t15.py   -> export/t15_export.blend, bake that one next (-- t15).
The rest pose is the one on the road: support wheel wound in and folded back along the drawbar, rear supports up. The signal of the coupling script turns them down. v_wheel_l02 and r02 are small rollers at the support wheel that nobody sees: the engine wants something to stand on. l03 and r03 hang in the air at the rear supports and catch the trailer on a slope"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_export import *
from bodies import FLAPS
K = 'T15_'; part = lambda n: O[n]['part']
for n, me in MESH.items():      # sheets and camouflage: only the body and the boxes behind the wheels carry the pattern
    s = 'T15' if part(n) in ('chassis', 'warning', 'wheel') else 'T15Bed'
    for i, m in enumerate(list(me.materials)):
        k = ('Paint' if s == 'T15Bed' or n.startswith('Locker') else 'Plain') if m.name == 'Paint_Green' else m.name
        if not PICTURE.match(k): me.materials[i] = material(f'{k}@{s}')
(tx0, tx1), _, (z0, z1) = bb('Tyre_R1'); TX, RADIUS = round((tx0 + tx1) / 2, 3), .51; WY = P['axle'].y; SKID = .112; UP = .36; YAW = -20.2; FOLD = 86; LIFT = .10
OUT = r'Support_(Inner|Fork|Yoke|Tyre|Rim|Axle)'      # wound out of the tube by the crank, wound in on the road
FORE = T(P['support']) @ Matrix.Rotation(math.radians(YAW), 4, 'Z'); BACK = FORE @ Matrix.Rotation(math.radians(-FOLD), 4, 'X') @ FORE.inverted()
for n in MESH:
    if n.startswith('Support_'): MESH[n].transform(BACK @ T((0, 0, LIFT * bool(re.match(OUT, n)))))
    if re.match(r'Leg_(?!Sleeve)', n): MESH[n].transform(T((0, 0, UP)))
BONES = [('v_root', None, Matrix()), ('v_body', 'v_root', T((0, 0, 1))), ('v_support', 'v_body', FORE), *((f'v_support_{n}', 'v_support', BACK @ T((P['support'].x, P['support'].y, z))) for n, z in (('crank', 1.155), ('wheel', .30))), ('v_legs', 'v_body', T(P['legs']))] + [('v_' + n, 'v_body', T(P[n])) for n in ('warning', 'board_l', 'board_r', 'board_rear')] + [('v_' + n, 'v_body', T(p)) for n, p in FLAPS.items()]      # flaps of all bodies hang on the chassis: only its bones move
FEET = (round(P['legs'].y, 3), SKID + .16)      # rollers for the two rear supports: 11 cm above the ground with the spring let out by 5, 3 to 4 of them left behind the higher KAT1
for i, y, r, x in ((1, WY, RADIUS, TX), (2, P['support'].y, SKID, .36), (3, *FEET, .80)):
    for s, side in ((-1, 'l'), (1, 'r')): m = T((s * x, y, r)); BONES += [(f'v_suspension_{side}0{i}', 'v_body', m), (f'v_wheel_{side}0{i}', f'v_suspension_{side}0{i}', m)]
bone = lambda n: 'v_support_crank' if n == 'Support_Crank' else 'v_support_wheel' if re.match(OUT, n) else 'v_support' if n.startswith('Support_') else 'v_legs' if re.match(r'Leg_(?!Sleeve)', n) else 'v_body'
by = {}; [by.setdefault(part(n), []).append(n) for n in MESH]
BOX = lambda *ns: [(min(bb(n)[i][0] for n in ns), max(bb(n)[i][1] for n in ns)) for i in range(3)]
# ---- chassis
C = coll(K + 'Chassis'); A = armature(K + 'Chassis', C, BONES)
for k in range(LEVELS): lod(K + 'Chassis', by['chassis'], k, C, A, of=bone)
SOLID = {'Frame': ((-1.16, 1.16), (-1.42, 1.02), (1.08, 1.235)), 'Locker_L': bb('Locker_L'), 'Locker_R': bb('Locker_R'), 'Neck': ((-.13, .13), (1.85, 2.72), (.85, 1.0)), 'Beam_Cross': ((-.42, .42), (1.08, 1.72), (.86, .99))}
for n, r in SOLID.items(): cube('UCX_' + n, *r, C, 'Vehicle', arm=A); cube('UCX_FG_' + n, *r, C, 'FireGeo', arm=A)
for s in 'LR':
    for pre, u in (('UCX_', 'Vehicle'), ('UCX_FG_', 'FireGeo')): collider(f'{pre}Beam_{s}', hull(raw([f'Bar_Beam_{s}'])), C, u, arm=A)
    for k, q in enumerate((((WY - .540, 1.190), (WY - .780, .690)), ((WY + .470, 1.190), (WY + .735, .690)))):      # sloped plates of 4 mm: 6 cm towards the wheel, hull() joins what is closer than 5
        b = bmesh.new(); [b.verts.new(((-1 if s == 'L' else 1) * x, y + d, z)) for x in (.80, 1.15) for y, z in q for d in (0, .06 if k == 0 else -.06)]
        collider(f'UCX_FG_Guard_{s}{k}', hull(b), C, 'FireGeo', arm=A)
    cube(f'UCX_FG_Arm_{s}', *bb(f'Rear_Arm_{s}'), C, 'FireGeo', arm=A); cube(f'UCX_FG_Leg_{s}', *bb(f'Leg_{s}'), C, 'FireGeo', arm=A, b='v_legs')
for n, r in (('Bar', bb('Rear_Bar')), ('Axle', bb('Axle_Beam')), ('Rack', bb('Rack')), ('Tank', bb('Air_Tank'))): cube('UCX_FG_' + n, *r, C, 'FireGeo', arm=A)
collider('UCX_FG_Spare', hull(raw(['Spare_Tyre'])), C, 'FireGeo', TYRE, A); collider('UCX_FG_Support', hull(raw(['Support_Tube', 'Support_Tyre'])), C, 'FireGeo', arm=A, b='v_support')
for s, side in ((-1, 'l'), (1, 'r')): cube(f'UCX_MT_wheel_{side}01', (s * TX - .16, s * TX + .16), (WY - .4, WY + .4), (.02, 1.0), C, 'MineTrigger', 'rubber_tire_8F1BCCA995D7FA4B', A)
for n, p in (('eye', 'eye'), ('COM_Trailer', 'com')): point(n, P[p], C, A)
save(C)
# ---- body: floor, front wall and posts; the boards bring colliders of their own
(bx, by_, _), floor = BOX('Bed_Frame'), P['floor'].z; top = bb('Bed_Front_Panel')[2][1]; FLAT = {'Floor': (bx, by_, (1.242, floor)), 'Front': (bx, (bb('Bed_Front_Panel')[1][0], by_[1]), (floor, top)), **{'Post_' + s: (tuple(sorted((k * .98, k * 1.125))), (by_[0], by_[0] + .145), (floor, top)) for s, k in (('L', -1), ('R', 1))}}
C = coll(K + 'Body_Flatbed')
for k in range(LEVELS): lod(K + 'Body_Flatbed', by['bed'], k, C)
def flat(C, d=0, more=()):
    for n, (x, y, z) in [*FLAT.items(), *more]: z = (z[0] + d, z[1] + d); cube('UCX_' + n, x, y, z, C, 'Vehicle'); cube('UCX_FG_' + n, x, y, z, C, 'FireGeo')


flat(C); save(C)
# ---- wheel: the nearest level with the close-up parts, behind it the plain ones
C = coll(K + 'Wheel'); inv = T((-TX, -WY, -RADIUS)); near = [n for n in by['wheel'] if 'coarse' not in O[n]]; far = [n for n in by['wheel'] if 'fine' not in O[n]]
lod(K + 'Wheel', near, 0, C, inv=inv)
for k in range(LEVELS - 1): lod(K + 'Wheel', far, k + 1, C, inv=inv, as_=k)
for n, u in (('VC', 'VehicleComplex'), ('FG', 'FireGeo')): collider(f'UCX_{n}_Wheel', hull(raw(['Tyre_R1'], inv)), C, u, TYRE)
save(C)
# ---- boards and warning boards, origin = hinge
LEAVES = {'board_l': 'Board_L', 'board_r': 'Board_R', 'board_rear': 'Gate', 'warning': 'Warning'}; inset = lambda r, *d: [(a + e, b - e) for (a, b), e in zip(r, d)]
# the warning boards come and go while playing, so they have no colliders and are not part of the wreck
LEAF = {'board_l': [inset(bb('Board_L_Panel'), 0, .02, .03)], 'board_r': [inset(bb('Board_R_Panel'), 0, .02, .03)], 'board_rear': [inset(bb('Gate_Panel'), .02, 0, .03)]}
for p, n in LEAVES.items():
    C = coll(K + n); inv = T(-P[p])
    for k in range(LEVELS): lod(K + n, by[p], k, C, inv=inv)
    for i, r in enumerate(LEAF.get(p, ())):
        r = [tuple(a - P[p][j] for a in q) for j, q in enumerate(r)]; cube(f'UCX_FG_Leaf_{i}', *r, C, 'FireGeo'); cube(f'UCX_Leaf_{i}', *r, C, 'Vehicle')
    save(C, lift=P[p].z)
# ---- lamps: thin shells over the lenses, as on the truck
for s in 'LR':
    for n, q in (('Indicator_R', 'Rear_Indicator_'), ('Rear_', 'Rear_Tail_'), ('Brake_', 'Rear_Brake_')):
        name = f'{K}Light_{n}{s}'; C = coll(name); b = raw([q + s]); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.normal_update()
        for v in b.verts: v.co += v.normal * .0015
        bmesh.ops.triangulate(b, faces=b.faces); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(material('Glow_' + O[q + s].data.materials[0].name)); me.uv_layers.new(name='UV_Metres'); C.objects.link(O.new(name + '_LOD0', me)); r = bb(q + s); mid = [round((a + b) / 2, 3) for a, b in r]
        cube('UCX_FG_Light', *r, C, 'FireGeo', LENS); point('interaction_point', mid, C); save(C, 'Lights'); MAN[name]['centre'] = mid
# ---- burnt: on the rims, a little lopsided, without tyres, lamps and small parts
GONE = re.compile(r'Tyre|Tread|Spare|^Mark_|Lamp|Lens|Reflector|Rear_(Tail|Brake|Indicator)|^Marker|^Fog|Number|Hose|Cap|Flap|Label|Bolts|Nuts|Screws|Seams|Ring|Holes|Chain|Hinges|Valve|Convoy|Warn_(Yellow|Red|Rivets)|Floor|^Pipe')
rim = (bb('Rim_R1')[2][1] - bb('Rim_R1')[2][0]) / 2; d = rim - RADIUS; DN = T((0, 0, d)) @ Matrix.Rotation(math.radians(1.2), 4, 'Y')
for n in [n for n in by['wheel'] if re.match('Rim|Hub', n) and 'fine' not in O[n]]: me = MESH[n].copy(); me.transform(T((0, WY, 0)) @ Matrix.Rotation(math.pi, 4, 'Z') @ T((0, -WY, 0))); O.new(n + '_Left', me)['part'] = 'wheel'; MESH[n + '_Left'] = me; by['wheel'].append(n + '_Left')
by['wheel'] = [n for n in by['wheel'] if 'fine' not in O[n]]
burnt = lambda *k: [n for q in k for n in by[q] if not GONE.search(n) and Vector(b - a for a, b in bb(n)).length > .12]
for name, k in ((K + 'Wreck', ('chassis', 'wheel')), (K + 'Body_Flatbed_Wreck', ('bed', 'board_l', 'board_r', 'board_rear'))):
    C = coll(name)
    for i in range(1, LEVELS): lod(name, burnt(*k), i - 1, C, inv=DN, only='Wreck_Burnt', as_=i)
    if name.endswith('_Flatbed_Wreck'): flat(C, d, [('Leaf_' + p, LEAF[p][0]) for p in LEAF])
    else:
        for n, (x, y, z) in {**SOLID, 'Axle': ((-1.08, 1.08), (WY - .25, WY + .25), (-d, rim * 2 - d))}.items(): cube('UCX_' + n, x, y, (z[0] + d, z[1] + d), C, 'Vehicle'); cube('UCX_FG_' + n, x, y, (z[0] + d, z[1] + d), C, 'FireGeo')
    save(C)
v3 = lambda v: [round(q, 4) for q in v]
MAN['t15'] = {'eye': v3(P['eye']), 'support': v3(P['support']), 'skid': SKID, 'feet': FEET, 'track': TX, 'axle': WY, 'radius': RADIUS, 'floor': round(floor, 3), 'rear': round(by_[0], 3), 'up': UP, 'fold': FOLD, 'lift': LIFT, 'wreck': [round(d, 4), 1.2]}
MAN['lift'] = {K + 'Wheel': RADIUS, **{K + n: round(P[p].z, 4) for p, n in LEAVES.items()}}; MAN['places'] = {K + n: v3(P[p]) for p, n in LEAVES.items()}
manifest.merge(MAN, ('lift', 'places')); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', 't15_export.blend'), compress=False); print('EXPORT DONE')
