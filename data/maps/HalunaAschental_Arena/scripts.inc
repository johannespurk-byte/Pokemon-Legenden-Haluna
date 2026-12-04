HalunaAschental_Arena_MapScripts::
	.byte 0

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
	goto_if_set FLAG_RECEIVED_HM_ROCK_SMASH, HalunaAschental_Arena_EventScript_End
	giveitem ITEM_HM_ROCK_SMASH
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_HM_ROCK_SMASH
	msgbox HalunaAschental_Arena_Text_ExplainHM, MSGBOX_DEFAULT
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
	.string "Ich bin SANDRO, Inselkönig von\n"
	.string "Aschental.\p"
	.string "Unter der Asche liegt fester Boden.\n"
	.string "Genau wie meine Pokémon!\p"
	.string "Zeig mir, ob du standhaft bist!$"

HalunaAschental_Arena_Text_LeaderDefeat:
	.string "Der Boden bebt… aber du stehst\n"
	.string "noch. Gut gemacht!$"

HalunaAschental_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das ASCHESIEGEL\n"
	.string "von SANDRO.$"

HalunaAschental_Arena_Text_BadgeInfo:
	.string "Mit dem ASCHESIEGEL gehorchen\n"
	.string "dir Pokémon bis Level 26.\p"
	.string "Nimm das hier auch mit!$"

HalunaAschental_Arena_Text_ExplainTM:
	.string "Das ist SCHAUFLER. Dein Pokémon\n"
	.string "gräbt sich ein und greift danach\l"
	.string "von unten an!\p"
	.string "Die nächste Prüfung wartet in\n"
	.string "Thermalstadt. Viel Glück!$"

HalunaAschental_Arena_Text_ExplainHM:
	.string "Und das hier ist ZERTRÜMMERER.\n"
	.string "Damit zerschlägst du Felsen. Oft\l"
	.string "stecken wilde Pokémon darin!$"

HalunaAschental_Arena_Text_LeaderPostBattle:
	.string "In Thermalstadt brennt es noch\n"
	.string "heißer. Bleib standhaft!$"

HalunaAschental_Arena_Text_HugoIntro:
	.string "Ich grabe mich durch jeden Berg!\n"
	.string "Auch durch dich!$"

HalunaAschental_Arena_Text_HugoDefeat:
	.string "Verschüttet…$"

HalunaAschental_Arena_Text_HugoPost:
	.string "SANDRO hat mir beigebracht, nie\n"
	.string "aufzugeben.$"

HalunaAschental_Arena_Text_EllaIntro:
	.string "Asche im Haar ist ganz normal\n"
	.string "hier. Los gehts!$"

HalunaAschental_Arena_Text_EllaDefeat:
	.string "Puh, jetzt brauche ich eine\n"
	.string "Dusche!$"

HalunaAschental_Arena_Text_EllaPost:
	.string "Die heißen Quellen in Thermalstadt\n"
	.string "sind gut gegen Asche.$"

HalunaAschental_Arena_Text_TimIntro:
	.string "Meine Pokémon lieben den weichen\n"
	.string "Sand!$"

HalunaAschental_Arena_Text_TimDefeat:
	.string "Im Sand verlaufen…$"

HalunaAschental_Arena_Text_TimPost:
	.string "Knacklion buddelt Fallen. Pass\n"
	.string "auf, wo du hintrittst!$"

HalunaAschental_Arena_EventScript_LeaderWait::
	msgbox HalunaAschental_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaAschental_Arena_EventScript_LeaderBeaten::
	msgbox HalunaAschental_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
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
	msgbox HalunaAschental_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_CaptainStart::
	msgbox HalunaAschental_Arena_Text_Captain, MSGBOX_DEFAULT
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
	.string "Willkommen! Ich bin Captain\n"
	.string "BALDUR.\p"
	.string "Hier beginnt die INSELPRÜFUNG\n"
	.string "von Aschental!\p"
	.string "Besiege zuerst die drei\n"
	.string "Aschenwanderer in dieser Halle.\p"
	.string "Dann fordere Inselkönig\n"
	.string "SANDRO heraus.\p"
	.string "Zum Schluss wartet am Altar das\n"
	.string "HERRSCHER-POKéMON!\p"
	.string "Inselkönig SANDRO kämpft mit\n"
	.string "Boden-Pokémon.\p"
	.string "Wasser-, Pflanzen- und Eis-Attacken\n"
	.string "helfen dir hier am meisten!$"

HalunaAschental_Arena_Text_CaptainKing:
	.string "Die drei Aschenwanderer\n"
	.string "sind geschlagen!\p"
	.string "Jetzt wartet Inselkönig SANDRO.\n"
	.string "Er kämpft mit sechs Pokémon\l"
	.string "und durchschaut jeden Trick!$"

HalunaAschental_Arena_Text_CaptainAltar:
	.string "Du hast SANDRO besiegt!\p"
	.string "Jetzt fehlt nur noch das\n"
	.string "HERRSCHER-POKéMON am Altar.\p"
	.string "Pass auf: Eine Aura stärkt\n"
	.string "VERT!\p"
	.string "Fliehen kannst du nicht!$"

HalunaAschental_Arena_Text_CaptainAfter:
	.string "Du hast SANDRO besiegt! Die\n"
	.string "Asche hat dich nicht aufgehalten!$"

HalunaAschental_Arena_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Besiege zuerst die drei\n"
	.string "Aschenwanderer von Captain BALDUR!$"

HalunaAschental_Arena_Text_TotemWaitKing:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Das HERRSCHER-POKéMON erscheint\n"
	.string "erst, wenn SANDRO besiegt ist!$"

HalunaAschental_Arena_Text_TotemAppears:
	.string "Aschesand wirbelt am Altar auf…\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

HalunaAschental_Arena_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\n"
	.string "zurück.\p"
	.string "Die INSELPRÜFUNG von Aschental\n"
	.string "ist bestanden!$"

HalunaAschental_Arena_Text_LeaderWait:
	.string "Ich bin SANDRO, der Inselkönig\n"
	.string "von Aschental.\p"
	.string "Besiege zuerst die drei\n"
	.string "Aschenwanderer von Captain\l"
	.string "BALDUR. Dann kämpfen wir!$"

HalunaAschental_Arena_Text_LeaderBeaten:
	.string "Stark! Doch deine Prüfung ist noch\n"
	.string "nicht vorbei.\p"
	.string "Am Altar wartet das\n"
	.string "HERRSCHER-POKéMON.\p"
	.string "Besiegst du es, gehört mein\n"
	.string "Siegel dir!$"
