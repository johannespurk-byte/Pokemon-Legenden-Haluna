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
	.string "South: SHELLCOVE\l"
	.string "East: PALMGROVE$"

HalunaRoute1_Text_BugCatcher:
	.string "Pikipek flies away as soon as it sees\n"
	.string "me. But Yungoos runs straight at me!$"
