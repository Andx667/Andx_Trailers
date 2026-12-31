"""Canvas of the multi-purpose body on its bows: sides, roof and front wall in one piece, the rear flap hanging down or rolled up. Models and a sheet of their own, no baking.
After photos 182 (front), 184 (left side, scale the tyre: hem 1.73, eyelets every 0.41 m, eave 2.66), 185 and 194 (rear), 178 (right side) of refs/ulrich_anh127; ridge 2.85 [data]. Inside no photo: bows, poles and the rolled-up flap are guesses.
The cloth is unrolled on the sheet, so that the camouflage runs across the roof (make_canvas_textures.py draws it).
Run: blender -b --factory-startup -P model/canvas.py      -> addon T15_Canvas, T15_Canvas_Flap, T15_Canvas_Flap_Up and export/manifest_canvas.json. `-- pictures` renders views. Metres, +Y forward"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from cloth import *
# half of the cloth from the hem over the eave to the ridge
HALF = [(1.150, 1.730), (1.150, 1.775), (1.148, 1.840), (1.143, 1.960), (1.138, 2.100), (1.132, 2.250), (1.125, 2.400), (1.114, 2.530), (1.092, 2.615), (1.050, 2.665), (.980, 2.700), (.860, 2.735), (.680, 2.775), (.460, 2.812), (.230, 2.840), (0, 2.850)]
EAVE, RIDGE = 8, 15
REAR, FRONT, ROUND, COLLAR = -1.512, 1.186, .055, .13      # ends of the cloth, radius of the corners, strip behind the rear flap
EYES = [1.06 - .4067 * i for i in range(7)]; RINGS = [.946, .535, -.085, -.720, -1.211]; RING_Z = 1.446      # rope rings of the boards (t15.py)
EYES_F, RINGS_F = (.98, .62, .22, -.22, -.62, -.98), (.898, .525, 0, -.525, -.898)
LATCH = (1.042, -1.372, 1.007)      # latches the cloth bulges over: along the side front and rear, across at the rear
HEM = HALF[0][1]; HOOD = (.10, 0)      # vent hoods: x at the front and at the rear
# the sheet: a square of SHEET metres. Cloth: across = length of the arch from the left hem, up = along the trailer. None of the pieces is mirrored
SHEET, WALL = 4.9, 1.16
MAIN, WALL_F, WALL_R = (.05, .20), (.02, 3.12), (2.36, 3.12)
ARC = [0.]
for _a, _b in zip(HALF, HALF[1:]): ARC.append(ARC[-1] + math.dist(_a, _b))
ARCH = 2 * ARC[-1]; LONG = FRONT - REAR
LEVELS = ((list(range(16)), 48, 4), ([0, 2, 4, 6, 8, 9, 11, 13, 15], 24, 2), ([0, 5, 8, 10, 12, 15], 10, 1), ([0, 8, 11, 15], 1, 0))      # points of the arch, cells along the side, cells of a corner


def across(i):
    """outward direction of the arch at a point of HALF"""
    a, b = HALF[max(i - 1, 0)], HALF[min(i + 1, RIDGE)]; d = (b[0] - a[0], b[1] - a[1]) if i < RIDGE else (-1, 0); l = math.hypot(*d); return d[1] / l, -d[0] / l


hill = lambda t, w: math.exp(-(t / w) ** 2)
roof = lambda x: float(np.interp(abs(x), *zip(*reversed(HALF[EAVE:]))))
front_uv = lambda x, z: (WALL_F[0] + WALL - x, WALL_F[1] + z - HEM); rear_uv = lambda x, z: (WALL_R[0] + WALL + x, WALL_R[1] + z - HEM)


def point(s, i, y, inset=0., live=1.):
    """on side s (-1 left, 1 right): pulled down at the eyelets, a few long folds, bulging over the latches of the boards"""
    (x, z), (nx, nz) = HALF[i], across(i); down = min(1, max(0, (HALF[EAVE][1] - z) / .80)); near = live * min(1, (y - REAR) / .30, (FRONT - y) / .30) if live else 0
    if i < EAVE:
        x += near * down * (.004 + .007 * math.sin(y * 7.1 + s * 1.3 + z * 2.2) + .005 * math.sin(y * 13.7 - z * 5 + s) + .003 * math.sin(y * 23 + z * 7)) - (.006 * near * math.sin(math.pi * down) if z > 1.9 else 0)
        x = max(x, 1.146) if z < 1.9 else x
        if z < 1.95: x += .026 * max(hill(y - LATCH[0], .13), hill(y - LATCH[1], .13)) * (1 if z < 1.85 else .5)
        if i == 0 and live: z += .008 * (1 - math.cos(2 * math.pi * (y - EYES[0]) / .4067))
    elif i < RIDGE: z -= live * .004 * math.sin(y * 3.3 + i) * (i % 2)
    if EAVE <= i: z -= live * .012 * (math.sin((y - REAR) / LONG * 2 * math.pi) ** 2)      # sags between the three bows
    return s * (x - inset * nx), y, z - inset * nz


def stations(n, m, collar):
    """along the trailer: y, how far inwards, place on the sheet"""
    r = ROUND if m else 0; q = r * math.pi / 2; a = REAR + r; b = FRONT - r; out = [(a + (b - a) * k / n, 0., a + (b - a) * k / n) for k in range(n + 1)]
    for k in range(1, m + 1): t = math.pi / 2 * k / m; c = (r * math.sin(t), r * (1 - math.cos(t)), q * k / m); out.insert(0, (a - c[0], c[1], a - c[2])); out.append((b + c[0], c[1], b + c[2]))
    if collar: out.insert(0, (REAR, r + COLLAR, a - q - COLLAR))
    return out


def wall(pts, r, y, away, uv, bend, m):
    """closes the arch at one end. Its edge has the points of the arch, so that both can be joined. bend(x, z, k): out of the plane, k 1 in the middle and 0 at the edge"""
    low = [i for i in pts if i <= EAVE]; top = [i for i in pts if i >= EAVE]; edge_ = {i: point(1, i, y, r, 0) for i in pts}; X = edge_[EAVE][0]; T, U = [], []; z0 = edge_[0][2]; frac = [(edge_[i][2] - z0) / (edge_[EAVE][2] - z0) for i in low]
    for s, i in [(-1, i) for i in top] + [(1, i) for i in reversed(top[:-1])]:
        c, zt = edge_[i][0], edge_[i][2]; col, u = [], []
        for j, f in zip(low, frac):
            x = s * c * edge_[j][0] / X; z = z0 + (zt - z0) * f; k = 0 if i == EAVE else min(1, (X - c) / .15) * min(1, (1 - f) * 6); col.append((x, y + away * bend(x, z, k), z)); u.append(uv(x, z))
        T.append(col); U.append(u)
    return T, U


def hood(x0, y, away, uv, n, inside):
    """vent of folded cloth, open below [182, 194]"""
    P = [[(x0 + .072 * h * math.cos(a), y + away * (-.006 + .085 * h * math.sin(a)), 2.765 - .235 * h) for a in (math.pi * k / n for k in range(n + 1))] for h in (.06, .4, .75, 1)]
    g = grid(P, [[uv(p[0], p[2]) for p in r] for r in P], lambda p: (p[0] - x0, away * .1, .02), layers=2 if inside else 1)
    if inside: g += edge(g, [3 * (n + 1) + k for k in range(n + 1)], (0, 0, -1)); g.append(([(x0 - .012, y + away * .004, 2.70), (x0 + .012, y + away * .004, 2.70), (x0 + .060, y + away * .004, 2.535), (x0 - .060, y + away * .004, 2.535)], [(0, 1, 2, 3) if away < 0 else (3, 2, 1, 0)], [DARK] * 4, np.array([(0, away, 0)] * 4, 'f8'), 'Canvas_Inside'))
    return g


def corner_strap(s, z, y, away):
    """webbing with a buckle that ties side and end together at a corner [182, 194]"""
    x = float(np.interp(z, [p[1] for p in HALF[:EAVE]], [p[0] for p in HALF[:EAVE]])); r = ROUND; c = (x - r, y - away * r); path = [(s * (x + .006), y - away * .20, z)] + [(s * (c[0] + (r + .007) * math.cos(t)), c[1] + away * (r + .007) * math.sin(t), z) for t in (0, .5, 1.05, math.pi / 2)] + [(s * (x - .20), y + away * .016, z - .004)]
    e = np.array(path[-1]); q = [sweep(path, band(.003, .026), WEB)]; m = e + (s * .055, 0, .002); q.append(sweep([m + (s * .017, away * .003, 0), m - (s * .017, -away * .003, 0)], band(.006, .038), METAL))
    q.append(sweep([m + (0, away * .004, 0), m + (-s * .03, away * .010, -.035), m + (-s * .035, away * .006, -.105)], band(.003, .024), WEB, twist=(s * 1., 0, .2)))
    return q


def rope(points, off, full):
    """from point to point, sagging a little. off: direction away from the cloth"""
    out = []; o = np.array(off, 'f8')
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, 'f8'), np.array(b, 'f8'); out.append(sweep([a + o * .2, a + o + (b - a) * .06, (a + b) / 2 + o * 1.2 - (0, 0, .008), b + o - (b - a) * .06, b + o * .3] if full else [a + o, b + o], circle(.0045, 6 if full else 3), ROPE))
    return out


def pieces(level=0):
    """-> model: pieces of points, faces, places on the sheet, normals, material"""
    pts, n, m = LEVELS[level]; full, near = level == 0, level < 2; out = {k: [] for k in ('Canvas', 'Canvas_Flap', 'Canvas_Flap_Up')}; T = out['Canvas']; r = ROUND if m else 0; live = 1. if level < 3 else 0.
    line = [(-1, i) for i in pts] + [(1, i) for i in reversed(pts[:-1])]; S = stations(n, m, True); b = len(S)
    P = [[point(s, i, y, d, live if d == 0 else 0) for y, d, _ in S] for s, i in line]; U = [[(MAIN[0] + (ARC[i] if s < 0 else ARCH - ARC[i]), MAIN[1] + v - REAR) for _, _, v in S] for s, i in line]
    f_bend = lambda x, z, k: k * live * (.010 * math.sin(x * 5 + z * 3) + .007 * math.sin(x * 11 - z * 6) + .004) if z > 1.8 else k * live * .004
    G, H = wall(pts, r, FRONT, 1, front_uv, f_bend, m); shell = lambda p: (p[0], 0, max(0, p[2] - 2.2) * 3); ahead = lambda p: (0, 1, 0)
    raw = [grid(P, U, shell, layers=1)[0], grid(G, H, ahead, layers=1)[0]]; N = smooth_together(raw); g = grid(P, U, shell, N=N[0]); T += g; w = grid(G, H, ahead, N=N[1]); T += w; k = len([i for i in pts if i <= EAVE])
    if near: T += edge(g, list(range(b)), (0, 0, -1)) + edge(g, [(len(line) - 1) * b + j for j in range(b)], (0, 0, -1)) + edge(w, [i * k for i in range(len(G))], (0, 0, -1)) + edge(g, [i * b for i in range(len(line))], (0, -1, 0))
    # flap: hangs over the strip at the rear, only its upper edge is sewn on
    r_bend = lambda x, z, k: .004 + .008 * min(1, max(0, (2.72 - z) / .1)) + (.026 * max(hill(x - LATCH[2], .10), hill(x + LATCH[2], .10)) if z < 1.95 else 0) + k * live * (.006 + .009 * math.sin(x * 4.4 + z * 2.6 + 1) + .006 * math.sin(x * 10.5 - z * 7))
    G, H = wall(pts, r, REAR, -1, rear_uv, r_bend, m); F = out['Canvas_Flap']; g = grid(G, H, lambda p: (0, -1, 0)); F += g; a = len(G)
    if near: F += edge(g, [i * k for i in range(a)], (0, 0, -1)) + edge(g, list(range(k)), (-1, 0, 0)) + edge(g, [(a - 1) * k + j for j in range(k)], (1, 0, 0))
    if level < 3: T += hood(HOOD[0], FRONT, 1, front_uv, (12, 6, 4)[level], near); F += hood(HOOD[1], REAR - .012, -1, rear_uv, (12, 6, 4)[level], near)
    # rolled up below the roof
    c = 24 >> level; xs = [-1.0 + 2.0 * i / c for i in range(c + 1)]; mid = lambda x: roof(x) - .108 - .010 * math.sin((x + 1) / 1. * math.pi) ** 2; F = out['Canvas_Flap_Up']
    F += roll([(x, REAR - .050 + .003 * math.sin(x * 7), mid(x)) for x in xs], .050, True, (12, 8, 6, 4)[level], level < 3, lambda q, i: rear_uv(xs[i], HEM + .10 + .31 * q), 1.0 if near else 0)
    if level < 3: F += grid([[(x, REAR - .001, roof(x) - .020), (x, REAR - .030, roof(x) - .052)] for x in xs], [[rear_uv(x, roof(x) - .02), rear_uv(x, roof(x) - .06)] for x in xs], lambda p: (0, -1, .3))
    if full:
        for x in (-.70, 0, .70): F += loop((x, REAR - .050 + .003 * math.sin(x * 7), mid(x)), (1, 0, 0), .056, .025)
    # rope, eyelets, straps
    if near:
        hem = lambda s, y: tuple(np.array(point(s, 1, y)) + (s * .002, 0, -.004)); f_at = lambda x: (x, FRONT + .010, 1.771); r_at = lambda x: (x, REAR + r_bend(x, 1.771, 1) * -1 - .002, 1.771)
        for s in (-1, 1):
            e = [hem(s, y) for y in EYES]; q = [(s * 1.139, y, RING_Z) for y in RINGS]; T += rope([e[0], q[0], e[1], q[1], e[2], q[2], e[3], e[4], q[3], e[5], q[4], e[6]], (s * .006, 0, 0), full)
            if full: T += [eyelet(p, (s, 0, .05)) for p in e] + [eyelet((s * (.985 + .002), y, 2.702), (s * .5, 0, 1), .013) for y in (1.02, -.165, -1.35)]
        e = [f_at(x) for x in EYES_F]; q = [(x, 1.176, RING_Z) for x in RINGS_F]; T += rope([p for t in zip(e, q) for p in t] + [e[-1]], (0, .006, 0), full)
        e = [r_at(x) for x in (-.40, 0, .40)]; a, c, u, v = (-.55, REAR - .010, 1.600), (.55, REAR - .010, 1.600), (-.27, REAR - .006, RING_Z - .03), (.27, REAR - .006, RING_Z - .03); F = out['Canvas_Flap']; F += rope([a, e[0], u, e[1], v, e[2], c], (0, -.006, 0), full) + rope([u, v], (0, -.004, 0), full)
        if full: T += [eyelet((x, FRONT + .0115, 1.771), (0, 1, 0)) for x in EYES_F]; F += [eyelet(p, (0, -1, 0)) for p in e]
        for s in (-1, 1):
            for z in (2.02, 2.36): T += corner_strap(s, z, FRONT, 1); F += corner_strap(s, z, REAR - .012, -1)
    # bows in the sockets of the corner posts, one in the middle, three poles along the roof
    if level < 3:
        d = .034; arch = [(1.059, 1.80), (1.059, 1.86)] + [(min(1.066, HALF[i][0] - d * across(i)[0]), HALF[i][1] - d * across(i)[1] - (.012 if i >= EAVE else 0)) for i in (range(3, 16) if full else (4, 7, 8, 9, 11, 13, 15))]; q = (10, 6, 4)[level]
        for y in (-1.424, -.165, 1.094): T.append(sweep([(-x, y, z) for x, z in arch] + [(x, y, z) for x, z in reversed(arch[:-1])], circle(.016, q), POLE, twist=(0, 1, 0)))
        for x in (-.86, 0, .86): z = roof(x) - .062; T.append(sweep([(x, y, z) for y in (-1.45, -.8, -.165, .5, 1.12)], circle(.013, q), POLE))
    return out


def main():
    import bpy, manifest
    HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Trailers'); D = bpy.data; MAN = {}; MAT = {n: D.materials.new(n) for n in ('Canvas', 'Canvas_Inside')}; assert MAIN[0] + ARCH < ROPE[0], ARCH
    levels = [pieces(k) for k in range(4)]
    for part in levels[0]:
        N = 'T15_' + part; c = D.collections.new(N); bpy.context.scene.collection.children.link(c); m = MAN[N] = {'meshes': {}, 'colliders': {}, 'materials': [], 'points': {}, 'bones': {}}
        for k, pcs in enumerate(levels):
            v, f, uv, mi, n = [], [], [], [], []; used = [x for x in MAT if any(p[4] == x for p in pcs[part])]
            for pv, pf, pu, pn, pm in pcs[part]: f += [tuple(i + len(v) for i in q) for q in pf]; v += pv; uv += pu; n += [tuple(q) for q in pn]; mi += [used.index(pm)] * len(pf)
            assert all(0 <= a <= SHEET and 0 <= b <= SHEET for a, b in uv), (N, k, min(uv), max(uv))
            me = D.meshes.new(f'{N}_LOD{k}'); me.from_pydata(v, [], f); [me.materials.append(MAT[x]) for x in used]; me.polygons.foreach_set('material_index', mi); lay = me.uv_layers.new(name='UVMap').data
            for l in me.loops: lay[l.index].uv = [q / SHEET for q in uv[l.vertex_index]]
            me.polygons.foreach_set('use_smooth', [True] * len(f)); me.update(); me.normals_split_custom_set_from_vertices(n); o = D.objects.new(me.name, me); c.objects.link(o); m['meshes'][me.name] = sum(len(p.vertices) - 2 for p in me.polygons); m['materials'] = sorted({*m['materials'], *used})
        f = os.path.join(OUT, N + '.fbx'); bpy.ops.export_scene.fbx(filepath=f, collection=N, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH'}, add_leaf_bones=False, bake_anim=False); manifest.no_user_name(f)
        print('CANVAS', N, list(m['meshes'].values()))
    json.dump(MAN, open(os.path.join(HERE, 'export', 'manifest_canvas.json'), 'w', newline='\n'), indent=1)
    if 'pictures' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'canvas.blend'))


if __name__ == '__main__': main()
