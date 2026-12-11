HalunaFallhoehe_Mart_MapScripts::
	.byte 0

HalunaFallhoehe_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaFallhoehe_Mart_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaFallhoehe_Mart_Items:
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ISLAND_BALL
	.2byte ITEM_NET_BALL
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_BURN_HEAL
	.2byte ITEM_ICE_HEAL
	.2byte ITEM_SUPER_REPEL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_X_SPEED
	.2byte ITEM_X_ACCURACY
	.2byte ITEM_DIRE_HIT
	pokemartlistend

HalunaFallhoehe_Mart_EventScript_Npc::
	msgbox HalunaFallhoehe_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaFallhoehe_Mart_Text_Npc:
	.string "Net Balls are great against the Bug and\n"
	.string "Water Pokémon around here.$"

HalunaFallhoehe_Mart_EventScript_Stall::
	lock
	faceplayer
	message HalunaStall_Text_Welcome
	waitmessage
	pokemart HalunaFallhoehe_Mart_StallItems
	msgbox HalunaStall_Text_Bye, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaFallhoehe_Mart_StallItems:
	.2byte ITEM_QUICK_BALL
	.2byte ITEM_TIKI_BALL
	.2byte ITEM_LEAF_STONE
	.2byte ITEM_CHERI_BERRY
	pokemartlistend
