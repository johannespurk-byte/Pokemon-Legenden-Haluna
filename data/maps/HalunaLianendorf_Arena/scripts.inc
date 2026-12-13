HalunaLianendorf_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HalunaLianendorf_Arena_OnLoad
	.byte 0

HalunaLianendorf_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Arena_EventScript_LightRight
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
	goto_if_unset FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_WATTSON_1, HalunaLianendorf_Arena_Text_LeaderIntro, HalunaLianendorf_Arena_Text_LeaderDefeat, HalunaLianendorf_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_MAUVILLE_GYM, HalunaLianendorf_Arena_EventScript_LeaderDefeated
	goto_if_unset FLAG_RECEIVED_TM_SHOCK_WAVE, HalunaLianendorf_Arena_EventScript_GiveTM
	call HalunaArenaGift_EventScript_5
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
	call HalunaArenaGift_EventScript_5
	release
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
	.string "47 will obey you.\p"
	.string "Take this with you, too!$"

HalunaLianendorf_Arena_Text_ExplainTM:
	.string "That's GIGA DRAIN. Your Pokémon drains\n"
	.string "the foe's strength and heals itself!\p"
	.string "The next trial is on Sickle Isle, in Dune\n"
	.string "Post.$"

HalunaLianendorf_Arena_Text_LeaderPostBattle:
	.string "Hardly any plants grow in the desert.\n"
	.string "Take plenty of water!$"

HalunaLianendorf_Arena_Text_GiftZ:
	.string "Take the GRASSIUM Z too. Grass-type\n"
	.string "moves will bloom into Z-MOVES!$"

@ ---- the island trial itself is at BLOSSOM GLADE (HalunaLianendorf_Ritual) ----
HalunaLianendorf_Arena_EventScript_LeaderWait::
	msgbox HalunaLianendorf_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaLianendorf_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MAUVILLE_GYM, HalunaLianendorf_Arena_EventScript_GuideAfter
	msgbox HalunaLianendorf_Arena_Text_Guide, MSGBOX_DEFAULT
	goto_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Arena_EventScript_GuideKing
	msgbox HalunaLianendorf_Arena_Text_GuideTrial, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_GuideKing::
	msgbox HalunaLianendorf_Arena_Text_GuideKing, MSGBOX_DEFAULT
	msgbox HalunaLianendorf_Arena_Text_GuideHint, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_GuideAfter::
	msgbox HalunaLianendorf_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_TorchLeft::
HalunaLianendorf_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_5, HalunaLianendorf_Arena_EventScript_TorchBurning
	msgbox HalunaLianendorf_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaLianendorf_Arena_EventScript_TorchBurning::
	msgbox HalunaLianendorf_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaLianendorf_Arena_Text_LeaderWait:
	.string "I'm FLORA, the Island Queen\n"
	.string "of Vineville.\p"
	.string "First, pass Captain MAILE's\n"
	.string "ISLAND TRIAL!\p"
	.string "It is held at the BLOSSOM GLADE,\n"
	.string "in the jungle of ROUTE 5.$"

HalunaLianendorf_Arena_Text_Guide:
	.string "Welcome to the arena of\n"
	.string "Vineville!\p"
	.string "The VINES pull you along, and ROOT\n"
	.string "STEPS can only be jumped one way!$"

HalunaLianendorf_Arena_Text_GuideTrial:
	.string "But Island Queen FLORA\n"
	.string "only battles those who have passed\l"
	.string "the ISLAND TRIAL.\p"
	.string "Captain MAILE is waiting for you at the\n"
	.string "BLOSSOM GLADE.\p"
	.string "You'll find it\n"
	.string "in the jungle of ROUTE 5.$"

HalunaLianendorf_Arena_Text_GuideKing:
	.string "You passed the trial! I can tell by\n"
	.string "the burning torches.\p"
	.string "Island Queen FLORA battles with\n"
	.string "six Pokémon and sees through\l"
	.string "every trick!$"

HalunaLianendorf_Arena_Text_GuideHint:
	.string "Island Queen FLORA is the gardener of\n"
	.string "the Mistwood.\p"
	.string "Fire, Flying, Ice and Bug moves will make\n"
	.string "her plants wilt!$"

HalunaLianendorf_Arena_Text_GuideAfter:
	.string "You defeated FLORA! The jungle bows to\n"
	.string "you!$"

HalunaLianendorf_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It lights up by itself when someone\n"
	.string "passes the ISLAND TRIAL.$"

HalunaLianendorf_Arena_Text_TorchBurning:
	.string "The tiki torch burns with the fire of\n"
	.string "the BLOSSOM GLADE.$"
