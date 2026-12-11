HalunaGipfelliga_Halle_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaGipfelliga_Halle_OnTransition
	.byte 0

HalunaGipfelliga_Halle_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_GIPFELLIGA
	goto_if_unset FLAG_BADGE01_GET, HalunaGipfelliga_Halle_EventScript_End
	goto_if_unset FLAG_BADGE02_GET, HalunaGipfelliga_Halle_EventScript_End
	goto_if_unset FLAG_BADGE03_GET, HalunaGipfelliga_Halle_EventScript_End
	goto_if_unset FLAG_BADGE04_GET, HalunaGipfelliga_Halle_EventScript_End
	goto_if_unset FLAG_BADGE05_GET, HalunaGipfelliga_Halle_EventScript_End
	goto_if_unset FLAG_BADGE06_GET, HalunaGipfelliga_Halle_EventScript_End
	goto_if_unset FLAG_BADGE07_GET, HalunaGipfelliga_Halle_EventScript_End
	goto_if_unset FLAG_BADGE08_GET, HalunaGipfelliga_Halle_EventScript_End
	setflag FLAG_TEMP_1
	setflag FLAG_ENTERED_ELITE_FOUR
HalunaGipfelliga_Halle_EventScript_End:
	end

HalunaGipfelliga_Halle_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaGipfelliga_Halle_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaGipfelliga_Halle_Items:
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_QUICK_BALL
	.2byte ITEM_TIMER_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_FULL_RESTORE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_MAX_REVIVE
	.2byte ITEM_ETHER
	.2byte ITEM_ELIXIR
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_ESCAPE_ROPE
	pokemartlistend

HalunaGipfelliga_Halle_EventScript_Npc::
	msgbox HalunaGipfelliga_Halle_Text_Npc, MSGBOX_NPC
	end

HalunaGipfelliga_Halle_Text_Npc:
	.string "Only those who hold all eight island\n"
	.string "seals of the archipelago may face the\l"
	.string "ELITE FOUR.$"

HalunaGipfelliga_Halle_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_GIPFELLIGA_HALLE_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end
