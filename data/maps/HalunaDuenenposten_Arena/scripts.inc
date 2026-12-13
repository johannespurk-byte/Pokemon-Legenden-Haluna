HalunaDuenenposten_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HalunaDuenenposten_Arena_OnLoad
	.byte 0

HalunaDuenenposten_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Arena_EventScript_LightRight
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
	goto_if_unset FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_NORMAN_1, HalunaDuenenposten_Arena_Text_LeaderIntro, HalunaDuenenposten_Arena_Text_LeaderDefeat, HalunaDuenenposten_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_PETALBURG_GYM, HalunaDuenenposten_Arena_EventScript_LeaderDefeated
	goto_if_unset FLAG_RECEIVED_TM_FACADE, HalunaDuenenposten_Arena_EventScript_GiveTM
	call HalunaArenaGift_EventScript_6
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
	call HalunaArenaGift_EventScript_6
	release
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
	.string "53 will obey you.\p"
	.string "Take this with you, too!$"

HalunaDuenenposten_Arena_Text_ExplainTM:
	.string "That's ROCK TOMB. It hits the foe and\n"
	.string "slows it down!\p"
	.string "Through the desert to the north, in\n"
	.string "Starhaven, the next trial awaits!$"

HalunaDuenenposten_Arena_Text_LeaderPostBattle:
	.string "Many secrets still lie beneath the sand\n"
	.string "of Route 7.$"

HalunaDuenenposten_Arena_Text_GiftZ:
	.string "This ROCKIUM Z is hard as stone.\n"
	.string "It powers up a Rock-type move!$"

@ ---- the island trial itself is at STONE CIRCLE (HalunaDuenenposten_Ritual) ----
HalunaDuenenposten_Arena_EventScript_LeaderWait::
	msgbox HalunaDuenenposten_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaDuenenposten_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_PETALBURG_GYM, HalunaDuenenposten_Arena_EventScript_GuideAfter
	msgbox HalunaDuenenposten_Arena_Text_Guide, MSGBOX_DEFAULT
	goto_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Arena_EventScript_GuideKing
	msgbox HalunaDuenenposten_Arena_Text_GuideTrial, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_GuideKing::
	msgbox HalunaDuenenposten_Arena_Text_GuideKing, MSGBOX_DEFAULT
	msgbox HalunaDuenenposten_Arena_Text_GuideHint, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_GuideAfter::
	msgbox HalunaDuenenposten_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_TorchLeft::
HalunaDuenenposten_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_6, HalunaDuenenposten_Arena_EventScript_TorchBurning
	msgbox HalunaDuenenposten_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaDuenenposten_Arena_EventScript_TorchBurning::
	msgbox HalunaDuenenposten_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaDuenenposten_Arena_Text_LeaderWait:
	.string "I'm ROCCO, the Island King\n"
	.string "of Dune Post.\p"
	.string "First, pass Captain KOA's\n"
	.string "ISLAND TRIAL!\p"
	.string "It is held at the STONE CIRCLE,\n"
	.string "south of ROUTE 7.$"

HalunaDuenenposten_Arena_Text_Guide:
	.string "Welcome to the arena of\n"
	.string "Dune Post!\p"
	.string "On the SCREE SLOPE you slide until a\n"
	.string "rock stops you. Plan every step!$"

HalunaDuenenposten_Arena_Text_GuideTrial:
	.string "But Island King ROCCO\n"
	.string "only battles those who have passed\l"
	.string "the ISLAND TRIAL.\p"
	.string "Captain KOA is waiting for you at the\n"
	.string "STONE CIRCLE.\p"
	.string "You'll find it\n"
	.string "south of ROUTE 7.$"

HalunaDuenenposten_Arena_Text_GuideKing:
	.string "You passed the trial! I can tell by\n"
	.string "the burning torches.\p"
	.string "Island King ROCCO battles with\n"
	.string "six Pokémon and sees through\l"
	.string "every trick!$"

HalunaDuenenposten_Arena_Text_GuideHint:
	.string "Island King ROCCO is as hard as the\n"
	.string "rock of the desert.\p"
	.string "Water, Grass, Fighting, Ground and\n"
	.string "Steel moves will crack him!$"

HalunaDuenenposten_Arena_Text_GuideAfter:
	.string "You crumbled ROCCO! Incredible!$"

HalunaDuenenposten_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It lights up by itself when someone\n"
	.string "passes the ISLAND TRIAL.$"

HalunaDuenenposten_Arena_Text_TorchBurning:
	.string "The tiki torch burns with the fire of\n"
	.string "the STONE CIRCLE.$"
