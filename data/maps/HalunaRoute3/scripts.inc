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
	.string "North: EMBER CRATER\l"
	.string "East: THERMAL CITY$"

HalunaRoute3_Text_Hiker:
	.string "Mudbray roam the ash grass. They\n"
	.string "charge straight at you when they see\l"
	.string "you!$"
