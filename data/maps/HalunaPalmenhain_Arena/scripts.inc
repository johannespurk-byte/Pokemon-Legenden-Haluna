HalunaPalmenhain_Arena_MapScripts::
	.byte 0

HalunaPalmenhain_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_Text_LeaderIntro, HalunaPalmenhain_Arena_Text_LeaderDefeat, HalunaPalmenhain_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_RUSTBORO_GYM, HalunaPalmenhain_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_ROCK_TOMB, HalunaPalmenhain_Arena_EventScript_GiveTM
	msgbox HalunaPalmenhain_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_LeaderDefeated::
	message HalunaPalmenhain_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaPalmenhain_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_RUSTBORO_GYM
	setflag FLAG_BADGE01_GET
	setvar VAR_0x8008, 1
	call Common_EventScript_SetGymTrainers
	goto HalunaPalmenhain_Arena_EventScript_GiveTM
	end

HalunaPalmenhain_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_WATER_PULSE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_ROCK_TOMB
	msgbox HalunaPalmenhain_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_Jannik::
	trainerbattle_single TRAINER_JOSH, HalunaPalmenhain_Arena_Text_JannikIntro, HalunaPalmenhain_Arena_Text_JannikDefeat
	msgbox HalunaPalmenhain_Arena_Text_JannikPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Arena_EventScript_Lotta::
	trainerbattle_single TRAINER_TOMMY, HalunaPalmenhain_Arena_Text_LottaIntro, HalunaPalmenhain_Arena_Text_LottaDefeat
	msgbox HalunaPalmenhain_Arena_Text_LottaPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Arena_EventScript_Bernd::
	trainerbattle_single TRAINER_MARC, HalunaPalmenhain_Arena_Text_BerndIntro, HalunaPalmenhain_Arena_Text_BerndDefeat
	msgbox HalunaPalmenhain_Arena_Text_BerndPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Arena_Text_LeaderIntro:
	.string "Du hast die Wellenreiter von\n"
	.string "Captain MARLIN geschlagen!\p"
	.string "Ich bin KORALIA, die Inselkönigin\n"
	.string "von Palmenhain.\p"
	.string "Meine Pokémon sind mit den Wellen\n"
	.string "des Korallenriffs aufgewachsen.\p"
	.string "Die GROSSE PRÜFUNG beginnt!$"

HalunaPalmenhain_Arena_Text_LeaderDefeat:
	.string "Die Flut ist zurückgegangen…\n"
	.string "Du hast gewonnen!$"

HalunaPalmenhain_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das KORALLENSIEGEL\n"
	.string "von KORALIA.$"

HalunaPalmenhain_Arena_Text_BadgeInfo:
	.string "Mit dem KORALLENSIEGEL gehorchen\n"
	.string "dir Pokémon bis Level 20.\p"
	.string "Und das hier nimmst du auch mit!$"

HalunaPalmenhain_Arena_Text_ExplainTM:
	.string "Das ist WASSERPULS. Die Welle kann\n"
	.string "deinen Gegner sogar verwirren!\p"
	.string "Auf der Glutinsel wartet die\n"
	.string "nächste Inselprüfung. Viel Glück!$"

HalunaPalmenhain_Arena_Text_LeaderPostBattle:
	.string "Folge den Wellen nach Osten, bis\n"
	.string "zur Glutinsel!$"

HalunaPalmenhain_Arena_Text_JannikIntro:
	.string "Ahoi! Ich bin ein Wellenreiter\n"
	.string "von Captain MARLIN. Los geht's!$"

HalunaPalmenhain_Arena_Text_JannikDefeat:
	.string "Mann über Bord!$"

HalunaPalmenhain_Arena_Text_JannikPost:
	.string "Das HERRSCHER-POKéMON ist noch\n"
	.string "viel stärker als ich. Pass auf!$"

HalunaPalmenhain_Arena_Text_LottaIntro:
	.string "Mein Schwimmring und ich sind\n"
	.string "unschlagbar!$"

HalunaPalmenhain_Arena_Text_LottaDefeat:
	.string "Blubb… die Luft ist raus.$"

HalunaPalmenhain_Arena_Text_LottaPost:
	.string "Wenn ich groß bin, werde ich\n"
	.string "Inselkönigin!$"

HalunaPalmenhain_Arena_Text_BerndIntro:
	.string "Heute hat noch nichts angebissen.\n"
	.string "Vielleicht beißt du ja an?$"

