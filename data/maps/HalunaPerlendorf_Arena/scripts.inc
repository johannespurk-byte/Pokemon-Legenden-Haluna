HalunaPerlendorf_Arena_MapScripts::
	.byte 0

HalunaPerlendorf_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_JUAN_1, HalunaPerlendorf_Arena_Text_LeaderIntro, HalunaPerlendorf_Arena_Text_LeaderDefeat, HalunaPerlendorf_Arena_EventScript_LeaderDefeated, NO_MUSIC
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

HalunaPerlendorf_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_SOOTOPOLIS_GYM, HalunaPerlendorf_Arena_EventScript_GuideAfter
	msgbox HalunaPerlendorf_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_GuideAfter::
	msgbox HalunaPerlendorf_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_Text_Guide:
	.string "Hey, angehender Champ!\p"
	.string "PERLA ist die stärkste Königin\n"
	.string "des Archipels. Ihre Fee-Pokémon\l"
	.string "sind zäher, als sie aussehen.\p"
	.string "Gift- und Stahl-Attacken helfen\n"
	.string "dir hier am meisten!$"

HalunaPerlendorf_Arena_Text_GuideAfter:
	.string "Alle acht Siegel! Jetzt wartet\n"
	.string "nur noch die Gipfelliga!$"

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
