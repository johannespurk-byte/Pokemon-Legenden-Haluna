HalunaMuschelbucht_Strandlabor_MapScripts::
	.byte 0

HalunaMuschelbucht_Strandlabor_EventScript_Professor::
	lock
	faceplayer
	goto_if_set FLAG_HALUNA_RECEIVED_STARTER, HalunaMuschelbucht_Strandlabor_EventScript_ProfessorAfter
	msgbox HalunaMuschelbucht_Strandlabor_Text_Intro, MSGBOX_DEFAULT
HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter::
	message HalunaMuschelbucht_Strandlabor_Text_WhichRegion
	waitmessage
	dynmultichoice 0, 0, TRUE, 5, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Region0, HalunaMuschelbucht_Strandlabor_Text_Region1, HalunaMuschelbucht_Strandlabor_Text_Region2, HalunaMuschelbucht_Strandlabor_Text_Region3, HalunaMuschelbucht_Strandlabor_Text_Region4, HalunaMuschelbucht_Strandlabor_Text_Region5, HalunaMuschelbucht_Strandlabor_Text_Region6, HalunaMuschelbucht_Strandlabor_Text_Region7, HalunaMuschelbucht_Strandlabor_Text_Region8, HalunaMuschelbucht_Strandlabor_Text_Region9, HalunaMuschelbucht_Strandlabor_Text_Region10
	copyvar VAR_HALUNA_STARTER_REGION, VAR_RESULT
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Region0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Region1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Region2
	case 3, HalunaMuschelbucht_Strandlabor_EventScript_Region3
	case 4, HalunaMuschelbucht_Strandlabor_EventScript_Region4
	case 5, HalunaMuschelbucht_Strandlabor_EventScript_Region5
	case 6, HalunaMuschelbucht_Strandlabor_EventScript_Region6
	case 7, HalunaMuschelbucht_Strandlabor_EventScript_Region7
	case 8, HalunaMuschelbucht_Strandlabor_EventScript_Region8
	case 9, HalunaMuschelbucht_Strandlabor_EventScript_Region9
	case 10, HalunaMuschelbucht_Strandlabor_EventScript_Region10
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region0::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon0_0, HalunaMuschelbucht_Strandlabor_Text_Mon0_1, HalunaMuschelbucht_Strandlabor_Text_Mon0_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give0_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give0_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give0_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give0_0::
	givemon SPECIES_ROWLET, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give0_1::
	givemon SPECIES_LITTEN, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give0_2::
	givemon SPECIES_POPPLIO, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region1::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon1_0, HalunaMuschelbucht_Strandlabor_Text_Mon1_1, HalunaMuschelbucht_Strandlabor_Text_Mon1_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give1_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give1_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give1_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give1_0::
	givemon SPECIES_BULBASAUR, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give1_1::
	givemon SPECIES_CHARMANDER, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give1_2::
	givemon SPECIES_SQUIRTLE, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region2::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon2_0, HalunaMuschelbucht_Strandlabor_Text_Mon2_1, HalunaMuschelbucht_Strandlabor_Text_Mon2_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give2_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give2_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give2_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give2_0::
	givemon SPECIES_CHIKORITA, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give2_1::
	givemon SPECIES_CYNDAQUIL, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give2_2::
	givemon SPECIES_TOTODILE, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region3::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon3_0, HalunaMuschelbucht_Strandlabor_Text_Mon3_1, HalunaMuschelbucht_Strandlabor_Text_Mon3_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give3_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give3_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give3_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give3_0::
	givemon SPECIES_TREECKO, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give3_1::
	givemon SPECIES_TORCHIC, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give3_2::
	givemon SPECIES_MUDKIP, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region4::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon4_0, HalunaMuschelbucht_Strandlabor_Text_Mon4_1, HalunaMuschelbucht_Strandlabor_Text_Mon4_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give4_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give4_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give4_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give4_0::
	givemon SPECIES_TURTWIG, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give4_1::
	givemon SPECIES_CHIMCHAR, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give4_2::
	givemon SPECIES_PIPLUP, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region5::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon5_0, HalunaMuschelbucht_Strandlabor_Text_Mon5_1, HalunaMuschelbucht_Strandlabor_Text_Mon5_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give5_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give5_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give5_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give5_0::
	givemon SPECIES_SNIVY, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give5_1::
	givemon SPECIES_TEPIG, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give5_2::
	givemon SPECIES_OSHAWOTT, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region6::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon6_0, HalunaMuschelbucht_Strandlabor_Text_Mon6_1, HalunaMuschelbucht_Strandlabor_Text_Mon6_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give6_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give6_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give6_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give6_0::
	givemon SPECIES_CHESPIN, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give6_1::
	givemon SPECIES_FENNEKIN, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give6_2::
	givemon SPECIES_FROAKIE, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region7::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon7_0, HalunaMuschelbucht_Strandlabor_Text_Mon7_1, HalunaMuschelbucht_Strandlabor_Text_Mon7_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give7_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give7_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give7_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give7_0::
	givemon SPECIES_GROOKEY, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give7_1::
	givemon SPECIES_SCORBUNNY, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give7_2::
	givemon SPECIES_SOBBLE, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region8::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon8_0, HalunaMuschelbucht_Strandlabor_Text_Mon8_1, HalunaMuschelbucht_Strandlabor_Text_Mon8_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give8_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give8_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give8_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give8_0::
	givemon SPECIES_SPRIGATITO, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give8_1::
	givemon SPECIES_FUECOCO, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give8_2::
	givemon SPECIES_QUAXLY, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region9::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon9_0, HalunaMuschelbucht_Strandlabor_Text_Mon9_1, HalunaMuschelbucht_Strandlabor_Text_Mon9_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give9_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give9_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give9_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give9_0::
	givemon SPECIES_PIKACHU, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give9_1::
	givemon SPECIES_EEVEE, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give9_2::
	givemon SPECIES_VULPIX_ALOLA, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Region10::
	message HalunaMuschelbucht_Strandlabor_Text_Which
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Mon10_0, HalunaMuschelbucht_Strandlabor_Text_Mon10_1, HalunaMuschelbucht_Strandlabor_Text_Mon10_2
	switch VAR_RESULT
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_Give10_0
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_Give10_1
	case 2, HalunaMuschelbucht_Strandlabor_EventScript_Give10_2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ChooseStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give10_0::
	givemon SPECIES_KOKOLU, 5
	setvar VAR_HALUNA_STARTER, 0
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give10_1::
	givemon SPECIES_FUNKINI, 5
	setvar VAR_HALUNA_STARTER, 1
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_EventScript_Give10_2::
	givemon SPECIES_MUSCHLI, 5
	setvar VAR_HALUNA_STARTER, 2
	goto HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter

