HalunaSternenatoll_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSternenatoll_PokemonCenter_1F_OnTransition
	.byte 0

HalunaSternenatoll_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_STERNENATOLL
	end

HalunaSternenatoll_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_STERNENATOLL_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaSternenatoll_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaSternenatoll_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaSternenatoll_PokemonCenter_1F_Text_Npc:
	.string "Hier treffen sich die stärksten\n"
	.string "Trainer des ganzen Archipels!$"
