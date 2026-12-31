"""Write materials, import settings and prefabs of the trailers.

Usage: python tools/build_addon.py      after export and bake in model/, whose manifest it reads
Every ID is derived from the file path, so a rerun never changes one. Values marked "estimate" have no source yet, see model/PLAN.md.
The parts lie in tools/trailers: base (shared by all), one file per chassis (t15 = 1.5 t, one axle), game (lists of the game).
"""
from trailers import game      # the last part, loads all the others

print("done", *game.VEHICLES)
