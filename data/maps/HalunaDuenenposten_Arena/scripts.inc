HalunaDuenenposten_Arena_MapScripts::
	.byte 0

HalunaDuenenposten_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_RANDALL, HalunaDuenenposten_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_MARY, HalunaDuenenposten_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_PARKER, HalunaDuenenposten_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_NORMAN_1, HalunaDuenenposten_Arena_Text_LeaderIntro, HalunaDuenenposten_Arena_Text_LeaderDefeat, HalunaDuenenposten_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_PETALBURG_GYM, HalunaDuenenposten_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_FACADE, HalunaDuenenposten_Arena_EventScript_GiveTM
	msgbox HalunaDuenenposten_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_LeaderDefeated::
	message HalunaDuenenposten_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaDuenenposten_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_PETALBURG_GYM
	setflag FLAG_BADGE06_GET
	setvar VAR_0x8008, 5
	call Common_EventScript_SetGymTrainers
	goto HalunaDuenenposten_Arena_EventScript_GiveTM
	end

HalunaDuenenposten_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_ROCK_TOMB
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_FACADE
	msgbox HalunaDuenenposten_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_Oda::
	trainerbattle_single TRAINER_RANDALL, HalunaDuenenposten_Arena_Text_OdaIntro, HalunaDuenenposten_Arena_Text_OdaDefeat
	msgbox HalunaDuenenposten_Arena_Text_OdaPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Arena_EventScript_Greta::
	trainerbattle_single TRAINER_MARY, HalunaDuenenposten_Arena_Text_GretaIntro, HalunaDuenenposten_Arena_Text_GretaDefeat
	msgbox HalunaDuenenposten_Arena_Text_GretaPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Arena_EventScript_Emil::
	trainerbattle_single TRAINER_PARKER, HalunaDuenenposten_Arena_Text_EmilIntro, HalunaDuenenposten_Arena_Text_EmilDefeat
	msgbox HalunaDuenenposten_Arena_Text_EmilPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Arena_Text_LeaderIntro:
	.string "Ich bin ROCCO. Ich habe jahrelang\n"
	.string "die Felsen der Wüste erforscht.\p"
	.string "Meine Pokémon sind so alt wie die\n"
	.string "Sichelinsel selbst.\p"
	.string "Zeig mir, ob du sie ins Wanken\n"
	.string "bringst!$"

HalunaDuenenposten_Arena_Text_LeaderDefeat:
	.string "Steinschlag! Ich gebe mich\n"
	.string "geschlagen.$"

HalunaDuenenposten_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das DÜNENSIEGEL\n"
	.string "von ROCCO.$"

HalunaDuenenposten_Arena_Text_BadgeInfo:
	.string "Mit dem DÜNENSIEGEL gehorchen\n"
	.string "dir Pokémon bis Level 50.\p"
	.string "Nimm das hier auch mit!$"

HalunaDuenenposten_Arena_Text_ExplainTM:
	.string "Das ist FELSGRAB. Es trifft den\n"
	.string "Gegner und macht ihn langsamer!\p"
	.string "Durch die Wüste im Norden, in\n"
	.string "Sternhafen, wartet die nächste\l"
	.string "Prüfung!$"

HalunaDuenenposten_Arena_Text_LeaderPostBattle:
	.string "Unter dem Sand von Route 7 liegen\n"
	.string "noch viele Geheimnisse.$"

HalunaDuenenposten_Arena_Text_OdaIntro:
	.string "Ich klopfe jeden Stein ab. Mal\n"
	.string "sehen, wie hart du bist!$"

HalunaDuenenposten_Arena_Text_OdaDefeat:
	.string "Weicher als gedacht… ich!$"

HalunaDuenenposten_Arena_Text_OdaPost:
	.string "Sedimantur haben Salz in der\n"
	.string "Rüstung. Das macht sie zäh.$"

HalunaDuenenposten_Arena_Text_GretaIntro:
	.string "Mein Wuffels buddelt am liebsten\n"
	.string "im Sand!$"

HalunaDuenenposten_Arena_Text_GretaDefeat:
	.string "Sand im Getriebe!$"

HalunaDuenenposten_Arena_Text_GretaPost:
	.string "Meteno sind vom Himmel gefallen.\n"
	.string "Wusstest du das?$"

HalunaDuenenposten_Arena_Text_EmilIntro:
	.string "Ich habe Fossilien in der Wüste\n"
	.string "gefunden. Und wiederbelebt!$"

HalunaDuenenposten_Arena_Text_EmilDefeat:
	.string "Wieder ausgestorben…$"

