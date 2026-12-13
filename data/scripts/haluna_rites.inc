@ Haluna: common scripts of the island trials' tasks. The rules are in src/haluna_rites.c, the
@ places in tools/haluna_map/rites.py. The field is locked already when a site jumps in here.
	.set RES_NOTHING, 0
	.set RES_BURNING, 1
	.set RES_WRONG, 2
	.set RES_SOLVED, 3
	.set RES_WIND, 4
	.set RES_START, 5
	.set RES_STRONG, 6
	.set RES_MEDIUM, 7
	.set RES_WEAK, 8
	.set RES_FOUND, 9
	.set RES_MOVED, 10
	.set RES_OLD, 11
	.set RES_OPEN, 12
	.set RES_PAIR, 13
	.set RES_MISS, 14
	.set RES_SHUFFLE, 15

HalunaRites_EventScript_Waiting::
	msgbox HalunaRites_Text_Waiting, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_AskReset::
	msgbox HalunaRites_Text_AskReset, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HalunaRites_EventScript_End
	special HalunaRite_Reset
	playse SE_M_DETECT
	waitse
	msgbox HalunaRites_Text_Reset, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_End::
	releaseall
	end

HalunaRites_EventScript_Done::
	callnative HalunaRite_RunDone
	end

@ ---- torches ----
HalunaRites_EventScript_Torch::
	specialvar VAR_RESULT, HalunaRite_Torch
	goto_if_eq VAR_RESULT, RES_SOLVED, HalunaRites_EventScript_Done
	goto_if_eq VAR_RESULT, RES_BURNING, HalunaRites_EventScript_Burning
	goto_if_eq VAR_RESULT, RES_OLD, HalunaRites_EventScript_ColdTorch
	goto_if_eq VAR_RESULT, RES_WRONG, HalunaRites_EventScript_Wrong
	goto_if_eq VAR_RESULT, RES_START, HalunaRites_EventScript_Start
	goto_if_eq VAR_RESULT, RES_WIND, HalunaRites_EventScript_Wind
	releaseall
	end

HalunaRites_EventScript_Burning::
	msgbox HalunaRites_Text_Burning, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_ColdTorch::
	msgbox HalunaRites_Text_ColdTorch, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Wrong::
	msgbox HalunaRites_Text_Wrong, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Start::
	msgbox HalunaRites_Text_Start, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_AshFell::
	lockall
	msgbox HalunaRites_Text_AshFell, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Wind::
	goto_if_eq VAR_0x8005, 0, HalunaRites_EventScript_Wind0
	goto_if_eq VAR_0x8005, 1, HalunaRites_EventScript_Wind1
	goto_if_eq VAR_0x8005, 2, HalunaRites_EventScript_Wind2
	goto HalunaRites_EventScript_Wind3
	end

HalunaRites_EventScript_Wind0::
	msgbox HalunaRites_Text_Wind0, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Wind1::
	msgbox HalunaRites_Text_Wind1, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Wind2::
	msgbox HalunaRites_Text_Wind2, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Wind3::
	msgbox HalunaRites_Text_Wind3, MSGBOX_DEFAULT
	releaseall
	end

@ ---- flowers ----
HalunaRites_EventScript_Scent::
	specialvar VAR_RESULT, HalunaRite_Scent
	goto_if_eq VAR_RESULT, RES_STRONG, HalunaRites_EventScript_Strong
	goto_if_eq VAR_RESULT, RES_MEDIUM, HalunaRites_EventScript_Medium
	goto_if_eq VAR_RESULT, RES_WEAK, HalunaRites_EventScript_Weak
	goto_if_eq VAR_RESULT, RES_FOUND, HalunaRites_EventScript_Found
	goto_if_eq VAR_RESULT, RES_MOVED, HalunaRites_EventScript_Moved
	goto_if_eq VAR_RESULT, RES_SOLVED, HalunaRites_EventScript_LastDrop
	goto HalunaRites_EventScript_FlowerOld
	end

HalunaRites_EventScript_ScentLook::
	msgbox HalunaRites_Text_FlowerLook, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Strong::
	msgbox HalunaRites_Text_Strong, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Medium::
	msgbox HalunaRites_Text_Medium, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Weak::
	msgbox HalunaRites_Text_Weak, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Moved::
	msgbox HalunaRites_Text_Moved, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_FlowerOld::
	msgbox HalunaRites_Text_FlowerOld, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Found::
	playse SE_M_MORNING_SUN
	msgbox HalunaRites_Text_Found, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_LastDrop::
	msgbox HalunaRites_Text_LastDrop, MSGBOX_DEFAULT
	goto HalunaRites_EventScript_Done
	end

@ ---- boulders ----
HalunaRites_EventScript_Boulder::
	lockall
	specialvar VAR_RESULT, HalunaRite_IsSolved
	goto_if_eq VAR_RESULT, TRUE, HalunaRites_EventScript_BoulderLook
	msgbox HalunaRites_Text_Boulder, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_BoulderLook::
	msgbox HalunaRites_Text_BoulderLook, MSGBOX_DEFAULT
	releaseall
	end

