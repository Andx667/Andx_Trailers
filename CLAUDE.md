# Andx Trailers (Andx_Trailers)

Arma Reforger mod: Bundeswehr trailers for any truck with a coupling from Andx Core (KAT1, LKW 2t mil, later others), made by scripts like the vehicle mods. Own project of Andx.

- **Prefix** `Andx_Trailers`, addon ID in `addon/addon.gproj`, seed for resource IDs `Andx_Trailers:`. Never change them after the first release
- **Hard dependencies**: Andx Core (`FF96AC6B3F21D326`, `../Andx_Core`), which holds coupling, plates and moving parts, and the Bundeswehr Mod (`59673B087BFF710C`) for faction and depots. Refer to its files, never copy them
- **No vehicle mod is a dependency.** Nothing here may name a class or a file of KAT1 or LKW, they are only needed to test
- **Read first**: `model/PLAN.md`, `../Andx_Core/CLAUDE.md` (joints, trailers, test tools), the lessons in `../kat1_dev/CLAUDE.md` and `../unimog_dev/CLAUDE.md`

## Goals (Andx, for all of their mods)
- Highest possible quality in textures, models and features, without forgetting user experience and actual playability.
- Where feasible, choose the server authoritative solution: the server decides and simulates, clients send inputs and show the result.

## Rules
1. `addon/` is the only part that gets published. Never publish test helpers.
2. Never edit generated files, change the script that writes them.
3. Reference photos are for measuring only: not in git, not published. Add every new one to `model/refs/SOURCES.md`.
4. Mark guesses in `model/PLAN.md` under estimates. Say what was tested and how. The plan is no diary: when a step is done, remove it there, keep lessons here and leave the history to git.
5. Commit, push, merge or publish only when asked. Every release is a GitHub release first, then the same commit goes on the Workshop under the same version number. Andx Core has to be on the Workshop before.
6. Changes that players notice also belong in `docs/`, `README.md` and `workshop/`, in English only.
7. Red Crystal on every public picture, never the red cross. No company logos.

## Build
0. Canvas, only after a change to it: `blender -b --factory-startup -P model/canvas.py` (`-- pictures` for `canvas.blend`), `python model/make_canvas_textures.py`. No baking
1. `blender -b --factory-startup -P model/t15.py`: the model of the 1.5 t trailer, `t15.blend`. `blender -b model/t15.blend -P model/pictures.py` renders it from the places of the photos
2. `blender -b --factory-startup model/t15.blend -P model/export_t15.py`: detail levels, skeleton, colliders, lamps, wrecks, `export/manifest.json`
3. `blender -b --factory-startup model/export/t15_export.blend -P model/bake_surface.py -- t15`: always after 2, second UV set and baked maps, FBX files again. Two minutes, close Workbench first
4. `python model/make_surfaces.py [Paint] [T15] [T15Bed] [Wreck]`: textures, two can run side by side (numpy and Pillow). `python model/make_sign_textures.py` only after a change to plates or signs
   Generator: the same with `gen` (`gen.py`, `gen_pictures.py`, `export_gen.py`, `-- gen`, sheets `GEN`, `GENIn`)
   Water: the same with `wtr` (`water.py`, `water_pictures.py`, `export_water.py`, `-- wtr`, sheets `WTR`, `WTRIn` and `Water`, the camouflage of its body)
   Field kitchen: the same with `tfk` (`tfk.py`, `tfk_pictures.py`, `export_tfk.py`, `-- tfk`, sheets `TFK`, `TFKRoof`, `TFKTop` and `Kitchen`, its camouflage). `blender -b model/tfk.blend -P model/tfk_contacts.py` lists moving parts that touch something on their way
   Fuel pump: `model/kpa.py` (`kpa.blend`), `model/kpa_pictures.py`, `model/export_kpa.py` (after `export_t15.py`, which writes how the wreck lies), `bake_surface.py -- kpa`, sheets `KPA`, `KPAIn` and `Green` (plain paint of the chassis)
5. `python tools/build_addon.py` (parts in `tools/trailers/`: base, one file per chassis, game), `python tools/workbench.py start`, `import`

Workbench: port 5798. `tool <command>` calls `Andx_TrailersNetApi.c`, `core <command>` the one of Andx Core.

**Pictures:** `python model/game_pictures.py [previews] [thumbnail] [behind] [details] [canvas] [pump] [generator] [water] [kitchen]` with a running game, see the top of the script. The trailer stands straight behind the truck.

**Tests need a truck:** an empty addon of your own that depends on this mod, LKW and KAT1, all folders in `-addonsDir`, its profile in `REFORGER_PROFILE` (without it `import` waits for the wrong log for 30 minutes). Server: `pwsh -File ../kat1_testserver/run_mod.ps1 -Car trailers`, one and a half minutes, compares every bone and switch of truck and trailer.

## How it fits together
**A new trailer** gets a script of its own for model and export, an entry in `GROUPS` (`manifest.py`) and `OF` (`camo_pattern.py`), and a file in `tools/trailers/`. `closeup.py` has the shapes, `game_export.py` what every export needs, `tools/trailers/base.py` materials, signs, lamps, supplies and actions.

**A version of the 1.5 t trailer** is the same chassis with another body: `trailer()` in `tools/trailers/t15.py` takes the body, its moving parts, places and actions. The chassis has a sheet of its own (`T15`), so a new body brings only its own. Hinges of a body stand in `model/bodies.py`, read by the model, the export and the addon. `green=True` paints the chassis plain green through `m_sChassisPaint` of the markings component.

