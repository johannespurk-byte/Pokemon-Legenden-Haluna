HalunaPalmenhain_Arena_MapScripts::
	.byte 0

@ ---- grand trial: island queen KORALIA ----
HalunaPalmenhain_Arena_EventScript_Leader::
	goto_if_unset FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_Text_LeaderIntro, HalunaPalmenhain_Arena_Text_LeaderDefeat, HalunaPalmenhain_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_ROCK_TOMB, HalunaPalmenhain_Arena_EventScript_GiveTM
	msgbox HalunaPalmenhain_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_LeaderWait::
	msgbox HalunaPalmenhain_Arena_Text_LeaderWait, MSGBOX_NPC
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

@ ---- island trial: Captain MARLIN ----
HalunaPalmenhain_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_RUSTBORO_GYM, HalunaPalmenhain_Arena_EventScript_CaptainAfter
	goto_if_set FLAG_HALUNA_TRIAL_1, HalunaPalmenhain_Arena_EventScript_CaptainTrialDone
	goto_if_not_defeated TRAINER_JOSH, HalunaPalmenhain_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_TOMMY, HalunaPalmenhain_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MARC, HalunaPalmenhain_Arena_EventScript_CaptainStart
	msgbox HalunaPalmenhain_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_CaptainStart::
	msgbox HalunaPalmenhain_Arena_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_CaptainTrialDone::
	msgbox HalunaPalmenhain_Arena_Text_CaptainTrialDone, MSGBOX_DEFAULT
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
	release
	end

HalunaPalmenhain_Arena_EventScript_TotemWait::
	msgbox HalunaPalmenhain_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_TotemStay::
	release
	end

@ ---- trial trainers ----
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

HalunaPalmenhain_Arena_Text_Captain:
	.string "Willkommen! Ich bin Captain\n"
	.string "MARLIN.\p"
	.string "Hier beginnt die INSELPRÜFUNG\n"
	.string "von Palmenhain!\p"
	.string "Besiege die drei Wellenreiter in\n"
	.string "dieser Halle. Dann ruf am Altar\l"
	.string "das HERRSCHER-POKéMON herbei.\p"
	.string "Pflanzen- und Elektro-Attacken\n"
	.string "sind hier Gold wert!$"

HalunaPalmenhain_Arena_Text_CaptainAltar:
	.string "Alle drei Wellenreiter geschlagen!\p"
	.string "Geh jetzt zum Altar ganz hinten.\n"
	.string "Das HERRSCHER-POKéMON wartet!\p"
	.string "Pass auf: Eine Aura stärkt es,\n"
	.string "und fliehen kannst du nicht!$"

HalunaPalmenhain_Arena_Text_CaptainTrialDone:
	.string "Du hast meine Prüfung bestanden!\p"
	.string "Jetzt wartet die GROSSE PRÜFUNG:\n"
	.string "Inselkönigin KORALIA!$"

HalunaPalmenhain_Arena_Text_CaptainAfter:
	.string "Das KORALLENSIEGEL! Du bist\n"
	.string "bereit für die nächste Insel!$"

HalunaPalmenhain_Arena_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Besiege zuerst die drei Wellen-\n"
	.string "reiter von Captain MARLIN!$"

HalunaPalmenhain_Arena_Text_TotemAppears:
	.string "Das Wasser am Altar schäumt auf…\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

HalunaPalmenhain_Arena_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\n"
	.string "ins Riff zurück.\p"
	.string "Die INSELPRÜFUNG von Palmenhain\n"
	.string "ist bestanden!$"

HalunaPalmenhain_Arena_Text_LeaderWait:
	.string "Ich bin KORALIA, die Inselkönigin\n"
	.string "von Palmenhain.\p"
	.string "Die GROSSE PRÜFUNG gibt es erst,\n"
	.string "wenn du die Prüfung von Captain\l"
	.string "MARLIN bestanden hast!$"

HalunaPalmenhain_Arena_Text_LeaderIntro:
	.string "Du hast das HERRSCHER-POKéMON\n"
	.string "bezwungen! Nicht schlecht.\p"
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
