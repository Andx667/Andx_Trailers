"""Export of the fuel pump KPA 800 for the game: body, what is inside, four flaps, wreck. The chassis comes from export_t15.py, which has to run first: it writes how far the wreck sinks.
Run after kpa.py: blender -b --factory-startup model/kpa.blend -P model/export_kpa.py   -> export/kpa_export.blend, bake that one next (-- kpa)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_export import *
from bodies import KPA
K = 'KPA_'; by = {}; [by.setdefault(O[n]['part'], []).append(n) for n in MESH]
for n, me in MESH.items():      # plain green everywhere [307 to 318]
    for i, m in enumerate(list(me.materials)):
        k = 'Plain' if m.name == 'Paint_Green' else m.name
        if not PICTURE.match(k): me.materials[i] = material(f"{k}@{'KPAIn' if O[n]['part'] == 'inside' else 'KPA'}")
(x0, x1), (y0, y1), _ = [(min(bb(n)[i][0] for n in by['body'] if n.startswith('Base')), max(bb(n)[i][1] for n in by['body'] if n.startswith('Base'))) for i in range(3)]; x1 = 1.128; x0 = -x1; y0, y1 = -1.418, 1.028
SOLID = {'Base': ((x0, x1), (y0, y1), (1.245, 1.42)), 'Roof': ((x0, x1), (y0, y1), (2.315, 2.375)), **{f'Post_{s}{t}': (tuple(sorted((k * x1, k * (x1 - .08)))), (a, a + .08) if t == 'A' else (a - .08, a), (1.42, 2.32)) for s, k in (('L', -1), ('R', 1)) for t, a in (('A', y0), ('F', y1))}}
MACHINE = {'Engine': ((-1.04, 1.04), (-1.335, -.43), (1.42, 2.25)), 'Pump': ((-.90, .98), (-.30, .90), (1.42, 1.80))}
C = coll(K + 'Body')
for k in range(LEVELS): lod(K + 'Body', by['body'], k, C)
def solid(C, what, d=0):
    for n, (x, y, z) in what.items(): z = (z[0] + d, z[1] + d); cube('UCX_' + n, x, y, z, C, 'Vehicle'); cube('UCX_FG_' + n, x, y, z, C, 'FireGeo')


solid(C, {**SOLID, **MACHINE}); save(C)
C = coll(K + 'Inside')      # comes and goes with the flaps: its colliders are part of the body
for k in range(LEVELS): lod(K + 'Inside', by['inside'], k, C)
save(C)
LEAVES = {n: 'Flap_' + n[-1].upper() for n in KPA}
for p, n in LEAVES.items():
    C = coll(K + n); inv = T(-P[p])
    for k in range(LEVELS): lod(K + n, by[p], k, C, inv=inv)
    r = [(a - P[p][j], b - P[p][j]) for j, (a, b) in enumerate(bb(f'Flap_{p}_Skin'))]; cube('UCX_FG_Leaf', *r, C, 'FireGeo'); cube('UCX_Leaf', *r, C, 'Vehicle'); save(C, lift=P[p].z)
# ---- burnt: flaps closed
d, lean = manifest.read()['t15']['wreck']; DN = T((0, 0, d)) @ Matrix.Rotation(math.radians(lean), 4, 'Y'); GONE = re.compile(r'Bolts|Lining|Springs|Hooks|Locks'); C = coll(K + 'Body_Wreck'); burnt = [n for p in ('body', *KPA) for n in by[p] if not GONE.search(n)]
for i in range(1, LEVELS): lod(K + 'Body_Wreck', burnt, i - 1, C, inv=DN, only='Wreck_Burnt', as_=i)
solid(C, {'Box': ((x0, x1), (y0, y1), (1.245, 2.37))}, d); save(C)
v3 = lambda v: [round(q, 4) for q in v]; MAN['kpa'] = {n: v3(P[n]) for n in ('panel', 'tank', 'exhaust', 'engine')}
MAN['lift'] = {K + n: round(P[p].z, 4) for p, n in LEAVES.items()}; MAN['places'] = {K + n: v3(P[p]) for p, n in LEAVES.items()}
manifest.merge(MAN, ('lift', 'places')); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', 'kpa_export.blend'), compress=False); print('EXPORT DONE')
