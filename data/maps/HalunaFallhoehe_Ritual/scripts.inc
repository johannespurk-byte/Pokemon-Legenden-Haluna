HalunaFallhoehe_Ritual_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaFallhoehe_Ritual_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaFallhoehe_Ritual_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HalunaFallhoehe_Ritual_OnWarp
	.byte 0

@ the totem Pokemon hides until the task of the site is done (tools/haluna_map/rites.py)
HalunaFallhoehe_Ritual_OnTransition:
	setflag FLAG_TEMP_13
	callnative HalunaRite_OnTransition
	end

HalunaFallhoehe_Ritual_OnWarp:
	map_script_2 VAR_TEMP_2, 0, HalunaFallhoehe_Ritual_OnWarpFaceAltar
	.2byte 0

HalunaFallhoehe_Ritual_OnWarpFaceAltar:
	setvar VAR_TEMP_2, 1
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	end

HalunaFallhoehe_Ritual_OnLoad:
	callnative HalunaRite_OnLoad
	end

@ ---- the way in (from MAP_HALUNA_FALLHOEHE) and out ----
HalunaFallhoehe_Ritual_EventScript_Enter::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_FALLHOEHE_RITUAL, 10, 24
	waitstate
	releaseall
	end

HalunaFallhoehe_Ritual_EventScript_Leave::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_FALLHOEHE, 14, 23
	waitstate
	releaseall
	end

HalunaFallhoehe_Ritual_EventScript_Sign::
	msgbox HalunaFallhoehe_Ritual_Text_Sign, MSGBOX_SIGN
	end

HalunaFallhoehe_Ritual_EventScript_Pole::
	goto_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Ritual_EventScript_PoleLook
	goto_if_not_defeated TRAINER_JARED, HalunaFallhoehe_Ritual_EventScript_PoleLook
	goto_if_not_defeated TRAINER_FLINT, HalunaFallhoehe_Ritual_EventScript_PoleLook
	goto_if_not_defeated TRAINER_ASHLEY, HalunaFallhoehe_Ritual_EventScript_PoleLook
	lockall
	specialvar VAR_RESULT, HalunaRite_IsSolved
	goto_if_eq VAR_RESULT, TRUE, HalunaRites_EventScript_Waiting
	special HalunaRite_BufferLimit
	msgbox HalunaFallhoehe_Ritual_Text_Rule, MSGBOX_DEFAULT
	goto HalunaRites_EventScript_AskReset
	end

HalunaFallhoehe_Ritual_EventScript_PoleLook::
	msgbox HalunaFallhoehe_Ritual_Text_Pole, MSGBOX_SIGN
	end

@ ---- Captain AURO ----
HalunaFallhoehe_Ritual_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_FORTREE_GYM, HalunaFallhoehe_Ritual_EventScript_CaptainAfter
	goto_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Ritual_EventScript_CaptainKing
	goto_if_not_defeated TRAINER_JARED, HalunaFallhoehe_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_FLINT, HalunaFallhoehe_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_ASHLEY, HalunaFallhoehe_Ritual_EventScript_CaptainStart
	specialvar VAR_RESULT, HalunaRite_IsSolved
	goto_if_eq VAR_RESULT, TRUE, HalunaFallhoehe_Ritual_EventScript_CaptainTotem
	msgbox HalunaFallhoehe_Ritual_Text_CaptainTorches, MSGBOX_DEFAULT
	special HalunaRite_BufferLimit
	msgbox HalunaFallhoehe_Ritual_Text_Rule, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Ritual_EventScript_CaptainTotem::
	msgbox HalunaRites_Text_Waiting, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Ritual_EventScript_CaptainStart::
	msgbox HalunaFallhoehe_Ritual_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Ritual_EventScript_CaptainKing::
	msgbox HalunaFallhoehe_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Ritual_EventScript_CaptainAfter::
	msgbox HalunaFallhoehe_Ritual_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the task of this site (src/haluna_rites.c, data/scripts/haluna_rites.inc) ----
HalunaFallhoehe_Ritual_EventScript_Torch0::
	setvar VAR_0x8004, 0
	goto HalunaFallhoehe_Ritual_EventScript_Torch
	end

HalunaFallhoehe_Ritual_EventScript_Torch1::
	setvar VAR_0x8004, 1
	goto HalunaFallhoehe_Ritual_EventScript_Torch
	end

HalunaFallhoehe_Ritual_EventScript_Torch2::
	setvar VAR_0x8004, 2
	goto HalunaFallhoehe_Ritual_EventScript_Torch
	end

HalunaFallhoehe_Ritual_EventScript_Torch3::
	setvar VAR_0x8004, 3
	goto HalunaFallhoehe_Ritual_EventScript_Torch
	end

HalunaFallhoehe_Ritual_EventScript_Torch4::
	setvar VAR_0x8004, 4
	goto HalunaFallhoehe_Ritual_EventScript_Torch
	end

HalunaFallhoehe_Ritual_EventScript_Torch5::
	setvar VAR_0x8004, 5
	goto HalunaFallhoehe_Ritual_EventScript_Torch
	end

HalunaFallhoehe_Ritual_EventScript_Torch::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_4, HalunaRites_EventScript_Burning
	goto_if_not_defeated TRAINER_JARED, HalunaFallhoehe_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_FLINT, HalunaFallhoehe_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_ASHLEY, HalunaFallhoehe_Ritual_EventScript_TorchCold
	goto HalunaRites_EventScript_Torch
	end

