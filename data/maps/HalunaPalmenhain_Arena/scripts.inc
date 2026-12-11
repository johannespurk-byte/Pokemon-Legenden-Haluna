HalunaPalmenhain_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPalmenhain_Arena_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaPalmenhain_Arena_OnLoad
	.byte 0

HalunaPalmenhain_Arena_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaPalmenhain_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaPalmenhain_Arena_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaPalmenhain_Arena_EventScript_LightRight
	end

HalunaPalmenhain_Arena_EventScript_LightLeft::
	setmetatile 1, 2, 574, TRUE
	setmetatile 1, 3, 575, TRUE
	return

HalunaPalmenhain_Arena_EventScript_LightRight::
	setmetatile 11, 2, 576, TRUE
	setmetatile 11, 3, 577, TRUE
	return

HalunaPalmenhain_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_Text_LeaderIntro, HalunaPalmenhain_Arena_Text_LeaderDefeat, HalunaPalmenhain_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_RUSTBORO_GYM, HalunaPalmenhain_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_ROCK_TOMB, HalunaPalmenhain_Arena_EventScript_GiveTM
	msgbox HalunaPalmenhain_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_LeaderDefeated::
	message HalunaPalmenhain_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaPalmenhain_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_RUSTBORO_GYM
	setflag FLAG_BADGE01_GET
	setvar VAR_0x8008, 1
	call Common_EventScript_SetGymTrainers
	goto HalunaPalmenhain_Arena_EventScript_GiveTM
	end

HalunaPalmenhain_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_WATER_PULSE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_ROCK_TOMB
	msgbox HalunaPalmenhain_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaPalmenhain_Arena_Text_GiftZRing, MSGBOX_DEFAULT
	giveitem ITEM_Z_POWER_RING
	msgbox HalunaPalmenhain_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_WATERIUM_Z
	switch VAR_HALUNA_PARTNER
	case 1, HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_0_0
	case 2, HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_0_1
	case 3, HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_0_2
	case 28, HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_9_0
	case 29, HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_9_1
	goto HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_Done
HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_Done:
	release
	end

HalunaPalmenhain_Arena_EventScript_Jannik::
	trainerbattle_single TRAINER_JOSH, HalunaPalmenhain_Arena_Text_JannikIntro, HalunaPalmenhain_Arena_Text_JannikDefeat
	msgbox HalunaPalmenhain_Arena_Text_JannikPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Arena_EventScript_Lotta::
	trainerbattle_single TRAINER_TOMMY, HalunaPalmenhain_Arena_Text_LottaIntro, HalunaPalmenhain_Arena_Text_LottaDefeat
	msgbox HalunaPalmenhain_Arena_Text_LottaPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Arena_EventScript_Bernd::
	trainerbattle_single TRAINER_MARC, HalunaPalmenhain_Arena_Text_BerndIntro, HalunaPalmenhain_Arena_Text_BerndDefeat
	msgbox HalunaPalmenhain_Arena_Text_BerndPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Arena_Text_LeaderIntro:
	.string "You beat Captain MARLIN's Wave Riders!\p"
	.string "I'm KORALIA, the Island Queen of\n"
	.string "Palmgrove.\p"
	.string "My Pokémon grew up with the waves of\n"
	.string "the Coral Reef.\p"
	.string "The GRAND TRIAL begins!$"

HalunaPalmenhain_Arena_Text_LeaderDefeat:
	.string "The tide has gone out… You win!$"

HalunaPalmenhain_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the CORAL SEAL from\n"
	.string "KORALIA.$"

HalunaPalmenhain_Arena_Text_BadgeInfo:
	.string "With the CORAL SEAL, Pokémon up to\n"
	.string "level 20 will obey you.\p"
	.string "And take this with you, too!$"

HalunaPalmenhain_Arena_Text_ExplainTM:
	.string "That's WATER PULSE. The wave can even\n"
	.string "confuse your foe!\p"
	.string "The next island trial awaits on Ember\n"
	.string "Isle. Good luck!$"

HalunaPalmenhain_Arena_Text_LeaderPostBattle:
	.string "Follow the waves east, all the way to\n"
	.string "Ember Isle!$"

HalunaPalmenhain_Arena_Text_JannikIntro:
	.string "Ahoy! I'm one of Captain MARLIN's Wave\n"
	.string "Riders. Here we go!$"

HalunaPalmenhain_Arena_Text_JannikDefeat:
	.string "Man overboard!$"

