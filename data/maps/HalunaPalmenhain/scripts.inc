HalunaPalmenhain_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPalmenhain_OnTransition
	.byte 0

HalunaPalmenhain_OnTransition:
	setflag FLAG_VISITED_HALUNA_PALMENHAIN
	end

HalunaPalmenhain_EventScript_TownSign::
	msgbox HalunaPalmenhain_Text_TownSign, MSGBOX_SIGN
	end

HalunaPalmenhain_EventScript_OldWoman::
	msgbox HalunaPalmenhain_Text_OldWoman, MSGBOX_NPC
	end

HalunaPalmenhain_EventScript_Sailor::
	msgbox HalunaPalmenhain_Text_Sailor, MSGBOX_NPC
	end

HalunaPalmenhain_EventScript_Girl::
	msgbox HalunaPalmenhain_Text_Girl, MSGBOX_NPC
	end

HalunaPalmenhain_Text_TownSign:
	.string "PALMENHAIN\n"
	.string "“Wo Blumen und Palmen tanzen.”$"

HalunaPalmenhain_Text_OldWoman:
	.string "In meiner Blumenwiese wohnt ein\n"
	.string "scheues Curelei. Es flieht, sobald\l"
	.string "jemand näher kommt.$"

HalunaPalmenhain_Text_Sailor:
	.string "Östlich von hier liegt Route 2.\n"
	.string "Ohne Surfer kommst du aber nicht\l"
	.string "bis zur Glutinsel.$"

HalunaPalmenhain_Text_Girl:
	.string "Die Palmen hier sind älter als das\n"
	.string "ganze Dorf!$"
