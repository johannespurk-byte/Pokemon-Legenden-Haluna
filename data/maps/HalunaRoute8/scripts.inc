HalunaRoute8_MapScripts::
	.byte 0

HalunaRoute8_EventScript_SwimmerM::
	msgbox HalunaRoute8_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute8_EventScript_SwimmerF::
	msgbox HalunaRoute8_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute8_EventScript_Fisherman::
	msgbox HalunaRoute8_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute8_EventScript_Tuber::
	msgbox HalunaRoute8_Text_Tuber, MSGBOX_NPC
	end

HalunaRoute8_Text_SwimmerM:
	.string "Mitten auf dem Meer liegt ein Riff.\n"
	.string "Nur durch drei Lücken kommt man\l"
	.string "auf die andere Seite!$"

HalunaRoute8_Text_SwimmerF:
	.string "Ich schwimme jeden Tag ein Stück\n"
	.string "näher an die Himmelsinsel heran.\l"
	.string "Irgendwann schaffe ich es!$"

HalunaRoute8_Text_Fisherman:
	.string "Hier draußen beißen Dragalge an.\n"
	.string "Und wenn du richtig Glück hast,\l"
	.string "sogar ein Dratini!$"

HalunaRoute8_Text_Tuber:
	.string "Von dieser Sandbank aus sieht man\n"
	.string "die Wolken um den Gipfel der\l"
	.string "Himmelsinsel!$"
