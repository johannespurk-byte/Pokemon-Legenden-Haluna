HalunaPalmenhain_Arena_MapScripts::
	.byte 0

HalunaPalmenhain_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_Text_LeaderIntro, HalunaPalmenhain_Arena_Text_LeaderDefeat, HalunaPalmenhain_Arena_EventScript_LeaderDefeated, NO_MUSIC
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

HalunaPalmenhain_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_RUSTBORO_GYM, HalunaPalmenhain_Arena_EventScript_GuideAfter
	msgbox HalunaPalmenhain_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_GuideAfter::
	msgbox HalunaPalmenhain_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_Text_Guide:
	.string "Hey, angehender Champ!\p"
	.string "Arenaleiterin KORALIA setzt auf\n"
	.string "Wasser-Pokémon.\p"
	.string "Pflanzen- und Elektro-Attacken\n"
	.string "sind hier Gold wert!$"

HalunaPalmenhain_Arena_Text_GuideAfter:
	.string "Wahnsinn! Du hast KORALIA\n"
	.string "geschlagen! Weiter so!$"

HalunaPalmenhain_Arena_Text_LeaderIntro:
	.string "Willkommen in der Arena von\n"
	.string "Palmenhain! Ich bin KORALIA.\p"
	.string "Meine Pokémon sind mit den Wellen\n"
	.string "des Korallenriffs aufgewachsen.\p"
	.string "Mal sehen, ob du gegen die Flut\n"
	.string "bestehen kannst!$"

HalunaPalmenhain_Arena_Text_LeaderDefeat:
	.string "Die Flut ist zurückgegangen…\n"
	.string "Du hast gewonnen!$"

HalunaPalmenhain_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält den KORALLENORDEN\n"
	.string "von KORALIA.$"

HalunaPalmenhain_Arena_Text_BadgeInfo:
	.string "Mit dem KORALLENORDEN gehorchen dir\n"
	.string "Pokémon bis Level 20.\p"
	.string "Und das hier nimmst du auch mit!$"

HalunaPalmenhain_Arena_Text_ExplainTM:
	.string "Das ist WASSERPULS. Die Welle kann\n"
	.string "deinen Gegner sogar verwirren!\p"
	.string "Auf der Glutinsel wartet die\n"
	.string "nächste Arena. Viel Glück!$"

HalunaPalmenhain_Arena_Text_LeaderPostBattle:
	.string "Folge den Wellen nach Osten, bis\n"
	.string "zur Glutinsel!$"

HalunaPalmenhain_Arena_Text_JannikIntro:
	.string "Ahoi! Wer zu KORALIA will, muss\n"
	.string "erst an mir vorbei!$"

HalunaPalmenhain_Arena_Text_JannikDefeat:
	.string "Mann über Bord!$"

HalunaPalmenhain_Arena_Text_JannikPost:
	.string "KORALIA ist noch viel stärker als\n"
	.string "ich. Pass auf!$"

HalunaPalmenhain_Arena_Text_LottaIntro:
	.string "Mein Schwimmring und ich sind\n"
	.string "unschlagbar!$"

HalunaPalmenhain_Arena_Text_LottaDefeat:
	.string "Blubb… die Luft ist raus.$"

HalunaPalmenhain_Arena_Text_LottaPost:
	.string "Wenn ich groß bin, werde ich\n"
	.string "Arenaleiterin!$"

HalunaPalmenhain_Arena_Text_BerndIntro:
	.string "Heute hat noch nichts angebissen.\n"
	.string "Vielleicht beißt du ja an?$"

HalunaPalmenhain_Arena_Text_BerndDefeat:
	.string "Der Fang ist mir entwischt!$"

HalunaPalmenhain_Arena_Text_BerndPost:
	.string "Geduld ist alles. Beim Angeln und\n"
	.string "beim Kämpfen.$"
