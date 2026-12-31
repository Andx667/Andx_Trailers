"""Once: takes the wheel out of the model of the LKW 2t mil (same tyre, 12.5 R 20) and saves it with its middle at 0. blender -b ../unimog_dev/model/unimog.blend -P model/parts/save_wheel.py"""
import bpy, os, re
from mathutils import Matrix
keep = [o for o in bpy.data.objects if o.get('part') == 'wheel' and o.name.endswith('_R1')]
for o in keep: o.data = o.data.copy(); o.data.transform(Matrix.Translation((-.93, -1.625, -.51)) @ o.matrix_world); o.matrix_world = Matrix()
bpy.data.libraries.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wheel.blend'), set(keep), compress=True); print('WHEEL', sorted((o.name, 'fine' in o, 'coarse' in o) for o in keep))