**Coupling:** `Andx_CoreTrailerComponent`. The model is as on the road, the signal `Trailers_T15_Support` (1 while the trailer stands alone) lets support wheel and rear supports down, `Trailers_T15_Crank` turns the crank and winds the wheel out of its tube. The Core sets them one after the other, `m_fCrankTime` apart. The wheels `v_wheel_l02` and `r02` are rollers at the support wheel that nobody sees.

**Canvas:** taken over from the LKW 2t mil. Three models in two slots (roof with sides and front, flap down or up) without colliders. `Andx_TrailersCanvasComponent` holds the state on the server, every computer changes the models. It is an option of the players, down at the start, not a prefab of its own (Andx). `Andx_TrailersBoardAction` blocks boards the cloth is tied to.

**Fuel pump:** four flaps with a signal each. `Andx_TrailersFlapsComponent` closes them above 1 m/s on the server and hides the slot `Inside` while all are shut. The rear flap also folds the warning boards away. No pumping yet (Andx).

**Generator:** the same component with two flaps and two doors. The instruments are part of the body, because one sees them through the windows. The doors end 9 mm above the warning boards, as on the photos, so they open with the boards up. `Andx_TrailersGeneratorComponent` runs it: the server holds the state and burns fuel from the vehicle's own tank (`SCR_FuelManagerComponent` of the base prefab), which the game refuels, saves and sends by itself. Other mods listen to `GetOnRunningChanged()` and call `SetRunning()`. `tool generator 1|0` switches it, `tool fuel <litres>` fills it.

**Compat with Advanced Equipment Reforged** is an addon of its own (`../Andx_Trailers_AER`), tried and measured: no addon leaves a symbol for `#ifdef`, and components of a missing mod in a prefab are not skipped silently, the trailer loses its whole list of actions.

**Water:** the same component with two doors and the dome lid. The doors turn through the warning boards, so either folds them away: `m_aOthers` of the action keeps them down while the other door is open. Body camouflaged (`WTR` in `camo_pattern.py`), loose things that lay in the lockers in the photos are left out (Andx).

**Field kitchen:** a chassis of its own (`chassis()` and `on=` of `trailer()` in `t15.py`), body and middle of the roof are part of it. Signals: `TFK_Left` and `TFK_Right` move wall, worktop and corner cloths of a side, `TFK_Ends` front and rear wall, which go up with the first side and come down with the last (`m_aOthers`). `m_bAll` is for the action that opens both, `m_sOnlyWith` offers the lids only while the roof is up, `m_aInside` closes them with it. The cloth of a corner hangs on the side wall while both walls are up. With the side shut `Andx_TrailersCornerClothsComponent` shows another one that turns with the end wall and lies behind the shut side wall on the road. No spare wheel (Andx).

**Warning boards:** on every 1.5 t trailer, off by default (Andx). `Andx_TrailersWarningBoardsComponent` shows them; no colliders, not part of the wreck. Slots `Warning`, `Canvas` and `Canvas_Flap` hold empty entities until their component gives them a model. `tool boards|canvas|camouflage <value>` uses the Game Master's setting, `place` and then `key "component attribute value"` the World Editor's.

**Tailgate:** the two warning boards stand before it. Both hang on one signal and take the same time: turning alike they never meet, whichever way it goes.

**Wheel:** `model/parts/wheel.blend`, saved once from the LKW 2t mil with `save_wheel.py`: same tyre.

## Lessons
- `model/export/` is not in git, and `build_addon.py` needs its manifest. To get it back: model and export scripts of every trailer and `canvas.py`, then `git checkout -- addon` for the FBX files. Without baking `sheets` is missing: half of `TilingU` of `UVTransform_4` in `Parts_*.emat`. Right when the build changes nothing in git.
- `turned()` closes both ends with a flat face: for a ring such as a tyre leave them off, or a disc hides the rim.
- Check a measured place in several photos, best in cameras solved together: the axle, taken from one photo, was 0.16 m too far forward on three trailers.
- A bent sheet as one thin polygon is split into wrong triangles and closes the whole opening: build it piece by piece (mudguards).
- Faces that lie alone have no inside: `many(..., look=direction)` tells which way they look, or half of them are black in the game.
- A trailer without a driver's seat crashes the engine: it has one that Andx Core locks. Without a crew animation graph the same.
- Keep the two axles with the IDs of the base prefab, new ones are added to them.
- Parts with colliders that move need `SimState Collision`, `ModelGeometry 1`, `Kinematic 1` and `MergePhysics 1`, and must stay clear of what they turn past, open and closed.
- Workbench and `build_addon.py` differ in the last line breaks of `.meta` files: reset those before a commit.
- Materials exchanged in the prefab are lost as soon as a script sets plate or signs (`SetObject`): exchange them in the same call, through `GetMore()`.
- Pillow: `font.getbbox()` counts the space before a character, cut to the ink before measuring or fitting its width.
- An export that stops says so without the word Error (`material ... has no swatch`): look for `EXPORT DONE`. Two calls of `mat()` with one name make two materials.
- `hull()` joins points closer than 5 cm: a collider of a thin sloped plate needs 6 cm, or it comes out flat and the engine drops it.
- Park every new trailer on a slope as well: with the centre of mass 0.1 m ahead of the axle it tips over backwards from 6 degrees. `feet` in the manifest gives it rollers in the air at the rear, which stand for the ground supports (`v_wheel_l03` and `r03`, on both chassis). They must stay clear of the road behind the KAT1, whose coupling sits 20 cm higher. Look at a spot before testing on it: among trees a trailer hangs on a trunk and reads like one that tipped over.
- `spawn` deletes the vehicle before it unless the fifth word is `keep`.
- A soldier on the bed walks over a closed board, on the LKW as well: a trait of the game. Whether a board has a collider shows `trace`, not walking.
