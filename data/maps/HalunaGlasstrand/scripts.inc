HalunaGlasstrand_MapScripts::
	.byte 0

HalunaGlasstrand_EventScript_Camper::
	msgbox HalunaGlasstrand_Text_Camper, MSGBOX_NPC
	end

HalunaGlasstrand_EventScript_Fisherman::
	msgbox HalunaGlasstrand_Text_Fisherman, MSGBOX_NPC
	end

HalunaGlasstrand_EventScript_Picnicker::
	msgbox HalunaGlasstrand_Text_Picnicker, MSGBOX_NPC
	end

HalunaGlasstrand_Text_Camper:
	.string "Der Strand hier besteht aus\n"
	.string "Vulkanglas. Bei Sonnenuntergang\l"
	.string "funkelt er wie tausend Sterne!$"

HalunaGlasstrand_Text_Fisherman:
	.string "Die Lagune ist warm wie eine\n"
	.string "Badewanne. Die Pokémon darin sind\l"
	.string "trotzdem ganz schön bissig!$"

HalunaGlasstrand_Text_Picnicker:
	.string "Vorsicht in der Asche! Dort\n"
	.string "verstecken sich Grillchita. Die\l"
	.string "sind heißer als mein Tee!$"
