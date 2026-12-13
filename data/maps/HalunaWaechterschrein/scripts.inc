HalunaWaechterschrein_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaWaechterschrein_OnTransition
	.byte 0

HalunaWaechterschrein_OnTransition:
	setflag FLAG_TEMP_14
	setflag FLAG_TEMP_15
	setflag FLAG_TEMP_16
	setflag FLAG_TEMP_17
	end

HalunaWaechterschrein_EventScript_Tikivolt::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TIKIVOLT, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TIKIVOLT, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_Tikivolt_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_Tikivolt_Stay
	setflag FLAG_HALUNA_MET_TIKIVOLT
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_Tikivolt_Stay::
	release
	end

HalunaWaechterschrein_EventScript_Traumoai::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TRAUMOAI, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TRAUMOAI, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_Traumoai_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_Traumoai_Stay
	setflag FLAG_HALUNA_MET_TRAUMOAI
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_Traumoai_Stay::
	release
	end

HalunaWaechterschrein_EventScript_Urwaleon::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_URWALEON, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_URWALEON, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_Urwaleon_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_Urwaleon_Stay
	setflag FLAG_HALUNA_MET_URWALEON
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_Urwaleon_Stay::
	release
	end

HalunaWaechterschrein_EventScript_Atollora::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_ATOLLORA, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_ATOLLORA, 70
	setvar VAR_0x8004, 0
	special HalunaScaleWildBattle   @ at least this level, else the highest of the party
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_Atollora_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_Atollora_Stay
	setflag FLAG_HALUNA_MET_ATOLLORA
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_Atollora_Stay::
	release
	end

HalunaWaechterschrein_EventScript_Priestess::
	msgbox HalunaWaechterschrein_Text_Priestess, MSGBOX_NPC
	end

HalunaWaechterschrein_Text_Priestess:
	.string "Welcome to the Guardian Shrine.\p"
	.string "Here rest the four great guardians\n"
	.string "of the Haluna Archipelago.\p"
	.string "They only battle Trainers who have\n"
	.string "conquered the Summit League. Show\l"
	.string "them your strength!$"

@ ---- call stones of the guardians ----
HalunaWaechterschrein_EventScript_CallTikivolt::
	lockall
	goto_if_set FLAG_HALUNA_MET_TIKIVOLT, HalunaWaechterschrein_EventScript_CallQuiet
	setvar VAR_0x8004, TYPE_ELECTRIC
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaWaechterschrein_EventScript_CallTikivoltNeed
	msgbox HalunaWaechterschrein_Text_CallTikivolt, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_14
	addobject LOCALID_HALUNA_TIKIVOLT
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaWaechterschrein_EventScript_CallTikivoltNeed::
	msgbox HalunaWaechterschrein_Text_CallTikivoltNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallTikivoltNeed:
	.string "A call stone with the sign of\n"
	.string "TIKIVOLT.\p"
	.string "Only a ELECTRIC POKéMON can call it.$"

HalunaWaechterschrein_Text_CallTikivolt:
	.string "Your ELECTRIC POKéMON answers the\n"
	.string "old call…\p"
	.string "TIKIVOLT appears!$"

HalunaWaechterschrein_EventScript_CallTraumoai::
	lockall
	goto_if_set FLAG_HALUNA_MET_TRAUMOAI, HalunaWaechterschrein_EventScript_CallQuiet
	setvar VAR_0x8004, TYPE_PSYCHIC
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaWaechterschrein_EventScript_CallTraumoaiNeed
	msgbox HalunaWaechterschrein_Text_CallTraumoai, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_15
	addobject LOCALID_HALUNA_TRAUMOAI
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaWaechterschrein_EventScript_CallTraumoaiNeed::
	msgbox HalunaWaechterschrein_Text_CallTraumoaiNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallTraumoaiNeed:
	.string "A call stone with the sign of\n"
	.string "TRAUMOAI.\p"
	.string "Only a PSYCHIC POKéMON can call it.$"

HalunaWaechterschrein_Text_CallTraumoai:
	.string "Your PSYCHIC POKéMON answers the\n"
	.string "old call…\p"
	.string "TRAUMOAI appears!$"

HalunaWaechterschrein_EventScript_CallUrwaleon::
	lockall
	goto_if_set FLAG_HALUNA_MET_URWALEON, HalunaWaechterschrein_EventScript_CallQuiet
	setvar VAR_0x8004, TYPE_GRASS
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaWaechterschrein_EventScript_CallUrwaleonNeed
	msgbox HalunaWaechterschrein_Text_CallUrwaleon, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_16
	addobject LOCALID_HALUNA_URWALEON
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaWaechterschrein_EventScript_CallUrwaleonNeed::
	msgbox HalunaWaechterschrein_Text_CallUrwaleonNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallUrwaleonNeed:
	.string "A call stone with the sign of\n"
	.string "URWALEON.\p"
	.string "Only a GRASS POKéMON can call it.$"

HalunaWaechterschrein_Text_CallUrwaleon:
	.string "Your GRASS POKéMON answers the\n"
	.string "old call…\p"
	.string "URWALEON appears!$"

HalunaWaechterschrein_EventScript_CallAtollora::
	lockall
	goto_if_set FLAG_HALUNA_MET_ATOLLORA, HalunaWaechterschrein_EventScript_CallQuiet
	setvar VAR_0x8004, TYPE_WATER
	specialvar VAR_RESULT, HalunaParty_HasType
	goto_if_eq VAR_RESULT, FALSE, HalunaWaechterschrein_EventScript_CallAtolloraNeed
	msgbox HalunaWaechterschrein_Text_CallAtollora, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_17
	addobject LOCALID_HALUNA_ATOLLORA
	playse SE_M_DETECT
	waitse
	releaseall
	end

HalunaWaechterschrein_EventScript_CallAtolloraNeed::
	msgbox HalunaWaechterschrein_Text_CallAtolloraNeed, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallAtolloraNeed:
	.string "A call stone with the sign of\n"
	.string "ATOLLORA.\p"
	.string "Only a WATER POKéMON can call it.$"

HalunaWaechterschrein_Text_CallAtollora:
	.string "Your WATER POKéMON answers the\n"
	.string "old call…\p"
	.string "ATOLLORA appears!$"

HalunaWaechterschrein_EventScript_CallQuiet::
	msgbox HalunaWaechterschrein_Text_CallQuiet, MSGBOX_DEFAULT
	releaseall
	end

HalunaWaechterschrein_Text_CallQuiet:
	.string "The call stone is quiet.$"
