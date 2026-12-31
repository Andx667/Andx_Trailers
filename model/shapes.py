"""Shapes and plain materials for the model scripts, taken over from the KAT1. `from shapes import *` starts an empty scene with the collection Trailer.
Small parts carry the property 'size' (metres): the export leaves them out of the far detail levels by it."""
import bpy, bmesh, math, re
from mathutils import Matrix, Vector
bpy.ops.wm.read_homefile(use_empty=True); sc = bpy.context.scene
col = bpy.data.collections.new('Trailer'); sc.collection.children.link(col)


def mat(n, c, r=.8):
    m = bpy.data.materials.new(n); m.diffuse_color = (*c, 1); m.use_nodes = True
    b = next(k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
    return m


GREEN = mat('Paint_Green', (.075, .105, .05)); BLACK = mat('Rubber', (.012, .012, .013)); GLASS = mat('Glass', (.02, .035, .04), .12); DARK = mat('Dark_Steel', (.03, .032, .03), .6)
WOOD = mat('Wood', (.16, .11, .065), .85); CANVAS = mat('Canvas', (.085, .095, .06), .95); LAMP = mat('Lamp', (.75, .75, .7), .15); ORANGE = mat('Light_Orange', (.7, .15, .01), .3); RED = mat('Light_Red', (.5, .01, .01), .3); WHITE = mat('Plate_White', (.7, .7, .7))


def mesh(name, v, f, m, bevel=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if bevel:
        q = o.modifiers.new('Bevel', 'BEVEL'); q.width = bevel; q.segments = 2; q.limit_method = 'ANGLE'
    return o


def box(name, x, y, z, m=GREEN, bevel=.008):
    """x, y, z: from/to"""
    v = [(a, b, c) for a in x for b in y for c in z]
    return mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, bevel)


def prism(name, pts, axis, lo, hi, m=GREEN, bevel=0):
    """pts: outline in the two other axes, (y,z) for axis x and (x,z) for axis y"""
    n = len(pts); at = lambda p, h: (h, *p) if axis == 'x' else (*p, h) if axis == 'z_' else (p[0], h, p[1])
    return mesh(name, [at(p, h) for h in (lo, hi) for p in pts], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, bevel)


def lathe(name, prof, c, m, n=48, axis='x', caps=True):
    """prof: (radius, offset along the axis)"""
    k = len(prof); v = []
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, h in prof:
            q, w = r * math.cos(a), r * math.sin(a); v.append(Vector({'x': (h, q, w), 'y': (q, h, w), 'z': (q, w, h)}[axis]) + Vector(c))
    f = [(i * k + q, (i + 1) % n * k + q, (i + 1) % n * k + q + 1, i * k + q + 1) for i in range(n) for q in range(k - 1)] + ([tuple(i * k for i in range(n)), tuple(i * k + k - 1 for i in range(n))] if caps else [])
    o = mesh(name, v, f, m)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    o.data.set_sharp_from_angle(angle=math.radians(35)); return o


def tube(name, pts, r, m=GREEN, closed=False, res=2):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); o = bpy.data.objects.new(name, c); col.objects.link(o); return o


def cut(o, other, op):
    q = o.modifiers.new('b', 'BOOLEAN'); q.operation = op; q.object = other; q.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(other)


def fillet(pts, r, n=5):
    """outline with rounded corners; r: one radius or one per corner"""
    out = []; P = [Vector(p) for p in pts]
    for i, p in enumerate(P):
        k = r[i] if isinstance(r, (list, tuple)) else r
        if not k: out.append(tuple(p)); continue
        a, b = (P[i - 1] - p).normalized(), (P[(i + 1) % len(P)] - p).normalized(); h = a.angle(b) / 2; d = min(k / math.tan(h), (P[i - 1] - p).length * .49, (P[(i + 1) % len(P)] - p).length * .49)
        for j in range(n + 1): w = j / n; out.append(tuple((p + a * d) * (1 - w) ** 2 + p * 2 * w * (1 - w) + (p + b * d) * w ** 2))
    return out


def rect(a, b, r=.05): return fillet([(a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1])], r)


def small(o, s=.05): o['size'] = s; return o


def boxes(name, rs, m=GREEN, s=None):
    """many plain boxes in one mesh"""
    v, f = [], []
    for x, y, z in rs:
        k = len(v); v += [(a, b, c) for a in x for b in y for c in z]; f += [tuple(k + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    o = mesh(name, v, f, m); return small(o, s) if s else o


def studs(name, items, r, h, m=DARK, n=6, s=.03):
    """bolt heads: (centre, direction)"""
    v, f = [], []
    for c, d in items:
        q = Vector(d).to_track_quat('Z', 'Y'); k = len(v)
        for e in (0, h): v += [Vector(c) + q @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), e)) for i in range(n)]
        f += [tuple(k + n + i for i in range(n))] + [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
    return small(mesh(name, v, f, m), s)


def bend(pts, r, n=5):
    """open line with rounded corners, for tubes"""
    P = [Vector(p) for p in pts]; out = [P[0]]
    for a, p, b in zip(P, P[1:], P[2:]):
        u, w = a - p, b - p; d = min(r, u.length * .49, w.length * .49); u, w = p + u.normalized() * d, p + w.normalized() * d
        out += [u * (1 - k / n) ** 2 + p * 2 * k / n * (1 - k / n) + w * (k / n) ** 2 for k in range(n + 1)]
    return out + [P[-1]]


def coil(name, c, r, z, turns=5, wire=.014):
    n = turns * 14; return tube(name, [(c[0] + r * math.cos(2 * math.pi * i / 14), c[1] + r * math.sin(2 * math.pi * i / 14), z[0] + (z[1] - z[0]) * i / n) for i in range(n + 1)], wire, DARK, res=0)

