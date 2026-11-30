HalunaPalmenhain_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPalmenhain_PokemonCenter_1F_OnTransition
	.byte 0

HalunaPalmenhain_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_PALMENHAIN
	end

HalunaPalmenhain_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_PALMENHAIN_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaPalmenhain_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaPalmenhain_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaPalmenhain_PokemonCenter_1F_Text_Npc:
	.string "Meine Pokémon lieben die Blumen\n"
	.string "hier. Sie riechen nach Sommer!$"