HalunaDuenenposten_Arena_Text_EmilPost:
	.string "Vielleicht liegen in der Salzhöhle\n"
	.string "noch mehr Fossilien.$"

HalunaDuenenposten_Arena_EventScript_LeaderWait::
	msgbox HalunaDuenenposten_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaDuenenposten_Arena_EventScript_LeaderBeaten::
	msgbox HalunaDuenenposten_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain KOA ----
HalunaDuenenposten_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_PETALBURG_GYM, HalunaDuenenposten_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_RANDALL, HalunaDuenenposten_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_MARY, HalunaDuenenposten_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_PARKER, HalunaDuenenposten_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_NORMAN_1, HalunaDuenenposten_Arena_EventScript_CaptainKing
	msgbox HalunaDuenenposten_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_CaptainStart::
	msgbox HalunaDuenenposten_Arena_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_CaptainKing::
	msgbox HalunaDuenenposten_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_CaptainAfter::
	msgbox HalunaDuenenposten_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaDuenenposten_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_RANDALL, HalunaDuenenposten_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_MARY, HalunaDuenenposten_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_PARKER, HalunaDuenenposten_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_NORMAN_1, HalunaDuenenposten_Arena_EventScript_TotemWaitKing
	msgbox HalunaDuenenposten_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_STONJOURNER, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 1, 0, 0, 0
	setwildbattle SPECIES_STONJOURNER, 45
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaDuenenposten_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_6
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaDuenenposten_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaDuenenposten_Arena_EventScript_LeaderDefeated
	end

HalunaDuenenposten_Arena_EventScript_TotemWait::
	msgbox HalunaDuenenposten_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_TotemWaitKing::
	msgbox HalunaDuenenposten_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_TotemStay::
	release
	end

HalunaDuenenposten_Arena_Text_Captain:
	.string "Willkommen! Ich bin Captain\n"
	.string "KOA.\p"
	.string "Hier beginnt die INSELPRÜFUNG\n"
	.string "von Dünenposten!\p"
	.string "Besiege zuerst die drei\n"
	.string "Felshüter in dieser Halle.\p"
	.string "Dann fordere Inselkönig\n"
	.string "ROCCO heraus.\p"
	.string "Zum Schluss wartet am Altar das\n"
	.string "HERRSCHER-POKéMON!\p"
	.string "Inselkönig ROCCO ist hart wie\n"
	.string "der Fels der Wüste.\p"
	.string "Wasser-, Pflanzen-, Kampf-, Boden-\n"
	.string "und Stahl-Attacken knacken ihn!$"

HalunaDuenenposten_Arena_Text_CaptainKing:
	.string "Die drei Felshüter\n"
	.string "sind geschlagen!\p"
	.string "Jetzt wartet Inselkönig ROCCO.\n"
	.string "Er kämpft mit sechs Pokémon\l"
	.string "und durchschaut jeden Trick!$"

HalunaDuenenposten_Arena_Text_CaptainAltar:
	.string "Du hast ROCCO besiegt!\p"
	.string "Jetzt fehlt nur noch das\n"
	.string "HERRSCHER-POKéMON am Altar.\p"
	.string "Pass auf: Eine Aura stärkt\n"
	.string "VERT!\p"
	.string "Fliehen kannst du nicht!$"

HalunaDuenenposten_Arena_Text_CaptainAfter:
	.string "Du hast ROCCO zerbröselt!\n"
	.string "Unglaublich!$"

HalunaDuenenposten_Arena_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Besiege zuerst die drei\n"
	.string "Felshüter von Captain KOA!$"

HalunaDuenenposten_Arena_Text_TotemWaitKing:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Das HERRSCHER-POKéMON erscheint\n"
	.string "erst, wenn ROCCO besiegt ist!$"

HalunaDuenenposten_Arena_Text_TotemAppears:
	.string "Der Boden am Altar bebt…\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

HalunaDuenenposten_Arena_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\n"
	.string "zurück.\p"
	.string "Die INSELPRÜFUNG von Dünenposten\n"
	.string "ist bestanden!$"

HalunaDuenenposten_Arena_Text_LeaderWait:
	.string "Ich bin ROCCO, der Inselkönig\n"
	.string "von Dünenposten.\p"
	.string "Besiege zuerst die drei\n"
	.string "Felshüter von Captain\l"
	.string "KOA. Dann kämpfen wir!$"

HalunaDuenenposten_Arena_Text_LeaderBeaten:
	.string "Stark! Doch deine Prüfung ist noch\n"
	.string "nicht vorbei.\p"
	.string "Am Altar wartet das\n"
	.string "HERRSCHER-POKéMON.\p"
	.string "Besiegst du es, gehört mein\n"
	.string "Siegel dir!$"
