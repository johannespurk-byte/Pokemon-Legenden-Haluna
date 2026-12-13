HalunaLianendorf_Ritual_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaLianendorf_Ritual_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaLianendorf_Ritual_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HalunaLianendorf_Ritual_OnWarp
	.byte 0

@ the totem Pokemon hides until the task of the site is done (tools/haluna_map/rites.py)
HalunaLianendorf_Ritual_OnTransition:
	setflag FLAG_TEMP_13
	callnative HalunaRite_OnTransition
	end

HalunaLianendorf_Ritual_OnWarp:
	map_script_2 VAR_TEMP_2, 0, HalunaLianendorf_Ritual_OnWarpFaceAltar
	.2byte 0

HalunaLianendorf_Ritual_OnWarpFaceAltar:
	setvar VAR_TEMP_2, 1
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	end

HalunaLianendorf_Ritual_OnLoad:
	callnative HalunaRite_OnLoad
	end

@ ---- the way in (from MAP_HALUNA_ROUTE_5) and out ----
HalunaLianendorf_Ritual_EventScript_Enter::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_LIANENDORF_RITUAL, 10, 24
	waitstate
	releaseall
	end

HalunaLianendorf_Ritual_EventScript_Leave::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_ROUTE_5, 22, 27
	waitstate
	releaseall
	end

HalunaLianendorf_Ritual_EventScript_Sign::
	msgbox HalunaLianendorf_Ritual_Text_Sign, MSGBOX_SIGN
	end

HalunaLianendorf_Ritual_EventScript_Pole::
	goto_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Ritual_EventScript_PoleLook
	goto_if_not_defeated TRAINER_SHAWN, HalunaLianendorf_Ritual_EventScript_PoleLook
	goto_if_not_defeated TRAINER_VIVIAN, HalunaLianendorf_Ritual_EventScript_PoleLook
	goto_if_not_defeated TRAINER_BEN, HalunaLianendorf_Ritual_EventScript_PoleLook
	lockall
	specialvar VAR_RESULT, HalunaRite_IsSolved
	goto_if_eq VAR_RESULT, TRUE, HalunaRites_EventScript_Waiting
	special HalunaRite_BufferLimit
	msgbox HalunaLianendorf_Ritual_Text_Rule, MSGBOX_DEFAULT
	goto HalunaRites_EventScript_AskReset
	end

HalunaLianendorf_Ritual_EventScript_PoleLook::
	msgbox HalunaLianendorf_Ritual_Text_Pole, MSGBOX_SIGN
	end

@ ---- Captain MAILE ----
HalunaLianendorf_Ritual_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MAUVILLE_GYM, HalunaLianendorf_Ritual_EventScript_CaptainAfter
	goto_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Ritual_EventScript_CaptainKing
	goto_if_not_defeated TRAINER_SHAWN, HalunaLianendorf_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_VIVIAN, HalunaLianendorf_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_BEN, HalunaLianendorf_Ritual_EventScript_CaptainStart
	specialvar VAR_RESULT, HalunaRite_IsSolved
	goto_if_eq VAR_RESULT, TRUE, HalunaLianendorf_Ritual_EventScript_CaptainTotem
	msgbox HalunaLianendorf_Ritual_Text_CaptainTorches, MSGBOX_DEFAULT
	special HalunaRite_BufferLimit
	msgbox HalunaLianendorf_Ritual_Text_Rule, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Ritual_EventScript_CaptainTotem::
	msgbox HalunaRites_Text_Waiting, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Ritual_EventScript_CaptainStart::
	msgbox HalunaLianendorf_Ritual_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Ritual_EventScript_CaptainKing::
	msgbox HalunaLianendorf_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Ritual_EventScript_CaptainAfter::
	msgbox HalunaLianendorf_Ritual_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the task of this site (src/haluna_rites.c, data/scripts/haluna_rites.inc) ----
