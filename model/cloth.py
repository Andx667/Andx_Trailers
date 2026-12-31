"""Shapes of cloth, rope and webbing for canvases, taken over from the LKW 2t mil. A piece is points, faces, places on the sheet in metres, normals, material.
The samples below lie at the same place of every sheet of cloth (make_canvas_textures.py draws them)"""
import math
import numpy as np
ROPE, WEB, METAL, DARK, POLE, END = (4.34, .10), (4.44, .10), (4.60, .20), (4.72, .20), (4.795, .10), (4.58, 4.55)      # rope, webbing and pole run upwards; END is the middle of the rolled-up end, radius .2


def normals(v, f):
    v = np.array(v, 'f8'); n = np.zeros_like(v)
    for q in f:
        a = np.cross(v[q[2]] - v[q[0]], v[q[-1]] - v[q[1]]) if len(q) == 4 else np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
        for k in q: n[k] += a
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def grid(P, U, away, keep=None, layers=2, mat='Canvas', N=None):
    """cloth over a table of points: outside, and 6 mm behind it the inside. away: direction to the outside. keep(i, k): cells that exist"""
    a, b = len(P), len(P[0]); v = [p for r in P for p in r]; uv = [p for r in U for p in r]; f = [(i * b + k, (i + 1) * b + k, (i + 1) * b + k + 1, i * b + k + 1) for i in range(a - 1) for k in range(b - 1) if not keep or keep(i, k)]
    n = normals(v, f)
    if sum(float(np.dot(n[q[0]], away(v[q[0]]))) for q in f) < 0: f = [(q[0], *reversed(q[1:])) for q in f]; n = -n      # both sides start at the same corner: split along the same diagonal they never cross
    if N is not None: n = np.array(N)
    out = [(v, f, uv, n, mat)]
    if layers > 1: out.append(([tuple(q - .006 * m for q, m in zip(p, o)) for p, o in zip(v, n)], [(q[0], *reversed(q[1:])) for q in f], uv, -n, 'Canvas_Inside'))
    return out


def edge(piece, line, down):
    """closes the gap between outside and inside along an edge"""
    a, b = piece[0], piece[1]; v = [q for i in line for q in (a[0][i], b[0][i])]; f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(line) - 1)]; uv = [a[2][i] for i in line for _ in (0, 1)]; n = normals(v, f)
    if float(np.dot(n[0], down)) < 0: f = [tuple(reversed(q)) for q in f]
    return [(v, f, uv, np.array([down] * len(v), 'f8'), 'Canvas_Inside')]


def sweep(path, shape, at, close=False, long=None, mat='Canvas_Inside', twist=None):
    """bar or band along a path. shape: outline around it (across, up); at: sample on the sheet, across it runs around the bar, up along it"""
    P = np.array(path, 'f8'); m = len(shape); up = np.array(twist or (0, 0, 1), 'f8'); v, uv, n = [], [], []; far = 0; around = [0.]
    for a, b in zip(shape, shape[1:] + shape[:1]): around.append(around[-1] + math.dist(a, b))
    for i, p in enumerate(P):
        d = P[(i + 1) % len(P) if close else min(i + 1, len(P) - 1)] - P[i - 1 if close or i else 0]; d /= np.linalg.norm(d); u = up - d * up.dot(d); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .05 else np.cross(d, (1, 0, 0)); u /= np.linalg.norm(u); up = u; c = np.cross(d, u)
        if i: far += float(np.linalg.norm(P[i] - P[i - 1]))
        for k in range(m + 1):
            q = shape[k % m]; r = c * q[0] + u * q[1]; v.append(tuple(p + r)); n.append(r / max(np.linalg.norm(r), 1e-9)); uv.append((at[0] + around[k], at[1] + (far if not long else far % long)))
    f = [(i * (m + 1) + k, i * (m + 1) + k + 1, (i + 1) * (m + 1) + k + 1, (i + 1) * (m + 1) + k) for i in range(len(P) - 1) for k in range(m)]
    if close: f += [((len(P) - 1) * (m + 1) + k, (len(P) - 1) * (m + 1) + k + 1, k + 1, k) for k in range(m)]
    w = normals(v, f)
    if float((w * np.array(n)).sum()) < 0: f = [tuple(reversed(q)) for q in f]
    if m == 4: v, f, uv, n = flat(v, f, uv)
    return v, f, uv, np.array(n), mat


def flat(v, f, uv):
    n = []; V, F, U = [], [], []
    for q in f:
        a = np.cross(np.subtract(v[q[1]], v[q[0]]), np.subtract(v[q[2]], v[q[0]])); a = a / max(np.linalg.norm(a), 1e-9); F.append(tuple(range(len(V), len(V) + len(q)))); V += [v[k] for k in q]; U += [uv[k] for k in q]; n += [a] * len(q)
    return V, F, U, n


