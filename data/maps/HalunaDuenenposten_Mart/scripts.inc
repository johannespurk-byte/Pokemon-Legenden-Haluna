HalunaDuenenposten_Mart_MapScripts::
	.byte 0

HalunaDuenenposten_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaDuenenposten_Mart_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaDuenenposten_Mart_Items:
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_ISLAND_BALL
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_BURN_HEAL
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_ETHER
	.2byte ITEM_X_ATTACK
	.2byte ITEM_X_SP_ATK
	pokemartlistend

HalunaDuenenposten_Mart_EventScript_Npc::
	msgbox HalunaDuenenposten_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaDuenenposten_Mart_Text_Npc:
	.string "In the desert, a Hyper Potion is worth\n"
	.string "its weight in gold. Well, almost.$"

HalunaDuenenposten_Mart_EventScript_Stall::
	lock
	faceplayer
	message HalunaStall_Text_Welcome
	waitmessage
	pokemart HalunaDuenenposten_Mart_StallItems
	msgbox HalunaStall_Text_Bye, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaDuenenposten_Mart_StallItems:
	.2byte ITEM_DUSK_BALL
	.2byte ITEM_TIKI_BALL
	.2byte ITEM_SUN_STONE
	.2byte ITEM_THUNDER_STONE
	.2byte ITEM_SITRUS_BERRY
	pokemartlistend
