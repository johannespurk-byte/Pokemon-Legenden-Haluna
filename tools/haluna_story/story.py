#!/usr/bin/env python3
"""
Story events of Pokemon Legenden Haluna (see docs/haluna_story.md).

Writes
  - the Team Ebbe grunt parties into src/data/trainers.party,
  - all story scripts into data/scripts/haluna_story.inc (included once from event_scripts.s).
tools/haluna_map/build_maps.py places the story people via objects_for(map_id).

Run from the repository root:  python3 tools/haluna_story/story.py   (re-running is safe)
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_gyms"))
import trainers as gym  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import depths_sky_story  # noqa: E402  (chapters 23-27)

SCRIPTS = os.path.join(ROOT, "data", "scripts", "haluna_story.inc")
ANCHOR = '\t.include "data/maps/DewfordTown/scripts.inc"\n'
INCLUDE = '\t.include "data/scripts/haluna_story.inc"\n'

GRUNTS = {
    # Kapitel 2 - Korallenriff
    "TRAINER_GRUNT_PETALBURG_WOODS": ("GRUNT", "Aqua Grunt M", "Male", [("Mareanie", 10), ("Skraiti", 10)]),
    "TRAINER_GRUNT_RUSTURF_TUNNEL": ("GRUNT", "Aqua Grunt F", "Female", [("Aali", 10), ("Skrelp", 11)]),
    "TRAINER_GRUNT_MUSEUM_1": ("GRUNT", "Aqua Grunt M", "Male", [("Schrimpo", 11), ("Mareanie", 11), ("Bruxish", 12)]),
    # Kapitel 3 - Glutkrater
    "TRAINER_GRUNT_MT_CHIMNEY_1": ("GRUNT", "Aqua Grunt M", "Male", [("Skraiti", 19), ("Skrelp", 19)]),
    "TRAINER_GRUNT_JAGGED_PASS": ("GRUNT", "Aqua Grunt F", "Female", [("Mareanie", 19), ("Aali", 20)]),
    # Kapitel 4 - Dschungelruinen
    "TRAINER_GRUNT_MT_PYRE_1": ("GRUNT", "Aqua Grunt M", "Male", [("Staubi", 27), ("Mareanie", 28)]),
    "TRAINER_GRUNT_MT_PYRE_2": ("GRUNT", "Aqua Grunt F", "Female", [("Tikiwi", 28), ("Dhelmise", 29)]),
    "TRAINER_GRUNT_MT_PYRE_3": ("GRUNT", "Aqua Grunt M", "Male", [("Bruxish", 29), ("Skraitor", 30), ("Toxapex", 30)]),
    # Kapitel 5 - Versteck in der Salzhoehle
    "TRAINER_GRUNT_AQUA_HIDEOUT_1": ("GRUNT", "Aqua Grunt M", "Male", [("Kristoll", 38), ("Dhelmise", 39)]),
    "TRAINER_GRUNT_AQUA_HIDEOUT_2": ("GRUNT", "Aqua Grunt F", "Female", [("Toxapex", 39), ("Nachtaal", 39)]),
    "TRAINER_GRUNT_AQUA_HIDEOUT_3": ("GRUNT", "Aqua Grunt M", "Male", [("Garganacl", 40), ("Panzrimp", 40)]),
    # Post-Game Kapitel 7 - Sturmfels (Bracks Crew)
    "TRAINER_GRUNT_SEAFLOOR_CAVERN_1": ("GRUNT", "Aqua Grunt M", "Male", [("Donnerfalk", 58), ("Rochvolt", 58)]),
    "TRAINER_GRUNT_SEAFLOOR_CAVERN_2": ("GRUNT", "Aqua Grunt F", "Female", [("Nachtaal", 58), ("Kilowattrel", 59)]),
    # Post-Game Kapitel 8 - Mondgrotte
    "TRAINER_GRUNT_SEAFLOOR_CAVERN_3": ("GRUNT", "Aqua Grunt M", "Male", [("Moderpilz", 59), ("Nautilor", 59)]),
    "TRAINER_GRUNT_SEAFLOOR_CAVERN_4": ("GRUNT", "Aqua Grunt F", "Female", [("Staubspuk", 59), ("Skraitor", 60)]),
    "TRAINER_GRUNT_SEAFLOOR_CAVERN_5": ("GRUNT", "Aqua Grunt M", "Male", [("Eisqualle", 60), ("Toxapex", 60)]),
    # Post-Game Kapitel 9 - Glasstrand
    "TRAINER_GRUNT_WEATHER_INST_1": ("GRUNT", "Aqua Grunt F", "Female", [("Vulkadrak", 61), ("Panzrimp", 61)]),
    "TRAINER_GRUNT_WEATHER_INST_2": ("GRUNT", "Aqua Grunt M", "Male", [("Fackelhund", 61), ("Duendrache", 62)]),
}

# Team Ebbe leaders: id -> (name, class, pic, gender, items, party)
LEADERS = {
    "TRAINER_SHELLY_WEATHER_INSTITUTE": ("MARINA", "Aqua Admin", "Aqua Admin F", "Female", ["Super Potion", "Super Potion"],
                                         [("Mareanie", 20), ("Skraiti", 21), ("Bruxish", 21), ("Toxapex", 23, "Sitrus Berry")]),
    "TRAINER_SHELLY_SEAFLOOR_CAVERN": ("MARINA", "Aqua Admin", "Aqua Admin F", "Female", ["Hyper Potion", "Hyper Potion"],
                                       [("Bruxish", 40), ("Araquanid", 41), ("Rochvolt", 41), ("Toxapex", 42, "Sitrus Berry")]),
    "TRAINER_ARCHIE": ("GRAUWAL", "Aqua Leader", "Aqua Leader Archie", "Male", ["Hyper Potion", "Full Restore"],
                       [("Dhelmise", 42), ("Golisopod", 43), ("Skraitor", 43), ("Nachtaal", 44), ("Kingdra", 45, "Sitrus Berry")]),
    # Post-Game: Captain Brack, the Team Ebb captain who would not give up
    "TRAINER_MATT": ("BRACK", "Aqua Admin", "Aqua Admin M", "Male", ["Full Restore", "Full Restore"],
                     [("Donnerfalk", 61), ("Nachtaal", 61), ("Pelipper", 62), ("Rochvolt", 62), ("Kingdra", 63, "Sitrus Berry")]),
    "TRAINER_TABITHA_MOSSDEEP": ("BRACK", "Aqua Admin", "Aqua Admin M", "Male", ["Full Restore", "Full Restore"],
                                 [("Pelipper", 65), ("Nachtaal", 65), ("Rochvolt", 66), ("Drakfru", 66), ("Golisopod", 67),
                                  ("Kingdra", 68, "Sitrus Berry")]),
    # Post-Game 2: NOVA of the Rift Watch
    "TRAINER_MAXIE_MT_CHIMNEY": ("NOVA", "Rift Watch", "Salon Maiden Anabel", "Female", ["Full Restore", "Full Restore"],
                                 [("Honustar", 66), ("Eisqualle", 66), ("Nautilor", 67), ("Gardevoir", 67), ("Espathra", 68, "Sitrus Berry")]),
    "TRAINER_MAXIE_MOSSDEEP": ("NOVA", "Rift Watch", "Salon Maiden Anabel", "Female", ["Full Restore", "Full Restore"],
                               [("Honustar", 70), ("Eisqualle", 70), ("Nautilor", 71), ("Gardevoir", 71), ("Metagross", 71),
                                ("Espathra", 72, "Sitrus Berry")]),
    # Post-Game 3 "Himmel, Meer und Erde": rematches with Helios, Draco and Aurelia
    "TRAINER_FLANNERY_2": ("HELIOS", "Leader", "Leader Flannery", "Male", ["Full Restore", "Full Restore"],
                           [("Vulkadrak", 70), ("Fackelhund", 70), ("Salazzle", 71), ("Ceruledge", 71), ("Charizard", 71),
                            ("Turtonator", 72, "Sitrus Berry")]),
    "TRAINER_WALLY_VR_1": ("DRACO", "Elite Four", "Elite Four Drake", "Male", ["Full Restore", "Full Restore"],
                           [("Drakfru", 72), ("Vulkadrak", 72), ("Duendrache", 73), ("Goodra", 73), ("Dragapult", 73),
                            ("Kommo-o", 74, "Sitrus Berry")]),
    "TRAINER_STEVEN": ("AURELIA", "Champion", "Champion Wallace", "Female", ["Full Restore", "Full Restore", "Full Restore", "Full Restore"],
                       [("Golisopod", 75), ("Korallon", 75), ("Banaffe", 76), ("Togekiss", 76), ("Garchomp", 76),
                        ("Primarina", 77, "Sitrus Berry")]),
    # Post-Game 4 "Die Schatzkarte": treasure hunter Silas, rematch with Flora
    "TRAINER_WALLY_VR_2": ("SILAS", "Ruin Maniac", "Ruin Maniac", "Male", ["Full Restore", "Full Restore"],
                           [("Duenkrab", 72), ("Kristoll", 72), ("Staubspuk", 73), ("Garchomp", 73), ("Glimmora", 74, "Sitrus Berry")]),
    "TRAINER_WATTSON_2": ("FLORA", "Island Queen", "Leader Wattson", "Female", ["Full Restore", "Full Restore"],
                          [("Banaffe", 74), ("Tsareena", 74), ("Totemoa", 75), ("Palmagon", 75), ("Comfey", 75),
                           ("Shiinotic", 76, "Sitrus Berry")]),
    "TRAINER_WALLY_VR_3": ("SILAS", "Ruin Maniac", "Ruin Maniac", "Male", ["Full Restore", "Full Restore", "Full Restore"],
                           [("Duenkrab", 76), ("Kristoll", 76), ("Staubspuk", 77), ("Garchomp", 77), ("Glimmora", 77),
                            ("Tyranitar", 78, "Sitrus Berry")]),
    # Post-Game 5 "Turnier der Inselkoenige": rematches with the six kings without a post-game role
    "TRAINER_ROXANNE_2": ("KORALIA", "Island Queen", "Leader Roxanne", "Female", ["Full Restore", "Full Restore"],
                          [("Korallon", 76), ("Golisopod", 76), ("Toxapex", 77), ("Araquanid", 77), ("Clawitzer", 77),
                           ("Wishiwashi", 78, "Sitrus Berry")]),
    "TRAINER_BRAWLY_2": ("SANDRO", "Leader", "Leader Brawly", "Male", ["Full Restore", "Full Restore"],
                         [("Krookodile", 76), ("Hippowdon", 76), ("Gliscor", 77), ("Mudsdale", 77), ("Sandaconda", 77),
                          ("Excadrill", 78, "Sitrus Berry")]),
    "TRAINER_WINONA_2": ("FALKO", "Leader", "Leader Winona", "Male", ["Full Restore", "Full Restore"],
                         [("Corviknight", 77), ("Brandor", 77), ("Hawlucha", 77), ("Oricorio", 78), ("Donnerfalk", 78),
                          ("Toucannon", 79, "Sitrus Berry")]),
    "TRAINER_NORMAN_2": ("ROCCO", "Leader", "Leader Norman", "Male", ["Full Restore", "Full Restore"],
                         [("Garganacl", 77), ("Glimmora", 77), ("Kristoll", 78), ("Duenkrab", 78), ("Carbink", 78),
                          ("Lycanroc", 79, "Sitrus Berry")]),
    "TRAINER_TATE_AND_LIZA_2": ("SELENE", "Island Queen", "Leader Tate And Liza", "Female", ["Full Restore", "Full Restore", "Full Restore"],
                                [("Oranguru", 78), ("Honustar", 78), ("Nautilor", 78), ("Hatterene", 79), ("Alakazam", 79),
                                 ("Espathra", 80, "Sitrus Berry")]),
    "TRAINER_JUAN_2": ("PERLA", "Island Queen", "Leader Juan", "Female", ["Full Restore", "Full Restore", "Full Restore"],
                       [("Tinkaton", 78), ("Hulala", 78), ("Florges", 79), ("Sirupfee", 79), ("Togekiss", 79),
                        ("Sylveon", 80, "Sitrus Berry")]),
}


def obj(gfx, x, y, move, script, flag="0", local_id=None, trainer=None, sight=0):
    o = {"graphics_id": gfx, "x": x, "y": y, "elevation": 3, "movement_type": move,
         "movement_range_x": 0, "movement_range_y": 0,
         "trainer_type": "TRAINER_TYPE_SEE_ALL_DIRECTIONS" if trainer else "TRAINER_TYPE_NONE",   # see in all directions
         "trainer_sight_or_berry_tree_id": str(sight), "script": script, "flag": flag}
    if local_id:
        o["local_id"] = local_id
    return o


OBJECTS = {
    "MAP_HALUNA_ROUTE_7": [
        # Post-Game 6 "Die Inselwaechter", chapter 22: FLAG_TEMP_1E hides the guardian (maps' OnTransition)
        obj("OBJ_EVENT_GFX_SPECIES(SOLKOA)", 32, 6, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Guardian_Solkoa",
            "FLAG_TEMP_1E", "LOCALID_HALUNA_GUARDIAN_SOLKOA"),
    ],
    "MAP_HALUNA_KORALLENRIFF": [
        # Post-Game 6 "Die Inselwaechter", chapter 22: FLAG_TEMP_1E hides the guardian (maps' OnTransition)
        obj("OBJ_EVENT_GFX_SPECIES(GEZEITORA)", 28, 20, "MOVEMENT_TYPE_FACE_LEFT", "HalunaStory_Guardian_Gezeitora",
            "FLAG_TEMP_1E", "LOCALID_HALUNA_GUARDIAN_GEZEITORA"),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 6, 14, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Reef_Grunt1",
            "FLAG_HALUNA_REEF_CLEARED", "LOCALID_HALUNA_REEF_GRUNT_1", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_F", 25, 14, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Reef_Grunt2",
            "FLAG_HALUNA_REEF_CLEARED", "LOCALID_HALUNA_REEF_GRUNT_2", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 21, 15, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Reef_Leader",
            "FLAG_HALUNA_REEF_CLEARED", "LOCALID_HALUNA_REEF_LEADER"),
    ],
    "MAP_HALUNA_GLUTKRATER": [
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 10, 5, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Crater_Grunt1",
            "FLAG_HALUNA_CRATER_CLEARED", "LOCALID_HALUNA_CRATER_GRUNT_1", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_F", 22, 5, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Crater_Grunt2",
            "FLAG_HALUNA_CRATER_CLEARED", "LOCALID_HALUNA_CRATER_GRUNT_2", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_MAGMA_MEMBER_F", 16, 18, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Crater_Marina",
            "FLAG_HALUNA_CRATER_CLEARED", "LOCALID_HALUNA_CRATER_MARINA"),
        # Post-Game 3, chapter 13
        obj("OBJ_EVENT_GFX_FLANNERY", 16, 19, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Legend_Helios",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_LEGEND_HELIOS"),
        obj("OBJ_EVENT_GFX_SPECIES(GROUDON)", 16, 17, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Legend_Groudon",
            "FLAG_TEMP_1B", "LOCALID_HALUNA_LEGEND_GROUDON"),
    ],
    "MAP_HALUNA_THERMALSTADT": [
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 14, 22, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Thermal_Guard",
            "FLAG_HALUNA_CRATER_CLEARED", "LOCALID_HALUNA_THERMAL_GUARD"),
    ],
    "MAP_HALUNA_DSCHUNGELRUINEN": [
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 10, 17, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Ruins_Grunt1",
            "FLAG_HALUNA_RUINS_DONE", "LOCALID_HALUNA_RUINS_GRUNT_1", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_F", 5, 5, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Ruins_Grunt2",
            "FLAG_HALUNA_RUINS_DONE", "LOCALID_HALUNA_RUINS_GRUNT_2", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 13, 4, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Ruins_Leader",
            "FLAG_HALUNA_RUINS_DONE", "LOCALID_HALUNA_RUINS_LEADER"),
    ],
    "MAP_HALUNA_LIANENDORF": [
        obj("OBJ_EVENT_GFX_WALLY", 16, 19, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Lianendorf_Jonah",
            "FLAG_HALUNA_JONAH_3", "LOCALID_HALUNA_LIANENDORF_JONAH"),
        # Post-Game 4, chapter 17
        obj("OBJ_EVENT_GFX_WATTSON", 18, 20, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Treasure_Flora",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_TREASURE_FLORA"),
    ],
    "MAP_HALUNA_SALZHOEHLE": [
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 12, 4, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Hideout_Grunt1",
            "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_HIDEOUT_GRUNT_1", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_F", 16, 15, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Hideout_Grunt2",
            "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_HIDEOUT_GRUNT_2", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_MAGMA_MEMBER_F", 28, 3, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Hideout_Marina",
            "FLAG_HALUNA_MARINA_2", "LOCALID_HALUNA_HIDEOUT_MARINA"),
    ],
    "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER": [
        # not below the ladder: walking up to a player who just came down, he would close the only way out
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 10, 4, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Hideout_Grunt3",
            "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_HIDEOUT_GRUNT_3", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_ARCHIE", 11, 16, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Hideout_Grauwal",
            "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_HIDEOUT_GRAUWAL"),
        # Post-Game 4, chapter 18
        obj("OBJ_EVENT_GFX_HIKER", 11, 16, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Treasure_Silas2",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_TREASURE_SILAS_2"),
        obj("OBJ_EVENT_GFX_SPECIES(DIANCIE)", 11, 15, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Treasure_Diancie",
            "FLAG_TEMP_1B", "LOCALID_HALUNA_TREASURE_DIANCIE"),
    ],
    "MAP_HALUNA_STERNHAFEN": [
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 36, 13, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Sternhafen_Guard",
            "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_STERNHAFEN_GUARD"),
        obj("OBJ_EVENT_GFX_WALLY", 20, 23, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Sternhafen_Jonah",
            "FLAG_HALUNA_JONAH_4", "LOCALID_HALUNA_STERNHAFEN_JONAH"),
    ],
    "MAP_HALUNA_HIMMELSPFAD": [
        obj("OBJ_EVENT_GFX_WALLY", 16, 3, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Himmelspfad_Jonah",
            "FLAG_HALUNA_JONAH_5", "LOCALID_HALUNA_HIMMELSPFAD_JONAH"),
        obj("OBJ_EVENT_GFX_DRAKE", 16, 5, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Legend_Draco",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_LEGEND_DRACO"),
        obj("OBJ_EVENT_GFX_SPECIES(RAYQUAZA)", 16, 1, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Legend_Rayquaza",
            "FLAG_TEMP_1B", "LOCALID_HALUNA_LEGEND_RAYQUAZA"),
    ],
    "MAP_HALUNA_STERNENATOLL": [
        obj("OBJ_EVENT_GFX_ARCHIE", 24, 15, "MOVEMENT_TYPE_FACE_LEFT", "HalunaStory_Atoll_Grauwal"),
        obj("OBJ_EVENT_GFX_MAGMA_MEMBER_F", 25, 14, "MOVEMENT_TYPE_FACE_LEFT", "HalunaStory_Atoll_Marina"),
        # Post-Game 2 "Risse im Himmel", chapter 12
        obj("OBJ_EVENT_GFX_HALUNA_NOVA", 15, 14, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Rift_Nova2",
            "FLAG_TEMP_1C", "LOCALID_HALUNA_RIFT_NOVA_2"),
        obj("OBJ_EVENT_GFX_SPECIES(CELESTEELA)", 15, 8, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Rift_Celesteela",
            "FLAG_TEMP_1D", "LOCALID_HALUNA_RIFT_CELESTEELA"),
    ],
    # Post-Game "Die Sturmflut": FLAG_TEMP_1A hides the chapter's people (set in the maps' OnTransition)
    "MAP_HALUNA_STURMFELS": [
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 14, 18, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Storm_Grunt1",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_STORM_GRUNT_1", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_F", 23, 14, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Storm_Grunt2",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_STORM_GRUNT_2", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_MAGMA_MEMBER_M", 21, 21, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Storm_Brack",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_STORM_BRACK"),
    ],
    "MAP_HALUNA_MONDGROTTE": [
        # Post-Game 6 "Die Inselwaechter", chapter 22: FLAG_TEMP_1E hides the guardian (maps' OnTransition)
        obj("OBJ_EVENT_GFX_SPECIES(SELENARA)", 14, 10, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Guardian_Selenara",
            "FLAG_TEMP_1E", "LOCALID_HALUNA_GUARDIAN_SELENARA"),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 15, 22, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Moon_Grunt1",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_MOON_GRUNT_1", trainer=True, sight=4),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_F", 8, 9, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Moon_Grunt2",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_MOON_GRUNT_2", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 22, 15, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Moon_Grunt3",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_MOON_GRUNT_3", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_MAGMA_MEMBER_F", 10, 17, "MOVEMENT_TYPE_FACE_RIGHT", "HalunaStory_Moon_Marina",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_MOON_MARINA"),
    ],
    "MAP_HALUNA_GLASSTRAND": [
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_F", 13, 12, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Glass_Grunt1",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_GLASS_GRUNT_1", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 9, 14, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Glass_Grunt2",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_GLASS_GRUNT_2", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_MAGMA_MEMBER_M", 16, 17, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Glass_Brack",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_GLASS_BRACK"),
        obj("OBJ_EVENT_GFX_KYOGRE_ASLEEP", 15, 16, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Glass_Kyogre",
            "FLAG_TEMP_1B", "LOCALID_HALUNA_GLASS_KYOGRE"),
    ],
    # Post-Game 2 "Risse im Himmel": FLAG_TEMP_1C hides the chapter's people, FLAG_TEMP_1D the Ultra Beast
    "MAP_HALUNA_MUSCHELBUCHT": [
        obj("OBJ_EVENT_GFX_WALLY", 17, 12, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Rift_JonahHome",
            "FLAG_TEMP_1C", "LOCALID_HALUNA_RIFT_JONAH_HOME"),
    ],
    "MAP_HALUNA_BLUETENHAIN": [
        obj("OBJ_EVENT_GFX_HALUNA_NOVA", 24, 21, "MOVEMENT_TYPE_FACE_RIGHT", "HalunaStory_Rift_Nova1",
            "FLAG_TEMP_1C", "LOCALID_HALUNA_RIFT_NOVA_1"),
        obj("OBJ_EVENT_GFX_SPECIES(NIHILEGO)", 27, 21, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Rift_Nihilego",
            "FLAG_TEMP_1D", "LOCALID_HALUNA_RIFT_NIHILEGO"),
    ],
    "MAP_HALUNA_URZEITWALD": [
        obj("OBJ_EVENT_GFX_WALLY", 15, 27, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Rift_JonahForest",
            "FLAG_TEMP_1C", "LOCALID_HALUNA_RIFT_JONAH_FOREST"),
        obj("OBJ_EVENT_GFX_SPECIES(BUZZWOLE)", 15, 14, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Rift_Buzzwole",
            "FLAG_TEMP_1D", "LOCALID_HALUNA_RIFT_BUZZWOLE"),
    ],
    # Post-Game 3 "Himmel, Meer und Erde": FLAG_TEMP_1A hides the chapter's person, FLAG_TEMP_1B the legendary
    "MAP_HALUNA_PERLENDORF_PERLENHALLE": [
        obj("OBJ_EVENT_GFX_WALLACE", 8, 5, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Legend_Aurelia",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_LEGEND_AURELIA"),
    ],
    # Post-Game 4 "Die Schatzkarte": FLAG_TEMP_1A hides the chapter's person, FLAG_TEMP_1B Diancie
    "MAP_HALUNA_DUENENPOSTEN": [
        obj("OBJ_EVENT_GFX_HIKER", 16, 14, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Treasure_Silas1",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_TREASURE_SILAS_1"),
    ],
    "MAP_HALUNA_PALMENHAIN": [
        obj("OBJ_EVENT_GFX_WALLY", 18, 11, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Palmenhain_Jonah",
            "FLAG_HALUNA_JONAH_2", "LOCALID_HALUNA_PALMENHAIN_JONAH"),
        # Post-Game 5, chapter 19
        obj("OBJ_EVENT_GFX_ROXANNE", 12, 10, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Tourney_Round1",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_TOURNEY_KORALIA"),
        obj("OBJ_EVENT_GFX_BRAWLY", 14, 10, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Tourney_Round1",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_TOURNEY_SANDRO"),
    ],
    # Post-Game 5 "Turnier der Inselkoenige": FLAG_TEMP_1A hides the round's two kings
    "MAP_HALUNA_FALLHOEHE": [
        obj("OBJ_EVENT_GFX_WINONA", 17, 21, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Tourney_Round2",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_TOURNEY_FALKO"),
        obj("OBJ_EVENT_GFX_NORMAN", 19, 21, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Tourney_Round2",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_TOURNEY_ROCCO"),
    ],
    "MAP_HALUNA_PERLENDORF": [
        obj("OBJ_EVENT_GFX_TATE", 11, 17, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Tourney_Round3",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_TOURNEY_SELENE"),
        obj("OBJ_EVENT_GFX_JUAN", 13, 17, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Tourney_Round3",
            "FLAG_TEMP_1A", "LOCALID_HALUNA_TOURNEY_PERLA"),
        obj("OBJ_EVENT_GFX_JUAN", 15, 17, "MOVEMENT_TYPE_FACE_DOWN", "HalunaDeep_EventScript_Perla",
            "FLAG_TEMP_1C", "LOCALID_HALUNA_DEEP_PERLA"),
    ],
}


# the banners of Team Ebbe at their camps (tools/haluna_ui/ebbe_sign.py), gone with the camp;
# build_maps.py adds them after the items, which keeps the item flags of older saves
BANNERS = [
    ("MAP_HALUNA_KORALLENRIFF", 19, 14, "FLAG_HALUNA_REEF_CLEARED", "LOCALID_HALUNA_REEF_FLAG_1"),
    ("MAP_HALUNA_GLUTKRATER", 14, 17, "FLAG_HALUNA_CRATER_CLEARED", "LOCALID_HALUNA_CRATER_FLAG_1"),
    ("MAP_HALUNA_GLUTKRATER", 18, 17, "FLAG_HALUNA_CRATER_CLEARED", "LOCALID_HALUNA_CRATER_FLAG_2"),
    ("MAP_HALUNA_DSCHUNGELRUINEN", 11, 4, "FLAG_HALUNA_RUINS_DONE", "LOCALID_HALUNA_RUINS_FLAG_1"),
    ("MAP_HALUNA_DSCHUNGELRUINEN", 15, 4, "FLAG_HALUNA_RUINS_DONE", "LOCALID_HALUNA_RUINS_FLAG_2"),
    ("MAP_HALUNA_SALZHOEHLE", 27, 3, "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_HIDEOUT_FLAG_1"),
    ("MAP_HALUNA_SALZHOEHLE", 29, 3, "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_HIDEOUT_FLAG_2"),
    ("MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER", 9, 15, "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_CHAMBER_FLAG_1"),
    ("MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER", 13, 15, "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_CHAMBER_FLAG_2"),
]


def place_banners(maps):
    """maps: map id -> loaded map.json; returns the changed ids"""
    for mid, x, y, flag, local_id in BANNERS:
        maps[mid]["object_events"].append({
            "graphics_id": "OBJ_EVENT_GFX_HALUNA_EBBE_FLAG", "x": x, "y": y, "elevation": 3,
            "movement_type": "MOVEMENT_TYPE_FACE_DOWN", "movement_range_x": 0, "movement_range_y": 0,
            "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": "0",
            "script": "HalunaStory_EbbFlag", "flag": flag, "local_id": local_id})
    return sorted({b[0] for b in BANNERS})


def objects_for(map_id):
    objs = [dict(o) for o in OBJECTS.get(map_id, [])]
    for o in objs:
        if "KYOGRE" in o["graphics_id"]:
            o["elevation"] = 3   # sleeps on the lagoon edge, whose tile has the beach elevation (build_maps.py)
    return objs


# coord triggers: map id -> list of (x, y, script, var, value)
COORDS = {
    # Thermalstadt: Team Ebbe blocks the beach towards Route 4 until the Glutkrater is cleared
    "MAP_HALUNA_THERMALSTADT": [(x, 21, "HalunaStory_Thermal_Block", "VAR_HALUNA_CRATER", 0) for x in range(2, 32)],
    # Sternhafen: Team Ebbe boats block the slipway (the way to Route 8) until the hideout is cleared
    "MAP_HALUNA_STERNHAFEN": [(x, 12, "HalunaStory_Sternhafen_Block", "VAR_HALUNA_HIDEOUT", 0) for x in range(33, 38)],
    # Himmelspfad: Jonah stops the player on the summit path (VAR_HALUNA_STORY 2 -> 3)
    "MAP_HALUNA_HIMMELSPFAD": [(x, 5, "HalunaStory_Himmelspfad_Jonah", "VAR_HALUNA_STORY", 2) for x in range(15, 19)],
}


# call stones of the island guardians (signs on the guardian's tile, read while it is hidden)
SIGNS = {
    "MAP_HALUNA_KORALLENRIFF": [(28, 20, "HalunaStory_Call_Gezeitora")],
    "MAP_HALUNA_MONDGROTTE": [(14, 10, "HalunaStory_Call_Selenara")],
    "MAP_HALUNA_ROUTE_7": [(32, 6, "HalunaStory_Call_Solkoa")],
}


def signs_for(map_id):
    return [{"type": "sign", "x": x, "y": y, "elevation": 0, "player_facing_dir": "BG_EVENT_PLAYER_FACING_ANY",
             "script": s} for x, y, s in SIGNS.get(map_id, [])]


def coords_for(map_id):
    return [{"type": "trigger", "x": x, "y": y, "elevation": 3, "var": var, "var_value": str(val), "script": s}
            for x, y, s, var, val in COORDS.get(map_id, [])]


STORY = r"""@ Generated by tools/haluna_story/story.py - do not edit by hand

