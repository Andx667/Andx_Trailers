"""Pictures of the trailer from where the photos of refs/ulrich_anh127 were taken (roughly) and close ones. blender -b model/t15.blend -P model/pictures.py [-- name ...]   -> renders/t15_<name>.png"""
import bpy, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'renders'); sc = bpy.context.scene; ONLY = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.55, .62, .7, 1)
for n, e, r, sh in (('Sun', 3.2, (.75, .25, .6), True), ('Fill', 2.2, (.9, 0, 3.9), False)):
    s = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); s.data.energy = e; s.data.angle = .05; s.data.use_shadow = sh; s.rotation_euler = r; sc.collection.objects.link(s)
me = bpy.data.meshes.new('Ground'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.materials.new('Ground'); g.use_nodes = True; next(k for k in g.node_tree.nodes if k.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.32, .31, .29, 1); me.materials.append(g); sc.collection.objects.link(bpy.data.objects.new('Ground', me))
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
for o in list(bpy.data.objects):      # the left wheel
    if 'coarse' in o: o.hide_render = True
    elif o.get('part') == 'wheel': q = o.copy(); a = Matrix.Translation((0, bpy.data.objects['P_axle'].location.y, 0)); q.matrix_world = a @ Matrix.Rotation(math.pi, 4, 'Z') @ a.inverted(); sc.collection.objects.link(q)
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1000, 665
VIEWS = {'left_184': ((-6.2, .30, 1.55), (0, .15, 1.15), 30), 'front_177': ((1.9, 5.1, 1.75), (.15, .6, 1.05), 30), 'rear_187': ((-2.0, -3.1, 1.75), (-.35, -1.3, 1.05), 32), 'rear_193': ((.1, -3.9, 1.65), (0, -1.4, 1.15), 32), 'side_010': ((4.8, -.6, 1.5), (0, .4, .95), 38), 'bed': ((-1.9, -2.7, 3.3), (.2, .2, 1.4), 34), 'drawbar': ((-1.5, 3.3, 1.75), (0, 2.0, .9), 34), 'under': ((1.6, 3.2, .25), (0, -.2, .8), 30), 'lamp_186': ((-1.0, -2.75, 1.45), (-.75, -1.4, 1.15), 34)}
for n, (a, b, f) in VIEWS.items():
    if ONLY and n not in ONLY: continue
    cam.location = a; cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = os.path.join(OUT, f't15_{n}.png'); bpy.ops.render.render(write_still=True)
