"""Views of the field kitchen from where its photos were taken (solved cameras of 009, 070 to 073) and with everything open. blender -b model/tfk.blend -P model/tfk_pictures.py [-- name ...]   -> renders/tfk_<name>.png"""
import bpy, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from bodies import TFK, TFK_FAN, TFK_LID, TFK_ROOF
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; O = bpy.data.objects; sc = bpy.context.scene; ME = os.path.join(HERE, 'pictures.py'); sys.argv = ['x', '--', 'none']; exec(open(ME, encoding='utf-8').read())
# place, direction, up, lens; upright as the photos
CAM = {'070': [[-2.9651, 4.8657, 1.6761], [0.58854, -0.80219, -0.10054], [0.06755, -0.07513, 0.99488], 41.6], '071': [[3.3362, 4.117, 1.6342], [-0.71331, -0.69364, -0.10031], [-0.08519, -0.05625, 0.99478], 36.97], '072': [[2.3945, -4.0005, 1.7277], [-0.51861, 0.85095, -0.08323], [-0.03184, 0.07806, 0.99644], 37.8], '073': [[-3.2872, -3.1676, 1.6852], [0.72044, 0.68858, -0.08261], [0.06848, 0.04789, 0.9965], 34.93], '009': [[-10.5523, -0.7835, 1.3403], [0.99697, 0.07616, -0.01579], [0.01628, -0.00581, 0.99985], 60.66]}
OPEN = {'o_one': ((4.6, -5.6, 1.9), (-.2, 0, 1.35), 32), 'o_shut': ((-5.6, 4.6, 1.9), (0, 0, 1.35), 32), 'o_inside': ((.6, -3.0, 1.75), (-.3, 0, 1.5), 20), 'o_front': ((-3.6, 6.2, 1.9), (0, .3, 1.35), 34), 'o_rear': ((3.4, -5.6, 1.9), (0, 0, 1.3), 32), 'o_side': ((8.5, .2, 1.6), (0, .3, 1.35), 38), 'o_top': ((1.75, -1.75, 1.95), (.1, -.1, .95), 24), 'o_oven': ((-.2, -3.0, 1.35), (-.1, -1, .72), 34), 'o_half': ((-4.2, 5.4, 1.9), (0, .1, 1.4), 32), 'o_bar': ((1.9, 3.3, 1.2), (0, 1.9, .65), 30)}
turn = lambda p, a, ax: Matrix.Translation(p) @ Matrix.Rotation(math.radians(a), 4, ax) @ Matrix.Translation(-Vector(p))


def move(roof, lids, left=1, right=1):
    """roof, lids: 0 shut, 1 open; left, right: 0 that side stays shut"""
    for o in O:
        p = o.get('part')
        if p not in TFK and p not in TFK_FAN and p != 'wheel': continue
        n = p.partition('_')[2]; side = {'l': left, 'r': right}.get(n[-1:], 1); up = TFK_ROOF['up'] * roof; M = Matrix(); w = {'l': turn(TFK['wing_l'], up * left, 'Y'), 'r': turn(TFK['wing_r'], -up * right, 'Y')}
        if p.startswith('wing'): M = w[n] if n in w else turn(TFK[p], up if n == 'f' else -up, 'X')
        elif p.startswith('corner'): s, e = -1 if n[1] == 'l' else 1, 1 if n[0] == 'f' else -1; M = w[n[1]] @ turn(TFK[p], -s * e * TFK_ROOF['unfold'] * roof * side, 'Z')
        elif p.startswith('fan'): M = turn(TFK_FAN[p], up if n[0] == 'f' else -up, 'X'); o.hide_render = bool(side)
        elif p.startswith('table'): M = turn(TFK[p], (-90 if n == 'l' else 90) * roof * side, 'Y')
        elif p.startswith('lid'): M = turn(TFK[p], (TFK_LID if n[0] == 'f' else -TFK_LID) * lids, 'X')
        elif p.startswith('oven'): M = turn(TFK[p], 90 * lids, 'X')
        o.matrix_world = M


if not [o for o in O if o.get('left')]:
    for o in [o for o in O if o.get('part') == 'wheel']: q = o.copy(); q['left'] = 1; q['part'] = ''; sc.collection.objects.link(q); q.matrix_world = Matrix.Rotation(math.pi, 4, 'Z')
for n in [*CAM, *OPEN]:
    if ARG and n not in ARG: continue
    if n in CAM: a, d, u, f = CAM[n]; d, u = Vector(d), Vector(u); cam.matrix_world = Matrix.Translation(a) @ Matrix((d.cross(u), u, -d)).transposed().to_4x4(); move(0, 0)
    else: a, b, f = OPEN[n]; cam.matrix_world = Matrix.Translation(a) @ (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); move(.5 if n == 'o_half' else 1, n != 'o_half', n not in ('o_one', 'o_shut', 'o_inside'))
    cam.data.lens = f; sc.render.filepath = os.path.join(OUT, f'tfk_{n}.png'); bpy.ops.render.render(write_still=True)