@ BOX in the start menu: the PC storage system from anywhere
HalunaMenu_EventScript_Box::
	lockall
	special ShowPokemonStorageSystemPC
	releaseall
	end

@ ---------------------------------------------------------------- Kapitel 2: Korallenriff
HalunaStory_Reef_Grunt1::
	trainerbattle_single TRAINER_GRUNT_PETALBURG_WOODS, HalunaStory_Reef_Text_Grunt1Intro, HalunaStory_Reef_Text_Grunt1Defeat
	msgbox HalunaStory_Reef_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Reef_Grunt2::
	trainerbattle_single TRAINER_GRUNT_RUSTURF_TUNNEL, HalunaStory_Reef_Text_Grunt2Intro, HalunaStory_Reef_Text_Grunt2Defeat
	msgbox HalunaStory_Reef_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

@ the banners of Team Ebbe at their camps (tools/haluna_ui/ebbe_sign.py)
HalunaStory_EbbFlag::
	msgbox HalunaStory_Text_EbbFlag, MSGBOX_SIGN
	end

HalunaStory_Text_EbbFlag:
	.string "The banner of Team Ebb: a moon that\n"
	.string "pulls away the sea.$"

HalunaStory_Reef_Leader::
	lock
	faceplayer
	msgbox HalunaStory_Reef_Text_LeaderIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_GRUNT_MUSEUM_1, HalunaStory_Reef_Text_LeaderDefeat
	msgbox HalunaStory_Reef_Text_LeaderRetreat, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_REEF_GRUNT_1
	removeobject LOCALID_HALUNA_REEF_GRUNT_2
	removeobject LOCALID_HALUNA_REEF_LEADER
	removeobject LOCALID_HALUNA_REEF_FLAG_1
	setflag FLAG_HALUNA_REEF_CLEARED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Reef_Text_Gone, MSGBOX_DEFAULT
	release
	end

