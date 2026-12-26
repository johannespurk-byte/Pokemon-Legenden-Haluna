HalunaQuellgrotte_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaDeep_Grotto_OnTransition
	.byte 0

HalunaQuellgrotte_EventScript_Hiker::
	goto HalunaSide_Bait_To   @ tools/haluna_quests/sidequests.py

HalunaQuellgrotte_Text_Hiker:
	.string "The falls sound like music in here.\n"
	.string "I could listen all day!$"

