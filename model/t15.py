"""Single-axle trailer 1.5 t of the Bundeswehr (Anhänger, 2-Rad, 1,5 t, BWB 2300127) with its multi-purpose body: chassis, bed, boards. The wheel is that of the LKW 2t mil (parts/wheel.blend), truck and trailer share the 12.5 R 20.
Sizes: data table of refs/ulrich_anh127 (list.json), lengths and heights along the side from photo 184, scale the tyre (1.06 m): bed 2.65 m and platform 1.24 m come out as in the table. Details with the photo's number in brackets. What is guessed is in PLAN.md, Estimates.
Metres, +Y forward, +X right, ground Z 0, origin 0.16 m ahead of the axle (WY). Property 'part': chassis (default), bed, board_l, board_r, board_rear (turn about their lower edge), warning (the two boards with their arms, fold down before the gate opens), wheel.
Names decide the bone: Support_ = support wheel, folds up; Leg_ = rear supports, slide up.
Run: blender -b --factory-startup -P model/t15.py   -> t15.blend"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from closeup import *
FLOORB = mat('Bed_Floor', (.075, .055, .042), .85); CHROME = mat('Chrome', (.5, .5, .5), .3); REFLECT = mat('Reflector_Orange', (.62, .20, .02), .4); YELLOW = mat('Warn_Yellow', (.80, .42, .01), .4); WRED = mat('Warn_Red', (.62, .02, .02), .4)
KS = ((-1, 'L'), (1, 'R')); 


WY = -.16      # the axle lies behind the origin, wheel and mudguards almost in the middle of the platform [99, 184, 189, 336, 341]. The parts of the axle are made around Y 0 and moved at the end
R, TX = .51, .945                       # loaded radius as on the truck; half the track: estimate, the tyres end 2 cm inside the mudguards
PY, PX, PZ = (-1.43, 1.03), 1.165, 1.24      # platform: ends, half the width, top [data 2.46, 2.33, 1.24]
BY, BX, BZ, BT = (-1.49, 1.16), 1.125, 1.335, 1.835      # bed: ends, half the width, floor and hinge of the boards, top [data 2.65, 2.25, boards 0.50]
EYE = V((0, 2.985, .90))                # front edge at 3.06: 4.55 m over all [data]. Height: estimate
# ==== chassis ------------------------------------------------------------------------------------------------
# ---- wheel of the truck
since = names()
with bpy.data.libraries.load(os.path.join(HERE, 'parts', 'wheel.blend')) as (a, b): b.objects = list(a.objects)
SLOTS = {m.name: m for m in (GREEN, BLACK, DARK)}
for o in b.objects:
    col.objects.link(o); o['part'] = 'wheel'; o.data.transform(Matrix.Translation(V((TX, 0, R))))
    for i, m in enumerate(o.data.materials): o.data.materials[i] = SLOTS.get(re.sub(r'\.\d+$', '', m.name), m)
# ---- longitudinal beams with their round holes, cross members flush with the top [9, 10, 200]
for s, n in KS:
    o = channel(f'Frame_Beam_{n}', (s * .800, PY[0], 1.150), (s * .800, PY[1], 1.150), .160, .062, (-s, 0, 0), t=.007)
    for i, y in enumerate((.88, .62, .36, .10, -.16, -.42)): cut(o, lathe('t', [(.043, -.05), (.043, .05)], (s * .800, y, 1.150), GREEN, 20), 'DIFFERENCE')
    o.modifiers.new('Bevel', 'BEVEL').width = .002
blocks('Frame_Cross', [((-.795, .795), y, (z, 1.234)) for y, z in (((PY[0], PY[0] + .065), 1.065), ((-.94, -.86), 1.150), ((-.52, -.44), 1.150), ((-.08, 0), 1.150), ((.40, .48), 1.150), ((.74, .80), 1.150), ((PY[1] - .060, PY[1]), 1.090))])
blocks('Frame_Lash', [((x - .05, x + .05), (PY[1] - .002, PY[1] + .012), (1.110, 1.215)) for x in (-.42, .42)], GREEN, .25); bolts('Frame_Lash_Bolts', [((x + a, PY[1] + .012, z), Y) for x in (-.42, .42) for a in (-.026, .026) for z in (1.135, 1.19)])
blocks('Frame_Gussets', [((s * .60, s * .70), (y - .006, y + .006), (1.00, 1.152)) for s in (-1, 1) for y in (-1.15, -.90, -.48, -.04, .44)], GREEN, .3)
# ---- side strips of tread plate with their folded edge; the rhombs are real, one sees the strip from close by [186, 187, 9]
for s, n in KS:
    prism(f'Plate_{n}', [(s * .802, 1.228), (s * (PX - .003), 1.228), (s * (PX - .003), 1.185), (s * PX, 1.185), (s * PX, 1.233), (s * .802, 1.233)], 'y', *PY, GREEN); q = []
    nx, ny = 9, 62
    for i in range(nx):
        for j in range(ny):
            c = V((s * (.822 + .325 * (i + .5) / nx), PY[0] + (PY[1] - PY[0]) * (j + .5) / ny, 1.233)); a = math.radians(45 if (i + j) % 2 else -45); u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); q.append(([c + u * .0165, c + w * .0055, c - u * .0165, c - w * .0055, c + Z * .0028], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]))
    many(f'Plate_Tread_{n}', q, GREEN, .06)
    blocks(f'Reflector_Side_{n}', [((s * PX, s * (PX + .006)), y, (1.192, 1.222)) for y in ((.84, .96), (-1.34, -1.22))], REFLECT, .13)
# ---- drawbar: two box beams from below the platform to the flange [9, 177, 182, 184]
zb = (.862, .992); BEAM = {}
for s, n in KS:
    a, b = V((s * .700, .34)), V((s * .115, 1.93)); d = (b - a).normalized(); w = V((-d.y, d.x)) * .035; BEAM[n] = (a, b, d); prism(f'Bar_Beam_{n}', [tuple(p) for p in (a - w, b - w, b + w, a + w)], 'z_', *zb, GREEN, .008)
    blocks(f'Bar_Post_{n}', [((s * .60, s * .73), (.34, .50), (.985, 1.075)), ((s * .50, s * .585), (.72, .84), (.985, 1.155))], GREEN, .5); prism(f'Bar_Shoe_{n}', [(s * .60, .30), (s * .78, .30), (s * .78, .52), (s * .60, .60)], 'z_', .760, .864, GREEN, .006)
    bolts(f'Bar_Shoe_Bolts_{n}', [((s * .78, y, z), (s, 0, 0)) for y in (.35, .46) for z in (.79, .835)], .011, .010); seams(f'Bar_Seams_{n}', [([V((*(a.lerp(b, t) + w * 1.01), z)) for t in (.02, .98)], False) for z in (zb[0] + .012, zb[1] - .012)])
blocks('Bar_Cross', [((-.40, .40), (1.10, 1.17), (.885, .970))]); prism('Bar_Head', [(-.150, 1.80), (.150, 1.80), (.125, 1.945), (-.125, 1.945)], 'z_', .845, 1.010, GREEN, .008); many('Bar_Tube_Rear', [pipe([(-.55, .98, .93), (.55, .98, .93)], .030, 16)])
a, b, d = BEAM['R']; w = V((d.y, -d.x)); at = lambda t, o, z: V((*(a.lerp(b, t) + w * (.0352 + o)), z))      # type plates on the outer face of the right beam [173, 200]
for i, (t0, t1) in enumerate(((.40, .49), (.51, .60))):
    many(f'Bar_Label_{i}', [([at(t0, 0, .885), at(t1, 0, .885), at(t1, 0, .970), at(t0, 0, .970), at(t0, .0015, .885), at(t1, .0015, .885), at(t1, .0015, .970), at(t0, .0015, .970)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])], DARK, .15)
    many(f'Bar_Label_Lines_{i}', [([at(t0 + (t1 - t0) * u, .002, z) for u, z in ((x0, z0), (x1, z0), (x1, z0 + .007), (x0, z0 + .007))], [(0, 1, 2, 3)]) for z0 in (.895, .907, .919, .931, .943, .955) for x0, x1 in ((.07, .45), (.52, .92))], LABEL, .06, look=X)
# flange, tube with its bow, hinge with a pin across, shaft, eye [177, 187, 182]
FZ = .928; hj = V((0, 2.50, .915)); u = (EYE - hj).normalized()
many('Bar_Flange', [turned([(.060, 0), (.128, 0), (.132, .004), (.132, .020), (.128, .024), (.060, .024)], (0, 1.943, FZ), Y, 40), turned([(.060, 0), (.128, 0), (.132, .004), (.132, .020), (.128, .024), (.072, .024), (.066, .030)], (0, 1.970, FZ), Y, 40)])
bolts('Bar_Flange_Bolts', [((.107 * math.cos(k), 1.994, FZ + .107 * math.sin(k)), Y) for k in (2 * math.pi * i / 8 for i in range(8))], .011, .011); bolts('Bar_Flange_Nuts', [((.107 * math.cos(k), 1.943, FZ + .107 * math.sin(k)), -Y) for k in (2 * math.pi * i / 8 for i in range(8)) if abs(math.cos(k)) > .5], .011, .010)
many('Bar_Tube', [turned([(.066, 0), (.066, .30), (.058, .335), (.058, .43)], (0, 1.990, FZ), hj - V((0, 1.990, FZ)), 32)]); many('Bar_Hinge', [turned([(.02, -.078), (.070, -.076), (.074, -.070), (.074, .070), (.070, .076), (.02, .078)], hj, X, 36), turned([(.03, -.095), (.046, -.093), (.050, -.088), (.050, .088), (.046, .093), (.03, .095)], hj, X, 28)])
bolts('Bar_Hinge_Bolt', [(hj + X * .095, X), (hj - X * .095, -X)], .022, .020); many('Bar_Shaft', [turned([(.050, .02), (.050, .10), (.040, .13), (.036, .16), (.036, .34), (.043, .375), (.043, .42)], hj, u, 28)])
eye = [EYE + V((0, .064 * math.cos(k) * 1.02, 0)) + X * .064 * math.sin(k) for k in (2 * math.pi * i / 36 for i in range(36))]; many('Bar_Eye', [pipe(eye, .0235, 14, True)], DARK)
many('Bar_Bow', [pipe(bend([(0, 2.06, FZ + .062), (0, 2.06, FZ + .142), (0, 2.31, FZ + .142), (0, 2.31, FZ + .058)], .04, 6), .011, 12)], GREEN, .3)
# ---- hoses: two for the brake, one cable, with heads and blind couplings [177, 182, 9]
for i, (x, m, y1) in enumerate(((-.075, WRED, 2.70), (0, None, 2.78), (.075, YELLOW, 2.70))):
    cable(f'Hose_{i}', [(x * 1.1, 1.64, 1.02), (x * 1.2, 1.88, 1.10), (x * 1.9, 2.10, .98 - .05 * abs(i - 1)), (x * 1.9, 2.32, .66 + .05 * i), (x * 1.6, 2.54, .70 + .04 * i), (x * 1.3, 2.66, .92), (x, y1, 1.02)], .0125, BLACK)
    c, d = V((x, y1, 1.02)), V((0, 1, .25)).normalized()
    many(f'Hose_Head_{i}', [turned([(.013, -.01), (.022, 0), (.022, .035), (.034, .040), (.034, .062), (.026, .066), (.004, .066)] if m else [(.016, -.01), (.026, 0), (.028, .070), (.024, .078), (.004, .078)], c, d, 20)], DARK if m else BLACK, .15)
    if m: many(f'Hose_Cap_{i}', [turned([(.004, .064), (.030, .064), (.030, .074), (.022, .078), (.002, .078)], c, d, 20)], m, .1)
    many(f'Hose_Grip_{i}', [turned([(.017, -.09), (.017, -.01)], c, d, 12)], DARK, .1)
blocks('Hose_Holder', [((-.11, .11), (1.70, 1.76), (1.010, 1.030)), ((-.11, -.095), (1.70, 1.76), (1.02, 1.075)), ((.095, .11), (1.70, 1.76), (1.02, 1.075))], GREEN, .25)
for s in (-1, 1): cable(f'Pipe_{s}', [(s * .06, 1.68, 1.012), (s * .16, 1.62, 1.004), (s * .40, .98, 1.002), (s * .52, .55, 1.03), (s * .50, .20, 1.09), (s * .48, -.10, 1.09)], .006, DARK, 8, .3)
# ---- support wheel on the left beam: clamp, screw tube with its crank, fork, wheel. Folds up to the rear about the clamp [177, 178, 182, 184]
SP = V((-.355, 1.50, .925)); many('Clamp', [turned([(.05, -.06), (.060, -.058), (.060, .058), (.05, .06)], SP + Z * .02, Z, 24), block((SP.x + .03, SP.x + .13), (SP.y - .05, SP.y + .05), (.875, .985))]); bolts('Clamp_Bolts', [(SP + V((-.035, y, z)), -X) for y in (-.035, .035) for z in (-.02, .06)], .009, .01)
WC = V((SP.x, SP.y - .085, .112)); many('Support_Tube', [turned([(.024, .40), (.036, .402), (.036, 1.115), (.040, 1.118), (.040, 1.140), (.018, 1.145), (.018, 1.165)], (SP.x, SP.y, 0), Z, 24)]); many('Support_Inner', [turned([(.028, .275), (.028, .41)], (SP.x, SP.y, 0), Z, 20)], CHROME, .3)
many('Support_Crank', [pipe(bend([(SP.x, SP.y, 1.155), (SP.x, SP.y, 1.185), (SP.x - .14, SP.y, 1.185), (SP.x - .14, SP.y, 1.265)], .02), .0085, 10), turned([(.013, 1.19), (.013, 1.265), (.008, 1.27)], (SP.x - .14, SP.y, 0), Z, 12)], GREEN, .3)
for s in (-1, 1): prism(f'Support_Fork_{s}', fillet([(SP.y + .035, .290), (SP.y - .035, .290), (WC.y - .030, .130), (WC.y - .030, .088), (WC.y + .022, .088), (SP.y + .035, .215)], .012), 'x', SP.x + s * .033, SP.x + s * .040, GREEN, .002)
blocks('Support_Yoke', [((SP.x - .042, SP.x + .042), (SP.y - .036, SP.y + .036), (.268, .292))], GREEN, .3); lathe('Support_Tyre', [(.072, -.025), (.100, -.025), (.110, -.016), (.112, 0), (.110, .016), (.100, .025), (.072, .025)], WC, BLACK, 32); lathe('Support_Rim', [(.012, -.028), (.030, -.028), (.034, -.012), (.066, -.010), (.074, -.024), (.074, .024), (.066, .010), (.034, .012), (.030, .028), (.012, .028)], WC, GREEN, 32); bolts('Support_Axle', [(WC + X * .04, X), (WC - X * .04, -X)], .010, .010)
# ---- box for the canister on the right of the drawbar: open to the front, one shelf [9, 171, 177]
x0, x1, y0, y1, z0, z1 = .660, .960, .800, 1.120, .660, 1.095
blocks('Rack', [((x0, x1), (y0, y0 + .005), (z0, z1)), ((x0, x0 + .005), (y0, y1), (z0, z1)), ((x1 - .005, x1), (y0, y1), (z0, z1)), ((x0, x1), (y0, y1), (z0, z0 + .005)), ((x0, x1), (y0, y1), (.868, .873)), ((x0, x0 + .045), (y1 - .005, y1), (z0, z1)), ((x1 - .045, x1), (y1 - .005, y1), (z0, z1)), ((x0 + .03, x1 - .03), (y0 + .06, y1 - .06), (1.095, 1.165))], GREEN, None, .0015)
blocks('Rack_Bar', [((x0 - .010, x1 + .010), (y1, y1 + .008), (.950, .985)), ((x0 - .022, x0 - .008), (y1 - .02, y1 + .02), (.935, 1.0))], GREEN, .3); bolts('Rack_Bolts', [((x1, y, z), X) for y in (.84, 1.08) for z in (.70, 1.05)], .007, .006)
# ---- mudguards: sheet in three folds, lip on the outside, stays [184, 171, 187, 9]
GUARD = [(.735, .690), (.470, 1.190), (.440, 1.205), (-.510, 1.205), (-.540, 1.190), (-.780, .690)]
for s, n in KS:
    x = tuple(sorted((s * .800, s * 1.150))); g = [V(p) for p in GUARD]; h = [p + V((0, -.004)) if 1 < i < 4 else p + V((.0035 if i < 2 else -.0035, -.002)) for i, p in enumerate(g)]; many(f'Guard_{n}', [([V((x_, *p)) for x_ in x for q in (a, b) for p in q], [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]) for a, b in zip(zip(g, h), zip(g[1:], h[1:]))]);      # piece by piece: a thin bent polygon is split into wrong triangles
    lip = [(.735, .690), (.470, 1.190), (.440, 1.205)], [(-.510, 1.205), (-.540, 1.190), (-.780, .690)]
    for i, q in enumerate(lip): many(f'Guard_Lip_{n}{i}', [([V((s * (1.150 + o), y + e * k, z - g * k)) for k, o in ((0, 0), (.060, 0), (.060, .004), (0, .004)) for y, z in q for e, g in (((-1, .25) if i == 0 else (1, .25)),)], [(0, 1, 4, 3), (1, 2, 5, 4), (6, 7, 10, 9), (7, 8, 11, 10), (0, 1, 10, 9), (1, 2, 11, 10), (3, 4, 7, 6), (4, 5, 8, 7)])])
    blocks(f'Guard_Stays_{n}', [((s * .72, s * .86), (.555, .585), (.94, .965)), ((s * .72, s * .86), (-.655, -.625), (.94, .965))], GREEN, .3)
    boxes(f'Guard_Flap_{n}', [((s * .81, s * 1.14), (.735, .743), (.600, .735)), ((s * .81, s * 1.14), (-.790, -.782), (.600, .735))], BLACK, .3); bolts(f'Guard_Bolts_{n}', [((s * x_, y, .715), (0, d, 0)) for x_ in (.86, .975, 1.09) for y, d in ((.744, 1), (-.791, -1))], .006, .005, DARK)
# ---- boxes behind the wheels, one flap each [171, 184, 187, 189]
for s, n in KS:
    q = [(PY[0] + .005, 1.226), (PY[0] + .005, .935), (-.800, .935), (-.695, 1.226)]; prism(f'Locker_{n}', q, 'x', s * .700, s * 1.128, GREEN, .006); prism(f'Locker_Door_{n}', fillet([(PY[0] + .040, 1.175), (PY[0] + .040, .965), (-.845, .965), (-.770, 1.175)], .012), 'x', s * 1.128, s * 1.134, GREEN, .002)
    many(f'Locker_Hinge_{n}', [pipe([(s * 1.133, a, 1.178), (s * 1.133, a + .07, 1.178)], .006, 8) for a in (-1.33, -1.10, -.87)], GREEN, .1)
    for i, y in enumerate((-1.26, -.95)): many(f'Locker_Strap_{n}{i}', [block((s * 1.134, s * 1.139), (y - .020, y + .020), (.985, 1.09)), block((s * 1.137, s * 1.155), (y - .024, y + .024), (1.005, 1.018)), turned([(.010, 0), (.010, .012), (.006, .015)], (s * 1.138, y, 1.055), (s, 0, 0), 12)], GREEN, .13)
# ---- axle: square tube, hubs with brake drums, leaf springs, cylinders, air tank [11, 13, 180, 184, 200]
prism('Axle_Beam', rect((-.055, .055), (R - .055, R + .055), .012), 'x', -.74, .74, GREEN, .002)
for s, n in KS:
    many(f'Axle_Drum_{n}', [turned([(.06, .715), (.205, .720), (.212, .728), (.212, .738), (.200, .742), (.200, .850), (.06, .852)], (0, 0, R), (s, 0, 0), 40)], DARK); bolts(f'Axle_Drum_Bolts_{n}', [((s * .718, .135 * math.cos(k), R + .135 * math.sin(k)), (-s, 0, 0)) for k in (2 * math.pi * i / 10 for i in range(10))], .008, .007)
    xs = (s * .575, s * .645); L_ = []
    for i, h in enumerate((.62, .60, .46, .30)):      # leaves, bent up at the ends
        q = [(y, .600 - .012 * i + .10 * (y / .62) ** 2) for y in (h * k / 6 for k in range(-6, 7))]; L_.append(([V((x_, y, z + t)) for t in (0, .0095) for x_ in xs for y, z in q], [(j, j + 1, 14 + j, 13 + j) for j in range(12)] + [(26 + j, 27 + j, 40 + j, 39 + j) for j in range(12)] + [(j, j + 1, 27 + j, 26 + j) for j in range(12)] + [(13 + j, 14 + j, 40 + j, 39 + j) for j in range(12)] + [(0, 13, 39, 26), (12, 25, 51, 38)]))
    many(f'Axle_Spring_{n}', L_, DARK); many(f'Axle_Spring_Eyes_{n}', [turned([(.012, -.038), (.028, -.038), (.028, .038), (.012, .038)], (s * .61, y, .705), X, 18) for y in (-.62, .62)], DARK, .3)
    for i, y in enumerate((-.62, .62)): prism(f'Axle_Hanger_{n}{i}', fillet([(y - .045, .675), (y + .045, .675), (y + .075, 1.07), (y - .075, 1.07)], .02), 'x', s * .53, s * .565, GREEN, .003); prism(f'Axle_Hanger_Out_{n}{i}', fillet([(y - .045, .675), (y + .045, .675), (y + .075, 1.07), (y - .075, 1.07)], .02), 'x', s * .655, s * .69, GREEN, .003)
    many(f'Axle_Clips_{n}', [pipe(bend([(s * (.61 + e * .047), y, .425), (s * (.61 + e * .047), y, .628), (s * .61, y, .628)], .015), .008, 8) for e in (-1, 1) for y in (-.045, .045)], DARK, .2); blocks(f'Axle_Pad_{n}', [((s * .56, s * .66), (-.065, .065), (.430, .456)), ((s * .56, s * .66), (-.065, .065), (.612, .624))], DARK, .2)
    many(f'Axle_Cylinder_{n}', [turned([(.02, 0), (.072, .004), (.078, .030), (.078, .052), (.070, .060), (.070, .105), (.052, .118), (.012, .120), (.012, .200)], (s * .44, .125, R + .09), V((s * .9, -.25, -.15)), 28)], DARK, .5)
    many(f'Axle_Damper_{n}', [turned([(.020, 0), (.030, .004), (.030, .20), (.022, .204), (.022, .34)], (s * .49, -.08, .49), V((-s * .12, -.35, 1)), 18)], DARK, .4)
many('Air_Tank', [turned([(.02, -.36), (.075, -.352), (.108, -.325), (.115, -.30), (.115, .30), (.108, .325), (.075, .352), (.02, .36)], (0, .56, .985), X, 32)]); many('Air_Tank_Straps', [turned([(.114, -.02), (.119, -.02), (.119, .02), (.114, .02)], (x, .56, .985), X, 32) for x in (-.20, .20)], DARK, .3); many('Air_Tank_Drain', [turned([(.012, 0), (.012, .03), (.005, .035)], (0, .56, .872), -Z, 12)], CHROME, .1)
blocks('Brake_Valve', [((-.07, .07), (.86, .97), (.985, 1.075)), ((-.03, .03), (.97, 1.01), (1.0, 1.06))], DARK, .3); cable('Brake_Hose_L', [(-.10, .56, .90), (-.20, .40, .78), (-.36, .25 + WY, .66), (-.42, .16 + WY, .62)], .009, BLACK, 8, .4); cable('Brake_Hose_R', [(.10, .56, .90), (.20, .40, .78), (.36, .25 + WY, .66), (.42, .16 + WY, .62)], .009, BLACK, 8, .4)
# ---- spare wheel under the rear frame, on its winch, with the convoy cross in front [13, 180, 193]
SC = V((0, -.905, .865))
for n in ('Tyre', 'Tread', 'Rim'):
    s_ = next(o for o in col.objects if o.name.startswith(n + '_R1')); o = s_.copy(); o.data = s_.data.copy(); o.name = 'Spare_' + n; col.objects.link(o); o['part'] = 'chassis'; o.data.transform(Matrix.Translation(SC) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation(-V((TX, 0, R)))); [o.pop(k, None) for k in ('coarse', 'fine', 'size')]
blocks('Spare_Carrier', [((-.05, .05), (-1.375, -.50), (1.045, 1.085)), ((-.16, .16), (-.945, -.865), (.700, .725))], GREEN); many('Spare_Chain', [pipe([(0, -.905, .72), (0, -.905, 1.05)], .010, 8)], DARK, .3); many('Spare_Winch', [turned([(.03, -.05), (.055, -.048), (.055, .048), (.03, .05)], (.42, -1.36, .985), X, 24), pipe(bend([(.47, -1.36, .985), (.52, -1.36, .985), (.52, -1.44, .93), (.56, -1.46, .92)], .02), .009, 10)], GREEN, .3); blocks('Spare_Winch_Plate', [((.37, .46), (-1.40, -1.32), (1.03, 1.075))], GREEN, .3)
guide_cross(0, -1.445, .985, .90); blocks('Convoy_Holder', [((-.030, .030), (-1.446, -1.436), (.99, 1.115))], GREEN, .3)
# ---- rear: brackets for arms and underrun bar, the bar, supports with foot and handle [186, 187, 180]
AX = .600
for s, n in KS:
    for e in (-1, 1): prism(f'Rear_Bracket_{n}{e}', fillet([(-1.505, 1.200), (-1.425, 1.225), (-1.375, 1.225), (-1.375, .960), (-1.425, .790), (-1.505, .790)], .015), 'x', s * AX + e * .034, s * AX + e * .042, GREEN, .002)
    prism(f'Rear_Arm_{n}', fillet([(-1.495, .905), (-1.435, .905), (-1.435, .500), (-1.495, .420)], .012), 'x', s * AX - .024, s * AX + .024, GREEN, .003); bolts(f'Rear_Arm_Bolts_{n}', [((s * (AX + .042), -1.465, z), (s, 0, 0)) for z in (.870, .825)], .013, .012)
    many(f'Rear_Pin_{n}', [pipe(bend([(s * (AX + .05), -1.455, .955), (s * (AX + .115), -1.455, .955), (s * (AX + .115), -1.50, .93)], .02), .009, 10)], DARK, .15); cable(f'Rear_Pin_Chain_{n}', [(s * (AX + .055), -1.500, 1.16), (s * (AX + .075), -1.515, 1.00), (s * (AX + .10), -1.505, .94)], .004, DARK, 6, .1)
    q = V((s * (AX - .115), -1.345, 0)); many(f'Leg_Sleeve_{n}', [turned([(.024, .80), (.034, .802), (.034, 1.075), (.028, 1.08)], q, Z, 20)]); many(f'Leg_{n}', [turned([(.0225, .030), (.0225, .870)], q, Z, 18), pipe([q + V((-.075, 0, .335)), q + V((.075, 0, .335))], .007, 8)], GREEN, .6)
    blocks(f'Leg_Foot_{n}', [((q.x - .065, q.x + .065), (q.y - .055, q.y + .055), (.012, .020))], GREEN, .5); many(f'Leg_Foot_Boss_{n}', [turned([(.034, .018), (.030, .045), (.024, .060)], q, Z, 18)], GREEN, .3)
prism('Rear_Bar', rect((-1.540, -1.490), (.420, .520), .008), 'x', -1.095, 1.095, GREEN, .002); boxes('Rear_Bar_Caps', [((s * 1.0945, s * 1.0975), (-1.536, -1.494), (.424, .516)) for s in (-1, 1)], BLACK, .2)
for s, n in KS:
    t = lambda k: [(s * .945 + k * math.cos(a), .478 + k * math.sin(a)) for a in (math.pi / 2 + 2 * math.pi * i / 3 for i in range(3))]; prism(f'Reflector_Triangle_{n}', fillet(t(.105), .010), 'y', -1.549, -1.541, DARK, .001)
    many(f'Reflector_Triangle_Red_{n}', [([V((c.x + .0405 * math.cos(a + f * math.pi), -1.5505, c.y + .0405 * math.sin(a + f * math.pi))) for a in (math.pi / 2 + 2 * math.pi * i / 3 for i in range(3))], [(0, 1, 2)]) for f, cs in ((0, [V((s * .945, .478)) + V((math.cos(a), math.sin(a))) * .043 for a in (math.pi / 2 + 2 * math.pi * i / 3 for i in range(3))]), (1, [V((s * .945, .478))])) for c in cs], RED, .2, look=-Y)
# ---- lamps: wide one with indicator and brake light, two convoy lamps, side marker, fog lamp; number plate of two lines on the left, 340 x 200 mm, digits after 186 straightened [186, 187, 193]
for s, n in KS:
    blocks(f'Lamp_Panel_{n}', [((s * .665, s * 1.125), (-1.440, -1.430), (1.040, 1.226))], GREEN); box(f'Lamp_Case_{n}', tuple(sorted((s * .690, s * .905))), (-1.462, -1.438), (1.092, 1.178), DARK, .006)
    box(f'Rear_Brake_{n}', tuple(sorted((s * .698, s * .778))), (-1.478, -1.460), (1.100, 1.170), RED, .006); box(f'Rear_Tail_{n}', tuple(sorted((s * .782, s * .816))), (-1.478, -1.460), (1.100, 1.170), RED, .006); box(f'Rear_Indicator_{n}', tuple(sorted((s * .820, s * .897))), (-1.478, -1.460), (1.100, 1.170), ORANGE, .006); bolts(f'Lamp_Screws_{n}', [((s * x_, -1.462, 1.135), -Y) for x_ in (.694, .901)], .003, .002)
    many(f'Lamp_Convoy_{n}', [turned([(.040, 0), (.040, .050), (.034, .058), (.006, .058)], (s * .985, -1.440, 1.175), -Y, 28), turned([(.040, 0), (.040, .050), (.034, .058), (.006, .058)], (s * .955, -1.440, 1.082), -Y, 28)], GREEN, .3); many(f'Lamp_Convoy_Lens_{n}', [turned([(.016, .055), (.016, .061), (.012, .063), (.002, .063)], (s * .985, -1.440, 1.175), -Y, 18)], RED, .1)
    blocks(f'Marker_{n}', [((s * 1.085, s * 1.112), (-1.475, -1.438), (1.075, 1.205))], DARK, .3); box(f'Marker_Lens_{n}', tuple(sorted((s * 1.110, s * 1.140))), (-1.472, -1.440), (1.085, 1.195), RED, .006)['size'] = .3
blocks('Fog_Case', [((-.355, -.215), (-1.440, -1.400), (.930, 1.020)), ((-.30, -.27), (-1.42, -1.39), (1.01, 1.08))], DARK, .3); box('Fog_Lens', (-.348, -.222), (-1.456, -1.439), (.937, 1.013), RED, .006)
PC = V((-.885, -1.462, .930)); prism('Number_Plate_Panel', rect((PC.x - .172, PC.x + .172), (PC.z - .102, PC.z + .102), .012), 'y', -1.461, -1.456, WHITE, .001); blocks('Number_Plate_Stays', [((PC.x + a - .012, PC.x + a + .012), (-1.457, -1.435), (.96, 1.05)) for a in (-.10, .10)], GREEN, .2)
mark('Mark_Plate_Rear', PC, X, Z, .340, .200, slot('Number_Plate'), (0, 1 - 320 / 540, 340 / 540, 200 / 540), lift=.0005, part_='chassis')
for i, (x_, z_) in enumerate(((.049, .0435), (.103, .0435), (-.064, -.047), (-.010, -.047), (.0435, -.047), (.0995, -.047))): mark(f'Mark_Rear_{i + 1}', PC + X * x_ + Z * z_, X, Z, .050, .084, slot(f'Plate_Digit{i + 1}'), lift=.0015, part_='chassis')
part('chassis', since)
for o in col.objects:
    if re.match(r'(Hub|Rim|Tread|Tyre)_', o.name): o['part'] = 'wheel'
# ==== warning boards on their arms: a part of its own, turns down about the pin in the brackets [186, 180, 193]
since = names(); WP = V((0, -1.465, 1.135))
for s, n in KS:
    prism(f'Warn_Arm_{n}', fillet([(s * (AX - .028), 1.10), (s * (AX + .028), 1.10), (s * (AX + .028), 1.215), (s * (AX + .055), 1.250), (s * (AX + .055), 1.700), (s * (AX + .005), 1.700), (s * (AX + .005), 1.260), (s * (AX - .028), 1.225)], .012, 3), 'y', -1.548, -1.500, GREEN, .003); blocks(f'Warn_Foot_{n}', [((s * AX - .030, s * AX + .030), (-1.548, -1.440), (1.095, 1.165))], GREEN)
    bolts(f'Warn_Bolts_{n}', [((s * (AX + .030), -1.465, 1.13), (s, 0, 0))], .013, .012); c = s * .872; F = rect((c - .2115, c + .2115), (1.290, 1.713), .022)
    prism(f'Warn_Plate_{n}', F, 'y', -1.556, -1.550, GREEN, .001); ring(f'Warn_Rim_{n}', F, rect((c - .2015, c + .2015), (1.300, 1.703), .016), 'y', -1.566, -1.549, GREEN, .002)
    f = lambda q: [V((c + s * a, -1.5572, z)) for a, z in q]      # red from the upper inner edge down to a slanting line, yellow around it: mirror images [180]
    many(f'Warn_Yellow_{n}', [(f([(-.2015, 1.300), (.2015, 1.300), (.2015, 1.703), (.130, 1.703), (.075, 1.470), (-.2015, 1.430)]), [(0, 1, 4, 5), (1, 2, 3, 4)])], YELLOW, look=-Y); many(f'Warn_Red_{n}', [(f([(-.2015, 1.430), (.075, 1.470), (.130, 1.703), (-.2015, 1.703)]), [(0, 1, 2, 3)])], WRED, look=-Y)
    many(f'Warn_Rivets_{n}', [rivet((c + a, -1.5572, z), -Y, .006) for a in (-.17, .17) for z in (1.33, 1.67)], CHROME, .05); blocks(f'Warn_Clips_{n}', [((s * (AX + .02), s * (AX + .10)), (-1.549, -1.505), (z, z + .03)) for z in (1.36, 1.60)], GREEN, .2)
part('warning', since)
# ==== multi-purpose body ---------------------------------------------------------------------------------------
# ---- bottom frame, bolted to the platform with brackets; floor of brown boards between steel rails that run across [168, 199, 186]
since = names()
b_ = prism('Bed_Frame', [(-BX, PZ), (BX, PZ), (BX, BZ - .004), (-BX, BZ - .004)], 'y', *BY, GREEN, .004); cut(b_, box('t', (-BX + .05, BX - .05), (BY[0] + .05, BY[1] - .05), (1.0, 1.5), bevel=0), 'DIFFERENCE'); IY, IX = (-1.415, 1.085), 1.035
RAILS = [IY[0] + (IY[1] - IY[0]) * (i + 1) / 6 for i in range(5)]
box('Bed_Under', (-IX - .03, IX + .03), (IY[0] - .03, IY[1] + .03), (PZ + .004, BZ - .016), DARK, 0); e_ = [IY[0], *RAILS, IY[1]]
for i, (a, c) in enumerate(zip(e_, e_[1:])): box(f'Bed_Floor_{i}', (-IX - .02, IX + .02), (a + (.024 if i else -.02), c - (.024 if i < 5 else -.02)), (BZ - .018, BZ), FLOORB, .002)
blocks('Bed_Rails', [((-IX - .02, IX + .02), y, (BZ - .018, BZ + .001)) for r in RAILS for y in ((r - .021, r - .007), (r + .007, r + .021))], GREEN); boxes('Bed_Rail_Slots', [((-IX, IX), (r - .007, r + .007), (BZ - .017, BZ - .013)) for r in RAILS], DARK)
studs('Bed_Floor_Screws', [((x_, r + e * .055, BZ), Z) for r in RAILS for e in (-1, 1) for x_ in (-.95, -.32, .32, .95)], .008, .0015, DARK, 8, .05)
def bracket(M, name):
    """angle with two screws between bed and platform [186, 199]"""
    o = many(name, [block((-.056, .056), (.066, .100), (0, .008)), block((-.056, .056), (-.012, .066), (0, .007)), *[block((x_ - .005, x_ + .005), (-.008, .070), (.005, .026)) for x_ in (-.048, 0, .048)]], GREEN, .25); o.matrix_world = M; q = bolts(name + '_Bolts', [((x_, .028, .007), Z) for x_ in (-.025, .025)], .010, .014, CHROME, .08); q.matrix_world = M


side = lambda s, y, z, x_=BX: Matrix(((0, 0, s, s * x_), (s, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1))); end = lambda d, x_, z, y: Matrix(((-d, 0, 0, x_), (0, 0, d, y), (0, 1, 0, z), (0, 0, 0, 1)))
for s, n in KS:
    for i, y in enumerate((.72, -.98)): bracket(side(s, y, PZ - .010), f'Bed_Bracket_{n}{i}')
    bracket(end(1, s * .50, PZ - .010, BY[1]), f'Bed_Bracket_F{n}'); bracket(end(-1, s * .43, PZ - .010, BY[0]), f'Bed_Bracket_A{n}')
blocks('Bed_Rear_Eye', [((-.085, .085), (BY[0] - .010, BY[0] + .004), z) for z in ((1.262, 1.272), (1.312, 1.322))] + [((x_ - .006, x_ + .006), (BY[0] - .010, BY[0] + .004), (1.262, 1.322)) for x_ in (-.08, 0, .08)], GREEN, .25); boxes('Bed_Rear_Eye_Dark', [((-.08, .08), (BY[0] - .001, BY[0] + .002), (1.270, 1.314))], BLACK, .2)
blocks('Bed_Label', [((-.17, .03), (BY[1], BY[1] + .002), (1.268, 1.312))], CHROME, .25, .0005); boxes('Bed_Label_Print', [((x0_, x0_ + w_), (BY[1] + .002, BY[1] + .0026), (z, z + .004)) for z in (1.275, 1.283, 1.291, 1.299) for x0_, w_ in ((-.155, .07), (-.07, .08))], DARK, .06)
# ---- corner posts with their broad slope, box for the bows inside, latches of the boards outside [166, 167, 168, 189]
W, C_ = .145, .060      # width of a post, its slope
for s, n in KS:
    for d, t in ((1, 'F'), (-1, 'A')):
        ye = BY[1] if d > 0 else BY[0]; at2 = lambda a, c: (s * (BX - a), ye - d * c)      # a, c: from the outer side and from the end
        prism(f'Bed_Post_{t}{n}', [at2(*p) for p in ((C_, 0), (W, 0), (W, .042), (.090, .042), (.090, .090), (.042, .090), (.042, W), (0, W), (0, C_))], 'z_', PZ, BT + .004, GREEN, .003)
        lathe(f'Bed_Socket_{t}{n}', [(.019, BZ), (.025, BZ), (.025, BT - .02), (.019, BT - .02)], (*at2(.066, .066), 0), GREEN, 20, 'z', False)
        for k, (M, f) in enumerate(((Matrix(((0, 0, s, s * BX), (-d, 0, 0, ye - d * .085), (0, 1, 0, BT - .055), (0, 0, 0, 1))), 1), (Matrix(((-s, 0, 0, s * (BX - .085)), (0, 0, d, ye), (0, 1, 0, BT - .055), (0, 0, 0, 1))), 1))):
            if t == 'F' and k == 1: continue      # the front wall is fixed
            o = many(f'Bed_Latch_{t}{n}{k}', [block((-.026, .034), (-.030, .030), (0, .010)), turned([(.013, 0), (.013, .034), (.009, .037)], (0, .004, .004), Z, 16), block((-.012, .012), (-.175, .012), (.022, .032)), block((-.016, .016), (-.215, -.165), (.020, .036)), block((.030, .092), (-.010, .012), (.014, .024))], GREEN, .3); o.matrix_world = M
# ---- walls: folded panel, C rails along it, straps with their hinge eyes, rope rings, holes [166, 184, 189, 193, 199]
RZ = ((BT - .052, BT, .040), (1.555, 1.600, .030), (1.410, 1.452, .030))      # rails: from, to, how far they stand out of the panel


def wall(name, M, half, straps, eyes_=True, holes=()):
    """M: u along the wall, v up from the hinge, w outwards (0 = outer face of the rails); half its length"""
    old = names(); h = BT - BZ; q = lambda z: z - BZ
    P = many(name + '_Panel', [block((-half, half), (.002, h - .002), (-.090, -.042), .004)]); G = many(name + '_Inner', [block((-half + .004, half - .004), z, (-.0925, -.088), .0015) for z in ((.012, .098), (.106, .385), (.393, h - .012))])
    rl = [([V(p) for u in (-half + .004, half - .004) for p in ((u, q(a), -.043), (u, q(a), -.042 + d), (u, q(a) + .006, -.040 + d), (u, q(c) - .006, -.040 + d), (u, q(c), -.042 + d), (u, q(c), -.043))], [(i, i + 1, i + 7, i + 6) for i in range(5)] + [(0, 1, 2, 3, 4, 5), (6, 7, 8, 9, 10, 11)]) for a, c, d in RZ]; many(name + '_Rails', rl)
    many(name + '_Ends', [block((e * half, e * (half - .036)), (.02, h - .004), (-.043, -.006)) for e in (-1, 1)])
    st = []
    for u in straps: st += [block((u - .024, u + .024), (-.010, h - .012), (-.044, .000), .005), turned([(.010, -.036), (.021, -.036), (.021, .036), (.010, .036)], (u, .000, -.012), X, 18)]
    many(name + '_Straps', st, GREEN); many(name + '_Hinges', [turned([(.008, -e * .040), (.017, -e * .040), (.019, -e * .046), (.019, -e * .060), (.010, -e * .062)], (u, 0, -.012), X, 16) for u in straps for e in (-1, 1)] + [block((u + e * .040, u + e * .056), (-.042, .012), (-.045, -.004)) for u in straps for e in (-1, 1)], GREEN, .2)
    bolts(name + '_Bolts', [((u, z, .000), Z) for u in straps for z in (.085, .225, h - .040)], .0075, .006); s_ = sorted(straps); mids = [(a + b) / 2 for a, b in zip(s_, s_[1:])] + [(s_[0] - half) / 2 - .02, (s_[-1] + half) / 2 + .02]
    if eyes_:
        many(name + '_Rings', [pipe([(u + .017 * math.cos(k), .128 + .021 * math.sin(k), -.004 + .003 * math.sin(k)) for k in (2 * math.pi * i / 14 for i in range(14))], .0042, 8, True) for u in mids], DARK, .1); many(name + '_Ring_Plates', [turned([(.016, 0), (.016, .005), (.012, .007), (.012, .012), (.004, .014)], (u, .146, -.012), Z, 14) for u in mids], DARK, .1)
    if holes: many(name + '_Holes', [turned([(.021, 0), (.021, .0012), (.001, .0012)], (u, z, -.042), Z, 22) for u, z in holes], BLACK, .1)
    for o in col.objects:
        if o.name not in old: o.matrix_world = M
    return M


end_ = lambda d: Matrix(((-d, 0, 0, 0), (0, 0, d, BY[1] if d > 0 else BY[0]), (0, 1, 0, BZ), (0, 0, 0, 1))); HX = BX - W - .003
wall('Bed_Front', end_(1), HX, (-.78, -.27, .27, .78), True, ((-.66, .185), (.66, .185))); part('bed', since)
yb = (BY[0] + W + .003, BY[1] - W - .003); ym, yh = sum(yb) / 2, (yb[1] - yb[0]) / 2
for s, n in KS:
    since = names(); wall(f'Board_{n}', Matrix(((0, 0, s, s * BX), (s, 0, 0, ym), (0, 1, 0, BZ), (0, 0, 0, 1))), yh, [s * (y - ym) for y in (.84, .23, -.40, -1.04)], True, ((s * (-.98 - ym), .185),)); part('board_' + n.lower(), since)
since = names(); wall('Gate', end_(-1), HX, (-.78, -.27, .27, .78)); blocks('Gate_Box', [((.555, .735), (BY[0] - .012, BY[0] + .036), (1.640, 1.760))], GREEN, .4); bolts('Gate_Box_Screws', [((x_, BY[0] - .012, z), -Y) for x_ in (.57, .72) for z in (1.655, 1.745)], .004, .003); part('board_rear', since)


def sign(tag, c, right, up, k, part_):
    """tactical sign, as in markings.py"""
    r, u_ = V(right).normalized(), V(up).normalized()
    for n, x_, y, w_, h in [('Symbol', 0, 0, .200, .150), ('Echelon', 0, .080, .100, .030)] + [(f'Left{i + 1}', -.156 + .042 * i, -.033, .040, .064) for i in range(2)] + [(f'Right{i + 1}', .114 + .042 * i, -.033, .040, .064) for i in range(3)]: mark(f'Mark_{tag}_{n}', V(c) + r * x_ * k + u_ * y * k, r, u_, w_ * k, h * k, slot('Sign_' + n), part_=part_)


prism('Gate_Sign_Board', rect((-.700, -.350), (1.612, 1.768), .006), 'y', BY[0] - .003, BY[0] + .004, GREEN, .001)['part'] = 'board_rear'; sign('Gate', (-.525, BY[0] - .003, 1.688), X, Z, .72, 'board_rear')
# ==== points for the export
for o in col.objects:
    if o['part'] == 'wheel' or re.match('(Axle|Guard)_', o.name): o.data.transform(Matrix.Translation((0, WY, 0)))
for n, p in {'eye': EYE, 'support': SP, 'legs': (0, -1.345, .80), 'warning': WP, 'board_l': (-BX + .012, ym, BZ), 'board_r': (BX - .012, ym, BZ), 'board_rear': (0, BY[0] + .012, BZ), 'floor': (0, 0, BZ), 'com': (0, WY + .12, .85), 'axle': (0, WY, R), 'locker_l': (-1.13, -1.10, 1.05), 'drawbar': (0, 2.3, .95)}.items(): e = bpy.data.objects.new('P_' + n, None); e.location = p; e.empty_display_size = .05; col.objects.link(e)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); T_ = {}
for o in col.objects:
    if o.type != 'EMPTY': k = sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons); T_.setdefault(o['part'], []).append((k, o.name))
for k, q in T_.items(): print('TRI', k, sum(a for a, _ in q), sorted(q, reverse=True)[:9])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 't15.blend')); print('SAVED')
