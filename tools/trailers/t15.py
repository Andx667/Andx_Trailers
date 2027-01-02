"""Single-axle trailer 1.5 t (model/trailer.py): chassis with coupling, support wheel and lamps, body with boards. `trailer()` also serves other chassis. Part of tools/build_addon.py"""
from trailers.base import *

from types import SimpleNamespace

sheets(("T15", "T15Bed", "KPA", "KPAIn", "GEN", "GENIn"), "Flecktarn")
sheets(("WTR", "WTRIn"), "Flecktarn_Water")
sheets(("T15",), "Green", "_Green")      # generator and fuel pump carry no camouflage: the same chassis with another paint
XOB = {n: model(n) for n in MAN if n.startswith(("T15_", "KPA_", "GEN_", "WTR_")) and "_Light_" not in n}
TR = MAN["t15"]; T_ = "T15_"
T_MASS = 1820 + 600      # empty with the multi-purpose body (data) and part of a load, estimate: the game does not weigh supplies
T_WATER = 3300      # tank full, estimate: 3.5 t is the most the trailer may weigh
T_GENERATOR = 1300 + 1790 + 160      # chassis and generator from their plates, eight full jerrycans
T_PUMP = 2600      # fuel pump: estimate, chassis and as much again
T_STAND = 1.6      # seconds of the support wheel, once for the leg and once for the crank


def wheel_of(T_, XOB):
    return prefab(T_ + "wheel", "VehParts", f'''GenericEntity : "{{8DB4EEC64B2C8A08}}Prefabs/Vehicles/Core/VehicleWheel_base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB[T_ + "Wheel"])}
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_WheelHitZone Wheel : "{{47C1960CC52E85C0}}Prefabs/Vehicles/Core/Configs/HitZones/Wheel_Offroad.conf" {{
     HZDefault 1
     m_pDestructionHandler SCR_DestructionBaseHandler {I("wheel_destruction")} {{
      m_bAllowHideWreck 0
     }}
    }}
   }}
  }}
 }}
}}''')


def wheel(side, i, model_):
    n = f"{side}0{i}"
    return f'''SCR_WheelSlotInfo Wheel_{n} {{
 PivotID "v_wheel_{n.lower()}"{nl + " Angles 0 180 0" if side == "L" else ""}
 MergePhysics 1
 Prefab {ref(model_)}
 DisablePhysicsInteraction 1
 RegisterDamage 1
 m_iWheelIndex {2 * (i - 1) + (side == "R")}
}}'''


def trailer_light(T_, key, conf, lamp):
    x, y, z = MAN[T_ + "Light_" + lamp]["centre"]
    return f'''SCR_LightSlot {I("trailerlight" + key)} : "{conf}" {{
 LightPositionInfo EntitySlotInfo {I("trailerlightpos" + key)} {{
  Offset {x} {z} {y}
  Angles 0 180 0
 }}
 ParentSurface "Light_{lamp}"
}}'''


def lamps_of(T_):
    """-> what the light manager needs: lights and glowing lenses"""
    T_LIGHTS = {n[len(T_ + "Light_"):]: model(n, "Lights") for n in MAN if n.startswith(T_ + "Light_")}
    T_SURFACE = {n: prefab(T_ + "ES_" + n, "Lights", f'''GameEntity : "{{A50B7F75B249F351}}{CORE}Lights/VehicleEmissiveSurface_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{54DEF48745980A1F}}" {{
   Object {ref(x)}
  }}
 }}
}}''') for n, x in T_LIGHTS.items()}
    return [q for s in "LR" for q in (trailer_light(T_, "rear" + s, TAIL, "Rear_" + s), trailer_light(T_, "brake" + s, STOP, "Brake_" + s), trailer_light(T_, "ind" + s, HAZARD[s], "Indicator_R" + s))], \
        [f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(x)}\n RegisterDamage 1\n LightType {KIND[n.split('_')[0]][0]}" + (f"\n LightSide {int(n[-1] == 'R')}" if n[0] == "I" else "") + f"\n EmissiveOnMultiplier {KIND[n.split('_')[0]][1]}\n}}" for n, x in T_SURFACE.items()]


