HalunaMuschelbucht_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaMuschelbucht_OnTransition
	.byte 0

HalunaMuschelbucht_OnTransition:
	setflag FLAG_VISITED_HALUNA_MUSCHELBUCHT
	call HalunaStory_Muschelbucht_Rift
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
	.string "Wild Pokémon are roaming around\n"
	.string "everywhere out there! Get one from\l"
	.string "Professor Marino at the Beach Lab\l"
	.string "first.$"

HalunaMuschelbucht_Text_TownSign:
	.string "SHELLCOVE\n"
	.string "“Where the waves begin every journey.”$"

HalunaMuschelbucht_Text_LabSign:
	.string "BEACH LAB\n"
	.string "Researching the Pokémon of the\l"
	.string "islands.$"

HalunaMuschelbucht_Text_Woman:
	.string "Can you smell the sea? On Coral Isle,\n"
	.string "every morning is a little vacation.$"

HalunaMuschelbucht_Text_Fisherman:
	.string "Wishiwashi bite here at the pier. Alone\n"
	.string "they're small, but in a school… watch\l"
	.string "out!$"

HalunaMuschelbucht_Text_Boy:
	.string "In the tall grass north of the village,\n"
	.string "Pokémon roam out in the open. Some\l"
	.string "even run away!$"
