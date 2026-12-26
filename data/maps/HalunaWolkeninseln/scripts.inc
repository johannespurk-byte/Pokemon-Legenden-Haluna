HalunaWolkeninseln_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSky_Isles_OnTransition
	.byte 0

HalunaWolkeninseln_EventScript_Elder::
	goto HalunaSide_Togetic   @ tools/haluna_quests/sidequests.py

HalunaWolkeninseln_Text_Elder:
	.string "Long ago, ships sailed past down\n"
	.string "there and thought our isles were\l"
	.string "just clouds.$"


HalunaWolkeninseln_EventScript_Girl::
	goto HalunaSide_Skyletter   @ tools/haluna_quests/sidequests.py

HalunaWolkeninseln_Text_Girl:
	.string "If you jump on the clouds, they\n"
	.string "bounce! But don't go too close to\l"
	.string "the edge!$"

