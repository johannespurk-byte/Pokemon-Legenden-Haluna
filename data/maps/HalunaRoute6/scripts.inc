HalunaRoute6_MapScripts::
	.byte 0

HalunaRoute6_EventScript_SwimmerF::
	msgbox HalunaRoute6_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute6_EventScript_SwimmerM::
	msgbox HalunaRoute6_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute6_EventScript_Fisherman::
	msgbox HalunaRoute6_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute6_Text_SwimmerF:
	.string "Im Westen siehst du schon die\n"
	.string "gelben Dünen der Sichelinsel!$"

HalunaRoute6_Text_SwimmerM:
	.string "Unter mir ist gerade ein riesiger\n"
	.string "Schatten vorbeigeschwommen.\l"
	.string "Ich schwimme jetzt schneller!$"

HalunaRoute6_Text_Fisherman:
	.string "Heute hat ein Agiluza angebissen.\n"
	.string "Es war schneller als meine Angel!$"
