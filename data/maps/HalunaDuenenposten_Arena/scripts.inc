HalunaDuenenposten_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaDuenenposten_Arena_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaDuenenposten_Arena_OnLoad
	.byte 0

HalunaDuenenposten_Arena_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaDuenenposten_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Arena_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaDuenenposten_Arena_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaDuenenposten_Arena_EventScript_LightRight
	end

HalunaDuenenposten_Arena_EventScript_LightLeft::
	setmetatile 1, 2, 574, TRUE
	setmetatile 1, 3, 575, TRUE
	return

HalunaDuenenposten_Arena_EventScript_LightRight::
	setmetatile 11, 2, 576, TRUE
	setmetatile 11, 3, 577, TRUE
	return

HalunaDuenenposten_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_RANDALL, HalunaDuenenposten_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_MARY, HalunaDuenenposten_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_PARKER, HalunaDuenenposten_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_NORMAN_1, HalunaDuenenposten_Arena_Text_LeaderIntro, HalunaDuenenposten_Arena_Text_LeaderDefeat, HalunaDuenenposten_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_PETALBURG_GYM, HalunaDuenenposten_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_FACADE, HalunaDuenenposten_Arena_EventScript_GiveTM
	msgbox HalunaDuenenposten_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_LeaderDefeated::
	message HalunaDuenenposten_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaDuenenposten_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_PETALBURG_GYM
	setflag FLAG_BADGE06_GET
	setvar VAR_0x8008, 5
	call Common_EventScript_SetGymTrainers
	goto HalunaDuenenposten_Arena_EventScript_GiveTM
	end

HalunaDuenenposten_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_ROCK_TOMB
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_FACADE
	msgbox HalunaDuenenposten_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaDuenenposten_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_ROCKIUM_Z
	release
	end

HalunaDuenenposten_Arena_EventScript_Oda::
	trainerbattle_single TRAINER_RANDALL, HalunaDuenenposten_Arena_Text_OdaIntro, HalunaDuenenposten_Arena_Text_OdaDefeat
	msgbox HalunaDuenenposten_Arena_Text_OdaPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Arena_EventScript_Greta::
	trainerbattle_single TRAINER_MARY, HalunaDuenenposten_Arena_Text_GretaIntro, HalunaDuenenposten_Arena_Text_GretaDefeat
	msgbox HalunaDuenenposten_Arena_Text_GretaPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Arena_EventScript_Emil::
	trainerbattle_single TRAINER_PARKER, HalunaDuenenposten_Arena_Text_EmilIntro, HalunaDuenenposten_Arena_Text_EmilDefeat
	msgbox HalunaDuenenposten_Arena_Text_EmilPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Arena_Text_LeaderIntro:
	.string "I'm ROCCO. I spent years studying the\n"
	.string "rocks of the desert.\p"
	.string "My Pokémon are as old as Sickle Isle\n"
	.string "itself.\p"
	.string "Show me if you can make them waver!$"

HalunaDuenenposten_Arena_Text_LeaderDefeat:
	.string "Rockslide! I admit defeat.$"

HalunaDuenenposten_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the DUNE SEAL from\n"
	.string "ROCCO.$"

HalunaDuenenposten_Arena_Text_BadgeInfo:
	.string "With the DUNE SEAL, Pokémon up to level\n"
	.string "50 will obey you.\p"
	.string "Take this with you, too!$"

HalunaDuenenposten_Arena_Text_ExplainTM:
	.string "That's ROCK TOMB. It hits the foe and\n"
	.string "slows it down!\p"
	.string "Through the desert to the north, in\n"
	.string "Starhaven, the next trial awaits!$"

HalunaDuenenposten_Arena_Text_LeaderPostBattle:
	.string "Many secrets still lie beneath the sand\n"
	.string "of Route 7.$"

HalunaDuenenposten_Arena_Text_OdaIntro:
	.string "I tap every stone. Let's see how tough\n"
	.string "you are!$"

HalunaDuenenposten_Arena_Text_OdaDefeat:
	.string "Softer than I thought… me!$"

HalunaDuenenposten_Arena_Text_OdaPost:
	.string "Naclstack have salt in their armor.\n"
	.string "That makes them tough.$"

HalunaDuenenposten_Arena_Text_GretaIntro:
	.string "My Rockruff loves digging in the sand!$"

HalunaDuenenposten_Arena_Text_GretaDefeat:
	.string "Sand in the gears!$"

HalunaDuenenposten_Arena_Text_GretaPost:
	.string "Totemoa never moves when I look. But\n"
	.string "it's always somewhere else!$"

HalunaDuenenposten_Arena_Text_EmilIntro:
	.string "I found fossils in the desert. And\n"
	.string "brought them back to life!$"

HalunaDuenenposten_Arena_Text_EmilDefeat:
	.string "Extinct again…$"

HalunaDuenenposten_Arena_Text_EmilPost:
	.string "Maybe there are more fossils in the\n"
	.string "Salt Cave.$"

HalunaDuenenposten_Arena_EventScript_LeaderWait::
	msgbox HalunaDuenenposten_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaDuenenposten_Arena_EventScript_LeaderBeaten::
	msgbox HalunaDuenenposten_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	msgbox HalunaDuenenposten_Arena_Text_LeaderTorches, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain KOA ----
