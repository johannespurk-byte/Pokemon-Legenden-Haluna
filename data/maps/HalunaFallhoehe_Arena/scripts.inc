HalunaFallhoehe_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaFallhoehe_Arena_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaFallhoehe_Arena_OnLoad
	.byte 0

HalunaFallhoehe_Arena_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaFallhoehe_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Arena_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaFallhoehe_Arena_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaFallhoehe_Arena_EventScript_LightRight
	end

HalunaFallhoehe_Arena_EventScript_LightLeft::
	setmetatile 1, 2, 574, TRUE
	setmetatile 1, 3, 575, TRUE
	return

HalunaFallhoehe_Arena_EventScript_LightRight::
	setmetatile 11, 2, 576, TRUE
	setmetatile 11, 3, 577, TRUE
	return

HalunaFallhoehe_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_JARED, HalunaFallhoehe_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_FLINT, HalunaFallhoehe_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_ASHLEY, HalunaFallhoehe_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_WINONA_1, HalunaFallhoehe_Arena_Text_LeaderIntro, HalunaFallhoehe_Arena_Text_LeaderDefeat, HalunaFallhoehe_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_FORTREE_GYM, HalunaFallhoehe_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_AERIAL_ACE, HalunaFallhoehe_Arena_EventScript_GiveTM
	msgbox HalunaFallhoehe_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_LeaderDefeated::
	message HalunaFallhoehe_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaFallhoehe_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_FORTREE_GYM
	setflag FLAG_BADGE04_GET
	setvar VAR_0x8008, 6
	call Common_EventScript_SetGymTrainers
	goto HalunaFallhoehe_Arena_EventScript_GiveTM
	end

HalunaFallhoehe_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_AERIAL_ACE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_AERIAL_ACE
	msgbox HalunaFallhoehe_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaFallhoehe_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_FLYINIUM_Z
	msgbox HalunaFallhoehe_Arena_Text_GiftMegaRing, MSGBOX_DEFAULT
	giveitem ITEM_MEGA_RING
	switch VAR_HALUNA_PARTNER
	case 4, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_1_0
	case 5, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_1_1
	case 6, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_1_2
	case 7, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_2_0
	case 9, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_2_2
	case 10, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_3_0
	case 11, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_3_1
	case 12, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_3_2
	case 17, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_5_1
	case 19, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_6_0
	case 20, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_6_1
	case 21, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_6_2
	case 28, HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_9_0
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done
HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done:
	setflag FLAG_RECEIVED_HM_STRENGTH
	setvar VAR_0x8004, HALUNA_RIDE_HARIYAMA
	call Common_EventScript_HalunaRegisterRide
	release
	end

HalunaFallhoehe_Arena_EventScript_Paul::
	trainerbattle_single TRAINER_JARED, HalunaFallhoehe_Arena_Text_PaulIntro, HalunaFallhoehe_Arena_Text_PaulDefeat
	msgbox HalunaFallhoehe_Arena_Text_PaulPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Arena_EventScript_Tobi::
	trainerbattle_single TRAINER_FLINT, HalunaFallhoehe_Arena_Text_TobiIntro, HalunaFallhoehe_Arena_Text_TobiDefeat
	msgbox HalunaFallhoehe_Arena_Text_TobiPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Arena_EventScript_Mira::
	trainerbattle_single TRAINER_ASHLEY, HalunaFallhoehe_Arena_Text_MiraIntro, HalunaFallhoehe_Arena_Text_MiraDefeat
	msgbox HalunaFallhoehe_Arena_Text_MiraPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Arena_Text_LeaderIntro:
	.string "I'm FALKO. Every morning I fly with my\n"
	.string "Pokémon through the mist above the\l"
	.string "waterfall.\p"
	.string "Can you keep up with the wind?$"

HalunaFallhoehe_Arena_Text_LeaderDefeat:
	.string "The wind has turned… You win!$"

HalunaFallhoehe_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the MIST SEAL from\n"
	.string "FALKO.$"

HalunaFallhoehe_Arena_Text_BadgeInfo:
	.string "With the MIST SEAL, Pokémon up to level\n"
	.string "38 will obey you.\p"
	.string "Take this with you, too!$"

HalunaFallhoehe_Arena_Text_ExplainTM:
	.string "That's AERIAL ACE. This move never\n"
	.string "misses, fast as the wind!\p"
	.string "In the west, in Vineville, the next trial\n"
	.string "awaits!$"

HalunaFallhoehe_Arena_Text_LeaderPostBattle:
	.string "When the mist clears, you can see Sky\n"
	.string "Isle. That's your goal!$"

