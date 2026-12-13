HalunaPalmenhain_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HalunaPalmenhain_Arena_OnLoad
	.byte 0

HalunaPalmenhain_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_LightRight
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
	goto_if_unset FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_Text_LeaderIntro, HalunaPalmenhain_Arena_Text_LeaderDefeat, HalunaPalmenhain_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_RUSTBORO_GYM, HalunaPalmenhain_Arena_EventScript_LeaderDefeated
	goto_if_unset FLAG_RECEIVED_TM_ROCK_TOMB, HalunaPalmenhain_Arena_EventScript_GiveTM
	call HalunaArenaGift_EventScript_1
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
	call HalunaArenaGift_EventScript_1
	release
	end

HalunaPalmenhain_Arena_Text_LeaderIntro:
	.string "So the WAVE LAGOON has accepted you!\p"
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
	.string "level 23 will obey you.\p"
	.string "And take this with you, too!$"

HalunaPalmenhain_Arena_Text_ExplainTM:
	.string "That's WATER PULSE. The wave can even\n"
	.string "confuse your foe!\p"
	.string "The next island trial awaits on Ember\n"
	.string "Isle. Good luck!$"

HalunaPalmenhain_Arena_Text_LeaderPostBattle:
	.string "Follow the waves east, all the way to\n"
	.string "Ember Isle!$"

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

@ ---- the island trial itself is at WAVE LAGOON (HalunaPalmenhain_Ritual) ----
HalunaPalmenhain_Arena_EventScript_LeaderWait::
	msgbox HalunaPalmenhain_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaPalmenhain_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_RUSTBORO_GYM, HalunaPalmenhain_Arena_EventScript_GuideAfter
	msgbox HalunaPalmenhain_Arena_Text_Guide, MSGBOX_DEFAULT
	goto_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_GuideKing
	msgbox HalunaPalmenhain_Arena_Text_GuideTrial, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_GuideKing::
	msgbox HalunaPalmenhain_Arena_Text_GuideKing, MSGBOX_DEFAULT
	msgbox HalunaPalmenhain_Arena_Text_GuideHint, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_GuideAfter::
	msgbox HalunaPalmenhain_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_TorchLeft::
HalunaPalmenhain_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_TorchBurning
	msgbox HalunaPalmenhain_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaPalmenhain_Arena_EventScript_TorchBurning::
	msgbox HalunaPalmenhain_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaPalmenhain_Arena_Text_LeaderWait:
	.string "I'm KORALIA, the Island Queen\n"
	.string "of Palmgrove.\p"
	.string "First, pass Captain MARLIN's\n"
	.string "ISLAND TRIAL!\p"
	.string "It is held at the WAVE LAGOON,\n"
	.string "west of ROUTE 1.$"

HalunaPalmenhain_Arena_Text_Guide:
	.string "Welcome to the arena of\n"
	.string "Palmgrove!\p"
	.string "The CURRENTS in this hall push you\n"
	.string "along. Let them carry you to the walls!$"

HalunaPalmenhain_Arena_Text_GuideTrial:
	.string "But Island Queen KORALIA\n"
	.string "only battles those who have passed\l"
	.string "the ISLAND TRIAL.\p"
	.string "Captain MARLIN is waiting for you at the\n"
	.string "WAVE LAGOON.\p"
	.string "You'll find it west of ROUTE 1.$"

HalunaPalmenhain_Arena_Text_GuideKing:
	.string "You passed the trial! I can tell by\n"
	.string "the burning torches.\p"
	.string "Island Queen KORALIA battles with\n"
	.string "six Pokémon and sees through\l"
	.string "every trick!$"

HalunaPalmenhain_Arena_Text_GuideHint:
	.string "Island Queen KORALIA relies on Water\n"
	.string "Pokémon.\p"
	.string "Grass and Electric moves are worth\n"
	.string "their weight in gold here!$"

HalunaPalmenhain_Arena_Text_GuideAfter:
	.string "The CORAL SEAL! You're ready for the\n"
	.string "next island!$"

HalunaPalmenhain_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It lights up by itself when someone\n"
	.string "passes the ISLAND TRIAL.$"

HalunaPalmenhain_Arena_Text_TorchBurning:
	.string "The tiki torch burns with the fire of\n"
	.string "the WAVE LAGOON.$"
