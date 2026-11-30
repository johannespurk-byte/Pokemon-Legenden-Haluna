HalunaRoute3_MapScripts::
	.byte 0

HalunaRoute3_EventScript_Sign::
	msgbox HalunaRoute3_Text_Sign, MSGBOX_SIGN
	end

HalunaRoute3_EventScript_Hiker::
	msgbox HalunaRoute3_Text_Hiker, MSGBOX_NPC
	end

HalunaRoute3_Text_Sign:
	.string "ROUTE 3\n"
	.string "Norden: GLUTKRATER\l"
	.string "Osten: THERMALSTADT$"

HalunaRoute3_Text_Hiker:
	.string "Im Aschegras laufen Pampuli herum.\n"
	.string "Die rennen direkt auf dich zu,\l"
	.string "wenn sie dich sehen!$"
