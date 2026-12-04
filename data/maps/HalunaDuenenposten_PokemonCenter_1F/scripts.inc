HalunaDuenenposten_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaDuenenposten_PokemonCenter_1F_OnTransition
	.byte 0

HalunaDuenenposten_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_DUENENPOSTEN
	end

HalunaDuenenposten_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_DUENENPOSTEN_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaDuenenposten_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaDuenenposten_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaDuenenposten_PokemonCenter_1F_Text_Npc:
	.string "Pokémon bury themselves in the desert\n"
	.string "sand. You can only see their eyes\l"
	.string "peeking out!$"
