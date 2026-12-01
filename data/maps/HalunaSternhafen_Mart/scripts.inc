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
	.2byte ITEM_POKE_BALL
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_NET_BALL
	.2byte ITEM_DIVE_BALL
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_SUPER_REPEL
	.2byte ITEM_MAX_REPEL
	pokemartlistend

HalunaSternhafen_Mart_EventScript_Npc::
	msgbox HalunaSternhafen_Mart_Text_Npc, MSGBOX_NPC
	end

HalunaSternhafen_Mart_Text_Npc:
	.string "Tauchbälle und Netzbälle sind\n"
	.string "hier der Renner. Logisch, bei\l"
	.string "so viel Wasser!$"
