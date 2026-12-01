HalunaDschungelruinen_MapScripts::
	.byte 0

HalunaDschungelruinen_EventScript_HexManiac::
	msgbox HalunaDschungelruinen_Text_HexManiac, MSGBOX_NPC
	end

HalunaDschungelruinen_EventScript_Hiker::
	msgbox HalunaDschungelruinen_Text_Hiker, MSGBOX_NPC
	end

HalunaDschungelruinen_Text_HexManiac:
	.string "Hihihi ... Hörst du das Klirren?\n"
	.string "Das sind die Zwirrlicht in ihren\l"
	.string "Teetassen. Sie mögen Besuch!$"

HalunaDschungelruinen_Text_Hiker:
	.string "Diese Hallen hat ein altes Volk\n"
	.string "gebaut, lange vor den Dörfern.\l"
	.string "Jetzt wohnen hier nur noch Geister.$"
