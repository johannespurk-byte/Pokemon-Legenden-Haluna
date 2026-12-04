HalunaThermalstadt_Arena_MapScripts::
	.byte 0

HalunaThermalstadt_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_COLE, HalunaThermalstadt_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_GERALD, HalunaThermalstadt_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_AXLE, HalunaThermalstadt_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_Text_LeaderIntro, HalunaThermalstadt_Arena_Text_LeaderDefeat, HalunaThermalstadt_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_LAVARIDGE_GYM, HalunaThermalstadt_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_OVERHEAT, HalunaThermalstadt_Arena_EventScript_GiveTM
	msgbox HalunaThermalstadt_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_LeaderDefeated::
	message HalunaThermalstadt_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaThermalstadt_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_LAVARIDGE_GYM
	setflag FLAG_BADGE03_GET
	setvar VAR_0x8008, 4
	call Common_EventScript_SetGymTrainers
	goto HalunaThermalstadt_Arena_EventScript_GiveTM
	end

HalunaThermalstadt_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_FLAMETHROWER
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_OVERHEAT
	msgbox HalunaThermalstadt_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	goto_if_set FLAG_RECEIVED_HM_FLY, HalunaThermalstadt_Arena_EventScript_End
	giveitem ITEM_HM_FLY
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_HM_FLY
	msgbox HalunaThermalstadt_Arena_Text_ExplainHM, MSGBOX_DEFAULT
HalunaThermalstadt_Arena_EventScript_End::
	release
	end

HalunaThermalstadt_Arena_EventScript_Finn::
	trainerbattle_single TRAINER_COLE, HalunaThermalstadt_Arena_Text_FinnIntro, HalunaThermalstadt_Arena_Text_FinnDefeat
	msgbox HalunaThermalstadt_Arena_Text_FinnPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Arena_EventScript_Lena::
	trainerbattle_single TRAINER_GERALD, HalunaThermalstadt_Arena_Text_LenaIntro, HalunaThermalstadt_Arena_Text_LenaDefeat
	msgbox HalunaThermalstadt_Arena_Text_LenaPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Arena_EventScript_Karl::
	trainerbattle_single TRAINER_AXLE, HalunaThermalstadt_Arena_Text_KarlIntro, HalunaThermalstadt_Arena_Text_KarlDefeat
	msgbox HalunaThermalstadt_Arena_Text_KarlPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Arena_Text_LeaderIntro:
	.string "Ich bin HELIOS! Das Feuer des\n"
	.string "Glutkraters brennt in mir.\p"
	.string "Meine Pokémon wurden in der Lava\n"
	.string "geschmiedet. Spürst du die Hitze?$"

HalunaThermalstadt_Arena_Text_LeaderDefeat:
	.string "Meine Flamme ist erloschen…\n"
	.string "Fürs Erste!$"

HalunaThermalstadt_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das GLUTSIEGEL\n"
	.string "von HELIOS.$"

HalunaThermalstadt_Arena_Text_BadgeInfo:
	.string "Mit dem GLUTSIEGEL gehorchen\n"
	.string "dir Pokémon bis Level 32.\p"
	.string "Und außerhalb von Kämpfen kannst\n"
	.string "du jetzt FLIEGEN einsetzen!\p"
	.string "Nimm das hier auch mit!$"

HalunaThermalstadt_Arena_Text_ExplainTM:
	.string "Das ist FLAMMENWURF. Eine echte\n"
	.string "Feuerwalze, die Gegner verbrennt!\p"
	.string "Im Süden liegt die Nebelwaldinsel.\n"
	.string "Dort wartet die nächste Prüfung!$"

HalunaThermalstadt_Arena_Text_ExplainHM:
	.string "Nimm auch FLIEGEN mit. Damit\n"
	.string "reist du zu jeder Stadt, die du\l"
	.string "schon besucht hast!$"

HalunaThermalstadt_Arena_Text_LeaderPostBattle:
	.string "Entspann dich in den heißen\n"
	.string "Quellen, bevor du weiterziehst!$"

HalunaThermalstadt_Arena_Text_FinnIntro:
	.string "Ich jongliere mit Feuer! Und\n"
	.string "gleich auch mit dir!$"

HalunaThermalstadt_Arena_Text_FinnDefeat:
	.string "Autsch, verbrannt!$"

HalunaThermalstadt_Arena_Text_FinnPost:
	.string "HELIOS ist noch viel heißer als\n"
	.string "ich!$"

HalunaThermalstadt_Arena_Text_LenaIntro:
	.string "Nach dem Bad in der Quelle bin\n"
	.string "ich voll aufgewärmt!$"

HalunaThermalstadt_Arena_Text_LenaDefeat:
	.string "Jetzt brauche ich noch ein Bad!$"

HalunaThermalstadt_Arena_Text_LenaPost:
	.string "Fynx ist so süß, oder? Und es\n"
	.string "beißt nicht. Meistens.$"

