@ Haluna: after the grand trial every island king and queen gives a Mega Stone and an egg with a
@ legendary or Paradox Pokemon (src/haluna_arena_gifts.c). Each gift has its own flag, so it can be
@ fetched later if there was no room, also with seals from before these gifts existed.

HalunaArenaGift_EventScript_1::
	goto_if_set FLAG_HALUNA_ARENA_STONE_1, HalunaArenaGift_EventScript_1_Egg
	setvar VAR_0x8004, 0
	specialvar VAR_0x8006, HalunaArenaGift_Stone
	goto_if_eq VAR_0x8006, ITEM_NONE, HalunaArenaGift_EventScript_1_StoneDone
	call HalunaArenaGift_EventScript_Stone
	goto_if_eq VAR_RESULT, FALSE, HalunaArenaGift_EventScript_1_Egg
HalunaArenaGift_EventScript_1_StoneDone::
	setflag FLAG_HALUNA_ARENA_STONE_1
HalunaArenaGift_EventScript_1_Egg::
	goto_if_set FLAG_HALUNA_ARENA_EGG_1, HalunaArenaGift_EventScript_Return
	msgbox HalunaArenaGift_Text_Egg1, MSGBOX_DEFAULT
	call HalunaArenaGift_EventScript_Egg
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, HalunaArenaGift_EventScript_Return
	setflag FLAG_HALUNA_ARENA_EGG_1
HalunaArenaGift_EventScript_1_Return::
	return

HalunaArenaGift_EventScript_2::
	goto_if_set FLAG_HALUNA_ARENA_STONE_2, HalunaArenaGift_EventScript_2_Egg
	setvar VAR_0x8004, 1
	specialvar VAR_0x8006, HalunaArenaGift_Stone
	goto_if_eq VAR_0x8006, ITEM_NONE, HalunaArenaGift_EventScript_2_StoneDone
	call HalunaArenaGift_EventScript_Stone
	goto_if_eq VAR_RESULT, FALSE, HalunaArenaGift_EventScript_2_Egg
HalunaArenaGift_EventScript_2_StoneDone::
	setflag FLAG_HALUNA_ARENA_STONE_2
HalunaArenaGift_EventScript_2_Egg::
	goto_if_set FLAG_HALUNA_ARENA_EGG_2, HalunaArenaGift_EventScript_Return
	msgbox HalunaArenaGift_Text_Egg2, MSGBOX_DEFAULT
	call HalunaArenaGift_EventScript_Egg
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, HalunaArenaGift_EventScript_Return
	setflag FLAG_HALUNA_ARENA_EGG_2
HalunaArenaGift_EventScript_2_Return::
	return

HalunaArenaGift_EventScript_3::
	goto_if_set FLAG_HALUNA_ARENA_STONE_3, HalunaArenaGift_EventScript_3_Egg
	setvar VAR_0x8004, 2
	specialvar VAR_0x8006, HalunaArenaGift_Stone
	goto_if_eq VAR_0x8006, ITEM_NONE, HalunaArenaGift_EventScript_3_StoneDone
	call HalunaArenaGift_EventScript_Stone
	goto_if_eq VAR_RESULT, FALSE, HalunaArenaGift_EventScript_3_Egg
HalunaArenaGift_EventScript_3_StoneDone::
	setflag FLAG_HALUNA_ARENA_STONE_3
HalunaArenaGift_EventScript_3_Egg::
	goto_if_set FLAG_HALUNA_ARENA_EGG_3, HalunaArenaGift_EventScript_Return
	msgbox HalunaArenaGift_Text_Egg3, MSGBOX_DEFAULT
	call HalunaArenaGift_EventScript_Egg
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, HalunaArenaGift_EventScript_Return
	setflag FLAG_HALUNA_ARENA_EGG_3
HalunaArenaGift_EventScript_3_Return::
	return

HalunaArenaGift_EventScript_4::
	goto_if_set FLAG_HALUNA_ARENA_STONE_4, HalunaArenaGift_EventScript_4_Egg
	setvar VAR_0x8004, 3
	specialvar VAR_0x8006, HalunaArenaGift_Stone
	goto_if_eq VAR_0x8006, ITEM_NONE, HalunaArenaGift_EventScript_4_StoneDone
	call HalunaArenaGift_EventScript_Stone
	goto_if_eq VAR_RESULT, FALSE, HalunaArenaGift_EventScript_4_Egg
HalunaArenaGift_EventScript_4_StoneDone::
	setflag FLAG_HALUNA_ARENA_STONE_4
HalunaArenaGift_EventScript_4_Egg::
	goto_if_set FLAG_HALUNA_ARENA_EGG_4, HalunaArenaGift_EventScript_Return
	msgbox HalunaArenaGift_Text_Egg4, MSGBOX_DEFAULT
	call HalunaArenaGift_EventScript_Egg
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, HalunaArenaGift_EventScript_Return
	setflag FLAG_HALUNA_ARENA_EGG_4
