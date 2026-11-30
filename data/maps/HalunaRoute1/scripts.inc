HalunaRoute1_MapScripts::
	.byte 0

HalunaRoute1_EventScript_Sign::
	msgbox HalunaRoute1_Text_Sign, MSGBOX_SIGN
	end

HalunaRoute1_EventScript_BugCatcher::
	msgbox HalunaRoute1_Text_BugCatcher, MSGBOX_NPC
	end

HalunaRoute1_Text_Sign:
	.string "ROUTE 1\n"
	.string "Süden: MUSCHELBUCHT\l"
	.string "Osten: PALMENHAIN$"

HalunaRoute1_Text_BugCatcher:
	.string "Peppeck fliegt weg, sobald es mich\n"
	.string "sieht. Aber Mangunior rennt direkt\l"
	.string "auf mich zu!$"
