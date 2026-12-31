"""Surfaces of the trailers. After the script of the LKW 2t mil; needs numpy and Pillow. Usage: python model/make_surfaces.py [Paint] [T15] [T15Bed] [KPA] [KPAIn] [GEN] [GENIn] [WTR] [WTRIn] [Water] [TFK] [TFKRoof] [TFKTop] [Kitchen] [Wreck]     (nothing named: all, one after the other; three at a time can run side by side)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; import camo_pattern as CP
Image.MAX_IMAGE_PIXELS = None; OUT = os.path.join(H, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Trailers', 'Data'); N, T, F = 4096, 2048, 'float32'; TODO = sys.argv[1:] or ['Paint', 'T15', 'T15Bed', 'KPA', 'KPAIn', 'GEN', 'GENIn', 'WTR', 'WTRIn', 'Water', 'TFK', 'TFKRoof', 'TFKTop', 'Kitchen', 'Wreck']
fx = np.fft.fftfreq(T, 1 / T)[:, None]; fy = np.fft.rfftfreq(T, 1 / T)[None]; R = np.hypot(fx, fy)


def noise(seed, lo, hi, p=0., full=True):
    """seamless noise with lo..hi waves per tile, mean 0, deviation 1"""
    s = np.fft.rfft2(np.random.default_rng(seed).standard_normal((T, T))); f = np.where(R > 0, R, 1); n = np.fft.irfft2(s * np.exp(-(f / hi) ** 4) * (1 - np.exp(-(f / lo) ** 4)) * f ** -p * (R > 0), s=(T, T))
    n = ((n - n.mean()) / n.std()).astype(F); return np.tile(n, (2, 2)) if full else n


def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def srgb(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)


def save(name, *ch, size=N):
    a = (np.dstack(ch) * 255).round().clip(0, 255).astype('uint8'); im = Image.fromarray(a, 'RGBA' if a.shape[2] == 4 else 'RGB')
    if name.startswith('T15Bed'): size //= 2      # half the pixels are still 420 per metre
    if size != N: im = im.resize((size, size), Image.BOX)
    im.save(os.path.join(OUT, f'Trailers_{name}.tif'), compression='tiff_lzw')


def paint(S=CP.T15, name='Paint_Flecktarn_BCR', plain=False):
    """plain: the same green without the shapes, for trailers that carry no camouflage"""
    pm = N / S.SHEET; wob, cloud, blot, fine = noise(5, 12, 70, 1.), noise(11, 2, 60, 1.2), noise(71, 3, 26, 1.1), noise(12, 60, 500, .5)
    def shapes(colour):
        im = Image.new('L', (N, N))
        for v, polys in S.VIEW.items():
            ox, oy, w, h = S.AREA[v]; a0, b0 = S.ORIGIN[v]; t = Image.new('L', (int(w * pm) + 1, int(h * pm) + 1)); q = ImageDraw.Draw(t)
            for c, p in polys: q.polygon([((x - a0) * pm, t.height - (y - b0) * pm) for x, y in p], fill=255 if c == colour else 0)
            im.paste(t, (int(ox * pm), N - int(oy * pm) - t.height))
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(.05 * pm)), F) / 255; return np.clip((m - .5 + wob * .035) / .16 + .5, 0, 1)      # sprayed: round corners, soft edge
    black = shapes('B'); brown = shapes('N') * (1 - black); C = lambda *c: np.array(c, F)[None, None]
    a = np.broadcast_to(C(66, 72, 56), (N, N, 3)).copy()
    for m, c in () if plain else ((brown, (80, 67, 58)), (black, (43, 43, 42))): a += (C(*c) - a) * m[..., None]
    a *= (1 + .05 * cloud + .012 * fine + .035 * blot)[..., None]; k = 4 if plain else 1; save(name, a[::k, ::k] / 255, (.72 + .035 * cloud + .02 * fine)[::k, ::k])
    if plain or S is not CP.T15: return
    print('PAINT', name, 'black %.2f brown %.2f' % (black.mean(), brown.mean()))
    h = noise(31, 160, 900, .4, False) * .4; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .006; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .006; z = 1 / np.sqrt(1 + dx * dx + dy * dy)
    save('Paint_NMO', -dx * z * .5 + .5, -dy * z * .5 + .5, np.zeros((T, T)), np.ones((T, T)))


# swatches in the order of SWATCH in game_export.py: colour (linear), roughness, metal, kind; kind: worn colour, roughness, metal, amount of wear, grain in the normals, dirt in recesses
WHAT = [((.017, .017, .0175), .90, 0, 'rubber'), ((.024, .025, .024), .62, .25, 'coat'), ((.58, .58, .56), .55, 0, 'plastic'), ((.010, .030, .42), .15, 0, 'gloss'), ((.56, .57, .57), .12, .75, 'gloss'), ((.42, .012, .010), .30, 0, 'gloss'), ((.62, .14, .012), .30, 0, 'gloss'), ((.48, .48, .47), .30, 1, 'metal'), ((.42, .43, .43), .50, .7, 'alu'),
        ((.120, .100, .078), .58, 0, 'leather'), ((.018, .018, .019), .60, 0, 'pad'), ((.085, .040, .034), .75, 0, 'leather'), ((.075, .058, .046), .85, 0, 'mat'), ((.030, .031, .032), .88, 0, 'mat'), ((.010, .160, .420), .40, 0, 'plastic'), ((.75, .62, .02), .40, 0, 'plastic'), ((.150, .130, .085), .95, 0, 'cloth'), ((.30, .29, .25), .90, 0, 'cloth'), ((.17, .13, .06), .45, .8, 'metal'),
        ((.60, .555, .435), .55, 0, 'wall'), ((.68, .66, .585), .45, 0, 'enamel'), ((.150, .158, .158), .80, 0, 'mat'), ((.055, .045, .036), .50, 0, 'leather'), ((.050, .052, .036), .88, 0, 'cloth'), ((.115, .078, .045), .97, 0, 'cloth'), ((.010, .160, .500), .45, 0, 'plastic'), ((.70, .20, .02), .45, 0, 'plastic'), ((.45, .012, .010), .30, 0, 'enamel'), ((.70, .74, .74), .40, 0, 'wall'), ((.70, .70, .68), .55, 0, 'plastic'), ((.72, .73, .74), .06, 1, 'gloss'), ((.42, .32, .17), .70, 0, 'plastic'),
        ((.075, .055, .042), .80, 0, 'wood'), ((.040, .041, .043), .78, 0, 'foam'), ((.105, .110, .070), .92, 0, 'cloth'), ((.70, .70, .68), .55, 0, 'plastic'), ((.62, .20, .02), .35, 0, 'plastic'),
        ((.019, .0195, .021), .74, .12, 'gun'), ((.160, .160, .155), .35, 1, 'metal'), ((.420, .260, .090), .35, 1, 'metal'),
        ((0, 0, 0), 1, 0, 'mat'), ((.20, .22, .23), .55, 0, 'plastic'), ((.012, .035, .15), .90, 0, 'cloth'), ((.10, .045, .022), .22, 0, 'gloss'), ((.36, .295, .20), .45, .35, 'alu'), ((.052, .062, .038), .82, 0, 'cloth'), ((.33, .47, .33), .50, 0, 'wall'), ((.080, .078, .052), .55, 0, 'leather'), ((.075, .080, .044), .60, 0, 'kit'), ((.50, .47, .39), .45, 0, 'enamel'),
        ((.062, .092, .038), .62, 0, 'crate'), ((.075, .066, .042), .62, 0, 'crate'), ((.30, .235, .15), .95, 0, 'sack'), ((.55, .050, .014), .40, 0, 'enamel'), ((.42, .26, .12), .55, 0, 'ply'), ((.80, .36, .008), .45, 0, 'enamel'), ((.52, .014, .012), .45, 0, 'enamel')]      # the first of these stands for the painted parts
KIND = {'crate': ((.27, .225, .155), .80, 0, .75, .10, .60), 'sack': ((.36, .30, .21), .95, 0, .3, .85, .5), 'ply': ((.52, .37, .21), .75, 0, .5, .14, .5), 'kit': ((.22, .215, .20), .42, .6, .45, .12, .55), 'foam': ((.075, .076, .078), .70, 0, .45, .60, .6), 'alu': ((.46, .47, .47), .42, .8, .15, .03, .4), 'pad': ((.040, .040, .039), .50, 0, .35, .10, .5), 'enamel': ((.16, .155, .145), .45, .6, .35, .03, .45), 'wall': ((.50, .46, .36), .55, 0, .10, .015, .45), 'gun': ((.20, .197, .19), .33, .95, 1., .12, .6), 'coat': ((.20, .19, .18), .45, .5, .7, .16, .75), 'plastic': ((.40, .40, .39), .55, 0, .3, .1, .5), 'rubber': ((.040, .040, .040), .85, 0, .5, .45, .8), 'cloth': ((.085, .088, .06), .95, 0, .35, .55, .55), 'gloss': ((.5, .5, .5), .3, 0, 0, 0, .1), 'leather': ((.13, .125, .10), .42, 0, .35, .55, .6), 'panel': ((.19, .185, .15), .45, .3, .55, .14, .6), 'metal': ((.35, .35, .34), .35, 1, .4, .1, .6), 'mat': ((.050, .047, .040), .9, 0, .7, .3, 1.), 'wood': ((.185, .175, .150), .9, 0, .9, .5, .8)}
PAINTED = 40


def surface(s):
    near = s in ('Cab', 'Room', 'Bat', 'Post'); clean = .2 if s in ('Room', 'Bat', 'Post') else .6 if s in ('Cab', 'KPAIn', 'GENIn', 'WTRIn', 'TFKTop') else 1.      # the room is kept clean
    cloud, blot, grit, fine = noise(1, 2, 14, 1.), noise(2, 12, 90, .8), noise(3, 90, 420, .4), noise(4, *((420, 900) if near else (200, 560)), 0.)
    A, B, Q = (Image.open(os.path.join(H, 'export', f'surf_{s}_{k}.png')).convert('RGB') for k in 'ABN'); blur = lambda im, r: im.filter(ImageFilter.GaussianBlur(r)); ch = lambda im, i: np.asarray(im.getchannel(i), F) / 255
    As = blur(A, .8); dent, edge, wide, soft = ch(As, 0), ch(As, 1), ch(blur(A, 2.5), 2), ch(blur(A, 4), 1)
    ident = np.floor(np.asarray(B.getchannel(0).filter(ImageFilter.ModeFilter(5)), F) / 255 * 64).astype(int); hgt, up = ch(B, 1) * 3.6, ch(B, 2) * 2 - 1
    paint = ident == PAINTED; ident = np.where(ident < len(WHAT), ident, 0); tab = np.array([[*c, r, m, *KIND[k][0], *KIND[k][1:]] for c, r, m, k in WHAT], F); L = lambda i: tab[:, i][ident]; K = lambda n: np.array([w[3] == n for w in WHAT])[ident] & ~paint
    roof = s == 'TFKRoof'; amount = np.where(paint, 0 if roof else .7, L(10)); recess = np.clip(dent * .8 + wide * .5, 0, 1)
    worn = np.clip(step(edge, .12, .55) * step(grit * .5 + blot * .7, -.1, 1.2) + step(soft, .10, .45) * step(blot, .7, 1.7) * .4, 0, 1) * (1 - step(dent, .5, .85)) * amount
    dirt = np.clip(step(recess, .18, .85) * (.5 + .22 * blot), 0, .85) * np.where(paint, .8, L(12)) * (clean + 1) / 2
    low = step(-hgt, *((-1.42, -1.17) if near else (-1.45, -.45))) * clean; lie = clean * step(up, .55, .95) * (.45 + .30 * cloud + .18 * blot); care = np.where(K('gun') | K('metal'), .12, 1) if s == 'Gun' else 1.; dust = np.clip((low * (.42 + .11 * blot) + lie * .34) * (1 - .5 * edge) * care, 0, .75)      # on what faces up, and low down; the crew keeps the steel of its gun clean
    planks = K('wood'); worn = np.where(planks, np.maximum(worn, step(blot * .6 + grit * .45 + cloud * .5, -.4, 1.8) * .7), worn); dirt = np.where(planks, np.clip(dirt + .20 + .12 * cloud + .06 * blot, 0, .8), dirt)      # the bed's floor: scuffed by boots and boxes
    col = np.dstack([L(0), L(1), L(2)]) * (1 + (.085 * cloud + .05 * blot + .035 * grit) * np.where(K('wall') | K('enamel') | K('alu'), .25, 1))[..., None]; rough = L(3) + (.05 * cloud + .05 * blot + .03 * grit) * np.where(K('wall') | K('enamel') | K('alu') | K('gun'), .3, 1); metal = L(4)      # walls and frames of the box: smooth, large and close to the eye
    w = worn[..., None]; col = col * (1 - w) + np.dstack([L(5), L(6), L(7)]) * w; rough = rough * (1 - worn) + L(8) * worn; metal = metal * (1 - worn) + L(9) * worn
    col = col * (1 + (soft * .20 * (1 - worn))[..., None]); d = dirt[..., None]; col = col * (1 - d) + np.array([.026, .022, .016], F) * d; rough = rough * (1 - dirt) + .90 * dirt; metal = metal * (1 - dirt)
    u = dust * np.where(K('gloss'), .15, .8) * .6; col = col * (1 - u[..., None]) + np.array([.155, .130, .095], F) * u[..., None]; rough = rough * (1 - u) + .93 * u; metal = np.where(paint, 0, np.clip(metal * (1 - u), 0, 1))
    save(s + '_BCR', srgb(col * (1 - .25 * wide[..., None])), np.clip(rough, .05, 1))
    # normals (the game reads green downwards): rounded edges from the bake, grain by kind of surface, chips are dents
    q = np.asarray(Q, F) / 255 * 2 - 1; g = np.where(paint, .45 if roof else .06, L(11)) * np.where(K('cloth') & (s == 'Bed'), .3, 1);      # tarpaulin of the winch: fine grain only, this sheet has few pixels per metre
    h = (fine * .5 * g + grit * (.12 if near else .35) * g - worn * .55).astype(F); dy, dx = np.gradient(h); nz = np.maximum(q[..., 2], .25); nx, ny = q[..., 0] / nz - dx * .5, q[..., 1] / nz + dy * .5
    empty = np.asarray(B.convert('L'), F) == 0; nx[empty] = ny[empty] = 0; ln = np.sqrt(nx * nx + ny * ny + 1); save(s + '_NMO', nx / ln * .5 + .5, -ny / ln * .5 + .5, metal, np.clip(1 - .5 * dent - .5 * wide, .35, 1))
    flat = np.ones((N, N), F); save(s + '_Metal_NMO', flat * .5, flat * .5, metal, flat, size=1024)
    m = np.ones((N, N, 3), F) * .5 + (soft * .055)[..., None]                       # painted parts, around the middle grey. No noise here: the game multiplies strongly and the compression makes steps out of it, which gives pale blotches
    calm = step(recess, .18, .85) * .5 * np.where(paint, .8, L(12)); film = np.clip((low * .42 + step(up, .55, .95) * .15) * (1 - .5 * edge) * care, 0, .75)      # dirt and dust without their noise
    for k, c in ((calm * .55, (.27, .26, .245)), (step(up, .55, .95) * .12, (.56, .545, .52))):      # nothing by height: over so few steps red, green and blue change at different places, seen as coloured bands
        m = m * (1 - k[..., None]) + np.array(c, F) * k[..., None]
    save(s + '_MCR', m, np.clip(.5 + .22 * film + .12 * calm - .10 * worn, 0, 1), size=T); save(s + '_MASK', np.where(paint, step(worn, .30, .62), 0), flat * 0, K('rubber') * 1., size=T)
    v = np.clip(.10 + 1.1 * dust + .6 * recess, 0, 1) * np.where(K('gloss'), .1, 1); save(s + '_VFX', np.clip(low * (.55 + .3 * blot) + .35 * recess * low, 0, 1) * np.where(K('gloss'), 0, 1), v, v, v, size=T)
    print('SURFACE', s, 'worn %.3f dirt %.3f dust %.3f paint %.2f' % (worn.mean(), dirt.mean(), dust.mean(), paint.mean()))


def wreck():
    """burnt steel: grey, rust and soot"""
    C = lambda *c: np.array(c, F)[None, None]; soot = step(noise(41, 1, 60, 1.2, False), -1.2, 1.6)[..., None]; rust = step(noise(42, 2, 200, 1.1, False), -.4, 2.6)[..., None]
    a = C(66, 62, 59) * (1 + .05 * noise(12, 60, 500, .5, False))[..., None]; a = a + (C(96, 62, 44) - a) * rust; a = a + (C(20, 19, 19) - a) * soot * .9; save('Wreck_BCR', a / 255, .93 - .1 * rust[..., 0], size=T); print('WRECK')


os.makedirs(OUT, exist_ok=True)
for t in TODO: (paint(), paint(name='Paint_Green_BCR', plain=True)) if t == 'Paint' else paint(name='Paint_Green_BCR', plain=True) if t == 'Green' else paint(CP.WTR, 'Paint_Flecktarn_Water_BCR') if t == 'Water' else paint(CP.TFK, 'Paint_Flecktarn_Kitchen_BCR') if t == 'Kitchen' else wreck() if t == 'Wreck' else surface(t)
