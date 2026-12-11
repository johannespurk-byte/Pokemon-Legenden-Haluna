HalunaThermalstadt_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaThermalstadt_Arena_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaThermalstadt_Arena_OnLoad
	.byte 0

HalunaThermalstadt_Arena_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaThermalstadt_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Arena_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaThermalstadt_Arena_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaThermalstadt_Arena_EventScript_LightRight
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
	goto_if_not_defeated TRAINER_COLE, HalunaThermalstadt_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_GERALD, HalunaThermalstadt_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_AXLE, HalunaThermalstadt_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_Text_LeaderIntro, HalunaThermalstadt_Arena_Text_LeaderDefeat, HalunaThermalstadt_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_LAVARIDGE_GYM, HalunaThermalstadt_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_OVERHEAT, HalunaThermalstadt_Arena_EventScript_GiveTM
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
	release
	end

HalunaThermalstadt_Arena_EventScript_Finn::
	trainerbattle_single TRAINER_COLE, HalunaThermalstadt_Arena_Text_FinnIntro, HalunaThermalstadt_Arena_Text_FinnDefeat
	msgbox HalunaThermalstadt_Arena_Text_FinnPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Arena_EventScript_Lena::
	trainerbattle_single TRAINER_GERALD, HalunaThermalstadt_Arena_Text_LenaIntro, HalunaThermalstadt_Arena_Text_LenaDefeat
	msgbox HalunaThermalstadt_Arena_Text_LenaPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Arena_EventScript_Karl::
	trainerbattle_single TRAINER_AXLE, HalunaThermalstadt_Arena_Text_KarlIntro, HalunaThermalstadt_Arena_Text_KarlDefeat
	msgbox HalunaThermalstadt_Arena_Text_KarlPost, MSGBOX_AUTOCLOSE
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
	.string "level 32 will obey you.\p"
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

HalunaThermalstadt_Arena_Text_FinnIntro:
	.string "I juggle fire! And soon you, too!$"

HalunaThermalstadt_Arena_Text_FinnDefeat:
	.string "Ouch, burned!$"

HalunaThermalstadt_Arena_Text_FinnPost:
	.string "HELIOS is way hotter than me!$"

HalunaThermalstadt_Arena_Text_LenaIntro:
	.string "After a soak in the spring, I'm all\n"
	.string "warmed up!$"

HalunaThermalstadt_Arena_Text_LenaDefeat:
	.string "Now I need another bath!$"

HalunaThermalstadt_Arena_Text_LenaPost:
	.string "Fennekin is so cute, right? And it\n"
	.string "doesn't bite. Usually.$"

HalunaThermalstadt_Arena_Text_KarlIntro:
	.string "I've got coal in my backpack. For my\n"
	.string "Pokémon!$"

HalunaThermalstadt_Arena_Text_KarlDefeat:
	.string "Ashes to ashes…$"

HalunaThermalstadt_Arena_Text_KarlPost:
	.string "Torkoal smokes more than any chimney\n"
	.string "around here.$"

HalunaThermalstadt_Arena_EventScript_LeaderWait::
	msgbox HalunaThermalstadt_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaThermalstadt_Arena_EventScript_LeaderBeaten::
	msgbox HalunaThermalstadt_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	msgbox HalunaThermalstadt_Arena_Text_LeaderTorches, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain KIANA ----
HalunaThermalstadt_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_LAVARIDGE_GYM, HalunaThermalstadt_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_COLE, HalunaThermalstadt_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_GERALD, HalunaThermalstadt_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_AXLE, HalunaThermalstadt_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_EventScript_CaptainKing
	msgbox HalunaThermalstadt_Arena_Text_CaptainTorches, MSGBOX_DEFAULT
	msgbox HalunaThermalstadt_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_CaptainStart::
	msgbox HalunaThermalstadt_Arena_Text_Captain, MSGBOX_DEFAULT
	msgbox HalunaThermalstadt_Arena_Text_CaptainObstacle, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_CaptainKing::
	msgbox HalunaThermalstadt_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_CaptainAfter::
	msgbox HalunaThermalstadt_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaThermalstadt_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_COLE, HalunaThermalstadt_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_GERALD, HalunaThermalstadt_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_AXLE, HalunaThermalstadt_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_EventScript_TotemWaitKing
	msgbox HalunaThermalstadt_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_SALAZZLE, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 0, 0, 0, 1
	setwildbattle SPECIES_SALAZZLE, 27
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaThermalstadt_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_3
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaThermalstadt_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaThermalstadt_Arena_EventScript_LeaderDefeated
	end