HalunaPalmenhain_Arena_Text_BerndDefeat:
	.string "Der Fang ist mir entwischt!$"

HalunaPalmenhain_Arena_Text_BerndPost:
	.string "Geduld ist alles. Beim Angeln und\n"
	.string "bei der Inselprüfung.$"

HalunaPalmenhain_Arena_EventScript_LeaderWait::
	msgbox HalunaPalmenhain_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaPalmenhain_Arena_EventScript_LeaderBeaten::
	msgbox HalunaPalmenhain_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain MARLIN ----
HalunaPalmenhain_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_RUSTBORO_GYM, HalunaPalmenhain_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_EventScript_CaptainKing
	msgbox HalunaPalmenhain_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_CaptainStart::
	msgbox HalunaPalmenhain_Arena_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_CaptainKing::
	msgbox HalunaPalmenhain_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_CaptainAfter::
	msgbox HalunaPalmenhain_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaPalmenhain_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_EventScript_TotemWaitKing
	msgbox HalunaPalmenhain_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_ARAQUANID, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 1, 0, 0, 1
	setwildbattle SPECIES_ARAQUANID, 15
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaPalmenhain_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_1
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaPalmenhain_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaPalmenhain_Arena_EventScript_LeaderDefeated
	end

HalunaPalmenhain_Arena_EventScript_TotemWait::
	msgbox HalunaPalmenhain_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_TotemWaitKing::
	msgbox HalunaPalmenhain_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_TotemStay::
	release
	end

HalunaPalmenhain_Arena_Text_Captain:
	.string "Willkommen! Ich bin Captain\n"
	.string "MARLIN.\p"
	.string "Hier beginnt die INSELPRÜFUNG\n"
	.string "von Palmenhain!\p"
	.string "Besiege zuerst die drei\n"
	.string "Wellenreiter in dieser Halle.\p"
	.string "Dann fordere Inselkönigin\n"
	.string "KORALIA heraus.\p"
	.string "Zum Schluss wartet am Altar das\n"
	.string "HERRSCHER-POKéMON!\p"
	.string "Inselkönigin KORALIA setzt auf\n"
	.string "Wasser-Pokémon.\p"
	.string "Pflanzen- und Elektro-Attacken\n"
	.string "sind hier Gold wert!$"

HalunaPalmenhain_Arena_Text_CaptainKing:
	.string "Die drei Wellenreiter\n"
	.string "sind geschlagen!\p"
	.string "Jetzt wartet Inselkönigin KORALIA.\n"
	.string "Sie kämpft mit sechs Pokémon\l"
	.string "und durchschaut jeden Trick!$"

HalunaPalmenhain_Arena_Text_CaptainAltar:
	.string "Du hast KORALIA besiegt!\p"
	.string "Jetzt fehlt nur noch das\n"
	.string "HERRSCHER-POKéMON am Altar.\p"
	.string "Pass auf: Eine Aura stärkt\n"
	.string "VERT und SP.VERT!\p"
	.string "Fliehen kannst du nicht!$"

HalunaPalmenhain_Arena_Text_CaptainAfter:
	.string "Das KORALLENSIEGEL! Du bist\n"
	.string "bereit für die nächste Insel!$"

HalunaPalmenhain_Arena_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Besiege zuerst die drei\n"
	.string "Wellenreiter von Captain MARLIN!$"

HalunaPalmenhain_Arena_Text_TotemWaitKing:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Das HERRSCHER-POKéMON erscheint\n"
	.string "erst, wenn KORALIA besiegt ist!$"

HalunaPalmenhain_Arena_Text_TotemAppears:
	.string "Das Wasser am Altar schäumt auf…\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

HalunaPalmenhain_Arena_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\n"
	.string "zurück.\p"
	.string "Die INSELPRÜFUNG von Palmenhain\n"
	.string "ist bestanden!$"

HalunaPalmenhain_Arena_Text_LeaderWait:
	.string "Ich bin KORALIA, die Inselkönigin\n"
	.string "von Palmenhain.\p"
	.string "Besiege zuerst die drei\n"
	.string "Wellenreiter von Captain\l"
	.string "MARLIN. Dann kämpfen wir!$"

HalunaPalmenhain_Arena_Text_LeaderBeaten:
	.string "Stark! Doch deine Prüfung ist noch\n"
	.string "nicht vorbei.\p"
	.string "Am Altar wartet das\n"
	.string "HERRSCHER-POKéMON.\p"
	.string "Besiegst du es, gehört mein\n"
	.string "Siegel dir!$"
