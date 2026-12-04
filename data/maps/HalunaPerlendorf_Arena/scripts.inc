HalunaPerlendorf_Arena_MapScripts::
	.byte 0

HalunaPerlendorf_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_ANDREA, HalunaPerlendorf_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_CRISSY, HalunaPerlendorf_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_BRIANNA, HalunaPerlendorf_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_JUAN_1, HalunaPerlendorf_Arena_Text_LeaderIntro, HalunaPerlendorf_Arena_Text_LeaderDefeat, HalunaPerlendorf_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_SOOTOPOLIS_GYM, HalunaPerlendorf_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_WATER_PULSE, HalunaPerlendorf_Arena_EventScript_GiveTM
	msgbox HalunaPerlendorf_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_LeaderDefeated::
	message HalunaPerlendorf_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaPerlendorf_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_SOOTOPOLIS_GYM
	setflag FLAG_BADGE08_GET
	setvar VAR_0x8008, 8
	call Common_EventScript_SetGymTrainers
	goto HalunaPerlendorf_Arena_EventScript_GiveTM
	end

HalunaPerlendorf_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_CALM_MIND
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_WATER_PULSE
	msgbox HalunaPerlendorf_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_Amelie::
	trainerbattle_single TRAINER_ANDREA, HalunaPerlendorf_Arena_Text_AmelieIntro, HalunaPerlendorf_Arena_Text_AmelieDefeat
	msgbox HalunaPerlendorf_Arena_Text_AmeliePost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Arena_EventScript_Bella::
	trainerbattle_single TRAINER_CRISSY, HalunaPerlendorf_Arena_Text_BellaIntro, HalunaPerlendorf_Arena_Text_BellaDefeat
	msgbox HalunaPerlendorf_Arena_Text_BellaPost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Arena_EventScript_Clara::
	trainerbattle_single TRAINER_BRIANNA, HalunaPerlendorf_Arena_Text_ClaraIntro, HalunaPerlendorf_Arena_Text_ClaraDefeat
	msgbox HalunaPerlendorf_Arena_Text_ClaraPost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Arena_Text_LeaderIntro:
	.string "Willkommen, ich bin PERLA.\p"
	.string "Eine Perle wächst über viele\n"
	.string "Jahre in der Muschel, ganz still.\p"
	.string "So ist auch die Stärke meiner\n"
	.string "Pokémon gewachsen.\p"
	.string "Zeig mir, ob du bereit für die\n"
	.string "Gipfelliga bist!$"

HalunaPerlendorf_Arena_Text_LeaderDefeat:
	.string "Wie wunderschön… Du glänzt\n"
	.string "heller als jede Perle.$"

HalunaPerlendorf_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das PERLENSIEGEL\n"
	.string "von PERLA.$"

HalunaPerlendorf_Arena_Text_BadgeInfo:
	.string "Mit dem PERLENSIEGEL gehorcht\n"
	.string "dir jedes Pokémon bis zur Liga.\p"
	.string "Nimm das hier auch mit!$"

HalunaPerlendorf_Arena_Text_ExplainTM:
	.string "Das ist GEDANKENGUT. Es stärkt\n"
	.string "Spezial-Angriff und Spezial-\l"
	.string "Verteidigung.\p"
	.string "Mit allen acht Siegeln darfst du\n"
	.string "die Gipfelliga auf der\l"
	.string "Himmelsinsel herausfordern!$"

HalunaPerlendorf_Arena_Text_LeaderPostBattle:
	.string "Die Gipfelliga wartet. Ich glaube\n"
	.string "an dich!$"

HalunaPerlendorf_Arena_Text_AmelieIntro:
	.string "Riechst du das? Mein Parfum macht\n"
	.string "meine Pokémon unwiderstehlich!$"

HalunaPerlendorf_Arena_Text_AmelieDefeat:
	.string "Verduftet…$"

HalunaPerlendorf_Arena_Text_AmeliePost:
	.string "PERLA taucht jeden Morgen nach\n"
	.string "Perlen. Ganz ohne Tauchflasche!$"

HalunaPerlendorf_Arena_Text_BellaIntro:
	.string "Fee-Pokémon sind süß UND stark.\n"
	.string "Pass auf!$"

HalunaPerlendorf_Arena_Text_BellaDefeat:
	.string "Gar nicht süß, dieser Ausgang!$"

HalunaPerlendorf_Arena_Text_BellaPost:
	.string "Backel riecht nach frischem Brot.\n"
	.string "Ich bekomme immer Hunger.$"

HalunaPerlendorf_Arena_Text_ClaraIntro:
	.string "Unterschätz nie ein kleines\n"
	.string "Pokémon mit einem großen Hammer!$"

HalunaPerlendorf_Arena_Text_ClaraDefeat:
	.string "Daneben gehämmert!$"