HalunaLianendorf_Ritual_EventScript_Torch0::
	setvar VAR_0x8004, 0
	goto HalunaLianendorf_Ritual_EventScript_Torch
	end

HalunaLianendorf_Ritual_EventScript_Torch1::
	setvar VAR_0x8004, 1
	goto HalunaLianendorf_Ritual_EventScript_Torch
	end

HalunaLianendorf_Ritual_EventScript_Torch::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_5, HalunaRites_EventScript_Burning
	goto_if_not_defeated TRAINER_SHAWN, HalunaLianendorf_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_VIVIAN, HalunaLianendorf_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_BEN, HalunaLianendorf_Ritual_EventScript_TorchCold
	goto HalunaRites_EventScript_Torch
	end

HalunaLianendorf_Ritual_EventScript_TorchCold::
	msgbox HalunaLianendorf_Ritual_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaLianendorf_Ritual_EventScript_Spot0::
	setvar VAR_0x8004, 0
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot1::
	setvar VAR_0x8004, 1
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot2::
	setvar VAR_0x8004, 2
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot3::
	setvar VAR_0x8004, 3
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot4::
	setvar VAR_0x8004, 4
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot5::
	setvar VAR_0x8004, 5
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot6::
	setvar VAR_0x8004, 6
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot7::
	setvar VAR_0x8004, 7
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot8::
	setvar VAR_0x8004, 8
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot9::
	setvar VAR_0x8004, 9
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot10::
	setvar VAR_0x8004, 10
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot11::
	setvar VAR_0x8004, 11
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot12::
	setvar VAR_0x8004, 12
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot13::
	setvar VAR_0x8004, 13
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot14::
	setvar VAR_0x8004, 14
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot15::
	setvar VAR_0x8004, 15
	goto HalunaLianendorf_Ritual_EventScript_Spot
	end

HalunaLianendorf_Ritual_EventScript_Spot::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_5, HalunaRites_EventScript_ScentLook
	goto_if_not_defeated TRAINER_SHAWN, HalunaRites_EventScript_ScentLook
	goto_if_not_defeated TRAINER_VIVIAN, HalunaRites_EventScript_ScentLook
	goto_if_not_defeated TRAINER_BEN, HalunaRites_EventScript_ScentLook
	goto HalunaRites_EventScript_Scent
	end

HalunaLianendorf_Ritual_EventScript_RiteDone::
	lockall
	waitse
	playse SE_M_FLAME_WHEEL
	waitse
	msgbox HalunaLianendorf_Ritual_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNALIANENDORF_RITUAL_TOTEM
	playse SE_M_DETECT
	waitse
	releaseall
	end

@ ---- the totem Pokemon ----
HalunaLianendorf_Ritual_EventScript_Totem::
	lock
	msgbox HalunaLianendorf_Ritual_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_VICTREEBEL, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 2, 2, 0, 0, 0
	setwildbattle SPECIES_VICTREEBEL, 37
	setvar VAR_0x8004, 5
	special HalunaSetUpTotem
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaLianendorf_Ritual_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_5
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaLianendorf_Ritual_Text_TrialCleared, MSGBOX_DEFAULT
	msgbox HalunaLianendorf_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Ritual_EventScript_TotemStay::
	release
	end

@ ---- the three trial trainers ----
HalunaLianendorf_Ritual_EventScript_Jonas::
	trainerbattle_single TRAINER_SHAWN, HalunaLianendorf_Ritual_Text_JonasIntro, HalunaLianendorf_Ritual_Text_JonasDefeat
	msgbox HalunaLianendorf_Ritual_Text_JonasPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Ritual_EventScript_Rosa::
	trainerbattle_single TRAINER_VIVIAN, HalunaLianendorf_Ritual_Text_RosaIntro, HalunaLianendorf_Ritual_Text_RosaDefeat
	msgbox HalunaLianendorf_Ritual_Text_RosaPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Ritual_EventScript_Lukas::
	trainerbattle_single TRAINER_BEN, HalunaLianendorf_Ritual_Text_LukasIntro, HalunaLianendorf_Ritual_Text_LukasDefeat
	msgbox HalunaLianendorf_Ritual_Text_LukasPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Ritual_Text_JonasIntro:
	.string "Everything crawls and grows here.\n"
	.string "Wonderful!$"

