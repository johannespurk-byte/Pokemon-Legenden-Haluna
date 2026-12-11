HalunaSternhafen_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSternhafen_Arena_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaSternhafen_Arena_OnLoad
	.byte 0

HalunaSternhafen_Arena_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaSternhafen_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Arena_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaSternhafen_Arena_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaSternhafen_Arena_EventScript_LightRight
	end

HalunaSternhafen_Arena_EventScript_LightLeft::
	setmetatile 1, 2, 574, TRUE
	setmetatile 1, 3, 575, TRUE
	return

HalunaSternhafen_Arena_EventScript_LightRight::
	setmetatile 11, 2, 576, TRUE
	setmetatile 11, 3, 577, TRUE
	return

HalunaSternhafen_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_PRESTON, HalunaSternhafen_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_MAURA, HalunaSternhafen_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_SAMANTHA, HalunaSternhafen_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_Text_LeaderIntro, HalunaSternhafen_Arena_Text_LeaderDefeat, HalunaSternhafen_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_MOSSDEEP_GYM, HalunaSternhafen_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_CALM_MIND, HalunaSternhafen_Arena_EventScript_GiveTM
	msgbox HalunaSternhafen_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_LeaderDefeated::
	message HalunaSternhafen_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaSternhafen_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_MOSSDEEP_GYM
	setflag FLAG_BADGE07_GET
	setvar VAR_0x8008, 7
	call Common_EventScript_SetGymTrainers
	goto HalunaSternhafen_Arena_EventScript_GiveTM
	end

HalunaSternhafen_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_PSYCHIC
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_CALM_MIND
	msgbox HalunaSternhafen_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaSternhafen_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_PSYCHIUM_Z
	msgbox HalunaSternhafen_Arena_Text_GiftTeraOrb, MSGBOX_DEFAULT
	giveitem ITEM_TERA_ORB
	setflag FLAG_HALUNA_TERA_ORB_CHARGED
	setflag FLAG_RECEIVED_HM_DIVE
	setvar VAR_0x8004, HALUNA_RIDE_RELICANTH
	call Common_EventScript_HalunaRegisterRide
	release
	end

HalunaSternhafen_Arena_EventScript_Viktor::
	trainerbattle_single TRAINER_PRESTON, HalunaSternhafen_Arena_Text_ViktorIntro, HalunaSternhafen_Arena_Text_ViktorDefeat
	msgbox HalunaSternhafen_Arena_Text_ViktorPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Arena_EventScript_Luna::
	trainerbattle_single TRAINER_MAURA, HalunaSternhafen_Arena_Text_LunaIntro, HalunaSternhafen_Arena_Text_LunaDefeat
	msgbox HalunaSternhafen_Arena_Text_LunaPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Arena_EventScript_Iris::
	trainerbattle_single TRAINER_SAMANTHA, HalunaSternhafen_Arena_Text_IrisIntro, HalunaSternhafen_Arena_Text_IrisDefeat
	msgbox HalunaSternhafen_Arena_Text_IrisPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Arena_Text_LeaderIntro:
	.string "I'm SELENE. I knew you would come\n"
	.string "today.\p"
	.string "The stars above the harbor told me.\p"
	.string "But how this battle ends… that they\n"
	.string "won't show me!$"

HalunaSternhafen_Arena_Text_LeaderDefeat:
	.string "That wasn't written in the stars… You\n"
	.string "win.$"

HalunaSternhafen_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the STAR SEAL from\n"
	.string "SELENE.$"

HalunaSternhafen_Arena_Text_BadgeInfo:
	.string "With the STAR SEAL, Pokémon up to level\n"
	.string "55 will obey you.\p"
	.string "Take this with you, too!$"

HalunaSternhafen_Arena_Text_ExplainTM:
	.string "That's PSYCHIC. A powerful attack\n"
	.string "made of pure mind power!\p"
	.string "The last seal awaits in Pearlton, east\n"
	.string "of Sky Isle.$"

