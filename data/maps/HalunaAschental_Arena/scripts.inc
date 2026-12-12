HalunaAschental_Arena_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaAschental_Arena_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, HalunaAschental_Arena_OnLoad
	.byte 0

HalunaAschental_Arena_OnTransition:
	setflag FLAG_TEMP_13
	end

HalunaAschental_Arena_OnLoad:
	call_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Arena_EventScript_LightLeft
	call_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Arena_EventScript_LightRight
	call_if_set FLAG_TEMP_11, HalunaAschental_Arena_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, HalunaAschental_Arena_EventScript_LightRight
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
	goto_if_not_defeated TRAINER_TAKAO, HalunaAschental_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_JOCELYN, HalunaAschental_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_LAURA, HalunaAschental_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_BRAWLY_1, HalunaAschental_Arena_Text_LeaderIntro, HalunaAschental_Arena_Text_LeaderDefeat, HalunaAschental_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_DEWFORD_GYM, HalunaAschental_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_BULK_UP, HalunaAschental_Arena_EventScript_GiveTM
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
	release
	end

HalunaAschental_Arena_EventScript_Hugo::
	trainerbattle_single TRAINER_TAKAO, HalunaAschental_Arena_Text_HugoIntro, HalunaAschental_Arena_Text_HugoDefeat
	msgbox HalunaAschental_Arena_Text_HugoPost, MSGBOX_AUTOCLOSE
	end

HalunaAschental_Arena_EventScript_Ella::
	trainerbattle_single TRAINER_JOCELYN, HalunaAschental_Arena_Text_EllaIntro, HalunaAschental_Arena_Text_EllaDefeat
	msgbox HalunaAschental_Arena_Text_EllaPost, MSGBOX_AUTOCLOSE
	end

HalunaAschental_Arena_EventScript_Tim::
	trainerbattle_single TRAINER_LAURA, HalunaAschental_Arena_Text_TimIntro, HalunaAschental_Arena_Text_TimDefeat
	msgbox HalunaAschental_Arena_Text_TimPost, MSGBOX_AUTOCLOSE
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
	.string "26 will obey you.\p"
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

HalunaAschental_Arena_Text_HugoIntro:
	.string "I dig my way through every mountain!\n"
	.string "Through you, too!$"

HalunaAschental_Arena_Text_HugoDefeat:
	.string "Buried…$"

HalunaAschental_Arena_Text_HugoPost:
	.string "SANDRO taught me never to give up.$"

HalunaAschental_Arena_Text_EllaIntro:
	.string "Ash in your hair is totally normal here.\n"
	.string "Let's go!$"

HalunaAschental_Arena_Text_EllaDefeat:
	.string "Phew, now I need a shower!$"

HalunaAschental_Arena_Text_EllaPost:
	.string "The hot springs in Thermal City are\n"
	.string "great for washing off ash.$"

HalunaAschental_Arena_Text_TimIntro:
	.string "My Pokémon love the soft sand!$"

HalunaAschental_Arena_Text_TimDefeat:
	.string "Lost in the sand…$"

HalunaAschental_Arena_Text_TimPost:
	.string "Wurmi digs tunnels under the sand.\n"
	.string "Watch where you step!$"

HalunaAschental_Arena_EventScript_LeaderWait::
	msgbox HalunaAschental_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaAschental_Arena_EventScript_LeaderBeaten::
	msgbox HalunaAschental_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	msgbox HalunaAschental_Arena_Text_LeaderTorches, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain BALDUR ----
HalunaAschental_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_DEWFORD_GYM, HalunaAschental_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_TAKAO, HalunaAschental_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_JOCELYN, HalunaAschental_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_LAURA, HalunaAschental_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_BRAWLY_1, HalunaAschental_Arena_EventScript_CaptainKing
	msgbox HalunaAschental_Arena_Text_CaptainTorches, MSGBOX_DEFAULT
	msgbox HalunaAschental_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_CaptainStart::
	msgbox HalunaAschental_Arena_Text_Captain, MSGBOX_DEFAULT
	msgbox HalunaAschental_Arena_Text_CaptainObstacle, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_CaptainKing::
	msgbox HalunaAschental_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_CaptainAfter::
	msgbox HalunaAschental_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaAschental_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_TAKAO, HalunaAschental_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_JOCELYN, HalunaAschental_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_LAURA, HalunaAschental_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_BRAWLY_1, HalunaAschental_Arena_EventScript_TotemWaitKing
	msgbox HalunaAschental_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_PALOSSAND, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 1, 0, 0, 0
	setwildbattle SPECIES_PALOSSAND, 21
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaAschental_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_2
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaAschental_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaAschental_Arena_EventScript_LeaderDefeated
	end

HalunaAschental_Arena_EventScript_TotemWait::
	msgbox HalunaAschental_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_TotemWaitKing::
	msgbox HalunaAschental_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_TotemStay::
	release
	end

HalunaAschental_Arena_Text_Captain:
	.string "Welcome! I'm Captain BALDUR.\p"
	.string "This is where the ISLAND TRIAL of\n"
	.string "Ashvale begins!\p"
	.string "First, defeat the three Ash Walkers in\n"
	.string "this hall.\p"
	.string "Then challenge Island King SANDRO.\p"
	.string "Finally, the TOTEM POKéMON awaits at\n"
	.string "the altar!\p"
	.string "Island King SANDRO battles with\n"
	.string "Ground-type Pokémon.\p"
	.string "Water, Grass and Ice moves will help you\n"
	.string "the most here!$"

