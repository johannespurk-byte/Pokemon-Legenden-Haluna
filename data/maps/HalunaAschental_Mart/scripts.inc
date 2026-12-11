HalunaAschental_Mart_MapScripts::
	.byte 0

HalunaAschental_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaAschental_Mart_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaAschental_Mart_Items:
	.2byte ITEM_POKE_BALL
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ISLAND_BALL
	.2byte ITEM_POTION
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_BURN_HEAL
	.2byte ITEM_ICE_HEAL
	.2byte ITEM_REPEL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_X_ATTACK
	.2byte ITEM_X_DEFENSE
	.2byte ITEM_GUARD_SPEC
	pokemartlistend

HalunaAschental_Mart_EventScript_Npc::
	msgbox HalunaAschental_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaAschental_Mart_Text_Npc:
	.string "Against the Fire Pokémon on the\n"
	.string "volcano, you'll need Burn Heals.$"

HalunaAschental_Mart_EventScript_Stall::
	lock
	faceplayer
	message HalunaStall_Text_Welcome
	waitmessage
	pokemart HalunaAschental_Mart_StallItems
	msgbox HalunaStall_Text_Bye, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaAschental_Mart_StallItems:
	.2byte ITEM_HEAL_BALL
	.2byte ITEM_LAVA_BALL
	.2byte ITEM_RAWST_BERRY
	.2byte ITEM_CHESTO_BERRY
	pokemartlistend
