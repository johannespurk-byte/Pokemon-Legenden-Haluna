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
	dynmultichoice 0, 0, TRUE, 5, 0, DYN_MULTICHOICE_CB_NONE, HalunaMuschelbucht_Strandlabor_Text_Region0, HalunaMuschelbucht_Strandlabor_Text_Region1, HalunaMuschelbucht_Strandlabor_Text_Region2, HalunaMuschelbucht_Strandlabor_Text_Region3, HalunaMuschelbucht_Strandlabor_Text_Region4, HalunaMuschelbucht_Strandlabor_Text_Region5, HalunaMuschelbucht_Strandlabor_Text_Region6, HalunaMuschelbucht_Strandlabor_Text_Region7, HalunaMuschelbucht_Strandlabor_Text_Region8, HalunaMuschelbucht_Strandlabor_Text_Region9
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

HalunaMuschelbucht_Strandlabor_Text_WhichRegion:
	.string "Aus welcher Region soll dein\n"
	.string "Partner stammen?$"

HalunaMuschelbucht_Strandlabor_Text_Region0:
	.string "ALOLA$"

HalunaMuschelbucht_Strandlabor_Text_Mon0_0:
	.string "BAUZ$"

HalunaMuschelbucht_Strandlabor_Text_Mon0_1:
	.string "FLAMIAU$"

HalunaMuschelbucht_Strandlabor_Text_Mon0_2:
	.string "ROBBALL$"

HalunaMuschelbucht_Strandlabor_Text_Region1:
	.string "KANTO$"

HalunaMuschelbucht_Strandlabor_Text_Mon1_0:
	.string "BISASAM$"

HalunaMuschelbucht_Strandlabor_Text_Mon1_1:
	.string "GLUMANDA$"

HalunaMuschelbucht_Strandlabor_Text_Mon1_2:
	.string "SCHIGGY$"

HalunaMuschelbucht_Strandlabor_Text_Region2:
	.string "JOHTO$"

HalunaMuschelbucht_Strandlabor_Text_Mon2_0:
	.string "ENDIVIE$"

HalunaMuschelbucht_Strandlabor_Text_Mon2_1:
	.string "FEURIGEL$"

HalunaMuschelbucht_Strandlabor_Text_Mon2_2:
	.string "KARNIMANI$"

HalunaMuschelbucht_Strandlabor_Text_Region3:
	.string "HOENN$"

HalunaMuschelbucht_Strandlabor_Text_Mon3_0:
	.string "GECKARBOR$"

HalunaMuschelbucht_Strandlabor_Text_Mon3_1:
	.string "FLEMMLI$"

HalunaMuschelbucht_Strandlabor_Text_Mon3_2:
	.string "HYDROPI$"

HalunaMuschelbucht_Strandlabor_Text_Region4:
	.string "SINNOH$"

HalunaMuschelbucht_Strandlabor_Text_Mon4_0:
	.string "CHELAST$"

HalunaMuschelbucht_Strandlabor_Text_Mon4_1:
	.string "PANFLAM$"

HalunaMuschelbucht_Strandlabor_Text_Mon4_2:
	.string "PLINFA$"

HalunaMuschelbucht_Strandlabor_Text_Region5:
	.string "EINALL$"

HalunaMuschelbucht_Strandlabor_Text_Mon5_0:
	.string "SERPIFEU$"

HalunaMuschelbucht_Strandlabor_Text_Mon5_1:
	.string "FLOINK$"

HalunaMuschelbucht_Strandlabor_Text_Mon5_2:
	.string "OTTARO$"

HalunaMuschelbucht_Strandlabor_Text_Region6:
	.string "KALOS$"

HalunaMuschelbucht_Strandlabor_Text_Mon6_0:
	.string "IGAMARO$"

HalunaMuschelbucht_Strandlabor_Text_Mon6_1:
	.string "FYNX$"

HalunaMuschelbucht_Strandlabor_Text_Mon6_2:
	.string "FROXY$"

HalunaMuschelbucht_Strandlabor_Text_Region7:
	.string "GALAR$"

HalunaMuschelbucht_Strandlabor_Text_Mon7_0:
	.string "CHIMPEP$"

HalunaMuschelbucht_Strandlabor_Text_Mon7_1:
	.string "HOPPLO$"

HalunaMuschelbucht_Strandlabor_Text_Mon7_2:
	.string "MEMMEON$"

HalunaMuschelbucht_Strandlabor_Text_Region8:
	.string "PALDEA$"

HalunaMuschelbucht_Strandlabor_Text_Mon8_0:
	.string "FELORI$"

HalunaMuschelbucht_Strandlabor_Text_Mon8_1:
	.string "KROKEL$"

HalunaMuschelbucht_Strandlabor_Text_Mon8_2:
	.string "KWAKS$"

HalunaMuschelbucht_Strandlabor_Text_Region9:
	.string "PARTNER$"

HalunaMuschelbucht_Strandlabor_Text_Mon9_0:
	.string "PIKACHU$"

HalunaMuschelbucht_Strandlabor_Text_Mon9_1:
	.string "EVOLI$"

HalunaMuschelbucht_Strandlabor_Text_Mon9_2:
	.string "ALOLA-VULPIX$"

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
	msgbox HalunaMuschelbucht_Strandlabor_Text_ShinyCharm, MSGBOX_DEFAULT
	giveitem ITEM_SHINY_CHARM
	msgbox HalunaMuschelbucht_Strandlabor_Text_GoodLuck, MSGBOX_DEFAULT
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalBattle
	end