# what moves: bone, kind, axis (0 right, 1 up, 2 forward), range, seconds. The model is as on the road, the coupling script lets support wheel and rear supports down with one signal and then winds the wheel out with a second one.
# Warning boards and gate share one signal and one time: turning alike they never meet, whichever way it goes
T_MOVES = {"T15_Support": ("v_support", "Rotation", 0, TR["fold"], T_STAND, "T15_Support"), "T15_Crank": ("v_support_crank", "Rotation", 1, 4 * 360, T_STAND, "T15_Crank"), "T15_Wind": ("v_support_wheel", "Translate", 1, -TR["lift"], T_STAND, "T15_Crank"), "T15_Legs": ("v_legs", "Translate", 1, -TR["up"], T_STAND, "T15_Support"),
           "T15_Board_L": ("v_board_l", "Rotation", 2, -130, 1.3, "T15_Board_L"), "T15_Board_R": ("v_board_r", "Rotation", 2, 130, 1.3, "T15_Board_R"),
           "T15_Gate": ("v_board_rear", "Rotation", 0, 130, 1.6, "T15_Gate"), "T15_Warning": ("v_warning", "Rotation", 0, 125, 1.6, "T15_Gate"),
           **{f"KPA_Flap_{n.upper()}": (f"v_kpa_{n}", "Rotation", axis, angle, 1.6, f"KPA_Flap_{n.upper()}") for n, axis, angle in (("l", 2, 76), ("r", 2, -76), ("f", 0, 76), ("a", 0, -76))},
           **{f"GEN_{n}": (bone, "Rotation", axis, angle, seconds, f"GEN_{n}") for n, bone, axis, angle, seconds in (("Flap_L", "v_gen_l", 2, 78, 1.6), ("Flap_R", "v_gen_r", 2, -78, 1.6), ("Door_L", "v_gen_dl", 1, 105, 1.2), ("Door_R", "v_gen_dr", 1, -105, 1.2))},
           **{f"WTR_{n}": (bone, "Rotation", axis, angle, seconds, f"WTR_{n}") for n, bone, axis, angle, seconds in (("Door_L", "v_wtr_dl", 1, 105, 1.6), ("Door_R", "v_wtr_dr", 1, -105, 1.6), ("Lid", "v_wtr_lid", 2, -95, 1.6))}}


def chassis(T_, XOB, moves, plate, wheel_mass=130):
    """everything trailer() has to know about a chassis: names in the manifest begin with T_, moves as T_MOVES, plate: place where its number plate is taped over"""
    lights, surfaces = lamps_of(T_)
    return SimpleNamespace(name=T_, data=MAN[T_[:-1].lower()], model=XOB[T_ + "Chassis"], wreck=XOB[T_ + "Wreck"], com=MAN[T_ + "Chassis"]["points"]["COM_Trailer"], wheel=wheel_of(T_, XOB), wheel_mass=wheel_mass, lights=lights, surfaces=surfaces, plate=plate,
                           procs=[proc(s + "01", ROLL, [f"v_wheel_{s}01"]) for s in "lr"] + [proc(n, ref(animation(n, *v[:5], XOB[T_ + "Chassis"], v[5])), [v[0]]) for n, v in moves.items()])


CHASSIS = chassis(T_, XOB, T_MOVES, f"-0.88 0.93 {TR['rear']}")


