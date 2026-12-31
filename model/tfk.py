"""Field kitchen TFK 250 of the Bundeswehr: single-axle trailer with four kettles below steel lids, two ovens at the rear and a roof whose four walls swing up.
Sizes: manual (refs/tfk250), page 10, and the cameras of the photos 009 and 070 to 073 solved together (about 4 pixels off). Numbers in brackets are photos of refs/tfk250; what is guessed is in PLAN.md, Estimates.
Metres, +Y forward, +X right, ground Z 0, origin over the axle. Everything stands as on the road: roof shut, worktops folded up, support wheel wound in.
Property 'part': chassis, wheel, wing_l/r/f/a (walls of the roof), corner_fl/fr/al/ar (cloth between two open walls, folded behind the side wall), fan_fl/fr/al/ar (the same with the side shut, turns with the end wall), table_l/r, lid_fl/fr/al/ar, oven_l/r. Hinges are in bodies.py.
Run: blender -b --factory-startup -P model/tfk.py   -> tfk.blend"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from closeup import *
from bodies import TFK, TFK_ROOF
CHROME = mat('Chrome', (.5, .5, .5), .3); SEAL = mat('Signal_Red', (.55, .05, .014), .4); CLOTH = mat('Cover_Green', (.052, .062, .038), .9); STRAP = mat('Strap_Olive', (.105, .11, .07), .9); REFLECT = mat('Reflector_Orange', (.62, .20, .02), .4); BRASS = mat('Brass', (.17, .13, .06), .45)
KS = ((-1, 'L'), (1, 'R')); random.seed(250)
XS, YB, ZB, ZS, ZT = 1.060, (-1.000, .985), .370, .925, .980      # body: half width, ends, underside, lower and upper edge of the steel top
XT, YT, ZE, ZR, ZC = 1.096, (-1.054, 1.021), 2.386, 2.530, .930      # roof: half width, ends, eaves, ridge, lower edge of the walls
TX, R = .955, .388      # half the track, radius of the wheel
mir = lambda s, a: tuple(sorted((s * a[0], s * a[1])))
# ==== wheel 7.50 R 15: ribbed tread, disc with six nuts [007, 009, 070, 072] ------------------------------------------------
open_ = lambda *a: (lambda q: (q[0], q[1][:-2]))(turned(*a))      # ring without its two ends


def wheel(tag, c, d, p):
    """d: direction the disc looks to"""
    old = names(); d = V(d); W = .104; tread = []
    for i in range(6): a, b = -.082 + .0274 * i + .003, -.082 + .0274 * (i + 1) - .003; tread += [(R - .010, a - .001), (R - .002, a), (R, a + .002), (R, b - .002), (R - .002, b), (R - .010, b + .001)]
    many(f'Tyre_{tag}', [open_([(.198, -.082), (.205, -.090), (.245, -W - .002), (.300, -W), (.350, -.096), (R - .012, -.088)] + tread + [(R - .012, .088), (.350, .096), (.300, W), (.245, W + .002), (.205, .090), (.198, .082)], c, d, 72)], BLACK)
    many(f'Rim_{tag}', [turned([(.196, -.080), (.211, -.092), (.213, -.090), (.206, -.080), (.180, -.060), (.180, .050), (.206, .080), (.213, .090), (.211, .096), (.200, .088), (.172, .060), (.168, .030), (.160, .036), (.120, .046), (.085, .040), (.060, .040), (.030, .040)], c, d, 56)], GREEN)
    if p == 'wheel': many(f'Hub_{tag}', [turned([(.070, .030), (.070, .046), (.056, .058), (.052, .090), (.046, .098), (.004, .100)], c, d, 32)], GREEN)
    bolts(f'Hub_Nuts_{tag}', around(V(c) + d * .042, d, .1025, 6), .011, .016, DARK, .1); q = V(c) + d * .040 + (Z if p == 'wheel' else X) * .143; many(f'Rim_Holes_{tag}', [turned([(.004, .0015), (.016, .0015), (.018, 0)], x, d, 14) for x, _ in around(V(c) + d * .044, d, .140, 6)], BLACK, .08); part(p, old)


wheel('R1', (TX, 0, R), X, 'wheel')
since = names()
# ==== body: one block of sheet steel, bevelled below at both ends; wheel arches, wells for the kettles, ovens and pockets are cut out [007, 009, 071, 072]
SIDE = [(YB[0], .480), (-.765, ZB), (.765, ZB), (YB[1], .465), (YB[1], ZS), (YB[0], ZS)]
B = prism('Body', SIDE, 'x', -XS, XS); ARCH = [(-.505, .30), (-.505, .572), (-.283, ZS - .006), (.283, ZS - .006), (.505, .572), (.505, .30)]
for s, n in KS:
    cut(B, prism('t', ARCH, 'x', *mir(s, (.800, 1.10)), GREEN), 'DIFFERENCE')
    for e in (-1, 1): cut(B, prism('t', fillet([(e * .358, .905), (e * .492, .905), (e * .488, .765), (e * .462, .745), (e * .440, .765)], .012), 'x', *mir(s, (XS - .032, 1.10)), GREEN), 'DIFFERENCE')      # grip pockets
LX, LYF, LYA = (.135, .790), (.075, .815), (-.835, -.080); WELL = {}
for s, n in KS:
    for t, y, deep in (('F', (LYF[0] + .045, LYF[1] - .045), .620), ('A', (LYA[0] + .045, LYA[1] - .045), .880)):
        x = mir(s, (LX[0] + .045, LX[1] - .045)); WELL[t + n] = (x, y, deep); cut(B, box('t', (x[0] - .006, x[1] + .006), (y[0] - .006, y[1] + .006), (deep - .006, 1.1), bevel=0), 'DIFFERENCE')
OX, OZ = (.215, .765), (.668, .868)
for s, n in KS: cut(B, box('t', mir(s, OX), (-1.1, -.440), OZ, bevel=0), 'DIFFERENCE')
B.modifiers.new('Bevel', 'BEVEL').width = .004; B.modifiers['Bevel'].limit_method = 'ANGLE'; B.modifiers['Bevel'].segments = 2
for s, n in KS:
    for e, q in ((-1, 'A'), (1, 'F')):
        many(f'Body_Grip_{n}{q}', [pipe(bend([(s * (XS - .030), e * .470, .895), (s * (XS - .012), e * .470, .895), (s * (XS - .012), e * .452, .785), (s * (XS - .030), e * .452, .785)], .012), .0065, 10)], GREEN, .12)
        P_ = [(e * .283, ZS - .006), (e * .505, .572), (e * .505, ZB)]; many(f'Body_Arch_{n}{q}', [pipe([(s * XS, *p) for p in P_], .006, 8)], GREEN, .4)
        many(f'Body_Seam_{n}{q}', [block((s * (XS - .002), s * (XS + .003)), (y - .0015, y + .0015), (.50, ZS - .004), .0005) for y in (e * .955,)], DARK, .3)
        # loops for tying down at the four corners [007, 070, 073]
        y0 = YB[1] if e > 0 else YB[0]; many(f'Loop_{n}{q}', [pipe(bend([(s * .985, y0 - e * .004, .885), (s * .985, y0 + e * .075, .885), (s * .985, y0 + e * .075, .780), (s * .985, y0 - e * .004, .780)], .025, 6), .009, 12), block((s * .965, s * 1.005), (y0, y0 + e * .008), (.765, .900))], GREEN, .25)
        many(f'Foot_{n}{q}', [turned([(.004, 0), (.082, 0), (.088, .006), (.088, .018), (.030, .024), (.030, .060)], (s * .905, y0 - e * .100, .412), Z, 28)], GREEN, .25)      # plates of the four ground supports, wound up [012]
    boxes(f'Reflector_Side_{n}', [((s * XS, s * (XS + .010)), (y - .050, y + .050), (.662, .708)) for y in (.705, -.712)], REFLECT, .13)
    boxes(f'Marker_Base_{n}', [((s * XS, s * (XS + .008)), (-.905, -.858), (.478, .582))], DARK, .2); box(f'Marker_Lens_{n}', mir(s, (XS + .008, XS + .030)), (-.900, -.863), (.484, .570), RED, .006)['size'] = .2
blocks('Body_Sill', [((s * .795, s * .802), (-.50, .50), (.372, .915)) for s in (-1, 1)]); prism('Axle_Tube', rect((-.045, .045), (R - .045, R + .045), .012), 'x', -.80, .80, GREEN, .002)
for s, n in KS:
    many(f'Axle_Drum_{n}', [turned([(.05, .760), (.150, .764), (.156, .772), (.156, .845), (.150, .850), (.05, .852)], (0, 0, R), (s, 0, 0), 36)], DARK); prism(f'Axle_Arm_{n}', fillet([(-.05, R - .04), (.05, R - .04), (.26, .50), (.26, .60), (.18, .60), (-.05, R + .04)], .02), 'x', *mir(s, (.720, .765)), GREEN, .003)
# ==== steel top: plate with folded apron, holes of the kettles, two covers in the middle [033, 035, 075, 076, 007]
XW, YW = 1.050, (-1.020, 1.000); T_ = box('Top', (-XW, XW), YW, (ZT - .004, ZT), CHROME, 0)
for x, y, _ in WELL.values(): cut(T_, prism('t', rect(x, y, .055), 'z_', .9, 1.1, CHROME), 'DIFFERENCE')
prism('Top_Rim', [(-XW, ZS), (XW, ZS), (XW, ZT - .003), (-XW, ZT - .003)], 'y', YW[1] - .004, YW[1], CHROME, .001); prism('Top_Rim_Rear', [(-XW, ZS), (XW, ZS), (XW, ZT - .003), (-XW, ZT - .003)], 'y', YW[0], YW[0] + .004, CHROME, .001)
for s, n in KS: box(f'Top_Rim_{n}', mir(s, (XW - .004, XW)), YW, (ZS, ZT - .003), CHROME, .001)
for t, (x, y, deep) in WELL.items():
    lo = lambda d, z: [V((*p, z)) for p in rect((x[0] + d, x[1] - d), (y[0] + d, y[1] - d), .055)]; v, f = loft([lo(-.022, ZT + .004), lo(-.020, ZT + .006), lo(-.004, ZT + .006), lo(.002, ZT - .002), lo(.008, deep + .05), lo(.030, deep + .012), lo(.060, deep)], (False, True)); o = smooth(mesh(f'Well_{t}', v, f, CHROME), 40)
    for p in o.data.polygons: p.flip()      # seen from inside
    o.data.update()
WY_ = {'F': (.300, .800), 'A': (-.815, -.315)}
for t, y in WY_.items():      # water kettles: narrow lid with red seal, handle, bung [033, 035]
    q = lambda d, z: [V((*p, z)) for p in rect((-.105 + d, .105 - d), (y[0] + d, y[1] - d), .045)]
    many(f'Water_Seal_{t}', [loft([q(-.008, ZT), q(-.008, ZT + .010), q(.004, ZT + .010)], (False, True))], SEAL); many(f'Water_Lid_{t}', [loft([q(0, ZT + .010), q(0, ZT + .045), q(.010, ZT + .055), q(.030, ZT + .055), q(.034, ZT + .050)], (False, True))], CHROME)
    e = 1 if t == 'F' else -1; yo = y[1] if e > 0 else y[0]; many(f'Water_Handle_{t}', [pipe(bend([(-.055, yo - e * .004, ZT + .040), (-.055, yo + e * .035, ZT + .040), (.055, yo + e * .035, ZT + .040), (.055, yo - e * .004, ZT + .040)], .012), .005, 10), turned([(.016, 0), (.016, .012), (.007, .016), (.007, .030), (.012, .034), (.012, .040), (.004, .042)], (0, yo - e * .17, ZT + .050), Z, 16)], CHROME, .15)
    many(f'Water_Bung_{t}', [turned([(.014, 0), (.014, .010), (.006, .014), (.006, .026), (.004, .028)], (0, yo - e * .24, ZT + .050), Z, 14)], SEAL, .1)
bolts('Top_Screws', [((x, y, ZT), Z) for x in (-1.02, -.82, -.11, .11, .82, 1.02) for y in (-.97, -.90, .88, .95) if not (abs(x) < .2 and abs(y) < .93)], .007, .004, CHROME)
# ==== column of the roof with its flue, corner posts, frame of the middle roof [012, 007, 062]
prism('Column', rect((-.105, .105), (-.082, .082), .012), 'z_', ZT, 2.470, GREEN, .002); blocks('Column_Foot', [((-.125, .125), (-.100, .100), (ZT, ZT + .030))], CHROME); many('Column_Rivets', [rivet((x, y * .0825, z), (0, y, 0), .005) for x in (-.085, .085) for y in (-1, 1) for z in [1.10 + .12 * i for i in range(11)]], GREEN, .05)
for s, n in KS:
    for e, q in ((-1, 'A'), (1, 'F')):
        x, y = s * 1.018, e * .955 - .012; blocks(f'Post_{n}{q}', [((x - .018, x + .018), (y - .018, y + .018), (ZT - .010, 2.372))]); blocks(f'Post_Foot_{n}{q}', [((x - .032, x + .030), (y - .032, y + .032), (ZT, ZT + .035))], GREEN, .3); bolts(f'Post_Pins_{n}{q}', [((x - s * .018, y, z), (-s, 0, 0)) for z in (1.10, 1.62)], .010, .012)
RF = lambda x: ZR - (ZR - ZE) * abs(x) / XT      # height of the roof
bars = [pipe([(s * XT * .985, y, RF(XT * .985) - .022), (0, y, ZR - .022)], .013, 8) for s in (-1, 1) for y in (YT[0] + .03, -.50, 0, .50, YT[1] - .03)] + [pipe([(x, YT[0] + .03, RF(x) - .022), (x, YT[1] - .03, RF(x) - .022)], .013, 8) for x in (-1.07, -.55, 0, .55, 1.07)] + [pipe([(s * 1.018, e * .955 - .012, 2.26), (s * (1.018 - .16), e * .955 - .012, RF(.86) - .02)], .009, 8) for s in (-1, 1) for e in (-1, 1)]
many('Roof_Frame', bars)


def cloth(at, nu, nv, name, m, amp=.005, seed=0, flip=False, edge=0):
    """cloth over a grid: at(u, v) gives place and normal for 0..1; soft folds that die out at the edges"""
    rnd = random.Random(seed); W_ = [(rnd.uniform(3, 11) * rnd.choice((-1, 1)), rnd.uniform(1.5, 7), rnd.uniform(0, 6.28), rnd.uniform(.4, 1)) for _ in range(9)]; v, f = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, b = i / nu, j / nv; p, n = at(a, b); h = sum(k * math.sin(x * a * 3 + y * b * 3 + o) for x, y, o, k in W_) / 3; v.append(V(p) + V(n) * amp * h * min(1, 9 * min(a, 1 - a, b, 1 - b)))
    for j in range(nv):
        for i in range(nu): k = j * (nu + 1) + i; f.append((k, k + 1, k + nu + 2, k + nu + 1))
    o = mesh(name, v, f, m); p0, n0 = at(.5, .5)
    if sum(p.normal.dot(V(n0)) * p.area for p in o.data.polygons) * (-1 if flip else 1) < 0:
        for p in o.data.polygons: p.flip()
    o.data.update(); return smooth(o, 60)


for s, n in KS:
    nr = V((s * (ZR - ZE), 0, XT)).normalized()
    cloth(lambda u, v: ((s * XT * u, YT[0] + (YT[1] - YT[0]) * v, RF(XT * u)), nr), 12, 14, f'Roof_Cloth_{n}', GREEN, .004, 3 + s); cloth(lambda u, v: ((s * XT * u, YT[0] + (YT[1] - YT[0]) * v, RF(XT * u) - .006), nr), 6, 6, f'Roof_Lining_{n}', CLOTH, .003, 3 + s, True)
for e, q, y in ((-1, 'A', YT[0]), (1, 'F', YT[1])):
    for k, (d, m) in enumerate(((0, GREEN), (-e * .006, CLOTH))): many(f'Roof_Gable_{q}{k}', [([V((-XT, y + d, ZE)), V((XT, y + d, ZE)), V((0, y + d, ZR))], [(0, 1, 2)])], m, look=(0, e * (1 - 2 * k), 0))
many('Roof_Welt', [pipe([(-XT, y, ZE), (0, y, ZR), (XT, y, ZE)], .006, 6) for y in YT] + [pipe([(s * XT, YT[0], ZE), (s * XT, YT[1], ZE)], .006, 6) for s in (-1, 1)], GREEN)
# cowl of the flue [009, 001]
prism('Cowl_Neck', rect((-.105, .105), (-.105, .105), .02), 'z_', 2.45, 2.560, DARK, .002); prism('Cowl_Cap', rect((-.185, .185), (-.185, .185), .012), 'z_', 2.608, 2.625, GREEN, .003); prism('Cowl_Collar', rect((-.150, .150), (-.150, .150), .02), 'z_', 2.505, 2.540, GREEN, .003); blocks('Cowl_Stays', [((s * .150, s * .158), (a - .012, a + .012), (2.53, 2.612)) for s in (-1, 1) for a in (-.10, .10)], GREEN, .3)
# ==== front: two bulging lockers with their grip, box with the gauges in the middle [012, 070, 071] ------------------------
def lid_box(name, x, z, y, d, depth, grip, m=GREEN, r=.035):
    """pressed cover that stands out of the wall; d: +1 front, -1 rear"""
    lo = lambda k, h: [V((a, y + d * h, b)) for a, b in rect((x[0] + k, x[1] - k), (z[0] + k, z[1] - k), r)]; o = many(name, [loft([lo(-.012, 0), lo(-.012, .010), lo(0, .012), lo(.004, depth - .016), lo(.012, depth - .004), lo(.026, depth)], (False, True))], m); return o


for s, n, x, z in ((1, 'R', (.235, .765), (.365, .800)), (-1, 'L', (-.715, -.185), (.365, .800))):
    o = lid_box(f'Front_Cover_{n}', x, z, YB[1], 1, .125, True, r=.05); cx = (x[0] + x[1]) / 2 + (.01 if s > 0 else -.05); y = YB[1] + .125
    k = prism('t', fillet([(cx - .035, .840), (cx + .035, .840), (cx + .035, .690), (cx, .655), (cx - .035, .690)], .02), 'y', y - .055, y + .05, GREEN); cut(o, k, 'DIFFERENCE')
    many(f'Front_Hood_{n}', [loft([[V((cx + a, y - .060 + h, b)) for a, b in fillet([(-.15 + k_, .790), (.15 - k_, .790), (.060 - k_, .835 - k_), (-.060 + k_, .835 - k_)], .02)] for k_, h in ((0, -.065), (0, .040), (.012, .052))], (False, True))])
    many(f'Front_Grip_{n}', [pipe(bend([(cx, y - .052, .805), (cx, y - .008, .795), (cx, y - .008, .705), (cx, y - .052, .695)], .014), .009, 12)], GREEN, .2); many(f'Front_Hook_{n}', [pipe(bend([(cx - .012, y - .012, .700), (cx - .012, y + .004, .672), (cx + .012, y + .004, .672), (cx + .012, y - .012, .700)], .01), .0035, 8)], DARK, .1)
    blocks(f'Front_Hinge_{n}', [((a - .010, a + .010), (YB[1], YB[1] + .030), (.42, .56)) for a in (x[0] - .020, x[1] + .020)], GREEN, .2)
def gauge_box(q, y, d, x, z):
    """cover over tap and gauges, with its latch on top [012, 075]"""
    lid_box(f'Mid_Cover_{q}', x, z, y, d, .070, False); c = sum(x) / 2; blocks(f'Mid_Latch_{q}', [((c - .045, c + .045), (y, y + d * .035), (z[1] - .006, z[1] + .036))], GREEN, .25)
    many(f'Mid_Hook_{q}', [pipe(bend([(c, y + d * .040, z[1] + .028), (c, y + d * .082, z[1] + .020), (c, y + d * .082, z[1] - .060), (c + .014, y + d * .082, z[1] - .068)], .01), .0045, 8), turned([(.012, 0), (.012, .008), (.004, .010)], (c, y + d * .068, z[1] - .030), (0, d, 0), 12)], DARK, .12)
gauge_box('F', YB[1], 1, (-.172, .172), (.605, .860)); gauge_box('A', YB[0], -1, (-.112, .118), (.655, .845))
bolts('Front_Lash', [((s * .90, YB[1], .60), Y) for s in (-1, 1)], .018, .012); many('Front_Lash_Ring', [pipe([(s * .90 + .032 * math.cos(k), YB[1] + .012, .578 + .032 * math.sin(k)) for k in (2 * math.pi * i / 20 for i in range(20))], .005, 8, True) for s in (-1, 1)], DARK, .1)
# ==== rear: frames of the ovens, burner flaps, socket, plate, lamps [001, 003, 072, 075, 011, 013]
for s, n in KS:
    x = mir(s, OX); ring(f'Oven_Frame_{n}', rect((x[0] - .016, x[1] + .016), (OZ[0] - .010, OZ[1] + .026), .036), rect((x[0] + .004, x[1] - .004), (OZ[0] + .004, OZ[1] - .004), .030), 'y', YB[0] - .006, YB[0] + .010, CHROME, .001)
    lo = lambda d, y: [V((a, y, b)) for a, b in rect((x[0] + d, x[1] - d), (OZ[0] + d, OZ[1] - d), .030)]; o = smooth(mesh(f'Oven_Room_{n}', *loft([lo(.004, YB[0] + .006), lo(.004, -.455), lo(.024, -.448)], (False, True)), CHROME), 40)
    for p in o.data.polygons: p.flip()
    o.data.update(); many(f'Oven_Ribs_{n}', [pipe([(x[0] + .03 + (x[1] - x[0] - .06) * i / 11, YB[0] + .03, OZ[0] + .010), (x[0] + .03 + (x[1] - x[0] - .06) * i / 11, -.47, OZ[0] + .010)], .0085, 8) for i in range(12)] + [pipe([(a, YB[0] + .03, h), (a, -.47, h)], .005, 6) for a in (x[0] + .010, x[1] - .010) for h in (.72, .77, .82)], CHROME, .5)
    xb = (.205, .770) if s < 0 else (.205, .725); xb = mir(s, xb); zb = (.425, .612)      # burner flap: pressed box with a step, grip bar and catch
    many(f'Burner_{n}', [loft([[V((a, YB[0] - h, b)) for a, b in rect((xb[0] + k, xb[1] - k), (zb[0] + k0, zb[1] - k), .022)] for k, k0, h in ((-.008, -.008, 0), (-.008, -.008, .008), (0, 0, .010), (.004, .004, .072), (.012, .012, .082), (.022, .022, .084))], (False, True))])
    c = sum(xb) / 2; prism(f'Burner_Step_{n}', fillet([(YB[0] - .080, .430), (YB[0] - .118, .440), (YB[0] - .118, .490), (YB[0] - .080, .525)], .012), 'x', xb[0] + .035, xb[1] - .035, GREEN, .003); boxes(f'Burner_Slot_{n}', [((xb[0] + .060, xb[1] - .070), (YB[0] - .1195, YB[0] - .1175), (.452, .482))], DARK, .3)
    many(f'Burner_Grip_{n}', [pipe(bend([(c + .02, YB[0] - .080, .570), (c + .02, YB[0] - .118, .570), (c + .17, YB[0] - .118, .570), (c + .17, YB[0] - .080, .570)], .016), .007, 10), turned([(.016, 0), (.016, .010), (.006, .013), (.006, .030)], (c + .215, YB[0] - .083, .565), -Y, 14)], GREEN, .2)
    blocks(f'Burner_Ears_{n}', [((a - .012, a + .012), (YB[0] - .060, YB[0]), (.455, .500)) for a in (xb[0] - .014, xb[1] + .014)], GREEN, .2)
prism('Low_Cover', fillet([(-.195, .445), (.195, .445), (.195, .570), (.130, .640), (-.130, .640), (-.195, .570)], .045), 'y', YB[0] - .040, YB[0], GREEN, .008); prism('Low_Cover_Rib', fillet([(-.165, .470), (.165, .470), (.165, .560), (.115, .612), (-.115, .612), (-.165, .560)], .04), 'y', YB[0] - .046, YB[0] - .038, GREEN, .003)
many('Low_Chain', [pipe([(.030 + .006 * math.sin(9 * i), YB[0] - .050 - .003 * (i % 2), .600 - .020 * i) for i in range(11)], .0045, 6), pipe(bend([(-.020, YB[0] - .042, .625), (-.020, YB[0] - .066, .615), (.030, YB[0] - .066, .595)], .01), .005, 8)], DARK, .15)
prism('Fire_Sign_Back', rect((-.115, .000), (.500, .625), .006), 'y', YB[0] - .0500, YB[0] - .0455, SEAL, .0005)
many('Fire_Sign', [([V((-.058 + a * .001, YB[0] - .0512, .562 + b * .001)) for a, b in P_], [tuple(range(len(P_)))]) for P_ in ([(-24, -42), (4, -42), (4, 14), (-24, 14)], [(-16, 18), (-4, 18), (-4, 30), (-16, 30)], [(-10, 34), (20, 44), (24, 38), (-6, 28)], [(20, 40), (28, 38), (28, 4), (22, 4)])], LABEL, .2, look=-Y)
many('Socket', [turned([(.040, 0), (.040, .020), (.034, .026), (.034, .070), (.038, .074), (.038, .088), (.004, .092)], (-.148, YB[0], .700), -Y, 28)], GREEN, .25); blocks('Socket_Hinge', [((-.163, -.133), (YB[0] - .090, YB[0] - .070), (.732, .746))], DARK, .1)
LZ, LC = (.717, .787), .862
for s, n in KS:
    a, b, c = .789, .896, 1.004; box(f'Lamp_Case_{n}', mir(s, (.782, 1.011)), (YB[0] - .036, YB[0]), (.710, .794), DARK, .006)
    box(f'Rear_Indicator_{n}', mir(s, (.939, c)), (YB[0] - .062, YB[0] - .034), LZ, ORANGE, .006); box(f'Rear_Brake_{n}', mir(s, (a, .864)), (YB[0] - .062, YB[0] - .034), LZ, RED, .006); box(f'Rear_Tail_{n}', mir(s, (.868, .935)), (YB[0] - .062, YB[0] - .034), LZ, RED, .006)
    boxes(f'Lamp_Lines_{n}', [((s * p, s * (p + .0015)), (YB[0] - .0632, YB[0] - .061), (.722, .782)) for p in (.807, .825, .845, .885, .901, .917, .955, .971, .987)], RED, .1)
    t = lambda k, c_=(s * .911, .618): [(c_[0] + k * math.cos(h), c_[1] + k * math.sin(h)) for h in (math.pi / 2 + 2 * math.pi * i / 3 for i in range(3))]; prism(f'Reflector_Triangle_{n}', fillet(t(.100), .010), 'y', YB[0] - .016, YB[0], DARK, .002)
    ctr = V((s * .911, .618)); r_ = .038; many(f'Reflector_Triangle_Red_{n}', [([V((ctr.x + r_ * 1.08 * math.cos(h0) + r_ * math.cos(h + f_ * math.pi), YB[0] - .0172, ctr.y + r_ * 1.08 * math.sin(h0) + r_ * math.sin(h + f_ * math.pi))) for h in (math.pi / 2 + 2 * math.pi * i / 3 for i in range(3))], [(0, 1, 2)]) for h0, f_ in ((math.pi / 2, 0), (math.pi * 7 / 6, 0), (math.pi * 11 / 6, 0))], RED, .3, look=-Y)
    if s < 0: many('Lamp_Convoy', [turned([(.026, 0), (.026, .030), (.021, .036), (.004, .037)], (-.822, YB[0], .672), -Y, 24)], GREEN, .2); many('Lamp_Convoy_Slit', [turned([(.004, .0378), (.012, .0375)], (-.822, YB[0], .672), -Y, 12)], LAMP, .08)
box('Fog_Case', (-.985, -.795), (YB[0] - .040, YB[0]), (.470, .555), DARK, .008); box('Fog_Lens', (-.978, -.802), (YB[0] - .064, YB[0] - .038), (.477, .548), RED, .008)
PC = V((-.480, YB[0] - .124, .515))      # number plate of two lines before the left burner flap: estimate, no photo shows it
prism('Number_Plate_Panel', rect((PC.x - .172, PC.x + .172), (PC.z - .102, PC.z + .102), .012), 'y', PC.y + .001, PC.y + .006, WHITE, .001); blocks('Number_Plate_Stays', [((PC.x + a - .012, PC.x + a + .012), (PC.y + .005, YB[0] - .080), (PC.z + .045, PC.z + .060)) for a in (-.12, .12)], GREEN, .3)
mark('Mark_Plate_Rear', PC, X, Z, .340, .200, slot('Number_Plate'), (0, 1 - 320 / 540, 340 / 540, 200 / 540), lift=.0005, part_='chassis')
for i, (x_, z_) in enumerate(((.049, .0435), (.103, .0435), (-.064, -.047), (-.010, -.047), (.0435, -.047), (.0995, -.047))): mark(f'Mark_Rear_{i + 1}', PC + X * x_ + Z * z_, X, Z, .050, .082, slot(f'Plate_Digit{i + 1}'), lift=.0010, part_='chassis')
# ==== drawbar: tube with the clamp of the support wheel, arm that sets the height, overrun brake with bellows, eye [059, 070, 071, 007]
EYE = V((0, 2.900, .900)); J1, J2 = V((0, 1.576, .490)), V((0, 2.265, .760)); u = (J2 - J1).normalized()
many('Bar_Tube', [turned([(.050, 0), (.050, .59)], (0, .985, .490), Y, 28), turned([(.075, .586), (.075, .600), (.050, .604)], (0, .985, .490), Y, 28)]); blocks('Bar_Socket', [((-.085, .085), (.975, .995), (.405, .575)), ((-.012, .012), (.985, 1.20), (.535, .560))]); many('Bar_Brace', [pipe([(s * .30, .985, .430), (s * .055, 1.40, .470)], .018, 12) for s in (-1, 1)])
many('Bar_Joint_1', [turned([(.02, -.075), (.066, -.073), (.070, -.067), (.070, .067), (.066, .073), (.02, .075)], J1, X, 32), turned([(.02, -.100), (.040, -.098), (.040, .098), (.02, .100)], J1, X, 24)]); many('Bar_Arm', [turned([(.053, .02), (.053, (J2 - J1).length - .02)], J1, u, 28)])
many('Bar_Joint_2', [turned([(.02, -.075), (.066, -.073), (.070, -.067), (.070, .067), (.066, .073), (.02, .075)], J2, X, 32), turned([(.02, -.120), (.034, -.118), (.034, .118), (.02, .120)], J2, X, 24)]); bolts('Bar_Bolts', [(p + X * s * .1, X * s) for p in (J1, J2) for s in (-1, 1)], .020, .016)
prism('Bar_Fork', fillet([(2.205, .760), (2.265, .700), (2.330, .760), (2.420, .880), (2.420, .915), (2.110, .915), (2.110, .880)], .03), 'x', -.042, .042, GREEN, .004)
many('Bar_Overrun', [turned([(.004, 0), (.044, 0), (.048, .004), (.048, .480), (.044, .486)], (0, 1.955, .905), Y, 28)]); many('Bar_Collar', [turned([(.048, 0), (.056, .002), (.056, .020), (.048, .022)], (0, 2.425, .905), Y, 24)], CHROME, .3)
many('Bar_Bellows', [turned([(.040, 0)] + [(r, .010 + .0125 * i) for i, r in enumerate((.052, .064, .052, .064, .052, .064, .052, .062, .050, .058, .046))] + [(.034, .150)], (0, 2.445, .903), Y, 28)], BLACK); many('Bar_Shaft', [turned([(.030, 0), (.030, .150), (.026, .170), (.026, .270)], (0, 2.575, .901), Y, 24)])
eye = [EYE + V((0, .066 * math.cos(k), 0)) + X * .066 * math.sin(k) for k in (2 * math.pi * i / 36 for i in range(36))]; many('Bar_Eye', [pipe(eye, .0225, 14, True)], DARK)
prism('Bar_Lever_Post', fillet([(2.06, .930), (2.16, .930), (2.14, 1.010), (2.09, 1.030)], .012), 'x', -.030, .030, GREEN, .004); many('Bar_Lever', [pipe(bend([(.040, 2.10, .985), (.040, 2.02, 1.060), (.040, 1.90, 1.080)], .03), .011, 10), turned([(.012, 0), (.018, .004), (.018, .100), (.010, .106)], (.040, 1.90, 1.080), -Y, 14)], GREEN, .3)
blocks('Bar_Adjust', [((-.018, .018), (1.70, 1.86), (.585, .640))], GREEN, .3); many('Bar_Pin_Chain', [pipe([(-.06, 2.265, .72), (-.075, 2.24, .62), (-.05, 2.17, .60), (-.03, 2.10, .66)], .003, 6)], DARK, .15)
# hoses with heads, breakaway wire
for i, (x, m) in enumerate(((-.075, None), (.075, None))):
    cable(f'Hose_{i}', [(x * .8, 1.02, .555), (x * 1.6, 1.36, .575), (x * 1.9, 1.66, .50 - .08 * i), (x * 2.0, 1.95, .40 - .04 * i), (x * 2.0, 2.22, .50), (x * 1.8, 2.34, .74), (x * 1.3, 2.24, .985), (x * .9, 2.08, 1.045)], .0115, BLACK, 14)
    c, d = V((x * .9, 2.08, 1.045)), V((0, -1, .15)).normalized(); many(f'Hose_Head_{i}', [turned([(.014, -.02), (.024, -.01), (.027, .055), (.023, .066), (.004, .068)], c, d, 18)], BLACK, .15)
# support wheel: clamp on the tube, square post with its crank, fork, wheel; folds back beside the drawbar [070, 071, 009]
SP = V((-.145, 1.430, .600)); prism('Clamp', fillet([(-.185, .545), (.075, .545), (.075, .640), (-.185, .640)], .012), 'y', 1.375, 1.485, GREEN, .004); bolts('Clamp_Bolts', [((x, y, .640), Z) for x in (-.092, .05) for y in (1.40, 1.46)], .010, .010)
blocks('Support_Post', [((SP.x - .030, SP.x + .030), (SP.y - .030, SP.y + .030), (.330, .830))], GREEN); many('Support_Collar', [turned([(.036, .826), (.036, .846), (.014, .850), (.014, .870)], (SP.x, SP.y, 0), Z, 20)], GREEN, .3); blocks('Support_Inner', [((SP.x - .023, SP.x + .023), (SP.y - .023, SP.y + .023), (.195, .340))], DARK)
many('Support_Crank', [pipe(bend([(SP.x, SP.y, .862), (SP.x, SP.y, .885), (SP.x - .150, SP.y, .885), (SP.x - .150, SP.y, .960)], .018), .0085, 10), turned([(.012, .900), (.012, .965), (.007, .970)], (SP.x - .150, SP.y, 0), Z, 12)], GREEN, .3); WC = V((SP.x, SP.y - .045, .125))
for s in (-1, 1): prism(f'Support_Fork_{s}', fillet([(SP.y + .030, .230), (SP.y - .030, .230), (WC.y - .028, .140), (WC.y - .028, .100), (WC.y + .026, .100), (SP.y + .030, .190)], .012), 'x', SP.x + s * .036, SP.x + s * .043, GREEN, .002)
blocks('Support_Yoke', [((SP.x - .043, SP.x + .043), (SP.y - .031, SP.y + .031), (.205, .232))], GREEN, .3); lathe('Support_Tyre', [(.070, -.027), (.108, -.027), (.120, -.018), (.123, 0), (.120, .018), (.108, .027), (.070, .027)], WC, BLACK, 40); lathe('Support_Rim', [(.012, -.024), (.072, -.022), (.072, .022), (.012, .024)], WC, GREEN, 28); bolts('Support_Axle', [(WC + X * s * .043, X * s) for s in (-1, 1)], .012, .008)
part('chassis', since)
# ==== walls of the roof: cloth outside, lining inside, frame with crossed braces, straps at the corners [070 to 073, 012, 062] -----------------
H_ = ZE - ZC


def wing(n, at, w, seed, frame=True):
    """at(u, h, o): u along the hinge -1..1, h down from the hinge in metres, o outwards"""
    old = names(); N_ = (at(0, .5, 1) - at(0, .5, 0)).normalized(); cloth(lambda a, b: (at(2 * a - 1, H_ * b, .004 + .010 * math.sin(math.pi * b) * math.sin(math.pi * a)), N_), 18, 14, f'Wing_{n}_Cloth', GREEN, .009, seed); cloth(lambda a, b: (at(2 * a - 1, H_ * b, -.004), N_), 5, 5, f'Wing_{n}_Lining', CLOTH, .003, seed, True)
    k = lambda u: u / w; e = w - .045; L_ = H_ - .075; many(f'Wing_{n}_Frame', [pipe([at(-k(e), .03, -.024), at(k(e), .03, -.024)], .012, 8), pipe([at(-k(e), L_, -.024), at(k(e), L_, -.024)], .012, 8)] + [pipe([at(s * k(e), .03, -.024), at(s * k(e), L_, -.024)], .012, 8) for s in (-1, 1)] + [pipe([at(-s * k(e), .04, -.026 - .010 * (s > 0)), at(s * k(e), L_ - .01, -.026 - .010 * (s > 0))], .008, 6) for s in (-1, 1)])
    many(f'Wing_{n}_Welt', [pipe([at(-1, H_, .002), at(1, H_, .002)], .006, 6)] + [pipe([at(s, 0, .002), at(s, H_, .002)], .006, 6) for s in (-1, 1)], GREEN)
    return old


def strap(at, u, h, w, l=.20):
    """strap with its buckle, lying along the wall"""
    f = lambda a, b, o: at((u + a) / w, h + b, o); q = lambda a0, a1, b, o0, o1: ([f(a, c, o) for o in (o0, o1) for a, c in ((a0, -b), (a1, -b), (a1, b), (a0, b))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); return [q(-l / 2, l / 2, .013, .010, .018)], [q(-.022, .022, .021, .016, .025)]


for s, n in KS:      # side walls
    at = lambda u, h, o, s=s: V((s * (XT + o), (YT[0] + YT[1]) / 2 + u * (YT[1] - YT[0]) / 2, ZE - h)); old = wing(n, at, (YT[1] - YT[0]) / 2, 11 + s); part(f'wing_{n.lower()}', old)
for e, n, y in ((1, 'F', YT[1]), (-1, 'A', YT[0])):
    at = lambda u, h, o, e=e, y=y: V((u * XT, y + e * o, ZE - h)); old = wing(n, at, XT, 21 + e); S1, S2 = [], []
    for s in (-1, 1):
        for h in (.17, .58, .99, 1.38):
            a, b = strap(at, s * .955, h, XT); S1 += a; S2 += b
        many(f'Wing_{n}_Flap_{s}', [pipe([at(s * .925 / XT, .06, .010), at(s * .925 / XT, H_ - .02, .010)], .006, 6)], GREEN)
    if e > 0:
        for x in (-.18, 0, .18):
            for h in (.42, .93): S1 += [([at((x + a) / XT, h + b, o) for o in (.012, .018) for a, b in ((-.012, -.075), (.012, -.075), (.012, .06), (0, .08), (-.012, .06))], [(0, 1, 2, 3, 4), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)])]; S2 += [([at((x + a) / XT, h + b, o) for o in (.016, .024) for a, b in ((-.03, -.008), (.03, -.008), (.03, .008), (-.03, .008))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])]
    many(f'Wing_{n}_Straps', S1, STRAP, .3); many(f'Wing_{n}_Buckles', S2, DARK, .15); part(f'wing_{n.lower()}', old)
# ==== corner cloths: made where they hang with the roof up, then folded back with the side wall
for n, (s, e) in {'fl': (-1, 1), 'fr': (1, 1), 'al': (-1, -1), 'ar': (1, -1)}.items():
    old = names(); y = YT[1] if e > 0 else YT[0]; A_, L_ = V((s * XT, y, ZE)), H_ - .01; dn, up_ = math.sin(TFK_ROOF['slope']), math.cos(TFK_ROOF['slope']); B_, C_ = A_ + V((s * L_ * up_, 0, -L_ * dn)), A_ + V((0, e * L_ * up_, -L_ * dn)); NN = (B_ - A_).cross(C_ - A_).normalized(); NN = NN if NN.z > 0 else -NN; v, f = [], []; K_ = 9; ix = {}
    for i in range(K_ + 1):
        for j in range(K_ + 1 - i): a, b = i / K_, j / K_; ix[i, j] = len(v); v.append(A_ + (B_ - A_) * a + (C_ - A_) * b - Z * .14 * a * b)      # sags a little between the walls
    for i in range(K_):
        for j in range(K_ - i):
            f.append((ix[i, j], ix[i + 1, j], ix[i, j + 1]))
            if i + j < K_ - 1: f.append((ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]))
    for k, (d, m) in enumerate(((0, GREEN), (-.005, CLOTH))):
        o = mesh(f'Corner_{n}_{k}', [p + NN * d for p in v], f, m)
        for p in o.data.polygons:
            if p.normal.z * (1 - 2 * k) < 0: p.flip()
        o.data.update(); smooth(o, 60); o.data.transform(TFK_ROOF['corner'](n, True).inverted())
    part(f'corner_{n}', old)
# ==== worktops at the sides: folded up inside the roof on the road [003, 075, 076]
for s, n in KS:
    old = names(); x, z = TFK[f'table_{n.lower()}'][0], TFK[f'table_{n.lower()}'][2]; sg = lambda a: s * a      # made lying flat, outwards
    pr = [(0, 0), (0, -.022), (.004, -.022), (.004, -.004), (.396, -.004), (.396, -.030), (.400, -.030), (.400, .020), (.396, .020), (.396, 0)]; o = prism(f'Table_{n}', [(x + s * a, z + b) for a, b in pr], 'y', -.950, .930, CHROME, .001); blocks(f'Table_Ribs_{n}', [((x + s * .02, x + s * .38), (y - .012, y + .012), (z - .024, z - .004)) for y in (-.75, -.25, .25, .75)], CHROME, .5)
    many(f'Table_Hinge_{n}', [pipe([(x, y - .05, z - .006), (x, y + .05, z - .006)], .007, 8) for y in (-.70, 0, .70)], CHROME, .15)
    M = Matrix.Translation(V(TFK[f'table_{n.lower()}'])) @ Matrix.Rotation(math.radians(-s * 90), 4, 'Y') @ Matrix.Translation(-V(TFK[f'table_{n.lower()}']))
    for o in col.objects:
        if o.name not in old: o.data.transform(M)
    part(f'table_{n.lower()}', old)
# ==== one side shut [061, 062]: cloth between the raised end wall and the side wall. It turns with the end wall and lies behind the shut side wall on the road
for n, (s, e) in {'fl': (-1, 1), 'fr': (1, 1), 'al': (-1, -1), 'ar': (1, -1)}.items():
    old = names(); P_ = V((0, YT[1] if e > 0 else YT[0], ZE)); w = math.radians(TFK_ROOF['up'])
    def fan(a, b, o):
        t = w * a; h = (H_ - .004) * (math.cos(w / 2) / math.cos(t - w / 2) * (1 + .11 * math.sin(math.pi * a)) * .96 + .04) * max(b, .004)      # edge between the two walls, sags a little
        return V((s * (XT - .008 - .004 * (e < 0) - o), P_.y - e * h * math.sin(t), P_.z - h * math.cos(t)))
    cloth(lambda a, b: (fan(a, b, 0), X * s), 14, 12, f'Fan_{n}_0', GREEN, .002, 31 + s + 3 * e); cloth(lambda a, b: (fan(a, b, .003), X * s), 14, 12, f'Fan_{n}_1', CLOTH, .002, 31 + s + 3 * e, True)
    part(f'fan_{n}', old)
# ==== lids of the kettles: box with round corners, red seal, clamping bar with its catches, valve; hinge towards the column [033, 035, 062, 075, 076]
for n, (s, e) in {'fl': (-1, 1), 'fr': (1, 1), 'al': (-1, -1), 'ar': (1, -1)}.items():
    old = names(); x = mir(s, LX); y = LYF if e > 0 else LYA; yo = y[1] if e > 0 else y[0]; q = lambda d, z: [V((*p, z)) for p in rect((x[0] + d, x[1] - d), (y[0] + d, y[1] - d), .070)]; c = V((sum(x) / 2, sum(y) / 2, 0))
    many(f'Lid_{n}_Shell', [loft([q(.012, ZT + .014), q(0, ZT + .014), q(0, ZT + .086), q(.004, ZT + .094), q(.014, ZT + .097), q(.050, ZT + .097), q(.054, ZT + .092), q(.075, ZT + .092), q(.079, ZT + .097)], (False, True))], CHROME); ring(f'Lid_{n}_Seal', [tuple(p.xy) for p in q(-.004, 0)], [tuple(p.xy) for p in q(.024, 0)], 'z_', ZT + .007, ZT + .018, SEAL, .002)
    o = smooth(mesh(f'Lid_{n}_Inner', *loft([q(.020, ZT + .016), q(.030, ZT + .060), q(.060, ZT + .075)], (False, True)), CHROME), 40)
    for p in o.data.polygons: p.normal.z > 0 and p.flip()
    o.data.update(); yb = yo - e * .070; hz = ZT + .135
    many(f'Lid_{n}_Bar', [pipe([(x[0] - .035, yb, hz), (x[1] + .035, yb, hz)], .0095, 12)] + [block((a - .010, a + .010), (yb - .010, yb + .010), (ZT + .092, hz), .002) for a in (x[0] + .13, x[1] - .13)] + [block((a - .013, a + .013), (yo - e * .010, yo + e * .010), (ZT + .030, ZT + .110), .003) for a in (x[0] + .13, x[1] - .13)], CHROME, .7)
    many(f'Lid_{n}_Catch', [block((c.x - .20, c.x + .20), (yo - e * .002, yo + e * .010), (ZT + .034, ZT + .070), .002)], CHROME, .4); many(f'Lid_{n}_Rail', [pipe([(c.x - .24, c.y + e * .10, ZT + .125), (c.x + .24, c.y + e * .10, ZT + .125)], .008, 10)] + [block((c.x + a - .008, c.x + a + .008), (c.y + e * .10 - .008, c.y + e * .10 + .008), (ZT + .092, ZT + .125), .002) for a in (-.17, .17)], CHROME, .4)
    many(f'Lid_{n}_Valve', [turned([(.030, 0), (.030, .012), (.022, .016), (.022, .050), (.028, .054), (.028, .066), (.014, .074), (.014, .090), (.004, .092)], (c.x + s * .06, c.y + e * .17, ZT + .092), Z, 22), turned([(.018, 0), (.018, .040), (.012, .046), (.004, .047)], (c.x - s * .05, c.y + e * .17, ZT + .092), Z, 18)], CHROME, .25); many(f'Lid_{n}_Knob', [turned([(.008, 0), (.013, .004), (.013, .026), (.008, .030)], (c.x + s * .094, c.y + e * .17, ZT + .150), (s, 0, 0), 12)], BLACK, .08)
    H = V(TFK[f'lid_{n}']); many(f'Lid_{n}_Spring', [turned([(.010 if i % 2 else .013, .0075 * i) for i in range(48)], (c.x - .18, H.y, H.z), X, 10)], DARK, .3); blocks(f'Lid_{n}_Hinge', [((a - .010, a + .010), (H.y - .014, H.y + e * .030), (H.z - .012, H.z + .035)) for a in (c.x - .22, c.x + .22)], CHROME, .3)
    part(f'lid_{n}', old)
# ==== doors of the ovens: hinge at the lower edge, latch, outer face pressed; the arms show when open [011, 013, 072, 076]
for s, n in KS:
    old = names(); x = mir(s, (OX[0] - .022, OX[1] + .018)); z = (OZ[0] - .020, OZ[1] + .037); y = YB[0] - .008; D_ = 'oven_' + n.lower()
    many(f'Oven_{n}_Door', [loft([[V((a, y - h, b)) for a, b in rect((x[0] + d, x[1] - d), (z[0] + d, z[1] - d), .030)] for d, h in ((.004, 0), (0, .004), (0, .018), (.005, .023), (.030, .023), (.036, .019), (.044, .019))], (False, True))], GREEN)
    many(f'Oven_{n}_Inner', [loft([[V((a, y + h, b)) for a, b in rect((x[0] + d, x[1] - d), (z[0] + d, z[1] - d), .025)] for d, h in ((.004, 0), (.030, 0), (.036, .006), (.044, .006))], (False, True))], CHROME)
    lx, lz = x[0] + .180, z[1] - .050; many(f'Oven_{n}_Latch', [turned([(.034, 0), (.034, .008), (.026, .014), (.022, .030), (.004, .032)], (lx, y - .021, lz), -Y, 26)], GREEN, .2); many(f'Oven_{n}_Lever', [pipe(bend([(lx, y - .048, lz), (lx + .03, y - .056, lz + .002), (lx + .185, y - .056, lz + .004)], .012), .0075, 10)], GREEN, .25)
    many(f'Oven_{n}_Pins', [pipe([(x[0] - .012, y - .006, z[0] + .004), (x[0] + .05, y - .006, z[0] + .004)], .007, 8), pipe([(x[1] - .05, y - .006, z[0] + .004), (x[1] + .012, y - .006, z[0] + .004)], .007, 8)], DARK, .15); part(D_, old)


def sign(tag, c, k, p):
    """tactical sign, as in markings.py"""
    for n, x_, y, w_, h in [('Symbol', 0, 0, .200, .150), ('Echelon', 0, .080, .100, .030)] + [(f'Left{i + 1}', -.156 + .042 * i, -.033, .040, .064) for i in range(2)] + [(f'Right{i + 1}', .114 + .042 * i, -.033, .040, .064) for i in range(3)]:
        mark(f'Mark_{tag}_{n}', V(c) + X * x_ * k + Z * y * k, X, Z, w_ * k, h * k, slot(f'Sign_{n}'), lift=.0012, part_=p)


sign('Oven', (.40, YB[0] - .027, .735), .70, 'oven_r')      # [072, 075], in 062 on the left door; there was another one on the spare wheel, which is left out (Andx)


for n, p in {'eye': EYE, 'support': SP, 'com': (0, .10, .90), 'axle': (0, 0, R), **TFK}.items(): o = bpy.data.objects.new('P_' + n, None); col.objects.link(o); o.location = p
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); Q = {}
for o in col.objects:
    if o.type != 'EMPTY': k = sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons); Q.setdefault(o.get('part'), []).append((k, o.name))
for k, q in Q.items(): print('TRI', k, sum(a for a, _ in q), sorted(q, reverse=True)[:6])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'tfk.blend')); print('SAVED')