HalunaAschental_Arena_Text_CaptainKing:
	.string "The three Ash Walkers have been\n"
	.string "beaten!\p"
	.string "Now Island King SANDRO awaits. He\n"
	.string "battles with six Pokémon and sees\l"
	.string "through every trick!$"

HalunaAschental_Arena_Text_CaptainAltar:
	.string "You defeated SANDRO!\p"
	.string "Now only the TOTEM POKéMON at the\n"
	.string "altar is left.\p"
	.string "Careful: an aura boosts its DEF!\p"
	.string "You can't run away!$"

HalunaAschental_Arena_Text_CaptainAfter:
	.string "You defeated SANDRO! Not even the ash\n"
	.string "could stop you!$"

HalunaAschental_Arena_Text_TotemWait:
	.string "A mighty aura hangs over the altar…\p"
	.string "First, defeat Captain BALDUR's three\n"
	.string "Ash Walkers!$"

HalunaAschental_Arena_Text_TotemWaitKing:
	.string "A mighty aura hangs over the altar…\p"
	.string "The TOTEM POKéMON only appears once\n"
	.string "SANDRO is defeated!$"

HalunaAschental_Arena_Text_TotemAppears:
	.string "Ashen sand swirls up at the altar…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaAschental_Arena_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL of\n"
	.string "Ashvale!$"

HalunaAschental_Arena_Text_LeaderWait:
	.string "I'm SANDRO, the Island King of Ashvale.\p"
	.string "First, defeat Captain BALDUR's three\n"
	.string "Ash Walkers. Then we'll battle!$"

HalunaAschental_Arena_Text_LeaderBeaten:
	.string "Strong! But your trial isn't over yet.\p"
	.string "The TOTEM POKéMON awaits at the altar.\p"
	.string "Defeat it, and my seal is yours!$"

HalunaAschental_Arena_Text_GiftZ:
	.string "Take this GROUNDIUM Z as well.\p"
	.string "It turns a Ground-type move into\n"
	.string "a mighty Z-MOVE!$"

@ ---- the tiki torches at the dais: both lit -> the totem Pokemon appears ----
HalunaAschental_Arena_EventScript_TorchLeft::
	lockall
	goto_if_set FLAG_TEMP_11, HalunaAschental_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_BRAWLY_1, HalunaAschental_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_11
	playse SE_M_FLAME_WHEEL
	call HalunaAschental_Arena_EventScript_LightLeft
	special DrawWholeMapView
	waitse
	msgbox HalunaAschental_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaAschental_Arena_EventScript_TorchCheck
	end

HalunaAschental_Arena_EventScript_TorchRight::
	lockall
	goto_if_set FLAG_TEMP_12, HalunaAschental_Arena_EventScript_TorchBurning
	goto_if_set FLAG_HALUNA_TRIAL_2, HalunaAschental_Arena_EventScript_TorchBurning
	goto_if_not_defeated TRAINER_BRAWLY_1, HalunaAschental_Arena_EventScript_TorchCold
	setflag FLAG_TEMP_12
	playse SE_M_FLAME_WHEEL
	call HalunaAschental_Arena_EventScript_LightRight
	special DrawWholeMapView
	waitse
	msgbox HalunaAschental_Arena_Text_TorchLit, MSGBOX_DEFAULT
	goto HalunaAschental_Arena_EventScript_TorchCheck
	end

HalunaAschental_Arena_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, HalunaAschental_Arena_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, HalunaAschental_Arena_EventScript_TorchDone
	msgbox HalunaAschental_Arena_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject LOCALID_HALUNAASCHENTAL_ARENA_TOTEM
	playse SE_M_DETECT
	waitse
HalunaAschental_Arena_EventScript_TorchDone::
	releaseall
	end

HalunaAschental_Arena_EventScript_TorchBurning::
	msgbox HalunaAschental_Arena_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

HalunaAschental_Arena_EventScript_TorchCold::
	msgbox HalunaAschental_Arena_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

HalunaAschental_Arena_Text_CaptainObstacle:
	.string "This hall is a test of its own:\p"
	.string "You can only jump down the ASH LEDGES.\n"
	.string "Look for the steps that lead up!$"

HalunaAschental_Arena_Text_CaptainTorches:
	.string "Light both tiki torches beside the\n"
	.string "dais. Their fire wakes the TOTEM!$"

HalunaAschental_Arena_Text_LeaderTorches:
	.string "Light the two tiki torches beside me.\n"
	.string "Their fire calls the TOTEM POKéMON!$"

HalunaAschental_Arena_Text_TorchCold:
	.string "A cold tiki torch.\p"
	.string "It will only burn for someone who\n"
	.string "has defeated SANDRO.$"

HalunaAschental_Arena_Text_TorchLit:
	.string "{PLAYER} lit the tiki torch!$"

HalunaAschental_Arena_Text_TorchBurning:
	.string "The tiki torch burns brightly.$"

HalunaAschental_Arena_Text_TotemAwakens:
	.string "Both torches are burning…\p"
	.string "Something stirs at the altar!$"
