HalunaSternhafen_Mart_MapScripts::
	.byte 0

HalunaSternhafen_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaSternhafen_Mart_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaSternhafen_Mart_Items:
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_ISLAND_BALL
	.2byte ITEM_NET_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_ETHER
	.2byte ITEM_ELIXIR
	.2byte ITEM_X_DEFENSE
	.2byte ITEM_X_SP_DEF
	.2byte ITEM_X_SPEED
	pokemartlistend

HalunaSternhafen_Mart_EventScript_Npc::
	msgbox HalunaSternhafen_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaSternhafen_Mart_Text_Npc:
	.string "Dive Balls and Net Balls are the\n"
	.string "bestsellers here. Makes sense, with all\l"
	.string "this water!$"

HalunaSternhafen_Mart_EventScript_Stall::
	lock
	faceplayer
	message HalunaStall_Text_Welcome
	waitmessage
	pokemart HalunaSternhafen_Mart_StallItems
	msgbox HalunaStall_Text_Bye, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaSternhafen_Mart_StallItems:
	.2byte ITEM_DIVE_BALL
	.2byte ITEM_SURF_BALL
	.2byte ITEM_LUXURY_BALL
	.2byte ITEM_MOON_STONE
	.2byte ITEM_LEPPA_BERRY
	pokemartlistend