def trailer_axle(i, radius, mass, spring, damper, travel, brake, parent="Diff_Centre"):
    """the second one is the pair of rollers at the support wheel, the third stands for ground supports at the rear"""
    n = i + 1
    return f'''Axle "{{{("4D8B26DF957A8E1C", "4D8B26DF8CF2F3D8", guid("traileraxle2"))[i]}}}" {{
 TorqueShare 0
 HasHandbrake {int(not i)}
 Differential Differential Diff_0{n} {{
  Parent "{parent}"
  Type LSD
  Ratio 1
  Strength 0
  Output0 "Wheel_L0{n}"
  Output1 "Wheel_R0{n}"
 }}
 Steering Steering {I(f"trailersteering{i}")} : "{("{2D65BD5AB26950B0}", "{68D2AC912EAFE640}", "{2D65BD5AB26950B0}")[i]}{CORE}Configs/Steering/{("Steering_NonSteeringAxle", "Steering_Hydraulic_Truck", "Steering_NonSteeringAxle")[i]}.conf" {{
 }}
 Suspension Suspension {I(f"trailersusp{i}")} {{
  MaxSteeringAngle 0
  SpringRate {spring}
  CompressionDamper {damper[0]}
  RelaxationDamper {damper[1]}
  MaxTravelUp {travel[0]}
  MaxTravelDown {travel[1]}
 }}
 Wheel Wheel {I(f"trailerwhl{i}")} {{
  Parent "Diff_0{n}"
  Radius {radius}
  Mass {mass}
  BrakeTorque {brake}
 }}
 Tyre Tyre {I(f"trailertyre{i}")} : "{{753E4702500A4043}}{CORE}Configs/VehicleSimulationTire_Truck_Offroad.conf" {{
 }}
 Swaybar Swaybar {I(f"trailersway{i}")} {{
  Stiffness {(8000, 0, 0)[i]}
 }}
 WheelPositions {{
  WheelPosition Wheel_L0{n} {{
   PivotID "v_wheel_l0{n}"
  }}
  WheelPosition Wheel_R0{n} {{
   PivotID "v_wheel_r0{n}"
  }}
 }}
}}'''


def body(name):
    """what stands on the chassis, with its burnt model"""
    return prefab(name[:4] + name[4:].lower(), "VehParts", f'''GenericEntity : "{{278E487E19D82680}}{CORE}Vehicle_Cargo_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB[name])}
  }}
  SCR_BaseCompartmentManagerComponent "{{2CD4A765A7D52986}}" {{
   Enabled 0
  }}
  SCR_UniversalInventoryStorageComponent "{{5E58C207959A9200}}" {{
   Enabled 0
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Cargo {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB[name + "_Wreck"])}
      m_bAllowHideWreck 0
      m_bDeleteAfterParentDestroyed 0
     }}
    }}
   }}
  }}
  Andx_TrailersPartComponent {I("part")} {{
   m_sWreckModel {ref(XOB[name + "_Wreck"])}
  }}
 }}
}}''')


def leaf(n):
    """moving part with colliders of its own, burnt it is part of the wreck"""
    return prefab(n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB[n])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
  RigidBody {I(n + "body")} {{
   SimState Collision
   ModelGeometry 1
   Kinematic 1
  }}
  Andx_TrailersPartComponent {I(n + "part")} {{
  }}
 }}
}}''')


T_PARTS = {**{n: leaf(T_ + n) for n in ("Board_L", "Board_R", "Gate")}, **{f"KPA_Flap_{n}": leaf(f"KPA_Flap_{n}") for n in "LRFA"}, **{f"GEN_{n}": leaf(f"GEN_{n}") for n in ("Flap_L", "Flap_R", "Door_L", "Door_R")}, **{f"WTR_{n}": leaf(f"WTR_{n}") for n in ("Door_L", "Door_R", "Lid")}}
T_SHOWN = {n: prefab(T_ + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(T_ + n + "mesh")} {{
  }}
  Hierarchy {I(T_ + n + "hierarchy")} {{
  }}
  Andx_TrailersPartComponent {I(T_ + n + "part")} {{
  }}
 }}
}}''') for n in ("Warning", "Canvas", "Canvas_Flap", "Inside")}      # empty until a component of the trailer gives them a model


def shown(name, bone):
    return f'''EntitySlotInfo {name} {{
 PivotID "{bone}"
 Prefab {ref(T_SHOWN[name])}
}}'''


def main_slot(main):
    return f"""RegisteringComponentSlotInfo Body {{
 PivotID "v_root"
 MergePhysics 1
 Prefab {ref(main)}
 RegisterDamage 1
}}"""


BOARDS = f'''  Andx_TrailersWarningBoardsComponent {I("warningboards")} {{
   m_sModel {ref(XOB["T15_Warning"])}
  }}
'''