HalunaPalmenhain_Arena_Text_JannikPost:
	.string "The TOTEM POKéMON is way stronger than\n"
	.string "me. Be careful!$"

HalunaPalmenhain_Arena_Text_LottaIntro:
	.string "My swim ring and I are unbeatable!$"

HalunaPalmenhain_Arena_Text_LottaDefeat:
	.string "Blub… I'm out of air.$"

HalunaPalmenhain_Arena_Text_LottaPost:
	.string "When I grow up, I'll be an Island Queen!$"

HalunaPalmenhain_Arena_Text_BerndIntro:
	.string "Nothing's biting today. Maybe you'll\n"
	.string "take the bait?$"

HalunaPalmenhain_Arena_Text_BerndDefeat:
	.string "My catch got away!$"

HalunaPalmenhain_Arena_Text_BerndPost:
	.string "Patience is everything. In fishing and\n"
	.string "in the island trial.$"

HalunaPalmenhain_Arena_EventScript_LeaderWait::
	msgbox HalunaPalmenhain_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaPalmenhain_Arena_EventScript_LeaderBeaten::
	msgbox HalunaPalmenhain_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	msgbox HalunaPalmenhain_Arena_Text_LeaderTorches, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain MARLIN ----
HalunaPalmenhain_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_RUSTBORO_GYM, HalunaPalmenhain_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_EventScript_CaptainKing
	msgbox HalunaPalmenhain_Arena_Text_CaptainTorches, MSGBOX_DEFAULT
	msgbox HalunaPalmenhain_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_CaptainStart::
	msgbox HalunaPalmenhain_Arena_Text_Captain, MSGBOX_DEFAULT
	msgbox HalunaPalmenhain_Arena_Text_CaptainObstacle, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_CaptainKing::
	msgbox HalunaPalmenhain_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_CaptainAfter::
	msgbox HalunaPalmenhain_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaPalmenhain_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_EventScript_TotemWaitKing
	msgbox HalunaPalmenhain_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_ARAQUANID, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 1, 0, 0, 1
	setwildbattle SPECIES_ARAQUANID, 15
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaPalmenhain_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_1
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaPalmenhain_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaPalmenhain_Arena_EventScript_LeaderDefeated
	end

HalunaPalmenhain_Arena_EventScript_TotemWait::
	msgbox HalunaPalmenhain_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_TotemWaitKing::
	msgbox HalunaPalmenhain_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_TotemStay::
	release
	end

HalunaPalmenhain_Arena_Text_Captain:
	.string "Welcome! I'm Captain\n"
	.string "MARLIN.\p"
	.string "This is where the ISLAND TRIAL\n"
	.string "of Palmgrove begins!\p"
	.string "First, defeat the three\n"
	.string "Wave Riders in this hall.\p"
	.string "Then challenge Island Queen\n"
	.string "KORALIA.\p"
	.string "Finally, the TOTEM POKéMON\n"
	.string "awaits at the altar!\p"
	.string "Island Queen KORALIA relies on Water\n"
	.string "Pokémon.\p"
	.string "Grass and Electric moves are worth\n"
	.string "their weight in gold here!$"

HalunaPalmenhain_Arena_Text_CaptainKing:
	.string "The three Wave Riders\n"
	.string "have been beaten!\p"
	.string "Now Island Queen KORALIA awaits.\n"
	.string "She battles with six Pokémon\l"
	.string "and sees through every trick!$"

HalunaPalmenhain_Arena_Text_CaptainAltar:
	.string "You defeated KORALIA!\p"
	.string "Now only the TOTEM POKéMON at\n"
	.string "the altar is left.\p"
	.string "Careful: an aura boosts its\n"
	.string "DEF and SP. DEF!\p"
	.string "You can't run away!$"

HalunaPalmenhain_Arena_Text_CaptainAfter:
	.string "The CORAL SEAL! You're ready for the\n"
	.string "next island!$"

HalunaPalmenhain_Arena_Text_TotemWait:
	.string "A mighty aura hangs over the\n"
	.string "altar…\p"
	.string "First, defeat Captain MARLIN's\n"
	.string "three Wave Riders!$"

HalunaPalmenhain_Arena_Text_TotemWaitKing:
	.string "A mighty aura hangs over the\n"
	.string "altar…\p"
	.string "The TOTEM POKéMON only appears\n"
	.string "once KORALIA is defeated!$"