HalunaMuschelbucht_Strandlabor_Text_WhichRegion:
	.string "Which region should your partner come\n"
	.string "from?$"

HalunaMuschelbucht_Strandlabor_Text_Region0:
	.string "ALOLA$"

HalunaMuschelbucht_Strandlabor_Text_Mon0_0:
	.string "ROWLET$"

HalunaMuschelbucht_Strandlabor_Text_Mon0_1:
	.string "LITTEN$"

HalunaMuschelbucht_Strandlabor_Text_Mon0_2:
	.string "POPPLIO$"

HalunaMuschelbucht_Strandlabor_Text_Region1:
	.string "KANTO$"

HalunaMuschelbucht_Strandlabor_Text_Mon1_0:
	.string "BULBASAUR$"

HalunaMuschelbucht_Strandlabor_Text_Mon1_1:
	.string "CHARMANDER$"

HalunaMuschelbucht_Strandlabor_Text_Mon1_2:
	.string "SQUIRTLE$"

HalunaMuschelbucht_Strandlabor_Text_Region2:
	.string "JOHTO$"

HalunaMuschelbucht_Strandlabor_Text_Mon2_0:
	.string "CHIKORITA$"

HalunaMuschelbucht_Strandlabor_Text_Mon2_1:
	.string "CYNDAQUIL$"

HalunaMuschelbucht_Strandlabor_Text_Mon2_2:
	.string "TOTODILE$"

HalunaMuschelbucht_Strandlabor_Text_Region3:
	.string "HOENN$"

HalunaMuschelbucht_Strandlabor_Text_Mon3_0:
	.string "TREECKO$"

HalunaMuschelbucht_Strandlabor_Text_Mon3_1:
	.string "TORCHIC$"

HalunaMuschelbucht_Strandlabor_Text_Mon3_2:
	.string "MUDKIP$"

HalunaMuschelbucht_Strandlabor_Text_Region4:
	.string "SINNOH$"

HalunaMuschelbucht_Strandlabor_Text_Mon4_0:
	.string "TURTWIG$"

HalunaMuschelbucht_Strandlabor_Text_Mon4_1:
	.string "CHIMCHAR$"

HalunaMuschelbucht_Strandlabor_Text_Mon4_2:
	.string "PIPLUP$"

HalunaMuschelbucht_Strandlabor_Text_Region5:
	.string "UNOVA$"