@ ---- stars ----
HalunaRites_EventScript_NextStars::
	lockall
	playse SE_M_MORNING_SUN
	msgbox HalunaRites_Text_NextStars, MSGBOX_DEFAULT
	callnative HalunaRite_NextStars
	releaseall
	end

@ ---- pearls ----
HalunaRites_EventScript_PearlLook::
	msgbox HalunaRites_Text_PearlLook, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Pearl::
	specialvar VAR_RESULT, HalunaRite_Pearl
	copyvar VAR_0x8006, VAR_RESULT
	bufferspeciesname STR_VAR_3, VAR_0x8005
	showmonpic VAR_0x8005, 10, 3
	playmoncry VAR_0x8005, CRY_MODE_NORMAL
	msgbox HalunaRites_Text_Pearl, MSGBOX_DEFAULT
	waitmoncry
	hidemonpic
	copyvar VAR_RESULT, VAR_0x8006
	goto_if_eq VAR_RESULT, RES_SOLVED, HalunaRites_EventScript_Done
	goto_if_eq VAR_RESULT, RES_OPEN, HalunaRites_EventScript_PearlOpen
	goto_if_eq VAR_RESULT, RES_PAIR, HalunaRites_EventScript_Pair
	goto_if_eq VAR_RESULT, RES_MISS, HalunaRites_EventScript_Miss
	goto_if_eq VAR_RESULT, RES_SHUFFLE, HalunaRites_EventScript_Shuffle
	releaseall
	end

HalunaRites_EventScript_PearlOpen::
	msgbox HalunaRites_Text_PearlOpen, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Pair::
	playse SE_M_MORNING_SUN
	msgbox HalunaRites_Text_Pair, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Miss::
	msgbox HalunaRites_Text_Miss, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_EventScript_Shuffle::
	msgbox HalunaRites_Text_Shuffle, MSGBOX_DEFAULT
	releaseall
	end

HalunaRites_Text_Waiting:
	.string "The fire of the trial is burning.\p"
	.string "The TOTEM POKéMON is waiting on the\n"
	.string "mosaic!$"

HalunaRites_Text_AskReset:
	.string "Start the task from the beginning?$"

HalunaRites_Text_Reset:
	.string "Everything is as it was at the start.$"

HalunaRites_Text_Burning:
	.string "The tiki torch burns brightly.$"

HalunaRites_Text_Wrong:
	.string "That was the wrong torch! A wave of\n"
	.string "spray puts out all the flames.$"

HalunaRites_Text_Start:
	.string "The torch is burning, but the ash\n"
	.string "keeps falling. Hurry!$"

HalunaRites_Text_AshFell:
	.string "The ash smothers the last flame.\n"
	.string "Too slow!$"

HalunaRites_Text_Wind0:
	.string "The wind turns. Now it blows to the\n"
	.string "east.$"

HalunaRites_Text_Wind1:
	.string "The wind turns. Now it blows to the\n"
	.string "south.$"

HalunaRites_Text_Wind2:
	.string "The wind turns. Now it blows to the\n"
	.string "west.$"

HalunaRites_Text_Wind3:
	.string "The wind turns. Now it blows to the\n"
	.string "north.$"

HalunaRites_Text_ColdTorch:
	.string "It will light up by itself when the\n"
	.string "task of this place is done.$"

HalunaRites_Text_FlowerLook:
	.string "A pretty island flower.$"

HalunaRites_Text_Strong:
	.string "Mmh! The scent is very strong here.\n"
	.string "The nectar must be close!$"

HalunaRites_Text_Medium:
	.string "There is a sweet scent in the air.$"

HalunaRites_Text_Weak:
	.string "You can hardly smell anything here.$"

HalunaRites_Text_Moved:
	.string "A gust of wind! The scent is gone.\n"
	.string "The nectar is somewhere else now.$"

HalunaRites_Text_Found:
	.string "A drop of SUN NECTAR!\n"
	.string "Drops still missing: {STR_VAR_1}$"

HalunaRites_Text_FlowerOld:
	.string "You already took the nectar of this\n"
	.string "flower.$"

HalunaRites_Text_LastDrop:
	.string "The last drop of SUN NECTAR!\n"
	.string "Its scent drifts to the altar.$"

HalunaRites_Text_Boulder:
	.string "A heavy boulder. With some effort you\n"
	.string "can push it.$"

HalunaRites_Text_BoulderLook:
	.string "A heavy boulder. It belongs to the\n"
	.string "trial.$"

HalunaRites_Text_NextStars:
	.string "The constellation shines! But look,\n"
	.string "a new one appears!$"

HalunaRites_Text_PearlLook:
	.string "A big pearl is set into the stone. It\n"
	.string "shimmers.$"

HalunaRites_Text_Pearl:
	.string "The pearl shows {STR_VAR_3}!$"

HalunaRites_Text_PearlOpen:
	.string "Where is the other one?$"

HalunaRites_Text_Pair:
	.string "A pair! Both pearls are glowing now.$"

HalunaRites_Text_Miss:
	.string "That is no pair. The pearls turn dark.\n"
	.string "Mistakes left: {STR_VAR_2}$"

HalunaRites_Text_Shuffle:
	.string "That is no pair. The pearls cloud\n"
	.string "over, and all change places!$"
