HalunaPerlendorf_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPerlendorf_PokemonCenter_1F_OnTransition
	.byte 0

HalunaPerlendorf_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_PERLENDORF
	end

HalunaPerlendorf_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_PERLENDORF_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaPerlendorf_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaPerlendorf_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaPerlendorf_PokemonCenter_1F_Text_Npc:
	.string "After diving, my Pokémon rest here.\n"
	.string "Nurse Joy knows all of us already!$"
