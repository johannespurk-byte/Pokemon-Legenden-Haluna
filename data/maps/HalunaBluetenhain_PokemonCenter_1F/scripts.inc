HalunaBluetenhain_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaBluetenhain_PokemonCenter_1F_OnTransition
	.byte 0

HalunaBluetenhain_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_BLUETENHAIN
	end

HalunaBluetenhain_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_BLUETENHAIN_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaBluetenhain_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaBluetenhain_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaBluetenhain_PokemonCenter_1F_Text_Npc:
	.string "Schwester Joy stellt jeden Tag\n"
	.string "frische Blumen auf den Tresen.\l"
	.string "Das beruhigt die Pokémon!$"