HalunaStory_Reef_Text_Grunt1Intro:
	.string "Hey! We're drilling here! Team Ebb\n"
	.string "needs this coral!$"

HalunaStory_Reef_Text_Grunt1Defeat:
	.string "Darn! A kid beat me!$"

HalunaStory_Reef_Text_Grunt1Post:
	.string "Once the sea is gone, we'll build a new\n"
	.string "island here. Just for us!$"

HalunaStory_Reef_Text_Grunt2Intro:
	.string "Team Ebb is pushing back the sea! And\n"
	.string "you're in the way!$"

HalunaStory_Reef_Text_Grunt2Defeat:
	.string "I'm going under…$"

HalunaStory_Reef_Text_Grunt2Post:
	.string "Our squad leader is at the drill. You'll\n"
	.string "never beat him!$"

HalunaStory_Reef_Text_LeaderIntro:
	.string "Who's disturbing our work?\p"
	.string "We are TEAM EBB! We push back the sea\n"
	.string "and win new land for the archipelago.\p"
	.string "This coral is valuable. And you're in\n"
	.string "the way!$"

HalunaStory_Reef_Text_LeaderDefeat:
	.string "Impossible! Everyone, retreat!$"

HalunaStory_Reef_Text_LeaderRetreat:
	.string "Admin MARINA won't like this… We'll\n"
	.string "meet again!$"

HalunaStory_Reef_Text_Gone:
	.string "Team Ebb has left the Coral Reef. The\n"
	.string "reef is saved!$"

@ ---------------------------------------------------------------- Kapitel 3: Thermalstadt / Glutkrater
HalunaStory_Thermal_Block::
	lockall
	msgbox HalunaStory_Thermal_Text_Block, MSGBOX_DEFAULT
	closemessage
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkUp
	waitmovement 0
	releaseall
	end

HalunaStory_Thermal_Guard::
	msgbox HalunaStory_Thermal_Text_Block, MSGBOX_NPC
	end

HalunaStory_Crater_Grunt1::
	trainerbattle_single TRAINER_GRUNT_MT_CHIMNEY_1, HalunaStory_Crater_Text_Grunt1Intro, HalunaStory_Crater_Text_Grunt1Defeat
	msgbox HalunaStory_Crater_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Crater_Grunt2::
	trainerbattle_single TRAINER_GRUNT_JAGGED_PASS, HalunaStory_Crater_Text_Grunt2Intro, HalunaStory_Crater_Text_Grunt2Defeat
	msgbox HalunaStory_Crater_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Crater_Marina::
	lock
	faceplayer
	msgbox HalunaStory_Crater_Text_MarinaIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_SHELLY_WEATHER_INSTITUTE, HalunaStory_Crater_Text_MarinaDefeat
	msgbox HalunaStory_Crater_Text_MarinaAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_CRATER_GRUNT_1
	removeobject LOCALID_HALUNA_CRATER_GRUNT_2
	removeobject LOCALID_HALUNA_CRATER_MARINA
	removeobject LOCALID_HALUNA_CRATER_FLAG_1
	removeobject LOCALID_HALUNA_CRATER_FLAG_2
	setflag FLAG_HALUNA_CRATER_CLEARED
	setvar VAR_HALUNA_CRATER, 1
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Crater_Text_Gone, MSGBOX_DEFAULT
	release
	end

HalunaStory_Thermal_Text_Block:
	.string "EBB GRUNT: Stop! The harbor is closed!\n"
	.string "Orders from Admin MARINA.\p"
	.string "She's up in Ember Crater. You've got no\n"
	.string "business there!$"

HalunaStory_Crater_Text_Grunt1Intro:
	.string "The heat up here is perfect. We'll use\n"
	.string "it to boil away the sea!$"

HalunaStory_Crater_Text_Grunt1Defeat:
	.string "I got burned!$"

HalunaStory_Crater_Text_Grunt1Post:
	.string "Admin MARINA is at the lava lake. You'll\n"
	.string "never beat her!$"

HalunaStory_Crater_Text_Grunt2Intro:
	.string "Another kid? This time we won't let you\n"
	.string "through!$"

HalunaStory_Crater_Text_Grunt2Defeat:
	.string "I'm melting…$"

HalunaStory_Crater_Text_Grunt2Post:
	.string "Less water means more land. It's only\n"
	.string "logical, right?$"

HalunaStory_Crater_Text_MarinaIntro:
	.string "MARINA: So you're the kid who drove our\n"
	.string "people away from the Coral Reef.\p"
	.string "I'm MARINA, Admin of TEAM EBB.\p"
	.string "Captain GRAYWHALE wants to push back\n"
	.string "the sea so the archipelago can grow.\p"
	.string "The heat of this crater is the key. I\n"
	.string "won't let you interfere!$"

HalunaStory_Crater_Text_MarinaDefeat:
	.string "You're stronger than I thought…$"

HalunaStory_Crater_Text_MarinaAfter:
	.string "MARINA: The crater is too hot for our\n"
	.string "machines. Retreat!\p"
	.string "But our plan isn't over. In the old\n"
	.string "ruins of the Mistwood lies the TIDE\l"
	.string "STONE…\p"
	.string "Whoever holds it rules the tides. We'll\n"
	.string "meet again!$"

HalunaStory_Crater_Text_Gone:
	.string "Team Ebb has left Ember Crater. The\n"
	.string "harbor of Thermal City is open again,\l"
	.string "too!$"

@ ---------------------------------------------------------------- Kapitel 4: Dschungelruinen / Lianendorf
HalunaStory_Ruins_Grunt1::
	trainerbattle_single TRAINER_GRUNT_MT_PYRE_1, HalunaStory_Ruins_Text_Grunt1Intro, HalunaStory_Ruins_Text_Grunt1Defeat
	msgbox HalunaStory_Ruins_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Ruins_Grunt2::
	trainerbattle_single TRAINER_GRUNT_MT_PYRE_2, HalunaStory_Ruins_Text_Grunt2Intro, HalunaStory_Ruins_Text_Grunt2Defeat
	msgbox HalunaStory_Ruins_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Ruins_Leader::
	lock
	faceplayer
	msgbox HalunaStory_Ruins_Text_LeaderIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_GRUNT_MT_PYRE_3, HalunaStory_Ruins_Text_LeaderDefeat
	msgbox HalunaStory_Ruins_Text_LeaderAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_RUINS_GRUNT_1
	removeobject LOCALID_HALUNA_RUINS_GRUNT_2
	removeobject LOCALID_HALUNA_RUINS_LEADER
	removeobject LOCALID_HALUNA_RUINS_FLAG_1
	removeobject LOCALID_HALUNA_RUINS_FLAG_2
	setflag FLAG_HALUNA_RUINS_DONE
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Ruins_Text_Gone, MSGBOX_DEFAULT
	release
	end

HalunaStory_Ruins_Text_Grunt1Intro:
	.string "These ruins belong to Team Ebb now! Get\n"
	.string "lost!$"

HalunaStory_Ruins_Text_Grunt1Defeat:
	.string "Buried like the old ruins…$"

HalunaStory_Ruins_Text_Grunt1Post:
	.string "We're looking for something valuable.\n"
	.string "That's all I'm telling you!$"

HalunaStory_Ruins_Text_Grunt2Intro:
	.string "The ghosts here scare me. But you\n"
	.string "don't!$"

HalunaStory_Ruins_Text_Grunt2Defeat:
	.string "Boo… I give up!$"

HalunaStory_Ruins_Text_Grunt2Post:
	.string "Our squad leader is all the way in the\n"
	.string "back of the great hall.$"

HalunaStory_Ruins_Text_LeaderIntro:
	.string "At last! Here it is, in the wall: the TIDE\n"
	.string "STONE!\p"
	.string "With this stone, Captain GRAYWHALE can\n"
	.string "control the tides.\p"
	.string "And you want to stop us? We'll see\n"
	.string "about that!$"

HalunaStory_Ruins_Text_LeaderDefeat:
	.string "Whatever! I've got what I came for!$"

HalunaStory_Ruins_Text_LeaderAfter:
	.string "You won, but the stone is ours!\p"
	.string "We're taking it to Captain GRAYWHALE\n"
	.string "at our hideout on Sickle Isle. Good luck\l"
	.string "finding it!$"

HalunaStory_Ruins_Text_Gone:
	.string "Team Ebb escaped with the TIDE STONE!$"

HalunaStory_Lianendorf_Jonah::
	lock
	faceplayer
	goto_if_unset FLAG_HALUNA_RUINS_DONE, HalunaStory_Lianendorf_JonahWaiting
	msgbox HalunaStory_Lianendorf_Text_JonahChallenge, MSGBOX_DEFAULT
	switch VAR_HALUNA_STARTER
	case 0, HalunaStory_Lianendorf_JonahFire
	case 1, HalunaStory_Lianendorf_JonahWater
	goto HalunaStory_Lianendorf_JonahGrass

HalunaStory_Lianendorf_JonahFire::
	trainerbattle_no_intro TRAINER_BRENDAN_ROUTE_119_TORCHIC, HalunaStory_Lianendorf_Text_JonahDefeat
	goto HalunaStory_Lianendorf_JonahAfter

HalunaStory_Lianendorf_JonahWater::
	trainerbattle_no_intro TRAINER_BRENDAN_ROUTE_119_MUDKIP, HalunaStory_Lianendorf_Text_JonahDefeat
	goto HalunaStory_Lianendorf_JonahAfter

HalunaStory_Lianendorf_JonahGrass::
	trainerbattle_no_intro TRAINER_BRENDAN_ROUTE_119_TREECKO, HalunaStory_Lianendorf_Text_JonahDefeat
	goto HalunaStory_Lianendorf_JonahAfter

HalunaStory_Lianendorf_JonahAfter::
	msgbox HalunaStory_Lianendorf_Text_JonahAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_LIANENDORF_JONAH
	setflag FLAG_HALUNA_JONAH_3
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaStory_Lianendorf_JonahWaiting::
	msgbox HalunaStory_Lianendorf_Text_JonahWaiting, MSGBOX_DEFAULT
	release
	end

HalunaStory_Lianendorf_Text_JonahWaiting:
	.string "JONAH: {PLAYER}! I saw people in gray\n"
	.string "jackets. They went into the Jungle\l"
	.string "Ruins!\p"
	.string "The entrance is on Route 5. Be careful!$"

HalunaStory_Lianendorf_Text_JonahChallenge:
	.string "JONAH: Team Ebb stole a stone from the\n"
	.string "ruins? That's awful!\p"
	.string "Then we both have to get even\n"
	.string "stronger. Come on, a training battle!$"

HalunaStory_Lianendorf_Text_JonahDefeat:
	.string "You keep getting better, {PLAYER}!$"

HalunaStory_Lianendorf_Text_JonahAfter:
	.string "JONAH: I saw Team Ebb's boats. They\n"
	.string "were heading west, to Sickle Isle.\p"
	.string "I'll go on ahead. See you there!$"

@ ---------------------------------------------------------------- Kapitel 5: Versteck in der Salzhoehle / Sternhafen
HalunaStory_Sternhafen_Block::
	lockall
	msgbox HalunaStory_Sternhafen_Text_Block, MSGBOX_DEFAULT
	closemessage
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	releaseall
	end

HalunaStory_Sternhafen_Guard::
	msgbox HalunaStory_Sternhafen_Text_Block, MSGBOX_NPC
	end

