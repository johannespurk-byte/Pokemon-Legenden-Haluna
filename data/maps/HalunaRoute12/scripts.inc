HalunaRoute12_MapScripts::
	.byte 0

HalunaRoute12_EventScript_SwimmerF::
	msgbox HalunaRoute12_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute12_EventScript_Tuber::
	msgbox HalunaRoute12_Text_Tuber, MSGBOX_NPC
	end

HalunaRoute12_EventScript_SwimmerM::
	msgbox HalunaRoute12_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute12_Text_SwimmerF:
	.string "Das Wasser wird wärmer, je näher\n"
	.string "man dem Glasstrand kommt. Fast wie\l"
	.string "in einer heißen Quelle!$"

HalunaRoute12_Text_Tuber:
	.string "Siehst du die Rauchwolke im Süden?\n"
	.string "Da liegt eine kleine Vulkaninsel!$"

HalunaRoute12_Text_SwimmerM:
	.string "Hier schwimmen Garstella herum.\n"
	.string "Fass bloß nicht ihre Stacheln an!$"