HalunaDuenenposten_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_PETALBURG_GYM, HalunaDuenenposten_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_RANDALL, HalunaDuenenposten_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MARY, HalunaDuenenposten_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_PARKER, HalunaDuenenposten_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_NORMAN_1, HalunaDuenenposten_Arena_EventScript_CaptainKing
	msgbox HalunaDuenenposten_Arena_Text_CaptainTorches, MSGBOX_DEFAULT
	msgbox HalunaDuenenposten_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_CaptainStart::
	msgbox HalunaDuenenposten_Arena_Text_Captain, MSGBOX_DEFAULT
	msgbox HalunaDuenenposten_Arena_Text_CaptainObstacle, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_CaptainKing::
	msgbox HalunaDuenenposten_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_CaptainAfter::
	msgbox HalunaDuenenposten_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaDuenenposten_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_RANDALL, HalunaDuenenposten_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_MARY, HalunaDuenenposten_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_PARKER, HalunaDuenenposten_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_NORMAN_1, HalunaDuenenposten_Arena_EventScript_TotemWaitKing
	msgbox HalunaDuenenposten_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_STONJOURNER, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 1, 0, 0, 0
	setwildbattle SPECIES_STONJOURNER, 45
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaDuenenposten_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_6
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaDuenenposten_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaDuenenposten_Arena_EventScript_LeaderDefeated
	end

HalunaDuenenposten_Arena_EventScript_TotemWait::
	msgbox HalunaDuenenposten_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_TotemWaitKing::
	msgbox HalunaDuenenposten_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_TotemStay::
	release
	end

HalunaDuenenposten_Arena_Text_Captain:
	.string "Welcome! I'm Captain KOA.\p"
	.string "This is where the ISLAND TRIAL of Dune\n"
	.string "Post begins!\p"
	.string "First, defeat the three Rock Keepers in\n"
	.string "this hall.\p"
	.string "Then challenge Island King ROCCO.\p"
	.string "Finally, the TOTEM POKéMON awaits at\n"
	.string "the altar!\p"
	.string "Island King ROCCO is as hard as the\n"
	.string "rock of the desert.\p"
	.string "Water, Grass, Fighting, Ground and\n"
	.string "Steel moves will crack him!$"

HalunaDuenenposten_Arena_Text_CaptainKing:
	.string "The three Rock Keepers have been\n"
	.string "beaten!\p"
	.string "Now Island King ROCCO awaits. He\n"
	.string "battles with six Pokémon and sees\l"
	.string "through every trick!$"

HalunaDuenenposten_Arena_Text_CaptainAltar:
	.string "You defeated ROCCO!\p"
	.string "Now only the TOTEM POKéMON at the\n"
	.string "altar is left.\p"
	.string "Careful: an aura boosts its DEF!\p"
	.string "You can't run away!$"

HalunaDuenenposten_Arena_Text_CaptainAfter:
	.string "You crumbled ROCCO! Incredible!$"

HalunaDuenenposten_Arena_Text_TotemWait:
	.string "A mighty aura hangs over the altar…\p"
	.string "First, defeat Captain KOA's three Rock\n"
	.string "Keepers!$"

HalunaDuenenposten_Arena_Text_TotemWaitKing:
	.string "A mighty aura hangs over the altar…\p"
	.string "The TOTEM POKéMON only appears once\n"
	.string "ROCCO is defeated!$"

HalunaDuenenposten_Arena_Text_TotemAppears:
	.string "The ground at the altar trembles…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaDuenenposten_Arena_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL of\n"
	.string "Dune Post!$"

HalunaDuenenposten_Arena_Text_LeaderWait:
	.string "I'm ROCCO, the Island King of Dune\n"
	.string "Post.\p"
	.string "First, defeat Captain KOA's three Rock\n"
	.string "Keepers. Then we'll battle!$"

HalunaDuenenposten_Arena_Text_LeaderBeaten:
	.string "Strong! But your trial isn't over yet.\p"
	.string "The TOTEM POKéMON awaits at the altar.\p"
	.string "Defeat it, and my seal is yours!$"

HalunaDuenenposten_Arena_Text_GiftZ:
	.string "This ROCKIUM Z is hard as stone.\n"
	.string "It powers up a Rock-type move!$"

@ ---- the tiki torches at the dais: both lit -> the totem Pokemon appears ----
HalunaDuenenposten_Arena_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaDuenenposten_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_NORMAN_1, HalunaDuenenposten_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaDuenenposten_Arena_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaDuenenposten_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaDuenenposten_Arena_EventScript_TorchCheck
	end

HalunaDuenenposten_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaDuenenposten_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_NORMAN_1, HalunaDuenenposten_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaDuenenposten_Arena_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaDuenenposten_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaDuenenposten_Arena_EventScript_TorchCheck
	end

HalunaDuenenposten_Arena_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaDuenenposten_Arena_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaDuenenposten_Arena_EventScript_TorchDone
	msgbox HalunaDuenenposten_Arena_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNADUENENPOSTEN_ARENA_TOTEM
	playse SE_M_DETECT
	waitse
HalunaDuenenposten_Arena_EventScript_TorchDone::
	releaseall
	end

HalunaDuenenposten_Arena_EventScript_TorchBurning::
	msgbox HalunaDuenenposten_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaDuenenposten_Arena_EventScript_TorchCold::
	msgbox HalunaDuenenposten_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaDuenenposten_Arena_Text_CaptainObstacle:
	.string "This hall is a test of its own:\p"
	.string "On the SCREE SLOPE you slide until a\n"
	.string "rock stops you. Plan every step!$"

HalunaDuenenposten_Arena_Text_CaptainTorches:
	.string "Light both tiki torches beside the\n"
	.string "dais. Their fire wakes the TOTEM!$"

HalunaDuenenposten_Arena_Text_LeaderTorches:
	.string "Light the two tiki torches beside me.\n"
	.string "Their fire calls the TOTEM POKéMON!$"

HalunaDuenenposten_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It will only burn for someone who\n"
	.string "has defeated ROCCO.$"

HalunaDuenenposten_Arena_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaDuenenposten_Arena_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaDuenenposten_Arena_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs at the altar!$"