HalunaStory_Hideout_Grunt1::
	trainerbattle_single TRAINER_GRUNT_AQUA_HIDEOUT_1, HalunaStory_Hideout_Text_Grunt1Intro, HalunaStory_Hideout_Text_GruntDefeat
	msgbox HalunaStory_Hideout_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Hideout_Grunt2::
	trainerbattle_single TRAINER_GRUNT_AQUA_HIDEOUT_2, HalunaStory_Hideout_Text_Grunt2Intro, HalunaStory_Hideout_Text_GruntDefeat
	msgbox HalunaStory_Hideout_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Hideout_Grunt3::
	trainerbattle_single TRAINER_GRUNT_AQUA_HIDEOUT_3, HalunaStory_Hideout_Text_Grunt3Intro, HalunaStory_Hideout_Text_GruntDefeat
	msgbox HalunaStory_Hideout_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Hideout_Marina::
	lock
	faceplayer
	msgbox HalunaStory_Hideout_Text_MarinaIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_SHELLY_SEAFLOOR_CAVERN, HalunaStory_Hideout_Text_MarinaDefeat
	msgbox HalunaStory_Hideout_Text_MarinaAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_HIDEOUT_MARINA
	setflag FLAG_HALUNA_MARINA_2
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaStory_Hideout_Grauwal::
	lock
	faceplayer
	msgbox HalunaStory_Hideout_Text_GrauwalIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_ARCHIE, HalunaStory_Hideout_Text_GrauwalDefeat
	msgbox HalunaStory_Hideout_Text_GrauwalAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_HIDEOUT_GRAUWAL
	removeobject LOCALID_HALUNA_HIDEOUT_GRUNT_3
	removeobject LOCALID_HALUNA_CHAMBER_FLAG_1
	removeobject LOCALID_HALUNA_CHAMBER_FLAG_2
	setflag FLAG_HALUNA_HIDEOUT_DONE
	setflag FLAG_HALUNA_MARINA_2
	setvar VAR_HALUNA_HIDEOUT, 1
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Hideout_Text_Gone, MSGBOX_DEFAULT
	release
	end

HalunaStory_Sternhafen_Text_Block:
	.string "EBB GRUNT: Nobody sails out of here!\n"
	.string "Our boats are blocking the harbor.\p"
	.string "Orders from Captain GRAYWHALE at our\n"
	.string "hideout in the Salt Cave!$"

HalunaStory_Hideout_Text_Grunt1Intro:
	.string "An intruder in the hideout! Alarm!\n"
	.string "Alarm!$"

HalunaStory_Hideout_Text_GruntDefeat:
	.string "The Captain won't like this…$"

HalunaStory_Hideout_Text_Grunt1Post:
	.string "We build dams from the salt here. With\n"
	.string "them we'll hold back the sea!$"

HalunaStory_Hideout_Text_Grunt2Intro:
	.string "You won't get past Admin MARINA!$"

HalunaStory_Hideout_Text_Grunt2Post:
	.string "The Admin is guarding the passage to\n"
	.string "the Crystal Chamber.$"

HalunaStory_Hideout_Text_Grunt3Intro:
	.string "Captain GRAYWHALE is waiting behind me.\n"
	.string "Not one step further!$"

HalunaStory_Hideout_Text_Grunt3Post:
	.string "The Captain already has the stone in\n"
	.string "his hand…$"

HalunaStory_Hideout_Text_MarinaIntro:
	.string "MARINA: You again.\p"
	.string "Captain GRAYWHALE is using the TIDE\n"
	.string "STONE right now. Then the sea will\l"
	.string "recede forever!\p"
	.string "This time I'll stop you!$"

HalunaStory_Hideout_Text_MarinaDefeat:
	.string "Lost again…$"

HalunaStory_Hideout_Text_MarinaAfter:
	.string "MARINA: Go ahead. The Captain will show\n"
	.string "you how strong the sea really is.$"

HalunaStory_Hideout_Text_GrauwalIntro:
	.string "GRAYWHALE: So you're the kid who keeps\n"
	.string "ruining my plans.\p"
	.string "I am Captain GRAYWHALE. For forty\n"
	.string "years I sailed the seas.\p"
	.string "The sea took everything from me. Now\n"
	.string "I'm taking land back!\p"
	.string "With the TIDE STONE I control the\n"
	.string "tides. Show me if you're stronger than\l"
	.string "the tides!$"

HalunaStory_Hideout_Text_GrauwalDefeat:
	.string "The tide… is coming back.$"

HalunaStory_Hideout_Text_GrauwalAfter:
	.string "GRAYWHALE: The stone doesn't answer\n"
	.string "me. It only obeys the guardians of the\l"
	.string "archipelago.\p"
	.string "Maybe… I never understood the sea.\p"
	.string "Team Ebb gives up. Our boats will leave\n"
	.string "Starhaven this very day.$"

HalunaStory_Hideout_Text_Gone:
	.string "Team Ebb has left the hideout. The\n"
	.string "harbor of Starhaven is open again!$"

HalunaStory_Sternhafen_Jonah::
	lock
	faceplayer
	goto_if_unset FLAG_HALUNA_HIDEOUT_DONE, HalunaStory_Sternhafen_JonahWaiting
	msgbox HalunaStory_Sternhafen_Text_JonahChallenge, MSGBOX_DEFAULT
	switch VAR_HALUNA_STARTER
	case 0, HalunaStory_Sternhafen_JonahFire
	case 1, HalunaStory_Sternhafen_JonahWater
	goto HalunaStory_Sternhafen_JonahGrass

HalunaStory_Sternhafen_JonahFire::
	trainerbattle_no_intro TRAINER_BRENDAN_RUSTBORO_TORCHIC, HalunaStory_Sternhafen_Text_JonahDefeat
	goto HalunaStory_Sternhafen_JonahAfter

HalunaStory_Sternhafen_JonahWater::
	trainerbattle_no_intro TRAINER_BRENDAN_RUSTBORO_MUDKIP, HalunaStory_Sternhafen_Text_JonahDefeat
	goto HalunaStory_Sternhafen_JonahAfter

HalunaStory_Sternhafen_JonahGrass::
	trainerbattle_no_intro TRAINER_BRENDAN_RUSTBORO_TREECKO, HalunaStory_Sternhafen_Text_JonahDefeat
	goto HalunaStory_Sternhafen_JonahAfter

HalunaStory_Sternhafen_JonahAfter::
	msgbox HalunaStory_Sternhafen_Text_JonahAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_STERNHAFEN_JONAH
	setflag FLAG_HALUNA_JONAH_4
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaStory_Sternhafen_JonahWaiting::
	msgbox HalunaStory_Sternhafen_Text_JonahWaiting, MSGBOX_DEFAULT
	release
	end

HalunaStory_Sternhafen_Text_JonahWaiting:
	.string "JONAH: {PLAYER}, you're here too! Team\n"
	.string "Ebb is blocking the harbor.\p"
	.string "Their hideout is supposed to be in the\n"
	.string "Salt Cave. The entrance is in the\l"
	.string "desert on Route 7.$"

HalunaStory_Sternhafen_Text_JonahChallenge:
	.string "JONAH: You beat Captain GRAYWHALE?\n"
	.string "You're incredible!\p"
	.string "Before you head to Sky Isle, I want to\n"
	.string "test myself one more time!$"

HalunaStory_Sternhafen_Text_JonahDefeat:
	.string "Wow… You're ready for the League!$"

HalunaStory_Sternhafen_Text_JonahAfter:
	.string "JONAH: Beyond Route 8 lies Sky Isle\n"
	.string "with the Summit League.\p"
	.string "I'll be training on the Sky Path. See\n"
	.string "you there, {PLAYER}!$"

@ ---------------------------------------------------------------- Kapitel 6: Himmelspfad
HalunaStory_Himmelspfad_Jonah::
	lockall
	@ started by stepping on a tile, not by talking: the trainer battle reveals VAR_LAST_TALKED
	setvar VAR_LAST_TALKED, LOCALID_HALUNA_HIMMELSPFAD_JONAH
	applymovement LOCALID_HALUNA_HIMMELSPFAD_JONAH, Common_Movement_FacePlayer
	waitmovement 0
	msgbox HalunaStory_Himmelspfad_Text_JonahChallenge, MSGBOX_DEFAULT
	switch VAR_HALUNA_STARTER
	case 0, HalunaStory_Himmelspfad_JonahFire
	case 1, HalunaStory_Himmelspfad_JonahWater
	goto HalunaStory_Himmelspfad_JonahGrass

HalunaStory_Himmelspfad_JonahFire::
	trainerbattle_no_intro TRAINER_BRENDAN_LILYCOVE_TORCHIC, HalunaStory_Himmelspfad_Text_JonahDefeat
	goto HalunaStory_Himmelspfad_JonahAfter

HalunaStory_Himmelspfad_JonahWater::
	trainerbattle_no_intro TRAINER_BRENDAN_LILYCOVE_MUDKIP, HalunaStory_Himmelspfad_Text_JonahDefeat
	goto HalunaStory_Himmelspfad_JonahAfter

HalunaStory_Himmelspfad_JonahGrass::
	trainerbattle_no_intro TRAINER_BRENDAN_LILYCOVE_TREECKO, HalunaStory_Himmelspfad_Text_JonahDefeat
	goto HalunaStory_Himmelspfad_JonahAfter

HalunaStory_Himmelspfad_JonahAfter::
	msgbox HalunaStory_Himmelspfad_Text_JonahAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_HIMMELSPFAD_JONAH
	setflag FLAG_HALUNA_JONAH_5
	setvar VAR_HALUNA_STORY, 3
	fadescreen FADE_FROM_BLACK
	releaseall
	end

HalunaStory_Himmelspfad_Text_JonahChallenge:
	.string "JONAH: There you are, {PLAYER}!\p"
	.string "We've traveled together since\n"
	.string "Shellcove. Every island, every trial,\l"
	.string "even Team Ebb…\p"
	.string "Before you enter the Summit League, I\n"
	.string "want to battle you one last time. With\l"
	.string "everything I've got!$"

HalunaStory_Himmelspfad_Text_JonahDefeat:
	.string "You're simply the best!$"

HalunaStory_Himmelspfad_Text_JonahAfter:
	.string "JONAH: I lost, but I'm proud of you.\p"
	.string "Now go to the Summit League and become\n"
	.string "CHAMPION of the Haluna Archipelago!\p"
	.string "I'll be waiting down in Shellcove,\n"
	.string "cheering you on!$"

@ ---------------------------------------------------------------- Post-Game: Sternenatoll
HalunaStory_Atoll_Grauwal::
	lock
	faceplayer
	goto_if_set FLAG_HALUNA_GRAUWAL_GIFT, HalunaStory_Atoll_GrauwalAfter
	msgbox HalunaStory_Atoll_Text_Grauwal, MSGBOX_DEFAULT
	giveitem ITEM_MASTER_BALL
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_HALUNA_GRAUWAL_GIFT
	msgbox HalunaStory_Atoll_Text_GrauwalGift, MSGBOX_DEFAULT
	msgbox HalunaStory_Atoll_Text_BrackHint, MSGBOX_DEFAULT
	release
	end

HalunaStory_Atoll_GrauwalAfter::
	goto_if_eq VAR_HALUNA_FLOOD, 0, HalunaStory_Atoll_GrauwalHint
	msgbox HalunaStory_Atoll_Text_GrauwalAfter, MSGBOX_DEFAULT
	release
	end

HalunaStory_Atoll_GrauwalHint::
	msgbox HalunaStory_Atoll_Text_BrackHint, MSGBOX_DEFAULT
	release
	end

HalunaStory_Atoll_Marina::
	lock
	faceplayer
	goto_if_ne VAR_HALUNA_LEGEND, 3, HalunaStory_Atoll_MarinaPlain
	goto_if_ne VAR_HALUNA_TREASURE, 0, HalunaStory_Atoll_MarinaHunt
	msgbox HalunaStory_Treasure_Text_MarinaStart, MSGBOX_DEFAULT
	setvar VAR_HALUNA_TREASURE, 1
	release
	end

HalunaStory_Atoll_MarinaHunt::
	goto_if_eq VAR_HALUNA_TREASURE, 4, HalunaStory_Atoll_MarinaPlain
	msgbox HalunaStory_Treasure_Text_MarinaHint, MSGBOX_DEFAULT
	release
	end

HalunaStory_Atoll_MarinaPlain::
	msgbox HalunaStory_Atoll_Text_Marina, MSGBOX_DEFAULT
	release
	end

HalunaStory_Atoll_Text_Grauwal:
	.string "GRAYWHALE: Ah, the new CHAMPION.\p"
	.string "I wanted to wrest land from the sea. In\n"
	.string "doing so, I nearly destroyed what\l"
	.string "makes the archipelago special.\p"
	.string "I'm sorry. Team Ebb is now helping to\n"
	.string "heal the coral reefs.\p"
	.string "Take this. You'll need it in the\n"
	.string "GUARDIAN SHRINE beyond the Primeval\l"
	.string "Forest.$"

HalunaStory_Atoll_Text_GrauwalGift:
	.string "GRAYWHALE: The four guardians have\n"
	.string "taken the TIDE STONE.\p"
	.string "If they deem you worthy, the sea will be\n"
	.string "calm forever.$"

HalunaStory_Atoll_Text_GrauwalAfter:
	.string "GRAYWHALE: The sea gives and the sea\n"
	.string "takes. Now I understand that.$"

HalunaStory_Atoll_Text_Marina:
	.string "MARINA: We've taken off our gray\n"
	.string "jackets. Now we plant coral instead of\l"
	.string "mining it.$"

@ ---------------------------------------------------------------- Kapitel 2: Palmenhain
HalunaStory_Palmenhain_Sailor::
	lock
	faceplayer
	goto_if_set FLAG_RECEIVED_HM_SURF, HalunaStory_Palmenhain_SailorAfter
	goto_if_set FLAG_HALUNA_REEF_CLEARED, HalunaStory_Palmenhain_SailorThanks
	msgbox HalunaStory_Palmenhain_Text_SailorHelp, MSGBOX_DEFAULT
	release
	end

HalunaStory_Palmenhain_SailorThanks::
	msgbox HalunaStory_Palmenhain_Text_SailorThanks, MSGBOX_DEFAULT
	setflag FLAG_RECEIVED_HM_SURF
	setvar VAR_0x8004, HALUNA_RIDE_WAILORD
	call Common_EventScript_HalunaRegisterRide
	msgbox HalunaStory_Palmenhain_Text_SailorSurf, MSGBOX_DEFAULT
	release
	end

HalunaStory_Palmenhain_SailorAfter::
	msgbox HalunaStory_Palmenhain_Text_SailorAfter, MSGBOX_DEFAULT
	release
	end

HalunaStory_Palmenhain_Text_SailorHelp:
	.string "Help! People in gray jackets are\n"
	.string "drilling over at the Coral Reef!\p"
	.string "They call themselves TEAM EBB. Can you\n"
	.string "stop them? The reef lies east of\l"
	.string "Shellcove.$"

HalunaStory_Palmenhain_Text_SailorThanks:
	.string "You drove off Team Ebb! The reef is\n"
	.string "saved!\p"
	.string "As thanks, let me introduce you to a\n"
	.string "friend who can cross the sea!$"

HalunaStory_Palmenhain_Text_SailorSurf:
	.string "My old friend WAILORD will carry you\n"
	.string "over the sea now. Just walk up to it!\p"
	.string "Route 2 leads east across the sea to\n"
	.string "Ember Isle!$"

