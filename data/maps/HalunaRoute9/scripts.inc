HalunaRoute9_MapScripts::
	.byte 0

HalunaRoute9_EventScript_SwimmerF::
	msgbox HalunaRoute9_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute9_EventScript_SwimmerM::
	msgbox HalunaRoute9_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute9_EventScript_Fisherman::
	msgbox HalunaRoute9_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute9_EventScript_Tuber::
	msgbox HalunaRoute9_Text_Tuber, MSGBOX_NPC
	end

HalunaRoute9_Text_SwimmerF:
	.string "Die Felsen hier bilden einen\n"
	.string "Kanal. Folge ihm, dann kommst du\l"
	.string "sicher nach Perlendorf!$"

HalunaRoute9_Text_SwimmerM:
	.string "Nachts leuchten hier Lampi unter\n"
	.string "Wasser. Es sieht aus wie ein\l"
	.string "Sternenhimmel im Meer!$"

HalunaRoute9_Text_Fisherman:
	.string "Mit der Superangel habe ich hier\n"
	.string "schon ein Wailord gesehen. Gefangen\l"
	.string "habe ich es natürlich nicht…$"

HalunaRoute9_Text_Tuber:
	.string "Ich warte auf die Ebbe. Dann kann\n"
	.string "ich bis nach Perlendorf laufen!\l"
	.string "…Glaube ich.$"