def trailer(name, title, main, parts, slots=(), contexts=(), acts=(), more="", mass=T_MASS, com=None, cost=60, symbol=5, labels="TRAIT_SUPPLYSTORAGE_LARGE", tail="", number="450744", green=False, on=CHASSIS):
    """main: prefab of the body, None if it belongs to the chassis; parts: moving parts from T_PARTS (or their prefabs) and their bones; on: the chassis"""
    TR = on.data; eye, support = TR["eye"], TR["support"]; ahead = on.com[1] - TR["axle"]
    nose = mass * 9.81 * ahead / (support[1] - TR["axle"]); side = (mass * 9.81 - nose) / 2      # load of the support wheel and of each wheel, N
    feet = TR.get("feet")      # rollers in the air at the rear, for ground supports: a trailer standing alone on a slope sinks onto them instead of tipping over backwards. The heavier it is, the stiffer their spring
    split = nl + indent('''Differential Diff_Rear {
 Parent "Diff_Centre"
 Type LSD
 Ratio 1
 Strength 0
 Output0 "Diff_02"
 Output1 "Diff_03"
}''', 5) if feet else ""
    front, drop = (60, round(nose / 2 / 60000, 4)) if feet else (round(nose / 2 / 0.05 / 1000), 0.05)      # spring of the support wheel, kN/m, and how far it sinks on level ground
    rear = nl + indent(trailer_axle(2, TR["skid"], 10, round(mass / 40), (1500, 2000), (0.12, 0.05), 0, "Diff_Rear"), 5) if feet else ""
    hold = [f'''EntitySlotInfo {n} {{
 PivotID "{b}"
 MergePhysics 1
 Prefab {ref(T_PARTS[n])}
}}''' for n, b in parts.items()]
    if on is CHASSIS:
        hold.append(shown("Warning", "v_warning"))
    return prefab(name, "", f'''Vehicle : "{{E03D5609EEA6E03D}}{CORE}Wheeled_Truck_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{51DAA09FEFBFC0E7}}" {{
   Object {ref(on.model)}
  }}
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {mass}
  }}
  BaseLightManagerComponent "{{51E210F17D2534F7}}" {{
   LightSlots {{
{indent(nl.join(on.lights), 4)}
   }}
   EmissiveSurfaceSlots {{
{indent(nl.join(on.surfaces), 4)}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"
    Icon "{{9EBE212C91B36BBE}}UI/Textures/Editor/EditableEntities/Vehicles/EditableEntity_Vehicle_Truck.edds"
    m_Image {ref(f"{PREVIEWS}/{name}.edds")}
    m_sFaction "{FACTION}"
    m_aAuthoredLabels + {{
     VEHICLE_TRUCK CONTENT_MODDED {labels}
    }}
    m_aAutoLabels {{
     FACTION_BWAR SIZE_S
    }}
    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value {cost}
     }}
    }}
   }}
  }}
  SCR_VehicleFactionAffiliationComponent "{{5882CBD9AC741CEC}}" {{
   "faction affiliation" "{FACTION}"
  }}
  SCR_WheeledDamageManagerComponent "{{141326E9FD94FE40}}" {{
   "Additional hit zones" {{
    SCR_FlammableHitZone Hull {{
     MaxHealth 1500
     m_pDestructionHandler SCR_DestructionBaseHandler {I("trailerdestruction")} {{
      m_sWreckModel {ref(on.wreck)}
      m_iWreckDelay 1
     }}
    }}
   }}
  }}
  VehicleWheeledSimulation "{{731B26FCA2F19855}}" {{
   Simulation Wheeled "{{4D8B26DEA5F25978}}" {{
    Differentials {{
     Differential Diff_Centre {{
      Parent "Gearbox"
      Type LSD
      Ratio 1
      Strength 0
      Output0 "Diff_01"
      Output1 "{"Diff_Rear" if feet else "Diff_02"}"
     }}{split}
    }}
    Gearbox Gearbox Gearbox {{
     Output "Diff_Centre"
    }}
    Axles {{
{indent(trailer_axle(0, TR["radius"], on.wheel_mass, round((side / 9.81 - on.wheel_mass) * 9.81 / 0.12 / 1000), (4300, 6300), (0.18, 0.12), 8000), 5)}
{indent(trailer_axle(1, TR["skid"], 10, front, (1500, 2000) if feet else (1000, 1300), (0.12, drop), 0, "Diff_Rear" if feet else "Diff_Centre"), 5)}{rear}
    }}
    TyreModel Pacejka2002 {I("trailerpacejka")} : "{{3A2522678B881097}}{CORE}Configs/Pacejka/Pacejka2002_Truck_80s.conf" {{
     NominalLoad {side:.0f}
     NominalRadius {TR["radius"]}
    }}
   }}
  }}
  BaseVehicleNodeComponent "{{20FB66C5B2237133}}" {{
   components {{
    SCR_CarControllerComponent "{{20FB66C5BC92275B}}" {{
    }}
   }}
  }}
  CarProcAnimComponent "{{A201E6A6F82F2CDA}}" {{
   Parameters {{
{indent(nl.join(on.procs), 4)}
   }}
  }}
  VehicleAnimationComponent "{{50B803EAA459B0AF}}" {{
   AnimInjection AnimationAttachmentInfo "{{50B803EA8AD25BC8}}" {{
    AnimGraph "{{509522ED511E9EFE}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL.agr"
    AnimInstance "{{D8F84469B3F2854B}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL_player.asi"
   }}
  }}
  Andx_TrailersMarkingsComponent {I("markings")} {{
{f"   m_sChassisPaint {ref(MATERIAL['Paint_T15_Green'])}{nl}" if green else ""}   m_sPlateNumber "{number}"
   m_sTape {ref(TAPED)}
   m_sLeft "2"
   m_eSymbol {symbol}
  }}
{BOARDS if on is CHASSIS else ""}  Andx_CoreSignalsComponent {I("signalvalues")} {{
  }}
  Andx_CoreTrailerComponent {I("trailer")} {{
   m_vEye {eye[0]:g} {eye[2]:g} {eye[1]:g}
   m_sSupportSignal "Trailers_{on.name}Support"
   m_sCrankSignal "Trailers_{on.name}Crank"
   m_fCrankTime {T_STAND}
  }}
{more}  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{indent(nl.join([*(wheel(s, 1, on.wheel) for s in "LR"), *([main_slot(main)] if main else []), *hold, *slots]), 4)}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join([context("drawbar", "eye", "0 0.1 -0.6", 0.9), context("plate_rear", "v_root", on.plate, 0.35, "0 180 0"), *contexts]), 4)}
   }}
   additionalActions {{
    Andx_CoreCoupleAction {I("actcouple")} {{
     ParentContextList {{
      "drawbar"
     }}
     Duration 2
    }}
{indent(nl.join([*TAPE, *acts]), 4)}
   }}
   AllowCrossHierarchy 1
  }}
 }}{tail}
}}''')


