HalunaDuenenposten_Ritual_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaDuenenposten_Ritual_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaDuenenposten_Ritual_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HalunaDuenenposten_Ritual_OnWarp
	.byte 0

@ the totem Pokemon hides until both torches burn (again after a lost or interrupted battle)
HalunaDuenenposten_Ritual_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaDuenenposten_Ritual_OnWarp:
	map_script_2 VAR_TEMP_2, 0, HalunaDuenenposten_Ritual_OnWarpFaceAltar
	.2byte 0

HalunaDuenenposten_Ritual_OnWarpFaceAltar:
	setvar VAR_TEMP_2, 1
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	end

HalunaDuenenposten_Ritual_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Ritual_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Ritual_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaDuenenposten_Ritual_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaDuenenposten_Ritual_EventScript_LightRight
	end

HalunaDuenenposten_Ritual_EventScript_LightLeft::
	setmetatile 6, 7, 754, TRUE
	setmetatile 6, 8, 755, TRUE
	return

HalunaDuenenposten_Ritual_EventScript_LightRight::
	setmetatile 14, 7, 754, TRUE
	setmetatile 14, 8, 755, TRUE
	return

@ ---- the way in (from MAP_HALUNA_ROUTE_7) and out ----
HalunaDuenenposten_Ritual_EventScript_Enter::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_DUENENPOSTEN_RITUAL, 10, 24
	waitstate
	releaseall
	end

HalunaDuenenposten_Ritual_EventScript_Leave::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_ROUTE_7, 12, 34
	waitstate
	releaseall
	end

HalunaDuenenposten_Ritual_EventScript_Sign::
	msgbox HalunaDuenenposten_Ritual_Text_Sign, MSGBOX_SIGN
	end

HalunaDuenenposten_Ritual_EventScript_Pole::
	msgbox HalunaDuenenposten_Ritual_Text_Pole, MSGBOX_SIGN
	end

@ ---- Captain KOA ----
HalunaDuenenposten_Ritual_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_PETALBURG_GYM, HalunaDuenenposten_Ritual_EventScript_CaptainAfter
	goto_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Ritual_EventScript_CaptainKing
	goto_if_not_defeated TRAINER_RANDALL, HalunaDuenenposten_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MARY, HalunaDuenenposten_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_PARKER, HalunaDuenenposten_Ritual_EventScript_CaptainStart
	msgbox HalunaDuenenposten_Ritual_Text_CaptainTorches, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Ritual_EventScript_CaptainStart::
	msgbox HalunaDuenenposten_Ritual_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Ritual_EventScript_CaptainKing::
	msgbox HalunaDuenenposten_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Ritual_EventScript_CaptainAfter::
	msgbox HalunaDuenenposten_Ritual_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the tiki torches: both lit -> the totem Pokemon appears on the mosaic ----
HalunaDuenenposten_Ritual_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaDuenenposten_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_RANDALL, HalunaDuenenposten_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_MARY, HalunaDuenenposten_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_PARKER, HalunaDuenenposten_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaDuenenposten_Ritual_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaDuenenposten_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaDuenenposten_Ritual_EventScript_TorchCheck
	end

HalunaDuenenposten_Ritual_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaDuenenposten_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_RANDALL, HalunaDuenenposten_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_MARY, HalunaDuenenposten_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_PARKER, HalunaDuenenposten_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaDuenenposten_Ritual_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaDuenenposten_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaDuenenposten_Ritual_EventScript_TorchCheck
	end

HalunaDuenenposten_Ritual_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaDuenenposten_Ritual_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaDuenenposten_Ritual_EventScript_TorchDone
	msgbox HalunaDuenenposten_Ritual_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNADUENENPOSTEN_RITUAL_TOTEM
	playse SE_M_DETECT
	waitse
HalunaDuenenposten_Ritual_EventScript_TorchDone::
	releaseall
	end

HalunaDuenenposten_Ritual_EventScript_TorchBurning::
	msgbox HalunaDuenenposten_Ritual_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaDuenenposten_Ritual_EventScript_TorchCold::
	msgbox HalunaDuenenposten_Ritual_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

@ ---- the totem Pokemon ----
HalunaDuenenposten_Ritual_EventScript_Totem::
	lock
	msgbox HalunaDuenenposten_Ritual_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_STONJOURNER, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 2, 0, 0, 0
	setwildbattle SPECIES_STONJOURNER, 43
	setvar VAR_0x8004, 6
	special HalunaSetUpTotem
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaDuenenposten_Ritual_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_6
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaDuenenposten_Ritual_Text_TrialCleared, MSGBOX_DEFAULT
	msgbox HalunaDuenenposten_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Ritual_EventScript_TotemStay::
	release
	end

