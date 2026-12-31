"""Writes the text files of the addon: IDs, meta files, materials, models, animations, seats and doors. Taken over from the KAT1's generator."""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ROOT = REPO / "addon"
MAN = {}
for _m in sorted((REPO / "model" / "export").glob("manifest*.json")):
    MAN.update(json.loads(_m.read_text()))
A = "Assets/Vehicles/Wheeled/Trailers"
P = "Prefabs/Vehicles/Wheeled/Trailers"
PLATFORMS = ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")
CORE = "Prefabs/Vehicles/Core/"
MATERIAL = {}      # material of the model: path of its .emat
written = set()
nl = "\n"

def guid(key):
    """Stable 16-digit ID."""
    return hashlib.sha256(("Andx_Trailers:" + key).encode()).hexdigest()[:16].upper()


def ref(path):
    return f'"{{{guid(path)}}}{path}"'


def write(path, text):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    text = text.rstrip() + "\n"
    if not target.is_file() or target.read_text(encoding="utf-8").rstrip() != text.rstrip():
        target.write_text(text, encoding="utf-8", newline="\n")
        print("wrote", path)
    written.add(path)


def meta(path, cls, body="", per_platform=None, original=None):
    """Meta file that registers a resource. body = settings on PC, inherited by the other platforms. original = ID of the file of the game that ours changes."""
    name = f'"{{{original}}}{path}"' if original else ref(path)
    out = ["MetaFileClass {", f" Name {name}", " Configurations {", f"  {cls} PC{(per_platform or {}).get('PC', '')} {{", body, "  }"]
    for p in PLATFORMS:
        extra = (per_platform or {}).get(p, "")
        out += [f"  {cls} {p}{extra or ' : PC'} {{", body if extra else "", "  }"]
    write(path + ".meta", "\n".join(x for x in out + [" }", "}"] if x))


def indent(text, n):
    return "\n".join(" " * n + line if line else line for line in text.strip("\n").split("\n"))


def I(key):
    return f'"{{{guid(key)}}}"'


GAMEMAT = {"glass_4mm": "Glass/glass_4mm", "metal_1mm": "Metal/metal_1mm", "vehicle_battery": "VehicleParts/vehicle_battery", "differential": "VehicleParts/differential", "driveshaft": "VehicleParts/drive_shaft",
           "engine": "VehicleParts/engine", "fuel_tank": "VehicleParts/fuel_tank", "rubber_tire": "rubber_tire", "rubber_tire_4mm_min": "RubberTire/rubber_tire_4mm_min"}
COMMON = {"PC": "0877E7C4BB2B2C9A", "XBOX_ONE": "9D5B6207F7628CE2", "XBOX_SERIES": "DD9F02115C764647", "PS4": "53EC476BC921D99A", "HEADLESS": "3A5B3356978039E8"}
PILOT_IDS = ("5086DB209BDE8253", "509D56667AFC4BD5", "5D0B1D4516F8F592", "509D56667885A8DC", "5D528254D8CE5491", "61089D5E93B44D65")
CARGO_IDS = ("5086CC2FCCAA457D", "509D56665A8C6923", "5D0B1D46E1FC958A", "509D56665850650D", "5D528255CC646B68", "61089D5E00C44348")


def emat(name, cls="MatPBRBasic", folder="Data", **props):
    path = f"{A}/{folder}/{name}.emat"
    write(path, f"{cls} {{\n" + "".join(f" {k} {v}\n" for k, v in props.items()) + "}")
    meta(path, "EMATResourceClass")
    return path


def gamemat(name):
    base, g = name.rsplit("_", 1)
    return f'"{{{g}}}Common/Materials/Game/{GAMEMAT[base]}.gamemat"'


