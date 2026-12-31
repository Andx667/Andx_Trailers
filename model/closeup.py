"""Shapes for parts seen from close by: turned and swept parts, bolts, weld seams, bent sheet, hoses, marks. Taken over from the close-up scripts of the LKW 2t mil"""
from shapes import *
V = Vector; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); names = lambda: {o.name for o in col.objects}


def smooth(o, angle=35):
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(angle)); return o


def turned(prof, c, d, n=16):
    """turned piece about the direction d; prof: (radius, height)"""
    q = Vector(d).to_track_quat('Z', 'Y'); k = len(prof); v = [Vector(c) + q @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), h)) for i in range(n) for r, h in prof]
    return v, [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)] + [tuple(i * k for i in range(n)), tuple(i * k + k - 1 for i in range(n))]


def swept(pts, prof, out, closed=True):
    """profile along a line that lies in a plane; prof: (across, outwards)"""
    P = [Vector(p) for p in pts]; P = [p for i, p in enumerate(P) if (p - P[i - 1]).length > 1e-5]; n, k = len(P), len(prof); v = []; out = Vector(out).normalized()
    for i, p in enumerate(P):
        a, b = (P[i - 1], P[(i + 1) % n]) if closed else (P[max(i - 1, 0)], P[min(i + 1, n - 1)]); w = (b - a).normalized().cross(out).normalized(); v += [p + w * x + out * h for x, h in prof]
    f = [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n if closed else n - 1) for j in range(k)]
    return v, f + ([] if closed else [tuple(range(k)), tuple(range((n - 1) * k, n * k))])


def slab(c, out, up, w, h, t, r=.004, edge=.0015):
    """plate with round corners and a broken edge, standing on a surface: w across, h along up, t along out"""
    out = Vector(out).normalized(); up = Vector(up); up = (up - out * up.dot(out)).normalized(); u = up.cross(out); c = Vector(c); v = []
    for d, z in ((0, t[0]), (0, t[1] - edge), (edge, t[1])): L = rect((w[0] + d, w[1] - d), (h[0] + d, h[1] - d), max(r - d, .0005)); v += [c + u * a + up * b + out * z for a, b in L]
    n = len(L); return v, [tuple(range(n)), tuple(range(2 * n, 3 * n))] + [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)]


def loft(loops, cap=(False, True)):
    """skin over outlines with the same number of corners"""
    n = len(loops[0]); return [Vector(p) for q in loops for p in q], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(loops) - 1) for i in range(n)] + ([tuple(range(n))] if cap[0] else []) + ([tuple(range((len(loops) - 1) * n, len(loops) * n))] if cap[1] else [])


def inset(pts, d):
    """outline moved inwards by d"""
    P = [Vector(p) for p in pts]; n = len(P); turn = sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(n)); out = []
    for i, p in enumerate(P):
        a, b = (p - P[i - 1]).normalized(), (P[(i + 1) % n] - p).normalized(); w = lambda t: Vector((-t.y, t.x)) * (1 if turn > 0 else -1); m = w(a) + w(b); m = m.normalized() if m.length > 1e-6 else w(a); out.append(p + m * d / max(m.dot(w(a)), .5))
    return out


def raised(at, pts, steps):
    """plate, rib or boss: outline lifted in steps (how far inwards, height); at: turns (u, v, height) into a place"""
    R = [[at(p.x, p.y, h) for p in inset(pts, d)] for d, h in steps]; n = len(pts); return sum(R, []), [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(R) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))]


def block(x, y, z, c=.003):
    """box with chamfered edges"""
    lo, hi = Vector([min(q) for q in (x, y, z)]), Vector([max(q) for q in (x, y, z)])
    return raised(lambda u, v, h: Vector((u, v, h)), [(lo.x, lo.y), (hi.x, lo.y), (hi.x, hi.y), (lo.x, hi.y)], [(c, lo.z), (0, lo.z + c), (0, hi.z - c), (c, hi.z)])


def pipe(pts, r, w=8, closed=False):
    P = [Vector(p) for p in pts]; n = len(P); v = []; q = None
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]) if closed else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; t.normalize(); e = (Vector((1, 0, 0)) if abs(t.x) < .9 else Z) if q is None else q; q = (e - t * e.dot(t)).normalized(); b = t.cross(q); v += [p + (q * math.cos(2 * math.pi * j / w) + b * math.sin(2 * math.pi * j / w)) * r for j in range(w)]
    return v, [(i * w + j, i * w + (j + 1) % w, (i + 1) % n * w + (j + 1) % w, (i + 1) % n * w + j) for i in range(n if closed else n - 1) for j in range(w)] + ([] if closed else [tuple(range(w)), tuple(range((n - 1) * w, n * w))])