HalunaThermalstadt_Arena_EventScript_TotemWait::
	msgbox HalunaThermalstadt_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_TotemWaitKing::
	msgbox HalunaThermalstadt_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_TotemStay::
	release
	end

HalunaThermalstadt_Arena_Text_Captain:
	.string "Welcome! I'm Captain KIANA.\p"
	.string "This is where the ISLAND TRIAL of\n"
	.string "Thermal City begins!\p"
	.string "First, defeat the three Ember Guards in\n"
	.string "this hall.\p"
	.string "Then challenge Island King HELIOS.\p"
	.string "Finally, the TOTEM POKéMON awaits at\n"
	.string "the altar!\p"
	.string "Island King HELIOS is hotter than any\n"
	.string "spring in the city.\p"
	.string "Water, Ground and Rock moves will cool\n"
	.string "him down!$"

HalunaThermalstadt_Arena_Text_CaptainKing:
	.string "The three Ember Guards have been\n"
	.string "beaten!\p"
	.string "Now Island King HELIOS awaits. He\n"
	.string "battles with six Pokémon and sees\l"
	.string "through every trick!$"

HalunaThermalstadt_Arena_Text_CaptainAltar:
	.string "You defeated HELIOS!\p"
	.string "Now only the TOTEM POKéMON at the\n"
	.string "altar is left.\p"
	.string "Careful: an aura boosts its SP. DEF!\p"
	.string "You can't run away!$"

HalunaThermalstadt_Arena_Text_CaptainAfter:
	.string "Incredible! You put out HELIOS!$"

HalunaThermalstadt_Arena_Text_TotemWait:
	.string "A mighty aura hangs over the altar…\p"
	.string "First, defeat Captain KIANA's three\n"
	.string "Ember Guards!$"

HalunaThermalstadt_Arena_Text_TotemWaitKing:
	.string "A mighty aura hangs over the altar…\p"
	.string "The TOTEM POKéMON only appears once\n"
	.string "HELIOS is defeated!$"

HalunaThermalstadt_Arena_Text_TotemAppears:
	.string "Toxic steam rises up…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaThermalstadt_Arena_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL of\n"
	.string "Thermal City!$"

HalunaThermalstadt_Arena_Text_LeaderWait:
	.string "I'm HELIOS, the Island King of Thermal\n"
	.string "City.\p"
	.string "First, defeat Captain KIANA's three\n"
	.string "Ember Guards. Then we'll battle!$"

HalunaThermalstadt_Arena_Text_LeaderBeaten:
	.string "Strong! But your trial isn't over yet.\p"
	.string "The TOTEM POKéMON awaits at the altar.\p"
	.string "Defeat it, and my seal is yours!$"

HalunaThermalstadt_Arena_Text_GiftZ:
	.string "Here, the FIRIUM Z! Let the flames\n"
	.string "of a Fire-type move blaze as a Z-MOVE!$"

@ ---- the tiki torches at the dais: both lit -> the totem Pokemon appears ----
HalunaThermalstadt_Arena_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaThermalstadt_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaThermalstadt_Arena_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaThermalstadt_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaThermalstadt_Arena_EventScript_TorchCheck
	end

HalunaThermalstadt_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaThermalstadt_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_3, HalunaThermalstadt_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaThermalstadt_Arena_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaThermalstadt_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaThermalstadt_Arena_EventScript_TorchCheck
	end

HalunaThermalstadt_Arena_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaThermalstadt_Arena_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaThermalstadt_Arena_EventScript_TorchDone
	msgbox HalunaThermalstadt_Arena_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNATHERMALSTADT_ARENA_TOTEM
	playse SE_M_DETECT
	waitse
HalunaThermalstadt_Arena_EventScript_TorchDone::
	releaseall
	end

HalunaThermalstadt_Arena_EventScript_TorchBurning::
	msgbox HalunaThermalstadt_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaThermalstadt_Arena_EventScript_TorchCold::
	msgbox HalunaThermalstadt_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaThermalstadt_Arena_Text_CaptainObstacle:
	.string "This hall is a test of its own:\p"
	.string "The LAVA CHUTES carry you fast.\n"
	.string "Only two of them lead upward!$"

HalunaThermalstadt_Arena_Text_CaptainTorches:
	.string "Light both tiki torches beside the\n"
	.string "dais. Their fire wakes the TOTEM!$"

HalunaThermalstadt_Arena_Text_LeaderTorches:
	.string "Light the two tiki torches beside me.\n"
	.string "Their fire calls the TOTEM POKéMON!$"

HalunaThermalstadt_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It will only burn for someone who\n"
	.string "has defeated HELIOS.$"

HalunaThermalstadt_Arena_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaThermalstadt_Arena_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaThermalstadt_Arena_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs at the altar!$"
