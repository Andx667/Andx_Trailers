"""Hinges of the flaps on the bodies, shared by the model of the body and the skeleton of the chassis: a flap hangs on a bone of the trailer. Metres, +Y forward, +X right"""
KPA = {'kpa_l': (-1.128, -.195, 2.332), 'kpa_r': (1.128, -.195, 2.332), 'kpa_f': (0, 1.028, 2.332), 'kpa_a': (0, -1.418, 2.332)}
GEN = {'gen_l': (-.757, -.023, 2.562), 'gen_r': (.757, -.023, 2.562), 'gen_dl': (-.757, -1.446, 2.126), 'gen_dr': (.757, -1.446, 2.126)}      # two flaps, two doors at the rear
WTR = {'wtr_dl': (-1.026, -1.464, 1.705), 'wtr_dr': (1.026, -1.464, 1.705), 'wtr_lid': (-.312, .01, 2.262)}      # two doors at the rear, dome lid (opens to the left)
FLAPS = {**KPA, **GEN, **WTR}
