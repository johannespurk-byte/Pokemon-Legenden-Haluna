HalunaPalmenhain_House1_MapScripts::
	.byte 0

HalunaPalmenhain_House1_EventScript_Npc1::
	msgbox HalunaPalmenhain_House1_Text_Npc1, MSGBOX_NPC
	end

HalunaPalmenhain_House1_Text_Npc1:
	.string "There used to be nothing but palms and\n"
	.string "shells on Coral Isle. Now there's even a\l"
	.string "Mart!$"

HalunaPalmenhain_House1_EventScript_Npc2::
	goto HalunaSide_Berries   @ tools/haluna_quests/sidequests.py

HalunaPalmenhain_House1_Text_Npc2:
	.string "My grandpa tells the same story every\n"
	.string "day.$"