HalunaStory_Palmenhain_Text_SailorAfter:
	.string "Safe travels to Ember Isle! Take care,\n"
	.string "Team Ebb is still out there.$"

HalunaStory_Palmenhain_Jonah::
	lock
	faceplayer
	goto_if_unset FLAG_HALUNA_REEF_CLEARED, HalunaStory_Palmenhain_JonahWaiting
	msgbox HalunaStory_Palmenhain_Text_JonahChallenge, MSGBOX_DEFAULT
	switch VAR_HALUNA_STARTER
	case 0, HalunaStory_Palmenhain_JonahFire
	case 1, HalunaStory_Palmenhain_JonahWater
	goto HalunaStory_Palmenhain_JonahGrass

HalunaStory_Palmenhain_JonahFire::
	trainerbattle_no_intro TRAINER_BRENDAN_ROUTE_110_TORCHIC, HalunaStory_Palmenhain_Text_JonahDefeat
	goto HalunaStory_Palmenhain_JonahAfter

HalunaStory_Palmenhain_JonahWater::
	trainerbattle_no_intro TRAINER_BRENDAN_ROUTE_110_MUDKIP, HalunaStory_Palmenhain_Text_JonahDefeat
	goto HalunaStory_Palmenhain_JonahAfter

HalunaStory_Palmenhain_JonahGrass::
	trainerbattle_no_intro TRAINER_BRENDAN_ROUTE_110_TREECKO, HalunaStory_Palmenhain_Text_JonahDefeat
	goto HalunaStory_Palmenhain_JonahAfter

HalunaStory_Palmenhain_JonahAfter::
	msgbox HalunaStory_Palmenhain_Text_JonahAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_PALMENHAIN_JONAH
	setflag FLAG_HALUNA_JONAH_2
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaStory_Palmenhain_JonahWaiting::
	msgbox HalunaStory_Palmenhain_Text_JonahWaiting, MSGBOX_DEFAULT
	release
	end

HalunaStory_Palmenhain_Text_JonahWaiting:
	.string "JONAH: {PLAYER}! Did you hear? A gang in\n"
	.string "gray jackets is drilling at the Coral\l"
	.string "Reef!\p"
	.string "I'll keep watch over Palmgrove. Can you\n"
	.string "go check it out?$"

HalunaStory_Palmenhain_Text_JonahChallenge:
	.string "JONAH: You chased Team Ebb off the\n"
	.string "reef? Amazing!\p"
	.string "My partner has gotten stronger too.\n"
	.string "Show me what you've got!$"

HalunaStory_Palmenhain_Text_JonahDefeat:
	.string "Again! You're really strong!$"

HalunaStory_Palmenhain_Text_JonahAfter:
	.string "JONAH: I'm heading to Ember Isle now.\n"
	.string "They say there are hot springs there!\p"
	.string "See you soon, {PLAYER}!$"
@ ---------------------------------------------------------------- Post-Game Kapitel 7-9: Die Sturmflut
@ Captain Brack refuses to give up. VAR_HALUNA_FLOOD: 0 Sturmfels, 1 Mondgrotte, 2 Glasstrand, 3 done.
@ FLAG_TEMP_1A hides a chapter's people, FLAG_TEMP_1B hides Kyogre (both set in the maps' OnTransition).
HalunaStory_HideChapter::
	setflag FLAG_TEMP_1A
	return

HalunaStory_HideKyogre::
	setflag FLAG_TEMP_1B
	return

@ The end of an act raises the level cap by 5 (GetPostgameLevelCap in src/caps.c).
HalunaStory_LevelCapUp::
	special HalunaBufferLevelCap
	playfanfare MUS_LEVEL_UP
	message HalunaStory_Text_LevelCapUp
	waitmessage
	waitfanfare
	waitbuttonpress
	closemessage
	return

HalunaStory_Text_LevelCapUp:
	.string "Your Pokémon can now grow up to\n"
	.string "level {STR_VAR_1}!$"

HalunaStory_Sturmfels_OnTransition::
	call_if_unset FLAG_IS_CHAMPION, HalunaStory_HideChapter
	call_if_ne VAR_HALUNA_FLOOD, 0, HalunaStory_HideChapter
	end

HalunaStory_Mondgrotte_OnTransition::
	call_if_ne VAR_HALUNA_FLOOD, 1, HalunaStory_HideChapter
	call HalunaStory_Mondgrotte_Guardian
	end

HalunaStory_Glasstrand_OnTransition::
	call_if_ne VAR_HALUNA_FLOOD, 2, HalunaStory_HideChapter
	call_if_lt VAR_HALUNA_FLOOD, 2, HalunaStory_HideKyogre
	call_if_set FLAG_HALUNA_MET_KYOGRE, HalunaStory_HideKyogre
	end

@ --- Kapitel 7: Sturmfels
HalunaStory_Storm_Grunt1::
	trainerbattle_single TRAINER_GRUNT_SEAFLOOR_CAVERN_1, HalunaStory_Storm_Text_Grunt1Intro, HalunaStory_Storm_Text_GruntDefeat
	msgbox HalunaStory_Storm_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Storm_Grunt2::
	trainerbattle_single TRAINER_GRUNT_SEAFLOOR_CAVERN_2, HalunaStory_Storm_Text_Grunt2Intro, HalunaStory_Storm_Text_GruntDefeat
	msgbox HalunaStory_Storm_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Storm_Brack::
	lock
	faceplayer
	msgbox HalunaStory_Storm_Text_BrackIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_MATT, HalunaStory_Storm_Text_BrackDefeat
	msgbox HalunaStory_Storm_Text_BrackAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_STORM_BRACK
	removeobject LOCALID_HALUNA_STORM_GRUNT_1
	removeobject LOCALID_HALUNA_STORM_GRUNT_2
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_FLOOD, 1
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Storm_Text_Gone, MSGBOX_DEFAULT
	call HalunaStory_LevelCapUp
	release
	end

HalunaStory_Storm_Text_Grunt1Intro:
	.string "Team Ebb gave up? Not us!\n"
	.string "We sail with Captain BRACK!$"

HalunaStory_Storm_Text_GruntDefeat:
	.string "The storm didn't help me at all…$"

HalunaStory_Storm_Text_Grunt1Post:
	.string "GRAYWHALE went soft. BRACK says the\n"
	.string "sea must be tamed, not loved!$"

HalunaStory_Storm_Text_Grunt2Intro:
	.string "Feel that wind? That's the power of\n"
	.string "the TIDE STONE shards!$"

HalunaStory_Storm_Text_Grunt2Post:
	.string "We chipped the shards off the stone\n"
	.string "before the guardians took it. Hehe!$"

HalunaStory_Storm_Text_BrackIntro:
	.string "BRACK: So the new CHAMPION comes to\n"
	.string "visit my little storm.\p"
	.string "I am Captain BRACK. I sailed under\n"
	.string "GRAYWHALE for twenty years.\p"
	.string "He gave up. I did not! With these\n"
	.string "TIDE STONE shards I call the storms.\p"
	.string "And soon I'll call something far\n"
	.string "bigger than a storm!$"

HalunaStory_Storm_Text_BrackDefeat:
	.string "Hmph. The wind has turned…\n"
	.string "for now.$"

HalunaStory_Storm_Text_BrackAfter:
	.string "BRACK: The shards are still too weak.\n"
	.string "They need the light of the full moon.\p"
	.string "Crew! Set sail for the Moon Grotto!$"

HalunaStory_Storm_Text_Gone:
	.string "Captain BRACK and his crew sailed off\n"
	.string "towards Pearlton and the Moon Grotto!$"

@ --- Kapitel 8: Mondgrotte
HalunaStory_Moon_Grunt1::
	trainerbattle_single TRAINER_GRUNT_SEAFLOOR_CAVERN_3, HalunaStory_Moon_Text_Grunt1Intro, HalunaStory_Moon_Text_GruntDefeat
	msgbox HalunaStory_Moon_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Moon_Grunt2::
	trainerbattle_single TRAINER_GRUNT_SEAFLOOR_CAVERN_4, HalunaStory_Moon_Text_Grunt2Intro, HalunaStory_Moon_Text_GruntDefeat
	msgbox HalunaStory_Moon_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Moon_Grunt3::
	trainerbattle_single TRAINER_GRUNT_SEAFLOOR_CAVERN_5, HalunaStory_Moon_Text_Grunt3Intro, HalunaStory_Moon_Text_GruntDefeat
	msgbox HalunaStory_Moon_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Moon_Marina::
	lock
	faceplayer
	goto_if_not_defeated TRAINER_GRUNT_SEAFLOOR_CAVERN_3, HalunaStory_Moon_MarinaWait
	goto_if_not_defeated TRAINER_GRUNT_SEAFLOOR_CAVERN_4, HalunaStory_Moon_MarinaWait
	goto_if_not_defeated TRAINER_GRUNT_SEAFLOOR_CAVERN_5, HalunaStory_Moon_MarinaWait
	msgbox HalunaStory_Moon_Text_MarinaDone, MSGBOX_DEFAULT
	special HealPlayerParty
	msgbox HalunaStory_Moon_Text_MarinaHeal, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_MOON_MARINA
	removeobject LOCALID_HALUNA_MOON_GRUNT_1
	removeobject LOCALID_HALUNA_MOON_GRUNT_2
	removeobject LOCALID_HALUNA_MOON_GRUNT_3
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_FLOOD, 2
	fadescreen FADE_FROM_BLACK
	call HalunaStory_LevelCapUp
	release
	end

HalunaStory_Moon_MarinaWait::
	msgbox HalunaStory_Moon_Text_MarinaWait, MSGBOX_DEFAULT
	release
	end

HalunaStory_Moon_Text_Grunt1Intro:
	.string "The Captain is busy at the moon lake.\n"
	.string "No visitors!$"

HalunaStory_Moon_Text_GruntDefeat:
	.string "Not even the moon is on our side…$"

HalunaStory_Moon_Text_Grunt1Post:
	.string "At full moon the shards drink up the\n"
	.string "moonlight. Then they glow blue!$"

HalunaStory_Moon_Text_Grunt2Intro:
	.string "You beat us at Stormrock? That was\n"
	.string "just a little drizzle!$"

HalunaStory_Moon_Text_Grunt2Post:
	.string "The Clefairy ran away when we came.\n"
	.string "I kind of feel bad about it…$"

HalunaStory_Moon_Text_Grunt3Intro:
	.string "The shards are almost full!\n"
	.string "You're too late, CHAMPION!$"

HalunaStory_Moon_Text_Grunt3Post:
	.string "Something sleeps in the lagoon at\n"
	.string "Glass Beach. Something ancient…$"

HalunaStory_Moon_Text_MarinaWait:
	.string "MARINA: {PLAYER}! I followed BRACK's\n"
	.string "boats here.\p"
	.string "Three of his crew are still in the\n"
	.string "grotto. I can't battle them all alone.\p"
	.string "Please drive them out. Then come back\n"
	.string "to me!$"

HalunaStory_Moon_Text_MarinaDone:
	.string "MARINA: You did it! But we're too\n"
	.string "late… BRACK already left.\p"
	.string "The shards soaked up the moonlight.\n"
	.string "He wants to use them at Glass Beach.\p"
	.string "An ancient Pokémon of the sea sleeps\n"
	.string "in the warm lagoon there.\p"
	.string "If BRACK wakes it in anger, a flood\n"
	.string "will swallow the islands!\p"
	.string "Here, let me look after your Pokémon\n"
	.string "first.$"

HalunaStory_Moon_Text_MarinaHeal:
	.string "Your Pokémon are fully healed!\p"
	.string "MARINA: Glass Beach lies south of\n"
	.string "Route 2. I'll tell the Captain.\l"
	.string "Hurry, {PLAYER}!$"

@ --- Kapitel 9: Glasstrand
HalunaStory_Glass_Grunt1::
	trainerbattle_single TRAINER_GRUNT_WEATHER_INST_1, HalunaStory_Glass_Text_Grunt1Intro, HalunaStory_Glass_Text_GruntDefeat
	msgbox HalunaStory_Glass_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Glass_Grunt2::
	trainerbattle_single TRAINER_GRUNT_WEATHER_INST_2, HalunaStory_Glass_Text_Grunt2Intro, HalunaStory_Glass_Text_GruntDefeat
	msgbox HalunaStory_Glass_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HalunaStory_Glass_Brack::
	lock
	faceplayer
	msgbox HalunaStory_Glass_Text_BrackIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_TABITHA_MOSSDEEP, HalunaStory_Glass_Text_BrackDefeat
	msgbox HalunaStory_Glass_Text_BrackAfter, MSGBOX_DEFAULT
	closemessage
	waitse
	playmoncry SPECIES_KYOGRE, CRY_MODE_ENCOUNTER
	waitmoncry
	msgbox HalunaStory_Glass_Text_Stirs, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_GLASS_BRACK
	removeobject LOCALID_HALUNA_GLASS_GRUNT_1
	removeobject LOCALID_HALUNA_GLASS_GRUNT_2
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_FLOOD, 3
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Glass_Text_Graywhale, MSGBOX_DEFAULT
	giveitem ITEM_BLUE_ORB
	setflag FLAG_HALUNA_BLUE_ORB
	msgbox HalunaStory_Glass_Text_GraywhaleAfter, MSGBOX_DEFAULT
	call HalunaStory_LevelCapUp
	release
	end

HalunaStory_Glass_Kyogre::
	lock
	goto_if_lt VAR_HALUNA_FLOOD, 3, HalunaStory_Glass_KyogreSleeps
	waitse
	playmoncry SPECIES_KYOGRE, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_KYOGRE, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Glass_KyogreStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Glass_KyogreStay
	setflag FLAG_HALUNA_MET_KYOGRE
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Glass_KyogreStay::
	release
	end

HalunaStory_Glass_KyogreSleeps::
	msgbox HalunaStory_Glass_Text_KyogreSleeps, MSGBOX_DEFAULT
	release
	end

HalunaStory_Glass_Text_Grunt1Intro:
	.string "The Captain is about to wake it up!\n"
	.string "Stay back!$"

HalunaStory_Glass_Text_GruntDefeat:
	.string "This is the end of Team Ebb…$"

HalunaStory_Glass_Text_Grunt1Post:
	.string "Maybe GRAYWHALE was right after all…$"

HalunaStory_Glass_Text_Grunt2Intro:
	.string "One more step and you'll be swimming\n"
	.string "home, CHAMPION!$"

HalunaStory_Glass_Text_Grunt2Post:
	.string "The ash in my eyes… I mean, I'm not\n"
	.string "crying!$"

HalunaStory_Glass_Text_KyogreSleeps:
	.string "A gigantic Pokémon is sleeping deep in\n"
	.string "the warm lagoon…$"

