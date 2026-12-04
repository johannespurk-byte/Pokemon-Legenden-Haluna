HalunaRoute4_MapScripts::
	.byte 0

HalunaRoute4_EventScript_SwimmerF::
	msgbox HalunaRoute4_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute4_EventScript_SwimmerM::
	msgbox HalunaRoute4_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute4_EventScript_Fisherman::
	msgbox HalunaRoute4_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute4_Text_SwimmerF:
	.string "The farther south you swim, the thicker\n"
	.string "the mist gets. Mistwood Isle lies\l"
	.string "beyond it!$"

HalunaRoute4_Text_SwimmerM:
	.string "A Wattrel overtook me earlier. In the\n"
	.string "water, not in the air!$"

HalunaRoute4_Text_Fisherman:
	.string "Out here a giant Dondozo bites\n"
	.string "sometimes. I've been waiting for three\l"
	.string "days…$"
