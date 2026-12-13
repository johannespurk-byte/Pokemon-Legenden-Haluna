HalunaSternhafen_Ritual_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSternhafen_Ritual_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaSternhafen_Ritual_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HalunaSternhafen_Ritual_OnWarp
	.byte 0

@ the totem Pokemon hides until both torches burn (again after a lost or interrupted battle)
HalunaSternhafen_Ritual_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaSternhafen_Ritual_OnWarp:
	map_script_2 VAR_TEMP_2, 0, HalunaSternhafen_Ritual_OnWarpFaceAltar
	.2byte 0

HalunaSternhafen_Ritual_OnWarpFaceAltar:
	setvar VAR_TEMP_2, 1
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	end

HalunaSternhafen_Ritual_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Ritual_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Ritual_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaSternhafen_Ritual_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaSternhafen_Ritual_EventScript_LightRight
	end

HalunaSternhafen_Ritual_EventScript_LightLeft::
	setmetatile 6, 7, 990, TRUE
	setmetatile 6, 8, 991, TRUE
	return

HalunaSternhafen_Ritual_EventScript_LightRight::
	setmetatile 14, 7, 990, TRUE
	setmetatile 14, 8, 991, TRUE
	return

@ ---- the way in (from MAP_HALUNA_STERNHAFEN) and out ----
HalunaSternhafen_Ritual_EventScript_Enter::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_STERNHAFEN_RITUAL, 10, 24
	waitstate
	releaseall
	end

HalunaSternhafen_Ritual_EventScript_Leave::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_STERNHAFEN, 2, 28
	waitstate
	releaseall
	end

HalunaSternhafen_Ritual_EventScript_Sign::
	msgbox HalunaSternhafen_Ritual_Text_Sign, MSGBOX_SIGN
	end

HalunaSternhafen_Ritual_EventScript_Pole::
	msgbox HalunaSternhafen_Ritual_Text_Pole, MSGBOX_SIGN
	end

@ ---- Captain NOA ----
HalunaSternhafen_Ritual_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MOSSDEEP_GYM, HalunaSternhafen_Ritual_EventScript_CaptainAfter
	goto_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Ritual_EventScript_CaptainKing
	goto_if_not_defeated TRAINER_PRESTON, HalunaSternhafen_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MAURA, HalunaSternhafen_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_SAMANTHA, HalunaSternhafen_Ritual_EventScript_CaptainStart
	msgbox HalunaSternhafen_Ritual_Text_CaptainTorches, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Ritual_EventScript_CaptainStart::
	msgbox HalunaSternhafen_Ritual_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Ritual_EventScript_CaptainKing::
	msgbox HalunaSternhafen_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Ritual_EventScript_CaptainAfter::
	msgbox HalunaSternhafen_Ritual_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the tiki torches: both lit -> the totem Pokemon appears on the mosaic ----
HalunaSternhafen_Ritual_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaSternhafen_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_PRESTON, HalunaSternhafen_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_MAURA, HalunaSternhafen_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_SAMANTHA, HalunaSternhafen_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaSternhafen_Ritual_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaSternhafen_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaSternhafen_Ritual_EventScript_TorchCheck
	end

HalunaSternhafen_Ritual_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaSternhafen_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_PRESTON, HalunaSternhafen_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_MAURA, HalunaSternhafen_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_SAMANTHA, HalunaSternhafen_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaSternhafen_Ritual_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaSternhafen_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaSternhafen_Ritual_EventScript_TorchCheck
	end

HalunaSternhafen_Ritual_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaSternhafen_Ritual_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaSternhafen_Ritual_EventScript_TorchDone
	msgbox HalunaSternhafen_Ritual_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNASTERNHAFEN_RITUAL_TOTEM
	playse SE_M_DETECT
	waitse
HalunaSternhafen_Ritual_EventScript_TorchDone::
	releaseall
	end

HalunaSternhafen_Ritual_EventScript_TorchBurning::
	msgbox HalunaSternhafen_Ritual_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaSternhafen_Ritual_EventScript_TorchCold::
	msgbox HalunaSternhafen_Ritual_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

@ ---- the totem Pokemon ----
HalunaSternhafen_Ritual_EventScript_Totem::
	lock
	msgbox HalunaSternhafen_Ritual_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_GARDEVOIR, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 0, 0, 2, 2
	setwildbattle SPECIES_GARDEVOIR, 49
	setvar VAR_0x8004, 7
	special HalunaSetUpTotem
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaSternhafen_Ritual_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_7
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaSternhafen_Ritual_Text_TrialCleared, MSGBOX_DEFAULT
	msgbox HalunaSternhafen_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Ritual_EventScript_TotemStay::
	release
	end

