HalunaPalmenhain_Mart_MapScripts::
	.byte 0

HalunaPalmenhain_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaPalmenhain_Mart_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaPalmenhain_Mart_Items:
	.2byte ITEM_POKE_BALL
	.2byte ITEM_NET_BALL
	.2byte ITEM_POTION
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_REPEL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_WATER_STONE
	pokemartlistend

HalunaPalmenhain_Mart_EventScript_Boy::
	msgbox HalunaPalmenhain_Mart_Text_Boy, MSGBOX_NPC
	end

HalunaPalmenhain_Mart_Text_Boy:
	.string "Mit Schutz-Spray kommst du an den\n"
	.string "Pokémon im Gras einfach vorbei.$"
