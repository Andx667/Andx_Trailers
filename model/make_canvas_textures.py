"""Cloth of the canvas, unrolled as canvas.py lays it on the sheet: Trailers_Canvas_BCR plain olive, Trailers_Canvas_Camo_BCR in flecktarn colours, Trailers_Canvas_NMO folds, seams and weave for both. Needs numpy and Pillow.
Camouflage traced by hand: left side photo 184, front 182, flap 194, right side 178 by eye (slanting). The roof is a guess that connects the bands. Run: python model/make_canvas_textures.py"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; import canvas as C
N, F = 2048, 'float32'; PM = N / C.SHEET; OUT = os.path.join(H, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Trailers', 'Data')
fx, fy = np.fft.fftfreq(N, 1 / N)[:, None], np.fft.rfftfreq(N, 1 / N)[None]


def noise(seed, lo, hi, p=0., sx=1., sy=1.):
    """seamless noise with lo..hi waves over the sheet; sx, sy stretch it to folds"""
    r = np.hypot(fx * sy, fy * sx); f = np.where(r > 0, r, 1); n = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).standard_normal((N, N))) * np.exp(-(f / hi) ** 4) * (1 - np.exp(-(f / lo) ** 4)) * f ** -p * (r > 0), s=(N, N)); return ((n - n.mean()) / n.std()).astype(F)


step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); lin = lambda *c: ((np.array(c, F) / 255 + .055) / 1.055)[None, None] ** 2.4
# ---- places on the photos -> metres on the sheet. Photos of refs/ulrich_anh127, pixels of the 800 wide file
Z, S = [p[1] for p in C.HALF[:9]], C.ARC[:9]
side = lambda z: float(np.interp(z, Z, S)) if z <= Z[-1] else S[-1] + (z - Z[-1]) * 1.7      # above the eave the roof is seen flat, so it is stretched there
left = lambda x, y: (C.MAIN[0] + side(1.730 + (212 - y) / 170 * .885), C.MAIN[1] + 1.186 - (x - 252) / 500 * 2.70 - C.REAR)      # 184
right = lambda u, v: (C.MAIN[0] + C.ARCH - side(1.730 + v * .885), C.MAIN[1] + u * C.LONG)      # 178, slanting: share of the length from the rear and of the height, by eye
top = lambda x, y: (C.MAIN[0] + C.ARCH / 2 + x, C.MAIN[1] + y - C.REAR)
front = lambda x, y: C.front_uv(-(x - 411) / 139, 1.730 + (205 - y) / 178 * 1.12)      # 182
rear = lambda x, y: C.rear_uv((x - 407) / 329, 1.730 + (388 - y) / 384 * 1.12)      # 194
SHAPES = [
    (left, 'B', [(240, 52), (258, 48), (290, 10), (322, 10), (322, 47), (378, 50), (395, 71), (450, 71), (475, 80), (499, 98), (494, 114), (474, 124), (479, 148), (497, 170), (546, 186), (610, 189), (610, 240), (388, 240), (364, 199), (352, 176), (308, 151), (286, 124), (265, 106), (240, 92)]),
    (left, 'N', [(553, 10), (628, 10), (609, 41), (598, 66), (594, 95), (571, 124), (538, 122), (531, 91), (530, 66)]),
    (left, 'B', [(628, 10), (770, 10), (770, 92), (738, 73), (714, 70), (696, 91), (688, 124), (672, 141), (677, 157), (662, 174), (638, 197), (620, 240), (560, 240), (609, 189), (609, 157), (598, 139), (566, 124), (594, 95), (598, 66), (609, 41)]),
    (left, 'N', [(770, 176), (720, 186), (702, 203), (698, 240), (770, 240)]),
    (right, 'N', [(.62, -.1), (.60, .18), (.67, .42), (.70, .70), (.74, .95), (.84, 1.02), (.90, .84), (.86, .52), (.80, .26), (.76, .08), (.70, -.1)]),
    (right, 'B', [(.17, 1.4), (.20, 1.05), (.27, .74), (.36, .60), (.46, .52), (.55, .60), (.60, .80), (.62, 1.1), (.60, 1.4)]), (right, 'B', [(.27, -.1), (.29, .20), (.36, .38), (.46, .40), (.53, .28), (.56, .10), (.57, -.1)]),
    (right, 'B', [(.88, 1.4), (.90, 1.02), (.94, .72), (1.1, .62), (1.1, 1.4)]), (right, 'N', [(.06, -.1), (.08, .24), (.14, .36), (.20, .28), (.23, .08), (.22, -.1)]), (right, 'B', [(-.1, .55), (.05, .60), (.09, .80), (.05, 1.02), (-.1, 1.05)]),
    (top, 'B', [(-1.2, 1.3), (-.55, 1.3), (-.30, .95), (-.42, .62), (-.70, .55), (-1.2, .62)]), (top, 'N', [(-1.2, -.42), (-.60, -.36), (-.22, -.10), (-.05, -.30), (-.30, -.72), (-.72, -.86), (-1.2, -.84)]),
    (top, 'B', [(-1.2, -.84), (-.72, -.86), (-.30, -.74), (.10, -1.00), (.16, -1.7), (-1.2, -1.7)]), (top, 'N', [(-.14, 1.3), (-.10, .92), (.22, .74), (.50, .90), (.62, 1.3)]), (top, 'B', [(.62, 1.3), (.50, .90), (.74, .72), (1.2, .80), (1.2, 1.3)]),
    (top, 'B', [(1.2, .16), (.70, .20), (.34, .06), (.26, -.38), (.52, -.78), (.90, -1.02), (1.2, -1.02)]),
    (front, 'B', [(250, 42), (268, 30), (290, 20), (320, 28), (322, 62), (330, 82), (364, 93), (380, 112), (386, 145), (402, 166), (425, 149), (442, 136), (466, 125), (470, 116), (496, 104), (492, 60), (496, 20), (580, 20), (580, 124), (558, 132), (524, 137), (491, 153), (466, 178), (458, 230), (355, 230), (359, 178), (334, 157), (309, 137), (268, 116), (250, 100)]),
    (front, 'N', [(400, 10), (496, 10), (498, 78), (492, 112), (471, 118), (450, 99), (434, 82), (421, 58), (404, 42)]), (front, 'N', [(250, 192), (270, 190), (274, 230), (250, 230)]), (front, 'N', [(541, 194), (580, 186), (580, 230), (538, 230)]),
    (rear, 'B', [(78, 72), (177, 47), (252, 47), (301, 97), (322, 188), (285, 230), (239, 263), (185, 238), (127, 188), (98, 147)]), (rear, 'N', [(434, -10), (608, -10), (612, 55), (566, 97), (517, 130), (471, 184), (455, 130), (446, 64)]),
    (rear, 'B', [(492, 171), (525, 130), (575, 93), (624, 47), (800, 47), (800, 420), (475, 420), (467, 366), (351, 362), (341, 304), (417, 287), (475, 279), (492, 246)]), (rear, 'N', [(349, 370), (393, 366), (459, 374), (471, 420), (347, 420)])]
BOX = {'main': (.01, .01, C.MAIN[0] + C.ARCH + .05, 3.10), 'front': (.0, 3.11, 2.345, 4.27), 'rear': (2.35, 3.11, 4.69, 4.27)}


def smooth(p, turns=2):
    """traced corners become the soft curves of a sprayed edge"""
    for _ in range(turns): p = [q for a, b in zip(p, p[1:] + p[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return p


def mask(colour):
    im = Image.new('L', (N, N))
    for own, (x0, y0, x1, y1) in BOX.items():      # every piece for itself, so that nothing runs over to its neighbour
        t = Image.new('L', (N, N)); q = ImageDraw.Draw(t); mine = {'main': (right, left, top), 'rear': (rear,), 'front': (front,)}[own]
        for at, c, p in SHAPES:
            if at in mine: q.polygon([(a * PM, N - b * PM) for a, b in smooth([at(*k) for k in p])], fill=255 if c == colour else 0)
        b = (int(x0 * PM), int(N - y1 * PM), int(x1 * PM), int(N - y0 * PM)); im.paste(t.crop(b), b[:2])
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(.018 * PM)), F) / 255; a = np.asarray(im.filter(ImageFilter.GaussianBlur(.05 * PM)), F) / 255
    return np.clip(((.55 * m + .45 * a) + noise(5, 10, 70, 1.) * .05 - .5) / .10 + .5, 0, 1)


v, u = np.meshgrid((N - .5 - np.arange(N)) / PM, (np.arange(N) + .5) / PM, indexing='ij'); u, v = u.astype(F), v.astype(F); s, y = u - C.MAIN[0], v - C.MAIN[1] + C.REAR; main = ((v < 3.11) & (u < C.MAIN[0] + C.ARCH + .05)); arc = np.minimum(s, C.ARCH - s); eave = C.ARC[C.EAVE]
wall = (v >= 3.11) & (v < 4.30) & (u < 2.35); flap = (v >= 3.11) & (v < 4.30) & (u >= 2.35) & (u < 4.70); extra = ~(main | flap | wall); fz, fxm = v - C.WALL_R[1] + C.HEM, u - C.WALL_R[0] - C.WALL; wz, wx = v - C.WALL_F[1] + C.HEM, C.WALL_F[0] + C.WALL - u
wide = np.where(s < C.ARCH / 2, -1, 1)
# ---- folds, heights in metres
H_ = np.zeros((N, N), F); drape = noise(4, 4, 45, 1.2, 1, 5); drape2 = noise(6, 5, 70, .9, 5, 1); crease = noise(8, 8, 60, 1.); R = np.random.default_rng(21)


def fold(a, b, angle, length, w, high, bend=0.):
    """one crease of the cloth from a place on the sheet: sharp on one side, soft on the other, running out at both ends"""
    r = length + .06; x0, x1, y0, y1 = max(0, int((a - r) * PM)), min(N, int((a + r) * PM)), max(0, int(N - (b + r) * PM)), min(N, int(N - (b - r) * PM))
    if x1 <= x0 or y1 <= y0: return
    k = np.s_[y0:y1, x0:x1]; dx, dy = u[k] - a, v[k] - b; l = (dx * np.cos(angle) + dy * np.sin(angle)) / length; d = -dx * np.sin(angle) + dy * np.cos(angle) + bend * length * l * l; w = w * (.6 + .8 * np.clip(np.abs(l), 0, 1))
    H_[k] += np.where(main[k] == main[int(np.clip(N - b * PM, 0, N - 1)), int(np.clip(a * PM, 0, N - 1))], high * np.exp(-np.where(d > 0, d / w, d / (2.2 * w)) ** 2) * np.clip(1 - np.abs(l), 0, 1) ** 1.3, 0)


hang = main * step(eave - arc, .02, .20); ends = np.minimum(y - C.REAR, C.FRONT - y); H_ += hang * .0046 * drape      # sides: long soft folds that run down
for s0, up in ((C.MAIN[0], 0), (C.MAIN[0] + C.ARCH, np.pi)):      # angle 0 runs across the sheet from the left hem to the eave
    for e in C.EYES:      # pulled up from every eyelet like a fan
        for _ in range(6): q = up + R.uniform(-.75, .75); l = R.uniform(.10, .34); c = .05 + l * .9; fold(s0 + np.cos(q) * c, C.MAIN[1] + e - C.REAR + np.sin(q) * c, q, l, R.uniform(.006, .014), R.uniform(.0012, .0030), R.uniform(-.2, .2))
    for end, turn in ((C.REAR, 1), (C.FRONT, -1)):      # slanting from the upper corners down to the middle
        for _ in range(16): c = R.uniform(.12, .75); w = R.uniform(.05, .75); q = np.pi / 2 + R.uniform(.35, 1.05) * turn * (1 if up == 0 else -1); fold(s0 + np.cos(up) * c, C.MAIN[1] + end - C.REAR + turn * w, q, R.uniform(.12, .42), R.uniform(.008, .018), R.uniform(.0014, .0034), R.uniform(-.25, .25))
    for _ in range(46): c = R.uniform(.12, .82); fold(s0 + np.cos(up) * c, C.MAIN[1] + R.uniform(.1, 2.6), up + R.normal(0, .55), R.uniform(.06, .26), R.uniform(.005, .012), R.uniform(.0008, .0020), R.uniform(-.3, .3))
H_ += (main & (arc >= eave - .1)) * step(arc, eave - .05, eave + .12) * (.0011 * drape2 + .0006 * crease)
for _ in range(110): a = R.uniform(eave + .08, C.ARCH - eave - .08); fold(C.MAIN[0] + a, C.MAIN[1] + R.uniform(.05, 2.65), R.normal(0, .5), R.uniform(.05, .24), R.uniform(.005, .012), R.uniform(.0005, .0014), R.uniform(-.3, .3))      # roof: taut, short ones across
bars = [C.ARC[11], C.ARC[15]]      # the cloth lies on the poles
for b in bars: H_ += main * .0016 * np.exp(-((arc - b) / .022) ** 2)
bows = [1.094, -.165, -1.424]
for b in bows: H_ += main * (arc > eave) * .0018 * np.exp(-((y - b) / .022) ** 2)      # and on the bows
H_ += (flap | wall) * (.0040 * noise(9, 4, 45, 1.2, 5, 1) + .0004 * crease)
for a, b in (C.WALL_R, C.WALL_F):
    for _ in range(95): fold(a + R.uniform(.08, 2 * C.WALL - .08), b + R.uniform(.05, .95), np.pi / 2 + R.normal(0, .5), R.uniform(.08, .36), R.uniform(.006, .014), R.uniform(.0008, .0026), R.uniform(-.25, .25))
    for s_ in (-1, 1):      # from the tied corners down to the middle
        for _ in range(12): c, d = R.uniform(.35, 1.0), R.uniform(.15, .85); fold(a + C.WALL + s_ * c, b + d, np.pi / 2 - s_ * R.uniform(.35, .95), R.uniform(.12, .40), R.uniform(.008, .018), R.uniform(.0014, .0032), R.uniform(-.25, .25))
# ---- seams: two rows of stitches along a doubled edge
stitch = np.zeros((N, N), F); raised = np.zeros((N, N), F)


def seam(d, along, where, w=.032):
    """d: distance across, the cloth lies double from 0 to w"""
    global stitch, raised
    raised = np.maximum(raised, where * step(d, -.002, .001) * step(-d, -w - .002, -w + .001))
    for e in (.005, w - .005): stitch = np.maximum(stitch, where * np.exp(-((d - e) / .0016) ** 2) * (np.sin(along * 2 * np.pi / .0095) * .35 + .65))


mainv = main & (y > C.REAR - C.COLLAR) & (y < C.FRONT + .03)
seam(arc, y, mainv, .045); seam(arc - eave + .016, y, mainv)      # hem and eave
seam(y + .165, s, mainv)      # webs of cloth, the seam in the middle shows in photo 184
for b in (C.REAR + .03, C.FRONT - .062): seam(y - b, s, mainv)
seam(C.REAR - C.COLLAR + .036 - y, s, mainv, .024)
for d, a, w in ((fz - C.HEM, fxm, flap), (fxm + 1.09, fz, flap), (1.09 - fxm, fz, flap), (wz - C.HEM, wx, wall)): seam(d, a, w)
H_ += .0007 * raised - .0005 * stitch
patch = np.zeros((N, N), F)      # doubled cloth below the eyelets
for e in C.EYES: patch = np.maximum(patch, main * step(.034 - np.maximum(np.abs(y - e), np.abs(arc - .05)), 0, .002))
for e in (-.40, 0, .40): patch = np.maximum(patch, flap * step(.034 - np.maximum(np.abs(fxm - e), np.abs(fz - 1.771)), 0, .002))
for e in C.EYES_F: patch = np.maximum(patch, wall * step(.034 - np.maximum(np.abs(wx - e), np.abs(wz - 1.771)), 0, .002))
H_ += .0006 * patch; pucker = noise(12, 60, 220, .3); H_ += .00025 * pucker * np.clip(raised + patch, 0, 1)
# ---- samples: rope, webbing, metal, hole, rolled-up end
low_ = v < 4.29; rope = extra & (u < 4.41) & low_ & (u > 4.3) & (v < 3.1); web = extra & (u >= 4.41) & (u < 4.54) & (v < 3.1); metal = extra & (u >= 4.54) & (u < 4.66) & (v < 3.1); dark = extra & (u >= 4.66) & (u < 4.78) & (v < 3.1); pole = extra & (u >= 4.78); spiral = extra & ~low_ & (u < 4.785)
twist = np.sin((u * 1.0 + v * .9) * 2 * np.pi / .0095); ribs = np.sin(v * 2 * np.pi / .0072) * .6 + np.sin(u * 2 * np.pi / .009) * .4; rr, an = np.hypot(u - C.END[0], v - C.END[1]), np.arctan2(v - C.END[1], u - C.END[0]); turns = np.cos((rr / .034 - an / (2 * np.pi) + .15 * crease) * 2 * np.pi)
H_ = np.where(rope, .0011 * twist, H_); H_ = np.where(web, .0004 * ribs, H_); H_ = np.where(spiral, .004 * turns, H_); H_ = np.where(metal | dark | pole, 0, H_).astype(F)
# ---- normals
weave = noise(3, 300, 900); dv, du = np.gradient(H_ * PM); nx, ny = -du, dv; empty = metal | dark | pole; k = .05 * ~empty; nx = nx + k * noise(13, 300, 900); ny = ny + k * weave; ln = np.sqrt(nx * nx + ny * ny + 1)
low = np.fft.irfft2(np.fft.rfft2(H_) * np.exp(-2 * (np.pi * .022 * PM / N) ** 2 * (fx ** 2 + fy ** 2)), s=(N, N)).astype(F); ao = np.clip(1 + (H_ - low) * 60, .62, 1); ao = np.clip(ao - .10 * stitch, 0, 1); ao = np.where(spiral, .70 + .30 * np.clip(turns * .5 + .5, 0, 1), ao); ao = np.where(dark, .3, ao)


def save(name, rgb, a):
    q = (np.dstack([rgb, a]) * 255).round().clip(0, 255).astype('uint8'); Image.fromarray(q, 'RGBA').save(os.path.join(OUT, f'Trailers_{name}.tif'), compression='tiff_lzw')


save('Canvas_NMO', np.dstack([nx / ln * .5 + .5, -ny / ln * .5 + .5, metal * .85]), ao)
# ---- colours: bleached on top, dusty along the hem, rubbed on the poles and seams, darker where water runs down
cloud, blot, fine = noise(1, 1, 12, 1.), noise(2, 10, 80, .8), noise(11, 80, 400, .3); height = np.where(main, arc, np.where(flap, fz, wz) - C.HEM); streak = np.clip(noise(7, 12, 160, .6, 1, 14), 0, 3) * main * (arc < eave) * step(arc, 0, .5)
dirt = np.clip(step(-height, -.42, -.02) * .26 * (1 + .35 * blot) + .04 * cloud + .03 * streak, 0, .5) * ~extra
rub = np.zeros((N, N), F)
for b in bars: rub = np.maximum(rub, main * np.exp(-((arc - b) / .014) ** 2) * np.clip(.34 + .10 * blot, 0, 1))
for b in bows: rub = np.maximum(rub, main * (arc > eave) * np.exp(-((y - b) / .014) ** 2) * np.clip(.30 + .10 * blot, 0, 1))
rub = np.maximum(rub, np.clip(raised * step(np.abs(H_ - low), 0, .0006) * (.20 + .25 * fine), 0, .5)); light = 1 + .07 * cloud + .05 * blot + .035 * fine + .05 * weave + np.clip((H_ - low) * 30, -.12, .12) + .05 * step(arc, eave, eave + .2) * main
black, brown = mask('B'), mask('N'); brown = brown * (1 - black); olive = np.broadcast_to(np.array([.066, .066, .044], F), (N, N, 3)); camo = np.broadcast_to(lin(64, 71, 52), (N, N, 3)).copy()
for m, c in ((brown, (82, 66, 55)), (black, (42, 42, 42))): camo += (lin(*c) - camo) * m[..., None]
for name, col in (('Canvas_BCR', olive), ('Canvas_Camo_BCR', camo)):
    c = np.where(extra[..., None], olive, col); c = c * light[..., None]; c = c + (np.array([.105, .105, .08], F) - c) * (rub * .5)[..., None]; c = c + (np.array([.085, .072, .052], F) - c) * dirt[..., None]; c = c * (1 - .35 * stitch)[..., None]
    for w, q in ((rope, np.array([.115, .105, .070], F) * (1 + .28 * twist + .12 * fine)[..., None]), (web, np.array([.092, .092, .060], F) * (1 + .12 * ribs + .08 * fine)[..., None]), (metal, np.array([.10, .10, .095], F) * (1 + .15 * blot)[..., None]), (dark, np.full((N, N, 3), .006, F)), (pole, np.array([.060, .068, .042], F) * (1 + .10 * blot + .06 * fine)[..., None]), (spiral, olive * (.68 + .32 * np.clip(turns * .5 + .5, 0, 1) + .05 * fine)[..., None])): c = np.where(w[..., None], q, c)
    save(name, srgb(np.clip(c, 0, 1)), np.where(metal, .55, np.clip(.88 + .03 * cloud + .04 * dirt - .03 * rub, 0, 1)))
print('CANVAS black %.2f brown %.2f arch %.2f m' % (black[main].mean(), brown[main].mean(), C.ARCH))
