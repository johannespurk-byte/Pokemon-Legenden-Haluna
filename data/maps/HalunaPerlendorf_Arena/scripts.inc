HalunaPerlendorf_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HalunaPerlendorf_Arena_OnLoad
	.byte 0

HalunaPerlendorf_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Arena_EventScript_LightRight
	end

HalunaPerlendorf_Arena_EventScript_LightLeft::
	setmetatile 1, 2, 574, TRUE
	setmetatile 1, 3, 575, TRUE
	return

HalunaPerlendorf_Arena_EventScript_LightRight::
	setmetatile 11, 2, 576, TRUE
	setmetatile 11, 3, 577, TRUE
	return

HalunaPerlendorf_Arena_EventScript_Leader::
	goto_if_unset FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_JUAN_1, HalunaPerlendorf_Arena_Text_LeaderIntro, HalunaPerlendorf_Arena_Text_LeaderDefeat, HalunaPerlendorf_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_SOOTOPOLIS_GYM, HalunaPerlendorf_Arena_EventScript_LeaderDefeated
	goto_if_unset FLAG_RECEIVED_TM_WATER_PULSE, HalunaPerlendorf_Arena_EventScript_GiveTM
	call HalunaArenaGift_EventScript_8
	msgbox HalunaPerlendorf_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_LeaderDefeated::
	message HalunaPerlendorf_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaPerlendorf_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_SOOTOPOLIS_GYM
	setflag FLAG_BADGE08_GET
	setvar VAR_0x8008, 8
	call Common_EventScript_SetGymTrainers
	goto HalunaPerlendorf_Arena_EventScript_GiveTM
	end

HalunaPerlendorf_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_CALM_MIND
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_WATER_PULSE
	msgbox HalunaPerlendorf_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaPerlendorf_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_FAIRIUM_Z
	setflag FLAG_RECEIVED_HM_WATERFALL
	setvar VAR_0x8004, HALUNA_RIDE_GYARADOS
	call Common_EventScript_HalunaRegisterRide
	call HalunaArenaGift_EventScript_8
	release
	end

HalunaPerlendorf_Arena_Text_LeaderIntro:
	.string "Welcome, I'm PERLA.\p"
	.string "A pearl grows in its shell for many\n"
	.string "years, in total silence.\p"
	.string "That's how the strength of my Pokémon\n"
	.string "grew, too.\p"
	.string "Show me if you're ready for the Summit\n"
	.string "League!$"

HalunaPerlendorf_Arena_Text_LeaderDefeat:
	.string "How beautiful… You shine brighter than\n"
	.string "any pearl.$"

HalunaPerlendorf_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the PEARL SEAL from\n"
	.string "PERLA.$"

HalunaPerlendorf_Arena_Text_BadgeInfo:
	.string "With the PEARL SEAL, every Pokémon will\n"
	.string "obey you all the way to the League.\p"
	.string "Take this with you, too!$"

HalunaPerlendorf_Arena_Text_ExplainTM:
	.string "That's CALM MIND. It raises Special\n"
	.string "Attack and Special Defense.\p"
	.string "With all eight seals, you may challenge\n"
	.string "the Summit League on Sky Isle!$"

HalunaPerlendorf_Arena_Text_LeaderPostBattle:
	.string "The Summit League awaits. I believe in\n"
	.string "you!$"

HalunaPerlendorf_Arena_Text_GiftZ:
	.string "Last, the FAIRIUM Z. May it make your\n"
	.string "Fairy-type moves shine!$"

@ ---- the island trial itself is at PEARL GROTTO (HalunaPerlendorf_Ritual) ----
HalunaPerlendorf_Arena_EventScript_LeaderWait::
	msgbox HalunaPerlendorf_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaPerlendorf_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_SOOTOPOLIS_GYM, HalunaPerlendorf_Arena_EventScript_GuideAfter
	msgbox HalunaPerlendorf_Arena_Text_Guide, MSGBOX_DEFAULT
	goto_if_set FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Arena_EventScript_GuideKing
	msgbox HalunaPerlendorf_Arena_Text_GuideTrial, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_GuideKing::
	msgbox HalunaPerlendorf_Arena_Text_GuideKing, MSGBOX_DEFAULT
	msgbox HalunaPerlendorf_Arena_Text_GuideHint, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_GuideAfter::
	msgbox HalunaPerlendorf_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_TorchLeft::
HalunaPerlendorf_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_8, HalunaPerlendorf_Arena_EventScript_TorchBurning
	msgbox HalunaPerlendorf_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaPerlendorf_Arena_EventScript_TorchBurning::
	msgbox HalunaPerlendorf_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaPerlendorf_Arena_Text_LeaderWait:
	.string "I'm PERLA, the Island Queen\n"
	.string "of Pearlton.\p"
	.string "First, pass Captain LANI's\n"
	.string "ISLAND TRIAL!\p"
	.string "It is held at the PEARL GROTTO,\n"
	.string "in the west of MOON GROTTO.$"

HalunaPerlendorf_Arena_Text_Guide:
	.string "Welcome to the arena of\n"
	.string "Pearlton!\p"
	.string "Slide over the PEARL ICE to the golden\n"
	.string "ring. The FAIRY WHIRL does the rest!$"

HalunaPerlendorf_Arena_Text_GuideTrial:
	.string "But Island Queen PERLA\n"
	.string "only battles those who have passed\l"
	.string "the ISLAND TRIAL.\p"
	.string "Captain LANI is waiting for you at the\n"
	.string "PEARL GROTTO.\p"
	.string "You'll find it\n"
	.string "in the west of MOON GROTTO.$"

HalunaPerlendorf_Arena_Text_GuideKing:
	.string "You passed the trial! I can tell by\n"
	.string "the burning torches.\p"
	.string "Island Queen PERLA battles with\n"
	.string "six Pokémon and sees through\l"
	.string "every trick!$"

HalunaPerlendorf_Arena_Text_GuideHint:
	.string "PERLA is the strongest queen of the\n"
	.string "archipelago. Her Fairy Pokémon are\l"
	.string "tougher than they look.\p"
	.string "Poison and Steel moves will help you\n"
	.string "the most here!$"

HalunaPerlendorf_Arena_Text_GuideAfter:
	.string "All eight seals! Now only the Summit\n"
	.string "League awaits!$"

HalunaPerlendorf_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It lights up by itself when someone\n"
	.string "passes the ISLAND TRIAL.$"

HalunaPerlendorf_Arena_Text_TorchBurning:
	.string "The tiki torch burns with the fire of\n"
	.string "the PEARL GROTTO.$"