hexa = lambda c, d, r=.011, h=.009: [turned([(r * 1.4, 0), (r * 1.4, h * .2), (r * 1.3, h * .25)], c, d, 8), turned([(r, h * .2), (r, h * .85), (r * .82, h)], c, d, 6)]


rivet = lambda c, d, r=.005: turned([(r, 0), (r * .8, r * .45), (r * .35, r * .65)], c, d, 6)


def bead(pts, r=.004, closed=False, pitch=.006):
    """weld: a round bead whose thickness goes up and down like laid drops"""
    P = [Vector(p) for p in pts] + ([Vector(pts[0])] if closed else []); q = []
    for a, b in zip(P, P[1:]): m = max(1, round((b - a).length / pitch)); q += [a.lerp(b, i / m) for i in range(m)]
    q += [] if closed else [P[-1]]; n = len(q); v, f = [], []
    for i, p in enumerate(q):
        t = (q[(i + 1) % n] - q[i - 1] if closed else q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized(); k = t.to_track_quat('Z', 'Y'); e = r * (1 if i % 2 else .72); v += [p + k @ Vector((e * math.cos(j * math.pi / 3), e * math.sin(j * math.pi / 3), 0)) for j in range(6)]
    f = [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) % n * 6 + (j + 1) % 6, (i + 1) % n * 6 + j) for i in range(n if closed else n - 1) for j in range(6)]; return v, f + ([] if closed else [tuple(range(6)), tuple(range((n - 1) * 6, n * 6))])


def channel(name, a, b, w, d, out, m=GREEN, t=.005):
    """C profile along y or z from a to b: w = height of the web, d = depth, out = side the hollow faces [417]"""
    a, b = Vector(a), Vector(b); along = (b - a).normalized(); o = Vector(out); u = along.cross(o); v, f = [], []
    S = [(-w / 2, 0), (w / 2, 0), (w / 2, d), (w / 2 - t, d), (w / 2 - t, t), (-w / 2 + t, t), (-w / 2 + t, d), (-w / 2, d)]
    for p in (a, b): v += [p + u * i + o * j for i, j in S]
    n = len(S); return mesh(name, v, [(0, 1, 2, 3, 4, 5, 6, 7), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m)


def ring(name, a, c, axis, lo, hi, m, bev=0):
    """flat ring between two outlines with the same number of points"""
    n = len(a); at = lambda p, h: (h, *p) if axis == 'x' else (*p, h) if axis == 'z_' else (p[0], h, p[1]); v = [at(p, h) for h in (lo, hi) for o_ in (a, c) for p in o_]; f = []
    for i in range(n): j = (i + 1) % n; f += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
    return mesh(name, v, f, m, bev)


def guide_cross(x, y, z, s=1):
    """x, z: middle of the cross; y: rear face of the part that carries it, the cross points to the rear; s: scale"""
    r, h = .135 * s, .130 * s
    prism('Convoy_Shield', [(x - r, z + h), (x - r, z)] + [(x - r * math.cos(a), z - h * math.sin(a)) for a in (math.pi * k / 14 for k in range(1, 14))] + [(x + r, z), (x + r, z + h)], 'y', y - .010, y, GREEN, .002)
    # not called Plate: the wreck leaves out everything with that name
    f, g = y - .014, y - .010; b, l, u = .026 * s, .120 * s, .118 * s
    boxes('Convoy_Cross', [((x - b, x + b), (f, g), (z - u, z + u)), ((x - l, x - b), (f, g), (z - b, z + b)), ((x + b, x + l), (f, g), (z - b, z + b))], mat('Convoy_Tan', (.42, .32, .17), .7), .5)
    lathe('Convoy_Knob', [(.004 * s, -.026), (.016 * s, -.025), (.024 * s, -.016), (.025 * s, 0)], (x, f, z), DARK, 16, 'y')['size'] = .1
    for i, (p, q) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        e = (x + p * .062 * s, f - .008, z + q * .066 * s); tube(f'Convoy_Clamp_{i}', [(x, f - .018, z), (x + p * .045 * s, f - .014, z + q * .048 * s), e], .0055, DARK, res=1)['size'] = .1
        lathe(f'Convoy_Clamp_End_{i}', [(.003, -.012), (.009, -.011), (.009, .008)], e, DARK, 10, 'y')['size'] = .1


slot = lambda n: bpy.data.materials.get(n) or mat(n, (.6, .6, .55))


def mark(name, c, right, up, w, h, m, uv=(0, 0, 1, 1), lift=.0025, outline=None, part_='truck', size=.6):
    """picture of w x h metres around c, seen from the side it faces. outline: corners from -1 to 1, nothing: the whole rectangle"""
    r, u = Vector(right).normalized(), Vector(up).normalized(); c = Vector(c) + r.cross(u) * lift; q = outline or [(-1, -1), (1, -1), (1, 1), (-1, 1)]; me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(c + r * a * w / 2 + u * b * h / 2) for a, b in q], [], [tuple(range(len(q)))]); me.materials.append(m); d = me.uv_layers.new(name='dial').data
    for l, (a, b) in zip(me.loops, q): d[l.index].uv = (uv[0] + (a + 1) / 2 * uv[2], uv[1] + (b + 1) / 2 * uv[3])
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['size'] = size; o['part'] = part_; return o


