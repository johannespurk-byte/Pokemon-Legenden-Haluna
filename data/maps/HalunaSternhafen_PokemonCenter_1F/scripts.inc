HalunaSternhafen_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSternhafen_PokemonCenter_1F_OnTransition
	.byte 0

HalunaSternhafen_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_STERNHAFEN
	end

HalunaSternhafen_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_STERNHAFEN_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaSternhafen_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaSternhafen_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaSternhafen_PokemonCenter_1F_Text_Npc:
	.string "Sailors from all over the archipelago\n"
	.string "have their Pokémon healed here. It\l"
	.string "always smells like the sea!$"
