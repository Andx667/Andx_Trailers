"""Water trailer 1200 l of the Bundeswehr on the trailer 1.5 t: insulated tank in two saddles, dome lid, locker across the front with its step, cabinet with two doors at the rear. The chassis is that of t15.py.
Sizes: cameras of the photos 336, 337, 343 and 345 solved together with the corners of platform, locker and cabinet (2 to 3 pixels off). Numbers in brackets are photos of refs/ulrich_anh127; what is guessed is in PLAN.md, Estimates.
Property 'part': body, inside (all that only shows with a door or the lid open), wtr_dl, wtr_dr (doors, turn about their outer edge), wtr_lid (turns up about its left edge).
Run: blender -b --factory-startup -P model/water.py   -> water.blend"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from closeup import *
from bodies import WTR
CHROME = mat('Chrome', (.5, .5, .5), .3); WOODF = mat('Bed_Floor', (.075, .055, .042), .85); SRED = mat('Signal_Red', (.55, .05, .014), .4)
CX, CR, CF, CZ = 1.014, -1.450, -.705, (1.354, 2.056)      # cabinet: half width, rear and front face, height
TX, TY, TC, TZ = .900, (-.700, .710), 1.795, .440      # tank: half width, ends, middle, half height
BX, BY, BZ = 1.078, (.899, 1.314), (1.328, 1.715)      # locker
OPEN = (.205, .965), (1.405, 2.005)      # openings of the cabinet
since = names()


def mirror(s, a): return tuple(sorted((s * a[0], s * a[1])))
def oval(a, b, n=56, p=2.7): return [(a * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), TC + b * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t))) for t in (2 * math.pi * (i + .5) / n for i in range(n))]


# ==== subframe: two long beams, cross members, consoles below the locker [336, 343, 344]
for s, n in ((-1, 'L'), (1, 'R')): channel(f'Sub_Beam_{n}', (s * .800, -1.420, 1.283), (s * .800, 1.290, 1.283), .080, .045, (-s, 0, 0), t=.006)
blocks('Sub_Cross', [((-.795, .795), (y - .030, y + .030), (1.246, 1.318)) for y in (-1.385, -.760, -.451, .459, .900, 1.255)])
blocks('Sub_Foot', [((s * .69, s * .91), (y - .045, y + .045), (1.236, 1.246)) for s in (-1, 1) for y in (-1.30, -.60, .30, .95)], GREEN, .25); bolts('Sub_Foot_Bolts', [((s * .875, y + d, 1.246), Z) for s in (-1, 1) for y in (-1.30, -.60, .30, .95) for d in (-.025, .025)], .009, .008)
for s in (-1, 1): prism(f'Sub_Console_{s}', [(1.030, 1.236), (1.030, 1.180), (1.300, 1.250), (1.300, 1.322), (.860, 1.322), (.860, 1.246)], 'x', s * .796, s * .842, GREEN, .003)
# ---- eyes for the crane on the platform [336, 343]
for y in (-.830, .560):
    many(f'Eye_{y}', [q for s in (-1, 1) for q in (block((s * .985, s * 1.030), (y - .048, y + .048), (1.236, 1.330)), pipe([(s * 1.008, y - .040, 1.300), (s * 1.008, y - .040, 1.390)] + [(s * 1.008, y - .040 * math.cos(k), 1.390 + .040 * math.sin(k)) for k in (math.pi * i / 10 for i in range(1, 10))] + [(s * 1.008, y + .040, 1.390), (s * 1.008, y + .040, 1.300)], .011, 10))], GREEN, .3)
# ==== tank: shell in two halves, joined by a flange with screws; ends pressed out [341, 343, 344]
q = [(0, .10), (.012, .066), (.034, .034), (.066, .012), (.10, 0)]; L = []; P0 = lambda d, y: [V((x, y, z)) for x, z in ((p.x, p.y) for p in inset([(a, b) for a, b in oval(TX, TZ)], d))] if d > 0 else [V((x, y, z)) for x, z in oval(TX, TZ)]
for e, d in q: L.append(P0(d, TY[0] + e))
L += [P0(0, TY[0] + .10 + (TY[1] - TY[0] - .20) * i / 6) for i in range(1, 6)] + [P0(d, TY[1] - e) for e, d in reversed(q)]
v, f = loft(L, (True, True)); smooth(mesh('Tank_Shell', v, f, GREEN), 40)
fz = 1.782; fl = lambda d: [V((*p, 0)) for p in rect((-TX - d, TX + d), (TY[0] - d, TY[1] + d), .085 + d)]
v, f = loft([[p + Z * h for p in fl(d)] for d, h in ((-.02, fz - .006), (.020, fz - .006), (.022, fz - .004), (.022, fz + .004), (.020, fz + .006), (-.02, fz + .006))], (False, False)); smooth(mesh('Tank_Flange', v, f, GREEN), 40)
bolts('Tank_Flange_Bolts', [((s * (TX + .011), y, fz + d), (0, 0, 1 if d > 0 else -1)) for s in (-1, 1) for y in (-.58 + .082 * i for i in range(15)) for d in (.006, -.006)], .006, .005)
bolts('Tank_Flange_Bolts_End', [((x, y, fz + d), (0, 0, 1 if d > 0 else -1)) for y in (TY[0] - .011, TY[1] + .011) for x in (-.80 + .1 * i for i in range(17)) for d in (.006, -.006)], .006, .005)
for s, n in ((-1, 'L'), (1, 'R')):      # white stripe on the side, lies on the bulge
    z = [1.819 + .078 * i / 4 for i in range(5)]; X_ = lambda h: TX * (1 - (abs(h - TC) / TZ) ** 2.7) ** (1 / 2.7) + .0015
    many(f'Stripe_{n}', [([V((s * X_(h), y, h)) for h in z for y in (-.365, .377)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)])], LABEL, .5, look=X * s)
# ---- saddles and straps with their screws [336, 341, 343]
for i, y in enumerate((-.451, .459)):
    O_ = oval(TX + .004, TZ + .004, 72); low = [p for p in O_ if p[1] < 1.60]; R_ = sorted([p for p in low if p[0] > .52], key=lambda p: p[1])
    for s, n in ((-1, 'L'), (1, 'R')):
        out = [(.560, 1.320), (.830, 1.320), (.935, 1.500), (.935, 1.605), (R_[-1][0], 1.605)] + [tuple(p) for p in reversed(R_)]
        for d in (-.056, .050): prism(f'Saddle_{n}{i}{d}', [(s * a, b) for a, b in out], 'y', y + d, y + d + .006, GREEN, .001)
        many(f'Saddle_Back_{n}{i}', [([V((s * a, y + h, b)) for a, b in ((.830, 1.320), (.915, 1.466)) for h in (-.05, .05)] + [V((s * (a - .005), y + h, b)) for a, b in ((.830, 1.320), (.915, 1.466)) for h in (-.05, .05)], [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]), block((s * .872, s * .934), (y - .050, y + .050), (1.572, 1.580))], GREEN, .3)
        many(f'Strap_Screw_{n}{i}', [turned([(.009, 0), (.009, .345)], (s * .925, y, 1.525), Z, 12), turned([(.016, 0), (.016, .030), (.012, .034)], (s * .925, y, 1.580), Z, 6), turned([(.022, 0), (.022, .006)], (s * .925, y, 1.574), Z, 16), turned([(.015, 0), (.015, .014)], (s * .925, y, 1.548), Z, 6)], GREEN, .4); blocks(f'Strap_Yoke_{n}{i}', [((s * .905, s * .945), (y - .030, y + .030), (1.838, 1.868))], GREEN, .2)
    top = [p for p in oval(TX + .001, TZ + .001, 120) if p[1] > 1.853]; top.sort(key=lambda p: -math.atan2(p[1] - TC, p[0])); n = len(top); h = [(a * 1.0065, TC + (b - TC) * 1.0132) for a, b in top]
    many(f'Strap_{i}', [([V((a, y + e, b)) for q_ in (top, h) for a, b in q_ for e in (-.026, .026)], [f_ for k in range(n - 1) for f_ in ((2 * n + 2 * k, 2 * n + 2 * k + 1, 2 * n + 2 * k + 3, 2 * n + 2 * k + 2), (2 * k, 2 * k + 2, 2 * n + 2 * k + 2, 2 * n + 2 * k), (2 * k + 1, 2 * k + 3, 2 * n + 2 * k + 3, 2 * n + 2 * k + 1))])], GREEN)
# ---- rail on top: bow across the front, bar along the right side [336, 345]
zt = lambda x: TC + TZ * (1 - (abs(x) / TX) ** 2.7) ** (1 / 2.7)      # height of the tank at x
many('Rail', [pipe(bend([(.40, -.457, zt(.40)), (.40, -.457, 2.272), (.40, .489, 2.272), (.40, .489, zt(.40))], .035, 6), .011, 12), pipe(bend([(.34, .515, zt(.34)), (.24, .515, 2.325), (-.24, .515, 2.325), (-.34, .515, zt(.34))], .035, 6), .011, 12)], GREEN, .6); many('Rail_Feet', [turned([(.028, -.004), (.028, .006), (.012, .010)], (x, y, zt(abs(x))), Z, 16) for x, y in ((.40, -.457), (.40, .489), (.34, .515), (-.34, .515))], GREEN, .15)
# ==== locker across the front: two flaps with hinges, latches and handles, slots at the ends [342 to 345]
t = .003; x0, x1 = -BX, BX
blocks('Locker_Box', [((x0, x1), (BY[0], BY[0] + t), BZ), ((x0, x1), BY, (BZ[0], BZ[0] + t)), ((x0 - .004, x1 + .004), (BY[0] - .004, BY[1] + .012), (BZ[1] - t, BZ[1])), ((-.004, .004), (BY[0], BY[1] - .004), BZ), ((x0, x1), (BY[1] - .030, BY[1] - .024), BZ)], GREEN, None, .001)
for s, n in ((-1, 'L'), (1, 'R')):
    O_ = [(1.060, 1.488 + .020 * i) for i in range(4)]; e = prism(f'Locker_End_{n}', [(BY[0], BZ[0]), (BY[1], BZ[0]), (BY[1], BZ[1]), (BY[0], BZ[1])], 'x', s * (BX - .002), s * BX, GREEN)
    many(f'Locker_Rim_{n}', [block((s * BX, s * (BX + .004)), a, b, .001) for a, b in (((BY[0], BY[0] + .012), BZ), ((BY[1] - .012, BY[1]), BZ), ((BY[0] + .012, BY[1] - .012), (BZ[0], BZ[0] + .012)), ((BY[0] + .012, BY[1] - .012), (BZ[1] - .012, BZ[1])))], GREEN, .5)
    many(f'Locker_Slots_{n}', [([V((s * (BX + a), y, z + b)) for y in (1.062, 1.202) for a, b in ((0, -.007), (.010, -.005), (.010, .001), (0, .008))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (0, 1, 2, 3), (4, 5, 6, 7)]) for _, z in O_], GREEN, .25); boxes(f'Locker_Slots_Dark_{n}', [((s * BX, s * (BX + .0012)), (1.066, 1.198), (z - .0125, z - .007)) for _, z in O_], DARK, .2)
    a, b = mirror(s, (.004, BX - .001)); prism(f'Locker_Flap_{n}', rect((a, b), (BZ[0] + .002, BZ[1] - .006), .006), 'y', BY[1] - .003, BY[1] + .002, GREEN, .0015)
    many(f'Locker_Flap_Edge_{n}', [block((a, b), (BY[1] - .022, BY[1] - .003), (BZ[0] + .002, BZ[0] + .005), .001), block((a, a + .003), (BY[1] - .022, BY[1] - .003), (BZ[0] + .005, BZ[1] - .008), .001), block((b - .003, b), (BY[1] - .022, BY[1] - .003), (BZ[0] + .005, BZ[1] - .008), .001)], GREEN, .5)
    H = [s * x for x in (.13, .53, .95)]; many(f'Locker_Hinges_{n}', [w for x in H for w in (pipe([(x - .030, BY[1] + .007, BZ[1] - .002), (x + .030, BY[1] + .007, BZ[1] - .002)], .006, 10), block((x - .028, x + .028), (BY[1] + .001, BY[1] + .005), (BZ[1] - .040, BZ[1] - .004), .001), block((x - .028, x + .028), (BY[1] - .030, BY[1] + .006), (BZ[1], BZ[1] + .003), .001))], GREEN, .2); bolts(f'Locker_Hinge_Rivets_{n}', [((x + d, BY[1] + .005, BZ[1] - .026), Y) for x in H for d in (-.016, .016)], .005, .003, GREEN)
    many(f'Locker_Latches_{n}', [w for x in (s * .10, s * .94) for w in (turned([(.020, 0), (.020, .008), (.016, .012), (.004, .012)], (x, BY[1] + .002, BZ[0] + .040), Y, 20), block((x - .004, x + .004), (BY[1] + .012, BY[1] + .024), (BZ[0] + .024, BZ[0] + .056), .0015), block((x - .013, x + .013), (BY[1] - .020, BY[1] + .008), (BZ[0] - .012, BZ[0] + .004), .001))], DARK, .2)
    many(f'Locker_Handle_{n}', [pipe(bend([(s * .52 - .072, BY[1], BZ[0] + .062), (s * .52 - .072, BY[1] + .034, BZ[0] + .062), (s * .52 + .072, BY[1] + .034, BZ[0] + .062), (s * .52 + .072, BY[1], BZ[0] + .062)], .012, 4), .007, 10), block((s * .52 - .085, s * .52 + .085), (BY[1] + .002, BY[1] + .005), (BZ[0] + .045, BZ[0] + .079), .001)], GREEN, .3)
# ---- step of grating above it, on arms from the front saddles [336, 342, 343]
SY, SZ = (.770, 1.160), 1.822; blocks('Step_Frame', [((x0, x1), (y - .003, y + .003), (SZ - .052, SZ)) for y in (SY[0] + .003, SY[1] - .003)] + [((x - .003, x + .003), (SY[0] + .006, SY[1] - .006), (SZ - .052, SZ)) for x in (x0 + .003, x1 - .003)] + [((x0, x1), (SY[0], SY[0] + .005), (SZ, SZ + .055))], GREEN, None, .001)
many('Step_Grating', [block((x0 + .006 + (x1 - x0 - .012) * i / 30 - .0015, x0 + .006 + (x1 - x0 - .012) * i / 30 + .0015), (SY[0] + .006, SY[1] - .006), (SZ - .032, SZ), .0004) for i in range(1, 30)] + [block((x0 + .006, x1 - .006), (y - .0012, y + .0012), (SZ - .016, SZ - .001), .0004) for y in (SY[0] + .39 * i / 9 for i in range(1, 9))], GREEN)
many('Step_Teeth', [([V((x, y - .007, SZ)), V((x, y + .007, SZ)), V((x, y, SZ + .006)), V((x + .002, y, SZ + .003))], [(0, 1, 2), (0, 2, 3), (1, 2, 3)]) for i in range(1, 30) for x in (x0 + .006 + (x1 - x0 - .012) * i / 30,) for y in (SY[0] + .02 + .024 * j for j in range(15))], GREEN, .05)
for s, n in ((-1, 'L'), (1, 'R')):
    prism(f'Step_Arm_{n}', [(.505, 1.605), (.505, 1.520), (.560, 1.530), (.800, 1.690), (1.140, 1.735), (1.140, 1.772), (.770, 1.772)], 'x', s * .936, s * .942, GREEN, .001); many(f'Step_Arm_Lip_{n}', [([V((s * x, y, z)) for x in (.936, .976) for y, z in (a, b, (b[0], b[1] - .005), (a[0], a[1] - .005))], [(0, 1, 5, 4), (3, 2, 6, 7), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5)]) for a, b in (((.505, 1.605), (.770, 1.772)), ((.560, 1.530), (.800, 1.690)))], GREEN, .5)
    bolts(f'Step_Arm_Bolts_{n}', [((s * .942, y, z), (s, 0, 0)) for y, z in ((.525, 1.585), (.525, 1.540), (.80, 1.752), (1.10, 1.752))], .010, .009); blocks(f'Step_Post_{n}', [((s * .905, s * .936), (1.080, 1.110), (BZ[1], SZ - .052))], GREEN, .4)
# ==== cabinet: shell of one piece with round edges, two openings, column with slots between them [336 to 339, 343]
E_ = rect((-CX, CX), CZ, .070); w = .060; Q = [(0, CR), (0, CF - w)] + [(w * (1 - math.cos(k)), CF - w + w * math.sin(k)) for k in (math.pi / 2 * i / 6 for i in range(1, 7))]
v, f = loft([[V((p.x, y, p.y)) for p in (inset(E_, d) if d else [V(p) for p in E_])] for d, y in Q], (False, True)); smooth(mesh('Cab_Shell', v, f, GREEN), 40)
face = prism('Cab_Face', E_, 'y', CR - .002, CR + .004, GREEN)
for s in (-1, 1): cut(face, prism('t', rect(mirror(s, OPEN[0]), OPEN[1], .045), 'y', CR - .05, CR + .05, GREEN), 'DIFFERENCE')
prism('Cab_Column', [(-.196, CZ[0] + .012), (.196, CZ[0] + .012), (.196, CZ[1] - .012), (-.196, CZ[1] - .012)], 'y', CR - .044, CR - .001, GREEN, .008)
many('Cab_Slots', [([V((x, CR - .044 - a, z + b)) for x in (-.110, .060) for a, b in ((0, -.008), (.009, -.006), (.009, .002), (0, .009))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (0, 1, 2, 3), (4, 5, 6, 7)]) for z in (1.478 + .0215 * i for i in range(13))], GREEN, .4); boxes('Cab_Slots_Dark', [((-.106, .056), (CR - .0453, CR - .044), (z - .0135, z - .008)) for z in (1.478 + .0215 * i for i in range(13))], DARK, .3)
ring('Cab_Slots_Frame', rect((-.122, .072), (1.452, 1.750), .012), rect((-.114, .064), (1.460, 1.742), .008), 'y', CR - .047, CR - .044, GREEN)
bolts('Cab_Rivets', [((x, CR - .044, z), -Y) for x in (-.180, .180) for z in (1.40 + .10 * i for i in range(7))], .005, .003, GREEN); blocks('Cab_Base', [((-.98, .98), (CR + .02, CF - .03), (1.320, 1.356))])
for s, n in ((-1, 'L'), (1, 'R')): ring(f'Cab_Rubber_{n}', rect(mirror(s, (OPEN[0][0] - .008, OPEN[0][1] + .010)), (OPEN[1][0] - .012, OPEN[1][1] + .012), .052), rect(mirror(s, (OPEN[0][0] + .004, OPEN[0][1] - .002)), (OPEN[1][0], OPEN[1][1]), .045), 'y', CR - .009, CR - .001, GREEN, .002)
many('Cab_Hinge_Eyes', [w_ for s in (-1, 1) for h in (1.480, 1.905) for w_ in (block((s * (CX - .001), s * (CX + .005)), (CR + .004, CR + .062), (h - .034, h + .034), .001), pipe([(s * (CX + .012), CR - .014, h - .034), (s * (CX + .012), CR - .014, h - .002)], .008, 10), block((s * (CX + .001), s * (CX + .012)), (CR - .010, CR + .010), (h - .034, h - .002), .001))], DARK, .3); bolts('Cab_Hinge_Bolts', [((s * (CX + .005), CR + y, h + d), (s, 0, 0)) for s in (-1, 1) for h in (1.480, 1.905) for y in (.022, .046) for d in (-.018, .018)], .006, .004)
many('Cab_Label', [([V((x + a, CR - .0035, z + b)) for a, b in ((-.055, -.013), (.055, -.013), (.055, .013), (-.055, .013))], [(0, 1, 2, 3)]) for x, z in ((-.10, 1.340), (.03, 1.340))], ALU, .12, look=-Y)
part('body', since)
# ==== inside: linings, floor, shelves with the drawer on the left; pump and pipes on the right [338, 339]. Loose things that lay there in the photos are left out (Andx)
since = names(); a0, a1, y0, y1, z0, z1 = .200, .985, CR + .006, CF - .035, 1.385, 2.030
for s, n in ((-1, 'L'), (1, 'R')):
    q0, q1 = mirror(s, (a0, a1)); C = lambda x, y, z: V((x, y, z)); W_ = [(q0, y0, z0), (q1, y0, z0), (q1, y0, z1), (q0, y0, z1), (q0, y1, z0), (q1, y1, z0), (q1, y1, z1), (q0, y1, z1)]
    for k, (fc, lk, m) in enumerate((((4, 5, 6, 7), (0, -1, 0), GREEN), ((0, 4, 7, 3), (1, 0, 0), GREEN), ((1, 5, 6, 2), (-1, 0, 0), GREEN), ((3, 2, 6, 7), (0, 0, -1), GREEN), ((0, 1, 5, 4), (0, 0, 1), WOODF))): many(f'In_Lining_{n}{k}', [([V(W_[i]) for i in fc], [(0, 1, 2, 3)])], m, look=lk)
    many(f'In_Strut_{n}', [turned([(.011, 0), (.011, .26), (.008, .265)], (s * .60, CR + .030, 2.006), (s, 0, 0), 14), turned([(.005, .26), (.005, .33)], (s * .60, CR + .030, 2.006), (s, 0, 0), 10), block((s * .575, s * .615), (CR + .018, CR + .042), (2.006, 2.029), .001)], GREEN, .4)
SX = (-.945, -.262); many('In_Shelves', [block(SX, (CR + .022, y1 - .02), (z, z + .010), .001) for z in (1.632, 1.862)] + [block((x, x + .008), (CR + .022, y1 - .02), (z0, 1.862), .001) for x in (SX[0], SX[1] - .008)] + [block(SX, (CR + .016, CR + .022), (z - .012, z + .012), .001) for z in (1.636, 1.866)], GREEN)
many('In_Drawer', [block((-.925, -.520), (CR + .020, y1 - .06), (1.877, 1.970), .003), pipe(bend([(-.785, CR + .020, 1.925), (-.785, CR - .004, 1.925), (-.660, CR - .004, 1.925), (-.660, CR + .020, 1.925)], .012, 4), .007, 10)], GREEN)
yw = y1 - .001; many('In_Manhole', [turned([(.004, 0), (.165, 0), (.165, .012), (.150, .018), (.110, .018), (.106, .026), (.004, .026)], (.520, yw, 1.665), -Y, 44)], GREEN); bolts('In_Manhole_Bolts', around((.520, yw - .026, 1.665), -Y, .085, 8) + around((.520, yw - .014, 1.665), -Y, .157, 16), .007, .006, GREEN)
many('In_Suction', [cyl((.222, -1.05, 1.905), (.80, -.24, -.115), .036, .42, 24), flange((.552, -1.149, 1.8575), (.80, -.24, -.115), .056, .030, 28), cyl((.58, -1.157, 1.853), (.80, -.24, -.115), .044, .080, 24), turned([(.044, 0), (.056, .004), (.056, .022), (.046, .026)], (.655, -1.20, 1.842), -Y, 28), cyl((.655, -1.16, 1.842), -Y, .040, .045, 24)], GREEN); many('In_Suction_Mouth', [turned([(.030, 0), (.046, 0), (.050, .006), (.050, .016), (.043, .022), (.030, .022), (.028, .002)], (.655, -1.226, 1.842), -Y, 32)], ALU, .2); many('In_Suction_Dark', [turned([(.003, 0), (.030, 0)], (.655, -1.232, 1.842), -Y, 24)], BLACK, .1)
PX, PYY = .845, -1.250      # hand pump: round case with ribs, its shaft to the front, pipe up to two mouths, pipe down to two more
many('In_Pump', [turned([(.004, 0), (.070, 0), (.098, .012), (.104, .020), (.104, .034), (.110, .038), (.110, .052), (.098, .056), (.080, .066), (.034, .072), (.028, .110), (.012, .112), (.012, .175)], (PX, PYY + .06, 1.705), -Y, 40)], GREEN); bolts('In_Pump_Bolts', around((PX, PYY + .008, 1.705), -Y, .103, 10), .007, .008, GREEN); blocks('In_Pump_Fork', [((PX - .050, PX + .020), (PYY - .125, PYY - .108), (1.697, 1.713))], GREEN, .2)
blocks('In_Pump_Foot', [((PX + .06, .984), (PYY - .01, PYY + .05), (1.655, 1.755)), ((.976, .984), (PYY - .06, PYY + .09), (1.620, 1.790))], GREEN)
many('In_Pipes', [pipe(bend([(PX, PYY + .03, 1.780), (PX, PYY + .03, 1.905), (PX - .105, PYY - .01, 1.935)], .07, 7), .028, 16), pipe(bend([(PX, PYY + .03, 1.640), (PX, PYY + .03, 1.440)], .03), .028, 16), flange((PX, PYY + .03, 1.800), Z, .045, .022, 24), flange((PX, PYY + .03, 1.605), Z, .045, .022, 24), cyl((PX, PYY + .10, 1.945), -Y, .028, .10, 16)], GREEN)
MOUTHS = [((PX - .085, PYY - .010, 1.940), (-.55, -.8, .10), False), ((PX + .060, PYY - .020, 1.950), (0, -1, 0), True), ((PX + .030, PYY - .030, 1.560), (0, -1, 0), True), ((PX + .020, PYY - .030, 1.455), (0, -1, 0), True)]
many('In_Mouths', [turned([(.030, 0), (.040, .004), (.040, .030), (.052, .034), (.052, .052), (.046, .056)] + ([] if shut else [(.041, .056), (.037, .050), (.037, .012)]), c, d, 32) for c, d, shut in MOUTHS] + [cyl(V((x, PYY + .03, z)), -Y, .026, .062, 16) for x, z in ((PX + .030, 1.560), (PX + .020, 1.455), (PX + .060, 1.950))], GREEN)
many('In_Caps', [w_ for c, d, shut in MOUTHS if shut for w_ in (turned([(.050, .054), (.050, .068), (.044, .072), (.034, .072), (.032, .066), (.003, .066)], c, d, 32), block((c[0] - .030, c[0] + .030), (c[1] - .078, c[1] - .066), (c[2] - .005, c[2] + .005), .002))], GREEN, .3); many('In_Mouth_Dark', [turned([(.003, .014), (.038, .014)], MOUTHS[0][0], MOUTHS[0][1], 24)], BLACK, .1)
def chain(a, b, sag, n): P = [V(a).lerp(V(b), i / n) - Z * sag * math.sin(math.pi * i / n) for i in range(n + 1)]; return [pipe([(p + q) / 2 + (V((0, .005 * math.cos(k), 0)) if i % 2 else (q - p).cross(Y).normalized() * .005 * math.cos(k)) + (q - p) * .62 * math.sin(k) for k in (2 * math.pi * j / 8 for j in range(8))], .0014, 4, True) for i, (p, q) in enumerate(zip(P, P[1:]))]


many('In_Chains', chain((PX - .10, PYY - .062, 1.895), (PX + .01, PYY - .02, 1.800), .055, 16) + chain((PX + .020, PYY - .10, 1.410), (PX + .055, PYY - .04, 1.400), .020, 7), CHROME, .12)
many('In_Lever', [turned([(.011, 0), (.011, .24)], (.945, PYY - .050, 1.560), Z, 14), turned([(.022, -.13), (.022, .02), (.018, .022)], (.945, PYY - .050, 1.560), Z, 20)], GREEN, .3); many('In_Lever_Grip', [turned([(.004, .19), (.015, .192), (.0165, .20), (.0165, .305), (.012, .318), (.003, .322)], (.945, PYY - .050, 1.600), Z, 18)], SRED, .2); blocks('In_Lever_Clip', [((.915, .984), (PYY - .068, PYY - .032), (1.690, 1.706))], DARK, .2)
# ---- below the dome lid: collar, cover with six wing nuts, two vents [336, 337, 343]
DZ = zt(0); many('In_Dome', [turned([(.262, -.03), (.262, .020), (.275, .022), (.275, .034), (.250, .038), (.246, .046), (.10, .062), (.004, .064)], (0, .01, DZ), Z, 56)], GREEN)
G_ = around((0, .01, DZ + .036), Z, .262, 6); many('In_Dome_Nuts', [w_ for c, _ in G_ for w_ in (turned([(.007, 0), (.007, .040)], c, Z, 10), turned([(.013, .006), (.013, .022), (.009, .026)], c, Z, 12), block((c.x - .028, c.x + .028), (c.y - .004, c.y + .004), (c.z + .012, c.z + .026), .002))], GREEN, .2)
many('In_Vents', [turned([(.020, 0), (.020, .050), (.032, .054), (.036, .066), (.032, .080), (.018, .090), (.003, .092)], (-.10, -.09, DZ + .055), Z, 24), pipe(bend([(.12, .10, DZ + .05), (.12, .10, DZ + .125), (.20, .10, DZ + .125)], .035, 6), .016, 14), turned([(.016, 0), (.022, .002), (.022, .016), (.016, .018)], (.20, .10, DZ + .125), X, 18)], GREEN, .4); part('inside', since)
# ==== doors: plastic trays with round edges, latch in a hollow at the free edge, plates inside [336, 338, 340, 343]
for p, s in (('wtr_dl', -1), ('wtr_dr', 1)):
    since = names(); n = 'Door_' + p; xs = mirror(s, (.199, CX - .001)); a, b = CR - .046, CR - .010; Q = rect(xs, (CZ[0] + .002, CZ[1] - .002), .066); I_ = lambda d, y: [V((q_.x, y, q_.y)) for q_ in (inset(Q, d) if d else [V(q_) for q_ in Q])]
    v, f = loft([I_(d, y) for d, y in ((.030, a + .016), (.022, b), (.004, b), (0, b - .003), (0, a + .012), (.004, a + .004), (.012, a))], (True, True)); smooth(mesh(f'{n}_Leaf', v, f, GREEN), 40)
    many(f'{n}_Panel', [raised(lambda u, v_, h: V((u, a + .016 + h, v_)), rect(mirror(s, (.46, .78)), (1.52, 1.86), .012), [(0, 0), (.003, .006)])], GREEN, .5)      # plate behind which the sign outside is screwed on
    lx = s * .262; ring(f'{n}_Latch_Rim', rect((lx - .040, lx + .040), (1.650, 1.760), .010), rect((lx - .034, lx + .034), (1.656, 1.754), .008), 'y', a - .003, a + .001, GREEN); many(f'{n}_Latch', [block((lx - .034, lx + .034), (a - .0008, a), (1.656, 1.754), .0002), block((lx - .014, lx + .014), (a - .003, a - .001), (1.672, 1.738), .001)], DARK, .2)
    many(f'{n}_Lock', [block((lx - .028, lx + .028), (a + .016, a + .034), (1.640, 1.770), .002), turned([(.006, 0), (.006, .34)], (lx, a + .026, 1.535), Z, 10), block((lx - .010, lx + .010), (a + .016, a + .036), (1.545, 1.560), .001), block((lx - .010, lx + .010), (a + .016, a + .036), (1.850, 1.865), .001)], DARK, .3)
    many(f'{n}_Hinges', [w_ for h in (1.480, 1.905) for w_ in (pipe([(s * (CX + .012), CR - .014, h + .002), (s * (CX + .012), CR - .014, h + .034)], .008, 10), block((s * (CX - .002), s * (CX + .012)), (CR - .020, CR - .010), (h + .002, h + .034), .001), block((s * (CX - .0015), s * (CX + .003)), (a + .006, CR - .012), (h - .034, h + .034), .001))], DARK, .3)
    if s > 0:      # plates with the short manual and the lubrication scheme, lines only
        yy = a + .0172; q_ = lambda u0, u1, z_0, z_1, o: ([V((u, yy + o, z)) for u, z in ((u0, z_0), (u1, z_0), (u1, z_1), (u0, z_1))], [(0, 1, 2, 3)])
        many('Plate_Manual_Back', [q_(.800, .945, 1.555, 1.835, 0), q_(.590, .800, 1.890, 1.965, 0)], BLACK, .3, look=Y); many('Plate_Note', [q_(.815, .945, 1.890, 1.965, 0)], LABEL, .2, look=Y)
        many('Plate_Manual_Lines', [q_(.805 + .0, .940, z, z + .0012, .0008) for z in (1.562 + .0125 * i for i in range(18))] + [q_(x, x + .0010, 1.560, 1.830, .0008) for x in (.806, .816, .828, .838, .848, .858, .868, .939)] + [q_(.880, .880 + .02 + .03 * abs(math.sin(i * 1.7)), z, z + .004, .0008) for i, z in enumerate(1.566 + .0125 * i for i in range(18))] + [q_(.598, .670, z, z + .0012, .0008) for z in (1.900 + .010 * i for i in range(6))] + [q_(x, x + .0012, 1.900, 1.951, .0008) for x in (.598, .625, .669)] + [q_(.690, .790, z, z + .0015, .0008) for z in (1.902, 1.935)] + [q_(x, x + .0015, 1.902, 1.936, .0008) for x in (.690, .720, .765, .789)], LABEL, .1, look=Y)
        many('Plate_Note_Lines', [q_(.825, .935 - .03 * abs(math.sin(i * 2.1)), z, z + .003, .0008) for i, z in enumerate((1.900, 1.908, 1.921, 1.929, 1.943, 1.953))], DARK, .06, look=Y)
    if s < 0:      # sign on the outer face: white frame with the symbol for water on black [343]
        o_ = lambda pts: ([V((-.800 + u, a - .0024, 1.570 + z)) for u, z in pts], [tuple(range(len(pts)))]); many('Door_Sign_Back', [([V((-.800 + u, a - .0012, 1.570 + z)) for u, z in ((-.095, -.080), (.095, -.080), (.095, .090), (-.095, .090))], [(0, 1, 2, 3)])], BLACK, .2, look=-Y)
        bar = lambda u0, u1, z_0, z_1: o_([(u0, z_0), (u1, z_0), (u1, z_1), (u0, z_1)])


        def line(q, w):
            """painted line of width w through the points"""
            r = [V((*p, 0)) for p in q]; d = [(r[min(k + 1, len(r) - 1)] - r[max(k - 1, 0)]).normalized() for k in range(len(r))]
            return [o_([tuple(p_.xy) for p_ in (r[k] - Z.cross(d[k]) * w / 2, r[k + 1] - Z.cross(d[k + 1]) * w / 2, r[k + 1] + Z.cross(d[k + 1]) * w / 2, r[k] + Z.cross(d[k]) * w / 2)]) for k in range(len(r) - 1)]


        loops = [w_ for k in (-1, 1) for w_ in line([(-.020 + k * .044 * math.cos(h) ** .8, -.005 + .036 * math.sin(h) * math.cos(h)) for h in (math.pi / 2 * (m_ / 12 - 1) * .98 for m_ in range(25))], .007)]
        three = line([(.058 + .009 * math.cos(h) , -.033 + .012 * math.sin(h)) for h in (math.radians(160 - 25 * m_) for m_ in range(10))], .007) + line([(.058 + .011 * math.cos(h), -.059 + .013 * math.sin(h)) for h in (math.radians(75 - 25 * m_) for m_ in range(11))], .007)
        many('Door_Sign_Print', [bar(-.080, .040, -.075, -.066), bar(-.080, .040, -.061, -.053), bar(-.080, .040, .050, .058), bar(-.080, -.072, -.053, .050), bar(.032, .040, -.053, .050), bar(-.0235, -.0165, .058, .084), bar(-.0230, -.0170, -.036, .024), o_([(-.030, .020), (-.010, .020), (-.020, .034)]), o_([(-.035, -.026), (-.020, -.036), (-.005, -.026), (-.011, -.043), (-.029, -.043)])] + loops + three, LABEL, .15, look=-Y)
    part(p, since)
# ==== dome lid: box with cut corners, sloped at the top, opens to the left [336, 341, 343, 345]
since = names(); hx, _, hz = WTR['wtr_lid']; a_, b_, c_ = .300, .315, .075; O8 = lambda d: [V((x, y + .01)) for x, y in ((-a_ + d + c_, -b_ + d), (a_ - d - c_, -b_ + d), (a_ - d, -b_ + d + c_), (a_ - d, b_ - d - c_), (a_ - d - c_, b_ - d), (-a_ + d + c_, b_ - d), (-a_ + d, b_ - d - c_), (-a_ + d, -b_ + d + c_))]
lv = lambda d, z: [V((p.x, p.y, z)) for p in O8(d)]; v, f = loft([lv(.012, 2.262), lv(.004, 2.262), lv(0, 2.266), lv(0, 2.372), lv(.004, 2.378), lv(.060, 2.424), lv(.066, 2.426)], (False, True)); smooth(mesh('Lid_Shell', v, f, GREEN), 30)
v, f = loft([lv(.012, 2.262), lv(.012, 2.366), lv(.064, 2.414)], (False, True)); smooth(mesh('Lid_Lining', v, f, GREEN), 30)
for q_ in bpy.data.objects['Lid_Lining'].data.polygons: q_.flip()
many('Lid_Ribs', [block((x - .004, x + .004), (-.25, .27), (2.398, 2.414), .001) for x in (-.12, .12)], GREEN); many('Lid_Handle', [pipe(bend([(.300, -.05, 2.315), (.335, -.05, 2.315), (.335, .07, 2.315), (.300, .07, 2.315)], .015, 4), .008, 10)], GREEN, .3)
many('Lid_Hinges', [w_ for y in (-.18, .20) for w_ in (pipe([(hx, y - .035, hz), (hx, y + .035, hz)], .009, 10), block((hx + .002, hx + .012), (y - .030, y + .030), (hz, hz + .050), .001))], DARK, .2); many('Lid_Latches', [block((.300, .309), (y - .014, y + .014), (2.268, 2.310), .001) for y in (-.16, .18)], DARK, .15); part('wtr_lid', since)
since = names(); many('Lid_Seat', [block((x0_, x1_), (y0_, y1_), (zt(.30) - .02, 2.262), .002) for x0_, x1_, y0_, y1_ in ((-.292, -.284, -.23, .25), (.284, .292, -.23, .25), (-.22, .22, -.297, -.289), (-.22, .22, .309, .317))], GREEN, .6); many('Lid_Hinge_Feet', [block((hx - .008, hx + .004), (y - .055, y - .036), (zt(.30) - .015, hz + .009), .001) for y in (-.18, .20)] + [block((hx - .008, hx + .004), (y + .036, y + .055), (zt(.30) - .015, hz + .009), .001) for y in (-.18, .20)], DARK, .2); part('body', since)
for n, p in {**WTR, 'sign': (-.80, CR, 1.57)}.items(): e = bpy.data.objects.new('P_' + n, None); e.location = p; e.empty_display_size = .05; col.objects.link(e)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); T_ = {}
for o in col.objects:
    if o.type != 'EMPTY': k = sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons); T_.setdefault(o['part'], []).append((k, o.name))
for k, q in T_.items(): print('TRI', k, sum(a for a, _ in q), sorted(q, reverse=True)[:9])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'water.blend')); print('SAVED')
