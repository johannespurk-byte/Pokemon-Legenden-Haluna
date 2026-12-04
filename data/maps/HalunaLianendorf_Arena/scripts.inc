HalunaLianendorf_Arena_MapScripts::
	.byte 0

HalunaLianendorf_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_SHAWN, HalunaLianendorf_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_VIVIAN, HalunaLianendorf_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_BEN, HalunaLianendorf_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_WATTSON_1, HalunaLianendorf_Arena_Text_LeaderIntro, HalunaLianendorf_Arena_Text_LeaderDefeat, HalunaLianendorf_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_MAUVILLE_GYM, HalunaLianendorf_Arena_EventScript_LeaderBeaten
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

HalunaLianendorf_Arena_EventScript_LeaderWait::
	msgbox HalunaLianendorf_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaLianendorf_Arena_EventScript_LeaderBeaten::
	msgbox HalunaLianendorf_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain MAILE ----
HalunaLianendorf_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MAUVILLE_GYM, HalunaLianendorf_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_SHAWN, HalunaLianendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_VIVIAN, HalunaLianendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_BEN, HalunaLianendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_WATTSON_1, HalunaLianendorf_Arena_EventScript_CaptainKing
	msgbox HalunaLianendorf_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_CaptainStart::
	msgbox HalunaLianendorf_Arena_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_CaptainKing::
	msgbox HalunaLianendorf_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_CaptainAfter::
	msgbox HalunaLianendorf_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaLianendorf_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_SHAWN, HalunaLianendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_VIVIAN, HalunaLianendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_BEN, HalunaLianendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_WATTSON_1, HalunaLianendorf_Arena_EventScript_TotemWaitKing
	msgbox HalunaLianendorf_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_LURANTIS, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 1, 1, 0, 0, 0
	setwildbattle SPECIES_LURANTIS, 39
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaLianendorf_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_5
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaLianendorf_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaLianendorf_Arena_EventScript_LeaderDefeated
	end

HalunaLianendorf_Arena_EventScript_TotemWait::
	msgbox HalunaLianendorf_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_TotemWaitKing::
	msgbox HalunaLianendorf_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_TotemStay::
	release
	end

HalunaLianendorf_Arena_Text_Captain:
	.string "Willkommen! Ich bin Captain\n"
	.string "MAILE.\p"
	.string "Hier beginnt die INSELPRÜFUNG\n"
	.string "von Lianendorf!\p"
	.string "Besiege zuerst die drei\n"
	.string "Lianengärtner in dieser Halle.\p"
	.string "Dann fordere Inselkönigin\n"
	.string "FLORA heraus.\p"
	.string "Zum Schluss wartet am Altar das\n"
	.string "HERRSCHER-POKéMON!\p"
	.string "Inselkönigin FLORA ist die\n"
	.string "Gärtnerin des Nebelwalds.\p"
	.string "Feuer-, Flug-, Eis- und Käfer-\n"
	.string "Attacken lassen ihre Pflanzen\l"
	.string "welken!$"

HalunaLianendorf_Arena_Text_CaptainKing:
	.string "Die drei Lianengärtner\n"
	.string "sind geschlagen!\p"
	.string "Jetzt wartet Inselkönigin FLORA.\n"
	.string "Sie kämpft mit sechs Pokémon\l"
	.string "und durchschaut jeden Trick!$"

HalunaLianendorf_Arena_Text_CaptainAltar:
	.string "Du hast FLORA besiegt!\p"
	.string "Jetzt fehlt nur noch das\n"
	.string "HERRSCHER-POKéMON am Altar.\p"
	.string "Pass auf: Eine Aura stärkt\n"
	.string "ANGR und VERT!\p"
	.string "Fliehen kannst du nicht!$"

HalunaLianendorf_Arena_Text_CaptainAfter:
	.string "Du hast FLORA besiegt! Der\n"
	.string "Dschungel verneigt sich vor dir!$"

HalunaLianendorf_Arena_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Besiege zuerst die drei\n"
	.string "Lianengärtner von Captain MAILE!$"

HalunaLianendorf_Arena_Text_TotemWaitKing:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Das HERRSCHER-POKéMON erscheint\n"
	.string "erst, wenn FLORA besiegt ist!$"

HalunaLianendorf_Arena_Text_TotemAppears:
	.string "Blütenblätter wirbeln umher…\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

HalunaLianendorf_Arena_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\n"
	.string "zurück.\p"
	.string "Die INSELPRÜFUNG von Lianendorf\n"
	.string "ist bestanden!$"

HalunaLianendorf_Arena_Text_LeaderWait:
	.string "Ich bin FLORA, die Inselkönigin\n"
	.string "von Lianendorf.\p"
	.string "Besiege zuerst die drei\n"
	.string "Lianengärtner von Captain\l"
	.string "MAILE. Dann kämpfen wir!$"

HalunaLianendorf_Arena_Text_LeaderBeaten:
	.string "Stark! Doch deine Prüfung ist noch\n"
	.string "nicht vorbei.\p"
	.string "Am Altar wartet das\n"
	.string "HERRSCHER-POKéMON.\p"
	.string "Besiegst du es, gehört mein\n"
	.string "Siegel dir!$"
