# Experiment: trailer with a turntable

A trailer of boxes with the sizes of the 7 t (estimates, `model/TURNTABLE.md`), to find out whether the engine can do it before anybody models anything. Never publish.

**State: written without the Workbench. Nothing here or in the Core script has been compiled, imported or driven yet.** Checked so far: brackets, IDs, references to other files, bones in the exported model, and the signs of the angles by calculation.

## Before
- `Andx_Core` on branch `turntable-trailer`, next to this repo, as are `Andx_KAT1` and `Andx_LKW_2t_mil` (or `ANDX_CORE`, `ANDX_KAT1`, `ANDX_LKW` with their folders). Models of this repo and of the trucks imported as usual
- Workbench of Andx Trailers closed: the experiment uses the same port and a profile of its own

## Start
```
python experiments/turntable/run.py start
python experiments/turntable/run.py validate
python experiments/turntable/run.py import
```
`validate` first: errors in the script are the likeliest thing to go wrong. Then open a flat world, play, and with X Z as a free place (truck 10.2 m ahead, so that the coupling is within reach):
```
python experiments/turntable/run.py tool spawn "{2DB32BCCECB71626}Prefabs/TurntableTest/Turntable_Test.et X Z 0"
python experiments/turntable/run.py tool spawn "{064F2C0548CA170C}Prefabs/Vehicles/Wheeled/KAT1/KAT1_5t_flatbed.et X Z+10.2 0 keep"
python experiments/turntable/run.py core turntable "X Z 15 couple"
python experiments/turntable/run.py core turntable "X Z 15 watch"
python experiments/turntable/run.py tool drive "a 0.5 0.3 0"
python experiments/turntable/run.py core turntable
```
`Z+10.2` is a number to work out. `drive` takes gear, throttle, steering and brake, gear 0 is reverse. `turntable` without values gives the angles of drawbar and front wheels, the error of the drawbar length (gap), and the largest of each since `watch`. After driving away, `lock` and `unlock` need the new place of the trailer.

## Questions, in this order
Stop at the first one that fails: the answers below it mean nothing then.

| | Question | How | Passed if | Result |
| --- | --- | --- | --- | --- |
| 1 | Does it load and stand? | spawn it alone | no errors, four wheels on the ground, does not creep, drawbar hangs down | |
| 2 | Do both wheels circle around the middle of the turntable? | `Show diag shapes`, drive bends | wheels stay below the turntable and do not scrub | |
| 3 | 60 degrees? | tight bend at walking pace | `wheels` follows `drawbar` up to 60 | |
| 4 | Does `SetSteering()` hold without a driver? | park it alone, also on a slope | `wheels` stays | |
| 5 | How fast does it follow? | 30 km/h in a bend | wheels less than 2 degrees behind the drawbar | |
| 6 | Does the joint keep the length? | straight, bends, braking | gap below 0.01 m | |
| 7 | Stops and folding | reverse without lock | folds to the stops, nothing flies | |
| 8 | Lock | reverse 30 m straight and around a corner | no folding, no jump when locking and unlocking, opens above 10 km/h forwards | |
| 9 | Server and client | test server, 50, 100 and 150 ms | no worse than the 1.5 t trailer | |
| 10 | Truck changes hands | `-Car swap`, set to this prefab | 210 times without a crash | |
| 11 | The old trailers | `-Car trailers` and `-Car swap` as they are | as before: their base class has changed a little | |

## Guesses, where to look if it fails
- **Free axes of the joint** (6, 8): `SetLimit(axis, -1, 1)` and the same for the angles is meant as "one metre and one radian of play around where it is now". Engines differ. If the trailer sticks to the truck stiffly, look at `CreateJoint()` first
- **Kingpin in the middle** (2): only the trucks' own use is known, close to the wheel. There is one axis, mirrored by the engine; at x = 0 both sides get the same
- **Ackermann** (2): steers both wheels by different angles, which is wrong here. `Fixed Axle Distance` 0 switches it off. Its name in the file is unknown, so it is not in the prefab: set it in the Workbench, save, and take the line over into `build.py`
- **Speed of the steering** (5): the same with `Maximum Steering Speed` of the car controller
- **`steering0`** (3 to 5): read as the angle of the front wheels in degrees. 999 means there is no such signal
- **Drawbar turns the wrong way** while the trailer drives correctly: only the factor of the animation, `MOVES` in `build.py`
- Springs are those of the 1.5 t trailer for the weight on each wheel

Not in it: lamps, wreck, anything solid at the drawbar.

## Changing it
Sizes in `model.py` (`blender -b --factory-startup -P experiments/turntable/model.py`), the rest in `build.py`. Then `run.py import`.
