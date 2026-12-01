HalunaMuschelbucht_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaMuschelbucht_OnTransition
	.byte 0

HalunaMuschelbucht_OnTransition:
	setflag FLAG_VISITED_HALUNA_MUSCHELBUCHT
	end

HalunaMuschelbucht_EventScript_TownSign::
	msgbox HalunaMuschelbucht_Text_TownSign, MSGBOX_SIGN
	end

HalunaMuschelbucht_EventScript_LabSign::
	msgbox HalunaMuschelbucht_Text_LabSign, MSGBOX_SIGN
	end

HalunaMuschelbucht_EventScript_Woman::
	msgbox HalunaMuschelbucht_Text_Woman, MSGBOX_NPC
	end

HalunaMuschelbucht_EventScript_Fisherman::
	msgbox HalunaMuschelbucht_Text_Fisherman, MSGBOX_NPC
	end

HalunaMuschelbucht_EventScript_Boy::
	msgbox HalunaMuschelbucht_Text_Boy, MSGBOX_NPC
	end

HalunaMuschelbucht_EventScript_NoPokemonNorth::
	lock
	msgbox HalunaMuschelbucht_Text_NoPokemon, MSGBOX_DEFAULT
	applymovement OBJ_EVENT_ID_PLAYER, HalunaMuschelbucht_Movement_StepDown
	waitmovement 0
	release
	end

HalunaMuschelbucht_EventScript_NoPokemonEast::
	lock
	msgbox HalunaMuschelbucht_Text_NoPokemon, MSGBOX_DEFAULT
	applymovement OBJ_EVENT_ID_PLAYER, HalunaMuschelbucht_Movement_StepLeft
	waitmovement 0
	release
	end

HalunaMuschelbucht_Movement_StepDown:
	walk_down
	step_end

HalunaMuschelbucht_Movement_StepLeft:
	walk_left
	step_end

HalunaMuschelbucht_Text_NoPokemon:
	.string "Draußen laufen überall wilde\n"
	.string "Pokémon herum! Hol dir erst eins\l"
	.string "bei Professor Marino im Strand-Labor.$"

HalunaMuschelbucht_Text_TownSign:
	.string "MUSCHELBUCHT\n"
	.string "“Wo die Wellen jede Reise beginnen.”$"

HalunaMuschelbucht_Text_LabSign:
	.string "STRAND-LABOR\n"
	.string "Forschung über die Pokémon der Inseln.$"

HalunaMuschelbucht_Text_Woman:
	.string "Riechst du das Meer? Auf der\n"
	.string "Korallinsel ist jeder Morgen ein\l"
	.string "kleiner Urlaub.$"

HalunaMuschelbucht_Text_Fisherman:
	.string "Hier am Steg beißen Wishiwashi.\n"
	.string "Allein sind sie klein, aber im\l"
	.string "Schwarm … pass bloß auf!$"

HalunaMuschelbucht_Text_Boy:
	.string "Im hohen Gras nördlich vom Dorf\n"
	.string "laufen die Pokémon ganz offen\l"
	.string "herum. Manche rennen sogar weg!$"
