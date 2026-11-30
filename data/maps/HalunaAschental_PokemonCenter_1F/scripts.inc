HalunaAschental_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaAschental_PokemonCenter_1F_OnTransition
	.byte 0

HalunaAschental_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_ASCHENTAL
	end

HalunaAschental_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_ASCHENTAL_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaAschental_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaAschental_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaAschental_PokemonCenter_1F_Text_Npc:
	.string "Die heißen Quellen in Thermalstadt\n"
	.string "heilen angeblich jede Müdigkeit.\l"
	.string "Ich glaube eher an Schwester Joy!$"
