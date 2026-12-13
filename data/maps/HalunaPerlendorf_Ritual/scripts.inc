HalunaPerlendorf_Ritual_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPerlendorf_Ritual_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaPerlendorf_Ritual_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HalunaPerlendorf_Ritual_OnWarp
	.byte 0

@ the totem Pokemon hides until both torches burn (again after a lost or interrupted battle)
HalunaPerlendorf_Ritual_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaPerlendorf_Ritual_OnWarp:
	map_script_2 VAR_TEMP_2, 0, HalunaPerlendorf_Ritual_OnWarpFaceAltar
	.2byte 0

HalunaPerlendorf_Ritual_OnWarpFaceAltar:
	setvar VAR_TEMP_2, 1
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	end

HalunaPerlendorf_Ritual_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Ritual_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Ritual_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaPerlendorf_Ritual_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaPerlendorf_Ritual_EventScript_LightRight
	end

HalunaPerlendorf_Ritual_EventScript_LightLeft::
	setmetatile 6, 7, 950, TRUE
	setmetatile 6, 8, 951, TRUE
	return

HalunaPerlendorf_Ritual_EventScript_LightRight::
	setmetatile 14, 7, 950, TRUE
	setmetatile 14, 8, 951, TRUE
	return

@ ---- the way in (from MAP_HALUNA_MONDGROTTE) and out ----
HalunaPerlendorf_Ritual_EventScript_Enter::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_PERLENDORF_RITUAL, 10, 24
	waitstate
	releaseall
	end

HalunaPerlendorf_Ritual_EventScript_Leave::
	lockall
	playse SE_EXIT
	warp MAP_HALUNA_MONDGROTTE, 2, 12
	waitstate
	releaseall
	end

HalunaPerlendorf_Ritual_EventScript_Sign::
	msgbox HalunaPerlendorf_Ritual_Text_Sign, MSGBOX_SIGN
	end

HalunaPerlendorf_Ritual_EventScript_Pole::
	msgbox HalunaPerlendorf_Ritual_Text_Pole, MSGBOX_SIGN
	end

@ ---- Captain LANI ----
HalunaPerlendorf_Ritual_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_SOOTOPOLIS_GYM, HalunaPerlendorf_Ritual_EventScript_CaptainAfter
	goto_if_set FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Ritual_EventScript_CaptainKing
	goto_if_not_defeated TRAINER_ANDREA, HalunaPerlendorf_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_CRISSY, HalunaPerlendorf_Ritual_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_BRIANNA, HalunaPerlendorf_Ritual_EventScript_CaptainStart
	msgbox HalunaPerlendorf_Ritual_Text_CaptainTorches, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Ritual_EventScript_CaptainStart::
	msgbox HalunaPerlendorf_Ritual_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Ritual_EventScript_CaptainKing::
	msgbox HalunaPerlendorf_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Ritual_EventScript_CaptainAfter::
	msgbox HalunaPerlendorf_Ritual_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the tiki torches: both lit -> the totem Pokemon appears on the mosaic ----
HalunaPerlendorf_Ritual_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaPerlendorf_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_ANDREA, HalunaPerlendorf_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_CRISSY, HalunaPerlendorf_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_BRIANNA, HalunaPerlendorf_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaPerlendorf_Ritual_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaPerlendorf_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaPerlendorf_Ritual_EventScript_TorchCheck
	end

HalunaPerlendorf_Ritual_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaPerlendorf_Ritual_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Ritual_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_ANDREA, HalunaPerlendorf_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_CRISSY, HalunaPerlendorf_Ritual_EventScript_TorchCold
	goto_if_not_defeated TRAINER_BRIANNA, HalunaPerlendorf_Ritual_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaPerlendorf_Ritual_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaPerlendorf_Ritual_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaPerlendorf_Ritual_EventScript_TorchCheck
	end

HalunaPerlendorf_Ritual_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaPerlendorf_Ritual_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaPerlendorf_Ritual_EventScript_TorchDone
	msgbox HalunaPerlendorf_Ritual_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNAPERLENDORF_RITUAL_TOTEM
	playse SE_M_DETECT
	waitse
HalunaPerlendorf_Ritual_EventScript_TorchDone::
	releaseall
	end

HalunaPerlendorf_Ritual_EventScript_TorchBurning::
	msgbox HalunaPerlendorf_Ritual_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaPerlendorf_Ritual_EventScript_TorchCold::
	msgbox HalunaPerlendorf_Ritual_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