HalunaSternhafen_Arena_Text_LeaderPostBattle:
	.string "I see a Champion in your future. Maybe.$"

HalunaSternhafen_Arena_Text_ViktorIntro:
	.string "I already foresaw your move!$"

HalunaSternhafen_Arena_Text_ViktorDefeat:
	.string "Not that move…$"

HalunaSternhafen_Arena_Text_ViktorPost:
	.string "Espathra can read minds. Mine is\n"
	.string "reading yours right now!$"

HalunaSternhafen_Arena_Text_LunaIntro:
	.string "The stars say you'll lose! At least I\n"
	.string "think so.$"

HalunaSternhafen_Arena_Text_LunaDefeat:
	.string "The stars lied!$"

HalunaSternhafen_Arena_Text_LunaPost:
	.string "SELENE really sees everything. Almost\n"
	.string "everything.$"

HalunaSternhafen_Arena_Text_IrisIntro:
	.string "Hehehe… I sense a strong aura around\n"
	.string "you…$"

HalunaSternhafen_Arena_Text_IrisDefeat:
	.string "The aura was too strong…$"

HalunaSternhafen_Arena_Text_IrisPost:
	.string "At night the stars glitter in the\n"
	.string "harbor basin. Hehehe…$"

HalunaSternhafen_Arena_EventScript_LeaderWait::
	msgbox HalunaSternhafen_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaSternhafen_Arena_EventScript_LeaderBeaten::
	msgbox HalunaSternhafen_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	msgbox HalunaSternhafen_Arena_Text_LeaderTorches, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain NOA ----
HalunaSternhafen_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MOSSDEEP_GYM, HalunaSternhafen_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_PRESTON, HalunaSternhafen_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MAURA, HalunaSternhafen_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_SAMANTHA, HalunaSternhafen_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_EventScript_CaptainKing
	msgbox HalunaSternhafen_Arena_Text_CaptainTorches, MSGBOX_DEFAULT
	msgbox HalunaSternhafen_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_CaptainStart::
	msgbox HalunaSternhafen_Arena_Text_Captain, MSGBOX_DEFAULT
	msgbox HalunaSternhafen_Arena_Text_CaptainObstacle, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_CaptainKing::
	msgbox HalunaSternhafen_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_CaptainAfter::
	msgbox HalunaSternhafen_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaSternhafen_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_PRESTON, HalunaSternhafen_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_MAURA, HalunaSternhafen_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_SAMANTHA, HalunaSternhafen_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_EventScript_TotemWaitKing
	msgbox HalunaSternhafen_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_GARDEVOIR, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 0, 0, 1, 1
	setwildbattle SPECIES_GARDEVOIR, 51
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaSternhafen_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_7
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaSternhafen_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaSternhafen_Arena_EventScript_LeaderDefeated
	end

HalunaSternhafen_Arena_EventScript_TotemWait::
	msgbox HalunaSternhafen_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_TotemWaitKing::
	msgbox HalunaSternhafen_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_TotemStay::
	release
	end

HalunaSternhafen_Arena_Text_Captain:
	.string "Welcome! I'm Captain NOA.\p"
	.string "This is where the ISLAND TRIAL of\n"
	.string "Starhaven begins!\p"
	.string "First, defeat the three Stargazers in\n"
	.string "this hall.\p"
	.string "Then challenge Island Queen SELENE.\p"
	.string "Finally, the TOTEM POKéMON awaits at\n"
	.string "the altar!\p"
	.string "Island Queen SELENE reads the future\n"
	.string "in the stars.\p"
	.string "Bug, Ghost and Dark moves will catch\n"
	.string "her by surprise!$"

HalunaSternhafen_Arena_Text_CaptainKing:
	.string "The three Stargazers have been\n"
	.string "beaten!\p"
	.string "Now Island Queen SELENE awaits. She\n"
	.string "battles with six Pokémon and sees\l"
	.string "through every trick!$"

