"""What all trailers share: materials, textures, signs, lamps, supplies, actions. Part of tools/build_addon.py. Taken over from the LKW 2t mil"""
import re
import sys

from enf import A, animation, CORE, I, MAN, MATERIAL, context, emat, game_action, guid, indent, meta, model, nl, prefab, proc, ref, ROOT, write

FACTION = "BWAR"      # Bundeswehr of the Bundeswehr Mod
PREVIEWS = "UI/Textures/EditorPreviews/Trailers"
PREVIEW = {"PC": "865CD89AB649BDB4", "XBOX_ONE": "695C2F012C2F4577", "XBOX_SERIES": "95AF36FCAEB55435", "PS4": "6A6C8AB20CB27BA5", "PS5": "59E8F4BEF772ED8F", "HEADLESS": "EFB15B79EE1CA4D1"}      # the game's settings for these pictures: sRGB, otherwise the menu shows them too bright
for tif in sorted((ROOT / PREVIEWS).glob("*.tif")):
    meta(f"{PREVIEWS}/{tif.stem}.edds", "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/TextureEntityPreview.conf"' for p, g in PREVIEW.items()})
# ---- textures of model/make_surfaces.py, make_sign_textures.py and make_textures.py
COLOR = {"PC": "EAB5DE3219F9CBA8", "XBOX_ONE": "91D862F89991BFBE", "XBOX_SERIES": "5FEAED1642ECE679", "PS4": "12273E1A0928F0C4", "HEADLESS": "BEAF5CD0C438676E"}
NORMAL = {"PC": "A968DA7F9A1E3A3E", "XBOX_ONE": "7F6A4D372443A88D", "PS4": "29DF4A6CBBABE916", "HEADLESS": "AFD658E4D0EB5FBC"}
for tif in sorted((ROOT / A / "Data").rglob("*.tif")):
    kind = tif.stem.rsplit("_", 1)[1]
    table, conf = (NORMAL, "TextureNType") if kind == "NMO" else (COLOR, "TextureColorMap") if kind == "BCR" else ({}, "")
    meta(tif.with_suffix(".edds").relative_to(ROOT).as_posix(), "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/{conf}.conf"' for p, g in table.items()})


def tex(name):
    return ref(f"{A}/Data/{name}.edds")


SHARED = {"steel": ("{FA742FE6A11B2766}Assets/_SharedData/Metal/ST_Steel_Base_01_BCR.edds", "{C2AC9474786C75F8}Assets/_SharedData/Metal/ST_Steel_Base_01_NMO.edds"),
          "rubber": ("{B141E00CC94C086A}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_BCR.edds", "{89995B9E103B5AF4}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_NMO.edds")}      # textures of the game


def surface(sheet, seed, base, dirt, mud, rough, over, tint, **more):
    """Material with baked edges, recesses, wear and dirt, as on the KAT1. base = colour and normal/metal texture of layer 1, over = (layer, kind, colour, tiles over the sheet, roughness, metalness, strength of its grain)"""
    size = MAN["sheets"][sheet]
    uv = lambda key, scale: f'MatUVTransform "{{{guid(seed + sheet + key)}}}" {{\n  TilingU {scale:g}\n  TilingV {scale:g}\n }}'
    out = dict(DisablePriorityProbes=1, Color_1="1 1 1 1", BCR_1=tex(base[0]), NMO_1=tex(base[1]), Roughness_1=rough, UVSrcGlobalMaps='"UV set 2"', UVSrcGlobNormal='"UV set 2"', GlobalNMOMap=tex(f"Trailers_{sheet}_NMO"), VFXMap=tex(f"Trailers_{sheet}_VFX"), MaskMap=tex(f"Trailers_{sheet}_MASK"))
    out.update(more)
    if tint:
        out["GlobalMCRMap"] = tex(f"Trailers_{sheet}_MCR")
    i, kind, colour, scale, ro, metal, grain = over
    out.update({f"Enabled_{i}": 1, f"Color_{i}": colour + " 1", f"BCR_{i}": f'"{SHARED[kind][0]}"', f"NMO_{i}": f'"{SHARED[kind][1]}"', f"UVTransform_{i}": uv(f"layer{i}", scale), f"Roughness_{i}": ro, f"Metalness_{i}": metal, f"DetNormal_{i}": grain})
    out.update(UVSrcDirt='"UV set 2"', DirtOpacity=dirt, DirtLayerSharpness=0.8, DirtColor="0.16 0.135 0.1 1", DirtRoughness=1.6,
               DirtBCRMap='"{366028E90066FC57}Assets/_SharedData/Dirt/ST_Dirt_Sand_BCR.edds"', DirtMaskMap='"{B62129F4BA24B2EA}Assets/_SharedData/DetailMask/ST_Concrete_04_Mask1.edds"', DirtUVTransform=uv("dirt", round(0.7 * size, 2)),
               UVSrcMud='"UV set 2"', MudOpacity=mud, MudColor="0.11 0.098 0.08 1", MudRoughness=2, MudMetalness=0,
               MudBCRMap='"{AE37874A11911124}Assets/_SharedData/Dirt/ST_Mud_01_BCR.edds"', MudNMOMap='"{96EF3CD8C8E643BA}Assets/_SharedData/Dirt/ST_Mud_01_NMO.edds"', MudMaskMap='"{816ABEBED1A52FF3}Assets/_SharedData/DetailMask/ST_Mud_01_Mask.edds"', MudUVTransform=uv("mud", round(0.8 * size, 2)))
    return out


def sheets(names, paint, suffix=""):
    """two materials for every sheet: painted parts, whose camouflage lies in the first UV set, and parts of plain colour. With a suffix only the first one, in another paint"""
    for s in names:
        MATERIAL["Paint_" + s + suffix] = emat("Paint_" + s + suffix, "MatPBRMulti", **surface(s, "paint", (f"Trailers_Paint_{paint}_BCR", "Trailers_Paint_NMO"), 0.05, 0.12, 1.3, (2, "steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5), True))
        if suffix:
            continue
        MATERIAL["Parts_" + s] = emat("Parts_" + s, "MatPBRMulti", **surface(s, "parts", (f"Trailers_{s}_BCR", f"Trailers_{s}_Metal_NMO"), 0.2, 0.25, 1.1, (4, "rubber", "0.045 0.045 0.045", 2 * MAN["sheets"][s], 1.2, 0, 0.25), False))


MATERIAL["Wreck_Burnt"] = emat("Wreck_Burnt", BCRMap=tex("Trailers_Wreck_BCR"), NMOMap=tex("Trailers_Paint_NMO"))
MATERIAL["Glass"] = emat("Glass", "MatPBRBasicGlass", Color="0.13 0.17 0.165 1", ZWrite=0, Sort="translucent", CastShadow=0, Cull="none", AlphaMul=0.3, BlendMode="AlphaBlend", RoughnessScale=0.12, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
MATERIAL["Number_Plate"] = emat("Number_Plate", BCRMap=tex("Trailers_Plate_BCR"))      # everything but the digits
TAPED = emat("Number_Plate_Taped", BCRMap=tex("Trailers_Plate_Tape_BCR"), NMOMap=tex("Trailers_Plate_Tape_NMO"))
CLOTHS = {n: emat(n, BCRMap=tex(f"Trailers_{'Canvas_Camo' if n == 'Canvas_Camo' else 'Canvas'}_BCR"), NMOMap=tex("Trailers_Canvas_NMO"), DetailNormalPower=0.4, DetailNormalMap='"{61DE3875B9DBD343}Assets/_SharedData/Fabric/ST_FabricWrinkles_1m_01_NMO.edds"', DetailNormalMapUVTransform=f"MatUVTransform {I('weave' + n)} {{\n  TilingU 5\n  TilingV 5\n }}") for n in ("Canvas", "Canvas_Camo", "Canvas_Inside")}      # sheet of 4.9 m, see model/canvas.py
MATERIAL.update(Canvas=CLOTHS["Canvas"], Canvas_Inside=CLOTHS["Canvas_Inside"])
SIGN = {}
for t in sorted((ROOT / A / "Data/Signs").glob("*_A.tif")):      # one mask per character, coloured by the material
    key = t.stem[:-2]
    for suffix, colour in (("", "0.31 0.34 0.35"), ("_Dark", "0.006 0.006 0.006")):
        if not key.endswith(("Blank", "None")) and (suffix or not key.startswith("Plate_")) or key.endswith(("Blank", "None")) and not suffix:
            SIGN[key + suffix] = emat(key + suffix, folder="Data/Signs", Color=colour + " 1", OpacityMap=tex("Signs/" + t.stem), Sort="translucent", BlendMode="AlphaBlend", RoughnessScale=0.8)
if len(SIGN) < 60:
    sys.exit("Sign textures missing: run model/make_sign_textures.py first")
SIGN.update({f"Plate_{i}": SIGN[f"Plate_{i}_Dark"] for i in range(10)}, Plate_Blank=SIGN["Sign_Blank"])
MATERIAL.update({f"Plate_Digit{i + 1}": SIGN["Plate_" + c] for i, c in enumerate("450744")}, Sign_Symbol=SIGN["Symbol_Supply"], Sign_Echelon=SIGN["Echelon_Company"], Sign_Left1=SIGN["Sign_Blank"], Sign_Left2=SIGN["Sign_2"], **{f"Sign_Right{i}": SIGN["Sign_Blank"] for i in (1, 2, 3)})
RULE = "\t//" + "-" * 96
write("Scripts/Game/Andx_Trailers/Andx_TrailersSignTable.c", f"""// Written by tools/build_addon.py
//! Material of every emblem, character and symbol on the plates and signs
class Andx_TrailersSignTable
{{
	protected static ref map<string, ResourceName> s_mMaterials;

{RULE}
	static ResourceName Get(string key)
	{{
		if (!s_mMaterials)
			Fill();

		ResourceName material;
		s_mMaterials.Find(key, material);
		return material;
	}}

{RULE}
	protected static void Fill()
	{{
		s_mMaterials = new map<string, ResourceName>();
""" + "".join(f"\t\ts_mMaterials.Insert(\"{k}\", {ref(p)});\n" for k, p in SIGN.items()) + "\t}\n}")
for n, k, c in (("Light_Red", "Red", "1 0.05 0.04"), ("Light_Orange", "Amber", "1 0.35 0.04")):      # shells before the lenses, which the game lights up
    MATERIAL["Glow_" + n] = emat("Lamp_" + k, folder="Lights/Data", Color=c + " 1", Emissive=c + " 0", EmissiveLV=2.5, EmissiveAbsoluteLV=0, RoughnessScale=0.2)

SUSPENSION, ROLL = '"{FEFBB47B33FB500F}anims/proc/wheel_suspension.pap"', '"{21E337B6F88155D7}anims/proc/wheel.pap"'
TAIL, STOP = (f"{{{g}}}{CORE}Lights/Light_{n}.conf" for g, n in (("88DADCB91DCE5E4A", "Rear"), ("3F796555FD10152A", "Brake")))
HAZARD = {"L": f"{{2F2322478D3C2660}}{CORE}Lights/Light_HazardLeft.conf", "R": f"{{40762EC709F75183}}{CORE}Lights/Light_HazardRight.conf"}
KIND = {"Rear": (18, 20), "Brake": (64, 30), "Indicator": (256, 15)}      # light types: 2 low, 16 rear, 64 brake, 256 hazard and indicator; brightness


def flap(key, signals, contexts, on, off, others=(), all_=False, only="", inside=()):
    """opens or closes several parts at once; the server decides. others: parts that need all but the first signal as well; all_: open only when every signal is on; only: signal without which it is not offered; inside: what closes with the last one"""
    return f'''Andx_TrailersSignalAction {I("flap" + key)} {{
 ParentContextList {{
  {" ".join(chr(34) + c + chr(34) for c in contexts)}
 }}
 Duration 0.3
 "Sort Priority" 20
 m_aSignals {{
  {" ".join(f'"Trailers_{s}"' for s in signals)}
 }}
{" m_aOthers {" + nl + "  " + " ".join(f'"Trailers_{s}"' for s in others) + nl + " }" + nl if others else ""}{" m_bAll 1" + nl if all_ else ""}{f' m_sOnlyWith "Trailers_{only}"' + nl if only else ""}{" m_aInside {" + nl + "  " + " ".join(f'"Trailers_{s}"' for s in inside) + nl + " }" + nl if inside else ""} m_sTextOn "{on}"
 m_sTextOff "{off}"
}}'''


SUPPLIES = "Configs/Resources/Supplies"


def supply_actions(where):
    return [f'''SCR_ResourceContainerVehicle{n}Action {I("supply" + n)} : "{{{g}}}{SUPPLIES}/Actions/Supplies_Vehicle_{n}.conf" {{
 ParentContextList {{
  "{where}"
 }}
 "Sort Priority" {order}
}}''' for n, g, order in (("Load", "A0E53319BFA4E848", 14), ("Unload", "F10C4B3E2E87F15B", 15))]


STORE = f'''  SCR_ResourceComponent {I("supplystore")} {{
   m_aContainers {{
    SCR_ResourceContainer {I("supplycontainer")} {{
     m_eResourceRights FACTION
     m_eStorageType CARGO_VEHICLE
    }}
   }}
   m_aEncapsulators {{
    SCR_ResourceEncapsulator {I("supplyall")} {{
     m_sDebugName "Encapsulator - Trailer"
     m_eResourceRights ALL
     m_ContainerQueue SCR_ResourceEncapsulatorContainerQueue {I("supplyqueue")} : "{{F214C17E1F29E70A}}{SUPPLIES}/ContainerQueues/Encapsulator/Queue_Encapsulator_Vehicle.conf" {{
     }}
    }}
   }}
   m_aConsumers {{
    SCR_ResourceConsumer {I("supplyuse")} : "{{2AAF7114BB83B5E8}}{SUPPLIES}/Consumers/Generic/Consumer_Vehicle.conf" {{
    }}
    SCR_ResourceConsumer {I("supplyload")} : "{{4126DC9D9F44E513}}{SUPPLIES}/Consumers/Consumer_VehicleLoad.conf" {{
    }}
    SCR_ResourceConsumer {I("supplyunload")} : "{{3FF0B8C036F14239}}{SUPPLIES}/Consumers/Consumer_VehicleUnload.conf" {{
    }}
   }}
   m_aGenerators {{
    SCR_ResourceGenerator {I("supplyloadto")} : "{{48782547A13061E2}}{SUPPLIES}/Generators/Generator_VehicleLoad.conf" {{
    }}
    SCR_ResourceGenerator {I("supplyunloadto")} : "{{F8496BD9E1CE43B3}}{SUPPLIES}/Generators/Generator_VehicleUnload.conf" {{
    }}
   }}
  }}
'''
q = f"SCR_ResourceEncapsulatorContainerQueue {I('supplyqueue')} : \"{{F214C17E1F29E70A}}{SUPPLIES}/ContainerQueues/Encapsulator/Queue_Encapsulator_Vehicle.conf\" {{\n     }}\n"
assert q in STORE
STORE = STORE.replace(q, q + f'''     m_aActions {{
      SCR_ResourceEncapsulatorActionChangeDecay {I("supplydecay")} {{
      }}
      SCR_ResourceEncapsulatorActionChangeGain {I("supplygain")} {{
      }}
      SCR_ResourceEncapsulatorActionChangeOnEmptyBehavior {I("supplyempty")} {{
       m_eOnEmptyBehavior HIDE
      }}
      SCR_ResourceEncapsulatorActionChangeResourceValue {I("supplyvalue")} {{
       m_fResourceValueCurrent 0
      }}
     }}
''') + f'''  Andx_TrailersSuppliesComponent {I("supplyscript")} {{
  }}
'''      # as on the KAT1: starts empty, an empty stack hides
STORAGE = game_action("SCR_OpenVehicleStorageAction", "storage", f'"{{4758882BA3638A5D}}{CORE}Configs/Actions/OpenVehicleStorageAction.conf"', ["door_rear"], chr(10) + ' "Sort Priority" 16')


def stack(supplies):
    """one of the game's stacks with this much in it, see STORE"""
    return prefab(f"Trailers_supply_stack_{supplies}", "VehParts", f'''GenericEntity : "{{0527710F8BE6CB02}}Prefabs/Props/Military/SupplyBox/SupplyStack/SupplyStack_Small_01/SupplyStack_Small_01_Vehicle_CanvasTruck.et" {{
 ID "@ID@"
 components {{
  SCR_ResourceComponent "{{5D247A59598D71AE}}" {{
   m_aContainers {{
    SCR_ResourceContainer "{{5D3CDAE74F1A6127}}" {{
     m_fResourceValueCurrent {supplies}
     m_fResourceValueMax {supplies}
    }}
   }}
  }}
 }}
}}''')


TAPE = [f'''Andx_CorePlateTapeAction {I("acttape" + str(on))} {{
 ParentContextList {{
  "plate_rear"
 }}
 Duration 5
 m_bTape {on}
}}''' for on in (1, 0)]
