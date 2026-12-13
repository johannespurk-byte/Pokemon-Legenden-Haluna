HalunaFallhoehe_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HalunaFallhoehe_Arena_OnLoad
	.byte 0

HalunaFallhoehe_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Arena_EventScript_LightRight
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
	goto_if_unset FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_WINONA_1, HalunaFallhoehe_Arena_Text_LeaderIntro, HalunaFallhoehe_Arena_Text_LeaderDefeat, HalunaFallhoehe_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_FORTREE_GYM, HalunaFallhoehe_Arena_EventScript_LeaderDefeated
	goto_if_unset FLAG_RECEIVED_TM_AERIAL_ACE, HalunaFallhoehe_Arena_EventScript_GiveTM
	call HalunaArenaGift_EventScript_4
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
	call HalunaArenaGift_EventScript_4
	release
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
	.string "41 will obey you.\p"
	.string "Take this with you, too!$"

HalunaFallhoehe_Arena_Text_ExplainTM:
	.string "That's AERIAL ACE. This move never\n"
	.string "misses, fast as the wind!\p"
	.string "In the west, in Vineville, the next trial\n"
	.string "awaits!$"

HalunaFallhoehe_Arena_Text_LeaderPostBattle:
	.string "When the mist clears, you can see Sky\n"
	.string "Isle. That's your goal!$"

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

@ ---- the island trial itself is at WIND TERRACES (HalunaFallhoehe_Ritual) ----
HalunaFallhoehe_Arena_EventScript_LeaderWait::
	msgbox HalunaFallhoehe_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaFallhoehe_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_FORTREE_GYM, HalunaFallhoehe_Arena_EventScript_GuideAfter
	msgbox HalunaFallhoehe_Arena_Text_Guide, MSGBOX_DEFAULT
	goto_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Arena_EventScript_GuideKing
	msgbox HalunaFallhoehe_Arena_Text_GuideTrial, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_GuideKing::
	msgbox HalunaFallhoehe_Arena_Text_GuideKing, MSGBOX_DEFAULT
	msgbox HalunaFallhoehe_Arena_Text_GuideHint, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_GuideAfter::
	msgbox HalunaFallhoehe_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_TorchLeft::
HalunaFallhoehe_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_4, HalunaFallhoehe_Arena_EventScript_TorchBurning
	msgbox HalunaFallhoehe_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaFallhoehe_Arena_EventScript_TorchBurning::
	msgbox HalunaFallhoehe_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaFallhoehe_Arena_Text_LeaderWait:
	.string "I'm FALKO, the Island King\n"
	.string "of Falltop.\p"
	.string "First, pass Captain AURO's\n"
	.string "ISLAND TRIAL!\p"
	.string "It is held at the WIND TERRACES,\n"
	.string "south of FALLTOP.$"

HalunaFallhoehe_Arena_Text_Guide:
	.string "Welcome to the arena of\n"
	.string "Falltop!\p"
	.string "The GUSTS blow you on until you hit\n"
	.string "a wall. Find the one that lifts you!$"

HalunaFallhoehe_Arena_Text_GuideTrial:
	.string "But Island King FALKO\n"
	.string "only battles those who have passed\l"
	.string "the ISLAND TRIAL.\p"
	.string "Captain AURO is waiting for you at the\n"
	.string "WIND TERRACES.\p"
	.string "You'll find it\n"
	.string "south of FALLTOP.$"

HalunaFallhoehe_Arena_Text_GuideKing:
	.string "You passed the trial! I can tell by\n"
	.string "the burning torches.\p"
	.string "Island King FALKO battles with\n"
	.string "six Pokémon and sees through\l"
	.string "every trick!$"

HalunaFallhoehe_Arena_Text_GuideHint:
	.string "Island King FALKO trains his Flying\n"
	.string "Pokémon at the waterfall.\p"
	.string "Electric, Ice and Rock moves will bring\n"
	.string "them down from the sky!$"

HalunaFallhoehe_Arena_Text_GuideAfter:
	.string "You defeated FALKO! Now you're flying\n"
	.string "high!$"

HalunaFallhoehe_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It lights up by itself when someone\n"
	.string "passes the ISLAND TRIAL.$"

HalunaFallhoehe_Arena_Text_TorchBurning:
	.string "The tiki torch burns with the fire of\n"
	.string "the WIND TERRACES.$"
