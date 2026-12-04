HalunaFallhoehe_Arena_MapScripts::
	.byte 0

HalunaFallhoehe_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_JARED, HalunaFallhoehe_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_FLINT, HalunaFallhoehe_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_ASHLEY, HalunaFallhoehe_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_WINONA_1, HalunaFallhoehe_Arena_Text_LeaderIntro, HalunaFallhoehe_Arena_Text_LeaderDefeat, HalunaFallhoehe_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_FORTREE_GYM, HalunaFallhoehe_Arena_EventScript_LeaderBeaten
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

HalunaFallhoehe_Arena_EventScript_LeaderWait::
	msgbox HalunaFallhoehe_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaFallhoehe_Arena_EventScript_LeaderBeaten::
	msgbox HalunaFallhoehe_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain AURO ----
HalunaFallhoehe_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_FORTREE_GYM, HalunaFallhoehe_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_JARED, HalunaFallhoehe_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_FLINT, HalunaFallhoehe_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_ASHLEY, HalunaFallhoehe_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_WINONA_1, HalunaFallhoehe_Arena_EventScript_CaptainKing
	msgbox HalunaFallhoehe_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_CaptainStart::
	msgbox HalunaFallhoehe_Arena_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_CaptainKing::
	msgbox HalunaFallhoehe_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_CaptainAfter::
	msgbox HalunaFallhoehe_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaFallhoehe_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_JARED, HalunaFallhoehe_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_FLINT, HalunaFallhoehe_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_ASHLEY, HalunaFallhoehe_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_WINONA_1, HalunaFallhoehe_Arena_EventScript_TotemWaitKing
	msgbox HalunaFallhoehe_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_BRAVIARY, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 1, 0, 0, 0, 0
	setwildbattle SPECIES_BRAVIARY, 33
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaFallhoehe_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_4
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaFallhoehe_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaFallhoehe_Arena_EventScript_LeaderDefeated
	end

HalunaFallhoehe_Arena_EventScript_TotemWait::
	msgbox HalunaFallhoehe_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_TotemWaitKing::
	msgbox HalunaFallhoehe_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_TotemStay::
	release
	end

HalunaFallhoehe_Arena_Text_Captain:
	.string "Willkommen! Ich bin Captain\n"
	.string "AURO.\p"
	.string "Hier beginnt die INSELPRÜFUNG\n"
	.string "von Fallhöhe!\p"
	.string "Besiege zuerst die drei\n"
	.string "Windreiter in dieser Halle.\p"
	.string "Dann fordere Inselkönig\n"
	.string "FALKO heraus.\p"
	.string "Zum Schluss wartet am Altar das\n"
	.string "HERRSCHER-POKéMON!\p"
	.string "Inselkönig FALKO trainiert seine\n"
	.string "Flug-Pokémon am Wasserfall.\p"
	.string "Elektro-, Eis- und Gestein-\n"
	.string "Attacken holen sie vom Himmel!$"

HalunaFallhoehe_Arena_Text_CaptainKing:
	.string "Die drei Windreiter\n"
	.string "sind geschlagen!\p"
	.string "Jetzt wartet Inselkönig FALKO.\n"
	.string "Er kämpft mit sechs Pokémon\l"
	.string "und durchschaut jeden Trick!$"

HalunaFallhoehe_Arena_Text_CaptainAltar:
	.string "Du hast FALKO besiegt!\p"
	.string "Jetzt fehlt nur noch das\n"
	.string "HERRSCHER-POKéMON am Altar.\p"
	.string "Pass auf: Eine Aura stärkt\n"
	.string "ANGR!\p"
	.string "Fliehen kannst du nicht!$"

HalunaFallhoehe_Arena_Text_CaptainAfter:
	.string "Du hast FALKO besiegt! Jetzt\n"
	.string "fliegst du ganz oben mit!$"

HalunaFallhoehe_Arena_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Besiege zuerst die drei\n"
	.string "Windreiter von Captain AURO!$"

HalunaFallhoehe_Arena_Text_TotemWaitKing:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Das HERRSCHER-POKéMON erscheint\n"
	.string "erst, wenn FALKO besiegt ist!$"

HalunaFallhoehe_Arena_Text_TotemAppears:
	.string "Ein Sturm fegt über den Altar…\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

HalunaFallhoehe_Arena_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\n"
	.string "zurück.\p"
	.string "Die INSELPRÜFUNG von Fallhöhe\n"
	.string "ist bestanden!$"

HalunaFallhoehe_Arena_Text_LeaderWait:
	.string "Ich bin FALKO, der Inselkönig\n"
	.string "von Fallhöhe.\p"
	.string "Besiege zuerst die drei\n"
	.string "Windreiter von Captain\l"
	.string "AURO. Dann kämpfen wir!$"

HalunaFallhoehe_Arena_Text_LeaderBeaten:
	.string "Stark! Doch deine Prüfung ist noch\n"
	.string "nicht vorbei.\p"
	.string "Am Altar wartet das\n"
	.string "HERRSCHER-POKéMON.\p"
	.string "Besiegst du es, gehört mein\n"
	.string "Siegel dir!$"
