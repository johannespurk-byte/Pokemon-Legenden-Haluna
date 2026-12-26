HalunaKorallenriff_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaKorallenriff_OnTransition
	.byte 0

HalunaKorallenriff_OnTransition:
	call HalunaStory_Korallenriff_Guardian
	end

HalunaKorallenriff_EventScript_Sign::
	msgbox HalunaKorallenriff_Text_Sign, MSGBOX_SIGN
	end

HalunaKorallenriff_EventScript_Fisherman::
	goto HalunaSide_Nightlight   @ tools/haluna_quests/sidequests.py

HalunaKorallenriff_EventScript_Hiker::
	msgbox HalunaKorallenriff_Text_Hiker, MSGBOX_NPC
	end

HalunaKorallenriff_Text_Sign:
	.string "CORAL REEF\n"
	.string "Please don't step on the coral!$"

HalunaKorallenriff_Text_Fisherman:
	.string "Corsola and Mareanie live among the\n"
	.string "reef rocks. With some luck, even a\l"
	.string "Dhelmise bites!$"

HalunaKorallenriff_Text_Hiker:
	.string "Wimpod hide in the dune grass. They run\n"
	.string "off before you can even say hello!$"
