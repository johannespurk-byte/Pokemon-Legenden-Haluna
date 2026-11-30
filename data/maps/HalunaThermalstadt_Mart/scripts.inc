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
	.2byte ITEM_POTION
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_BURN_HEAL
	.2byte ITEM_ICE_HEAL
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_REPEL
	.2byte ITEM_SUPER_REPEL
	pokemartlistend

HalunaThermalstadt_Mart_EventScript_Npc::
	msgbox HalunaThermalstadt_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaThermalstadt_Mart_Text_Npc:
	.string "Ein Fluchtseil ist Pflicht, wenn man\n"
	.string "in den Glutkrater will.$"
