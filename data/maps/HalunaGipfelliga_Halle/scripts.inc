HalunaGipfelliga_Halle_MapScripts::
	.byte 0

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
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_FULL_RESTORE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_MAX_REPEL
	pokemartlistend

HalunaGipfelliga_Halle_EventScript_Npc::
	msgbox HalunaGipfelliga_Halle_Text_Npc, MSGBOX_NPC
	end

HalunaGipfelliga_Halle_Text_Npc:
	.string "Die Top Vier warten noch auf\n"
	.string "ihren ersten Herausforderer.\l"
	.string "Komm mit acht Orden wieder!$"

HalunaGipfelliga_Halle_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_GIPFELLIGA_HALLE_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end