HalunaPalmenhain_Arena_Text_TotemAppears:
	.string "The water at the altar foams up…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaPalmenhain_Arena_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND\n"
	.string "TRIAL of Palmgrove!$"

HalunaPalmenhain_Arena_Text_LeaderWait:
	.string "I'm KORALIA, the Island Queen\n"
	.string "of Palmgrove.\p"
	.string "First, defeat Captain MARLIN's\n"
	.string "three Wave Riders.\l"
	.string "Then we'll battle!$"

HalunaPalmenhain_Arena_Text_LeaderBeaten:
	.string "Strong! But your trial isn't over yet.\p"
	.string "The TOTEM POKéMON awaits at the altar.\p"
	.string "Defeat it, and my seal is yours!$"

HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_0_0::
	msgbox HalunaPalmenhain_Arena_Text_GiftPartnerZ, MSGBOX_DEFAULT
	giveitem ITEM_DECIDIUM_Z
	goto HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_Done

HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_0_1::
	msgbox HalunaPalmenhain_Arena_Text_GiftPartnerZ, MSGBOX_DEFAULT
	giveitem ITEM_INCINIUM_Z
	goto HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_Done

HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_0_2::
	msgbox HalunaPalmenhain_Arena_Text_GiftPartnerZ, MSGBOX_DEFAULT
	giveitem ITEM_PRIMARIUM_Z
	goto HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_Done

HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_9_0::
	msgbox HalunaPalmenhain_Arena_Text_GiftPartnerZ, MSGBOX_DEFAULT
	giveitem ITEM_PIKANIUM_Z
	goto HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_Done

HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_9_1::
	msgbox HalunaPalmenhain_Arena_Text_GiftPartnerZ, MSGBOX_DEFAULT
	giveitem ITEM_EEVIUM_Z
	goto HalunaPalmenhain_Arena_EventScript_GiftPartnerZ_Done
HalunaPalmenhain_Arena_Text_GiftZRing:
	.string "This Z-RING is a gift from the island\n"
	.string "elders to every trial goer.\p"
	.string "When your Pokémon holds a Z-CRYSTAL,\n"
	.string "it can unleash a Z-MOVE once a battle!$"

HalunaPalmenhain_Arena_Text_GiftZ:
	.string "And this WATERIUM Z is proof that you\n"
	.string "passed my grand trial.\p"
	.string "Give it to a Pokémon that knows a\n"
	.string "Water-type move!$"

HalunaPalmenhain_Arena_Text_GiftPartnerZ:
	.string "Oh, and your partner should have its\n"
	.string "very own Z-CRYSTAL. Here you go!$"

@ ---- the tiki torches at the dais: both lit -> the totem Pokemon appears ----
HalunaPalmenhain_Arena_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaPalmenhain_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaPalmenhain_Arena_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaPalmenhain_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaPalmenhain_Arena_EventScript_TorchCheck
	end

HalunaPalmenhain_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaPalmenhain_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaPalmenhain_Arena_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaPalmenhain_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaPalmenhain_Arena_EventScript_TorchCheck
	end

HalunaPalmenhain_Arena_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaPalmenhain_Arena_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaPalmenhain_Arena_EventScript_TorchDone
	msgbox HalunaPalmenhain_Arena_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNAPALMENHAIN_ARENA_TOTEM
	playse SE_M_DETECT
	waitse
HalunaPalmenhain_Arena_EventScript_TorchDone::
	releaseall
	end

HalunaPalmenhain_Arena_EventScript_TorchBurning::
	msgbox HalunaPalmenhain_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaPalmenhain_Arena_EventScript_TorchCold::
	msgbox HalunaPalmenhain_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaPalmenhain_Arena_Text_CaptainObstacle:
	.string "This hall is a test of its own:\p"
	.string "The CURRENTS in this hall push you\n"
	.string "along. Let them carry you to the walls!$"

HalunaPalmenhain_Arena_Text_CaptainTorches:
	.string "Light both tiki torches beside the\n"
	.string "dais. Their fire wakes the TOTEM!$"

HalunaPalmenhain_Arena_Text_LeaderTorches:
	.string "Light the two tiki torches beside me.\n"
	.string "Their fire calls the TOTEM POKéMON!$"

HalunaPalmenhain_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It will only burn for someone who\n"
	.string "has defeated KORALIA.$"

HalunaPalmenhain_Arena_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaPalmenhain_Arena_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaPalmenhain_Arena_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs at the altar!$"
