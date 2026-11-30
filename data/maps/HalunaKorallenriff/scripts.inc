HalunaKorallenriff_MapScripts::
	.byte 0

HalunaKorallenriff_EventScript_Sign::
	msgbox HalunaKorallenriff_Text_Sign, MSGBOX_SIGN
	end

HalunaKorallenriff_EventScript_Fisherman::
	msgbox HalunaKorallenriff_Text_Fisherman, MSGBOX_NPC
	end

HalunaKorallenriff_EventScript_Hiker::
	msgbox HalunaKorallenriff_Text_Hiker, MSGBOX_NPC
	end

HalunaKorallenriff_Text_Sign:
	.string "KORALLENRIFF\n"
	.string "Bitte die Korallen nicht betreten!$"

HalunaKorallenriff_Text_Fisherman:
	.string "Zwischen den Riffsteinen leben\n"
	.string "Corasonn und Mareanie. Mit etwas\l"
	.string "Glück beißt sogar ein Dhelmise an!$"

HalunaKorallenriff_Text_Hiker:
	.string "Im Dünengras verstecken sich\n"
	.string "Wimpod. Die rennen weg, bevor man\l"
	.string "überhaupt hallo sagen kann!$"
