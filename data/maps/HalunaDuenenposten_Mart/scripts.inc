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
	.2byte ITEM_DUSK_BALL
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_SUPER_REPEL
	.2byte ITEM_ETHER
	.2byte ITEM_SUN_STONE
	.2byte ITEM_THUNDER_STONE
	pokemartlistend

HalunaDuenenposten_Mart_EventScript_Npc::
	msgbox HalunaDuenenposten_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaDuenenposten_Mart_Text_Npc:
	.string "In the desert, a Hyper Potion is worth\n"
	.string "its weight in gold. Well, almost.$"