@ Jonah takes the Alola starter with the type advantage and battles right away.
@ An early-rival battle: losing does not black out.
HalunaMuschelbucht_Strandlabor_EventScript_RivalBattle::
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

HalunaMuschelbucht_Strandlabor_EventScript_ProfessorAfter::
	msgbox HalunaMuschelbucht_Strandlabor_Text_After, MSGBOX_DEFAULT
	release
	end

HalunaMuschelbucht_Strandlabor_EventScript_Aide::
	msgbox HalunaMuschelbucht_Strandlabor_Text_Aide, MSGBOX_NPC
	end

HalunaMuschelbucht_Strandlabor_Text_Intro:
	.string "Ah, da bist du ja! Ich bin Professor\n"
	.string "Marino und erforsche die Pokémon\l"
	.string "des Haluna-Archipels.\p"
	.string "Jede Reise auf den fünf Inseln\n"
	.string "beginnt mit einem Partner.\l"
	.string "Such dir einen aus!$"

HalunaMuschelbucht_Strandlabor_Text_Which:
	.string "Welches Pokémon wählst du?$"

HalunaMuschelbucht_Strandlabor_Text_Received:
	.string "{PLAYER} hat ein Pokémon erhalten!$"

HalunaMuschelbucht_Strandlabor_Text_Gifts:
	.string "Nimm auch diesen POKéDEX und ein\n"
	.string "paar POKéBÄLLE mit. Damit kannst du\l"
	.string "die wilden Pokémon fangen!$"

HalunaMuschelbucht_Strandlabor_Text_NationalDex:
	.string "Ich habe deinen POKéDEX gleich auf\n"
	.string "den NATIONALEN MODUS gestellt.\p"
	.string "Auf Haluna leben Pokémon aus allen\n"
	.string "Regionen der Welt!$"

HalunaMuschelbucht_Strandlabor_Text_DexNav:
	.string "{PLAYER} hat den DEXNAV erhalten!\p"
	.string "Mit dem DEXNAV im Menü siehst du,\n"
	.string "welche Pokémon hier leben.\p"
	.string "Wähle eins aus und drücke R, dann\n"
	.string "spürst du es im hohen Gras auf!$"

HalunaMuschelbucht_Strandlabor_Text_QuickBalls:
	.string "Und weil die Pokémon auf Haluna\n"
	.string "so flink sind, bekommst du noch\l"
	.string "20 FLOTTBÄLLE dazu!\p"
	.string "Wirf sie gleich zu Beginn eines\n"
	.string "Kampfes, dann wirken sie am besten!$"

HalunaMuschelbucht_Strandlabor_Text_PokeVial:
	.string "Diese POKé-PHIOLE heilt dein ganzes\n"
	.string "Team, wo immer du bist!\p"
	.string "Sie hat drei Ladungen. In jedem\n"
	.string "POKéMON-CENTER füllt sie sich wieder.$"

HalunaMuschelbucht_Strandlabor_Text_ShinyCharm:
	.string "Und das hier ist der SCHILLERPIN.\p"
	.string "Mit ihm triffst du öfter auf\n"
	.string "schillernde Pokémon. Pass gut\l"
	.string "darauf auf!$"

HalunaMuschelbucht_Strandlabor_Text_GoodLuck:
	.string "Die Pokémon laufen hier frei herum.\n"
	.string "Manche fliehen, andere greifen an.\p"
	.string "Geh über Route 1 nach Palmenhain.\n"
	.string "Viel Glück, {PLAYER}!$"

HalunaMuschelbucht_Strandlabor_Text_After:
	.string "Wie geht es deinem Partner?\n"
	.string "Erkunde ruhig die ganze Korallinsel!$"

HalunaMuschelbucht_Strandlabor_Text_RivalWaiting:
	.string "JONAH: Hey, {PLAYER}! Ich bin auch\n"
	.string "hier, um mein erstes Pokémon zu\l"
	.string "holen. Du darfst zuerst wählen!$"

HalunaMuschelbucht_Strandlabor_Text_RivalChallenge:
	.string "JONAH: Super Wahl, {PLAYER}!\p"
	.string "Dann nehme ich eins von Professor\n"
	.string "Marinos Alola-Pokémon. Und zwar\l"
	.string "das, das gegen deins gut ist!\p"
	.string "Lass uns gleich testen, wer der\n"
	.string "bessere Trainer ist!$"

HalunaMuschelbucht_Strandlabor_Text_RivalDefeat:
	.string "Wow, du bist ja echt gut!$"

HalunaMuschelbucht_Strandlabor_Text_RivalVictory:
	.string "Ha! Diesmal habe ich gewonnen!$"

HalunaMuschelbucht_Strandlabor_Text_RivalAfter:
	.string "JONAH: Das war ein toller erster\n"
	.string "Kampf!\p"
	.string "Ich will alle Inseln bereisen und\n"
	.string "die Gipfelliga besiegen.\l"
	.string "Wir sehen uns unterwegs, {PLAYER}!$"

HalunaMuschelbucht_Strandlabor_Text_RivalLater:
	.string "JONAH: Ich trainiere noch ein\n"
	.string "bisschen hier im Labor. Geh ruhig\l"
	.string "schon vor!$"

HalunaMuschelbucht_Strandlabor_Text_Aide:
	.string "Auf diesen Inseln laufen wilde\n"
	.string "Pokémon frei herum. Man sieht sie,\l"
	.string "bevor man kämpft!$"