@ ---- the totem Pokemon ----
HalunaPerlendorf_Ritual_EventScript_Totem::
	lock
	msgbox HalunaPerlendorf_Ritual_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_MIMIKYU, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 1, 1, 1, 0, 0
	setwildbattle SPECIES_MIMIKYU, 54
	setvar VAR_0x8004, 8
	special HalunaSetUpTotem
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaPerlendorf_Ritual_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_8
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaPerlendorf_Ritual_Text_TrialCleared, MSGBOX_DEFAULT
	msgbox HalunaPerlendorf_Ritual_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Ritual_EventScript_TotemStay::
	release
	end

@ ---- the three trial trainers ----
HalunaPerlendorf_Ritual_EventScript_Amelie::
	trainerbattle_single TRAINER_ANDREA, HalunaPerlendorf_Ritual_Text_AmelieIntro, HalunaPerlendorf_Ritual_Text_AmelieDefeat
	msgbox HalunaPerlendorf_Ritual_Text_AmeliePost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Ritual_EventScript_Bella::
	trainerbattle_single TRAINER_CRISSY, HalunaPerlendorf_Ritual_Text_BellaIntro, HalunaPerlendorf_Ritual_Text_BellaDefeat
	msgbox HalunaPerlendorf_Ritual_Text_BellaPost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Ritual_EventScript_Clara::
	trainerbattle_single TRAINER_BRIANNA, HalunaPerlendorf_Ritual_Text_ClaraIntro, HalunaPerlendorf_Ritual_Text_ClaraDefeat
	msgbox HalunaPerlendorf_Ritual_Text_ClaraPost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Ritual_Text_AmelieIntro:
	.string "Can you smell that? My perfume makes\n"
	.string "my Pokémon irresistible!$"

HalunaPerlendorf_Ritual_Text_AmelieDefeat:
	.string "Evaporated…$"

HalunaPerlendorf_Ritual_Text_AmeliePost:
	.string "PERLA dives for pearls every morning.\n"
	.string "Without any air tank!$"

HalunaPerlendorf_Ritual_Text_BellaIntro:
	.string "Fairy Pokémon are cute AND strong.\n"
	.string "Watch out!$"

HalunaPerlendorf_Ritual_Text_BellaDefeat:
	.string "That ending wasn't cute at all!$"

HalunaPerlendorf_Ritual_Text_BellaPost:
	.string "My Lualani starts dancing as soon as\n"
	.string "Comfey hands out flowers!$"

HalunaPerlendorf_Ritual_Text_ClaraIntro:
	.string "Never underestimate a small Pokémon\n"
	.string "with a big hammer!$"

HalunaPerlendorf_Ritual_Text_ClaraDefeat:
	.string "Missed with my hammer!$"

HalunaPerlendorf_Ritual_Text_ClaraPost:
	.string "PERLA's Tinkaton has the biggest\n"
	.string "hammer of them all.$"

HalunaPerlendorf_Ritual_Text_Sign:
	.string "PEARL GROTTO\n"
	.string "Trial site of Pearlton$"

HalunaPerlendorf_Ritual_Text_Pole:
	.string "A huge carved totem pole.\p"
	.string "The islanders have left leis and\n"
	.string "shells at its foot.$"

HalunaPerlendorf_Ritual_Text_Captain:
	.string "Welcome! I'm Captain LANI.\p"
	.string "Here at the PEARL GROTTO, the\n"
	.string "ISLAND TRIAL of Pearlton begins!\p"
	.string "First, defeat my three\n"
	.string "Pearl Divers.\p"
	.string "Then light both tiki torches on the\n"
	.string "plaza. Their fire calls the TOTEM!$"

HalunaPerlendorf_Ritual_Text_CaptainTorches:
	.string "You beat all three Pearl Divers!\p"
	.string "Now light the two tiki torches.\n"
	.string "The TOTEM POKéMON will appear\l"
	.string "on the mosaic.\p"
	.string "Careful: an aura boosts its\n"
	.string "ATK, DEF and SPEED!\p"
	.string "And you can't run away from it!$"

HalunaPerlendorf_Ritual_Text_CaptainKing:
	.string "The PEARL GROTTO\n"
	.string "has accepted you!\p"
	.string "Now go to the arena of\n"
	.string "Pearlton.\p"
	.string "Island Queen PERLA is waiting\n"
	.string "there for the GRAND TRIAL!$"

HalunaPerlendorf_Ritual_Text_CaptainAfter:
	.string "You defeated PERLA, too!\n"
	.string "The torches will burn for you forever.$"

HalunaPerlendorf_Ritual_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It only burns for someone who has\n"
	.string "defeated all three\l"
	.string "Pearl Divers.$"

HalunaPerlendorf_Ritual_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaPerlendorf_Ritual_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaPerlendorf_Ritual_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs on the mosaic!$"

HalunaPerlendorf_Ritual_Text_TotemAppears:
	.string "A shadow darts past…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaPerlendorf_Ritual_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL\n"
	.string "of Pearlton!$"