HalunaStory_Glass_Text_BrackIntro:
	.string "BRACK: Look, CHAMPION! The ancient\n"
	.string "ruler of the sea sleeps right there.\p"
	.string "The moon-charged shards will wake it.\n"
	.string "Then it will obey me alone!\p"
	.string "The seas will rise or fall as I\n"
	.string "command. No more storms, no more\l"
	.string "sunken ships!\p"
	.string "I won't let you stop me now!$"

HalunaStory_Glass_Text_BrackDefeat:
	.string "The shards… they're slipping away!$"

HalunaStory_Glass_Text_BrackAfter:
	.string "BRACK: No… The shards are flying into\n"
	.string "the lagoon on their own!$"

HalunaStory_Glass_Text_Stirs:
	.string "The water of the lagoon begins to\n"
	.string "swirl… Something is waking up!$"

HalunaStory_Glass_Text_Graywhale:
	.string "Captain GRAYWHALE's boat lands on the\n"
	.string "beach. His crew leads BRACK away.\p"
	.string "GRAYWHALE: BRACK was my best sailor.\n"
	.string "I taught him to fight the sea.\p"
	.string "That was my mistake, not his. We'll\n"
	.string "plant coral together from now on.\p"
	.string "The shards fused into this orb. It\n"
	.string "belongs to the one the sea trusts.$"

HalunaStory_Glass_Text_GraywhaleAfter:
	.string "GRAYWHALE: The ancient one in the\n"
	.string "lagoon is awake, but calm.\p"
	.string "Go to it, CHAMPION. If you hold the\n"
	.string "BLUE ORB, it may remember its true\l"
	.string "strength.$"

HalunaStory_Atoll_Text_BrackHint:
	.string "GRAYWHALE: One more thing. Not all of\n"
	.string "my crew gave up.\p"
	.string "Captain BRACK chipped shards off the\n"
	.string "TIDE STONE and sailed away.\p"
	.string "Storms have been raging over Stormrock\n"
	.string "ever since. South of Route 2, past\l"
	.string "Route 11. Please stop him!$"
@ ---------------------------------------------------------------- Post-Game Kapitel 10-12: Risse im Himmel
@ Rifts open over the islands. VAR_HALUNA_RIFT: 0 Jonah in Muschelbucht, 1 Bluetenhain, 2 Urzeitwald, 3 Sternenatoll, 4 done.
@ FLAG_TEMP_1C hides a chapter's people, FLAG_TEMP_1D its Ultra Beast (set from the maps' OnTransition).
HalunaStory_HideRiftPeople::
	setflag FLAG_TEMP_1C
	return

HalunaStory_HideRiftBeast::
	setflag FLAG_TEMP_1D
	return

HalunaStory_Rift_BeastStay::
	release
	end

HalunaStory_Muschelbucht_Rift::
	call_if_ne VAR_HALUNA_FLOOD, 3, HalunaStory_HideRiftPeople
	call_if_ne VAR_HALUNA_RIFT, 0, HalunaStory_HideRiftPeople
	return

HalunaStory_Bluetenhain_Rift::
	call_if_ne VAR_HALUNA_RIFT, 1, HalunaStory_HideRiftPeople
	call_if_lt VAR_HALUNA_RIFT, 2, HalunaStory_HideRiftBeast
	call_if_set FLAG_HALUNA_MET_NIHILEGO, HalunaStory_HideRiftBeast
	return

HalunaStory_Urzeitwald_Rift::
	call_if_ne VAR_HALUNA_RIFT, 2, HalunaStory_HideRiftPeople
	call_if_lt VAR_HALUNA_RIFT, 3, HalunaStory_HideRiftBeast
	call_if_set FLAG_HALUNA_MET_BUZZWOLE, HalunaStory_HideRiftBeast
	return

HalunaStory_Sternenatoll_Rift::
	call_if_ne VAR_HALUNA_RIFT, 3, HalunaStory_HideRiftPeople
	call_if_lt VAR_HALUNA_RIFT, 4, HalunaStory_HideRiftBeast
	call_if_set FLAG_HALUNA_MET_CELESTEELA, HalunaStory_HideRiftBeast
	return

HalunaStory_Urzeitwald_OnTransition::
	call HalunaStory_Urzeitwald_Rift
	end

@ --- Muschelbucht: Jonah is back
HalunaStory_Rift_JonahHome::
	lock
	faceplayer
	msgbox HalunaStory_Rift_Text_JonahHome, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_RIFT_JONAH_HOME
	setflag FLAG_TEMP_1C
	setvar VAR_HALUNA_RIFT, 1
	fadescreen FADE_FROM_BLACK
	release
	end

@ --- Kapitel 10: Bluetenhain
HalunaStory_Rift_Nova1::
	lock
	faceplayer
	msgbox HalunaStory_Rift_Text_Nova1Intro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_MAXIE_MT_CHIMNEY, HalunaStory_Rift_Text_Nova1Defeat
	msgbox HalunaStory_Rift_Text_Nova1After, MSGBOX_DEFAULT
	giveitem ITEM_BEAST_BALL, 5
	msgbox HalunaStory_Rift_Text_Nova1Balls, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_RIFT_NOVA_1
	setflag FLAG_TEMP_1C
	setvar VAR_HALUNA_RIFT, 2
	clearflag FLAG_TEMP_1D
	addobject LOCALID_HALUNA_RIFT_NIHILEGO
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Rift_Text_Nihilego, MSGBOX_DEFAULT
	release
	end

@ --- Kapitel 11: Urzeitwald
HalunaStory_Rift_JonahForest::
	lock
	faceplayer
	msgbox HalunaStory_Rift_Text_JonahForest, MSGBOX_DEFAULT
	switch VAR_HALUNA_STARTER
	case 0, HalunaStory_Rift_JonahFire
	case 1, HalunaStory_Rift_JonahWater
	goto HalunaStory_Rift_JonahGrass

HalunaStory_Rift_JonahFire::
	trainerbattle_no_intro TRAINER_MAY_LILYCOVE_TORCHIC, HalunaStory_Rift_Text_JonahDefeat
	goto HalunaStory_Rift_JonahAfter

HalunaStory_Rift_JonahWater::
	trainerbattle_no_intro TRAINER_MAY_LILYCOVE_MUDKIP, HalunaStory_Rift_Text_JonahDefeat
	goto HalunaStory_Rift_JonahAfter

HalunaStory_Rift_JonahGrass::
	trainerbattle_no_intro TRAINER_MAY_LILYCOVE_TREECKO, HalunaStory_Rift_Text_JonahDefeat
	goto HalunaStory_Rift_JonahAfter

HalunaStory_Rift_JonahAfter::
	msgbox HalunaStory_Rift_Text_JonahAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_RIFT_JONAH_FOREST
	setflag FLAG_TEMP_1C
	setvar VAR_HALUNA_RIFT, 3
	clearflag FLAG_TEMP_1D
	addobject LOCALID_HALUNA_RIFT_BUZZWOLE
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Rift_Text_Buzzwole, MSGBOX_DEFAULT
	release
	end

@ --- Kapitel 12: Sternenatoll
HalunaStory_Rift_Nova2::
	lock
	faceplayer
	msgbox HalunaStory_Rift_Text_Nova2Intro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_MAXIE_MOSSDEEP, HalunaStory_Rift_Text_Nova2Defeat
	msgbox HalunaStory_Rift_Text_Nova2After, MSGBOX_DEFAULT
	giveitem ITEM_ABILITY_PATCH
	msgbox HalunaStory_Rift_Text_Nova2Bye, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_RIFT_NOVA_2
	setflag FLAG_TEMP_1C
	setvar VAR_HALUNA_RIFT, 4
	clearflag FLAG_TEMP_1D
	addobject LOCALID_HALUNA_RIFT_CELESTEELA
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Rift_Text_Celesteela, MSGBOX_DEFAULT
	call HalunaStory_LevelCapUp
	release
	end

HalunaStory_Rift_Nihilego::
	lock
	waitse
	playmoncry SPECIES_NIHILEGO, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_NIHILEGO, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Rift_BeastStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Rift_BeastStay
	setflag FLAG_HALUNA_MET_NIHILEGO
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Rift_Buzzwole::
	lock
	waitse
	playmoncry SPECIES_BUZZWOLE, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_BUZZWOLE, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Rift_BeastStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Rift_BeastStay
	setflag FLAG_HALUNA_MET_BUZZWOLE
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Rift_Celesteela::
	lock
	waitse
	playmoncry SPECIES_CELESTEELA, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_CELESTEELA, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Rift_BeastStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Rift_BeastStay
	setflag FLAG_HALUNA_MET_CELESTEELA
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Rift_Text_JonahHome:
	.string "JONAH: {PLAYER}! I heard you calmed\n"
	.string "the ancient one at Glass Beach.\l"
	.string "Amazing!\p"
	.string "But something strange is going on.\n"
	.string "Last night the sky over Bloomgrove\l"
	.string "cracked open like glass!\p"
	.string "The flowers there wilted overnight.\n"
	.string "A woman in a silver coat is looking\l"
	.string "into it.\p"
	.string "Bloomgrove is north of Route 10,\n"
	.string "past Route 6. Let's find out what's\l"
	.string "happening!$"

HalunaStory_Rift_Text_Nova1Intro:
	.string "NOVA: You must be the CHAMPION. I am\n"
	.string "NOVA of the RIFT WATCH.\p"
	.string "We guard the borders between worlds.\n"
	.string "Here, a rift tore open last night.\p"
	.string "Something came through. A creature\n"
	.string "from beyond the sky.\p"
	.string "Before I let you near it, show me\n"
	.string "your strength!$"

HalunaStory_Rift_Text_Nova1Defeat:
	.string "Your bond with your Pokémon… it's\n"
	.string "stronger than any rift.$"

HalunaStory_Rift_Text_Nova1After:
	.string "NOVA: The creatures from the rifts are\n"
	.string "called ULTRA BEASTS.\p"
	.string "They are lost and scared in our world.\n"
	.string "Normal Poké Balls barely hold them.\p"
	.string "Take these. They were made just for\n"
	.string "them.$"

HalunaStory_Rift_Text_Nova1Balls:
	.string "NOVA: More rifts are opening. I'll\n"
	.string "follow their light.\p"
	.string "Look after the creature here,\n"
	.string "CHAMPION!$"

HalunaStory_Rift_Text_Nihilego:
	.string "A glassy creature floats over the\n"
	.string "wilted flowers…$"

HalunaStory_Rift_Text_JonahForest:
	.string "JONAH: {PLAYER}! I saw a flash over\n"
	.string "the Primeval Forest and ran here!\p"
	.string "Something huge is sitting in the\n"
	.string "clearing. It's flexing at the trees!\p"
	.string "But first… you're the CHAMPION now,\n"
	.string "and I've trained every single day.\p"
	.string "Battle me! I want to know how far\n"
	.string "I've come!$"

HalunaStory_Rift_Text_JonahDefeat:
	.string "Still not enough… but so close!$"

HalunaStory_Rift_Text_JonahAfter:
	.string "JONAH: That was my best battle ever!\n"
	.string "Thanks, {PLAYER}.\p"
	.string "Look, the creature in the clearing\n"
	.string "noticed us! It's all yours.\p"
	.string "NOVA asked me to tell you: the last\n"
	.string "and biggest rift opens over Star\l"
	.string "Atoll!$"

HalunaStory_Rift_Text_Buzzwole:
	.string "A gigantic, muscular creature is\n"
	.string "posing in the clearing!$"

HalunaStory_Rift_Text_Nova2Intro:
	.string "NOVA: You came, CHAMPION.\p"
	.string "Look up. The biggest rift of all is\n"
	.string "opening over the atoll.\p"
	.string "What comes through could fly between\n"
	.string "the stars. I must be sure you can\l"
	.string "face it.\p"
	.string "This time I hold nothing back!$"

HalunaStory_Rift_Text_Nova2Defeat:
	.string "No doubt left. You are ready.$"

HalunaStory_Rift_Text_Nova2After:
	.string "NOVA: The RIFT WATCH thanks you,\n"
	.string "CHAMPION.\p"
	.string "Take this. It awakens a Pokémon's\n"
	.string "rarest talent.$"

HalunaStory_Rift_Text_Nova2Bye:
	.string "NOVA: Once the last creature is safe,\n"
	.string "the rifts will close.\p"
	.string "But the rifts shook more than the sky.\n"
	.string "Deep under the Ember Crater, something\l"
	.string "huge has begun to stir.\p"
	.string "The Island King of Ember Isle is\n"
	.string "already on his way there.\p"
	.string "Perhaps we'll meet again… in another\n"
	.string "world.$"

HalunaStory_Rift_Text_Celesteela:
	.string "With a roar like a rocket, a towering\n"
	.string "creature lands by the lagoon!$"
@ ---------------------------------------------------------------- Post-Game Kapitel 13-15: Himmel, Meer und Erde
@ After the rifts, Groudon stirs and Rayquaza comes down. VAR_HALUNA_LEGEND: 0 Glutkrater, 1 Himmelspfad,
@ 2 Perlenhalle, 3 done. FLAG_TEMP_1A hides the chapter's person, FLAG_TEMP_1B the legendary (maps' OnTransition).
HalunaStory_HideLegendPerson::
	setflag FLAG_TEMP_1A
	return

HalunaStory_HideLegendMon::
	setflag FLAG_TEMP_1B
	return

HalunaStory_Glutkrater_OnTransition::
	call_if_ne VAR_HALUNA_RIFT, 4, HalunaStory_HideLegendPerson
	call_if_ne VAR_HALUNA_LEGEND, 0, HalunaStory_HideLegendPerson
	call_if_lt VAR_HALUNA_LEGEND, 1, HalunaStory_HideLegendMon
	call_if_set FLAG_HALUNA_MET_GROUDON, HalunaStory_HideLegendMon
	end

HalunaStory_Himmelspfad_OnTransition::
	call_if_ne VAR_HALUNA_LEGEND, 1, HalunaStory_HideLegendPerson
	call_if_lt VAR_HALUNA_LEGEND, 2, HalunaStory_HideLegendMon
	special HalunaRide_SyncRayquaza   @ it comes back until it is caught
	call_if_set FLAG_HALUNA_RIDE_RAYQUAZA, HalunaStory_HideLegendMon
	end

HalunaStory_Perlenhalle_OnTransition::
	call_if_ne VAR_HALUNA_LEGEND, 2, HalunaStory_HideLegendPerson
	end

