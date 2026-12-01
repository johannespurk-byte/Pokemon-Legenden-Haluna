HalunaFallhoehe_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaFallhoehe_PokemonCenter_1F_OnTransition
	.byte 0

HalunaFallhoehe_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_FALLHOEHE
	end

HalunaFallhoehe_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_FALLHOEHE_POKEMON_CENTER_1F_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

HalunaFallhoehe_PokemonCenter_1F_EventScript_Npc::
	msgbox HalunaFallhoehe_PokemonCenter_1F_Text_Npc, MSGBOX_NPC
	end

HalunaFallhoehe_PokemonCenter_1F_Text_Npc:
	.string "In den Ruinen im Süden spukt es.\n"
	.string "Ich habe ein Zwirrlicht in einer\l"
	.string "alten Teetasse gesehen!$"