HalunaMuschelbucht_Strandlabor_Text_Mon5_0:
	.string "SNIVY$"

HalunaMuschelbucht_Strandlabor_Text_Mon5_1:
	.string "TEPIG$"

HalunaMuschelbucht_Strandlabor_Text_Mon5_2:
	.string "OSHAWOTT$"

HalunaMuschelbucht_Strandlabor_Text_Region6:
	.string "KALOS$"

HalunaMuschelbucht_Strandlabor_Text_Mon6_0:
	.string "CHESPIN$"

HalunaMuschelbucht_Strandlabor_Text_Mon6_1:
	.string "FENNEKIN$"

HalunaMuschelbucht_Strandlabor_Text_Mon6_2:
	.string "FROAKIE$"

HalunaMuschelbucht_Strandlabor_Text_Region7:
	.string "GALAR$"

HalunaMuschelbucht_Strandlabor_Text_Mon7_0:
	.string "GROOKEY$"

HalunaMuschelbucht_Strandlabor_Text_Mon7_1:
	.string "SCORBUNNY$"

HalunaMuschelbucht_Strandlabor_Text_Mon7_2:
	.string "SOBBLE$"

HalunaMuschelbucht_Strandlabor_Text_Region8:
	.string "PALDEA$"

HalunaMuschelbucht_Strandlabor_Text_Mon8_0:
	.string "SPRIGATITO$"

HalunaMuschelbucht_Strandlabor_Text_Mon8_1:
	.string "FUECOCO$"

HalunaMuschelbucht_Strandlabor_Text_Mon8_2:
	.string "QUAXLY$"

HalunaMuschelbucht_Strandlabor_Text_Region9:
	.string "PARTNER$"

HalunaMuschelbucht_Strandlabor_Text_Mon9_0:
	.string "PIKACHU$"

HalunaMuschelbucht_Strandlabor_Text_Mon9_1:
	.string "EEVEE$"

HalunaMuschelbucht_Strandlabor_Text_Mon9_2:
	.string "ALOLAN VULPIX$"

HalunaMuschelbucht_Strandlabor_Text_Region10:
	.string "HALUNA$"

HalunaMuschelbucht_Strandlabor_Text_Mon10_0:
	.string "KOKOLU$"

HalunaMuschelbucht_Strandlabor_Text_Mon10_1:
	.string "FUNKINI$"

HalunaMuschelbucht_Strandlabor_Text_Mon10_2:
	.string "MUSCHLI$"

HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter::
	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaMuschelbucht_Strandlabor_Text_Received, MSGBOX_DEFAULT
	waitfanfare
	setflag FLAG_HALUNA_RECEIVED_STARTER
	setflag FLAG_SYS_POKEMON_GET
	setflag FLAG_SYS_POKEDEX_GET
	setflag FLAG_ADVENTURE_STARTED
	setflag FLAG_SYS_B_DASH
	setvar VAR_HALUNA_STORY, 1
	msgbox HalunaMuschelbucht_Strandlabor_Text_Gifts, MSGBOX_DEFAULT
	special EnableNationalPokedex
	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaMuschelbucht_Strandlabor_Text_NationalDex, MSGBOX_DEFAULT
	waitfanfare
	setflag FLAG_HALUNA_DEXNAV_GET
	setflag FLAG_HALUNA_DEXNAV_DETECTOR
	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaMuschelbucht_Strandlabor_Text_DexNav, MSGBOX_DEFAULT
	waitfanfare
	giveitem ITEM_POKE_BALL, 5
	msgbox HalunaMuschelbucht_Strandlabor_Text_QuickBalls, MSGBOX_DEFAULT
	giveitem ITEM_QUICK_BALL, 20
	msgbox HalunaMuschelbucht_Strandlabor_Text_PokeVial, MSGBOX_DEFAULT
	setvar VAR_HALUNA_VIAL_CHARGES, POKE_VIAL_CHARGES
	giveitem ITEM_POKE_VIAL
	msgbox HalunaMuschelbucht_Strandlabor_Text_IslandPad, MSGBOX_DEFAULT
	call Common_EventScript_HalunaGetIslandPad
	msgbox HalunaMuschelbucht_Strandlabor_Text_ShinyCharm, MSGBOX_DEFAULT
	giveitem ITEM_SHINY_CHARM
	call HalunaMuschelbucht_Strandlabor_EventScript_GiveExpShare
	msgbox HalunaMuschelbucht_Strandlabor_Text_GoodLuck, MSGBOX_DEFAULT
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalBattle
	end

