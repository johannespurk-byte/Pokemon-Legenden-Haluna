HalunaDuenenposten_Arena_MapScripts::
	.byte 0

HalunaDuenenposten_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_NORMAN_1, HalunaDuenenposten_Arena_Text_LeaderIntro, HalunaDuenenposten_Arena_Text_LeaderDefeat, HalunaDuenenposten_Arena_EventScript_LeaderDefeated, NO_MUSIC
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

HalunaDuenenposten_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_PETALBURG_GYM, HalunaDuenenposten_Arena_EventScript_GuideAfter
	msgbox HalunaDuenenposten_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_GuideAfter::
	msgbox HalunaDuenenposten_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_Text_Guide:
	.string "Hey, angehender Champ!\p"
	.string "Inselkönig ROCCO ist hart wie\n"
	.string "der Fels der Wüste.\p"
	.string "Wasser-, Pflanzen-, Kampf-, Boden-\n"
	.string "und Stahl-Attacken knacken ihn!$"

HalunaDuenenposten_Arena_Text_GuideAfter:
	.string "Du hast ROCCO zerbröselt!\n"
	.string "Unglaublich!$"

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