HalunaFallhoehe_Arena_Text_PaulIntro:
	.string "My birds can see you from far away!$"

HalunaFallhoehe_Arena_Text_PaulDefeat:
	.string "Crash landing!$"

HalunaFallhoehe_Arena_Text_PaulPost:
	.string "The hedges here are like a maze. Don't\n"
	.string "get lost!$"

HalunaFallhoehe_Arena_Text_TobiIntro:
	.string "I camp by the waterfall every night.\n"
	.string "I'm in top shape!$"

HalunaFallhoehe_Arena_Text_TobiDefeat:
	.string "Tent packed up…$"

HalunaFallhoehe_Arena_Text_TobiPost:
	.string "At night my Fletchinder warms the\n"
	.string "whole tent. So cozy!$"

HalunaFallhoehe_Arena_Text_MiraIntro:
	.string "My umbrella protects me from the spray.\n"
	.string "And from you!$"

HalunaFallhoehe_Arena_Text_MiraDefeat:
	.string "My umbrella flipped inside out!$"

HalunaFallhoehe_Arena_Text_MiraPost:
	.string "Masquerain can't fly with wet wings.\n"
	.string "So I share my umbrella!$"

HalunaFallhoehe_Arena_EventScript_LeaderWait::
	msgbox HalunaFallhoehe_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaFallhoehe_Arena_EventScript_LeaderBeaten::
	msgbox HalunaFallhoehe_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	msgbox HalunaFallhoehe_Arena_Text_LeaderTorches, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain AURO ----
HalunaFallhoehe_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_FORTREE_GYM, HalunaFallhoehe_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_JARED, HalunaFallhoehe_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_FLINT, HalunaFallhoehe_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_ASHLEY, HalunaFallhoehe_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_WINONA_1, HalunaFallhoehe_Arena_EventScript_CaptainKing
	msgbox HalunaFallhoehe_Arena_Text_CaptainTorches, MSGBOX_DEFAULT
	msgbox HalunaFallhoehe_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_CaptainStart::
	msgbox HalunaFallhoehe_Arena_Text_Captain, MSGBOX_DEFAULT
	msgbox HalunaFallhoehe_Arena_Text_CaptainObstacle, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_CaptainKing::
	msgbox HalunaFallhoehe_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_CaptainAfter::
	msgbox HalunaFallhoehe_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaFallhoehe_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_JARED, HalunaFallhoehe_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_FLINT, HalunaFallhoehe_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_ASHLEY, HalunaFallhoehe_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_WINONA_1, HalunaFallhoehe_Arena_EventScript_TotemWaitKing
	msgbox HalunaFallhoehe_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_BRAVIARY, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 1, 0, 0, 0, 0
	setwildbattle SPECIES_BRAVIARY, 33
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaFallhoehe_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_4
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaFallhoehe_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaFallhoehe_Arena_EventScript_LeaderDefeated
	end

HalunaFallhoehe_Arena_EventScript_TotemWait::
	msgbox HalunaFallhoehe_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_TotemWaitKing::
	msgbox HalunaFallhoehe_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_TotemStay::
	release
	end

HalunaFallhoehe_Arena_Text_Captain:
	.string "Welcome! I'm Captain AURO.\p"
	.string "This is where the ISLAND TRIAL of\n"
	.string "Falltop begins!\p"
	.string "First, defeat the three Wind Riders in\n"
	.string "this hall.\p"
	.string "Then challenge Island King FALKO.\p"
	.string "Finally, the TOTEM POKéMON awaits at\n"
	.string "the altar!\p"
	.string "Island King FALKO trains his Flying\n"
	.string "Pokémon at the waterfall.\p"
	.string "Electric, Ice and Rock moves will bring\n"
	.string "them down from the sky!$"

HalunaFallhoehe_Arena_Text_CaptainKing:
	.string "The three Wind Riders have been\n"
	.string "beaten!\p"
	.string "Now Island King FALKO awaits. He\n"
	.string "battles with six Pokémon and sees\l"
	.string "through every trick!$"

HalunaFallhoehe_Arena_Text_CaptainAltar:
	.string "You defeated FALKO!\p"
	.string "Now only the TOTEM POKéMON at the\n"
	.string "altar is left.\p"
	.string "Careful: an aura boosts its ATK!\p"
	.string "You can't run away!$"

HalunaFallhoehe_Arena_Text_CaptainAfter:
	.string "You defeated FALKO! Now you're flying\n"
	.string "high!$"

HalunaFallhoehe_Arena_Text_TotemWait:
	.string "A mighty aura hangs over the altar…\p"
	.string "First, defeat Captain AURO's three\n"
	.string "Wind Riders!$"