HalunaThermalstadt_Arena_Text_KarlIntro:
	.string "Ich habe Kohle im Rucksack. Für\n"
	.string "meine Pokémon!$"

HalunaThermalstadt_Arena_Text_KarlDefeat:
	.string "Asche zu Asche…$"

HalunaThermalstadt_Arena_Text_KarlPost:
	.string "Qurtel raucht mehr als jeder\n"
	.string "Schornstein hier.$"

HalunaThermalstadt_Arena_EventScript_LeaderWait::
	msgbox HalunaThermalstadt_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaThermalstadt_Arena_EventScript_LeaderBeaten::
	msgbox HalunaThermalstadt_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain KIANA ----
HalunaThermalstadt_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_LAVARIDGE_GYM, HalunaThermalstadt_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_COLE, HalunaThermalstadt_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_GERALD, HalunaThermalstadt_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_AXLE, HalunaThermalstadt_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_EventScript_CaptainKing
	msgbox HalunaThermalstadt_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_CaptainStart::
	msgbox HalunaThermalstadt_Arena_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_CaptainKing::
	msgbox HalunaThermalstadt_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_CaptainAfter::
	msgbox HalunaThermalstadt_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaThermalstadt_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_COLE, HalunaThermalstadt_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_GERALD, HalunaThermalstadt_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_AXLE, HalunaThermalstadt_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_EventScript_TotemWaitKing
	msgbox HalunaThermalstadt_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_SALAZZLE, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 0, 0, 0, 0, 1
	setwildbattle SPECIES_SALAZZLE, 27
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaThermalstadt_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_3
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaThermalstadt_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaThermalstadt_Arena_EventScript_LeaderDefeated
	end

HalunaThermalstadt_Arena_EventScript_TotemWait::
	msgbox HalunaThermalstadt_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_TotemWaitKing::
	msgbox HalunaThermalstadt_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_TotemStay::
	release
	end

HalunaThermalstadt_Arena_Text_Captain:
	.string "Willkommen! Ich bin Captain\n"
	.string "KIANA.\p"
	.string "Hier beginnt die INSELPRÜFUNG\n"
	.string "von Thermalstadt!\p"
	.string "Besiege zuerst die drei\n"
	.string "Glutwächter in dieser Halle.\p"
	.string "Dann fordere Inselkönig\n"
	.string "HELIOS heraus.\p"
	.string "Zum Schluss wartet am Altar das\n"
	.string "HERRSCHER-POKéMON!\p"
	.string "Inselkönig HELIOS ist heißer als\n"
	.string "jede Quelle in der Stadt.\p"
	.string "Wasser-, Boden- und Gestein-\n"
	.string "Attacken kühlen ihn ab!$"

HalunaThermalstadt_Arena_Text_CaptainKing:
	.string "Die drei Glutwächter\n"
	.string "sind geschlagen!\p"
	.string "Jetzt wartet Inselkönig HELIOS.\n"
	.string "Er kämpft mit sechs Pokémon\l"
	.string "und durchschaut jeden Trick!$"

HalunaThermalstadt_Arena_Text_CaptainAltar:
	.string "Du hast HELIOS besiegt!\p"
	.string "Jetzt fehlt nur noch das\n"
	.string "HERRSCHER-POKéMON am Altar.\p"
	.string "Pass auf: Eine Aura stärkt\n"
	.string "SP.VERT!\p"
	.string "Fliehen kannst du nicht!$"

HalunaThermalstadt_Arena_Text_CaptainAfter:
	.string "Unglaublich! Du hast HELIOS\n"
	.string "gelöscht!$"

HalunaThermalstadt_Arena_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Besiege zuerst die drei\n"
	.string "Glutwächter von Captain KIANA!$"

HalunaThermalstadt_Arena_Text_TotemWaitKing:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Das HERRSCHER-POKéMON erscheint\n"
	.string "erst, wenn HELIOS besiegt ist!$"

HalunaThermalstadt_Arena_Text_TotemAppears:
	.string "Giftiger Dampf steigt auf…\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

HalunaThermalstadt_Arena_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\n"
	.string "zurück.\p"
	.string "Die INSELPRÜFUNG von Thermalstadt\n"
	.string "ist bestanden!$"

HalunaThermalstadt_Arena_Text_LeaderWait:
	.string "Ich bin HELIOS, der Inselkönig\n"
	.string "von Thermalstadt.\p"
	.string "Besiege zuerst die drei\n"
	.string "Glutwächter von Captain\l"
	.string "KIANA. Dann kämpfen wir!$"

HalunaThermalstadt_Arena_Text_LeaderBeaten:
	.string "Stark! Doch deine Prüfung ist noch\n"
	.string "nicht vorbei.\p"
	.string "Am Altar wartet das\n"
	.string "HERRSCHER-POKéMON.\p"
	.string "Besiegst du es, gehört mein\n"
	.string "Siegel dir!$"
