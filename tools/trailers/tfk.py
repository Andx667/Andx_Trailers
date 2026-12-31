"""Field kitchen TFK 250 (model/tfk.py): a chassis of its own with roof, worktops, kettles and ovens. Nothing is cooked yet. Part of tools/build_addon.py"""
from trailers.t15 import *

sheets(("TFK", "TFKRoof", "TFKTop"), "Flecktarn_Kitchen")
XOB.update({n: model(n) for n in MAN if n.startswith("TFK_") and "_Light_" not in n})
K_ = "TFK_"
K_MASS = 2400      # 2,170 empty, 2,500 at most (data sheet)
K_WALL, K_LID = 3, 1.2      # seconds
UP, UNFOLD, LID = 75.5, 160.5, 54      # degrees, as in model/bodies.py
SIDE = {"l": "Left", "r": "Right"}
# Walls, corner cloths and worktops of one side share a signal, front and rear wall another one: they go up with the first side and come down with the last
K_MOVES = {"TFK_Support": ("v_support", "Rotation", 0, MAN["tfk"]["fold"], T_STAND, "TFK_Support"), "TFK_Crank": ("v_support_crank", "Rotation", 1, 4 * 360, T_STAND, "TFK_Crank"), "TFK_Wind": ("v_support_wheel", "Translate", 1, -MAN["tfk"]["lift"], T_STAND, "TFK_Crank"),
           **{f"TFK_Wing_{n.upper()}": (f"v_tfk_wing_{n}", "Rotation", 2, s * UP, K_WALL, f"TFK_{SIDE[n]}") for n, s in (("l", 1), ("r", -1))},
           **{f"TFK_Wing_{n.upper()}": (f"v_tfk_wing_{n}", "Rotation", 0, s * UP, K_WALL, "TFK_Ends") for n, s in (("f", 1), ("a", -1))},
           **{f"TFK_Corner_{(e + s).upper()}": (f"v_tfk_corner_{e}{s}", "Rotation", 1, a * b * UNFOLD, K_WALL, f"TFK_{SIDE[s]}") for e, a in (("f", 1), ("a", -1)) for s, b in (("l", -1), ("r", 1))},
           **{f"TFK_Table_{n.upper()}": (f"v_tfk_table_{n}", "Rotation", 2, a, K_WALL, f"TFK_{SIDE[n]}") for n, a in (("l", -90), ("r", 90))},
           **{f"TFK_Lid_{(e + s).upper()}": (f"v_tfk_lid_{e}{s}", "Rotation", 0, a * LID, K_LID, f"TFK_Lid_{(e + s).upper()}") for e, a in (("f", 1), ("a", -1)) for s in "lr"},
           **{f"TFK_Oven_{s.upper()}": (f"v_tfk_oven_{s}", "Rotation", 0, 90, K_LID, f"TFK_Oven_{s.upper()}") for s in "lr"}}
KITCHEN = chassis(K_, XOB, K_MOVES, "-0.48 0.515 -1.12", 60)
LIDS, OVENS, CORNERS = [f"TFK_Lid_{n}" for n in ("FL", "FR", "AL", "AR")], ["TFK_Oven_L", "TFK_Oven_R"], ("FL", "FR", "AL", "AR")
T_PARTS.update({n: leaf(n) for n in (*(f"TFK_Wing_{q}" for q in "LRFA"), "TFK_Table_L", "TFK_Table_R", *LIDS, *OVENS)})


def cloth(n, filled=True):
    """cloth of a corner, without colliders. Not filled: empty until a component gives it a model"""
    return prefab(n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
{f"   Object {ref(XOB[n])}{nl}" if filled else ""}  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
  Andx_TrailersPartComponent {I(n + "part")} {{
  }}
 }}
}}''')


FAN = cloth("TFK_Fan", False)
K_SLOTS = [f'''EntitySlotInfo Corner_{n} {{
 PivotID "v_tfk_corner_{n.lower()}"
 Prefab {ref(cloth("TFK_Corner_" + n))}
}}
EntitySlotInfo Fan_{n} {{
 PivotID "v_tfk_wing_{n[0].lower()}"
 Prefab {ref(FAN)}
}}''' for n in CORNERS]
WHERE = {"FL": "front left", "FR": "front right", "AL": "rear left", "AR": "rear right"}
K_CONTEXTS = [context("tfk_left", "v_root", "-1.3 1.05 0", 0.9, "0 -90 0"), context("tfk_right", "v_root", "1.3 1.05 0", 0.9, "0 90 0"), context("tfk_rear", "v_root", "0 1.25 -1.1", 0.6, "0 180 0"),
              *(context(n.lower(), "v_" + n.lower(), f"0 0.1 {0.72 * (1 if n[-2] == 'F' else -1)}", 0.6) for n in LIDS), *(context(n.lower(), "v_" + n.lower(), "0 0.2 -0.06", 0.45, "0 180 0") for n in OVENS)]
K_FLAPS = [*(flap("tfk" + a, (f"TFK_{a}", "TFK_Ends"), ["tfk_" + a.lower()], f"Open {a.lower()} side", f"Close {a.lower()} side", [f"TFK_{b}"], inside=LIDS) for a, b in (("Left", "Right"), ("Right", "Left"))),
           flap("tfkboth", ("TFK_Left", "TFK_Right", "TFK_Ends"), ["tfk_rear"], "Open both sides", "Close both sides", all_=True, inside=LIDS),
           *(flap(n, (n,), [n.lower()], f"Open {WHERE[n[-2:]]} lid", f"Close {WHERE[n[-2:]]} lid", only="TFK_Ends") for n in LIDS),
           *(flap(n, (n,), [n.lower()], f"Open {t} oven", f"Close {t} oven") for n, t in zip(OVENS, ("left", "right")))]
FIELD_KITCHEN = trailer("Trailer_FieldKitchen", "Field kitchen TFK 250", None, {n: "v_" + n.lower() for n in T_PARTS if n.startswith(K_)}, K_SLOTS, K_CONTEXTS, K_FLAPS, f'''  Andx_TrailersFlapsComponent {I("flaps")} {{
   m_aFlaps {{
    {" ".join(f'"Trailers_{n}"' for n in ("TFK_Left", "TFK_Right", "TFK_Ends", *LIDS, *OVENS))}
   }}
  }}
  Andx_TrailersCornerClothsComponent {I("cornercloths")} {{
   m_aCloths {{
{indent(nl.join(f"""Andx_TrailersCornerCloth {I("cornercloth" + n)} {{
 m_sSide "Trailers_TFK_{SIDE[n[1].lower()]}"
 m_sSlot "Fan_{n}"
 m_sModel {ref(XOB["TFK_Fan_" + n])}
}}""" for n in CORNERS), 4)}
   }}
   m_sEnds "Trailers_TFK_Ends"
   m_fWallTime {K_WALL + 0.2}
  }}
''', mass=K_MASS, cost=120, labels="", number="250812", on=KITCHEN)
TFK = [FIELD_KITCHEN]