HalunaFallhoehe_Arena_Text_TotemWaitKing:
	.string "A mighty aura hangs over the altar…\p"
	.string "The TOTEM POKéMON only appears once\n"
	.string "FALKO is defeated!$"

HalunaFallhoehe_Arena_Text_TotemAppears:
	.string "A storm sweeps over the altar…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaFallhoehe_Arena_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL of\n"
	.string "Falltop!$"

HalunaFallhoehe_Arena_Text_LeaderWait:
	.string "I'm FALKO, the Island King of Falltop.\p"
	.string "First, defeat Captain AURO's three\n"
	.string "Wind Riders. Then we'll battle!$"

HalunaFallhoehe_Arena_Text_LeaderBeaten:
	.string "Strong! But your trial isn't over yet.\p"
	.string "The TOTEM POKéMON awaits at the altar.\p"
	.string "Defeat it, and my seal is yours!$"

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_1_0::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_VENUSAURITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_1_1::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_CHARIZARDITE_X
	giveitem ITEM_CHARIZARDITE_Y
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_1_2::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_BLASTOISINITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_2_0::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_MEGANIUMITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_2_2::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_FERALIGITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_3_0::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_SCEPTILITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_3_1::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_BLAZIKENITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_3_2::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_SWAMPERTITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_5_1::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_EMBOARITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_6_0::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_CHESNAUGHTITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_6_1::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_DELPHOXITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_6_2::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_GRENINJITE
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done

HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_9_0::
	msgbox HalunaFallhoehe_Arena_Text_GiftPartnerMega, MSGBOX_DEFAULT
	giveitem ITEM_RAICHUNITE_X
	giveitem ITEM_RAICHUNITE_Y
	goto HalunaFallhoehe_Arena_EventScript_GiftPartnerMega_Done
HalunaFallhoehe_Arena_Text_GiftZ:
	.string "This FLYINIUM Z belongs to you now.\n"
	.string "It lifts a Flying-type move skyward!$"

HalunaFallhoehe_Arena_Text_GiftMegaRing:
	.string "One more thing. This MEGA RING was\n"
	.string "found in old ruins on the islands.\p"
	.string "If a Pokémon holds its MEGA STONE,\n"
	.string "it can Mega Evolve once a battle.\p"
	.string "MEGA STONES are hidden all over\n"
	.string "the islands, often near the Pokémon\l"
	.string "they belong to. Keep your eyes open!$"

HalunaFallhoehe_Arena_Text_GiftPartnerMega:
	.string "Your partner's line can Mega Evolve!\n"
	.string "Its MEGA STONE is yours, too.$"

@ ---- the tiki torches at the dais: both lit -> the totem Pokemon appears ----
HalunaFallhoehe_Arena_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaFallhoehe_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_WINONA_1, HalunaFallhoehe_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaFallhoehe_Arena_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaFallhoehe_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaFallhoehe_Arena_EventScript_TorchCheck
	end

HalunaFallhoehe_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaFallhoehe_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_WINONA_1, HalunaFallhoehe_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaFallhoehe_Arena_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaFallhoehe_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaFallhoehe_Arena_EventScript_TorchCheck
	end

HalunaFallhoehe_Arena_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaFallhoehe_Arena_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaFallhoehe_Arena_EventScript_TorchDone
	msgbox HalunaFallhoehe_Arena_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNAFALLHOEHE_ARENA_TOTEM
	playse SE_M_DETECT
	waitse
HalunaFallhoehe_Arena_EventScript_TorchDone::
	releaseall
	end

HalunaFallhoehe_Arena_EventScript_TorchBurning::
	msgbox HalunaFallhoehe_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaFallhoehe_Arena_EventScript_TorchCold::
	msgbox HalunaFallhoehe_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaFallhoehe_Arena_Text_CaptainObstacle:
	.string "This hall is a test of its own:\p"
	.string "The GUSTS blow you on until you hit\n"
	.string "a wall. Find the one that lifts you!$"

HalunaFallhoehe_Arena_Text_CaptainTorches:
	.string "Light both tiki torches beside the\n"
	.string "dais. Their fire wakes the TOTEM!$"

HalunaFallhoehe_Arena_Text_LeaderTorches:
	.string "Light the two tiki torches beside me.\n"
	.string "Their fire calls the TOTEM POKéMON!$"

HalunaFallhoehe_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It will only burn for someone who\n"
	.string "has defeated FALKO.$"

HalunaFallhoehe_Arena_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaFallhoehe_Arena_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaFallhoehe_Arena_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs at the altar!$"