@ ---- the three trial trainers ----
HalunaSternhafen_Ritual_EventScript_Viktor::
	trainerbattle_single TRAINER_PRESTON, HalunaSternhafen_Ritual_Text_ViktorIntro, HalunaSternhafen_Ritual_Text_ViktorDefeat
	msgbox HalunaSternhafen_Ritual_Text_ViktorPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Ritual_EventScript_Luna::
	trainerbattle_single TRAINER_MAURA, HalunaSternhafen_Ritual_Text_LunaIntro, HalunaSternhafen_Ritual_Text_LunaDefeat
	msgbox HalunaSternhafen_Ritual_Text_LunaPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Ritual_EventScript_Iris::
	trainerbattle_single TRAINER_SAMANTHA, HalunaSternhafen_Ritual_Text_IrisIntro, HalunaSternhafen_Ritual_Text_IrisDefeat
	msgbox HalunaSternhafen_Ritual_Text_IrisPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Ritual_Text_ViktorIntro:
	.string "I already foresaw your move!$"

HalunaSternhafen_Ritual_Text_ViktorDefeat:
	.string "Not that move…$"

HalunaSternhafen_Ritual_Text_ViktorPost:
	.string "Kadabra can read minds. Mine is\n"
	.string "reading yours right now!$"

HalunaSternhafen_Ritual_Text_LunaIntro:
	.string "The stars say you'll lose! At least I\n"
	.string "think so.$"

HalunaSternhafen_Ritual_Text_LunaDefeat:
	.string "The stars lied!$"

HalunaSternhafen_Ritual_Text_LunaPost:
	.string "SELENE really sees everything. Almost\n"
	.string "everything.$"

HalunaSternhafen_Ritual_Text_IrisIntro:
	.string "Hehehe… I sense a strong aura around\n"
	.string "you…$"

HalunaSternhafen_Ritual_Text_IrisDefeat:
	.string "The aura was too strong…$"

HalunaSternhafen_Ritual_Text_IrisPost:
	.string "At night the stars glitter in the\n"
	.string "harbor basin. Hehehe…$"

HalunaSternhafen_Ritual_Text_Sign:
	.string "STAR HILL\n"
	.string "Trial site of Starhaven$"

HalunaSternhafen_Ritual_Text_Pole:
	.string "A huge carved totem pole.\p"
	.string "The islanders have left leis and\n"
	.string "shells at its foot.$"

HalunaSternhafen_Ritual_Text_Captain:
	.string "Welcome! I'm Captain NOA.\p"
	.string "Here at the STAR HILL, the\n"
	.string "ISLAND TRIAL of Starhaven begins!\p"
	.string "First, defeat my three\n"
	.string "Stargazers.\p"
	.string "Then light both tiki torches on the\n"
	.string "plaza. Their fire calls the TOTEM!$"

HalunaSternhafen_Ritual_Text_CaptainTorches:
	.string "You beat all three Stargazers!\p"
	.string "Now light the two tiki torches.\n"
	.string "The TOTEM POKéMON will appear\l"
	.string "on the mosaic.\p"
	.string "Careful: an aura boosts its\n"
	.string "SP. ATK and SP. DEF!\p"
	.string "And you can't run away from it!$"

HalunaSternhafen_Ritual_Text_CaptainKing:
	.string "The STAR HILL\n"
	.string "has accepted you!\p"
	.string "Now go to the arena of\n"
	.string "Starhaven.\p"
	.string "Island Queen SELENE is waiting\n"
	.string "there for the GRAND TRIAL!$"

HalunaSternhafen_Ritual_Text_CaptainAfter:
	.string "You defeated SELENE, too!\n"
	.string "The torches will burn for you forever.$"

HalunaSternhafen_Ritual_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It only burns for someone who has\n"
	.string "defeated all three\l"
	.string "Stargazers.$"

HalunaSternhafen_Ritual_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaSternhafen_Ritual_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaSternhafen_Ritual_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs on the mosaic!$"

HalunaSternhafen_Ritual_Text_TotemAppears:
	.string "The stars above the altar glow…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaSternhafen_Ritual_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL\n"
	.string "of Starhaven!$"
