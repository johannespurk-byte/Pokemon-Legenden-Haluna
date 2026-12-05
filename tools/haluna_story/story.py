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

SCRIPTS = os.path.join(ROOT, "data", "scripts", "haluna_story.inc")
ANCHOR = '\t.include "data/maps/DewfordTown/scripts.inc"\n'
INCLUDE = '\t.include "data/scripts/haluna_story.inc"\n'

GRUNTS = {
    # Kapitel 2 - Korallenriff
    "TRAINER_GRUNT_PETALBURG_WOODS": ("GRUNT", "Aqua Grunt M", "Male", [("Mareanie", 10), ("Arrokuda", 10)]),
    "TRAINER_GRUNT_RUSTURF_TUNNEL": ("GRUNT", "Aqua Grunt F", "Female", [("Wishiwashi", 10), ("Skrelp", 11)]),
    "TRAINER_GRUNT_MUSEUM_1": ("GRUNT", "Aqua Grunt M", "Male", [("Clobbopus", 11), ("Mareanie", 11), ("Bruxish", 12)]),
    # Kapitel 3 - Glutkrater
    "TRAINER_GRUNT_MT_CHIMNEY_1": ("GRUNT", "Aqua Grunt M", "Male", [("Wimpod", 19), ("Skrelp", 19)]),
    "TRAINER_GRUNT_JAGGED_PASS": ("GRUNT", "Aqua Grunt F", "Female", [("Mareanie", 19), ("Wishiwashi", 20)]),
    # Kapitel 4 - Dschungelruinen
    "TRAINER_GRUNT_MT_PYRE_1": ("GRUNT", "Aqua Grunt M", "Male", [("Sandygast", 27), ("Mareanie", 28)]),
    "TRAINER_GRUNT_MT_PYRE_2": ("GRUNT", "Aqua Grunt F", "Female", [("Golett", 28), ("Dhelmise", 29)]),
    "TRAINER_GRUNT_MT_PYRE_3": ("GRUNT", "Aqua Grunt M", "Male", [("Bruxish", 29), ("Palossand", 30), ("Toxapex", 30)]),
    # Kapitel 5 - Versteck in der Salzhoehle
    "TRAINER_GRUNT_AQUA_HIDEOUT_1": ("GRUNT", "Aqua Grunt M", "Male", [("Naclstack", 38), ("Dhelmise", 39)]),
    "TRAINER_GRUNT_AQUA_HIDEOUT_2": ("GRUNT", "Aqua Grunt F", "Female", [("Toxapex", 39), ("Clawitzer", 39)]),
    "TRAINER_GRUNT_AQUA_HIDEOUT_3": ("GRUNT", "Aqua Grunt M", "Male", [("Garganacl", 40), ("Barraskewda", 40)]),
}

# Team Ebbe leaders: id -> (name, class, pic, gender, items, party)
LEADERS = {
    "TRAINER_SHELLY_WEATHER_INSTITUTE": ("MARINA", "Aqua Admin", "Aqua Admin F", "Female", ["Super Potion", "Super Potion"],
                                         [("Mareanie", 20), ("Dewpider", 21), ("Bruxish", 21), ("Toxapex", 23, "Sitrus Berry")]),
    "TRAINER_SHELLY_SEAFLOOR_CAVERN": ("MARINA", "Aqua Admin", "Aqua Admin F", "Female", ["Hyper Potion", "Hyper Potion"],
                                       [("Bruxish", 40), ("Araquanid", 41), ("Lanturn", 41), ("Toxapex", 42, "Sitrus Berry")]),
    "TRAINER_ARCHIE": ("GRAUWAL", "Aqua Leader", "Aqua Leader Archie", "Male", ["Hyper Potion", "Full Restore"],
                       [("Dhelmise", 42), ("Golisopod", 43), ("Barraskewda", 43), ("Dondozo", 44), ("Kingdra", 45, "Sitrus Berry")]),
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
    "MAP_HALUNA_KORALLENRIFF": [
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
        obj("OBJ_EVENT_GFX_AQUA_MEMBER_M", 12, 4, "MOVEMENT_TYPE_LOOK_AROUND", "HalunaStory_Hideout_Grunt3",
            "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_HIDEOUT_GRUNT_3", trainer=True, sight=3),
        obj("OBJ_EVENT_GFX_ARCHIE", 11, 16, "MOVEMENT_TYPE_FACE_UP", "HalunaStory_Hideout_Grauwal",
            "FLAG_HALUNA_HIDEOUT_DONE", "LOCALID_HALUNA_HIDEOUT_GRAUWAL"),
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
    ],
    "MAP_HALUNA_STERNENATOLL": [
        obj("OBJ_EVENT_GFX_ARCHIE", 24, 15, "MOVEMENT_TYPE_FACE_LEFT", "HalunaStory_Atoll_Grauwal"),
        obj("OBJ_EVENT_GFX_MAGMA_MEMBER_F", 25, 14, "MOVEMENT_TYPE_FACE_LEFT", "HalunaStory_Atoll_Marina"),
    ],
    "MAP_HALUNA_PALMENHAIN": [
        obj("OBJ_EVENT_GFX_WALLY", 18, 11, "MOVEMENT_TYPE_FACE_DOWN", "HalunaStory_Palmenhain_Jonah",
            "FLAG_HALUNA_JONAH_2", "LOCALID_HALUNA_PALMENHAIN_JONAH"),
    ],
}


def objects_for(map_id):
    return [dict(o) for o in OBJECTS.get(map_id, [])]


# coord triggers: map id -> list of (x, y, script, var, value)
COORDS = {
    # Thermalstadt: Team Ebbe blocks the beach towards Route 4 until the Glutkrater is cleared
    "MAP_HALUNA_THERMALSTADT": [(x, 21, "HalunaStory_Thermal_Block", "VAR_HALUNA_CRATER", 0) for x in range(2, 32)],
    # Sternhafen: Team Ebbe boats block the slipway (the way to Route 8) until the hideout is cleared
    "MAP_HALUNA_STERNHAFEN": [(x, 12, "HalunaStory_Sternhafen_Block", "VAR_HALUNA_HIDEOUT", 0) for x in range(33, 38)],
    # Himmelspfad: Jonah stops the player on the summit path (VAR_HALUNA_STORY 2 -> 3)
    "MAP_HALUNA_HIMMELSPFAD": [(x, 5, "HalunaStory_Himmelspfad_Jonah", "VAR_HALUNA_STORY", 2) for x in range(15, 19)],
}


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
	release
	end

HalunaStory_Atoll_GrauwalAfter::
	msgbox HalunaStory_Atoll_Text_GrauwalAfter, MSGBOX_DEFAULT
	release
	end

HalunaStory_Atoll_Marina::
	msgbox HalunaStory_Atoll_Text_Marina, MSGBOX_NPC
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
"""


def main():
    gym.TRAINERS.clear()
    for tid, (name, pic, gender, mons) in GRUNTS.items():
        gym.TRAINERS[tid] = gym.trainer(name, "Team Aqua", pic, gender, "Aqua", mons, ai="Check Bad Move")
    for tid, (name, cls, pic, gender, items, mons) in LEADERS.items():
        gym.TRAINERS[tid] = gym.trainer(name, cls, pic, gender, "Aqua", mons, items=items)
    gym.main()
    with open(SCRIPTS, "w", encoding="utf-8") as f:
        f.write(STORY)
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
