HalunaLianendorf_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaLianendorf_Arena_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaLianendorf_Arena_OnLoad
	.byte 0

HalunaLianendorf_Arena_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaLianendorf_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Arena_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaLianendorf_Arena_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaLianendorf_Arena_EventScript_LightRight
	end

HalunaLianendorf_Arena_EventScript_LightLeft::
	setmetatile 1, 2, 574, TRUE
	setmetatile 1, 3, 575, TRUE
	return

HalunaLianendorf_Arena_EventScript_LightRight::
	setmetatile 11, 2, 576, TRUE
	setmetatile 11, 3, 577, TRUE
	return

HalunaLianendorf_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_SHAWN, HalunaLianendorf_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_VIVIAN, HalunaLianendorf_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_BEN, HalunaLianendorf_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_WATTSON_1, HalunaLianendorf_Arena_Text_LeaderIntro, HalunaLianendorf_Arena_Text_LeaderDefeat, HalunaLianendorf_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_MAUVILLE_GYM, HalunaLianendorf_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_SHOCK_WAVE, HalunaLianendorf_Arena_EventScript_GiveTM
	msgbox HalunaLianendorf_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_LeaderDefeated::
	message HalunaLianendorf_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaLianendorf_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_MAUVILLE_GYM
	setflag FLAG_BADGE05_GET
	setvar VAR_0x8008, 3
	call Common_EventScript_SetGymTrainers
	goto HalunaLianendorf_Arena_EventScript_GiveTM
	end

HalunaLianendorf_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_GIGA_DRAIN
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_SHOCK_WAVE
	msgbox HalunaLianendorf_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaLianendorf_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_GRASSIUM_Z
	release
	end

HalunaLianendorf_Arena_EventScript_Jonas::
	trainerbattle_single TRAINER_SHAWN, HalunaLianendorf_Arena_Text_JonasIntro, HalunaLianendorf_Arena_Text_JonasDefeat
	msgbox HalunaLianendorf_Arena_Text_JonasPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Arena_EventScript_Rosa::
	trainerbattle_single TRAINER_VIVIAN, HalunaLianendorf_Arena_Text_RosaIntro, HalunaLianendorf_Arena_Text_RosaDefeat
	msgbox HalunaLianendorf_Arena_Text_RosaPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Arena_EventScript_Lukas::
	trainerbattle_single TRAINER_BEN, HalunaLianendorf_Arena_Text_LukasIntro, HalunaLianendorf_Arena_Text_LukasDefeat
	msgbox HalunaLianendorf_Arena_Text_LukasPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Arena_Text_LeaderIntro:
	.string "Welcome to my garden! I'm FLORA.\p"
	.string "I grew every vine in this village\n"
	.string "together with my Pokémon.\p"
	.string "Let's see if you take root or wilt!$"

HalunaLianendorf_Arena_Text_LeaderDefeat:
	.string "My blossoms have wilted… But they will\n"
	.string "bloom again!$"

HalunaLianendorf_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the VINE SEAL from\n"
	.string "FLORA.$"

HalunaLianendorf_Arena_Text_BadgeInfo:
	.string "With the VINE SEAL, Pokémon up to level\n"
	.string "44 will obey you.\p"
	.string "Take this with you, too!$"

HalunaLianendorf_Arena_Text_ExplainTM:
	.string "That's GIGA DRAIN. Your Pokémon drains\n"
	.string "the foe's strength and heals itself!\p"
	.string "The next trial is on Sickle Isle, in Dune\n"
	.string "Post.$"

HalunaLianendorf_Arena_Text_LeaderPostBattle:
	.string "Hardly any plants grow in the desert.\n"
	.string "Take plenty of water!$"

HalunaLianendorf_Arena_Text_JonasIntro:
	.string "Everything crawls and grows here.\n"
	.string "Wonderful!$"

HalunaLianendorf_Arena_Text_JonasDefeat:
	.string "Trampled…$"

HalunaLianendorf_Arena_Text_JonasPost:
	.string "Fomantis disguise themselves as\n"
	.string "leaves. Did you spot mine?$"

HalunaLianendorf_Arena_Text_RosaIntro:
	.string "Can you smell the flowers? They make\n"
	.string "you so sleepy…$"

HalunaLianendorf_Arena_Text_RosaDefeat:
	.string "Oh! You're wide awake!$"

HalunaLianendorf_Arena_Text_RosaPost:
	.string "FLORA showed me how to make herbal\n"
	.string "tea.$"

HalunaLianendorf_Arena_Text_LukasIntro:
	.string "I protect the Mistwood! Prove that you\n"
	.string "deserve it!$"

HalunaLianendorf_Arena_Text_LukasDefeat:
	.string "You may pass.$"

HalunaLianendorf_Arena_Text_LukasPost:
	.string "Respect nature, and nature will\n"
	.string "respect you.$"

HalunaLianendorf_Arena_EventScript_LeaderWait::
	msgbox HalunaLianendorf_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaLianendorf_Arena_EventScript_LeaderBeaten::
	msgbox HalunaLianendorf_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	msgbox HalunaLianendorf_Arena_Text_LeaderTorches, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain MAILE ----
