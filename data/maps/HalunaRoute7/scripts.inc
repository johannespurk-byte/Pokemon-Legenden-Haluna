HalunaRoute7_MapScripts::
	.byte 0

HalunaRoute7_EventScript_Sign::
	msgbox HalunaRoute7_Text_Sign, MSGBOX_SIGN
	end

HalunaRoute7_EventScript_Camper::
	msgbox HalunaRoute7_Text_Camper, MSGBOX_NPC
	end

HalunaRoute7_EventScript_RuinManiac::
	msgbox HalunaRoute7_Text_RuinManiac, MSGBOX_NPC
	end

HalunaRoute7_Text_Sign:
	.string "ROUTE 7\n"
	.string "Norden: STERNHAFEN\l"
	.string "Osten: DÜNENPOSTEN$"

HalunaRoute7_Text_Camper:
	.string "Der Sand ist so heiß, dass ich\n"
	.string "Eier darin kochen könnte.\l"
	.string "Ein Paprabeli hat es probiert!$"

HalunaRoute7_Text_RuinManiac:
	.string "Unter diesen Dünen liegt angeblich\n"
	.string "ein riesiges Schlurm. Wenn es sich\l"
	.string "bewegt, bebt die ganze Wüste!$"