HalunaStory_Legend_Helios::
	lock
	faceplayer
	msgbox HalunaStory_Legend_Text_HeliosIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_FLANNERY_2, HalunaStory_Legend_Text_HeliosDefeat
	msgbox HalunaStory_Legend_Text_HeliosAfter, MSGBOX_DEFAULT
	giveitem ITEM_RED_ORB
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_LEGEND_HELIOS
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_LEGEND, 1
	clearflag FLAG_TEMP_1B
	addobject LOCALID_HALUNA_LEGEND_GROUDON
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Legend_Text_HeliosAppears, MSGBOX_DEFAULT
	release
	end

HalunaStory_Legend_Draco::
	lock
	faceplayer
	msgbox HalunaStory_Legend_Text_DracoIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_WALLY_VR_1, HalunaStory_Legend_Text_DracoDefeat
	msgbox HalunaStory_Legend_Text_DracoAfter, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_LEGEND_DRACO
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_LEGEND, 2
	clearflag FLAG_TEMP_1B
	addobject LOCALID_HALUNA_LEGEND_RAYQUAZA
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Legend_Text_DracoAppears, MSGBOX_DEFAULT
	release
	end

HalunaStory_Legend_Aurelia::
	lock
	faceplayer
	msgbox HalunaStory_Legend_Text_AureliaIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_STEVEN, HalunaStory_Legend_Text_AureliaDefeat
	msgbox HalunaStory_Legend_Text_AureliaAfter, MSGBOX_DEFAULT
	giveitem ITEM_GOLD_BOTTLE_CAP
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_LEGEND_AURELIA
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_LEGEND, 3
	fadescreen FADE_FROM_BLACK
	call HalunaStory_LevelCapUp
	release
	end

HalunaStory_Legend_Groudon::
	lock
	waitse
	playmoncry SPECIES_GROUDON, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_GROUDON, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Rift_BeastStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Rift_BeastStay
	setflag FLAG_HALUNA_MET_GROUDON
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Legend_Rayquaza::
	lock
	waitse
	playmoncry SPECIES_RAYQUAZA, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_RAYQUAZA, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Rift_BeastStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Rift_BeastStay
	setflag FLAG_HALUNA_MET_RAYQUAZA
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, HalunaStory_Legend_RayquazaCaught
	msgbox HalunaStory_Legend_Text_RayquazaFlees, MSGBOX_DEFAULT
	closemessage
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Legend_RayquazaCaught:
	fadescreenswapbuffers FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreenswapbuffers FADE_FROM_BLACK
	msgbox HalunaStory_Legend_Text_RayquazaCaught, MSGBOX_DEFAULT
	setflag FLAG_HALUNA_RIDE_RAYQUAZA
	setvar VAR_0x8004, HALUNA_RIDE_RAYQUAZA
	call Common_EventScript_HalunaRegisterRide
	release
	end

HalunaStory_Legend_Text_HeliosIntro:
	.string "HELIOS: CHAMPION! Good, you came.\p"
	.string "Since the ancient one woke in the sea,\n"
	.string "the crater has been boiling.\p"
	.string "The ruler of the land is waking up\n"
	.string "down there. It feels its old rival.\p"
	.string "Before I let you face it, I want to\n"
	.string "feel your fire myself. Island King\l"
	.string "HELIOS, at full strength!$"

HalunaStory_Legend_Text_HeliosDefeat:
	.string "Your fire burns hotter than lava!$"

HalunaStory_Legend_Text_HeliosAfter:
	.string "HELIOS: The kings of Ember Isle kept\n"
	.string "this orb for generations.\p"
	.string "It answers the ruler of the land.\n"
	.string "Now it belongs to you.$"

HalunaStory_Legend_Text_HeliosAppears:
	.string "The ground shakes! A colossal Pokémon\n"
	.string "rises out of the glowing rock!$"

HalunaStory_Legend_Text_DracoIntro:
	.string "DRACO: So you calmed the sea and the\n"
	.string "land. But the sky has noticed.\p"
	.string "When sea and land wake together, the\n"
	.string "ruler of the sky comes down to judge.\p"
	.string "It is circling above the Sky Path\n"
	.string "right now.\p"
	.string "Only a trainer who can master dragons\n"
	.string "may stand before it. Show me!$"

HalunaStory_Legend_Text_DracoDefeat:
	.string "Hah! Even my dragons bow to you.$"

HalunaStory_Legend_Text_DracoAfter:
	.string "DRACO: Go up to the summit. The sky\n"
	.string "is waiting for you.$"

HalunaStory_Legend_Text_DracoAppears:
	.string "With a mighty roar, a long green\n"
	.string "dragon descends from the clouds!$"

HalunaStory_Legend_Text_AureliaIntro:
	.string "AURELIA: Welcome to the Pearl Hall,\n"
	.string "CHAMPION.\p"
	.string "The sea, the land and the sky are at\n"
	.string "peace again. The guardians watch over\l"
	.string "the islands, and the rifts are closed.\p"
	.string "The old legends of Haluna told of a\n"
	.string "trainer who would bring all of this\l"
	.string "into balance.\p"
	.string "I always thought it was just a story.\n"
	.string "One last battle, CHAMPION. Champion\l"
	.string "against Champion!$"

HalunaStory_Legend_Text_AureliaDefeat:
	.string "The legend was true after all.$"

HalunaStory_Legend_Text_AureliaAfter:
	.string "AURELIA: The archipelago is in good\n"
	.string "hands. Take this as a sign of my\l"
	.string "respect.\p"
	.string "Oh, and MARINA on Star Atoll was\n"
	.string "looking for you. Something about an\l"
	.string "old map…$"
@ ---------------------------------------------------------------- Post-Game Kapitel 16-18: Die Schatzkarte
@ Graywhale's old treasure map in three pieces. VAR_HALUNA_TREASURE: 0 Marina, 1 Duenenposten, 2 Lianendorf,
@ 3 Kristallkammer, 4 done. FLAG_TEMP_1A hides the chapter's person, FLAG_TEMP_1B Diancie (maps' OnTransition).
HalunaStory_HideTreasurePerson::
	setflag FLAG_TEMP_1A
	return

HalunaStory_HideTreasureMon::
	setflag FLAG_TEMP_1B
	return

HalunaStory_Duenenposten_Treasure::
	call_if_ne VAR_HALUNA_TREASURE, 1, HalunaStory_HideTreasurePerson
	return

HalunaStory_Lianendorf_Treasure::
	call_if_ne VAR_HALUNA_TREASURE, 2, HalunaStory_HideTreasurePerson
	return

HalunaStory_Kammer_OnTransition::
	call_if_ne VAR_HALUNA_TREASURE, 3, HalunaStory_HideTreasurePerson
	call_if_lt VAR_HALUNA_TREASURE, 4, HalunaStory_HideTreasureMon
	call_if_set FLAG_HALUNA_MET_DIANCIE, HalunaStory_HideTreasureMon
	end

HalunaStory_Treasure_Silas1::
	lock
	faceplayer
	msgbox HalunaStory_Treasure_Text_Silas1Intro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_WALLY_VR_2, HalunaStory_Treasure_Text_Silas1Defeat
	msgbox HalunaStory_Treasure_Text_Silas1After, MSGBOX_DEFAULT
	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaStory_Treasure_Text_Silas1Piece, MSGBOX_DEFAULT
	waitfanfare
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_TREASURE_SILAS_1
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_TREASURE, 2
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaStory_Treasure_Flora::
	lock
	faceplayer
	msgbox HalunaStory_Treasure_Text_FloraIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_WATTSON_2, HalunaStory_Treasure_Text_FloraDefeat
	msgbox HalunaStory_Treasure_Text_FloraAfter, MSGBOX_DEFAULT
	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaStory_Treasure_Text_FloraPiece, MSGBOX_DEFAULT
	waitfanfare
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_TREASURE_FLORA
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_TREASURE, 3
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaStory_Treasure_Silas2::
	lock
	faceplayer
	msgbox HalunaStory_Treasure_Text_Silas2Intro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_WALLY_VR_3, HalunaStory_Treasure_Text_Silas2Defeat
	msgbox HalunaStory_Treasure_Text_Silas2After, MSGBOX_DEFAULT
	giveitem ITEM_DIANCITE
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_TREASURE_SILAS_2
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_TREASURE, 4
	clearflag FLAG_TEMP_1B
	addobject LOCALID_HALUNA_TREASURE_DIANCIE
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Treasure_Text_Silas2Appears, MSGBOX_DEFAULT
	call HalunaStory_LevelCapUp
	release
	end

HalunaStory_Treasure_Diancie::
	lock
	waitse
	playmoncry SPECIES_DIANCIE, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_DIANCIE, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Rift_BeastStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Rift_BeastStay
	setflag FLAG_HALUNA_MET_DIANCIE
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Treasure_Text_MarinaStart:
	.string "MARINA: {PLAYER}! I heard you even\n"
	.string "beat AURELIA. You're the right one!\p"
	.string "While cleaning the Captain's old ship,\n"
	.string "I found this: a treasure map!\p"
	.string "It leads to the CRYSTAL HEART, a\n"
	.string "treasure deep in the Salt Cave.\p"
	.string "But the map was torn into three\n"
	.string "pieces. This is only the first one.\p"
	.string "A treasure hunter called SILAS bought\n"
	.string "the second piece. He's digging in\l"
	.string "Dune Post right now.\p"
	.string "Find the other pieces before he does!$"

HalunaStory_Treasure_Text_MarinaHint:
	.string "MARINA: How is the treasure hunt\n"
	.string "going? The Captain is so curious!$"

HalunaStory_Treasure_Text_Silas1Intro:
	.string "SILAS: Huh? Another treasure hunter?\p"
	.string "I'm SILAS. I've dug up ruins on every\n"
	.string "island of the archipelago.\p"
	.string "You have the first map piece? And I\n"
	.string "have the second. Let's battle for it!\l"
	.string "Winner takes both!$"

HalunaStory_Treasure_Text_Silas1Defeat:
	.string "Buried by my own sandstorm…$"

HalunaStory_Treasure_Text_Silas1After:
	.string "SILAS: A deal is a deal. Here's my\n"
	.string "piece of the map.\p"
	.string "The third piece is kept by the Island\n"
	.string "Queen of Vineville. She'll never give\l"
	.string "it to me…\p"
	.string "But I'm not giving up! See you at the\n"
	.string "treasure, rival!$"

HalunaStory_Treasure_Text_Silas1Piece:
	.string "{PLAYER} received the second\n"
	.string "map piece!$"

HalunaStory_Treasure_Text_FloraIntro:
	.string "FLORA: You're looking for the CRYSTAL\n"
	.string "HEART too?\p"
	.string "My grandmother hid the last map piece\n"
	.string "in the roots of the oldest tree.\p"
	.string "The treasure is no gold. It's a living\n"
	.string "being that must be protected.\p"
	.string "I'll only give the piece to someone\n"
	.string "whose heart is as strong as a jungle\l"
	.string "tree. Show me!$"

HalunaStory_Treasure_Text_FloraDefeat:
	.string "Your roots run deep, CHAMPION.$"

HalunaStory_Treasure_Text_FloraAfter:
	.string "FLORA: Take the last piece. With all\n"
	.string "three, the way is clear: the Crystal\l"
	.string "Chamber of the Salt Cave.\p"
	.string "But hurry. A man with a shovel ran\n"
	.string "past here this morning…$"

HalunaStory_Treasure_Text_FloraPiece:
	.string "{PLAYER} received the third\n"
	.string "map piece!\p"
	.string "The map is complete!$"

HalunaStory_Treasure_Text_Silas2Intro:
	.string "SILAS: So you came after all!\p"
	.string "I didn't need the map. I just dug\n"
	.string "until I hit crystal!\p"
	.string "Something is glowing behind this wall.\n"
	.string "The CRYSTAL HEART!\p"
	.string "One last battle, rival. Whoever wins\n"
	.string "gets to see it first!$"

HalunaStory_Treasure_Text_Silas2Defeat:
	.string "My shovel… is shaking.$"

HalunaStory_Treasure_Text_Silas2After:
	.string "SILAS: You win. And to be honest…\p"
	.string "When I saw the glow, I knew it's no\n"
	.string "treasure to sell.\p"
	.string "I found this stone in the crystal.\n"
	.string "I think it belongs with the heart.\l"
	.string "Take it.\p"
	.string "Oh, and the six Island Kings are\n"
	.string "holding a tournament. They're\l"
	.string "waiting for you in PALMGROVE.$"

HalunaStory_Treasure_Text_Silas2Appears:
	.string "The crystal wall cracks open… A\n"
	.string "sparkling Pokémon floats out!$"
@ ---------------------------------------------------------------- Post-Game Kapitel 19-21: Turnier der Inselkoenige
@ The six kings without a post-game role battle the Champion in pairs. VAR_HALUNA_TOURNEY: 0 Palmenhain
@ (after the treasure hunt), 1 Fallhoehe, 2 Perlendorf, 3 done. FLAG_TEMP_1A hides the round's kings.
HalunaStory_HideTourneyKings::
	setflag FLAG_TEMP_1A
	return

HalunaStory_Palmenhain_Tourney::
	call_if_lt VAR_HALUNA_TREASURE, 4, HalunaStory_HideTourneyKings
	call_if_ne VAR_HALUNA_TOURNEY, 0, HalunaStory_HideTourneyKings
	return

HalunaStory_Fallhoehe_Tourney::
	call_if_ne VAR_HALUNA_TOURNEY, 1, HalunaStory_HideTourneyKings
	return

HalunaStory_Perlendorf_Tourney::
	call HalunaDeep_Perlendorf
	call_if_ne VAR_HALUNA_TOURNEY, 2, HalunaStory_HideTourneyKings
	return

