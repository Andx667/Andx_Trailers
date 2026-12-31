"""Views of the fuel pump from where its photos were taken (roughly). blender -b model/t15.blend -P model/kpa_pictures.py [-- closed|open name ...]   -> renders/kpa_<name>.png"""
import bpy, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from bodies import KPA
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; O = bpy.data.objects; sc = bpy.context.scene
for o in O:
    if o.get('part') in ('bed', 'board_l', 'board_r', 'board_rear', 'warning'): o.hide_render = True
with bpy.data.libraries.load(os.path.join(HERE, 'kpa.blend')) as (a, b): b.objects = [n for n in a.objects if not n.startswith('P_')]
for o in b.objects:
    sc.collection.objects.link(o); n = o['part']
    if n in KPA and 'closed' not in ARG:
        k = 76 * (1 if n[-1] in 'af' else 1); axis = Vector((0, 1, 0)) if n[-1] in 'lr' else Vector((1, 0, 0)); sg = {'l': 1, 'r': -1, 'f': 1, 'a': -1}[n[-1]]; T = Matrix.Translation(KPA[n]); o.matrix_world = T @ Matrix.Rotation(math.radians(sg * k), 4, axis) @ T.inverted() @ o.matrix_world
sys.argv = ['x', '--', 'none']; exec(open(os.path.join(HERE, 'pictures.py'), encoding='utf-8').read())
for n, (a, b, f) in {'left_318': ((-4.3, .5, 1.75), (0, -.1, 1.65), 34), 'front_323': ((.9, 4.6, 1.75), (.1, .6, 1.6), 34), 'pump_324': ((2.0, 2.6, 1.95), (.1, .5, 1.75), 30), 'engine_329': ((1.75, -3.0, 1.95), (.35, -.8, 1.75), 32), 'rear_330': ((-.1, -3.2, 1.85), (-.1, -.9, 1.8), 36), 'panel': ((-2.3, .15, 1.8), (-.7, .1, 1.75), 32), 'side_312': ((6.8, 1.6, 1.6), (0, .1, 1.35), 40)}.items():
    if [q for q in ARG if q not in ('closed', 'open')] and n not in ARG: continue
    cam.location = a; cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = os.path.join(OUT, f'kpa_{n}{"_closed" if "closed" in ARG else ""}.png'); bpy.ops.render.render(write_still=True)
