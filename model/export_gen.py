"""Export of the generator 30 kW for the game: body, what is inside, two flaps, two doors, wreck. The chassis comes from export_t15.py, which has to run first: it writes how far the wreck sinks.
Run after gen.py: blender -b --factory-startup model/gen.blend -P model/export_gen.py   -> export/gen_export.blend, bake that one next (-- gen)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from game_export import *
from bodies import GEN
K = 'GEN_'; by = {}; [by.setdefault(O[n]['part'], []).append(n) for n in MESH]
for n, me in MESH.items():      # plain green everywhere [63 to 118]
    for i, m in enumerate(list(me.materials)):
        k = 'Plain' if m.name == 'Paint_Green' else m.name
        if not PICTURE.match(k): me.materials[i] = material(f"{k}@{'GENIn' if O[n]['part'] == 'inside' else 'GEN'}")
x1, y0, y1 = .750, -1.432, .846; x0 = -x1
SOLID = {'Base': ((x0, x1), (y0, y1), (1.235, 1.60)), 'Hood': ((x0, x1), (y0, y1), (1.60, 2.616)), 'Cans_L': ((-.796, -.108), (1.070, 1.430), (1.110, 1.60)), 'Cans_R': ((.108, .796), (1.070, 1.430), (1.110, 1.60))}
C = coll(K + 'Body')
for k in range(LEVELS): lod(K + 'Body', by['body'], k, C)
def solid(C, what, d=0):
    for n, (x, y, z) in what.items(): z = (z[0] + d, z[1] + d); cube('UCX_' + n, x, y, z, C, 'Vehicle'); cube('UCX_FG_' + n, x, y, z, C, 'FireGeo')


solid(C, SOLID); save(C)
C = coll(K + 'Inside')      # comes and goes with the flaps: its colliders are part of the body
for k in range(LEVELS): lod(K + 'Inside', by['inside'], k, C)
save(C)
LEAVES = {'gen_l': 'Flap_L', 'gen_r': 'Flap_R', 'gen_dl': 'Door_L', 'gen_dr': 'Door_R'}
for p, n in LEAVES.items():
    C = coll(K + n); inv = T(-P[p])
    for k in range(LEVELS): lod(K + n, by[p], k, C, inv=inv)
    r = [(a - P[p][j], b - P[p][j]) for j, (a, b) in enumerate(bb(f'Flap_{p}_Skin' if 'd' not in p else f'Door_{p}_Leaf'))]; cube('UCX_FG_Leaf', *r, C, 'FireGeo'); cube('UCX_Leaf', *r, C, 'Vehicle'); save(C, lift=P[p].z)
# ---- burnt: all closed
d, lean = manifest.read()['t15']['wreck']; DN = T((0, 0, d)) @ Matrix.Rotation(math.radians(lean), 4, 'Y'); GONE = re.compile(r'Bolts|Lining|Spring|Hooks|Lock|Latch|Pane|Rubber|Sign|Text|Print|Dial|Panel_[YBSK]|Hose|Can_|Rack_Bar|Lines'); C = coll(K + 'Body_Wreck'); burnt = [n for p in ('body', *GEN) for n in by[p] if not GONE.search(n)]
for i in range(1, LEVELS): lod(K + 'Body_Wreck', burnt, i - 1, C, inv=DN, only='Wreck_Burnt', as_=i)
solid(C, {'Box': ((x0, x1), (y0, y1), (1.235, 2.61))}, d); save(C)
v3 = lambda v: [round(q, 4) for q in v]; MAN['gen'] = {n: v3(P[n]) for n in ('panel', 'exhaust', 'engine')}
MAN['lift'] = {K + n: round(P[p].z, 4) for p, n in LEAVES.items()}; MAN['places'] = {K + n: v3(P[p]) for p, n in LEAVES.items()}
manifest.merge(MAN, ('lift', 'places')); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', 'gen_export.blend'), compress=False); print('EXPORT DONE')