circle = lambda r, n: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
band = lambda w, t: [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]


def eyelet(p, out, r=.017, n=10):
    """ring of metal around a dark hole. out: where it looks to"""
    o = np.array(out, 'f8'); o /= np.linalg.norm(o); a = np.cross(o, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(o, a); v, uv, m = [], [], []
    for q, h in ((r, .000), (r * .82, .004), (r * .55, .003), (r * .5, -.001)):
        for k in range(n): c = a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n); v.append(tuple(np.array(p) + c * q + o * h)); uv.append((METAL[0] + c.dot(a) * .02, METAL[1] + c.dot(b) * .02)); m.append(o + c * (.8 if q == r else -.5 if q < r * .6 else .1))
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(3) for k in range(n)]
    v += v[3 * n:4 * n]; uv += [DARK] * n; m += [o] * n; f.append(tuple(range(4 * n, 5 * n)))
    if float(np.dot(normals(v, f)[n], o)) < 0: f = [tuple(reversed(q)) for q in f]
    m = np.array(m); return v, f, uv, m / np.linalg.norm(m, axis=1, keepdims=True), 'Canvas_Inside'


def roll(line, r, camo, n, ends, sheet, lumps=1.):
    """rolled-up cloth along a line, crumpled towards its ends. sheet(k, i): place on the sheet"""
    P = np.array(line, 'f8'); v, uv, m = [], [], []; L = len(P)
    for i, p in enumerate(P):
        d = P[min(i + 1, L - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(a, d); t = i / (L - 1)
        for k in range(n + 1):
            w = 2 * math.pi * k / n; q = r * (1 + lumps * (.07 * math.sin(3 * w + t * 17) + .05 * math.sin(2 * w - t * 41) + .04 * math.sin(5 * w + t * 67)) - (.10 if i in (0, L - 1) else 0)); c = a * math.cos(w) + b * math.sin(w); v.append(tuple(p + c * q)); m.append(c); uv.append(sheet(k / n, i))
    f = [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(L - 1) for k in range(n)]
    if float((normals(v, f) * np.array(m)).sum()) < 0: f = [tuple(reversed(q)) for q in f]
    out = [(v, f, uv, normals(v, f), 'Canvas' if camo else 'Canvas_Inside')]
    N = out[0][3]
    for i in range(L): N[i * (n + 1)] = N[i * (n + 1) + n] = (N[i * (n + 1)] + N[i * (n + 1) + n]) / np.linalg.norm(N[i * (n + 1)] + N[i * (n + 1) + n])
    if ends:
        for i in (0, L - 1):
            c = [v[i * (n + 1) + k] for k in range(n)]; d = P[i] - P[1 if i == 0 else L - 2]; d /= np.linalg.norm(d); mid = tuple(P[i] - d * .008); V = c + [mid]; F = [(k, (k + 1) % n, n) for k in range(n)]
            if float(normals(V, F)[n].dot(d)) < 0: F = [tuple(reversed(q)) for q in F]
            out.append((V, F, [(END[0] + .2 * math.cos(2 * math.pi * k / n), END[1] + .2 * math.sin(2 * math.pi * k / n)) for k in range(n)] + [END], np.array([d] * (n + 1)), 'Canvas_Inside'))
    return out


def loop(p, along, r, wide, over=None):
    """strap around a roll at p; over: goes on to that point, above the bar the roll hangs from"""
    p = np.array(p, 'f8'); d = np.array(along, 'f8'); d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(a, d)
    ring = [p + (a * math.cos(w) + b * math.sin(w)) * r for w in (2 * math.pi * k / 12 for k in range(12))]; out = [sweep(ring, band(.003, wide), WEB, close=True, twist=tuple(d))]
    c = p - b * r; out.append(sweep([c + a * .002 - b * .004, c - b * .05 + a * .012, c - b * .115 + a * .006], band(.003, wide * .8), WEB, twist=tuple(d)))      # the loose end
    q = p + a * r * (1 if a[0] * p[0] > 0 or abs(a[0]) < .5 else -1); o = (q - p) / np.linalg.norm(q - p); out.append(sweep([q - b * .017 + o * .003, q + b * .017 + o * .003], band(.005, wide + .012), METAL, twist=tuple(d)))      # buckle
    return out


def smooth_together(parts):
    """one normal where the edges of several pieces meet"""
    total = {}; key = lambda p: tuple(round(q, 4) for q in p)
    for p in parts:
        for v, n in zip(p[0], normals(p[0], p[1])): total[key(v)] = total.get(key(v), 0) + n
    return [np.array([total[key(v)] / max(np.linalg.norm(total[key(v)]), 1e-9) for v in p[0]]) for p in parts]
