HalunaThermalstadt_Mart_MapScripts::
	.byte 0

HalunaThermalstadt_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaThermalstadt_Mart_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaThermalstadt_Mart_Items:
	.2byte ITEM_POKE_BALL
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ISLAND_BALL
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_BURN_HEAL
	.2byte ITEM_ICE_HEAL
	.2byte ITEM_SUPER_REPEL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_X_ATTACK
	.2byte ITEM_X_SP_ATK
	.2byte ITEM_X_DEFENSE
	.2byte ITEM_X_SP_DEF
	pokemartlistend

HalunaThermalstadt_Mart_EventScript_Npc::
	msgbox HalunaThermalstadt_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaThermalstadt_Mart_Text_Npc:
	.string "An Escape Rope is a must if you're\n"
	.string "heading into Ember Crater.$"

HalunaThermalstadt_Mart_EventScript_Stall::
	lock
	faceplayer
	message HalunaStall_Text_Welcome
	waitmessage
	pokemart HalunaThermalstadt_Mart_StallItems
	msgbox HalunaStall_Text_Bye, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaThermalstadt_Mart_StallItems:
	.2byte ITEM_LAVA_BALL
	.2byte ITEM_LAVA_COOKIE
	.2byte ITEM_FIRE_STONE
	.2byte ITEM_ASPEAR_BERRY
	pokemartlistend
