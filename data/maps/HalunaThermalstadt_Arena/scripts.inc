HalunaThermalstadt_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HalunaThermalstadt_Arena_OnLoad
	.byte 0

HalunaThermalstadt_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Arena_EventScript_LightRight
	end

HalunaThermalstadt_Arena_EventScript_LightLeft::
	setmetatile 1, 2, 574, TRUE
	setmetatile 1, 3, 575, TRUE
	return

HalunaThermalstadt_Arena_EventScript_LightRight::
	setmetatile 11, 2, 576, TRUE
	setmetatile 11, 3, 577, TRUE
	return

HalunaThermalstadt_Arena_EventScript_Leader::
	goto_if_unset FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_Text_LeaderIntro, HalunaThermalstadt_Arena_Text_LeaderDefeat, HalunaThermalstadt_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_LAVARIDGE_GYM, HalunaThermalstadt_Arena_EventScript_LeaderDefeated
	goto_if_unset FLAG_RECEIVED_TM_OVERHEAT, HalunaThermalstadt_Arena_EventScript_GiveTM
	call HalunaArenaGift_EventScript_3
	msgbox HalunaThermalstadt_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_LeaderDefeated::
	message HalunaThermalstadt_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaThermalstadt_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_LAVARIDGE_GYM
	setflag FLAG_BADGE03_GET
	setvar VAR_0x8008, 4
	call Common_EventScript_SetGymTrainers
	goto HalunaThermalstadt_Arena_EventScript_GiveTM
	end

HalunaThermalstadt_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_FLAMETHROWER
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_OVERHEAT
	msgbox HalunaThermalstadt_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaThermalstadt_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_FIRIUM_Z
	goto_if_set FLAG_RECEIVED_HM_FLY, HalunaThermalstadt_Arena_EventScript_End
	msgbox HalunaThermalstadt_Arena_Text_ExplainHM, MSGBOX_DEFAULT
	setflag FLAG_RECEIVED_HM_FLY
	setvar VAR_0x8004, HALUNA_RIDE_SALAMENCE
	call Common_EventScript_HalunaRegisterRide
HalunaThermalstadt_Arena_EventScript_End::
	call HalunaArenaGift_EventScript_3
	release
	end

HalunaThermalstadt_Arena_Text_LeaderIntro:
	.string "I'm HELIOS! The fire of Ember Crater\n"
	.string "burns within me.\p"
	.string "My Pokémon were forged in lava. Can you\n"
	.string "feel the heat?$"

HalunaThermalstadt_Arena_Text_LeaderDefeat:
	.string "My flame has gone out… For now!$"

HalunaThermalstadt_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the EMBER SEAL from\n"
	.string "HELIOS.$"

HalunaThermalstadt_Arena_Text_BadgeInfo:
	.string "With the EMBER SEAL, Pokémon up to\n"
	.string "level 35 will obey you.\p"
	.string "And now you can use FLY outside of\n"
	.string "battle!\p"
	.string "Take this with you, too!$"

HalunaThermalstadt_Arena_Text_ExplainTM:
	.string "That's FLAMETHROWER. A real wall of\n"
	.string "fire that burns the foe!\p"
	.string "Mistwood Isle lies to the south. The\n"
	.string "next trial awaits there!$"

HalunaThermalstadt_Arena_Text_ExplainHM:
	.string "My SALAMENCE will fly you, too. It\n"
	.string "takes you to any town you've already\l"
	.string "visited!$"

HalunaThermalstadt_Arena_Text_LeaderPostBattle:
	.string "Relax in the hot springs before you\n"
	.string "move on!$"

HalunaThermalstadt_Arena_Text_GiftZ:
	.string "Here, the FIRIUM Z! Let the flames\n"
	.string "of a Fire-type move blaze as a Z-MOVE!$"

@ ---- the island trial itself is at LAVA ALTAR (HalunaThermalstadt_Ritual) ----
HalunaThermalstadt_Arena_EventScript_LeaderWait::
	msgbox HalunaThermalstadt_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaThermalstadt_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_LAVARIDGE_GYM, HalunaThermalstadt_Arena_EventScript_GuideAfter
	msgbox HalunaThermalstadt_Arena_Text_Guide, MSGBOX_DEFAULT
	goto_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Arena_EventScript_GuideKing
	msgbox HalunaThermalstadt_Arena_Text_GuideTrial, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_GuideKing::
	msgbox HalunaThermalstadt_Arena_Text_GuideKing, MSGBOX_DEFAULT
	msgbox HalunaThermalstadt_Arena_Text_GuideHint, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_GuideAfter::
	msgbox HalunaThermalstadt_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_TorchLeft::
HalunaThermalstadt_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Arena_EventScript_TorchBurning
	msgbox HalunaThermalstadt_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaThermalstadt_Arena_EventScript_TorchBurning::
	msgbox HalunaThermalstadt_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaThermalstadt_Arena_Text_LeaderWait:
	.string "I'm HELIOS, the Island King\n"
	.string "of Thermal City.\p"
	.string "First, pass Captain KIANA's\n"
	.string "ISLAND TRIAL!\p"
	.string "It is held at the LAVA ALTAR,\n"
	.string "in the east of EMBER CRATER.$"

HalunaThermalstadt_Arena_Text_Guide:
	.string "Welcome to the arena of\n"
	.string "Thermal City!\p"
	.string "The LAVA CHUTES carry you fast.\n"
	.string "Only two of them lead upward!$"

HalunaThermalstadt_Arena_Text_GuideTrial:
	.string "But Island King HELIOS\n"
	.string "only battles those who have passed\l"
	.string "the ISLAND TRIAL.\p"
	.string "Captain KIANA is waiting for you at the\n"
	.string "LAVA ALTAR.\p"
	.string "You'll find it\n"
	.string "in the east of EMBER CRATER.$"

HalunaThermalstadt_Arena_Text_GuideKing:
	.string "You passed the trial! I can tell by\n"
	.string "the burning torches.\p"
	.string "Island King HELIOS battles with\n"
	.string "six Pokémon and sees through\l"
	.string "every trick!$"

HalunaThermalstadt_Arena_Text_GuideHint:
	.string "Island King HELIOS is hotter than any\n"
	.string "spring in the city.\p"
	.string "Water, Ground and Rock moves will cool\n"
	.string "him down!$"

HalunaThermalstadt_Arena_Text_GuideAfter:
	.string "Incredible! You put out HELIOS!$"

HalunaThermalstadt_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It lights up by itself when someone\n"
	.string "passes the ISLAND TRIAL.$"

HalunaThermalstadt_Arena_Text_TorchBurning:
	.string "The tiki torch burns with the fire of\n"
	.string "the LAVA ALTAR.$"
