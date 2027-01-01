# Turntable trailers: plan

Nothing here is built or tested in the game yet. Two axles, the front one on a turntable that the drawbar steers (Drehschemelanhänger). One base for a whole family, like `t15` for the 1.5 t trailers. Finished parts move to `PLAN.md`.

## The family
All from `refs/ulrich_*`, see `refs/SOURCES.md`.

| Trailer | Length | Bed outside | Gross | What it needs beyond the base |
| --- | --- | --- | --- | --- |
| **7 t transport, BWB 2300125** | 8.57 m | 6.25 m | 11.2 t | **first one** |
| 4 t transport, BWB 2300126 | 7.57 m | 5.25 m | 8.2 t | shorter frame and bed. Loads: FM cabin II, two generators |
| 10 t transport, BWB 2300228 | 8.57 m | 6.15 m | 15.0 t | second rear axle |
| 7 t for bridge pontoons, BWB 2300122 | 10.67 m | 8.10 x 2.12 m | 11.8 t | frame of its own, 12.00 R 20, wheelbase 6.00 m, track 2.00 m |
| 12.5 t container | 9.29 m | – | 18.0 t | frame of its own, ISO locks, four supports. Its page gives 3.8 t empty and 14.2 t payload in spite of the name |
| 6 t detachable loads, BWB 2300123 | no data | – | – | really two parts, front and rear carriage with the load between them |

4, 7 and 10 t are 2.50 m wide and 3.69 to 3.70 m high with canvas, bed 2.435 m wide inside. Length less bed is 2.32 m for both the 4 t and the 7 t: most likely the same front carriage and drawbar. That is why they come first.

**Why the 7 t first:** 98 photos, among them almost square side views (016, 075), without canvas (037 to 044), drawbar and turntable (018, 019, 056, 076, 077, 081). The 4 t has 46. It is for the KAT1. Whether the LKW 2t mil may pull the 4 t has to be looked up, `m_fMaxMass` of its coupling decides.

**Estimates for the 7 t:** wheelbase 4.05 m, front axle 1.1 m behind the front of the bed, rear axle 1.1 m ahead of its end (photo 016 alone, corrected for perspective with the size of the wheels; to be repeated in solved cameras, one photo misled us by 0.16 m before). Middle of the turntable to the eye 3.45 m, if it sits above the front axle and the 8.57 m count with the drawbar level. Tyres 10.00 R 20, 3.3 to 3.7 t empty (advert of a dealer). 4 t: wheelbase about 3.1 m.

## How it drives
Kinematic model without tyre slip, truck with 4.5 m wheelbase and the coupling 1.6 m behind its rear axle (assumed):

| | 4 t | 7 t | pontoons |
| --- | --- | --- | --- |
| Largest turntable angle, truck circle of 12.4 m radius | 15° | 20° | 30° |
| The same, 7.8 m | 26° | 34° | 57° |
| The same, 6.4 m | 33° | 46° | does not settle |
| Straight reverse, drawbar 3° off: folded to 50° after | 6.0 m | 6.8 m | 7.8 m |

- The turntable needs **60 degrees** to each side
- **Reversing folds it up within 4 to 10 m.** That is true to life, a driver has to correct all the time. In the game it would be a nuisance: hence the lock

## How to build it in the engine

**A, recommended: one vehicle, the front axle steers.** The drawbar is a moving part without a body of its own.
- Since 1.9 every steered axle can have a *kingpin axis*, the centre its wheels turn around. Put it for both front wheels in the middle of the turntable, upright, and the wheels should circle around it like a real turntable. `Fixed Axle Distance` 0 switches Ackermann off, both wheels must turn by the same angle
- The angle follows from where the coupling is: direction from the turntable to the coupling, seen from the trailer. Script: `SetSteering(angle / largest angle)` in every step
- The joint may only keep the distance between turntable and coupling, the length of the drawbar. There seems to be no distance joint, so a 6DOF joint made anew along the drawbar in every step, with only its long axis locked. The client does this already (`EOnSimulate`, `EOnPostSimulate`), the server would have to as well while driving; standing still it keeps one, so that parked trailers can sleep
- Gain: one entity, one owner, one set of corrections. Stands on four wheels by itself: **no support wheel, no rollers**. No weight on the coupling

**B, fallback: two vehicles.** Front carriage with drawbar and the trailer on top, joined like a semitrailer. `Andx_CoreTrailerComponent` and `Andx_CoreHitchComponent` on the front carriage, `FIFTH_WHEEL` between both: mostly code that exists. But two vehicles that the server corrects each for itself, and already now the coupling jumps up to 19 cm with one. Everything twice: handing over, saving, wreck, deleting, damage. Right for the 6 t with detachable loads, at most

### First: an experiment without a model
A test addon with plain boxes or the wheels of the 1.5 t trailer, never published. Written, not yet run: `experiments/turntable/README.md`, with branch `turntable-trailer` of Andx Core. A has to pass all of this before anybody models anything:

