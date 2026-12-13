HalunaThermalstadt_Ritual_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaThermalstadt_Ritual_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaThermalstadt_Ritual_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HalunaThermalstadt_Ritual_OnWarp
	.byte 0

@ the totem Pokemon hides until the task of the site is done (tools/haluna_map/rites.py)
HalunaThermalstadt_Ritual_OnTransition:
	setflag FLAG_TEMP_13
	callnative HalunaRite_OnTransition
	end

HalunaThermalstadt_Ritual_OnWarp:
	map_script_2 VAR_TEMP_2, 0, HalunaThermalstadt_Ritual_OnWarpFaceAltar
	.2byte 0

HalunaThermalstadt_Ritual_OnWarpFaceAltar:
	setvar VAR_TEMP_2, 1
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	end

HalunaThermalstadt_Ritual_OnLoad:
	callnative HalunaRite_OnLoad
	end

@ ---- the way in (from MAP_HALUNA_GLUTKRATER) and out ----
HalunaThermalstadt_Ritual_EventScript_Enter::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_THERMALSTADT_RITUAL, 10, 24
	waitstate
	releaseall
	end

HalunaThermalstadt_Ritual_EventScript_Leave::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_GLUTKRATER, 29, 17
	waitstate
	releaseall
	end

HalunaThermalstadt_Ritual_EventScript_Sign::
	msgbox HalunaThermalstadt_Ritual_Text_Sign, MSGBOX_SIGN
	end

HalunaThermalstadt_Ritual_EventScript_Pole::
	goto_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Ritual_EventScript_PoleLook
	goto_if_not_defeated TRAINER_COLE, HalunaThermalstadt_Ritual_EventScript_PoleLook
	goto_if_not_defeated TRAINER_GERALD, HalunaThermalstadt_Ritual_EventScript_PoleLook
	goto_if_not_defeated TRAINER_AXLE, HalunaThermalstadt_Ritual_EventScript_PoleLook
	lockall
	specialvar VAR_RESULT, HalunaRite_IsSolved
	goto_if_eq VAR_RESULT, TRUE, HalunaRites_EventScript_Waiting
	special HalunaRite_BufferLimit
	msgbox HalunaThermalstadt_Ritual_Text_Rule, MSGBOX_DEFAULT
	goto HalunaRites_EventScript_AskReset
	end

HalunaThermalstadt_Ritual_EventScript_PoleLook::
	msgbox HalunaThermalstadt_Ritual_Text_Pole, MSGBOX_SIGN
	end

@ ---- Captain KIANA ----
HalunaThermalstadt_Ritual_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_LAVARIDGE_GYM, HalunaThermalstadt_Ritual_EventScript_CaptainAfter
	goto_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Ritual_EventScript_CaptainKing
	goto_if_not_defeated TRAINER_COLE, HalunaThermalstadt_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_GERALD, HalunaThermalstadt_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_AXLE, HalunaThermalstadt_Ritual_EventScript_CaptainStart
	specialvar VAR_RESULT, HalunaRite_IsSolved
	goto_if_eq VAR_RESULT, TRUE, HalunaThermalstadt_Ritual_EventScript_CaptainTotem
	msgbox HalunaThermalstadt_Ritual_Text_CaptainTorches, MSGBOX_DEFAULT
	special HalunaRite_BufferLimit
	msgbox HalunaThermalstadt_Ritual_Text_Rule, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Ritual_EventScript_CaptainTotem::
	msgbox HalunaRites_Text_Waiting, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Ritual_EventScript_CaptainStart::
	msgbox HalunaThermalstadt_Ritual_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Ritual_EventScript_CaptainKing::
	msgbox HalunaThermalstadt_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Ritual_EventScript_CaptainAfter::
	msgbox HalunaThermalstadt_Ritual_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the task of this site (src/haluna_rites.c, data/scripts/haluna_rites.inc) ----
HalunaThermalstadt_Ritual_EventScript_Torch0::
	setvar VAR_0x8004, 0
	goto HalunaThermalstadt_Ritual_EventScript_Torch
	end

HalunaThermalstadt_Ritual_EventScript_Torch1::
	setvar VAR_0x8004, 1
	goto HalunaThermalstadt_Ritual_EventScript_Torch
	end

HalunaThermalstadt_Ritual_EventScript_Torch2::
	setvar VAR_0x8004, 2
	goto HalunaThermalstadt_Ritual_EventScript_Torch
	end

HalunaThermalstadt_Ritual_EventScript_Torch3::
	setvar VAR_0x8004, 3
	goto HalunaThermalstadt_Ritual_EventScript_Torch
	end

HalunaThermalstadt_Ritual_EventScript_Torch4::
	setvar VAR_0x8004, 4
	goto HalunaThermalstadt_Ritual_EventScript_Torch
	end

HalunaThermalstadt_Ritual_EventScript_Torch::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_3, HalunaRites_EventScript_Burning
	goto_if_not_defeated TRAINER_COLE, HalunaThermalstadt_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_GERALD, HalunaThermalstadt_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_AXLE, HalunaThermalstadt_Ritual_EventScript_TorchCold
	goto HalunaRites_EventScript_Torch
	end

HalunaThermalstadt_Ritual_EventScript_TorchCold::
	msgbox HalunaThermalstadt_Ritual_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaThermalstadt_Ritual_EventScript_RiteDone::
	lockall
	waitse
	playse SE_M_FLAME_WHEEL
	waitse
	msgbox HalunaThermalstadt_Ritual_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNATHERMALSTADT_RITUAL_TOTEM
	playse SE_M_DETECT
	waitse
	releaseall
	end

