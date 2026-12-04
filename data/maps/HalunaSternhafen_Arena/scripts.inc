HalunaSternhafen_Arena_MapScripts::
	.byte 0

HalunaSternhafen_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_PRESTON, HalunaSternhafen_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_MAURA, HalunaSternhafen_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_SAMANTHA, HalunaSternhafen_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_Text_LeaderIntro, HalunaSternhafen_Arena_Text_LeaderDefeat, HalunaSternhafen_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_MOSSDEEP_GYM, HalunaSternhafen_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_CALM_MIND, HalunaSternhafen_Arena_EventScript_GiveTM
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
	release
	end

HalunaSternhafen_Arena_EventScript_Viktor::
	trainerbattle_single TRAINER_PRESTON, HalunaSternhafen_Arena_Text_ViktorIntro, HalunaSternhafen_Arena_Text_ViktorDefeat
	msgbox HalunaSternhafen_Arena_Text_ViktorPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Arena_EventScript_Luna::
	trainerbattle_single TRAINER_MAURA, HalunaSternhafen_Arena_Text_LunaIntro, HalunaSternhafen_Arena_Text_LunaDefeat
	msgbox HalunaSternhafen_Arena_Text_LunaPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Arena_EventScript_Iris::
	trainerbattle_single TRAINER_SAMANTHA, HalunaSternhafen_Arena_Text_IrisIntro, HalunaSternhafen_Arena_Text_IrisDefeat
	msgbox HalunaSternhafen_Arena_Text_IrisPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Arena_Text_LeaderIntro:
	.string "Ich bin SELENE. Ich wusste, dass\n"
	.string "du heute kommst.\p"
	.string "Die Sterne über dem Hafen haben\n"
	.string "es mir verraten.\p"
	.string "Aber wie dieser Kampf ausgeht…\n"
	.string "das zeigen sie mir nicht!$"

HalunaSternhafen_Arena_Text_LeaderDefeat:
	.string "Das stand nicht in den Sternen…\n"
	.string "Du hast gewonnen.$"

HalunaSternhafen_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das STERNENSIEGEL\n"
	.string "von SELENE.$"

HalunaSternhafen_Arena_Text_BadgeInfo:
	.string "Mit dem STERNENSIEGEL gehorchen\n"
	.string "dir Pokémon bis Level 55.\p"
	.string "Nimm das hier auch mit!$"

HalunaSternhafen_Arena_Text_ExplainTM:
	.string "Das ist PSYCHOKINESE. Eine starke\n"
	.string "Attacke aus reiner Gedankenkraft!\p"
	.string "Das letzte Siegel wartet in\n"
	.string "Perlendorf, östlich der\l"
	.string "Himmelsinsel.$"

HalunaSternhafen_Arena_Text_LeaderPostBattle:
	.string "Ich sehe einen Champion in deiner\n"
	.string "Zukunft. Vielleicht.$"

HalunaSternhafen_Arena_Text_ViktorIntro:
	.string "Ich habe deinen Zug schon\n"
	.string "vorhergesehen!$"

HalunaSternhafen_Arena_Text_ViktorDefeat:
	.string "Diesen Zug nicht…$"

HalunaSternhafen_Arena_Text_ViktorPost:
	.string "Psiaugon kann Gedanken lesen.\n"
	.string "Meins liest gerade deine!$"

HalunaSternhafen_Arena_Text_LunaIntro:
	.string "Die Sterne sagen, du verlierst!\n"
	.string "Glaube ich jedenfalls.$"

HalunaSternhafen_Arena_Text_LunaDefeat:
	.string "Die Sterne haben gelogen!$"

HalunaSternhafen_Arena_Text_LunaPost:
	.string "SELENE sieht wirklich alles.\n"
	.string "Fast alles.$"

HalunaSternhafen_Arena_Text_IrisIntro:
	.string "Hihihi… Ich spüre eine starke\n"
	.string "Aura um dich herum…$"

HalunaSternhafen_Arena_Text_IrisDefeat:
	.string "Die Aura war zu stark…$"

HalunaSternhafen_Arena_Text_IrisPost:
	.string "Nachts glitzern die Sterne im\n"
	.string "Hafenbecken. Hihihi…$"

