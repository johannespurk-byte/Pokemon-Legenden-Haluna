HalunaMuschelbucht_Spielerhaus_1F_MapScripts::
	.byte 0

HalunaMuschelbucht_Spielerhaus_1F_EventScript_Npc1::
	lock
	faceplayer
	goto_if_set FLAG_IS_CHAMPION, HalunaMuschelbucht_Spielerhaus_1F_EventScript_Npc1Champion
	goto_if_set FLAG_HALUNA_RECEIVED_STARTER, HalunaMuschelbucht_Spielerhaus_1F_EventScript_Npc1Journey
	msgbox HalunaMuschelbucht_Spielerhaus_1F_Text_Npc1, MSGBOX_DEFAULT
	release
	end

HalunaMuschelbucht_Spielerhaus_1F_EventScript_Npc1Journey::
	msgbox HalunaMuschelbucht_Spielerhaus_1F_Text_Npc1Journey, MSGBOX_DEFAULT
	release
	end

HalunaMuschelbucht_Spielerhaus_1F_EventScript_Npc1Champion::
	msgbox HalunaMuschelbucht_Spielerhaus_1F_Text_Npc1Champion, MSGBOX_DEFAULT
	release
	end

HalunaMuschelbucht_Spielerhaus_1F_Text_Npc1:
	.string "Hi, sweetie! The professor at the Beach\n"
	.string "Lab was asking about you. Why don't\l"
	.string "you stop by?$"

HalunaMuschelbucht_Spielerhaus_1F_Text_Npc1Journey:
	.string "Hi, sweetie! How is your journey\n"
	.string "going?\p"
	.string "Your room is always ready for you.\n"
	.string "Take good care of your Pokémon!$"

HalunaMuschelbucht_Spielerhaus_1F_Text_Npc1Champion:
	.string "{PLAYER}, my child, the CHAMPION of all\n"
	.string "of Haluna! I'm so proud of you!\p"
	.string "Have a good rest. The archipelago\n"
	.string "surely still needs you.$"