# ---------------------------------------------------------------- the multi-purpose body, open. Boards on three sides, 400 supplies in two stacks. The canvas is an option of the players, not a vehicle of its own (Andx)


def board(key, signals, contexts, on, off, gate=False):
    """a flap to which the canvas is tied"""
    return flap(key, signals, contexts, on, off).replace("Andx_TrailersSignalAction", "Andx_TrailersBoardAction", 1)[:-1] + (" m_bGate 1" + nl if gate else "") + "}"


T_BOARDS = {"Board_L": "v_board_l", "Board_R": "v_board_r", "Gate": "v_board_rear"}
T_REAR = context("door_rear", "v_root", f"0 1.45 {TR['rear']}", 0.75, "0 180 0")
T_FLAPS = [board("trailergate", ("T15_Gate",), ["door_rear"], "Open tailgate", "Close tailgate", True), *(board("trailerboard" + s, ("T15_Board_" + s,), ["board_" + s.lower()], "Open side board", "Close side board") for s in "LR")]
T_SIDES = [context(f"board_{s}", f"v_board_{s}", "0 0.25 0", 0.8, f"0 {a} 0") for s, a in (("l", -90), ("r", 90))]
T_TRUNK = f'''  SCR_UniversalInventoryStorageComponent "{{5916C58171230A92}}" {{
   Attributes SCR_ItemAttributeCollection "{{5916C58172622508}}" {{
    ItemDisplayName SCR_InventoryUIInfo "{{5916C5816FDAFC22}}" {{
     Name "#AR-Inventory_Trunk"
    }}
   }}
   UseCapacityCoefficient 0
   MaxCumulativeVolume 400000
   m_fMaxWeight 1680
  }}
'''
CLOTH_PLACES = [context("canvas", "v_root", f"0.75 2.2 {TR['rear']}", 0.45, "0 180 0"), context("flap", "v_root", f"-0.35 2.2 {TR['rear']}", 0.45, "0 180 0")]
CLOTH_ACTS = [f'''Andx_TrailersCanvas{cls}Action {I("canvas" + ctx)} {{
 ParentContextList {{
  "{ctx}"
 }}
 Duration {t}
}}''' for cls, ctx, t in (("Fit", "canvas", 10), ("Flap", "flap", 2))]


