HalunaTiefentempel_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaDeep_Temple_OnTransition
	.byte 0

HalunaTiefentempel_EventScript_Scholar::
	goto HalunaSide_Relics   @ tools/haluna_quests/sidequests.py

HalunaTiefentempel_Text_Scholar:
	.string "These walls are older than all the\n"
	.string "towns of HALUNA. And not a single\l"
	.string "crack!$"

