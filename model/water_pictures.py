"""Views of the water trailer from where its photos were taken (solved cameras). blender -b model/t15.blend -P model/water_pictures.py [-- closed|open name ...]   -> renders/water_<name>.png"""
import bpy, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from bodies import WTR
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; O = bpy.data.objects; sc = bpy.context.scene
for o in O:
    if o.get('part') in ('bed', 'board_l', 'board_r', 'board_rear', 'warning'): o.hide_render = True
with bpy.data.libraries.load(os.path.join(HERE, 'water.blend')) as (a, b): b.objects = [n for n in a.objects if not n.startswith('P_')]
for o in b.objects:
    sc.collection.objects.link(o); n = o['part']
    if n in WTR and 'closed' not in ARG:
        k, axis = {'wtr_dl': (-105, (0, 0, 1)), 'wtr_dr': (105, (0, 0, 1)), 'wtr_lid': (-95, (0, 1, 0))}[n]; T = Matrix.Translation(WTR[n]); o.matrix_world = T @ Matrix.Rotation(math.radians(k), 4, axis) @ T.inverted() @ o.matrix_world
ME = os.path.join(HERE, 'pictures.py'); sys.argv = ['x', '--', 'none']; exec(open(ME, encoding='utf-8').read())
for n, (a, b, f) in {'right_336': ((7.4, -.12, 1.3), (0, .22, 1.55), 41), 'left_343': ((-4.09, 1.7, 1.52), (0, -.25, 1.42), 37), 'front_345': ((2.75, 3.09, 1.54), (0, -.05, 1.15), 28), 'rear_337': ((-1.02, -4.3, 1.71), (.24, 0, 1.33), 29), 'locker_r_338': ((.45, -2.6, 1.75), (.62, -1.2, 1.68), 34), 'locker_l_339': ((-.45, -2.6, 1.75), (-.6, -1.2, 1.68), 30), 'top': ((1.6, -1.4, 3.3), (0, 0, 2.2), 36), 'door': ((.9, -2.35, 1.85), (1.25, -1.9, 1.75), 24)}.items():
    if [q for q in ARG if q not in ('closed', 'open')] and n not in ARG: continue
    cam.location = a; cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = os.path.join(OUT, f'water_{n}{"_closed" if "closed" in ARG else ""}.png'); bpy.ops.render.render(write_still=True)
