HalunaRoute5_MapScripts::
	.byte 0

HalunaRoute5_EventScript_Sign::
	msgbox HalunaRoute5_Text_Sign, MSGBOX_SIGN
	end

HalunaRoute5_EventScript_BugCatcher::
	msgbox HalunaRoute5_Text_BugCatcher, MSGBOX_NPC
	end

HalunaRoute5_EventScript_Picnicker::
	msgbox HalunaRoute5_Text_Picnicker, MSGBOX_NPC
	end

HalunaRoute5_Text_Sign:
	.string "ROUTE 5\n"
	.string "Osten: FALLHÖHE\l"
	.string "Süden: LIANENDORF$"

HalunaRoute5_Text_BugCatcher:
	.string "Im Dschungelgras sitzen Imantis.\n"
	.string "Die sehen aus wie Blätter, bis sie\l"
	.string "dich plötzlich anschauen!$"

HalunaRoute5_Text_Picnicker:
	.string "An diesem Teich trinken nachts die\n"
	.string "Pokémon aus dem ganzen Wald.$"
