HalunaSternhafen_Hafenhalle_MapScripts::
	.byte 0

HalunaSternhafen_Hafenhalle_EventScript_Npc1::
	goto HalunaSide_Tremors_To   @ tools/haluna_quests/sidequests.py

HalunaSternhafen_Hafenhalle_Text_Npc1:
	.string "We're building a ship here that will one\n"
	.string "day sail to Sky Isle. It still needs a\l"
	.string "mast.$"

HalunaSternhafen_Hafenhalle_EventScript_Npc2::
	msgbox HalunaSternhafen_Hafenhalle_Text_Npc2, MSGBOX_NPC
	end

HalunaSternhafen_Hafenhalle_Text_Npc2:
	.string "A Mantine towed our last boat all the\n"
	.string "way into the harbor. Without any sails!$"
