HalunaFallhoehe_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaFallhoehe_OnTransition
	.byte 0

HalunaFallhoehe_OnTransition:
	setflag FLAG_VISITED_HALUNA_FALLHOEHE
	call HalunaStory_Fallhoehe_Tourney
	end

HalunaFallhoehe_EventScript_TownSign::
	msgbox HalunaFallhoehe_Text_TownSign, MSGBOX_SIGN
	end

HalunaFallhoehe_EventScript_Fisherman::
	goto HalunaSide_Bait   @ tools/haluna_quests/sidequests.py

HalunaFallhoehe_EventScript_Girl::
	msgbox HalunaFallhoehe_Text_Girl, MSGBOX_NPC
	end

HalunaFallhoehe_EventScript_Sailor::
	msgbox HalunaFallhoehe_Text_Sailor, MSGBOX_NPC
	end

HalunaFallhoehe_Text_TownSign:
	.string "FALLTOP\n"
	.string "“Where the mist comes from the falls.”$"

HalunaFallhoehe_Text_Fisherman:
	.string "Even Basculin swim in the pool below\n"
	.string "the waterfall!$"

HalunaFallhoehe_Text_Girl:
	.string "The mist here comes from the waterfall.\n"
	.string "In the forest behind it, it gets even\l"
	.string "thicker. Don't get lost!$"

HalunaFallhoehe_Text_Sailor:
	.string "The ferry back to Thermal City leaves\n"
	.string "as soon as the mist clears.$"
