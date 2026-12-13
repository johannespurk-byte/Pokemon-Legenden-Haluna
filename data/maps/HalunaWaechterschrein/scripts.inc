HalunaWaechterschrein_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaWaechterschrein_OnTransition
	.byte 0

HalunaWaechterschrein_OnTransition:
	setflag FLAG_TEMP_14
	setflag FLAG_TEMP_15
	setflag FLAG_TEMP_16
	setflag FLAG_TEMP_17
	end

HalunaWaechterschrein_EventScript_TapuKoko::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TAPU_KOKO, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TAPU_KOKO, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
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
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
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
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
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
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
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

@ ---- call stones of the Tapus ----
HalunaWaechterschrein_EventScript_CallKoko::
	lockall
	goto_if_set FLAG_HALUNA_MET_TAPU_KOKO, HalunaWaechterschrein_EventScript_CallQuiet
	setvar VAR_0x8004, TYPE_ELECTRIC
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaWaechterschrein_EventScript_CallKokoNeed
	msgbox HalunaWaechterschrein_Text_CallKoko, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_14
	addobject LOCALID_HALUNA_TAPU_KOKO
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaWaechterschrein_EventScript_CallKokoNeed::
	msgbox HalunaWaechterschrein_Text_CallKokoNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallKokoNeed:
	.string "A call stone with the sign of\n"
	.string "TAPU KOKO.\p"
	.string "Only a ELECTRIC POKéMON can call it.$"

HalunaWaechterschrein_Text_CallKoko:
	.string "Your ELECTRIC POKéMON answers the\n"
	.string "old call…\p"
	.string "TAPU KOKO appears!$"

HalunaWaechterschrein_EventScript_CallLele::
	lockall
	goto_if_set FLAG_HALUNA_MET_TAPU_LELE, HalunaWaechterschrein_EventScript_CallQuiet
	setvar VAR_0x8004, TYPE_PSYCHIC
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaWaechterschrein_EventScript_CallLeleNeed
	msgbox HalunaWaechterschrein_Text_CallLele, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_15
	addobject LOCALID_HALUNA_TAPU_LELE
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaWaechterschrein_EventScript_CallLeleNeed::
	msgbox HalunaWaechterschrein_Text_CallLeleNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallLeleNeed:
	.string "A call stone with the sign of\n"
	.string "TAPU LELE.\p"
	.string "Only a PSYCHIC POKéMON can call it.$"

HalunaWaechterschrein_Text_CallLele:
	.string "Your PSYCHIC POKéMON answers the\n"
	.string "old call…\p"
	.string "TAPU LELE appears!$"

HalunaWaechterschrein_EventScript_CallBulu::
	lockall
	goto_if_set FLAG_HALUNA_MET_TAPU_BULU, HalunaWaechterschrein_EventScript_CallQuiet
	setvar VAR_0x8004, TYPE_GRASS
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaWaechterschrein_EventScript_CallBuluNeed
	msgbox HalunaWaechterschrein_Text_CallBulu, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_16
	addobject LOCALID_HALUNA_TAPU_BULU
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaWaechterschrein_EventScript_CallBuluNeed::
	msgbox HalunaWaechterschrein_Text_CallBuluNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallBuluNeed:
	.string "A call stone with the sign of\n"
	.string "TAPU BULU.\p"
	.string "Only a GRASS POKéMON can call it.$"

HalunaWaechterschrein_Text_CallBulu:
	.string "Your GRASS POKéMON answers the\n"
	.string "old call…\p"
	.string "TAPU BULU appears!$"

HalunaWaechterschrein_EventScript_CallFini::
	lockall
	goto_if_set FLAG_HALUNA_MET_TAPU_FINI, HalunaWaechterschrein_EventScript_CallQuiet
	setvar VAR_0x8004, TYPE_WATER
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaWaechterschrein_EventScript_CallFiniNeed
	msgbox HalunaWaechterschrein_Text_CallFini, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_17
	addobject LOCALID_HALUNA_TAPU_FINI
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaWaechterschrein_EventScript_CallFiniNeed::
	msgbox HalunaWaechterschrein_Text_CallFiniNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallFiniNeed:
	.string "A call stone with the sign of\n"
	.string "TAPU FINI.\p"
	.string "Only a WATER POKéMON can call it.$"

HalunaWaechterschrein_Text_CallFini:
	.string "Your WATER POKéMON answers the\n"
	.string "old call…\p"
	.string "TAPU FINI appears!$"

HalunaWaechterschrein_EventScript_CallQuiet::
	msgbox HalunaWaechterschrein_Text_CallQuiet, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallQuiet:
	.string "The call stone is quiet.$"
