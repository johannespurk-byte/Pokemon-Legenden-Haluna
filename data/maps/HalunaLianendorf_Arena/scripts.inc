HalunaLianendorf_Arena_MapScripts::
	.byte 0

HalunaLianendorf_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_WATTSON_1, HalunaLianendorf_Arena_Text_LeaderIntro, HalunaLianendorf_Arena_Text_LeaderDefeat, HalunaLianendorf_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_SHOCK_WAVE, HalunaLianendorf_Arena_EventScript_GiveTM
	msgbox HalunaLianendorf_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_LeaderDefeated::
	message HalunaLianendorf_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaLianendorf_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_MAUVILLE_GYM
	setflag FLAG_BADGE05_GET
	setvar VAR_0x8008, 3
	call Common_EventScript_SetGymTrainers
	goto HalunaLianendorf_Arena_EventScript_GiveTM
	end

HalunaLianendorf_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_GIGA_DRAIN
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_SHOCK_WAVE
	msgbox HalunaLianendorf_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_Jonas::
	trainerbattle_single TRAINER_SHAWN, HalunaLianendorf_Arena_Text_JonasIntro, HalunaLianendorf_Arena_Text_JonasDefeat
	msgbox HalunaLianendorf_Arena_Text_JonasPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Arena_EventScript_Rosa::
	trainerbattle_single TRAINER_VIVIAN, HalunaLianendorf_Arena_Text_RosaIntro, HalunaLianendorf_Arena_Text_RosaDefeat
	msgbox HalunaLianendorf_Arena_Text_RosaPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Arena_EventScript_Lukas::
	trainerbattle_single TRAINER_BEN, HalunaLianendorf_Arena_Text_LukasIntro, HalunaLianendorf_Arena_Text_LukasDefeat
	msgbox HalunaLianendorf_Arena_Text_LukasPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MAUVILLE_GYM, HalunaLianendorf_Arena_EventScript_GuideAfter
	msgbox HalunaLianendorf_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_GuideAfter::
	msgbox HalunaLianendorf_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_Text_Guide:
	.string "Hey, angehender Champ!\p"
	.string "Inselkönigin FLORA ist die\n"
	.string "Gärtnerin des Nebelwalds.\p"
	.string "Feuer-, Flug-, Eis- und Käfer-\n"
	.string "Attacken lassen ihre Pflanzen\l"
	.string "welken!$"

HalunaLianendorf_Arena_Text_GuideAfter:
	.string "Du hast FLORA besiegt! Der\n"
	.string "Dschungel verneigt sich vor dir!$"

HalunaLianendorf_Arena_Text_LeaderIntro:
	.string "Willkommen in meinem Garten! Ich\n"
	.string "bin FLORA.\p"
	.string "Jede Liane in diesem Dorf habe ich\n"
	.string "mit meinen Pokémon gezogen.\p"
	.string "Mal sehen, ob du Wurzeln schlägst\n"
	.string "oder verwelkst!$"

HalunaLianendorf_Arena_Text_LeaderDefeat:
	.string "Meine Blüten sind verwelkt…\n"
	.string "Aber sie blühen wieder!$"

HalunaLianendorf_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das LIANENSIEGEL\n"
	.string "von FLORA.$"

HalunaLianendorf_Arena_Text_BadgeInfo:
	.string "Mit dem LIANENSIEGEL gehorchen\n"
	.string "dir Pokémon bis Level 44.\p"
	.string "Nimm das hier auch mit!$"

HalunaLianendorf_Arena_Text_ExplainTM:
	.string "Das ist GIGASAUGER. Damit saugt\n"
	.string "dein Pokémon dem Gegner Kraft ab\l"
	.string "und heilt sich dabei!\p"
	.string "Die nächste Prüfung liegt auf der\n"
	.string "Sichelinsel, in Dünenposten.$"

HalunaLianendorf_Arena_Text_LeaderPostBattle:
	.string "In der Wüste wachsen kaum\n"
	.string "Pflanzen. Nimm genug Wasser mit!$"

HalunaLianendorf_Arena_Text_JonasIntro:
	.string "Hier krabbelt und wächst es\n"
	.string "überall. Herrlich!$"

HalunaLianendorf_Arena_Text_JonasDefeat:
	.string "Zertrampelt…$"

HalunaLianendorf_Arena_Text_JonasPost:
	.string "Mantidea tarnen sich als Blüten.\n"
	.string "Hast du eins bemerkt?$"

HalunaLianendorf_Arena_Text_RosaIntro:
	.string "Riechst du die Blumen? Sie\n"
	.string "machen dich ganz schläfrig…$"

HalunaLianendorf_Arena_Text_RosaDefeat:
	.string "Oh! Du bist ja hellwach!$"

HalunaLianendorf_Arena_Text_RosaPost:
	.string "FLORA hat mir gezeigt, wie man\n"
	.string "Kräutertee macht.$"

HalunaLianendorf_Arena_Text_LukasIntro:
	.string "Ich schütze den Nebelwald! Zeig,\n"
	.string "dass du ihn verdienst!$"

HalunaLianendorf_Arena_Text_LukasDefeat:
	.string "Du darfst passieren.$"

HalunaLianendorf_Arena_Text_LukasPost:
	.string "Respektiere die Natur. Dann\n"
	.string "respektiert sie dich auch.$"
