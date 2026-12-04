HalunaFallhoehe_Arena_MapScripts::
	.byte 0

HalunaFallhoehe_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_WINONA_1, HalunaFallhoehe_Arena_Text_LeaderIntro, HalunaFallhoehe_Arena_Text_LeaderDefeat, HalunaFallhoehe_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_AERIAL_ACE, HalunaFallhoehe_Arena_EventScript_GiveTM
	msgbox HalunaFallhoehe_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_LeaderDefeated::
	message HalunaFallhoehe_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaFallhoehe_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_FORTREE_GYM
	setflag FLAG_BADGE04_GET
	setvar VAR_0x8008, 6
	call Common_EventScript_SetGymTrainers
	goto HalunaFallhoehe_Arena_EventScript_GiveTM
	end

HalunaFallhoehe_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_AERIAL_ACE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_AERIAL_ACE
	msgbox HalunaFallhoehe_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_Paul::
	trainerbattle_single TRAINER_JARED, HalunaFallhoehe_Arena_Text_PaulIntro, HalunaFallhoehe_Arena_Text_PaulDefeat
	msgbox HalunaFallhoehe_Arena_Text_PaulPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Arena_EventScript_Tobi::
	trainerbattle_single TRAINER_FLINT, HalunaFallhoehe_Arena_Text_TobiIntro, HalunaFallhoehe_Arena_Text_TobiDefeat
	msgbox HalunaFallhoehe_Arena_Text_TobiPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Arena_EventScript_Mira::
	trainerbattle_single TRAINER_ASHLEY, HalunaFallhoehe_Arena_Text_MiraIntro, HalunaFallhoehe_Arena_Text_MiraDefeat
	msgbox HalunaFallhoehe_Arena_Text_MiraPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_FORTREE_GYM, HalunaFallhoehe_Arena_EventScript_GuideAfter
	msgbox HalunaFallhoehe_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_GuideAfter::
	msgbox HalunaFallhoehe_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_Text_Guide:
	.string "Hey, angehender Champ!\p"
	.string "Inselkönig FALKO trainiert seine\n"
	.string "Flug-Pokémon am Wasserfall.\p"
	.string "Elektro-, Eis- und Gestein-\n"
	.string "Attacken holen sie vom Himmel!$"

HalunaFallhoehe_Arena_Text_GuideAfter:
	.string "Du hast FALKO besiegt! Jetzt\n"
	.string "fliegst du ganz oben mit!$"

HalunaFallhoehe_Arena_Text_LeaderIntro:
	.string "Ich bin FALKO. Jeden Morgen fliege\n"
	.string "ich mit meinen Pokémon durch den\l"
	.string "Nebel über dem Wasserfall.\p"
	.string "Kannst du mit dem Wind mithalten?$"

HalunaFallhoehe_Arena_Text_LeaderDefeat:
	.string "Der Wind hat sich gedreht… Du\n"
	.string "hast gewonnen!$"

HalunaFallhoehe_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das NEBELSIEGEL\n"
	.string "von FALKO.$"

HalunaFallhoehe_Arena_Text_BadgeInfo:
	.string "Mit dem NEBELSIEGEL gehorchen\n"
	.string "dir Pokémon bis Level 38.\p"
	.string "Nimm das hier auch mit!$"

HalunaFallhoehe_Arena_Text_ExplainTM:
	.string "Das ist AERO-ASS. Diese Attacke\n"
	.string "trifft immer, schnell wie der Wind!\p"
	.string "Im Westen, in Lianendorf, wartet\n"
	.string "die nächste Prüfung!$"

HalunaFallhoehe_Arena_Text_LeaderPostBattle:
	.string "Wenn der Nebel sich lichtet, sieht\n"
	.string "man die Himmelsinsel. Dein Ziel!$"

HalunaFallhoehe_Arena_Text_PaulIntro:
	.string "Meine Vögel sehen dich schon von\n"
	.string "Weitem!$"

HalunaFallhoehe_Arena_Text_PaulDefeat:
	.string "Bruchlandung!$"

HalunaFallhoehe_Arena_Text_PaulPost:
	.string "Die Hecken hier sind wie ein\n"
	.string "Labyrinth. Nicht verlaufen!$"

HalunaFallhoehe_Arena_Text_TobiIntro:
	.string "Ich zelte jede Nacht am\n"
	.string "Wasserfall. Ich bin topfit!$"

HalunaFallhoehe_Arena_Text_TobiDefeat:
	.string "Zelt abgebaut…$"

HalunaFallhoehe_Arena_Text_TobiPost:
	.string "Dartiri wird mal ein richtig\n"
	.string "starkes Pokémon!$"

HalunaFallhoehe_Arena_Text_MiraIntro:
	.string "Mein Schirm schützt mich vor dem\n"
	.string "Sprühnebel. Und vor dir!$"

HalunaFallhoehe_Arena_Text_MiraDefeat:
	.string "Mein Schirm ist umgeklappt!$"

HalunaFallhoehe_Arena_Text_MiraPost:
	.string "Wablu sind weich wie Wolken.$"
