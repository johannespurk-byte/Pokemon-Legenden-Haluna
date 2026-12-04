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
	.string "East: FALLTOP\l"
	.string "South: VINEVILLE$"

HalunaRoute5_Text_BugCatcher:
	.string "Fomantis sit in the jungle grass. They\n"
	.string "look like leaves until they suddenly\l"
	.string "stare at you!$"

HalunaRoute5_Text_Picnicker:
	.string "At night, Pokémon from the whole\n"
	.string "forest drink at this pond.$"