def model(name, folder=""):
    """Import settings of one FBX: materials, colliders, skinning."""
    m = MAN[name]
    path = "/".join(x for x in (A, folder, name + ".xob") if x)
    if not (ROOT / path).with_suffix(".fbx").is_file():
        sys.exit(f"Missing {path[:-4]}.fbx: run the export first")
    if not m["materials"]:
        sys.exit(f"{name} has no materials in the manifest: check the export")
    t = [f'SourceFile "{name}.fbx"', "MergeMeshes 0"] + (["ExportSkinning 1"] if m["bones"] else ["ExportSceneHierarchy 1"]) + ["MaterialAssigns {"]
    for mat in m["materials"]:
        target = MATERIAL[mat]
        t += [f' MaterialAssignClass "{{{guid(path + mat)}}}" {{', f'  SourceMaterial "{mat}"', f"  AssignedMaterial {ref(target)}", " }"]
    t += ["}"]
    if m["colliders"]:
        t += ["GeometryParams {"]
        for c, v in m["colliders"].items():
            t += [f" GeometryParam {c} {{", f'  LayerPreset "{v["usage"]}"', "  SurfaceProperties {"] + [f"   {gamemat(s)}" for s in v["materials"]] + ["  }", "  Mass 0", "  Margin 0", " }"]
        t += ["}"]
    body = "\n".join("   " + x for x in t)
    out = ["MetaFileClass {", f" Name {ref(path)}", " Configurations {"]
    for p, g in COMMON.items():
        out += [f"  FBXResourceClass {p}{'' if p == 'PC' else ' : PC'} {{"] + ([body] if p == "PC" else [])
        out += [f'   Common TXOCommonClass "{{{guid(path + p)}}}" : "{{{g}}}Configs/System/ResourceTypes/{p}/MeshObjectCommon.conf" {{', "   }", "  }"]
    write(path + ".meta", "\n".join(out + ["  FBXResourceClass PS5 : PC {", "  }", " }", "}"]))
    return path


def prefab(name, folder, text):
    path = "/".join(x for x in (P, folder, name + ".et") if x)
    write(path, text.replace("@ID@", guid(path)))
    meta(path, "EntityTemplateResourceClass")
    return path


def animation(name, bone, kind, axis, rng, secs, xob, signal=None, game=None):
    """signal: one of our own, Trailers_...; game: a signal the game sets itself"""
    siga, pap = f"{A}/Anims/Trailers_{name}.siga", f"{A}/Anims/Trailers_{name}.pap"
    signal = game or f"Trailers_{signal or name}"
    link = lambda i, port=0: f"ConnectionClass connection {{\n id {i}\n port {port}\n}}"
    # The smoother starts again with every change of its input: a part whose signal changes in every frame would stand still and jump at the end.
    # Such parts get secs = 0, the plain chain of the game's own steering wheel
    smoother = f'''  IOPItemOpSmootherClass {{
   id 4
   name "Smoother 4"
   tl 119 -111
   children {{
    2
   }}
   inputs {{
{indent(link(3), 4)}
   }}
   "Fade In Time" {int(secs * 1000)}
   "Fade Out Time" {int(secs * 1000)}
   "Fade In Type" "S-curve"
   "Fade Out Type" "S-curve"
  }}
''' if secs else ""
    compiled = f''' compiled IOPCompiledClass {{
  visited {{
   133 5 11 135 6
  }}
  ins {{
   IOPCompiledIn {{
    data {{
     1 3
    }}
   }}
   IOPCompiledIn {{
    data {{
     1 3
    }}
   }}
  }}
  ops {{
   IOPCompiledOp {{
    data {{
     1 65539 4 65536 0 0 0
    }}
   }}
   IOPCompiledOp {{
    data {{
     1 2 2 1 0
    }}
   }}
  }}
  outs {{
   IOPCompiledOut {{
    data {{
     0
    }}
   }}
  }}
  processed 5
  version 2
  ops_reeval_list {{
   1
  }}
 }}
''' if secs else f''' compiled IOPCompiledClass {{
  visited {{
   133 5 11 6
  }}
  ins {{
   IOPCompiledIn {{
    data {{
     1 3
    }}
   }}
   IOPCompiledIn {{
    data {{
     1 3
    }}
   }}
  }}
  ops {{
   IOPCompiledOp {{
    data {{
     1 2 4 65536 0 0 0
    }}
   }}
  }}
  outs {{
   IOPCompiledOut {{
    data {{
     0
    }}
   }}
  }}
  processed 4
  version 2
 }}
'''
    write(siga, f'''ProcAnimSignalResClass {{
 Inputs {{
  IOPItemInputClass {{
   id 1
   name "{signal}"
   tl -253 -15
   children {{
    3
   }}
  }}
  IOPInputValueClass {{
   id 5
   name "Value 5"
   tl -249 -186
   children {{
    3
   }}
   value {rng}
  }}
 }}
 Ops {{
  IOPItemOpMulClass {{
   id 3
   name "Mul 3"
   tl -54 -153
   children {{
    {4 if secs else 2}
   }}
   inputs {{
{indent(link(5), 4)}
{indent(link(1), 4)}
   }}
  }}
{smoother} }}
 Outputs {{
  IOPItemOutputClass {{
   id 2
   name "{signal}"
   tl 216 -7
   input {4 if secs else 3}
  }}
 }}
{compiled}}}''')
    meta(siga, "ProcAnimSignalResourceClass")

    def iop(port, conn_id, target, target_port):
        return f"""IOPConnectionClass iopConnection {{
 port {port}
 conn {{
  ConnectionsClass connections {{
   id {conn_id}
   links {{
{indent(link(target, target_port), 4)}
   }}
  }}
 }}
}}"""
    write(pap, f'''ProcAnimProjectClass {{
 signals {{
  SignalClass {{
   id 1028
   name "Signal 1"
   tl 394 -820
   res {ref(siga)}
   inputsport {{
    1
   }}
   outputsport {{
    2
   }}
   inputvalues {{
    0
   }}
   inputvaluesmin {{
    0
   }}
   inputvaluesmax {{
    1
   }}
  }}
 }}
 funcs {{
  {kind}SetClass {{
   id 2054
   name "{kind}Set 2054"
   tl 884 -862
   funcs {{
{indent(iop(0, 2, 4102, 0), 4)}
{indent(iop(1, 2, 3078, 0), 4)}
   }}
   UpdateCollider 1
  }}
  {kind}MakeClass {{
   id 3078
   name "{kind}Make 3078"
   tl 660 -814
   iops {{
{indent(iop(axis, 0, 1028, 2), 4)}
   }}
   outs {{
    2054
   }}
  }}
  BoneClass {{
   id 4102
   name "Bone 4102"
   version 0
   tl 652 -1014
   outs {{
    2054
   }}
   bone "{bone}"
  }}
 }}
 model {ref(xob)}
 version 1
 compiled ProcAnimCompiledClass {{
  visited {{
   257 129 1
  }}
  ops {{
   ProcAnimCompiledOp {{
    data {{
     0 4 131072 0 65536 0
    }}
   }}
   ProcAnimCompiledOp {{
    data {{
     1 0 0
    }}
   }}
   ProcAnimCompiledOp {{
    data {{
     1 0 0
    }}
   }}
  }}
  version 2
  argsize 5
 }}
}}''')
    meta(pap, "ProcAnimProjectResourceClass")
    return pap


