HalunaMuschelbucht_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaMuschelbucht_PokemonCenter_1F_OnTransition
	.byte 0

HalunaMuschelbucht_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_MUSCHELBUCHT
	end

HalunaMuschelbucht_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_MUSCHELBUCHT_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaMuschelbucht_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaMuschelbucht_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaMuschelbucht_PokemonCenter_1F_Text_Npc:
	.string "Ich warte hier auf die Fähre nach\n"
	.string "Palmenhain. Oder war es die Fähre\l"
	.string "zurück? Ich bin ganz verwirrt.$"