@ ---- the three trial trainers ----
HalunaDuenenposten_Ritual_EventScript_Oda::
	trainerbattle_single TRAINER_RANDALL, HalunaDuenenposten_Ritual_Text_OdaIntro, HalunaDuenenposten_Ritual_Text_OdaDefeat
	msgbox HalunaDuenenposten_Ritual_Text_OdaPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Ritual_EventScript_Greta::
	trainerbattle_single TRAINER_MARY, HalunaDuenenposten_Ritual_Text_GretaIntro, HalunaDuenenposten_Ritual_Text_GretaDefeat
	msgbox HalunaDuenenposten_Ritual_Text_GretaPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Ritual_EventScript_Emil::
	trainerbattle_single TRAINER_PARKER, HalunaDuenenposten_Ritual_Text_EmilIntro, HalunaDuenenposten_Ritual_Text_EmilDefeat
	msgbox HalunaDuenenposten_Ritual_Text_EmilPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Ritual_Text_OdaIntro:
	.string "I tap every stone. Let's see how tough\n"
	.string "you are!$"

HalunaDuenenposten_Ritual_Text_OdaDefeat:
	.string "Softer than I thought… me!$"

HalunaDuenenposten_Ritual_Text_OdaPost:
	.string "Naclstack have salt in their armor.\n"
	.string "That makes them tough.$"

HalunaDuenenposten_Ritual_Text_GretaIntro:
	.string "My Rockruff loves digging in the sand!$"

HalunaDuenenposten_Ritual_Text_GretaDefeat:
	.string "Sand in the gears!$"

HalunaDuenenposten_Ritual_Text_GretaPost:
	.string "Totemoa never moves when I look. But\n"
	.string "it's always somewhere else!$"

HalunaDuenenposten_Ritual_Text_EmilIntro:
	.string "I found fossils in the desert. And\n"
	.string "brought them back to life!$"

HalunaDuenenposten_Ritual_Text_EmilDefeat:
	.string "Extinct again…$"

HalunaDuenenposten_Ritual_Text_EmilPost:
	.string "Maybe there are more fossils in the\n"
	.string "Salt Cave.$"

HalunaDuenenposten_Ritual_Text_Sign:
	.string "STONE CIRCLE\n"
	.string "Trial site of Dune Post$"

HalunaDuenenposten_Ritual_Text_Pole:
	.string "A huge carved totem pole.\p"
	.string "The islanders have left leis and\n"
	.string "shells at its foot.$"

HalunaDuenenposten_Ritual_Text_Captain:
	.string "Welcome! I'm Captain KOA.\p"
	.string "Here at the STONE CIRCLE, the\n"
	.string "ISLAND TRIAL of Dune Post begins!\p"
	.string "First, defeat my three\n"
	.string "Rock Keepers.\p"
	.string "Then light both tiki torches on the\n"
	.string "plaza. Their fire calls the TOTEM!$"

HalunaDuenenposten_Ritual_Text_CaptainTorches:
	.string "You beat all three Rock Keepers!\p"
	.string "Now light the two tiki torches.\n"
	.string "The TOTEM POKéMON will appear\l"
	.string "on the mosaic.\p"
	.string "Careful: an aura boosts its\n"
	.string "DEF!\p"
	.string "And you can't run away from it!$"

HalunaDuenenposten_Ritual_Text_CaptainKing:
	.string "The STONE CIRCLE\n"
	.string "has accepted you!\p"
	.string "Now go to the arena of\n"
	.string "Dune Post.\p"
	.string "Island King ROCCO is waiting\n"
	.string "there for the GRAND TRIAL!$"

HalunaDuenenposten_Ritual_Text_CaptainAfter:
	.string "You defeated ROCCO, too!\n"
	.string "The torches will burn for you forever.$"

HalunaDuenenposten_Ritual_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It only burns for someone who has\n"
	.string "defeated all three\l"
	.string "Rock Keepers.$"

HalunaDuenenposten_Ritual_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaDuenenposten_Ritual_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaDuenenposten_Ritual_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs on the mosaic!$"

HalunaDuenenposten_Ritual_Text_TotemAppears:
	.string "The ground at the altar trembles…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaDuenenposten_Ritual_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL\n"
	.string "of Dune Post!$"