HalunaLianendorf_Ritual_Text_JonasDefeat:
	.string "Trampled…$"

HalunaLianendorf_Ritual_Text_JonasPost:
	.string "Fomantis disguise themselves as\n"
	.string "leaves. Did you spot mine?$"

HalunaLianendorf_Ritual_Text_RosaIntro:
	.string "Can you smell the flowers? They make\n"
	.string "you so sleepy…$"

HalunaLianendorf_Ritual_Text_RosaDefeat:
	.string "Oh! You're wide awake!$"

HalunaLianendorf_Ritual_Text_RosaPost:
	.string "FLORA showed me how to make herbal\n"
	.string "tea.$"

HalunaLianendorf_Ritual_Text_LukasIntro:
	.string "I protect the Mistwood! Prove that you\n"
	.string "deserve it!$"

HalunaLianendorf_Ritual_Text_LukasDefeat:
	.string "You may pass.$"

HalunaLianendorf_Ritual_Text_LukasPost:
	.string "Respect nature, and nature will\n"
	.string "respect you.$"

HalunaLianendorf_Ritual_Text_Sign:
	.string "BLOSSOM GLADE\n"
	.string "Trial site of Vineville$"

HalunaLianendorf_Ritual_Text_Pole:
	.string "A huge carved totem pole.\p"
	.string "The islanders have left leis and\n"
	.string "shells at its foot.$"

HalunaLianendorf_Ritual_Text_Captain:
	.string "Welcome! I'm Captain MAILE.\p"
	.string "Here at the BLOSSOM GLADE, the\n"
	.string "ISLAND TRIAL of Vineville begins!\p"
	.string "First, defeat my three\n"
	.string "Vine Gardeners.\p"
	.string "Then master the task of this place.\n"
	.string "Only that calls the TOTEM!$"

HalunaLianendorf_Ritual_Text_CaptainTorches:
	.string "You beat all three Vine Gardeners!\p"
	.string "Now comes the task of this place.\n"
	.string "If you master it, the TOTEM POKéMON\l"
	.string "will appear on the mosaic.\p"
	.string "Careful: an aura boosts its\n"
	.string "ATK and DEF!\p"
	.string "And you can't run away from it!$"

HalunaLianendorf_Ritual_Text_CaptainKing:
	.string "The BLOSSOM GLADE\n"
	.string "has accepted you!\p"
	.string "Now go to the arena of\n"
	.string "Vineville.\p"
	.string "Island Queen FLORA is waiting\n"
	.string "there for the GRAND TRIAL!$"

HalunaLianendorf_Ritual_Text_CaptainAfter:
	.string "You defeated FLORA, too!\n"
	.string "The torches will burn for you forever.$"

HalunaLianendorf_Ritual_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It only burns for someone who has\n"
	.string "defeated all three\l"
	.string "Vine Gardeners.$"

HalunaLianendorf_Ritual_Text_Rule:
	.string "The TOTEM loves the rare SUN NECTAR.\p"
	.string "Three flowers on this glade hide a\n"
	.string "drop of it.\p"
	.string "Smell the flowers: the closer you\n"
	.string "are, the stronger the scent.\p"
	.string "But after {STR_VAR_1} wrong flowers the wind\n"
	.string "carries it somewhere else!$"

HalunaLianendorf_Ritual_Text_TotemAwakens:
	.string "All the torches are burning…\p"
	.string "Something stirs on the mosaic!$"

HalunaLianendorf_Ritual_Text_TotemAppears:
	.string "Petals whirl through the air…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaLianendorf_Ritual_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL\n"
	.string "of Vineville!$"
