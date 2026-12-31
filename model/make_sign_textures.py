"""Pictures of the number plate and one mask per character and symbol of the tactical signs. After the script of the LKW 2t mil; needs numpy and Pillow.
Usage: python model/make_sign_textures.py   -> addon Data/Trailers_Plate_BCR.tif, _Plate_Tape_BCR/_NMO.tif and Data/Signs/*_A.tif. The colour of the characters is in their materials (tools/build_addon.py)."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(H, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Trailers', 'Data'); OUT = os.path.join(DATA, 'Signs'); os.makedirs(OUT, exist_ok=True)
save = lambda name, im: im.convert('RGB').save(f'{OUT}/{name}_A.tif', compression='tiff_lzw')      # the engine reads opacity from the red channel
FONT = lambda k: ImageFont.truetype('bahnschrift.ttf', k); rng = np.random.default_rng(7)
def noise(w, h, sx, sy): return np.asarray(Image.fromarray((rng.random((max(2, int(h / sy) + 2), max(2, int(w / sx) + 2))) * 2 - 1).astype('f4'), 'F').resize((w, h), Image.BICUBIC))
def bcr(name, rgb, rough, size): Image.fromarray(np.dstack([rgb, rough]).clip(0, 255).astype('u1'), 'RGBA').resize(size, Image.BOX).save(f'{DATA}/Trailers_{name}_BCR.tif', compression='tiff_lzw')


def glyph(ch, wide=1., n=512):
    """one character on a surface of 40 x 64 mm, 58 mm high"""
    im = Image.new('L', (n, n)); f = FONT(400); x0, y0, x1, y1 = f.getbbox(ch); hx = f.getbbox('H'); k = 58 / (hx[3] - hx[1]); g = Image.new('L', (x1 - x0, y1 - y0)); ImageDraw.Draw(g).text((-x0, -y0), ch, font=f, fill=255)
    g = g.resize((max(1, round(min((x1 - x0) * k * wide, 37) / 40 * n)), max(1, round((y1 - y0) * k / 64 * n))), Image.LANCZOS); im.paste(g, ((n - g.width) // 2, (n - g.height) // 2)); return im


for c in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ': save('Sign_' + c, glyph(c).resize((128, 128), Image.LANCZOS))
save('Sign_Blank', Image.new('L', (16, 16)))


def plate_glyph(ch, w=50, h=84, k=12):
    """one character of a number plate on w x h mm, 75 mm high: the font as it is, which fits photo 186 (strokes 10.6 mm, 0 is 43 mm wide, Y 52 mm). Cut to the ink, getbbox also counts the space before it"""
    f = FONT(75 * k); hx = f.getbbox('H'); q = 75 * k / (hx[3] - hx[1]); im = Image.new('L', (200 * k, 200 * k)); ImageDraw.Draw(im).text((20 * k, 20 * k), ch, font=f, fill=255); g = im.crop(im.getbbox())
    g = g.resize((round(g.width * q), round(g.height * q)), Image.LANCZOS); im = Image.new('L', (w * k, h * k)); im.paste(g, ((w * k - g.width) // 2, (h * k - g.height) // 2)); return im


for c in '0123456789': save('Plate_' + c, plate_glyph(c).resize((128, 256), Image.LANCZOS))
# symbols: surface of 200 x 150 mm, 8 px per mm, frame 180 x 130 mm
P = 8; L = 7 * P; p = lambda x, y: ((100 + x) * P, (75 - y) * P)
def line(d, *q): d.line([p(*a) for a in q], fill=255, width=L, joint='curve')
def slash(d): line(d, (-87, -62), (87, 62))
def back(d): line(d, (-87, 62), (87, -62))
def oval(d): d.rounded_rectangle((*p(-58, 32), *p(58, -32)), 32 * P, outline=255, width=L)
cross = (lambda d: line(d, (-87, 0), (87, 0)), lambda d: line(d, (0, 62), (0, -62)))
def fdgo(d):
    """'FDGO Ultras': bar on the left, double lines, two lines of text. Its mark on top is the unit size Company"""
    d.rectangle((*p(-100, 75), *p(100, -75)), fill=0); d.rectangle((*p(-90, 65), *p(90, -65)), outline=255, width=5 * P); d.rectangle((*p(-90, 65), *p(-75, -65)), fill=255)
    for y in (52, -47): d.rectangle((*p(-75, y), *p(90, y - 5)), fill=255)
    f = ImageFont.truetype('bahnschrift.ttf', 40 * P); f.set_variation_by_name('Bold')
    for t, y in (('FDGO', 20), ('Ultras', -20)): d.text(p(7.5, y), t, font=f, fill=255, anchor='mm')
SYMBOL = {'None': None, 'Frame': (), 'Medical': cross, 'MedicalCentre': (*cross, lambda d: d.text(p(46, -36), 'SanZ', font=FONT(30 * P), fill=255, anchor='mm')),
          'Transport': (lambda d: d.ellipse((*p(-34, 34), *p(34, -34)), outline=255, width=L), lambda d: [line(d, (34 * math.cos(a), 34 * math.sin(a)), (-34 * math.cos(a), -34 * math.sin(a))) for a in (0, math.pi / 4, math.pi / 2, 3 * math.pi / 4)]),
          'Supply': (lambda d: line(d, (-87, -38), (87, -38)),), 'Signals': (lambda d: line(d, (-87, 62), (0, -20), (0, 20), (87, -62)),), 'Engineers': (lambda d: line(d, (-45, 22), (45, 22)), lambda d: [line(d, (x, 25), (x, -25)) for x in (-45, 0, 45)]),
          'Infantry': (slash, back), 'MechInfantry': (slash, back, oval), 'Armour': (oval,), 'Recon': (slash,), 'Artillery': (lambda d: d.ellipse((*p(-17, 17), *p(17, -17)), fill=255),), 'Headquarters': (lambda d: line(d, (-87, 38), (87, 38)),),
          'Maintenance': (lambda d: line(d, (-32, 0), (32, 0)), lambda d: d.arc((*p(-74, 24), *p(-26, -24)), 270, 90, fill=255, width=L), lambda d: d.arc((*p(26, 24), *p(74, -24)), 90, 270, fill=255, width=L)), 'FDGOUltras': (fdgo,)}
for n, fs in SYMBOL.items():
    im = Image.new('L', (200 * P, 150 * P)); d = ImageDraw.Draw(im)
    if fs is not None: d.rectangle((*p(-90, 65), *p(90, -65)), outline=255, width=L); [f(d) for f in fs]
    save('Symbol_' + n, im.resize((512, 512), Image.LANCZOS))
for n, dots, bars in (('None', 0, 0), ('Squad', 1, 0), ('Section', 2, 0), ('Platoon', 3, 0), ('Company', 0, 1), ('Battalion', 0, 2), ('Regiment', 0, 3)):
    im = Image.new('L', (100 * P, 30 * P)); d = ImageDraw.Draw(im); k = dots or bars
    for i in range(k): x = 50 + (i - (k - 1) / 2) * 18; d.ellipse(((x - 6) * P, 10 * P, (x + 6) * P, 22 * P), fill=255) if dots else d.rectangle(((x - 3.5) * P, 4 * P, (x + 3.5) * P, 30 * P), fill=255)
    save('Echelon_' + n, im.resize((256, 128), Image.LANCZOS))

# ---- plates: everything but the digits. 1 px = 540 mm / 2048, x0 and y0 are pixels. The places of the digits are in t15.py
N = 2048; K = N / 540; im = Image.new('RGB', (N, N), (196, 196, 192)); d = ImageDraw.Draw(im)


def plate(x0, y0, w, h, flag, items, seal, frame=1.6, dash=(9, 4), screw=(12, 4, (98, 96, 92))):
    B = lambda a, b: (x0 + a * w * K, y0 + b * h * K); d.rounded_rectangle((*B(.004, .012), *B(.996, .988)), 5 * K, outline=(24, 24, 24), width=round(frame * K))
    a, b = B(*flag[:2]), B(*flag[2:]); t = (b[1] - a[1]) / 3
    for i, c in enumerate(((22, 22, 22), (186, 30, 24), (226, 172, 32))): d.rectangle((a[0], a[1] + i * t, b[0], a[1] + (i + 1) * t), fill=c)
    for ch, x, y, high in items:      # the letter is drawn like the digits, the dash as a bar
        if ch == '-': q = B(x, y); d.rectangle((q[0] - dash[0] * K * high / 75, q[1] - 14 * K * high / 75 - dash[1] * K, q[0] + dash[0] * K * high / 75, q[1] - 14 * K * high / 75 + dash[1] * K), fill=(18, 18, 18)); continue
        g = plate_glyph(ch, 60).resize((round(60 * K * high / 75), round(84 * K * high / 75)), Image.LANCZOS); q = B(x, y); im.paste((18, 18, 18), (round(q[0] - g.width / 2), round(q[1] - g.height / 2)), g)
    q, r = B(*seal[:2]), seal[2] * K; e = lambda f: (q[0] - r * f, q[1] - r * f, q[0] + r * f, q[1] + r * f)      # seal: ring, and an eagle too small to need detail
    if r > 8 * K:      # ring of small grey letters, too small to read: strokes
        for i in range(34): u, v = math.cos(2 * math.pi * i / 34), math.sin(2 * math.pi * i / 34); d.line((q[0] + .80 * r * u, q[1] + .80 * r * v, q[0] + .98 * r * u, q[1] + .98 * r * v), fill=(120, 120, 118), width=round(1.1 * K))
        r *= .55
    d.polygon([(q[0] + r * x, q[1] + r * y) for x, y in ((0, -1), (.18, -.7), (.2, -.45), (.95, -.75), (.9, .1), (.45, .15), (.3, .5), (.5, .95), (0, .75), (-.5, .95), (-.3, .5), (-.45, .15), (-.9, .1), (-.95, -.75), (-.2, -.45), (-.18, -.7))], fill=(28, 28, 28))
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): s, z = screw[0], screw[1] * K; q = B(a + (1 - 2 * a) * s / w, b + (1 - 2 * b) * s / h); d.ellipse((q[0] - z, q[1] - z, q[0] + z, q[1] + z), fill=screw[2], outline=(60, 58, 55))


plate(0, 0, 540, 110, (.037, .24, .108, .78), (('Y', .170, .5, 75), ('-', .285, .5, 75)), (.285, .72, 6))
plate(0, 120 * K, 340, 200, (15 / 340, 68 / 200, 54.5 / 340, 142 / 200), (('Y', 113 / 340, 56 / 200, 75), ('-', 169 / 340, 60 / 200, 75)), (170 / 340, 76 / 200, 17), 3, (12, 5.5), (10, 7, (150, 151, 147)))      # of two lines, for trailers, below the long one. Places in mm from photo 186, straightened
a = np.asarray(im, 'f4'); dirt = np.clip(.07 + .04 * noise(N, N, 300, 200) + .035 * noise(N, N, 24, 18), 0, .5); 
for y0, h in ((0, 110), (120, 200)): y = (np.arange(N) / K - y0) / h; dirt += (np.clip((y - .70) * .7, 0, .22) * ((y >= 0) & (y <= 1)))[:, None]
a = a * (1 - dirt[..., None]) + np.array((104, 94, 74), 'f4') * dirt[..., None]; Image.fromarray(np.dstack([a, 120 + 130 * dirt]).clip(0, 255).astype('u1'), 'RGBA').resize((1024, 1024), Image.BOX).save(f'{DATA}/Trailers_Plate_BCR.tif', compression='tiff_lzw')
# ---- olive fabric tape, stuck on by hand in strips of 5 cm, one over the other
col = np.zeros((N, N, 4), 'f4'); col[..., :3] = (76, 80, 55); col[..., 3] = 172; nmo = np.zeros((N, N, 4), 'f4'); nmo[...] = (.5, .5, 0, 1)
for y0, w, h, strips in ((0, 540, 110, ((20, -.012, -.05), (92, .010, .04), (55, .006, 0))), (120, 340, 200, ((22, .010, .04), (105, -.014, -.04), (178, .008, .03), (65, .006, 0), (142, -.006, .02)))):
    if y0: kept, rng = rng, np.random.default_rng(11)      # leaves the other pictures as they are
    W, HH = round(w * K), round(h * K); y, x = np.mgrid[0:HH, 0:W].astype('f4'); tone = np.zeros((HH, W), 'f4'); shade = np.ones((HH, W), 'f4'); up = np.zeros((HH, W), 'f4'); mm = K / 1.97      # sizes in the Fennek's pixels of 1.97 per mm
    for centre, slope, colour in strips:
        top = (centre - 25) * K + (x - W / 2) * slope + noise(W, HH, 60 * mm, HH)[0] * 1.2 * mm; low = top + 50 * K; on = np.clip(np.minimum(y - top, low - y) / mm + .5, 0, 1); near = np.exp(-np.maximum(np.maximum(top - y, y - low), 0) / 3.5 / mm) * (1 - on)
        shade = np.where(on > .5, 1, shade * (1 - .45 * near)); tone = tone * (1 - on) + colour * on; up += on * 1.6
    crease = np.zeros((HH, W), 'f4')
    for _ in range(18): cx, cy, t, l = rng.uniform(0, W), rng.uniform(0, HH), rng.normal(1.45, .35), rng.uniform(25, 90) * mm; u = (x - cx) * np.cos(t) + (y - cy) * np.sin(t); v = -(x - cx) * np.sin(t) + (y - cy) * np.cos(t) + 4 * mm * np.sin(u / 23 / mm); crease += rng.uniform(.6, 1.5) * np.exp(-(v / 2.2 / mm) ** 2 - (u / l) ** 2)
    crease += .9 * noise(W, HH, 45 * mm, 30 * mm); weave = .10 * np.sin(x * 2 * np.pi / 5 / mm) + .07 * np.sin(y * 2 * np.pi / 5 / mm); up += crease + weave; soil = np.clip(noise(W, HH, 120 * mm, 60 * mm) * .5 + noise(W, HH, 22 * mm, 16 * mm) * .35, -1, 1)
    k = (1 + tone + .05 * crease + .25 * weave + .10 * soil) * shade; mud = np.clip((y / HH - .72) * 1.6 + soil * .3, 0, .4)[..., None]; rgb = np.stack([k * c for c in (76, 80, 55)], -1) * (1 - mud) + np.array((92, 80, 60)) * mud
    gy, gx = np.gradient(up); n = np.stack([-gx * .55 * mm, -gy * .55 * mm, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); r = round(y0 * K)
    col[r:r + HH, :W] = np.dstack([rgb, 172 + 22 * soil + 25 * mud[..., 0]]); nmo[r:r + HH, :W] = np.dstack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.zeros((HH, W)), shade])
    if y0: rng = kept
for name, q in (('BCR', col), ('NMO', nmo * 255)): Image.fromarray(q.round().clip(0, 255).astype('u1'), 'RGBA').resize((1024, 1024), Image.BOX).save(f'{DATA}/Trailers_Plate_Tape_{name}.tif', compression='tiff_lzw')
print('SIGNS', len(os.listdir(OUT)))