HalunaArenaGift_EventScript_4_Return::
	return

HalunaArenaGift_EventScript_5::
	goto_if_set FLAG_HALUNA_ARENA_STONE_5, HalunaArenaGift_EventScript_5_Egg
	setvar VAR_0x8004, 4
	specialvar VAR_0x8006, HalunaArenaGift_Stone
	goto_if_eq VAR_0x8006, ITEM_NONE, HalunaArenaGift_EventScript_5_StoneDone
	call HalunaArenaGift_EventScript_Stone
	goto_if_eq VAR_RESULT, FALSE, HalunaArenaGift_EventScript_5_Egg
HalunaArenaGift_EventScript_5_StoneDone::
	setflag FLAG_HALUNA_ARENA_STONE_5
HalunaArenaGift_EventScript_5_Egg::
	goto_if_set FLAG_HALUNA_ARENA_EGG_5, HalunaArenaGift_EventScript_Return
	msgbox HalunaArenaGift_Text_Egg5, MSGBOX_DEFAULT
	call HalunaArenaGift_EventScript_Egg
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, HalunaArenaGift_EventScript_Return
	setflag FLAG_HALUNA_ARENA_EGG_5
HalunaArenaGift_EventScript_5_Return::
	return

HalunaArenaGift_EventScript_6::
	goto_if_set FLAG_HALUNA_ARENA_STONE_6, HalunaArenaGift_EventScript_6_Egg
	setvar VAR_0x8004, 5
	specialvar VAR_0x8006, HalunaArenaGift_Stone
	goto_if_eq VAR_0x8006, ITEM_NONE, HalunaArenaGift_EventScript_6_StoneDone
	call HalunaArenaGift_EventScript_Stone
	goto_if_eq VAR_RESULT, FALSE, HalunaArenaGift_EventScript_6_Egg
HalunaArenaGift_EventScript_6_StoneDone::
	setflag FLAG_HALUNA_ARENA_STONE_6
HalunaArenaGift_EventScript_6_Egg::
	goto_if_set FLAG_HALUNA_ARENA_EGG_6, HalunaArenaGift_EventScript_Return
	msgbox HalunaArenaGift_Text_Egg6, MSGBOX_DEFAULT
	call HalunaArenaGift_EventScript_Egg
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, HalunaArenaGift_EventScript_Return
	setflag FLAG_HALUNA_ARENA_EGG_6
HalunaArenaGift_EventScript_6_Return::
	return

HalunaArenaGift_EventScript_7::
	goto_if_set FLAG_HALUNA_ARENA_STONE_7, HalunaArenaGift_EventScript_7_Egg
	setvar VAR_0x8004, 6
	specialvar VAR_0x8006, HalunaArenaGift_Stone
	goto_if_eq VAR_0x8006, ITEM_NONE, HalunaArenaGift_EventScript_7_StoneDone
	call HalunaArenaGift_EventScript_Stone
	goto_if_eq VAR_RESULT, FALSE, HalunaArenaGift_EventScript_7_Egg
HalunaArenaGift_EventScript_7_StoneDone::
	setflag FLAG_HALUNA_ARENA_STONE_7
HalunaArenaGift_EventScript_7_Egg::
	goto_if_set FLAG_HALUNA_ARENA_EGG_7, HalunaArenaGift_EventScript_Return
	msgbox HalunaArenaGift_Text_Egg7, MSGBOX_DEFAULT
	call HalunaArenaGift_EventScript_Egg
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, HalunaArenaGift_EventScript_Return
	setflag FLAG_HALUNA_ARENA_EGG_7
HalunaArenaGift_EventScript_7_Return::
	return

HalunaArenaGift_EventScript_8::
	goto_if_set FLAG_HALUNA_ARENA_STONE_8, HalunaArenaGift_EventScript_8_Egg
	setvar VAR_0x8004, 7
	specialvar VAR_0x8006, HalunaArenaGift_Stone
	goto_if_eq VAR_0x8006, ITEM_NONE, HalunaArenaGift_EventScript_8_StoneDone
	call HalunaArenaGift_EventScript_Stone
	goto_if_eq VAR_RESULT, FALSE, HalunaArenaGift_EventScript_8_Egg
HalunaArenaGift_EventScript_8_StoneDone::
	setflag FLAG_HALUNA_ARENA_STONE_8
HalunaArenaGift_EventScript_8_Egg::
	goto_if_set FLAG_HALUNA_ARENA_EGG_8, HalunaArenaGift_EventScript_Return
	msgbox HalunaArenaGift_Text_Egg8, MSGBOX_DEFAULT
	call HalunaArenaGift_EventScript_Egg
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, HalunaArenaGift_EventScript_Return
	setflag FLAG_HALUNA_ARENA_EGG_8