def context(name, pivot, offset="0 0 0", radius=0.4, angles=None):
    one_side = f"\n  Angles {angles}" if angles else ""
    return f'''UserActionContext {I("ctx" + name)} {{
 ContextName "{name}"
 Position PointInfo {I("ctxpos" + name)} {{
  PivotID "{pivot}"
  Offset {offset}{one_side}
 }}
 Radius {radius}
 Omnidirectional {0 if angles else 1}
}}'''


def door_actions(key, contexts):
    ctx = " ".join(f'"{c}"' for c in contexts)
    base = "Prefabs/Vehicles/Core/Configs/Actions/ActionUIInfo/ActionUIInfo_"
    return nl.join(f'''{kind}DoorAction SCR_{kind}VehicleDoorUserAction {I(kind + key)} {{
 ParentContextList {{
  {ctx}
 }}
 UIInfo SCR_ActionUIInfo {I(kind + key + "ui")} : "{{{g}}}{base}{kind}.conf" {{
 }}
 "Sort Priority" 5
}}''' for kind, g in (("Open", "6404F19156C91DC4"), ("Close", "9D90716578926759")))


def seat_actions(ids, ctx_out, ctx_in, ctx_idle):
    lst = lambda *c: "ParentContextList {\n  " + " ".join(f'"{x}"' for x in c) + "\n }"
    get_in, get_out, jump, switch, casualty_in, casualty_out = ids
    return f'''CompartmentAction SCR_GetInUserAction "{{{get_in}}}" {{
 {lst(ctx_out, ctx_idle)}
}}
GetOutAction SCR_GetOutAction "{{{get_out}}}" {{
 {lst(ctx_in)}
}}
JumpOutAction SCR_JumpOutAction "{{{jump}}}" {{
 {lst(ctx_in)}
}}
SwitchSeatAction SCR_SwitchSeatAction "{{{switch}}}" {{
 {lst(ctx_idle)}
}}
AdditionalActions {{
 SCR_RemoveCasualtyUserAction "{{{casualty_in}}}" {{
  {lst(ctx_idle)}
 }}
 SCR_RemoveCasualtyUserAction "{{{casualty_out}}}" {{
  {lst(ctx_out)}
 }}
}}'''


def game_action(cls, key, conf, contexts=(), more=""):
    """Action as the game's vehicles have it"""
    where = "ParentContextList {\n  " + " ".join(f'"{c}"' for c in contexts) + "\n }" if contexts else ""
    return f'''{cls} {I("gameaction" + key)} : {conf} {{
{" " + where if where else ""}{more}
}}'''


def proc(key, res, bones):
    return f'ProcAnimParams {I("proc" + key)} {{\n ResourceName {res}\n BoneNames {{\n  {" ".join(chr(34) + b + chr(34) for b in bones)}\n }}\n}}'