HalunaSternhafen_Arena_EventScript_LeaderWait::
	msgbox HalunaSternhafen_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaSternhafen_Arena_EventScript_LeaderBeaten::
	msgbox HalunaSternhafen_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain NOA ----
HalunaSternhafen_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MOSSDEEP_GYM, HalunaSternhafen_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_PRESTON, HalunaSternhafen_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MAURA, HalunaSternhafen_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_SAMANTHA, HalunaSternhafen_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_EventScript_CaptainKing
	msgbox HalunaSternhafen_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_CaptainStart::
	msgbox HalunaSternhafen_Arena_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_CaptainKing::
	msgbox HalunaSternhafen_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_CaptainAfter::
	msgbox HalunaSternhafen_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaSternhafen_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_PRESTON, HalunaSternhafen_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_MAURA, HalunaSternhafen_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_SAMANTHA, HalunaSternhafen_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_EventScript_TotemWaitKing
	msgbox HalunaSternhafen_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_GARDEVOIR, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 0, 0, 1, 1
	setwildbattle SPECIES_GARDEVOIR, 51
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaSternhafen_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_7
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaSternhafen_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaSternhafen_Arena_EventScript_LeaderDefeated
	end

HalunaSternhafen_Arena_EventScript_TotemWait::
	msgbox HalunaSternhafen_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_TotemWaitKing::
	msgbox HalunaSternhafen_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_TotemStay::
	release
	end

HalunaSternhafen_Arena_Text_Captain:
	.string "Willkommen! Ich bin Captain\n"
	.string "NOA.\p"
	.string "Hier beginnt die INSELPRÜFUNG\n"
	.string "von Sternhafen!\p"
	.string "Besiege zuerst die drei\n"
	.string "Sterndeuter in dieser Halle.\p"
	.string "Dann fordere Inselkönigin\n"
	.string "SELENE heraus.\p"
	.string "Zum Schluss wartet am Altar das\n"
	.string "HERRSCHER-POKéMON!\p"
	.string "Inselkönigin SELENE liest die\n"
	.string "Zukunft in den Sternen.\p"
	.string "Käfer-, Geist- und Unlicht-\n"
	.string "Attacken überraschen sie!$"

HalunaSternhafen_Arena_Text_CaptainKing:
	.string "Die drei Sterndeuter\n"
	.string "sind geschlagen!\p"
	.string "Jetzt wartet Inselkönigin SELENE.\n"
	.string "Sie kämpft mit sechs Pokémon\l"
	.string "und durchschaut jeden Trick!$"

HalunaSternhafen_Arena_Text_CaptainAltar:
	.string "Du hast SELENE besiegt!\p"
	.string "Jetzt fehlt nur noch das\n"
	.string "HERRSCHER-POKéMON am Altar.\p"
	.string "Pass auf: Eine Aura stärkt\n"
	.string "SP.ANGR und SP.VERT!\p"
	.string "Fliehen kannst du nicht!$"

HalunaSternhafen_Arena_Text_CaptainAfter:
	.string "Du hast SELENE besiegt! Das\n"
	.string "hat sie wohl nicht kommen sehen!$"

HalunaSternhafen_Arena_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Besiege zuerst die drei\n"
	.string "Sterndeuter von Captain NOA!$"

HalunaSternhafen_Arena_Text_TotemWaitKing:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Das HERRSCHER-POKéMON erscheint\n"
	.string "erst, wenn SELENE besiegt ist!$"

HalunaSternhafen_Arena_Text_TotemAppears:
	.string "Die Sterne über dem Altar glühen…\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

HalunaSternhafen_Arena_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\n"
	.string "zurück.\p"
	.string "Die INSELPRÜFUNG von Sternhafen\n"
	.string "ist bestanden!$"

HalunaSternhafen_Arena_Text_LeaderWait:
	.string "Ich bin SELENE, die Inselkönigin\n"
	.string "von Sternhafen.\p"
	.string "Besiege zuerst die drei\n"
	.string "Sterndeuter von Captain\l"
	.string "NOA. Dann kämpfen wir!$"

HalunaSternhafen_Arena_Text_LeaderBeaten:
	.string "Stark! Doch deine Prüfung ist noch\n"
	.string "nicht vorbei.\p"
	.string "Am Altar wartet das\n"
	.string "HERRSCHER-POKéMON.\p"
	.string "Besiegst du es, gehört mein\n"
	.string "Siegel dir!$"
