HalunaPalmenhain_Ritual_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPalmenhain_Ritual_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaPalmenhain_Ritual_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HalunaPalmenhain_Ritual_OnWarp
	.byte 0

@ the totem Pokemon hides until both torches burn (again after a lost or interrupted battle)
HalunaPalmenhain_Ritual_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaPalmenhain_Ritual_OnWarp:
	map_script_2 VAR_TEMP_2, 0, HalunaPalmenhain_Ritual_OnWarpFaceAltar
	.2byte 0

HalunaPalmenhain_Ritual_OnWarpFaceAltar:
	setvar VAR_TEMP_2, 1
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	end

HalunaPalmenhain_Ritual_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Ritual_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Ritual_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaPalmenhain_Ritual_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaPalmenhain_Ritual_EventScript_LightRight
	end

HalunaPalmenhain_Ritual_EventScript_LightLeft::
	setmetatile 6, 7, 987, TRUE
	setmetatile 6, 8, 988, TRUE
	return

HalunaPalmenhain_Ritual_EventScript_LightRight::
	setmetatile 14, 7, 987, TRUE
	setmetatile 14, 8, 988, TRUE
	return

@ ---- the way in (from MAP_HALUNA_ROUTE_1) and out ----
HalunaPalmenhain_Ritual_EventScript_Enter::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_PALMENHAIN_RITUAL, 10, 24
	waitstate
	releaseall
	end

HalunaPalmenhain_Ritual_EventScript_Leave::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_ROUTE_1, 3, 22
	waitstate
	releaseall
	end

HalunaPalmenhain_Ritual_EventScript_Sign::
	msgbox HalunaPalmenhain_Ritual_Text_Sign, MSGBOX_SIGN
	end

HalunaPalmenhain_Ritual_EventScript_Pole::
	msgbox HalunaPalmenhain_Ritual_Text_Pole, MSGBOX_SIGN
	end

@ ---- Captain MARLIN ----
HalunaPalmenhain_Ritual_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_RUSTBORO_GYM, HalunaPalmenhain_Ritual_EventScript_CaptainAfter
	goto_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Ritual_EventScript_CaptainKing
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Ritual_EventScript_CaptainStart
	msgbox HalunaPalmenhain_Ritual_Text_CaptainTorches, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Ritual_EventScript_CaptainStart::
	msgbox HalunaPalmenhain_Ritual_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Ritual_EventScript_CaptainKing::
	msgbox HalunaPalmenhain_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Ritual_EventScript_CaptainAfter::
	msgbox HalunaPalmenhain_Ritual_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the tiki torches: both lit -> the totem Pokemon appears on the mosaic ----
HalunaPalmenhain_Ritual_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaPalmenhain_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaPalmenhain_Ritual_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaPalmenhain_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaPalmenhain_Ritual_EventScript_TorchCheck
	end

HalunaPalmenhain_Ritual_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaPalmenhain_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaPalmenhain_Ritual_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaPalmenhain_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaPalmenhain_Ritual_EventScript_TorchCheck
	end

HalunaPalmenhain_Ritual_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaPalmenhain_Ritual_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaPalmenhain_Ritual_EventScript_TorchDone
	msgbox HalunaPalmenhain_Ritual_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNAPALMENHAIN_RITUAL_TOTEM
	playse SE_M_DETECT
	waitse
HalunaPalmenhain_Ritual_EventScript_TorchDone::
	releaseall
	end

HalunaPalmenhain_Ritual_EventScript_TorchBurning::
	msgbox HalunaPalmenhain_Ritual_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaPalmenhain_Ritual_EventScript_TorchCold::
	msgbox HalunaPalmenhain_Ritual_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

@ ---- the totem Pokemon ----
HalunaPalmenhain_Ritual_EventScript_Totem::
	lock
	msgbox HalunaPalmenhain_Ritual_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_ARAQUANID, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 1, 0, 0, 1
	setwildbattle SPECIES_ARAQUANID, 13
	setvar VAR_0x8004, 1
	special HalunaSetUpTotem
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaPalmenhain_Ritual_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_1
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaPalmenhain_Ritual_Text_TrialCleared, MSGBOX_DEFAULT
	msgbox HalunaPalmenhain_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Ritual_EventScript_TotemStay::
	release
	end

