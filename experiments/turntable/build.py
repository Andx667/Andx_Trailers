"""Writes the test addon around the model: project, prefab, animations, import settings. Never published.

python experiments/turntable/build.py      after model.py, needs its manifest.json. The values one may want to change are the capitals below."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE.parent.parent / "tools"))
import enf
from enf import I, context, indent, nl, proc

MASS, LOAD = 5500, 5500 * 9.81 / 4      # kg, N per wheel
TURN, STOP = 60, 50      # degrees: turntable below the trailer, drawbar at the truck
SPRING, SQUEEZE, STRETCH = 100, 5300, 7700      # those of the 1.5 t trailer for the weight on each wheel
STAND = -19      # degrees the free drawbar hangs down: eye just off the ground
CORE_MOD, TRAILERS, KAT1, UNIMOG = "FF96AC6B3F21D326", "12FC47C098967964", "A006DFB3BF480ADF", "79EE646829B0E1A5"

# the generator of the real addon, with a folder, names and IDs of its own. Files of the real addon keep their IDs
theirs, ours = enf.guid, lambda key: enf.hashlib.sha256(("Andx_TurntableTest:" + key).encode()).hexdigest()[:16].upper()
real_a, real_p = enf.A, enf.P
enf.guid = lambda key: theirs(key) if key in REAL else ours(key)
enf.ROOT, enf.A, enf.P, enf.MAN = HERE / "addon", "Assets/TurntableTest", "Prefabs/TurntableTest", json.loads((HERE / "manifest.json").read_text())
PAINT, WHEEL = f"{real_a}/Data/Parts_T15.emat", f"{real_p}/VehParts/T15_wheel.et"; REAL = {PAINT, WHEEL}
enf.MATERIAL["Parts_T15"] = PAINT
S = enf.MAN["size"]

enf.write("addon.gproj", f'''GameProject {{
 ID "Andx_TurntableTest"
 GUID "{ours("gproj")}"
 TITLE "Andx Turntable Test"
 Dependencies {{
  "58D0FB3206B6F859" "59673B087BFF710C" "{CORE_MOD}" "{TRAILERS}" "{KAT1}" "{UNIMOG}"
 }}
 Configurations {{
  GameProjectConfig PC {{
  }}
  GameProjectConfig HEADLESS {{
  }}
 }}
}}''')
XOB = enf.model("TT_Chassis")
# the signals are degrees: factor 1 and no smoothing, they change in every frame
MOVES = {"TT_Turn": ("v_turntable", 1), "TT_Tilt": ("v_drawbar", 0)}
PROCS = [proc(s + n, '"{21E337B6F88155D7}anims/proc/wheel.pap"', [f"v_wheel_{s}0{n}"]) for n in "12" for s in "lr"]
PROCS += [proc(n, enf.ref(enf.animation(n, bone, "Rotation", axis, 1, 0, XOB)), [bone]) for n, (bone, axis) in MOVES.items()]


def axle(n, base, steering, angle, more=""):
    return f'''Axle "{{{base}}}" {{
 TorqueShare 0
 HasHandbrake 1
 Differential Differential Diff_0{n} {{
  Parent "Diff_Centre"
  Type LSD
  Ratio 1
  Strength 0
  Output0 "Wheel_L0{n}"
  Output1 "Wheel_R0{n}"
 }}
 Steering Steering {I(f"steering{n}")} : {steering} {{
 }}
 Suspension Suspension {I(f"suspension{n}")} {{
  MaxSteeringAngle {angle}
  SpringRate {SPRING}
  CompressionDamper {SQUEEZE}
  RelaxationDamper {STRETCH}
  MaxTravelUp 0.15
  MaxTravelDown 0.12
 }}
 Wheel Wheel {I(f"wheel{n}")} {{
  Parent "Diff_0{n}"
  Radius {S["radius"]}
  Mass 130
  BrakeTorque 8000
 }}
 Tyre Tyre {I(f"tyre{n}")} : "{{753E4702500A4043}}Prefabs/Vehicles/Core/Configs/VehicleSimulationTire_Truck_Offroad.conf" {{
 }}
 Swaybar Swaybar {I(f"swaybar{n}")} {{
  Stiffness 8000
 }}
 WheelPositions {{
  WheelPosition Wheel_L0{n} {{
   PivotID "v_wheel_l0{n}"
  }}
  WheelPosition Wheel_R0{n} {{
   PivotID "v_wheel_r0{n}"
  }}
 }}{more}
}}'''


KINGPIN = f'''
 KingpinAxes {{
  AxisPosition {I("kingpin")} {{
   PivotID "v_turntable"
  }}
 }}'''
STEERED = '"{68D2AC912EAFE640}Prefabs/Vehicles/Core/Configs/Steering/Steering_Hydraulic_Truck.conf"'
RIGID = '"{2D65BD5AB26950B0}Prefabs/Vehicles/Core/Configs/Steering/Steering_NonSteeringAxle.conf"'
AXLES = nl.join([axle(1, "4D8B26DF957A8E1C", STEERED, TURN, KINGPIN), axle(2, "4D8B26DF8CF2F3D8", RIGID, 0)])
SLOTS = nl.join(f'''SCR_WheelSlotInfo Wheel_{s}0{n} {{
 PivotID "v_wheel_{s.lower()}0{n}"{nl + " Angles 0 180 0" if s == "L" else ""}
 MergePhysics 1
 Prefab {enf.ref(WHEEL)}
 DisablePhysicsInteraction 1
 RegisterDamage 1
 m_iWheelIndex {2 * (n - 1) + (s == "R")}
}}''' for n in (1, 2) for s in "LR")
ACTIONS = nl.join(f'''{cls} {I(cls)} {{
 ParentContextList {{
  "drawbar"
 }}
 Duration {secs}
 "Sort Priority" {order}
}}''' for cls, secs, order in (("Andx_CoreCoupleAction", 2, 10), ("Andx_CoreTurntableLockAction", 2, 20)))
PREFAB = enf.prefab("Turntable_Test", "", f'''Vehicle : "{{E03D5609EEA6E03D}}Prefabs/Vehicles/Core/Wheeled_Truck_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{51DAA09FEFBFC0E7}}" {{
   Object {enf.ref(XOB)}
  }}
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {MASS}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "Turntable test"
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
      Output1 "Diff_02"
     }}
    }}
    Gearbox Gearbox Gearbox {{
     Output "Diff_Centre"
    }}
    Axles {{
{indent(AXLES, 5)}
    }}
    TyreModel Pacejka2002 "{{540384DC06DCAAEC}}" : "{{3A2522678B881097}}Prefabs/Vehicles/Core/Configs/Pacejka/Pacejka2002_Truck_80s.conf" {{
     NominalLoad {LOAD:.0f}
     NominalRadius {S["radius"]}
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
{indent(nl.join(PROCS), 4)}
   }}
  }}
  VehicleAnimationComponent "{{50B803EAA459B0AF}}" {{
   AnimInjection AnimationAttachmentInfo "{{50B803EA8AD25BC8}}" {{
    AnimGraph "{{509522ED511E9EFE}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL.agr"
    AnimInstance "{{D8F84469B3F2854B}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL_player.asi"
   }}
  }}
  Andx_CoreSignalsComponent {I("signals")} {{
  }}
  Andx_CoreTurntableTrailerComponent {I("trailer")} {{
   m_fMaxAngle {STOP}
   m_iSupportWheel 4
   m_vTurntable 0 {S["height"]} {S["front"]}
   m_fDrawbar {S["drawbar"]}
   m_fHinge {S["hinge"]}
   m_fWheelbase {S["wheelbase"]}
   m_fMaxTurn {TURN}
   m_fRestTilt {STAND}
   m_sTurnSignal "Trailers_TT_Turn"
   m_sTiltSignal "Trailers_TT_Tilt"
  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{indent(SLOTS, 4)}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(context("drawbar", "eye", "0 0.1 -0.6", 0.9), 4)}
   }}
   additionalActions {{
{indent(ACTIONS, 4)}
   }}
  }}
 }}
}}''')
print("prefab:", enf.ref(PREFAB))