@ The professor hands Jonah the starter with the type advantage from the same region
@ (src/haluna_starters.c swaps his Alola starter line for that region's line), then he battles right away.
@ An early-rival battle: losing does not black out.
HalunaMuschelbucht_Strandlabor_EventScript_RivalBattle::
	special HalunaStarters_GetRivalSpecies
	bufferspeciesname STR_VAR_1, VAR_RESULT
	applymovement 1, Common_Movement_FaceLeft
	waitmovement 0
	msgbox HalunaMuschelbucht_Strandlabor_Text_RivalTurn, MSGBOX_DEFAULT
	playfanfare MUS_OBTAIN_ITEM
	message HalunaMuschelbucht_Strandlabor_Text_RivalReceived
	waitmessage
	waitfanfare
	applymovement 1, Common_Movement_FaceDown
	waitmovement 0
	msgbox HalunaMuschelbucht_Strandlabor_Text_RivalChallenge, MSGBOX_DEFAULT
	switch VAR_HALUNA_STARTER
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_RivalFire
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_RivalWater
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalGrass

HalunaMuschelbucht_Strandlabor_EventScript_RivalFire::
	trainerbattle_earlyrival TRAINER_BRENDAN_ROUTE_103_TORCHIC, 1, HalunaMuschelbucht_Strandlabor_Text_RivalDefeat, HalunaMuschelbucht_Strandlabor_Text_RivalVictory
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalAfterBattle

HalunaMuschelbucht_Strandlabor_EventScript_RivalWater::
	trainerbattle_earlyrival TRAINER_BRENDAN_ROUTE_103_MUDKIP, 1, HalunaMuschelbucht_Strandlabor_Text_RivalDefeat, HalunaMuschelbucht_Strandlabor_Text_RivalVictory
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalAfterBattle

HalunaMuschelbucht_Strandlabor_EventScript_RivalGrass::
	trainerbattle_earlyrival TRAINER_BRENDAN_ROUTE_103_TREECKO, 1, HalunaMuschelbucht_Strandlabor_Text_RivalDefeat, HalunaMuschelbucht_Strandlabor_Text_RivalVictory
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalAfterBattle

HalunaMuschelbucht_Strandlabor_EventScript_RivalAfterBattle::
	msgbox HalunaMuschelbucht_Strandlabor_Text_RivalAfter, MSGBOX_DEFAULT
	setvar VAR_HALUNA_STORY, 2
	release
	end

HalunaMuschelbucht_Strandlabor_EventScript_Rival::
	lock
	faceplayer
	goto_if_set FLAG_HALUNA_RECEIVED_STARTER, HalunaMuschelbucht_Strandlabor_EventScript_RivalLater
	msgbox HalunaMuschelbucht_Strandlabor_Text_RivalWaiting, MSGBOX_DEFAULT
	release
	end

HalunaMuschelbucht_Strandlabor_EventScript_RivalLater::
	msgbox HalunaMuschelbucht_Strandlabor_Text_RivalLater, MSGBOX_DEFAULT
	release
	end

@ also for saves from before the Exp. Share was a present
HalunaMuschelbucht_Strandlabor_EventScript_GiveExpShare::
	checkitem ITEM_EXP_SHARE
	goto_if_eq VAR_RESULT, TRUE, HalunaMuschelbucht_Strandlabor_EventScript_GiveExpShareEnd
	msgbox HalunaMuschelbucht_Strandlabor_Text_ExpShare, MSGBOX_DEFAULT
	giveitem ITEM_EXP_SHARE
	setflag FLAG_HALUNA_EXP_SHARE
HalunaMuschelbucht_Strandlabor_EventScript_GiveExpShareEnd::
	return

HalunaMuschelbucht_Strandlabor_EventScript_ProfessorAfter::
	call HalunaMuschelbucht_Strandlabor_EventScript_GiveExpShare
	msgbox HalunaMuschelbucht_Strandlabor_Text_After, MSGBOX_DEFAULT
	goto HalunaDexGoals_EventScript_Professor   @ catch goals (tools/haluna_dexgoals/dexgoals.py)

HalunaMuschelbucht_Strandlabor_EventScript_Aide::
	msgbox HalunaMuschelbucht_Strandlabor_Text_Aide, MSGBOX_NPC
	end

HalunaMuschelbucht_Strandlabor_Text_Intro:
	.string "Ah, there you are! I'm Professor\n"
	.string "Marino, and I study the Pokémon of the\l"
	.string "Haluna Archipelago.\p"
	.string "Every journey across the five islands\n"
	.string "begins with a partner.\l"
	.string "Pick one!$"

HalunaMuschelbucht_Strandlabor_Text_Which:
	.string "Which Pokémon will you choose?$"

HalunaMuschelbucht_Strandlabor_Text_Received:
	.string "{PLAYER} received a Pokémon!$"

HalunaMuschelbucht_Strandlabor_Text_Gifts:
	.string "Take this POKéDEX and a few POKé\n"
	.string "BALLS, too. With them you can catch\l"
	.string "wild Pokémon!$"

HalunaMuschelbucht_Strandlabor_Text_NationalDex:
	.string "I've already set your POKéDEX to\n"
	.string "NATIONAL MODE.\p"
	.string "Pokémon from every region of the world\n"
	.string "live on Haluna!$"

HalunaMuschelbucht_Strandlabor_Text_DexNav:
	.string "{PLAYER} received the DEXNAV!\p"
	.string "With the DEXNAV in the menu, you can\n"
	.string "see which Pokémon live nearby.\p"
	.string "Pick one and press R to track it down in\n"
	.string "the tall grass!$"

HalunaMuschelbucht_Strandlabor_Text_QuickBalls:
	.string "And since the Pokémon on Haluna are so\n"
	.string "nimble, you also get 20 QUICK BALLS!\p"
	.string "Throw them right at the start of a\n"
	.string "battle. That's when they work best!$"

HalunaMuschelbucht_Strandlabor_Text_PokeVial:
	.string "This POKé VIAL heals your whole team,\n"
	.string "wherever you are!\p"
	.string "It has three charges. It refills at\n"
	.string "every POKéMON CENTER.$"

HalunaMuschelbucht_Strandlabor_Text_IslandPad:
	.string "And this is the ISLAND PAD. A ROTOM\n"
	.string "moved in and refuses to leave!\p"
	.string "The POKéMON you meet on your journey\n"
	.string "will lend you their help through it.$"

HalunaMuschelbucht_Strandlabor_Text_ShinyCharm:
	.string "And this is the SHINY CHARM.\p"
	.string "With it, you'll meet shiny Pokémon more\n"
	.string "often. Take good care of it!$"

HalunaMuschelbucht_Strandlabor_Text_ExpShare:
	.string "Here, take the EXP. SHARE, too.\p"
	.string "It is switched on: your whole team\n"
	.string "gains Exp. Points in every battle.\p"
	.string "Use it in the BAG to switch it off\n"
	.string "or on again.$"

HalunaMuschelbucht_Strandlabor_Text_GoodLuck:
	.string "Pokémon roam freely here. Some flee,\n"
	.string "others attack.\p"
	.string "Take Route 1 to Palmgrove. Good luck,\n"
	.string "{PLAYER}!$"

HalunaMuschelbucht_Strandlabor_Text_After:
	.string "How's your partner doing? Feel free to\n"
	.string "explore all of Coral Isle!$"

HalunaMuschelbucht_Strandlabor_Text_RivalWaiting:
	.string "JONAH: Hey, {PLAYER}! I'm here to get my\n"
	.string "first Pokémon too. You can choose\l"
	.string "first!$"

HalunaMuschelbucht_Strandlabor_Text_RivalTurn:
	.string "And now you, JONAH. This one is good\n"
	.string "against {PLAYER}'s partner.\l"
	.string "Take good care of it!$"

HalunaMuschelbucht_Strandlabor_Text_RivalReceived:
	.string "JONAH received {STR_VAR_1}!$"

HalunaMuschelbucht_Strandlabor_Text_RivalChallenge:
	.string "JONAH: Thank you, Professor!\p"
	.string "{STR_VAR_1} and I are a team now.\n"
	.string "{PLAYER}, let's find out right now\l"
	.string "who's the better Trainer!$"

HalunaMuschelbucht_Strandlabor_Text_RivalDefeat:
	.string "Wow, you're really good!$"

HalunaMuschelbucht_Strandlabor_Text_RivalVictory:
	.string "Ha! I won this time!$"

HalunaMuschelbucht_Strandlabor_Text_RivalAfter:
	.string "JONAH: That was an awesome first\n"
	.string "battle!\p"
	.string "I want to travel all the islands and\n"
	.string "beat the Summit League. See you on the\l"
	.string "road, {PLAYER}!$"

HalunaMuschelbucht_Strandlabor_Text_RivalLater:
	.string "JONAH: I'm going to train here in the\n"
	.string "lab a bit longer. Go on ahead!$"

HalunaMuschelbucht_Strandlabor_Text_Aide:
	.string "On these islands, wild Pokémon roam\n"
	.string "freely. You can see them before you\l"
	.string "battle!$"
