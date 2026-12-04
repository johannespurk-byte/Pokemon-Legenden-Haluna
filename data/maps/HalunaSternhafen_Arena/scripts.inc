HalunaSternhafen_Arena_MapScripts::
	.byte 0

HalunaSternhafen_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_Text_LeaderIntro, HalunaSternhafen_Arena_Text_LeaderDefeat, HalunaSternhafen_Arena_EventScript_LeaderDefeated, NO_MUSIC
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

HalunaSternhafen_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MOSSDEEP_GYM, HalunaSternhafen_Arena_EventScript_GuideAfter
	msgbox HalunaSternhafen_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_GuideAfter::
	msgbox HalunaSternhafen_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_Text_Guide:
	.string "Hey, angehender Champ!\p"
	.string "Inselkönigin SELENE liest die\n"
	.string "Zukunft in den Sternen.\p"
	.string "Käfer-, Geist- und Unlicht-\n"
	.string "Attacken überraschen sie!$"

HalunaSternhafen_Arena_Text_GuideAfter:
	.string "Du hast SELENE besiegt! Das\n"
	.string "hat sie wohl nicht kommen sehen!$"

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