HalunaFallhoehe_Ritual_EventScript_TorchCold::
	msgbox HalunaFallhoehe_Ritual_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaFallhoehe_Ritual_EventScript_RiteDone::
	lockall
	waitse
	playse SE_M_FLAME_WHEEL
	waitse
	msgbox HalunaFallhoehe_Ritual_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNAFALLHOEHE_RITUAL_TOTEM
	playse SE_M_DETECT
	waitse
	releaseall
	end

@ ---- the totem Pokemon ----
HalunaFallhoehe_Ritual_EventScript_Totem::
	lock
	msgbox HalunaFallhoehe_Ritual_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_CORVIKNIGHT, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 2, 0, 0, 0, 0
	setwildbattle SPECIES_CORVIKNIGHT, 31
	setvar VAR_0x8004, 4
	special HalunaSetUpTotem
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaFallhoehe_Ritual_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_4
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaFallhoehe_Ritual_Text_TrialCleared, MSGBOX_DEFAULT
	msgbox HalunaFallhoehe_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Ritual_EventScript_TotemStay::
	release
	end

@ ---- the three trial trainers ----
HalunaFallhoehe_Ritual_EventScript_Paul::
	trainerbattle_single TRAINER_JARED, HalunaFallhoehe_Ritual_Text_PaulIntro, HalunaFallhoehe_Ritual_Text_PaulDefeat
	msgbox HalunaFallhoehe_Ritual_Text_PaulPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Ritual_EventScript_Tobi::
	trainerbattle_single TRAINER_FLINT, HalunaFallhoehe_Ritual_Text_TobiIntro, HalunaFallhoehe_Ritual_Text_TobiDefeat
	msgbox HalunaFallhoehe_Ritual_Text_TobiPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Ritual_EventScript_Mira::
	trainerbattle_single TRAINER_ASHLEY, HalunaFallhoehe_Ritual_Text_MiraIntro, HalunaFallhoehe_Ritual_Text_MiraDefeat
	msgbox HalunaFallhoehe_Ritual_Text_MiraPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Ritual_Text_PaulIntro:
	.string "My birds can see you from far away!$"

HalunaFallhoehe_Ritual_Text_PaulDefeat:
	.string "Crash landing!$"

HalunaFallhoehe_Ritual_Text_PaulPost:
	.string "The higher you climb, the stronger the\n"
	.string "wind gets. Hold on to your hat!$"

HalunaFallhoehe_Ritual_Text_TobiIntro:
	.string "I camp by the waterfall every night.\n"
	.string "I'm in top shape!$"

HalunaFallhoehe_Ritual_Text_TobiDefeat:
	.string "Tent packed up…$"

HalunaFallhoehe_Ritual_Text_TobiPost:
	.string "At night my Fletchinder warms the\n"
	.string "whole tent. So cozy!$"

HalunaFallhoehe_Ritual_Text_MiraIntro:
	.string "My umbrella protects me from the spray.\n"
	.string "And from you!$"

HalunaFallhoehe_Ritual_Text_MiraDefeat:
	.string "My umbrella flipped inside out!$"

HalunaFallhoehe_Ritual_Text_MiraPost:
	.string "Masquerain can't fly with wet wings.\n"
	.string "So I share my umbrella!$"

HalunaFallhoehe_Ritual_Text_Sign:
	.string "WIND TERRACES\n"
	.string "Trial site of Falltop$"

HalunaFallhoehe_Ritual_Text_Pole:
	.string "A huge carved totem pole.\p"
	.string "The islanders have left leis and\n"
	.string "shells at its foot.$"

HalunaFallhoehe_Ritual_Text_Captain:
	.string "Welcome! I'm Captain AURO.\p"
	.string "Here at the WIND TERRACES, the\n"
	.string "ISLAND TRIAL of Falltop begins!\p"
	.string "First, defeat my three\n"
	.string "Wind Riders.\p"
	.string "Then master the task of this place.\n"
	.string "Only that calls the TOTEM!$"

HalunaFallhoehe_Ritual_Text_CaptainTorches:
	.string "You beat all three Wind Riders!\p"
	.string "Now comes the task of this place.\n"
	.string "If you master it, the TOTEM POKéMON\l"
	.string "will appear on the mosaic.\p"
	.string "Careful: an aura boosts its\n"
	.string "ATK!\p"
	.string "And you can't run away from it!$"

HalunaFallhoehe_Ritual_Text_CaptainKing:
	.string "The WIND TERRACES\n"
	.string "has accepted you!\p"
	.string "Now go to the arena of\n"
	.string "Falltop.\p"
	.string "Island King FALKO is waiting\n"
	.string "there for the GRAND TRIAL!$"

HalunaFallhoehe_Ritual_Text_CaptainAfter:
	.string "You defeated FALKO, too!\n"
	.string "The torches will burn for you forever.$"

HalunaFallhoehe_Ritual_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It only burns for someone who has\n"
	.string "defeated all three\l"
	.string "Wind Riders.$"

HalunaFallhoehe_Ritual_Text_Rule:
	.string "Six torches stand in the wind.\p"
	.string "Light one, and the gust puts out the\n"
	.string "torch next to it on that side.\p"
	.string "Then the wind turns: east, south,\n"
	.string "west, north, and east again.\p"
	.string "The first gust blows to the east.\n"
	.string "All six must burn!$"

HalunaFallhoehe_Ritual_Text_TotemAwakens:
	.string "All the torches are burning…\p"
	.string "Something stirs on the mosaic!$"

HalunaFallhoehe_Ritual_Text_TotemAppears:
	.string "A storm sweeps over the altar…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaFallhoehe_Ritual_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL\n"
	.string "of Falltop!$"
