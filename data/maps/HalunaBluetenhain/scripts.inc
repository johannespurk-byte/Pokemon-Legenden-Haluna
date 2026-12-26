HalunaBluetenhain_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaBluetenhain_OnTransition
	.byte 0

HalunaBluetenhain_OnTransition:
	setflag FLAG_VISITED_HALUNA_BLUETENHAIN
	call HalunaStory_Bluetenhain_Rift
	end

HalunaBluetenhain_EventScript_TownSign::
	msgbox HalunaBluetenhain_Text_TownSign, MSGBOX_SIGN
	end

HalunaBluetenhain_EventScript_Lass::
	msgbox HalunaBluetenhain_Text_Lass, MSGBOX_NPC
	end

HalunaBluetenhain_EventScript_OldWoman::
	goto HalunaSide_Skyletter_To   @ tools/haluna_quests/sidequests.py

HalunaBluetenhain_EventScript_BugCatcher::
	msgbox HalunaBluetenhain_Text_BugCatcher, MSGBOX_NPC
	end

HalunaBluetenhain_EventScript_Girl::
	msgbox HalunaBluetenhain_Text_Girl, MSGBOX_NPC
	end

HalunaBluetenhain_Text_TownSign:
	.string "BLOOMGROVE\n"
	.string "“Where flowers bloom all year round.”$"

HalunaBluetenhain_Text_Lass:
	.string "Every flower here has its own Flabébé.\n"
	.string "I've counted five colors already!$"

HalunaBluetenhain_Text_OldWoman:
	.string "Water lilies grow in the pond. Sometimes\n"
	.string "Lotad sit on them and sunbathe.$"

HalunaBluetenhain_Text_BugCatcher:
	.string "Cutiefly live in the flower meadows!\n"
	.string "They're tiny, but their sting really\l"
	.string "hurts.$"

HalunaBluetenhain_Text_Girl:
	.string "A Comfey gave me a flower wreath. I\n"
	.string "wear it every day!$"