@ ---- the totem Pokemon ----
HalunaThermalstadt_Ritual_EventScript_Totem::
	lock
	msgbox HalunaThermalstadt_Ritual_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_HOUNDOOM, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 0, 0, 0, 2
	setwildbattle SPECIES_HOUNDOOM, 25
	setvar VAR_0x8004, 3
	special HalunaSetUpTotem
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaThermalstadt_Ritual_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_3
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaThermalstadt_Ritual_Text_TrialCleared, MSGBOX_DEFAULT
	msgbox HalunaThermalstadt_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Ritual_EventScript_TotemStay::
	release
	end

@ ---- the three trial trainers ----
HalunaThermalstadt_Ritual_EventScript_Finn::
	trainerbattle_single TRAINER_COLE, HalunaThermalstadt_Ritual_Text_FinnIntro, HalunaThermalstadt_Ritual_Text_FinnDefeat
	msgbox HalunaThermalstadt_Ritual_Text_FinnPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Ritual_EventScript_Lena::
	trainerbattle_single TRAINER_GERALD, HalunaThermalstadt_Ritual_Text_LenaIntro, HalunaThermalstadt_Ritual_Text_LenaDefeat
	msgbox HalunaThermalstadt_Ritual_Text_LenaPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Ritual_EventScript_Karl::
	trainerbattle_single TRAINER_AXLE, HalunaThermalstadt_Ritual_Text_KarlIntro, HalunaThermalstadt_Ritual_Text_KarlDefeat
	msgbox HalunaThermalstadt_Ritual_Text_KarlPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Ritual_Text_FinnIntro:
	.string "I juggle fire! And soon you, too!$"

HalunaThermalstadt_Ritual_Text_FinnDefeat:
	.string "Ouch, burned!$"

HalunaThermalstadt_Ritual_Text_FinnPost:
	.string "HELIOS is way hotter than me!$"

HalunaThermalstadt_Ritual_Text_LenaIntro:
	.string "After a soak in the spring, I'm all\n"
	.string "warmed up!$"

HalunaThermalstadt_Ritual_Text_LenaDefeat:
	.string "Now I need another bath!$"

HalunaThermalstadt_Ritual_Text_LenaPost:
	.string "Fackli is so cute, right? And it\n"
	.string "doesn't bite. Usually.$"

HalunaThermalstadt_Ritual_Text_KarlIntro:
	.string "I've got coal in my backpack. For my\n"
	.string "Pokémon!$"

HalunaThermalstadt_Ritual_Text_KarlDefeat:
	.string "Ashes to ashes…$"

HalunaThermalstadt_Ritual_Text_KarlPost:
	.string "Torkoal smokes more than any chimney\n"
	.string "around here.$"

HalunaThermalstadt_Ritual_Text_Sign:
	.string "LAVA ALTAR\n"
	.string "Trial site of Thermal City$"

HalunaThermalstadt_Ritual_Text_Pole:
	.string "A huge carved totem pole.\p"
	.string "The islanders have left leis and\n"
	.string "shells at its foot.$"

HalunaThermalstadt_Ritual_Text_Captain:
	.string "Welcome! I'm Captain KIANA.\p"
	.string "Here at the LAVA ALTAR, the\n"
	.string "ISLAND TRIAL of Thermal City begins!\p"
	.string "First, defeat my three\n"
	.string "Ember Guards.\p"
	.string "Then master the task of this place.\n"
	.string "Only that calls the TOTEM!$"

HalunaThermalstadt_Ritual_Text_CaptainTorches:
	.string "You beat all three Ember Guards!\p"
	.string "Now comes the task of this place.\n"
	.string "If you master it, the TOTEM POKéMON\l"
	.string "will appear on the mosaic.\p"
	.string "Careful: an aura boosts its\n"
	.string "SP. DEF!\p"
	.string "And you can't run away from it!$"

HalunaThermalstadt_Ritual_Text_CaptainKing:
	.string "The LAVA ALTAR\n"
	.string "has accepted you!\p"
	.string "Now go to the arena of\n"
	.string "Thermal City.\p"
	.string "Island King HELIOS is waiting\n"
	.string "there for the GRAND TRIAL!$"

HalunaThermalstadt_Ritual_Text_CaptainAfter:
	.string "You defeated HELIOS, too!\n"
	.string "The torches will burn for you forever.$"

HalunaThermalstadt_Ritual_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It only burns for someone who has\n"
	.string "defeated all three\l"
	.string "Ember Guards.$"

HalunaThermalstadt_Ritual_Text_Rule:
	.string "Five torches in a ring, and the same\n"
	.string "lava feeds them all.\p"
	.string "Touch one, and its two neighbours\n"
	.string "change as well:\p"
	.string "What burns goes out, what is cold\n"
	.string "starts to burn.\p"
	.string "All five must burn at once!$"

HalunaThermalstadt_Ritual_Text_TotemAwakens:
	.string "All the torches are burning…\p"
	.string "Something stirs on the mosaic!$"

HalunaThermalstadt_Ritual_Text_TotemAppears:
	.string "Toxic steam rises up…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaThermalstadt_Ritual_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL\n"
	.string "of Thermal City!$"
