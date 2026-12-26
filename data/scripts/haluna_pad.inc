@ Pokemon Legenden Haluna: ISLAND PAD and ride Pokemon (see src/haluna_pad.c)

@ VAR_0x8004 = HALUNA_RIDE_*: registers the ride in the pad, with fanfare and Rotom's comment.
Common_EventScript_HalunaRegisterRide::
	special HalunaRide_Register
	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaPad_Text_RideRegistered, MSGBOX_DEFAULT
	waitfanfare
	msgbox gStringVar4, MSGBOX_DEFAULT
	return

@ The professor hands over the pad; Rotom introduces itself.
Common_EventScript_HalunaGetIslandPad::
	giveitem ITEM_ISLAND_PAD
	msgbox HalunaPad_Text_RotomHello, MSGBOX_DEFAULT
	return

@ Hariyama from the pad
EventScript_HalunaPadStrength::
	lockall
	setfieldeffectargument 0, HALUNA_RIDE_SLOT
	setfieldeffectargument 3, FALSE
	dofieldeffect FLDEFF_FIELD_MOVE_SHOW_MON_INIT
	waitfieldeffect FLDEFF_FIELD_MOVE_SHOW_MON   @ this effect never resumes a waitstate
	setflag FLAG_SYS_USE_STRENGTH
	msgbox HalunaPad_Text_Strength, MSGBOX_DEFAULT
	releaseall
	end

@ Rayquaza from the pad: up to the isles in the clouds...
EventScript_HalunaPadSkyUp::
	lockall
	call EventScript_HalunaPadSkyMon
	warp MAP_HALUNA_WOLKENINSELN, 23, 39
	waitstate
	releaseall
	end

@ ... and back down to the Himmelspfad
EventScript_HalunaPadSkyDown::
	lockall
	call EventScript_HalunaPadSkyMon
	warp MAP_HALUNA_HIMMELSPFAD, 16, 3
	waitstate
	releaseall
	end

EventScript_HalunaPadSkyMon:
	setfieldeffectargument 0, HALUNA_RIDE_SLOT
	setfieldeffectargument 3, FALSE
	dofieldeffect FLDEFF_FIELD_MOVE_SHOW_MON_INIT
	waitfieldeffect FLDEFF_FIELD_MOVE_SHOW_MON   @ this effect never resumes a waitstate
	playmoncry SPECIES_RAYQUAZA, CRY_MODE_NORMAL
	waitmoncry
	return

HalunaPad_Text_RideRegistered:
	.string "{STR_VAR_1} was added to the\n"
	.string "ISLAND PAD!$"

HalunaPad_Text_RotomHello:
	.string "ROTOM: Bzzt! Hello, hello! I'm ISLAND\n"
	.string "ROTOM, I live in this pad!\p"
	.string "Your ride POKéMON will show up here\n"
	.string "as apps. No HMs needed, bzzt!\p"
	.string "MIGHTYENA is already here: it sniffs\n"
	.string "out hidden items for you.\p"
	.string "Open me from the BAG, or register me\n"
	.string "for SELECT. Let's go!$"

HalunaPad_Text_Strength:
	.string "HARIYAMA is ready to push heavy\n"
	.string "boulders around!$"