CANVAS = f'''  Andx_TrailersCanvasComponent {I("canvas")} {{
   m_sCamouflage {ref(CLOTHS["Canvas_Camo"])}
   m_sRoof {ref(XOB["T15_Canvas"])}
   m_sFlapDown {ref(XOB["T15_Canvas_Flap"])}
   m_sFlapUp {ref(XOB["T15_Canvas_Flap_Up"])}
  }}
'''


FLATBED = trailer("Trailer_1_5t_Flatbed", "Trailer 1.5 t", body("T15_Body_Flatbed"), T_BOARDS, [shown("Canvas", "v_root"), shown("Canvas_Flap", "v_root"), *(f'''EntitySlotInfo SupplyStorage_{i + 1:02} {{
 PivotID "v_root"
 Offset {(-0.52, 0.52)[i]} {TR["floor"]} -0.165
 Angles 0 {(1.2, 179.1)[i]} 0
 MergePhysics 1
 Prefab {ref(stack(200))}
}}''' for i in range(2))], [T_REAR, *T_SIDES, *CLOTH_PLACES], [*T_FLAPS, *CLOTH_ACTS, STORAGE, *supply_actions("door_rear")], CANVAS + T_TRUNK + STORE, tail=nl + " m_eVehicleType SUPPLY_TRUCK")


# ---------------------------------------------------------------- fuel pump KPA 800 on the same chassis: only the flaps work so far, nothing is pumped
KPA_FLAPS = {"L": ("left", "-0.03 -0.7 0", -90), "R": ("right", "0.03 -0.7 0", 90), "F": ("front", "0 -0.7 0.03", 0), "A": ("rear", "0 -0.7 -0.03", 180)}
PUMP = trailer("Trailer_1_5t_FuelPump", "Trailer 1.5 t, fuel pump", body("KPA_Body"), {f"KPA_Flap_{n}": f"v_kpa_{n.lower()}" for n in KPA_FLAPS}, [shown("Inside", "v_root")],
               [context(f"kpa_{n.lower()}", f"v_kpa_{n.lower()}", at, 0.8, f"0 {a} 0") for n, (_, at, a) in KPA_FLAPS.items()],
               [flap("kpa" + n, (f"KPA_Flap_{n}", *(["T15_Gate"] if n == "A" else [])), [f"kpa_{n.lower()}"], f"Open {t} flap", f"Close {t} flap") for n, (t, *_) in KPA_FLAPS.items()], f'''  Andx_TrailersFlapsComponent {I("flaps")} {{
   m_aFlaps {{
    {" ".join(f'"Trailers_KPA_Flap_{n}"' for n in KPA_FLAPS)} "Trailers_T15_Gate"
   }}
   m_sInside {ref(XOB["KPA_Inside"])}
  }}
''', mass=T_PUMP, cost=100, labels="", number="589878", green=True)


