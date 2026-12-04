HalunaGipfelliga_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaGipfelliga_PokemonCenter_1F_OnTransition
	.byte 0

HalunaGipfelliga_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_GIPFELLIGA
	end

HalunaGipfelliga_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_GIPFELLIGA_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaGipfelliga_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaGipfelliga_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaGipfelliga_PokemonCenter_1F_Text_Npc:
	.string "Anyone challenging the Summit League\n"
	.string "should rest well first. The air is thin\l"
	.string "up here!$"