HalunaPerlendorf_Arena_Text_ClaraPost:
	.string "PERLAs Granforgita hat den\n"
	.string "größten Hammer von allen.$"

HalunaPerlendorf_Arena_EventScript_LeaderWait::
	msgbox HalunaPerlendorf_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaPerlendorf_Arena_EventScript_LeaderBeaten::
	msgbox HalunaPerlendorf_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain LANI ----
HalunaPerlendorf_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_SOOTOPOLIS_GYM, HalunaPerlendorf_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_ANDREA, HalunaPerlendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_CRISSY, HalunaPerlendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_BRIANNA, HalunaPerlendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_JUAN_1, HalunaPerlendorf_Arena_EventScript_CaptainKing
	msgbox HalunaPerlendorf_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_CaptainStart::
	msgbox HalunaPerlendorf_Arena_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_CaptainKing::
	msgbox HalunaPerlendorf_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_CaptainAfter::
	msgbox HalunaPerlendorf_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaPerlendorf_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_ANDREA, HalunaPerlendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_CRISSY, HalunaPerlendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_BRIANNA, HalunaPerlendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_JUAN_1, HalunaPerlendorf_Arena_EventScript_TotemWaitKing
	msgbox HalunaPerlendorf_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_MIMIKYU, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 1, 1, 1, 0, 0
	setwildbattle SPECIES_MIMIKYU, 56
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaPerlendorf_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_8
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaPerlendorf_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaPerlendorf_Arena_EventScript_LeaderDefeated
	end

HalunaPerlendorf_Arena_EventScript_TotemWait::
	msgbox HalunaPerlendorf_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_TotemWaitKing::
	msgbox HalunaPerlendorf_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_TotemStay::
	release
	end

HalunaPerlendorf_Arena_Text_Captain:
	.string "Willkommen! Ich bin Captain\n"
	.string "LANI.\p"
	.string "Hier beginnt die INSELPRÜFUNG\n"
	.string "von Perlendorf!\p"
	.string "Besiege zuerst die drei\n"
	.string "Perlentaucher in dieser Halle.\p"
	.string "Dann fordere Inselkönigin\n"
	.string "PERLA heraus.\p"
	.string "Zum Schluss wartet am Altar das\n"
	.string "HERRSCHER-POKéMON!\p"
	.string "PERLA ist die stärkste Königin\n"
	.string "des Archipels. Ihre Fee-Pokémon\l"
	.string "sind zäher, als sie aussehen.\p"
	.string "Gift- und Stahl-Attacken helfen\n"
	.string "dir hier am meisten!$"

HalunaPerlendorf_Arena_Text_CaptainKing:
	.string "Die drei Perlentaucher\n"
	.string "sind geschlagen!\p"
	.string "Jetzt wartet Inselkönigin PERLA.\n"
	.string "Sie kämpft mit sechs Pokémon\l"
	.string "und durchschaut jeden Trick!$"

HalunaPerlendorf_Arena_Text_CaptainAltar:
	.string "Du hast PERLA besiegt!\p"
	.string "Jetzt fehlt nur noch das\n"
	.string "HERRSCHER-POKéMON am Altar.\p"
	.string "Pass auf: Eine Aura stärkt\n"
	.string "ANGR, VERT und INIT!\p"
	.string "Fliehen kannst du nicht!$"

HalunaPerlendorf_Arena_Text_CaptainAfter:
	.string "Alle acht Siegel! Jetzt wartet\n"
	.string "nur noch die Gipfelliga!$"

HalunaPerlendorf_Arena_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Besiege zuerst die drei\n"
	.string "Perlentaucher von Captain LANI!$"

HalunaPerlendorf_Arena_Text_TotemWaitKing:
	.string "Eine mächtige Aura liegt über dem\n"
	.string "Altar…\p"
	.string "Das HERRSCHER-POKéMON erscheint\n"
	.string "erst, wenn PERLA besiegt ist!$"

HalunaPerlendorf_Arena_Text_TotemAppears:
	.string "Ein Schatten huscht vorbei…\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

HalunaPerlendorf_Arena_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\n"
	.string "zurück.\p"
	.string "Die INSELPRÜFUNG von Perlendorf\n"
	.string "ist bestanden!$"

HalunaPerlendorf_Arena_Text_LeaderWait:
	.string "Ich bin PERLA, die Inselkönigin\n"
	.string "von Perlendorf.\p"
	.string "Besiege zuerst die drei\n"
	.string "Perlentaucher von Captain\l"
	.string "LANI. Dann kämpfen wir!$"

HalunaPerlendorf_Arena_Text_LeaderBeaten:
	.string "Stark! Doch deine Prüfung ist noch\n"
	.string "nicht vorbei.\p"
	.string "Am Altar wartet das\n"
	.string "HERRSCHER-POKéMON.\p"
	.string "Besiegst du es, gehört mein\n"
	.string "Siegel dir!$"
