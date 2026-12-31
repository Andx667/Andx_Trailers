"""Hinges of the flaps on the bodies, shared by the model of the body and the skeleton of the chassis: a flap hangs on a bone of the trailer. Metres, +Y forward, +X right"""
KPA = {'kpa_l': (-1.128, -.195, 2.332), 'kpa_r': (1.128, -.195, 2.332), 'kpa_f': (0, 1.028, 2.332), 'kpa_a': (0, -1.418, 2.332)}
GEN = {'gen_l': (-.757, -.023, 2.562), 'gen_r': (.757, -.023, 2.562), 'gen_dl': (-.757, -1.446, 2.126), 'gen_dr': (.757, -1.446, 2.126)}      # two flaps, two doors at the rear
WTR = {'wtr_dl': (-1.026, -1.464, 1.705), 'wtr_dr': (1.026, -1.464, 1.705), 'wtr_lid': (-.312, .01, 2.262)}      # two doors at the rear, dome lid (opens to the left)
FLAPS = {**KPA, **GEN, **WTR}
# field kitchen: walls of the roof (hinge at the eaves), cloth of the corners (hangs on the side wall), worktops, lids, ovens
TFK = {'wing_l': (-1.096, -.0165, 2.386), 'wing_r': (1.096, -.0165, 2.386), 'wing_f': (0, 1.021, 2.386), 'wing_a': (0, -1.054, 2.386),
       'corner_fl': (-1.096, 1.021, 2.386), 'corner_fr': (1.096, 1.021, 2.386), 'corner_al': (-1.096, -1.054, 2.386), 'corner_ar': (1.096, -1.054, 2.386),
       'table_l': (-1.052, 0, .972), 'table_r': (1.052, 0, .972), 'lid_fl': (-.4625, .060, 1.002), 'lid_fr': (.4625, .060, 1.002), 'lid_al': (-.4625, -.066, 1.002), 'lid_ar': (.4625, -.066, 1.002),
       'oven_l': (-.490, -1.008, .650), 'oven_r': (.490, -1.008, .650)}

TFK_FAN = {'fan_' + n: TFK['wing_' + n[0]] for n in ('fl', 'fr', 'al', 'ar')}      # corner cloths while the side is shut: parts of the end walls
TFK_LID = 54      # degrees: as far as two opposite ones go before they touch; in the photos 45 to 75 [052, 061]


def corner(n, back=True):
    """turns the folded cloth of a corner to where it hangs with the roof up: first out of the side wall, then up with it"""
    from math import radians; from mathutils import Matrix, Vector
    s, e = -1 if n[1] == 'l' else 1, 1 if n[0] == 'f' else -1; T, p = Matrix.Translation, Vector(TFK['corner_' + n])
    return T(p) @ Matrix.Rotation(radians(-s * TFK_ROOF['up']), 4, 'Y') @ Matrix.Rotation(radians(-s * e * TFK_ROOF['unfold']), 4, 'Z') @ T(-p)


TFK_ROOF = {'slope': .25307, 'up': 75.5, 'unfold': 160.5, 'corner': corner}      # walls end 14.5 degrees below level; angles in degrees