HalunaSternhafen_Arena_Text_CaptainAltar:
	.string "You defeated SELENE!\p"
	.string "Now only the TOTEM POKéMON at the\n"
	.string "altar is left.\p"
	.string "Careful: an aura boosts its SP. ATK and\n"
	.string "SP. DEF!\p"
	.string "You can't run away!$"

HalunaSternhafen_Arena_Text_CaptainAfter:
	.string "You defeated SELENE! She probably\n"
	.string "didn't see that coming!$"

HalunaSternhafen_Arena_Text_TotemWait:
	.string "A mighty aura hangs over the altar…\p"
	.string "First, defeat Captain NOA's three\n"
	.string "Stargazers!$"

HalunaSternhafen_Arena_Text_TotemWaitKing:
	.string "A mighty aura hangs over the altar…\p"
	.string "The TOTEM POKéMON only appears once\n"
	.string "SELENE is defeated!$"

HalunaSternhafen_Arena_Text_TotemAppears:
	.string "The stars above the altar glow…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaSternhafen_Arena_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL of\n"
	.string "Starhaven!$"

HalunaSternhafen_Arena_Text_LeaderWait:
	.string "I'm SELENE, the Island Queen of\n"
	.string "Starhaven.\p"
	.string "First, defeat Captain NOA's three\n"
	.string "Stargazers. Then we'll battle!$"

HalunaSternhafen_Arena_Text_LeaderBeaten:
	.string "Strong! But your trial isn't over yet.\p"
	.string "The TOTEM POKéMON awaits at the altar.\p"
	.string "Defeat it, and my seal is yours!$"

HalunaSternhafen_Arena_Text_GiftZ:
	.string "The stars wanted you to have this\n"
	.string "PSYCHIUM Z for Psychic-type moves.$"

HalunaSternhafen_Arena_Text_GiftTeraOrb:
	.string "And this TERA ORB fell from the sky\n"
	.string "over Star Harbor long ago.\p"
	.string "With it, one Pokémon per battle can\n"
	.string "Terastallize and take on its TERA TYPE.\p"
	.string "The orb recharges whenever your\n"
	.string "Pokémon are fully healed.\p"
	.string "TERA SHARDS from the islands can\n"
	.string "change a Pokémon's TERA TYPE.$"

@ ---- the tiki torches at the dais: both lit -> the totem Pokemon appears ----
HalunaSternhafen_Arena_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaSternhafen_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaSternhafen_Arena_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaSternhafen_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaSternhafen_Arena_EventScript_TorchCheck
	end

HalunaSternhafen_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaSternhafen_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaSternhafen_Arena_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaSternhafen_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaSternhafen_Arena_EventScript_TorchCheck
	end

HalunaSternhafen_Arena_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaSternhafen_Arena_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaSternhafen_Arena_EventScript_TorchDone
	msgbox HalunaSternhafen_Arena_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNASTERNHAFEN_ARENA_TOTEM
	playse SE_M_DETECT
	waitse
HalunaSternhafen_Arena_EventScript_TorchDone::
	releaseall
	end

HalunaSternhafen_Arena_EventScript_TorchBurning::
	msgbox HalunaSternhafen_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaSternhafen_Arena_EventScript_TorchCold::
	msgbox HalunaSternhafen_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaSternhafen_Arena_Text_CaptainObstacle:
	.string "This hall is a test of its own:\p"
	.string "PSYCHIC WHIRLS spin you on until a\n"
	.string "wall or a golden ring stops you!$"

HalunaSternhafen_Arena_Text_CaptainTorches:
	.string "Light both tiki torches beside the\n"
	.string "dais. Their fire wakes the TOTEM!$"

HalunaSternhafen_Arena_Text_LeaderTorches:
	.string "Light the two tiki torches beside me.\n"
	.string "Their fire calls the TOTEM POKéMON!$"

HalunaSternhafen_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It will only burn for someone who\n"
	.string "has defeated SELENE.$"

HalunaSternhafen_Arena_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaSternhafen_Arena_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaSternhafen_Arena_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs at the altar!$"