| Question | Passed if |
| --- | --- |
| Do both wheels circle around a kingpin 1 m beside them? | `Show diag shapes`, and trailer turns on the spot without scrubbing |
| Does the engine accept 60 degrees? | wheels reach it in the diagnosis |
| Does `SetSteering()` hold on a trailer without a driver? 1.9 lets driverless vehicles steer by themselves, for example down a slope | value stays, also parked on a slope |
| How fast does it follow? `Maximum Steering Speed` of the car controller limits it | less than 2 degrees behind at 30 km/h in a bend |
| Does the joint with one locked axis hold? | length of the drawbar right to 1 cm, straight, bends, braking |
| The same on the client of a server? The client replays its moves after a correction, and may do so without our steering and joint | no worse than the 1.5 t trailer. Also 50, 100 and 150 ms ping |
| Does the lock work? | reverse 30 m straight and around a corner without folding, no jump when locking and unlocking |
| Truck changes hands | `-Car swap`, 210 times without a crash |

If only the kingpin fails: wheels steer on the spot, 50 degrees at most, and the turntable is only drawn. If the joint fails: `Physics6DOFSpringJoint`, or forces along the drawbar. If `SetSteering()` fails: B.

### Andx Core
A subclass `Andx_CoreTurntableTrailerComponent`, so that the 1.5 t trailers and the published attributes stay as they are. It needs the parts of the base class that differ as methods of their own, first a change without effect, tested with the old trailers.

| Part | Today | Turntable |
| --- | --- | --- |
| Eye | fixed in the trailer | at the end of the drawbar: turntable, length, angle |
| New attributes | – | `m_vTurntable`, `m_fDrawbar`, `m_fMaxTurn` (60), signals for turning and tilting |
| `Join()` | rolls the whole trailer over | first swings the drawbar to the coupling, then rolls it the rest. Backing up roughly is enough |
| `CreateJoint()` | ball or fifth wheel | only the length, locked also sideways |
| `LimitAngle()` | truck to trailer | two limits: truck to drawbar, drawbar to trailer |
| Coupled | – | every computer works the angle out from truck and trailer, nothing to send |
| Left alone | support wheel | server keeps the angle (`RplProp`), saved with the vehicle. Drawbar sinks to the ground, as in 016 and 075 |

Brakes, lamps, handing over, wreck and the coupling of the truck stay.

### Model
- `model/turntable.py`: front carriage (turntable, axle, springs, drawbar, hoses) and frame, with wheelbase and bed length as parameters. `model/export_turntable.py`, `tools/trailers/turntable.py`, and the entries `CLAUDE.md` lists for a new trailer
- Bones: `v_turntable` turns, below it `v_drawbar` tilts and ends at `eye`, front wheels below `v_turntable`. The simulation reads the wheel bones only once at the start: the picture needs our own signal
- Wheel: new, 10.00 R 20. Camouflage traced from 016 and 075
- The drawbar needs a collider that moves with it, clear of the frame at 60 degrees
- Canvas, boards, plate and warning boards after the pattern of the 1.5 t trailer. Supplies: more than its 400

## Order
1. Experiment, A. Decide
2. Core: methods of their own, then the subclass
3. 7 t with plain boxes: driving, coupling, reversing, server
4. Model, textures, boards, canvas of the 7 t
5. 4 t from the same scripts, then its loads
6. 10 t. Afterwards pontoons and container, each with its own frame

Only 1 to 3 carry risk. Steps 4 to 6 are work of the kind this project has done five times.

## Decisions (Andx)
- **7 t first** (BWB 2300125)
- **Lock for the turntable** to reverse with, see below. Whether the real trailers have one is not known: an addition for the game
- **Fixed mass** whatever the load, as with the 1.5 t trailer. About 5.5 t (estimate), to be tested with the KAT1 5 t, also uphill

### The lock
- Action at the drawbar, "Lock turntable" and "Unlock turntable", only while standing or at walking pace and with the turntable within about 5 degrees of straight. The server decides, all players see it, saved with the vehicle
- Locked: steering stays at 0, and the joint also holds the eye sideways. Up and down stays free, or trailer and truck would lift each other on bumps. The trailer then follows like one with a single axle, its front tyres scrub in bends
- Limit of the angle while locked: truck to trailer, as in the Core today
- Forgotten and driven off: the first version opens it by itself above about 10 km/h forwards, to be confirmed by Andx
- Differs in the first version: the bolt holds the angle the turntable has (at most 5 degrees) instead of pulling it to 0, or the trailer would jump. And it is not saved, because a saved trailer stands alone; where the drawbar points is

## Sources for the engine
- [Changes and improvements in 1.9](https://reforger.armaplatform.com/news/modding-update-sept-24-2026): kingpin axis, Steering class, simulation and animation apart, steering speed
- [1.9.0.5 Experimental](https://reforger.armaplatform.com/news/experimental-september-15-2026): driverless vehicles steer by themselves, simulation values can be changed by script but are not sent to other players
- [Server authoritative vehicles](https://reforger.armaplatform.com/news/server-authoritative-vehicles): corrections and replaying
- Not read: the script API and the wiki of Bohemia refuse automated access. That there is no distance joint comes from a search engine only. Check both in the Workbench