# ---------------------------------------------------------------- generator 30 kW on the same chassis: runs on the tank every vehicle of the game has. Power for other devices is up to other mods (Andx_TrailersGeneratorComponent)
GEN_TANK = 80      # litres, estimate: eight hours at 9.8 l/h
GEN_LEAVES = {"Flap_L": ("gen_l", "left flap", "-0.03 -0.6 0", -90), "Flap_R": ("gen_r", "right flap", "0.03 -0.6 0", 90), "Door_L": ("gen_dl", "left door", "0.42 -0.2 -0.03", 180), "Door_R": ("gen_dr", "right door", "-0.42 -0.2 -0.03", 180)}
GEN_ACTIONS = [f'''Andx_TrailersGeneratorAction {I("genstart")} {{
 ParentContextList {{
  "gen_start"
 }}
 Duration 1
 "Sort Priority" 10
 m_sOnlyWith "Trailers_GEN_Door_R"
}}''', f'''Andx_TrailersRefuelAction {I("genfuel")} : "{{7891F1B10FA40962}}Configs/Actions/SupportStationActions/Refuel/BaseRefuel.conf" {{
 ParentContextList {{
  "gen_fuel"
 }}
 m_sOnlyWith "Trailers_GEN_Flap_R"
}}''']      # starter switch behind the right door, filler neck behind the right flap
GENERATOR = trailer("Trailer_1_5t_Generator", "Trailer 1.5 t, generator 30 kW", body("GEN_Body"), {f"GEN_{n}": "v_" + v[0] for n, v in GEN_LEAVES.items()}, [shown("Inside", "v_root")],
                    [context(bone, "v_" + bone, at, 0.8 if "Flap" in n else 0.5, f"0 {a} 0") for n, (bone, _, at, a) in GEN_LEAVES.items()] + [context("gen_start", "v_root", "0.45 2.05 -1.35", 0.5, "0 180 0"), context("gen_fuel", "v_root", "0.46 1.9 -0.52", 0.5, "0 90 0")],
                    [flap(bone, ("GEN_" + n,), [bone], f"Open {text}", f"Close {text}") for n, (bone, text, *_) in GEN_LEAVES.items()] + GEN_ACTIONS, f'''  Andx_TrailersFlapsComponent {I("flaps")} {{
   m_aFlaps {{
    {" ".join(f'"Trailers_GEN_{n}"' for n in GEN_LEAVES)}
   }}
   m_sInside {ref(XOB["GEN_Inside"])}
  }}
  Andx_TrailersGeneratorComponent {I("generator")} {{
   m_fFuelUse 9.8
  }}
  SCR_FuelManagerComponent "{{5622A70CD78A9E2C}}" {{
   FuelNodes {{
    SCR_FuelNode "{{5622A70CD4036C5A}}" {{
     MaxFuel {GEN_TANK}
     m_fInitialFuelTankState {GEN_TANK}
    }}
   }}
  }}
  SCR_VehicleSoundComponent "{{55C2E66AD4EF2CA6}}" {{
   Filenames + {{
    "{{DBA2A3A15E987A9E}}Sounds/Props/Military/Generators/Props_GeneratorMilitary.acp"
   }}
  }}
''', mass=T_GENERATOR, cost=120, labels="", number="516446", green=True)


# ---------------------------------------------------------------- water 1200 l on the same chassis: only doors and dome lid work so far. The warning boards fold away with either door
WTR_LEAVES = {"Door_L": ("wtr_dl", "left door", "0.5 -0.05 -0.04", 180), "Door_R": ("wtr_dr", "right door", "-0.5 -0.05 -0.04", 180), "Lid": ("wtr_lid", "dome lid", "0.3 0.05 0", None)}
WATER = trailer("Trailer_1_5t_Water", "Trailer 1.5 t, water 1200 l", body("WTR_Body"), {f"WTR_{n}": "v_" + v[0] for n, v in WTR_LEAVES.items()}, [shown("Inside", "v_root")],
                [context(bone, "v_" + bone, at, 0.5 if a else 0.9, f"0 {a} 0" if a else None) for bone, _, at, a in WTR_LEAVES.values()],
                [flap(bone, ("WTR_" + n, *(["T15_Gate"] if a else [])), [bone], f"Open {text}", f"Close {text}", [f"WTR_{o}" for o in ("Door_L", "Door_R") if a and o != n]) for n, (bone, text, _, a) in WTR_LEAVES.items()], f'''  Andx_TrailersFlapsComponent {I("flaps")} {{
   m_aFlaps {{
    {" ".join(f'"Trailers_WTR_{n}"' for n in WTR_LEAVES)} "Trailers_T15_Gate"
   }}
   m_sInside {ref(XOB["WTR_Inside"])}
  }}
''', mass=T_WATER, cost=80, labels="", number="807770")
T15 = [FLATBED, PUMP, GENERATOR, WATER]