HalunaStory_Tourney_Round1::
	lock
	faceplayer
	msgbox HalunaStory_Tourney_Text_KoraliaIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_ROXANNE_2, HalunaStory_Tourney_Text_KoraliaDefeat
	msgbox HalunaStory_Tourney_Text_KoraliaAfter, MSGBOX_DEFAULT
	msgbox HalunaStory_Tourney_Text_SandroIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_BRAWLY_2, HalunaStory_Tourney_Text_SandroDefeat
	msgbox HalunaStory_Tourney_Text_SandroAfter, MSGBOX_DEFAULT
	giveitem ITEM_RARE_CANDY, 3
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_TOURNEY_KORALIA
	removeobject LOCALID_HALUNA_TOURNEY_SANDRO
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_TOURNEY, 1
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaStory_Tourney_Round2::
	lock
	faceplayer
	msgbox HalunaStory_Tourney_Text_FalkoIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_WINONA_2, HalunaStory_Tourney_Text_FalkoDefeat
	msgbox HalunaStory_Tourney_Text_FalkoAfter, MSGBOX_DEFAULT
	msgbox HalunaStory_Tourney_Text_RoccoIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_NORMAN_2, HalunaStory_Tourney_Text_RoccoDefeat
	msgbox HalunaStory_Tourney_Text_RoccoAfter, MSGBOX_DEFAULT
	giveitem ITEM_BOTTLE_CAP, 3
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_TOURNEY_FALKO
	removeobject LOCALID_HALUNA_TOURNEY_ROCCO
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_TOURNEY, 2
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaStory_Tourney_Round3::
	lock
	faceplayer
	msgbox HalunaStory_Tourney_Text_SeleneIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_TATE_AND_LIZA_2, HalunaStory_Tourney_Text_SeleneDefeat
	msgbox HalunaStory_Tourney_Text_SeleneAfter, MSGBOX_DEFAULT
	msgbox HalunaStory_Tourney_Text_PerlaIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_JUAN_2, HalunaStory_Tourney_Text_PerlaDefeat
	msgbox HalunaStory_Tourney_Text_PerlaAfter, MSGBOX_DEFAULT
	msgbox HalunaStory_Tourney_Text_Crown, MSGBOX_DEFAULT
	giveitem ITEM_SHINY_CHARM
	giveitem ITEM_MASTER_BALL
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_TOURNEY_SELENE
	removeobject LOCALID_HALUNA_TOURNEY_PERLA
	setflag FLAG_TEMP_1A
	setvar VAR_HALUNA_TOURNEY, 3
	fadescreen FADE_FROM_BLACK
	msgbox HalunaStory_Tourney_Text_End, MSGBOX_DEFAULT
	msgbox HalunaStory_Guardian_Text_Vision, MSGBOX_DEFAULT
	release
	end

HalunaStory_Tourney_Text_KoraliaIntro:
	.string "KORALIA: {PLAYER}! Welcome to the\n"
	.string "Tournament of the Island Kings!\p"
	.string "Six of us never got a rematch with\n"
	.string "the new CHAMPION. That ends today.\p"
	.string "Three rounds on three islands, two\n"
	.string "kings each round. No breaks!\p"
	.string "SANDRO and I are the first round.\n"
	.string "The tide is coming in. Ready?$"

HalunaStory_Tourney_Text_KoraliaDefeat:
	.string "Washed away like sand at high tide!$"

HalunaStory_Tourney_Text_KoraliaAfter:
	.string "KORALIA: You've grown so much since\n"
	.string "your first badge. I'm proud of you!$"

HalunaStory_Tourney_Text_SandroIntro:
	.string "SANDRO: My turn! Don't even think\n"
	.string "about healing up.\p"
	.string "The ground of Ashvale has made my\n"
	.string "Pokémon hard as stone. Let's go!$"

HalunaStory_Tourney_Text_SandroDefeat:
	.string "The ground… just gave way.$"

HalunaStory_Tourney_Text_SandroAfter:
	.string "SANDRO: Round one goes to you!\p"
	.string "FALKO and ROCCO wait for round two\n"
	.string "in FALLTOP. Take this for the road.$"

HalunaStory_Tourney_Text_FalkoIntro:
	.string "FALKO: There you are! The wind told\n"
	.string "me you beat KORALIA and SANDRO.\p"
	.string "Up here by the falls, my birds fly\n"
	.string "faster than anywhere. Round two!$"

HalunaStory_Tourney_Text_FalkoDefeat:
	.string "Grounded… by a CHAMPION.$"

HalunaStory_Tourney_Text_FalkoAfter:
	.string "FALKO: The wind is on your side.\n"
	.string "But ROCCO doesn't care about wind.$"

HalunaStory_Tourney_Text_RoccoIntro:
	.string "ROCCO: Rock does not move. Rock does\n"
	.string "not give way.\p"
	.string "I've waited a long time for this.\n"
	.string "Show me if you can crack it!$"

HalunaStory_Tourney_Text_RoccoDefeat:
	.string "Cracked. Clean through.$"

HalunaStory_Tourney_Text_RoccoAfter:
	.string "ROCCO: Hmph. Good battle.\p"
	.string "The final round is in PEARLTON.\n"
	.string "SELENE and PERLA are waiting.\l"
	.string "Here, you've earned these.$"

HalunaStory_Tourney_Text_SeleneIntro:
	.string "SELENE: I saw you coming in the\n"
	.string "stars, {PLAYER}.\p"
	.string "Four kings have fallen. Only two of\n"
	.string "us are left. The final round!\p"
	.string "I already know how this ends…\n"
	.string "But I want to feel it myself!$"

HalunaStory_Tourney_Text_SeleneDefeat:
	.string "The stars were right after all.$"

HalunaStory_Tourney_Text_SeleneAfter:
	.string "SELENE: Go on. PERLA has been\n"
	.string "looking forward to this all day.$"

HalunaStory_Tourney_Text_PerlaIntro:
	.string "PERLA: The last battle of the\n"
	.string "tournament! How beautiful!\p"
	.string "I was the last badge on your way to\n"
	.string "the league. Now I'm the last king\l"
	.string "on your way to the crown.\p"
	.string "Let's make it shine!$"

HalunaStory_Tourney_Text_PerlaDefeat:
	.string "Like a pearl… you shine brightest.$"

HalunaStory_Tourney_Text_PerlaAfter:
	.string "PERLA: That's it! All six kings\n"
	.string "beaten in a row!$"

HalunaStory_Tourney_Text_Crown:
	.string "SELENE: By the old law of HALUNA,\n"
	.string "whoever beats all the kings wins\l"
	.string "the CROWN OF ALL ISLANDS.\p"
	.string "PERLA: Take these as a sign of the\n"
	.string "crown. You've earned them!$"

HalunaStory_Tourney_Text_End:
	.string "PERLA: KORALIA, SANDRO, FALKO and\n"
	.string "ROCCO are already celebrating at\l"
	.string "the beach. Everyone is so proud!\p"
	.string "SELENE: The archipelago is safe,\n"
	.string "the legends are at peace…\p"
	.string "And it's all thanks to you,\n"
	.string "{PLAYER}. Thank you!$"
@ ---------------------------------------------------------------- Post-Game Kapitel 22: Die Inselwaechter
@ After the tournament (VAR_HALUNA_TOURNEY 3) the three guardians of Haluna wait at their places, in any order.
@ FLAG_TEMP_1E hides a guardian (maps' OnTransition), FLAG_HALUNA_MET_<NAME> once it was caught or beaten.
HalunaStory_HideGuardian::
	setflag FLAG_TEMP_1E
	return

@ The guardians stay hidden on every entry: they only appear when a party Pokemon of their type answers
@ the call at their stone (Selenara only at night, Solkoa only by day; src/haluna_guardians.c).
HalunaStory_Korallenriff_Guardian::
	call HalunaStory_HideGuardian
	return

HalunaStory_Mondgrotte_Guardian::
	call HalunaStory_HideGuardian
	return

HalunaStory_Route7_Guardian::
	call HalunaStory_HideGuardian
	return

HalunaStory_Call_Gezeitora::
	lockall
	goto_if_lt VAR_HALUNA_TOURNEY, 3, HalunaStory_Call_Asleep
	goto_if_set FLAG_HALUNA_MET_GEZEITORA, HalunaStory_Call_Quiet
	setvar VAR_0x8004, TYPE_WATER
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaStory_Call_GezeitoraNeed
	msgbox HalunaStory_Call_Text_Gezeitora, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_1E
	addobject LOCALID_HALUNA_GUARDIAN_GEZEITORA
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaStory_Call_Selenara::
	lockall
	goto_if_lt VAR_HALUNA_TOURNEY, 3, HalunaStory_Call_Asleep
	goto_if_set FLAG_HALUNA_MET_SELENARA, HalunaStory_Call_Quiet
	specialvar VAR_RESULT, HalunaBed_IsNight
	goto_if_eq VAR_RESULT, FALSE, HalunaStory_Call_SelenaraDay
	setvar VAR_0x8004, TYPE_FAIRY
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaStory_Call_SelenaraNeed
	msgbox HalunaStory_Call_Text_Selenara, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_1E
	addobject LOCALID_HALUNA_GUARDIAN_SELENARA
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaStory_Call_Solkoa::
	lockall
	goto_if_lt VAR_HALUNA_TOURNEY, 3, HalunaStory_Call_Asleep
	goto_if_set FLAG_HALUNA_MET_SOLKOA, HalunaStory_Call_Quiet
	specialvar VAR_RESULT, HalunaBed_IsNight
	goto_if_eq VAR_RESULT, TRUE, HalunaStory_Call_SolkoaNight
	setvar VAR_0x8004, TYPE_FIRE
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaStory_Call_SolkoaNeed
	msgbox HalunaStory_Call_Text_Solkoa, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_1E
	addobject LOCALID_HALUNA_GUARDIAN_SOLKOA
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaStory_Call_Asleep::
	msgbox HalunaStory_Call_Text_Asleep, MSGBOX_DEFAULT
	releaseall
	end

HalunaStory_Call_Quiet::
	msgbox HalunaStory_Call_Text_Quiet, MSGBOX_DEFAULT
	releaseall
	end

HalunaStory_Call_GezeitoraNeed::
	msgbox HalunaStory_Call_Text_GezeitoraNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaStory_Call_SelenaraDay::
	msgbox HalunaStory_Call_Text_SelenaraDay, MSGBOX_DEFAULT
	releaseall
	end

HalunaStory_Call_SelenaraNeed::
	msgbox HalunaStory_Call_Text_SelenaraNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaStory_Call_SolkoaNight::
	msgbox HalunaStory_Call_Text_SolkoaNight, MSGBOX_DEFAULT
	releaseall
	end

HalunaStory_Call_SolkoaNeed::
	msgbox HalunaStory_Call_Text_SolkoaNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaStory_Call_Text_Asleep:
	.string "An old stone, covered in the signs\n"
	.string "of the guardians. It is silent.$"

HalunaStory_Call_Text_Quiet:
	.string "The call stone is quiet. The guardian\n"
	.string "has found its king.$"

HalunaStory_Call_Text_GezeitoraNeed:
	.string "A call stone with the sign of the tide.\p"
	.string "Only a WATER POKéMON can call\n"
	.string "the guardian of the sea.$"

HalunaStory_Call_Text_Gezeitora:
	.string "Your WATER POKéMON calls out over\n"
	.string "the reef…\p"
	.string "The tide answers!$"

HalunaStory_Call_Text_SelenaraDay:
	.string "A call stone with the sign of the moon.\p"
	.string "It only glows under the night sky.$"

HalunaStory_Call_Text_SelenaraNeed:
	.string "The moon stone glows softly.\p"
	.string "Only a FAIRY POKéMON can call\n"
	.string "the guardian of the moon.$"

HalunaStory_Call_Text_Selenara:
	.string "Your FAIRY POKéMON sings to the\n"
	.string "moonlight…\p"
	.string "Something answers from the dark!$"

HalunaStory_Call_Text_SolkoaNight:
	.string "A call stone with the sign of the sun.\p"
	.string "It is cold. It only wakes in daylight.$"

HalunaStory_Call_Text_SolkoaNeed:
	.string "The sun stone is warm.\p"
	.string "Only a FIRE POKéMON can call\n"
	.string "the guardian of the sun.$"

HalunaStory_Call_Text_Solkoa:
	.string "Your FIRE POKéMON lights up the\n"
	.string "stone…\p"
	.string "The sun answers!$"

HalunaStory_Guardian_Gezeitora::
	lock
	msgbox HalunaStory_Guardian_Text_Tide, MSGBOX_DEFAULT
	closemessage
	waitse
	playmoncry SPECIES_GEZEITORA, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_GEZEITORA, 75
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Rift_BeastStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Rift_BeastStay
	setflag FLAG_HALUNA_MET_GEZEITORA
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Guardian_Selenara::
	lock
	msgbox HalunaStory_Guardian_Text_Moon, MSGBOX_DEFAULT
	closemessage
	waitse
	playmoncry SPECIES_SELENARA, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_SELENARA, 75
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Rift_BeastStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Rift_BeastStay
	setflag FLAG_HALUNA_MET_SELENARA
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Guardian_Solkoa::
	lock
	msgbox HalunaStory_Guardian_Text_Sun, MSGBOX_DEFAULT
	closemessage
	waitse
	playmoncry SPECIES_SOLKOA, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_SOLKOA, 75
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaStory_Rift_BeastStay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaStory_Rift_BeastStay
	setflag FLAG_HALUNA_MET_SOLKOA
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaStory_Guardian_Text_Vision:
	.string "SELENE: …Wait. The stars are moving.\p"
	.string "Three lights: the tide, the moon and\n"
	.string "the sun. The guardians of HALUNA\l"
	.string "have woken up to meet the new king.\p"
	.string "The tide rests on a sandbank at the\n"
	.string "CORAL REEF. The moon waits on the\l"
	.string "island in MOON GROTTO's lake.\p"
	.string "And the sun burns in a hidden valley\n"
	.string "of the desert on ROUTE 7.\p"
	.string "Go to them, {PLAYER}. They want to\n"
	.string "see your strength.$"

HalunaStory_Guardian_Text_Tide:
	.string "The sea pulls back from the sandbank…\p"
	.string "The stone on its brow glows like the\n"
	.string "rising tide!$"

HalunaStory_Guardian_Text_Moon:
	.string "Moonlight falls on the lake, even\n"
	.string "deep inside the cave…\p"
	.string "Its crescent wings shine silver!$"

HalunaStory_Guardian_Text_Sun:
	.string "The desert air shimmers with heat…\p"
	.string "The sun disc between its horns\n"
	.string "blazes up!$"
"""


def main():
    gym.TRAINERS.clear()
    for tid, (name, pic, gender, mons) in GRUNTS.items():
        gym.TRAINERS[tid] = gym.trainer(name, "Team Aqua", pic, gender, "Aqua", mons, ai="Check Bad Move")
    for tid, (name, cls, pic, gender, items, mons) in {**LEADERS, **depths_sky_story.LEADERS}.items():
        music = "Aqua" if "Aqua" in cls else ("Elite Four" if cls == "Elite Four" else gender)
        gym.TRAINERS[tid] = gym.trainer(name, cls, pic, gender, music, mons, items=items,
                                        ai="Basic Trainer" if "Aqua" in cls else "Smart Trainer")
    gym.main()
    with open(SCRIPTS, "w", encoding="utf-8") as f:
        f.write(STORY + depths_sky_story.scripts())
    depths_sky_story.write_german()
    es = os.path.join(ROOT, "data", "event_scripts.s")
    with open(es, encoding="utf-8") as f:
        text = f.read()
    if INCLUDE not in text:
        assert ANCHOR in text
        text = text.replace(ANCHOR, ANCHOR + INCLUDE)
        with open(es, "w", encoding="utf-8") as f:
            f.write(text)
    print("story written")


if __name__ == "__main__":
    main()
