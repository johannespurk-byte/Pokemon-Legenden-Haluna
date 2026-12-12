HalunaSternhafen_House1_MapScripts::
	.byte 0

HalunaSternhafen_House1_EventScript_Npc1::
	msgbox HalunaSternhafen_House1_Text_Npc1, MSGBOX_NPC
	end

HalunaSternhafen_House1_Text_Npc1:
	.string "Welcome to the Star Club! At night we\n"
	.string "watch the sky above the harbor.$"

HalunaSternhafen_House1_EventScript_Npc2::
	goto HalunaSide_Minior   @ tools/haluna_quests/sidequests.py

HalunaSternhafen_House1_Text_Npc2:
	.string "Last week a Minior fell from the sky! It\n"
	.string "landed right in the middle of the\l"
	.string "marketplace.$"
