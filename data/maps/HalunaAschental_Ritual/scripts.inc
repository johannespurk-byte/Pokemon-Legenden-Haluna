HalunaAschental_Ritual_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaAschental_Ritual_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaAschental_Ritual_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HalunaAschental_Ritual_OnWarp
	.byte 0

@ the totem Pokemon hides until both torches burn (again after a lost or interrupted battle)
HalunaAschental_Ritual_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaAschental_Ritual_OnWarp:
	map_script_2 VAR_TEMP_2, 0, HalunaAschental_Ritual_OnWarpFaceAltar
	.2byte 0

HalunaAschental_Ritual_OnWarpFaceAltar:
	setvar VAR_TEMP_2, 1
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	end

HalunaAschental_Ritual_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Ritual_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Ritual_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaAschental_Ritual_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaAschental_Ritual_EventScript_LightRight
	end

HalunaAschental_Ritual_EventScript_LightLeft::
	setmetatile 6, 7, 903, TRUE
	setmetatile 6, 8, 904, TRUE
	return

HalunaAschental_Ritual_EventScript_LightRight::
	setmetatile 14, 7, 903, TRUE
	setmetatile 14, 8, 904, TRUE
	return

@ ---- the way in (from MAP_HALUNA_ROUTE_3) and out ----
HalunaAschental_Ritual_EventScript_Enter::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_ASCHENTAL_RITUAL, 10, 24
	waitstate
	releaseall
	end

HalunaAschental_Ritual_EventScript_Leave::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_ROUTE_3, 14, 17
	waitstate
	releaseall
	end

HalunaAschental_Ritual_EventScript_Sign::
	msgbox HalunaAschental_Ritual_Text_Sign, MSGBOX_SIGN
	end

HalunaAschental_Ritual_EventScript_Pole::
	msgbox HalunaAschental_Ritual_Text_Pole, MSGBOX_SIGN
	end

@ ---- Captain BALDUR ----
HalunaAschental_Ritual_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_DEWFORD_GYM, HalunaAschental_Ritual_EventScript_CaptainAfter
	goto_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Ritual_EventScript_CaptainKing
	goto_if_not_defeated TRAINER_TAKAO, HalunaAschental_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_JOCELYN, HalunaAschental_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_LAURA, HalunaAschental_Ritual_EventScript_CaptainStart
	msgbox HalunaAschental_Ritual_Text_CaptainTorches, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Ritual_EventScript_CaptainStart::
	msgbox HalunaAschental_Ritual_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Ritual_EventScript_CaptainKing::
	msgbox HalunaAschental_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Ritual_EventScript_CaptainAfter::
	msgbox HalunaAschental_Ritual_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the tiki torches: both lit -> the totem Pokemon appears on the mosaic ----
HalunaAschental_Ritual_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaAschental_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_TAKAO, HalunaAschental_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_JOCELYN, HalunaAschental_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_LAURA, HalunaAschental_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaAschental_Ritual_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaAschental_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaAschental_Ritual_EventScript_TorchCheck
	end

HalunaAschental_Ritual_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaAschental_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_TAKAO, HalunaAschental_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_JOCELYN, HalunaAschental_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_LAURA, HalunaAschental_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaAschental_Ritual_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaAschental_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaAschental_Ritual_EventScript_TorchCheck
	end

HalunaAschental_Ritual_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaAschental_Ritual_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaAschental_Ritual_EventScript_TorchDone
	msgbox HalunaAschental_Ritual_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNAASCHENTAL_RITUAL_TOTEM
	playse SE_M_DETECT
	waitse
HalunaAschental_Ritual_EventScript_TorchDone::
	releaseall
	end

HalunaAschental_Ritual_EventScript_TorchBurning::
	msgbox HalunaAschental_Ritual_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaAschental_Ritual_EventScript_TorchCold::
	msgbox HalunaAschental_Ritual_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

@ ---- the totem Pokemon ----
HalunaAschental_Ritual_EventScript_Totem::
	lock
	msgbox HalunaAschental_Ritual_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_PALOSSAND, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 1, 0, 0, 0
	setwildbattle SPECIES_PALOSSAND, 19
	setvar VAR_0x8004, 2
	special HalunaSetUpTotem
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaAschental_Ritual_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_2
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaAschental_Ritual_Text_TrialCleared, MSGBOX_DEFAULT
	msgbox HalunaAschental_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Ritual_EventScript_TotemStay::
	release
	end