HalunaArenaGift_EventScript_8_Return::
	return

HalunaArenaGift_EventScript_Return::
	return

@ VAR_0x8006 = the stone, STR_VAR_1 = its Pokemon; VAR_RESULT = FALSE if the bag is full
HalunaArenaGift_EventScript_Stone::
	msgbox HalunaArenaGift_Text_Stone, MSGBOX_DEFAULT
	goto_if_set FLAG_RECEIVED_TM_AERIAL_ACE, HalunaArenaGift_EventScript_GiveStone
	msgbox HalunaArenaGift_Text_NoRingYet, MSGBOX_DEFAULT
HalunaArenaGift_EventScript_GiveStone::
	giveitem VAR_0x8006
	return

HalunaArenaGift_EventScript_Egg::
	specialvar VAR_RESULT, HalunaArenaGift_Egg
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, HalunaArenaGift_EventScript_NoRoom
	copyvar VAR_0x8007, VAR_RESULT
	playfanfare MUS_OBTAIN_ITEM
	message HalunaArenaGift_Text_GotEgg
	waitmessage
	waitfanfare
	call_if_eq VAR_0x8007, MON_GIVEN_TO_PC, HalunaArenaGift_EventScript_InBox
	msgbox HalunaArenaGift_Text_EggInfo, MSGBOX_DEFAULT
	copyvar VAR_RESULT, VAR_0x8007
	return

HalunaArenaGift_EventScript_InBox::
	msgbox HalunaArenaGift_Text_EggInBox, MSGBOX_DEFAULT
	return

HalunaArenaGift_EventScript_NoRoom::
	msgbox HalunaArenaGift_Text_NoRoom, MSGBOX_DEFAULT
	setvar VAR_RESULT, MON_CANT_GIVE
	return

HalunaArenaGift_Text_Stone:
	.string "And here is a MEGA STONE for you. It\n"
	.string "belongs to {STR_VAR_1}!$"

HalunaArenaGift_Text_NoRingYet:
	.string "You need a MEGA RING to use it.\n"
	.string "FALKO in Falltop will give you one.$"

HalunaArenaGift_Text_Egg1:
	.string "The waves washed this EGG into the\n"
	.string "CORAL REEF one stormy night.\p"
	.string "It belongs to someone who makes friends\n"
	.string "with the sea. Take it!$"

HalunaArenaGift_Text_Egg2:
	.string "I dug this EGG out from deep below\n"
	.string "the ash. It is still warm.\p"
	.string "You stand firm. It will be safe\n"
	.string "with you!$"

HalunaArenaGift_Text_Egg3:
	.string "This EGG lay at the rim of the EMBER\n"
	.string "CRATER. Not even the lava harmed it.\p"
	.string "Something mighty sleeps in there.\n"
	.string "Carry it with you!$"

HalunaArenaGift_Text_Egg4:
	.string "I found this EGG in a nest high above\n"
	.string "the clouds. No one ever came back.\p"
	.string "Show it how wide the sky is!$"

HalunaArenaGift_Text_Egg5:
	.string "This EGG was hidden between the oldest\n"
	.string "roots of the jungle.\p"
	.string "The plants have guarded it for ages.\n"
	.string "Now it is your turn!$"

HalunaArenaGift_Text_Egg6:
	.string "I took it for a fossil at first. But\n"
	.string "this EGG is alive!\p"
	.string "It has waited in the desert for a long\n"
	.string "time. Let it see the world!$"

HalunaArenaGift_Text_Egg7:
	.string "The stars told me about this EGG. It\n"
	.string "fell from the sky like a comet.\p"
	.string "They also told me whom it belongs to:\n"
	.string "you!$"

HalunaArenaGift_Text_Egg8:
	.string "This EGG shimmered among the pearls at\n"
	.string "the bottom of the grotto.\p"
	.string "Patience makes pearls, and it makes\n"
	.string "legends. Take good care of it!$"

HalunaArenaGift_Text_GotEgg:
	.string "{PLAYER} received a mysterious EGG!$"

HalunaArenaGift_Text_EggInBox:
	.string "Your team is full, so the EGG was sent\n"
	.string "to a POKéMON BOX.$"

HalunaArenaGift_Text_EggInfo:
	.string "Keep the EGG in your team and walk\n"
	.string "around with it.\p"
	.string "Be patient! A very rare POKéMON will\n"
	.string "hatch from it.$"

HalunaArenaGift_Text_NoRoom:
	.string "Oh, you have no room for it. Come back\n"
	.string "when there is space in your BOXES!$"