@ ---- the three trial trainers ----
HalunaPalmenhain_Ritual_EventScript_Jannik::
	trainerbattle_single TRAINER_JOSH, HalunaPalmenhain_Ritual_Text_JannikIntro, HalunaPalmenhain_Ritual_Text_JannikDefeat
	msgbox HalunaPalmenhain_Ritual_Text_JannikPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Ritual_EventScript_Lotta::
	trainerbattle_single TRAINER_TOMMY, HalunaPalmenhain_Ritual_Text_LottaIntro, HalunaPalmenhain_Ritual_Text_LottaDefeat
	msgbox HalunaPalmenhain_Ritual_Text_LottaPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Ritual_EventScript_Bernd::
	trainerbattle_single TRAINER_MARC, HalunaPalmenhain_Ritual_Text_BerndIntro, HalunaPalmenhain_Ritual_Text_BerndDefeat
	msgbox HalunaPalmenhain_Ritual_Text_BerndPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Ritual_Text_JannikIntro:
	.string "Ahoy! I'm one of Captain MARLIN's Wave\n"
	.string "Riders. Here we go!$"

HalunaPalmenhain_Ritual_Text_JannikDefeat:
	.string "Man overboard!$"

HalunaPalmenhain_Ritual_Text_JannikPost:
	.string "The TOTEM POKéMON is way stronger than\n"
	.string "me. Be careful!$"

HalunaPalmenhain_Ritual_Text_LottaIntro:
	.string "My swim ring and I are unbeatable!$"

HalunaPalmenhain_Ritual_Text_LottaDefeat:
	.string "Blub… I'm out of air.$"

HalunaPalmenhain_Ritual_Text_LottaPost:
	.string "When I grow up, I'll be an Island Queen!$"

HalunaPalmenhain_Ritual_Text_BerndIntro:
	.string "Nothing's biting today. Maybe you'll\n"
	.string "take the bait?$"

HalunaPalmenhain_Ritual_Text_BerndDefeat:
	.string "My catch got away!$"

HalunaPalmenhain_Ritual_Text_BerndPost:
	.string "Patience is everything. In fishing and\n"
	.string "in the island trial.$"

HalunaPalmenhain_Ritual_Text_Sign:
	.string "WAVE LAGOON\n"
	.string "Trial site of Palmgrove$"

HalunaPalmenhain_Ritual_Text_Pole:
	.string "A huge carved totem pole.\p"
	.string "The islanders have left leis and\n"
	.string "shells at its foot.$"

HalunaPalmenhain_Ritual_Text_Captain:
	.string "Welcome! I'm Captain MARLIN.\p"
	.string "Here at the WAVE LAGOON, the\n"
	.string "ISLAND TRIAL of Palmgrove begins!\p"
	.string "First, defeat my three\n"
	.string "Wave Riders.\p"
	.string "Then light both tiki torches on the\n"
	.string "plaza. Their fire calls the TOTEM!$"

HalunaPalmenhain_Ritual_Text_CaptainTorches:
	.string "You beat all three Wave Riders!\p"
	.string "Now light the two tiki torches.\n"
	.string "The TOTEM POKéMON will appear\l"
	.string "on the mosaic.\p"
	.string "Careful: an aura boosts its\n"
	.string "DEF and SP. DEF!\p"
	.string "And you can't run away from it!$"

HalunaPalmenhain_Ritual_Text_CaptainKing:
	.string "The WAVE LAGOON\n"
	.string "has accepted you!\p"
	.string "Now go to the arena of\n"
	.string "Palmgrove.\p"
	.string "Island Queen KORALIA is waiting\n"
	.string "there for the GRAND TRIAL!$"

HalunaPalmenhain_Ritual_Text_CaptainAfter:
	.string "You defeated KORALIA, too!\n"
	.string "The torches will burn for you forever.$"

HalunaPalmenhain_Ritual_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It only burns for someone who has\n"
	.string "defeated all three\l"
	.string "Wave Riders.$"

HalunaPalmenhain_Ritual_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaPalmenhain_Ritual_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaPalmenhain_Ritual_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs on the mosaic!$"

HalunaPalmenhain_Ritual_Text_TotemAppears:
	.string "The water at the altar foams up…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaPalmenhain_Ritual_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL\n"
	.string "of Palmgrove!$"
