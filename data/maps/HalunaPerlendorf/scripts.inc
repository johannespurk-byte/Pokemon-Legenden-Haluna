HalunaPerlendorf_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPerlendorf_OnTransition
	.byte 0

HalunaPerlendorf_OnTransition:
	setflag FLAG_VISITED_HALUNA_PERLENDORF
	call HalunaStory_Perlendorf_Tourney
	end

HalunaPerlendorf_EventScript_TownSign::
	msgbox HalunaPerlendorf_Text_TownSign, MSGBOX_SIGN
	end

HalunaPerlendorf_EventScript_Diver::
	msgbox HalunaPerlendorf_Text_Diver, MSGBOX_NPC
	end

HalunaPerlendorf_EventScript_OldWoman::
	msgbox HalunaPerlendorf_Text_OldWoman, MSGBOX_NPC
	end

HalunaPerlendorf_EventScript_Boy::
	msgbox HalunaPerlendorf_Text_Boy, MSGBOX_NPC
	end

HalunaPerlendorf_EventScript_Hiker::
	msgbox HalunaPerlendorf_Text_Hiker, MSGBOX_NPC
	end

HalunaPerlendorf_Text_TownSign:
	.string "PEARLTON\n"
	.string "“Every wave brings a pearl.”$"

HalunaPerlendorf_Text_Diver:
	.string "I dive for pearls every morning. The\n"
	.string "Clamperl here help me search!$"

HalunaPerlendorf_Text_OldWoman:
	.string "Merchants used to come from every\n"
	.string "island to buy our pearls. Today only\l"
	.string "Trainers come.$"

HalunaPerlendorf_Text_Boy:
	.string "Crabrawler live in the tall grass! They\n"
	.string "punch the palm trees until the\l"
	.string "coconuts fall.$"

HalunaPerlendorf_Text_Hiker:
	.string "At night, something glows like the moon\n"
	.string "in that cave over there. People call it\l"
	.string "the Moon Grotto.$"