@ ---- the three trial trainers ----
HalunaAschental_Ritual_EventScript_Hugo::
	trainerbattle_single TRAINER_TAKAO, HalunaAschental_Ritual_Text_HugoIntro, HalunaAschental_Ritual_Text_HugoDefeat
	msgbox HalunaAschental_Ritual_Text_HugoPost, MSGBOX_AUTOCLOSE
	end

HalunaAschental_Ritual_EventScript_Ella::
	trainerbattle_single TRAINER_JOCELYN, HalunaAschental_Ritual_Text_EllaIntro, HalunaAschental_Ritual_Text_EllaDefeat
	msgbox HalunaAschental_Ritual_Text_EllaPost, MSGBOX_AUTOCLOSE
	end

HalunaAschental_Ritual_EventScript_Tim::
	trainerbattle_single TRAINER_LAURA, HalunaAschental_Ritual_Text_TimIntro, HalunaAschental_Ritual_Text_TimDefeat
	msgbox HalunaAschental_Ritual_Text_TimPost, MSGBOX_AUTOCLOSE
	end

HalunaAschental_Ritual_Text_HugoIntro:
	.string "I dig my way through every mountain!\n"
	.string "Through you, too!$"

HalunaAschental_Ritual_Text_HugoDefeat:
	.string "Buried…$"

HalunaAschental_Ritual_Text_HugoPost:
	.string "SANDRO taught me never to give up.$"

HalunaAschental_Ritual_Text_EllaIntro:
	.string "Ash in your hair is totally normal here.\n"
	.string "Let's go!$"

HalunaAschental_Ritual_Text_EllaDefeat:
	.string "Phew, now I need a shower!$"

HalunaAschental_Ritual_Text_EllaPost:
	.string "The hot springs in Thermal City are\n"
	.string "great for washing off ash.$"

HalunaAschental_Ritual_Text_TimIntro:
	.string "My Pokémon love the soft sand!$"

HalunaAschental_Ritual_Text_TimDefeat:
	.string "Lost in the sand…$"

HalunaAschental_Ritual_Text_TimPost:
	.string "Wurmi digs tunnels under the sand.\n"
	.string "Watch where you step!$"

HalunaAschental_Ritual_Text_Sign:
	.string "ASHEN GLADE\n"
	.string "Trial site of Ashvale$"

HalunaAschental_Ritual_Text_Pole:
	.string "A huge carved totem pole.\p"
	.string "The islanders have left leis and\n"
	.string "shells at its foot.$"

HalunaAschental_Ritual_Text_Captain:
	.string "Welcome! I'm Captain BALDUR.\p"
	.string "Here at the ASHEN GLADE, the\n"
	.string "ISLAND TRIAL of Ashvale begins!\p"
	.string "First, defeat my three\n"
	.string "Ash Walkers.\p"
	.string "Then light both tiki torches on the\n"
	.string "plaza. Their fire calls the TOTEM!$"

HalunaAschental_Ritual_Text_CaptainTorches:
	.string "You beat all three Ash Walkers!\p"
	.string "Now light the two tiki torches.\n"
	.string "The TOTEM POKéMON will appear\l"
	.string "on the mosaic.\p"
	.string "Careful: an aura boosts its\n"
	.string "DEF!\p"
	.string "And you can't run away from it!$"

HalunaAschental_Ritual_Text_CaptainKing:
	.string "The ASHEN GLADE\n"
	.string "has accepted you!\p"
	.string "Now go to the arena of\n"
	.string "Ashvale.\p"
	.string "Island King SANDRO is waiting\n"
	.string "there for the GRAND TRIAL!$"

HalunaAschental_Ritual_Text_CaptainAfter:
	.string "You defeated SANDRO, too!\n"
	.string "The torches will burn for you forever.$"

HalunaAschental_Ritual_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It only burns for someone who has\n"
	.string "defeated all three\l"
	.string "Ash Walkers.$"

HalunaAschental_Ritual_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaAschental_Ritual_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaAschental_Ritual_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs on the mosaic!$"

HalunaAschental_Ritual_Text_TotemAppears:
	.string "Ashen sand swirls up at the altar…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaAschental_Ritual_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL\n"
	.string "of Ashvale!$"
