HalunaAschental_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaAschental_OnTransition
	.byte 0

HalunaAschental_OnTransition:
	setflag FLAG_VISITED_HALUNA_ASCHENTAL
	end

HalunaAschental_EventScript_TownSign::
	msgbox HalunaAschental_Text_TownSign, MSGBOX_SIGN
	end

HalunaAschental_EventScript_OldMan::
	msgbox HalunaAschental_Text_OldMan, MSGBOX_NPC
	end

HalunaAschental_EventScript_Hiker::
	msgbox HalunaAschental_Text_Hiker, MSGBOX_NPC
	end

HalunaAschental_EventScript_Sailor::
	goto HalunaSide_Lunch_To   @ tools/haluna_quests/sidequests.py

HalunaAschental_Text_TownSign:
	.string "ASHVALE\n"
	.string "“At the foot of the rumbling mountain.”$"

HalunaAschental_Text_OldMan:
	.string "The volcano spits out a little ash\n"
	.string "every day. That's why all our roofs are\l"
	.string "made of straw!$"

HalunaAschental_Text_Hiker:
	.string "East of here, Route 3 runs past Ember\n"
	.string "Crater all the way to Thermal City.\l"
	.string "Watch out for Salandit!$"

HalunaAschental_Text_Sailor:
	.string "By boat it's only a few hours to\n"
	.string "Palmgrove.$"
