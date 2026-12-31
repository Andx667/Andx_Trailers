"""What the game has to know: list of the Game Master, vehicle depots, saved games. Part of tools/build_addon.py"""
from trailers.t15 import *

VEHICLES = [*T15]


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

# ---------------------------------------------------------------- saved games: a line more in the game's list for cars
change("Configs/Systems/Persistence/Configuration/Vehicle/Car.conf", "CONFResourceClass", f'''EntityPersistenceConfig : "{{C676762C801B4B31}}Configs/Systems/Persistence/Configuration/Vehicle/Vehicle.conf" {{
 ComponentSerializers {{
  Andx_TrailersMarkingsComponentSerializer {I("savemarkings")} {{
  }}
 }}
}}''', "1F9D595A322F3843")
