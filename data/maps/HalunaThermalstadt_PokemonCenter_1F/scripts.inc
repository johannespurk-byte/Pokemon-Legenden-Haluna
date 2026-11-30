HalunaThermalstadt_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaThermalstadt_PokemonCenter_1F_OnTransition
	.byte 0

HalunaThermalstadt_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_THERMALSTADT
	end

HalunaThermalstadt_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_THERMALSTADT_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaThermalstadt_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaThermalstadt_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaThermalstadt_PokemonCenter_1F_Text_Npc:
	.string "Nach einem Bad in den Quellen und\n"
	.string "einer Runde bei Schwester Joy sind\l"
	.string "meine Pokémon wie neu!$"
