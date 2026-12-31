"""Export of the water trailer for the game: body, what is inside, two doors, dome lid, wreck. The chassis comes from export_t15.py, which has to run first: it writes how far the wreck sinks.
Run after water.py: blender -b --factory-startup model/water.blend -P model/export_water.py   -> export/wtr_export.blend, bake that one next (-- wtr)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_export import *
from bodies import WTR
K = 'WTR_'; by = {}; [by.setdefault(O[n]['part'], []).append(n) for n in MESH]
for n, me in MESH.items():      # camouflage on the outside [336 to 345], the lockers are plain green inside
    inside = O[n]['part'] == 'inside' or n.startswith('Lid_Lining')
    for i, m in enumerate(list(me.materials)):
        k = ('Plain' if inside or n.startswith('Sub_') else 'Paint') if m.name == 'Paint_Green' else m.name
        if not PICTURE.match(k): me.materials[i] = material(f"{k}@{'WTRIn' if inside else 'WTR'}")
SOLID = {'Frame': ((-.85, .85), (-1.42, 1.29), (1.236, 1.325)), 'Cabinet': ((-1.014, 1.014), (-1.450, -.705), (1.325, 2.056)), 'Locker': ((-1.078, 1.078), (.899, 1.314), (1.325, 1.715)), 'Step': ((-1.075, 1.075), (.770, 1.160), (1.740, 1.822)),
         'Tank_Low': ((-.80, .80), (-.68, .69), (1.42, 1.60)), 'Tank': ((-.90, .90), (-.70, .71), (1.60, 1.99)), 'Tank_High': ((-.78, .78), (-.68, .69), (1.99, 2.14)), 'Tank_Top': ((-.45, .45), (-.68, .69), (2.14, 2.235)),
         'Saddle_L': ((-.94, -.60), (-.51, .52), (1.32, 1.60)), 'Saddle_R': ((.60, .94), (-.51, .52), (1.32, 1.60))}
C = coll(K + 'Body')
for k in range(LEVELS): lod(K + 'Body', by['body'], k, C)
def solid(C, what, d=0):
    for n, (x, y, z) in what.items(): z = (z[0] + d, z[1] + d); cube('UCX_' + n, x, y, z, C, 'Vehicle'); cube('UCX_FG_' + n, x, y, z, C, 'FireGeo')


solid(C, SOLID); save(C)
C = coll(K + 'Inside')      # comes and goes with doors and lid: its colliders are part of the body
for k in range(LEVELS): lod(K + 'Inside', by['inside'], k, C)
save(C)
LEAVES = {'wtr_dl': 'Door_L', 'wtr_dr': 'Door_R', 'wtr_lid': 'Lid'}
for p, n in LEAVES.items():
    C = coll(K + n); inv = T(-P[p])
    for k in range(LEVELS): lod(K + n, by[p], k, C, inv=inv)
    r = [(a - P[p][j], b - P[p][j]) for j, (a, b) in enumerate(bb('Lid_Shell' if p == 'wtr_lid' else f'Door_{p}_Leaf'))]; cube('UCX_FG_Leaf', *r, C, 'FireGeo'); cube('UCX_Leaf', *r, C, 'Vehicle'); save(C, lift=P[p].z)
# ---- burnt: all closed
d, lean = manifest.read()['t15']['wreck']; DN = T((0, 0, d)) @ Matrix.Rotation(math.radians(lean), 4, 'Y'); GONE = re.compile(r'Bolts|Rivets|Rubber|Label|Latch|Plate_|Sign|Teeth|Stripe|Dark|Print'); C = coll(K + 'Body_Wreck'); burnt = [n for p in ('body', *WTR) for n in by[p] if not GONE.search(n)]
for i in range(1, LEVELS): lod(K + 'Body_Wreck', burnt, i - 1, C, inv=DN, only='Wreck_Burnt', as_=i)
solid(C, {n: SOLID[n] for n in ('Cabinet', 'Tank', 'Tank_High', 'Locker')}, d); save(C)
v3 = lambda v: [round(q, 4) for q in v]
MAN['lift'] = {K + n: round(P[p].z, 4) for p, n in LEAVES.items()}; MAN['places'] = {K + n: v3(P[p]) for p, n in LEAVES.items()}
manifest.merge(MAN, ('lift', 'places')); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', 'wtr_export.blend'), compress=False); print('EXPORT DONE')