def part(p, since):
    for o in col.objects:
        if o.name not in since: o['part'] = p


def many(name, parts, m=GREEN, size=None, look=None):
    """(corners, faces) of many pieces in one mesh, not welded together. look: where single flat faces look to, Blender guesses that"""
    v, f = [], []
    for a, b in parts: k = len(v); v += a; f += [tuple(k + i for i in q) for q in b]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if look: b.normal_update(); bmesh.ops.reverse_faces(b, faces=[q for q in b.faces if q.normal.dot(V(look)) < 0])
    b.to_mesh(me); b.free(); smooth(o); return small(o, size) if size else o


def bolts(name, items, r=.009, h=.008, m=DARK, s=.06): return many(name, [p for c, d in items for p in hexa(c, d, r, h)], m, s)


def seams(name, runs, r=.004, s=.05): return many(name, [bead(p, r, c, .035) for p, c in runs], GREEN, s)


def blocks(name, rs, m=GREEN, s=None, c=.003): return many(name, [block(*r, c) for r in rs], m, s)


def sheet(name, pts, axis, lo, hi, t, m=GREEN, bevel=.002):
    """bent sheet: open line, thickness t to its left"""
    P = [V(p) for p in pts]; n = []
    for i in range(len(P)):
        a = (P[i] - P[i - 1]).normalized() if i else None; b = (P[i + 1] - P[i]).normalized() if i < len(P) - 1 else None; k = lambda q: V((-q.y, q.x)); w = k(a) + k(b) if a and b else k(a or b); w.normalize(); n.append(P[i] + w * t / max(.4, w.dot(k(a or b))))
    return prism(name, [tuple(p) for p in P] + [tuple(p) for p in reversed(n)], axis, lo, hi, m, bevel)


def cable(name, pts, r, m=BLACK, n=14, s=None):
    """hose through the points, rounded"""
    P = [V(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; q = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(P, P[1:], P[2:], P[3:]) for t in (i / n for i in range(n))] + [P[-2]]
    return many(name, [pipe(q, r, 8)], m, s)


ALU = mat('Alu', (.42, .43, .43), .5); LABEL = mat('Label_White', (.70, .70, .68), .5)
cyl = lambda c, d, r, l, n=28, e=.004: turned([(r - e, 0), (r, e), (r, l - e), (r - e, l)], c, d, n)
flange = lambda c, d, r, t=.018, n=32: turned([(r - .003, 0), (r, .003), (r, t - .003), (r - .003, t)], c, d, n)
around = lambda c, d, r, n, h=0: [(V(c) + V(d).normalized() * h + V(d).to_track_quat('Z', 'Y') @ V((r * math.cos(2 * math.pi * (i + .5) / n), r * math.sin(2 * math.pi * (i + .5) / n), 0)), d) for i in range(n)]


def plate(name, c, right, w, h, rows, seed=0):
    """white plate with printed lines"""
    right = V(right); out = right.cross(Z); c = V(c); at = lambda u, z, o: c + right * u + Z * z + out * o
    q = lambda u0, u1, z0, z1, o: ([at(u0, z0, o), at(u1, z0, o), at(u1, z1, o), at(u0, z1, o)], [(0, 1, 2, 3)])
    many(name, [q(-w / 2, w / 2, -h / 2, h / 2, .0022)], LABEL, .2, look=out); many(name + '_Back', [([at(u, z, o) for o in (0, .002) for u, z in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])], ALU, .2)
    p = h * .86 / rows; many(name + '_Print', [q(-w * .42, -w * .42 + w * .84 * (.55 + .45 * abs(math.sin(i * 2.4 + seed))), h * .43 - (i + .75) * p, h * .43 - (i + .75) * p + p * .42, .0030) for i in range(rows)], DARK, .06, look=out)
