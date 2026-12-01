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
	.string "Je weiter du nach Süden schwimmst,\n"
	.string "desto dichter wird der Nebel.\l"
	.string "Dahinter liegt die Nebelwaldinsel!$"

HalunaRoute4_Text_SwimmerM:
	.string "Vorhin hat mich ein Wattrel\n"
	.string "überholt. Im Wasser, nicht in\l"
	.string "der Luft!$"

HalunaRoute4_Text_Fisherman:
	.string "Hier draußen beißt manchmal ein\n"
	.string "riesiges Dondozo an. Ich warte\l"
	.string "schon seit drei Tagen ...$"