HalunaLianendorf_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MAUVILLE_GYM, HalunaLianendorf_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_SHAWN, HalunaLianendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_VIVIAN, HalunaLianendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_BEN, HalunaLianendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_WATTSON_1, HalunaLianendorf_Arena_EventScript_CaptainKing
	msgbox HalunaLianendorf_Arena_Text_CaptainTorches, MSGBOX_DEFAULT
	msgbox HalunaLianendorf_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_CaptainStart::
	msgbox HalunaLianendorf_Arena_Text_Captain, MSGBOX_DEFAULT
	msgbox HalunaLianendorf_Arena_Text_CaptainObstacle, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_CaptainKing::
	msgbox HalunaLianendorf_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_CaptainAfter::
	msgbox HalunaLianendorf_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaLianendorf_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_SHAWN, HalunaLianendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_VIVIAN, HalunaLianendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_BEN, HalunaLianendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_WATTSON_1, HalunaLianendorf_Arena_EventScript_TotemWaitKing
	msgbox HalunaLianendorf_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_LURANTIS, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 1, 1, 0, 0, 0
	setwildbattle SPECIES_LURANTIS, 39
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaLianendorf_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_5
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaLianendorf_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaLianendorf_Arena_EventScript_LeaderDefeated
	end

HalunaLianendorf_Arena_EventScript_TotemWait::
	msgbox HalunaLianendorf_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_TotemWaitKing::
	msgbox HalunaLianendorf_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_TotemStay::
	release
	end

HalunaLianendorf_Arena_Text_Captain:
	.string "Welcome! I'm Captain MAILE.\p"
	.string "This is where the ISLAND TRIAL of\n"
	.string "Vineville begins!\p"
	.string "First, defeat the three Vine Gardeners\n"
	.string "in this hall.\p"
	.string "Then challenge Island Queen FLORA.\p"
	.string "Finally, the TOTEM POKéMON awaits at\n"
	.string "the altar!\p"
	.string "Island Queen FLORA is the gardener of\n"
	.string "the Mistwood.\p"
	.string "Fire, Flying, Ice and Bug moves will make\n"
	.string "her plants wilt!$"

HalunaLianendorf_Arena_Text_CaptainKing:
	.string "The three Vine Gardeners have been\n"
	.string "beaten!\p"
	.string "Now Island Queen FLORA awaits. She\n"
	.string "battles with six Pokémon and sees\l"
	.string "through every trick!$"

HalunaLianendorf_Arena_Text_CaptainAltar:
	.string "You defeated FLORA!\p"
	.string "Now only the TOTEM POKéMON at the\n"
	.string "altar is left.\p"
	.string "Careful: an aura boosts its ATK and\n"
	.string "DEF!\p"
	.string "You can't run away!$"

HalunaLianendorf_Arena_Text_CaptainAfter:
	.string "You defeated FLORA! The jungle bows to\n"
	.string "you!$"

HalunaLianendorf_Arena_Text_TotemWait:
	.string "A mighty aura hangs over the altar…\p"
	.string "First, defeat Captain MAILE's three\n"
	.string "Vine Gardeners!$"

HalunaLianendorf_Arena_Text_TotemWaitKing:
	.string "A mighty aura hangs over the altar…\p"
	.string "The TOTEM POKéMON only appears once\n"
	.string "FLORA is defeated!$"

HalunaLianendorf_Arena_Text_TotemAppears:
	.string "Petals whirl through the air…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaLianendorf_Arena_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL of\n"
	.string "Vineville!$"

HalunaLianendorf_Arena_Text_LeaderWait:
	.string "I'm FLORA, the Island Queen of\n"
	.string "Vineville.\p"
	.string "First, defeat Captain MAILE's three\n"
	.string "Vine Gardeners. Then we'll battle!$"

HalunaLianendorf_Arena_Text_LeaderBeaten:
	.string "Strong! But your trial isn't over yet.\p"
	.string "The TOTEM POKéMON awaits at the altar.\p"
	.string "Defeat it, and my seal is yours!$"

HalunaLianendorf_Arena_Text_GiftZ:
	.string "Take the GRASSIUM Z too. Grass-type\n"
	.string "moves will bloom into Z-MOVES!$"

@ ---- the tiki torches at the dais: both lit -> the totem Pokemon appears ----
HalunaLianendorf_Arena_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaLianendorf_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_WATTSON_1, HalunaLianendorf_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaLianendorf_Arena_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaLianendorf_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaLianendorf_Arena_EventScript_TorchCheck
	end

HalunaLianendorf_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaLianendorf_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_WATTSON_1, HalunaLianendorf_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaLianendorf_Arena_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaLianendorf_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaLianendorf_Arena_EventScript_TorchCheck
	end

HalunaLianendorf_Arena_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaLianendorf_Arena_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaLianendorf_Arena_EventScript_TorchDone
	msgbox HalunaLianendorf_Arena_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNALIANENDORF_ARENA_TOTEM
	playse SE_M_DETECT
	waitse
HalunaLianendorf_Arena_EventScript_TorchDone::
	releaseall
	end

HalunaLianendorf_Arena_EventScript_TorchBurning::
	msgbox HalunaLianendorf_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaLianendorf_Arena_EventScript_TorchCold::
	msgbox HalunaLianendorf_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaLianendorf_Arena_Text_CaptainObstacle:
	.string "This hall is a test of its own:\p"
	.string "The VINES pull you along, and ROOT\n"
	.string "STEPS can only be jumped one way!$"

HalunaLianendorf_Arena_Text_CaptainTorches:
	.string "Light both tiki torches beside the\n"
	.string "dais. Their fire wakes the TOTEM!$"

HalunaLianendorf_Arena_Text_LeaderTorches:
	.string "Light the two tiki torches beside me.\n"
	.string "Their fire calls the TOTEM POKéMON!$"

HalunaLianendorf_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It will only burn for someone who\n"
	.string "has defeated FLORA.$"

HalunaLianendorf_Arena_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaLianendorf_Arena_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaLianendorf_Arena_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs at the altar!$"
