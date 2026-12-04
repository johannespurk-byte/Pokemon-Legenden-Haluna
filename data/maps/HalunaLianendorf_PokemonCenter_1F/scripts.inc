HalunaLianendorf_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaLianendorf_PokemonCenter_1F_OnTransition
	.byte 0

HalunaLianendorf_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_LIANENDORF
	end

HalunaLianendorf_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_LIANENDORF_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaLianendorf_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaLianendorf_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaLianendorf_PokemonCenter_1F_Text_Npc:
	.string "The treehouses are connected by vines.\n"
	.string "At night, Toucannon swing back and\l"
	.string "forth on them.$"
