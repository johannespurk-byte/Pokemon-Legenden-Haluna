HalunaRoute7_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaRoute7_OnTransition
	.byte 0

HalunaRoute7_OnTransition:
	call HalunaStory_Route7_Guardian
	end

HalunaRoute7_EventScript_Sign::
	msgbox HalunaRoute7_Text_Sign, MSGBOX_SIGN
	end

HalunaRoute7_EventScript_Camper::
	msgbox HalunaRoute7_Text_Camper, MSGBOX_NPC
	end

HalunaRoute7_EventScript_RuinManiac::
	msgbox HalunaRoute7_Text_RuinManiac, MSGBOX_NPC
	end

HalunaRoute7_Text_Sign:
	.string "ROUTE 7\n"
	.string "North: STARHAVEN\l"
	.string "East: DUNE POST$"

HalunaRoute7_Text_Camper:
	.string "The sand is so hot I could cook eggs in\n"
	.string "it. A Capsakid tried it!$"

HalunaRoute7_Text_RuinManiac:
	.string "They say a giant Orthworm lies beneath\n"
	.string "these dunes. When it moves, the whole\l"
	.string "desert shakes!$"
