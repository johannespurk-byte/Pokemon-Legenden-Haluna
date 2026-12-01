HalunaMondgrotte_MapScripts::
	.byte 0

HalunaMondgrotte_EventScript_Psychic::
	msgbox HalunaMondgrotte_Text_Psychic, MSGBOX_NPC
	end

HalunaMondgrotte_EventScript_HexManiac::
	msgbox HalunaMondgrotte_Text_HexManiac, MSGBOX_NPC
	end

HalunaMondgrotte_Text_Psychic:
	.string "Diese kleine Insel liegt genau in\n"
	.string "der Mitte des Mondsees. Bei\l"
	.string "Vollmond tanzen hier Piepi!$"

HalunaMondgrotte_Text_HexManiac:
	.string "Hihihi… In der Dunkelheit leuchten\n"
	.string "Lunastein und Sonnfel. Aber nie\l"
	.string "beide gleichzeitig…$"
