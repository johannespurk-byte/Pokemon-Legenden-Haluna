HalunaSternhafen_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HalunaSternhafen_Arena_OnLoad
	.byte 0

HalunaSternhafen_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Arena_EventScript_LightRight
	end

HalunaSternhafen_Arena_EventScript_LightLeft::
	setmetatile 1, 2, 574, TRUE
	setmetatile 1, 3, 575, TRUE
	return

HalunaSternhafen_Arena_EventScript_LightRight::
	setmetatile 11, 2, 576, TRUE
	setmetatile 11, 3, 577, TRUE
	return

HalunaSternhafen_Arena_EventScript_Leader::
	goto_if_unset FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_Text_LeaderIntro, HalunaSternhafen_Arena_Text_LeaderDefeat, HalunaSternhafen_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_MOSSDEEP_GYM, HalunaSternhafen_Arena_EventScript_LeaderDefeated
	goto_if_unset FLAG_RECEIVED_TM_CALM_MIND, HalunaSternhafen_Arena_EventScript_GiveTM
	call HalunaArenaGift_EventScript_7
	msgbox HalunaSternhafen_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_LeaderDefeated::
	message HalunaSternhafen_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaSternhafen_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_MOSSDEEP_GYM
	setflag FLAG_BADGE07_GET
	setvar VAR_0x8008, 7
	call Common_EventScript_SetGymTrainers
	goto HalunaSternhafen_Arena_EventScript_GiveTM
	end

HalunaSternhafen_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_PSYCHIC
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_CALM_MIND
	msgbox HalunaSternhafen_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaSternhafen_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_PSYCHIUM_Z
	msgbox HalunaSternhafen_Arena_Text_GiftTeraOrb, MSGBOX_DEFAULT
	giveitem ITEM_TERA_ORB
	setflag FLAG_HALUNA_TERA_ORB_CHARGED
	setflag FLAG_RECEIVED_HM_DIVE
	setvar VAR_0x8004, HALUNA_RIDE_RELICANTH
	call Common_EventScript_HalunaRegisterRide
	call HalunaArenaGift_EventScript_7
	release
	end

HalunaSternhafen_Arena_Text_LeaderIntro:
	.string "I'm SELENE. I knew you would come\n"
	.string "today.\p"
	.string "The stars above the harbor told me.\p"
	.string "But how this battle ends… that they\n"
	.string "won't show me!$"

HalunaSternhafen_Arena_Text_LeaderDefeat:
	.string "That wasn't written in the stars… You\n"
	.string "win.$"

HalunaSternhafen_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the STAR SEAL from\n"
	.string "SELENE.$"

HalunaSternhafen_Arena_Text_BadgeInfo:
	.string "With the STAR SEAL, Pokémon up to level\n"
	.string "59 will obey you.\p"
	.string "Take this with you, too!$"

HalunaSternhafen_Arena_Text_ExplainTM:
	.string "That's PSYCHIC. A powerful attack\n"
	.string "made of pure mind power!\p"
	.string "The last seal awaits in Pearlton, east\n"
	.string "of Sky Isle.$"

HalunaSternhafen_Arena_Text_LeaderPostBattle:
	.string "I see a Champion in your future. Maybe.$"

HalunaSternhafen_Arena_Text_GiftZ:
	.string "The stars wanted you to have this\n"
	.string "PSYCHIUM Z for Psychic-type moves.$"

HalunaSternhafen_Arena_Text_GiftTeraOrb:
	.string "And this TERA ORB fell from the sky\n"
	.string "over Star Harbor long ago.\p"
	.string "With it, one Pokémon per battle can\n"
	.string "Terastallize and take on its TERA TYPE.\p"
	.string "The orb recharges whenever your\n"
	.string "Pokémon are fully healed.\p"
	.string "TERA SHARDS from the islands can\n"
	.string "change a Pokémon's TERA TYPE.$"

@ ---- the island trial itself is at STAR HILL (HalunaSternhafen_Ritual) ----
HalunaSternhafen_Arena_EventScript_LeaderWait::
	msgbox HalunaSternhafen_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaSternhafen_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MOSSDEEP_GYM, HalunaSternhafen_Arena_EventScript_GuideAfter
	msgbox HalunaSternhafen_Arena_Text_Guide, MSGBOX_DEFAULT
	goto_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Arena_EventScript_GuideKing
	msgbox HalunaSternhafen_Arena_Text_GuideTrial, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_GuideKing::
	msgbox HalunaSternhafen_Arena_Text_GuideKing, MSGBOX_DEFAULT
	msgbox HalunaSternhafen_Arena_Text_GuideHint, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_GuideAfter::
	msgbox HalunaSternhafen_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_TorchLeft::
HalunaSternhafen_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_HALUNA_TRIAL_7, HalunaSternhafen_Arena_EventScript_TorchBurning
	msgbox HalunaSternhafen_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaSternhafen_Arena_EventScript_TorchBurning::
	msgbox HalunaSternhafen_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaSternhafen_Arena_Text_LeaderWait:
	.string "I'm SELENE, the Island Queen\n"
	.string "of Starhaven.\p"
	.string "First, pass Captain NOA's\n"
	.string "ISLAND TRIAL!\p"
	.string "It is held at the STAR HILL,\n"
	.string "west of STARHAVEN.$"

HalunaSternhafen_Arena_Text_Guide:
	.string "Welcome to the arena of\n"
	.string "Starhaven!\p"
	.string "PSYCHIC WHIRLS spin you on until a\n"
	.string "wall or a golden ring stops you!$"

HalunaSternhafen_Arena_Text_GuideTrial:
	.string "But Island Queen SELENE\n"
	.string "only battles those who have passed\l"
	.string "the ISLAND TRIAL.\p"
	.string "Captain NOA is waiting for you at the\n"
	.string "STAR HILL.\p"
	.string "You'll find it\n"
	.string "west of STARHAVEN.$"

HalunaSternhafen_Arena_Text_GuideKing:
	.string "You passed the trial! I can tell by\n"
	.string "the burning torches.\p"
	.string "Island Queen SELENE battles with\n"
	.string "six Pokémon and sees through\l"
	.string "every trick!$"

HalunaSternhafen_Arena_Text_GuideHint:
	.string "Island Queen SELENE reads the future\n"
	.string "in the stars.\p"
	.string "Bug, Ghost and Dark moves will catch\n"
	.string "her by surprise!$"

HalunaSternhafen_Arena_Text_GuideAfter:
	.string "You defeated SELENE! She probably\n"
	.string "didn't see that coming!$"

HalunaSternhafen_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It lights up by itself when someone\n"
	.string "passes the ISLAND TRIAL.$"

HalunaSternhafen_Arena_Text_TorchBurning:
	.string "The tiki torch burns with the fire of\n"
	.string "the STAR HILL.$"
