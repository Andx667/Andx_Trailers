"""What the game has to know: list of the Game Master, vehicle depots, saved games. Part of tools/build_addon.py"""
from trailers.tfk import *

VEHICLES = [*T15, *TFK]


def change(path, kind, text, original):
    """a file of the game with something added: same path and ID as the original"""
    write(path, text)
    meta(path, kind, original=original)


REG = "Configs/Editor/PlaceableEntities/Trailers_Vehicles.conf"
write(REG, f'''SCR_PlaceableEntitiesRegistry {{
 m_sAddon "Andx_Trailers"
 m_sSourceDirectory "{{F9291FCE0C1F7605}}Prefabs/Vehicles"
 m_bExposed 1
 m_Prefabs {{
  {" ".join(ref(v) for v in VEHICLES)}
 }}
}}''')
meta(REG, "CONFResourceClass")
change("Prefabs/Editor/Modes/EditorModeEdit.et", "EntityTemplateResourceClass", f'''SCR_EditorModeEntity : "{{E56F54E533ACE527}}Prefabs/Editor/Modes/EditorModeBase.et" {{
 ID "54F0A77282A3AA3B"
 components {{
  SCR_PlacingEditorComponent "{{5145484399BAA2E7}}" {{
   m_Registries {{
    SCR_PlaceableEntitiesRegistry {I("gamemaster")} : {ref(REG)} {{
    }}
   }}
  }}
 }}
}}''', "59EF8ECAE1DCD417")

# ---- its window with the properties of a vehicle. Only what the vehicle has is shown
UI = "UI/layouts/Editor/Attributes/AttributePrefabs/AttributePrefab_"


def setting(key, title, text, options=(), cls=None, more=""):
    values = nl.join(f'''SCR_EditorAttributeFloatStringValueHolder {I(f"gm{key}{i}")} {{
 m_sEntryName "{o}"
 m_fEntryFloatValue {i}
}}''' for i, o in enumerate(options))
    return f'''Andx_Trailers{cls or key}EditorAttribute {I("gm" + key)} {{
{more} m_UIInfo SCR_EditorAttributeUIInfo {I("gminfo" + key)} {{
  Name "{title}"
  Description "{text}"
 }}
 m_CategoryConfig "{{7FA3F309CBFCDACF}}Configs/Editor/AttributeCategories/Vehicle.conf"
 m_Layout "{("{C3A25A51777A99BD}" + UI + "Spinbox") if options else ("{D0F3CE0C63A5AEBB}" + UI + "Checkbox")}.layout"
''' + (f" m_aValues {{\n{indent(values, 2)}\n }}\n" if options else "") + "}"


change("Configs/Editor/AttributeLists/Edit.conf", "CONFResourceClass", "SCR_EditorAttributeList {\n m_aAttributes {\n" + indent(nl.join([
    setting("WarningBoards", "Warning boards", "Red and yellow boards at the rear."),
    setting("Canvas", "Canvas", "Side boards close below the canvas, the tailgate below a closed flap.", ("Taken down", "Up, rear open", "Up, closed all round")),
    setting("Camouflage", "Camouflaged canvas", "Canvas in flecktarn colours instead of plain olive."),
]), 2) + "\n }\n}", "F3D6C6D25642352C")

# ---------------------------------------------------------------- Conflict: vehicle depots offer what the catalogue of a faction lists, ours is added to that of the Bundeswehr Mod. A depot has 20 places for all mods together. Never add editor data, or the Game Master lists the truck twice
change("Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf", "CONFResourceClass", "SCR_EntityCatalog {\n m_aEntityEntryList {\n" + nl.join(f'''  SCR_EntityCatalogEntry {I("depot" + v)} {{
   m_sEntityPrefab {ref(v)}
   m_aEntityDataList {{
    SCR_EntityCatalogSpawnerData {I("depotslot" + v)} {{
     m_eSlotTypes VEHICLE_MEDIUM
    }}
    SCR_EntityCatalogAmbientVehicleData {I("ambient" + v)} {{
     m_fSpawnWeight 0
    }}
   }}
  }}''' for v in VEHICLES) + "\n }\n}", "4C76B16758D08561")

# ---------------------------------------------------------------- saved games: four lines more in the game's list for cars
change("Configs/Systems/Persistence/Configuration/Vehicle/Car.conf", "CONFResourceClass", f'''EntityPersistenceConfig : "{{C676762C801B4B31}}Configs/Systems/Persistence/Configuration/Vehicle/Vehicle.conf" {{
 ComponentSerializers {{
  Andx_TrailersMarkingsComponentSerializer {I("savemarkings")} {{
  }}
  Andx_TrailersWarningBoardsComponentSerializer {I("savewarningboards")} {{
  }}
  Andx_TrailersCanvasComponentSerializer {I("savecanvas")} {{
  }}
  Andx_TrailersGeneratorComponentSerializer {I("savegenerator")} {{
  }}
 }}
}}''', "1F9D595A322F3843")
