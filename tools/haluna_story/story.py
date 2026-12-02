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
}

# Team Ebbe leaders: id -> (name, class, pic, gender, items, party)
LEADERS = {
    "TRAINER_SHELLY_WEATHER_INSTITUTE": ("MARINA", "Aqua Admin", "Aqua Admin F", "Female", ["Super Potion", "Super Potion"],
                                         [("Mareanie", 20), ("Dewpider", 21), ("Bruxish", 21), ("Toxapex", 23, "Sitrus Berry")]),
}


def obj(gfx, x, y, move, script, flag="0", local_id=None, trainer=None, sight=0):
    o = {"graphics_id": gfx, "x": x, "y": y, "elevation": 3, "movement_type": move,
         "movement_range_x": 0, "movement_range_y": 0,
         "trainer_type": "TRAINER_TYPE_NORMAL" if trainer else "TRAINER_TYPE_NONE",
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
	.string "He! Hier wird gebohrt! Team Ebbe\n"
	.string "braucht diese Korallen!$"

HalunaStory_Reef_Text_Grunt1Defeat:
	.string "Mist! Ein Kind hat mich besiegt!$"

HalunaStory_Reef_Text_Grunt1Post:
	.string "Wenn das Meer weg ist, bauen wir\n"
	.string "hier eine neue Insel. Nur für uns!$"

HalunaStory_Reef_Text_Grunt2Intro:
	.string "Team Ebbe zieht das Meer zurück!\n"
	.string "Und du störst dabei!$"

HalunaStory_Reef_Text_Grunt2Defeat:
	.string "Ich gehe unter…$"

HalunaStory_Reef_Text_Grunt2Post:
	.string "Unser Truppführer steht am Bohrer.\n"
	.string "Den schlägst du nie!$"

HalunaStory_Reef_Text_LeaderIntro:
	.string "Wer stört hier unsere Arbeit?\p"
	.string "Wir sind TEAM EBBE! Wir drängen\n"
	.string "das Meer zurück und gewinnen neues\l"
	.string "Land für den Archipel.\p"
	.string "Diese Korallen sind wertvoll. Und\n"
	.string "du stehst im Weg!$"

HalunaStory_Reef_Text_LeaderDefeat:
	.string "Unmöglich! Rückzug, alle!$"

HalunaStory_Reef_Text_LeaderRetreat:
	.string "Das wird Admiralin MARINA nicht\n"
	.string "gefallen… Wir sehen uns wieder!$"

HalunaStory_Reef_Text_Gone:
	.string "Team Ebbe hat das Korallenriff\n"
	.string "verlassen. Das Riff ist gerettet!$"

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
	.string "EBBE-RÜPEL: Halt! Der Hafen ist\n"
	.string "gesperrt! Befehl von Admiralin\l"
	.string "MARINA.\p"
	.string "Sie ist oben im Glutkrater. Da\n"
	.string "hast du nichts verloren!$"

HalunaStory_Crater_Text_Grunt1Intro:
	.string "Die Hitze hier oben ist perfekt.\n"
	.string "Damit verdampfen wir das Meer!$"

HalunaStory_Crater_Text_Grunt1Defeat:
	.string "Ich habe mich verbrannt!$"

HalunaStory_Crater_Text_Grunt1Post:
	.string "Admiralin MARINA steht am Lavasee.\n"
	.string "Die schaffst du nie!$"

HalunaStory_Crater_Text_Grunt2Intro:
	.string "Noch so ein Kind? Diesmal lassen\n"
	.string "wir dich nicht durch!$"

HalunaStory_Crater_Text_Grunt2Defeat:
	.string "Ich schmelze dahin…$"

HalunaStory_Crater_Text_Grunt2Post:
	.string "Ohne Wasser gibt es mehr Land.\n"
	.string "Ist doch logisch, oder?$"

HalunaStory_Crater_Text_MarinaIntro:
	.string "MARINA: Du bist also das Kind, das\n"
	.string "unsere Leute am Korallenriff\l"
	.string "vertrieben hat.\p"
	.string "Ich bin MARINA, Admiralin von\n"
	.string "TEAM EBBE.\p"
	.string "Kapitän GRAUWAL will das Meer\n"
	.string "zurückdrängen, damit der Archipel\l"
	.string "wachsen kann.\p"
	.string "Die Hitze dieses Kraters ist der\n"
	.string "Schlüssel. Ich lasse dich nicht\l"
	.string "stören!$"

HalunaStory_Crater_Text_MarinaDefeat:
	.string "Du bist stärker, als ich dachte…$"

HalunaStory_Crater_Text_MarinaAfter:
	.string "MARINA: Der Krater ist zu heiß für\n"
	.string "unsere Maschinen. Rückzug!\p"
	.string "Aber unser Plan ist nicht vorbei.\n"
	.string "In den alten Ruinen des Nebelwalds\l"
	.string "liegt der GEZEITENSTEIN…\p"
	.string "Mit ihm beherrscht man Ebbe und\n"
	.string "Flut. Wir sehen uns wieder!$"

HalunaStory_Crater_Text_Gone:
	.string "Team Ebbe hat den Glutkrater\n"
	.string "verlassen. Auch der Hafen von\l"
	.string "Thermalstadt ist wieder frei!$"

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
	.string "Diese Ruinen gehören jetzt Team\n"
	.string "Ebbe! Verschwinde!$"

HalunaStory_Ruins_Text_Grunt1Defeat:
	.string "Verschüttet wie die alten Ruinen…$"

HalunaStory_Ruins_Text_Grunt1Post:
	.string "Wir suchen etwas Wertvolles. Mehr\n"
	.string "verrate ich nicht!$"

HalunaStory_Ruins_Text_Grunt2Intro:
	.string "Die Geister hier machen mir Angst.\n"
	.string "Du aber nicht!$"

HalunaStory_Ruins_Text_Grunt2Defeat:
	.string "Buuh… Ich gebe auf!$"

HalunaStory_Ruins_Text_Grunt2Post:
	.string "Unser Truppführer ist ganz hinten\n"
	.string "in der großen Halle.$"

HalunaStory_Ruins_Text_LeaderIntro:
	.string "Endlich! Hier in der Wand liegt er:\n"
	.string "der GEZEITENSTEIN!\p"
	.string "Mit diesem Stein kann Kapitän\n"
	.string "GRAUWAL Ebbe und Flut lenken.\p"
	.string "Und du willst uns aufhalten?\n"
	.string "Das wollen wir sehen!$"

HalunaStory_Ruins_Text_LeaderDefeat:
	.string "Egal! Ich habe, was ich wollte!$"

HalunaStory_Ruins_Text_LeaderAfter:
	.string "Du hast gewonnen, aber der Stein\n"
	.string "gehört uns!\p"
	.string "Wir bringen ihn zu Kapitän GRAUWAL\n"
	.string "in unser Versteck auf der\l"
	.string "Sichelinsel. Viel Glück beim\l"
	.string "Suchen!$"

HalunaStory_Ruins_Text_Gone:
	.string "Team Ebbe ist mit dem\n"
	.string "GEZEITENSTEIN geflohen!$"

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
	.string "JONAH: {PLAYER}! Ich habe Leute in\n"
	.string "grauen Jacken gesehen. Sie sind in\l"
	.string "die Dschungelruinen gegangen!\p"
	.string "Der Eingang liegt auf Route 5.\n"
	.string "Sei vorsichtig!$"

HalunaStory_Lianendorf_Text_JonahChallenge:
	.string "JONAH: Team Ebbe hat einen Stein\n"
	.string "aus den Ruinen gestohlen? So ein\l"
	.string "Mist!\p"
	.string "Dann müssen wir beide noch stärker\n"
	.string "werden. Los, ein Trainingskampf!$"

HalunaStory_Lianendorf_Text_JonahDefeat:
	.string "Du wirst immer besser, {PLAYER}!$"

HalunaStory_Lianendorf_Text_JonahAfter:
	.string "JONAH: Ich habe Boote von Team\n"
	.string "Ebbe gesehen. Sie fuhren nach\l"
	.string "Westen, zur Sichelinsel.\p"
	.string "Ich fahre schon mal vor. Wir sehen\n"
	.string "uns dort!$"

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
	giveitem ITEM_HM_SURF
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_HM_SURF
	msgbox HalunaStory_Palmenhain_Text_SailorSurf, MSGBOX_DEFAULT
	release
	end

HalunaStory_Palmenhain_SailorAfter::
	msgbox HalunaStory_Palmenhain_Text_SailorAfter, MSGBOX_DEFAULT
	release
	end

HalunaStory_Palmenhain_Text_SailorHelp:
	.string "Hilfe! Leute in grauen Jacken\n"
	.string "bohren drüben am Korallenriff!\p"
	.string "Sie nennen sich TEAM EBBE. Kannst\n"
	.string "du sie aufhalten? Das Riff liegt\l"
	.string "östlich von Muschelbucht.$"

HalunaStory_Palmenhain_Text_SailorThanks:
	.string "Du hast Team Ebbe vertrieben!\n"
	.string "Das Riff ist gerettet!\p"
	.string "Als Dank bekommst du das hier.\n"
	.string "Damit kommst du übers Meer!$"

HalunaStory_Palmenhain_Text_SailorSurf:
	.string "Das ist SURFER. Mit dem ORDEN von\n"
	.string "KORALIA darfst du es außerhalb von\l"
	.string "Kämpfen einsetzen.\p"
	.string "Route 2 führt östlich übers Meer\n"
	.string "zur Glutinsel!$"

HalunaStory_Palmenhain_Text_SailorAfter:
	.string "Gute Reise zur Glutinsel! Pass auf\n"
	.string "dich auf, Team Ebbe ist noch da\l"
	.string "draußen.$"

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
	.string "JONAH: {PLAYER}! Hast du gehört?\n"
	.string "Am Korallenriff bohrt eine Bande in\l"
	.string "grauen Jacken!\p"
	.string "Ich passe hier auf Palmenhain auf.\n"
	.string "Kannst du nachsehen?$"

HalunaStory_Palmenhain_Text_JonahChallenge:
	.string "JONAH: Du hast Team Ebbe vom Riff\n"
	.string "verjagt? Wahnsinn!\p"
	.string "Mein Partner ist auch stärker\n"
	.string "geworden. Zeig mal, was du kannst!$"

HalunaStory_Palmenhain_Text_JonahDefeat:
	.string "Schon wieder! Du bist echt stark!$"

HalunaStory_Palmenhain_Text_JonahAfter:
	.string "JONAH: Ich fahre jetzt zur\n"
	.string "Glutinsel. Dort soll es heiße\l"
	.string "Quellen geben!\p"
	.string "Bis bald, {PLAYER}!$"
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
