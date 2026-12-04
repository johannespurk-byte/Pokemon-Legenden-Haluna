HalunaWaechterschrein_MapScripts::
	.byte 0

HalunaWaechterschrein_EventScript_TapuKoko::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TAPU_KOKO, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TAPU_KOKO, 70
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_TapuKoko_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_TapuKoko_Stay
	setflag FLAG_HALUNA_MET_TAPU_KOKO
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_TapuKoko_Stay::
	release
	end

HalunaWaechterschrein_EventScript_TapuLele::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TAPU_LELE, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TAPU_LELE, 70
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_TapuLele_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_TapuLele_Stay
	setflag FLAG_HALUNA_MET_TAPU_LELE
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_TapuLele_Stay::
	release
	end

HalunaWaechterschrein_EventScript_TapuBulu::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TAPU_BULU, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TAPU_BULU, 70
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_TapuBulu_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_TapuBulu_Stay
	setflag FLAG_HALUNA_MET_TAPU_BULU
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_TapuBulu_Stay::
	release
	end

HalunaWaechterschrein_EventScript_TapuFini::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TAPU_FINI, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TAPU_FINI, 70
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_TapuFini_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_TapuFini_Stay
	setflag FLAG_HALUNA_MET_TAPU_FINI
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_TapuFini_Stay::
	release
	end

HalunaWaechterschrein_EventScript_Priestess::
	msgbox HalunaWaechterschrein_Text_Priestess, MSGBOX_NPC
	end

HalunaWaechterschrein_Text_Priestess:
	.string "Welcome to the Guardian Shrine.\p"
	.string "Here rest the four Tapu, the guardians\n"
	.string "of the Haluna Archipelago.\p"
	.string "They only battle Trainers who have\n"
	.string "conquered the Summit League. Show\l"
	.string "them your strength!$"
