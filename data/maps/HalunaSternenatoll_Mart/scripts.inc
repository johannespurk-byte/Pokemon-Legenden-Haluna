HalunaSternenatoll_Mart_MapScripts::
	.byte 0

HalunaSternenatoll_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaSternenatoll_Mart_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaSternenatoll_Mart_Items:
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_ISLAND_BALL
	.2byte ITEM_QUICK_BALL
	.2byte ITEM_TIMER_BALL
	.2byte ITEM_MAX_POTION
	.2byte ITEM_FULL_RESTORE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_MAX_REVIVE
	.2byte ITEM_MAX_ETHER
	.2byte ITEM_MAX_ELIXIR
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_RARE_CANDY
	.2byte ITEM_PP_UP
	.2byte ITEM_HP_UP
	.2byte ITEM_PROTEIN
	.2byte ITEM_IRON
	.2byte ITEM_CALCIUM
	.2byte ITEM_ZINC
	.2byte ITEM_CARBOS
	pokemartlistend

HalunaSternenatoll_Mart_EventScript_Npc::
	msgbox HalunaSternenatoll_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaSternenatoll_Mart_Text_Npc:
	.string "We sell goods here that only Champions\n"
	.string "can get!$"

HalunaSternenatoll_Mart_EventScript_Stall::
	lock
	faceplayer
	message HalunaStall_Text_Welcome
	waitmessage
	pokemart HalunaSternenatoll_Mart_StallItems
	msgbox HalunaStall_Text_Bye, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaSternenatoll_Mart_StallItems:
	.2byte ITEM_SURF_BALL
	.2byte ITEM_LAVA_BALL
	.2byte ITEM_TIKI_BALL
	.2byte ITEM_DAWN_STONE
	.2byte ITEM_ICE_STONE
	.2byte ITEM_DRAGON_SCALE
	.2byte ITEM_LUM_BERRY
	pokemartlistend
