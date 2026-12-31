"""Views of the generator from where its photos were taken (roughly). blender -b model/t15.blend -P model/gen_pictures.py [-- closed|open name ...]   -> renders/gen_<name>.png"""
import bpy, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from bodies import GEN
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; O = bpy.data.objects; sc = bpy.context.scene
for o in O:
    if o.get('part') in ('bed', 'board_l', 'board_r', 'board_rear', 'warning'): o.hide_render = True
with bpy.data.libraries.load(os.path.join(HERE, 'gen.blend')) as (a, b): b.objects = [n for n in a.objects if not n.startswith('P_')]
for o in b.objects:
    sc.collection.objects.link(o); n = o['part']
    if n in GEN and 'closed' not in ARG:
        k, axis = {'gen_l': (78, (0, 1, 0)), 'gen_r': (-78, (0, 1, 0)), 'gen_dl': (-105, (0, 0, 1)), 'gen_dr': (105, (0, 0, 1))}[n]; T = Matrix.Translation(GEN[n]); o.matrix_world = T @ Matrix.Rotation(math.radians(k), 4, axis) @ T.inverted() @ o.matrix_world
sys.argv = ['x', '--', 'none']; exec(open(os.path.join(HERE, 'pictures.py'), encoding='utf-8').read())
for n, (a, b, f) in {'right_90': ((4.2, -.1, 1.75), (0, -.25, 1.75), 32), 'left_81': ((-4.2, .4, 1.75), (0, -.2, 1.75), 32), 'rear_82': ((.9, -5.2, 1.7), (0, -1, 1.75), 38), 'front_95': ((2.6, 3.9, 1.95), (.1, .7, 1.6), 34), 'engine_92': ((1.9, -.05, 2.05), (0, -.05, 2.05), 26), 'cowl_86': ((-2.0, .1, 2.1), (0, -.1, 2.05), 28), 'panels': ((.2, -3.0, 2.1), (.1, -1.3, 1.95), 34), 'side_112': ((-6.5, -.1, 1.9), (0, -.1, 1.7), 45)}.items():
    if [q for q in ARG if q not in ('closed', 'open')] and n not in ARG: continue
    cam.location = a; cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = os.path.join(OUT, f'gen_{n}{"_closed" if "closed" in ARG else ""}.png'); bpy.ops.render.render(write_still=True)
