HalunaBluetenhain_Mart_MapScripts::
	.byte 0

HalunaBluetenhain_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaBluetenhain_Mart_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaBluetenhain_Mart_Items:
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_ISLAND_BALL
	.2byte ITEM_QUICK_BALL
	.2byte ITEM_TIMER_BALL
	.2byte ITEM_REPEAT_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_FULL_RESTORE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_MAX_REVIVE
	.2byte ITEM_MAX_ETHER
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_ESCAPE_ROPE
	pokemartlistend

HalunaBluetenhain_Mart_EventScript_Npc::
	msgbox HalunaBluetenhain_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaBluetenhain_Mart_Text_Npc:
	.string "Nest Balls work especially well on\n"
	.string "young Pokémon. Perfect for the flower\l"
	.string "meadows!$"

HalunaBluetenhain_Mart_EventScript_Stall::
	lock
	faceplayer
	message HalunaStall_Text_Welcome
	waitmessage
	pokemart HalunaBluetenhain_Mart_StallItems
	msgbox HalunaStall_Text_Bye, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaBluetenhain_Mart_StallItems:
	.2byte ITEM_NEST_BALL
	.2byte ITEM_TIKI_BALL
	.2byte ITEM_SHINY_STONE
	.2byte ITEM_PECHA_BERRY
	.2byte ITEM_LUM_BERRY
	pokemartlistend
