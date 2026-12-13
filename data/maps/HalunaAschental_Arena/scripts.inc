HalunaAschental_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HalunaAschental_Arena_OnLoad
	.byte 0

HalunaAschental_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Arena_EventScript_LightRight
	end

HalunaAschental_Arena_EventScript_LightLeft::
	setmetatile 1, 2, 574, TRUE
	setmetatile 1, 3, 575, TRUE
	return

HalunaAschental_Arena_EventScript_LightRight::
	setmetatile 11, 2, 576, TRUE
	setmetatile 11, 3, 577, TRUE
	return

HalunaAschental_Arena_EventScript_Leader::
	goto_if_unset FLAG_HALUNA_TRIAL_2, HalunaAschental_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_BRAWLY_1, HalunaAschental_Arena_Text_LeaderIntro, HalunaAschental_Arena_Text_LeaderDefeat, HalunaAschental_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_DEWFORD_GYM, HalunaAschental_Arena_EventScript_LeaderDefeated
	goto_if_unset FLAG_RECEIVED_TM_BULK_UP, HalunaAschental_Arena_EventScript_GiveTM
	call HalunaArenaGift_EventScript_2
	msgbox HalunaAschental_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_LeaderDefeated::
	message HalunaAschental_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaAschental_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_DEWFORD_GYM
	setflag FLAG_BADGE02_GET
	setvar VAR_0x8008, 2
	call Common_EventScript_SetGymTrainers
	goto HalunaAschental_Arena_EventScript_GiveTM
	end

HalunaAschental_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_DIG
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_BULK_UP
	msgbox HalunaAschental_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaAschental_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_GROUNDIUM_Z
	goto_if_set FLAG_RECEIVED_HM_ROCK_SMASH, HalunaAschental_Arena_EventScript_End
	msgbox HalunaAschental_Arena_Text_ExplainHM, MSGBOX_DEFAULT
	setflag FLAG_RECEIVED_HM_ROCK_SMASH
	setvar VAR_0x8004, HALUNA_RIDE_DONPHAN
	call Common_EventScript_HalunaRegisterRide
HalunaAschental_Arena_EventScript_End::
	call HalunaArenaGift_EventScript_2
	release
	end

HalunaAschental_Arena_Text_LeaderIntro:
	.string "I'm SANDRO, Island King of Ashvale.\p"
	.string "Under the ash lies solid ground. Just\n"
	.string "like my Pokémon!\p"
	.string "Show me how steadfast you are!$"

HalunaAschental_Arena_Text_LeaderDefeat:
	.string "The ground is shaking… but you're still\n"
	.string "standing. Well done!$"

HalunaAschental_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the ASH SEAL from\n"
	.string "SANDRO.$"

HalunaAschental_Arena_Text_BadgeInfo:
	.string "With the ASH SEAL, Pokémon up to level\n"
	.string "29 will obey you.\p"
	.string "Take this with you, too!$"

HalunaAschental_Arena_Text_ExplainTM:
	.string "That's DIG. Your Pokémon burrows\n"
	.string "underground and then strikes from\l"
	.string "below!\p"
	.string "The next trial awaits in Thermal City.\n"
	.string "Good luck!$"

HalunaAschental_Arena_Text_ExplainHM:
	.string "And take my partner DONPHAN along. It\n"
	.string "rolls through cracked rocks. Wild\l"
	.string "Pokémon often hide inside!$"

HalunaAschental_Arena_Text_LeaderPostBattle:
	.string "It burns even hotter in Thermal City.\n"
	.string "Stay steadfast!$"

HalunaAschental_Arena_Text_GiftZ:
	.string "Take this GROUNDIUM Z as well.\p"
	.string "It turns a Ground-type move into\n"
	.string "a mighty Z-MOVE!$"

@ ---- the island trial itself is at ASHEN GLADE (HalunaAschental_Ritual) ----
HalunaAschental_Arena_EventScript_LeaderWait::
	msgbox HalunaAschental_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaAschental_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_DEWFORD_GYM, HalunaAschental_Arena_EventScript_GuideAfter
	msgbox HalunaAschental_Arena_Text_Guide, MSGBOX_DEFAULT
	goto_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Arena_EventScript_GuideKing
	msgbox HalunaAschental_Arena_Text_GuideTrial, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_GuideKing::
	msgbox HalunaAschental_Arena_Text_GuideKing, MSGBOX_DEFAULT
	msgbox HalunaAschental_Arena_Text_GuideHint, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_GuideAfter::
	msgbox HalunaAschental_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_TorchLeft::
HalunaAschental_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Arena_EventScript_TorchBurning
	msgbox HalunaAschental_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaAschental_Arena_EventScript_TorchBurning::
	msgbox HalunaAschental_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaAschental_Arena_Text_LeaderWait:
	.string "I'm SANDRO, the Island King\n"
	.string "of Ashvale.\p"
	.string "First, pass Captain BALDUR's\n"
	.string "ISLAND TRIAL!\p"
	.string "It is held at the ASHEN GLADE,\n"
	.string "south of ROUTE 3.$"

HalunaAschental_Arena_Text_Guide:
	.string "Welcome to the arena of\n"
	.string "Ashvale!\p"
	.string "You can only jump down the ASH LEDGES.\n"
	.string "Look for the steps that lead up!$"

HalunaAschental_Arena_Text_GuideTrial:
	.string "But Island King SANDRO\n"
	.string "only battles those who have passed\l"
	.string "the ISLAND TRIAL.\p"
	.string "Captain BALDUR is waiting for you at the\n"
	.string "ASHEN GLADE.\p"
	.string "You'll find it south of ROUTE 3.$"

HalunaAschental_Arena_Text_GuideKing:
	.string "You passed the trial! I can tell by\n"
	.string "the burning torches.\p"
	.string "Island King SANDRO battles with\n"
	.string "six Pokémon and sees through\l"
	.string "every trick!$"

HalunaAschental_Arena_Text_GuideHint:
	.string "Island King SANDRO battles with\n"
	.string "Ground-type Pokémon.\p"
	.string "Water, Grass and Ice moves will help you\n"
	.string "the most here!$"

HalunaAschental_Arena_Text_GuideAfter:
	.string "You defeated SANDRO! Not even the ash\n"
	.string "could stop you!$"

HalunaAschental_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It lights up by itself when someone\n"
	.string "passes the ISLAND TRIAL.$"

HalunaAschental_Arena_Text_TorchBurning:
	.string "The tiki torch burns with the fire of\n"
	.string "the ASHEN GLADE.$"
