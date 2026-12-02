HalunaAschental_Arena_MapScripts::
	.byte 0

HalunaAschental_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_BRAWLY_1, HalunaAschental_Arena_Text_LeaderIntro, HalunaAschental_Arena_Text_LeaderDefeat, HalunaAschental_Arena_EventScript_LeaderDefeated, NO_MUSIC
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

HalunaAschental_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_DEWFORD_GYM, HalunaAschental_Arena_EventScript_GuideAfter
	msgbox HalunaAschental_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_GuideAfter::
	msgbox HalunaAschental_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_Text_Guide:
	.string "Hey, angehender Champ!\p"
	.string "Arenaleiter SANDRO kämpft mit\n"
	.string "Boden-Pokémon.\p"
	.string "Wasser-, Pflanzen- und Eis-Attacken\n"
	.string "helfen dir hier am meisten!$"

HalunaAschental_Arena_Text_GuideAfter:
	.string "Du hast SANDRO besiegt! Die\n"
	.string "Asche hat dich nicht aufgehalten!$"

HalunaAschental_Arena_Text_LeaderIntro:
	.string "Ich bin SANDRO, Leiter der Arena\n"
	.string "von Aschental.\p"
	.string "Unter der Asche liegt fester Boden.\n"
	.string "Genau wie meine Pokémon!\p"
	.string "Zeig mir, ob du standhaft bist!$"

HalunaAschental_Arena_Text_LeaderDefeat:
	.string "Der Boden bebt… aber du stehst\n"
	.string "noch. Gut gemacht!$"

HalunaAschental_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält den ASCHEORDEN\n"
	.string "von SANDRO.$"

HalunaAschental_Arena_Text_BadgeInfo:
	.string "Mit dem ASCHEORDEN gehorchen dir\n"
	.string "Pokémon bis Level 26.\p"
	.string "Nimm das hier auch mit!$"

HalunaAschental_Arena_Text_ExplainTM:
	.string "Das ist SCHAUFLER. Dein Pokémon\n"
	.string "gräbt sich ein und greift danach\l"
	.string "von unten an!\p"
	.string "Die nächste Arena wartet in\n"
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
