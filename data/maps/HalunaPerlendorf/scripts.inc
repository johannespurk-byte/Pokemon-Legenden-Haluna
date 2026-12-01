HalunaPerlendorf_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPerlendorf_OnTransition
	.byte 0

HalunaPerlendorf_OnTransition:
	setflag FLAG_VISITED_HALUNA_PERLENDORF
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
	.string "PERLENDORF\n"
	.string "“Jede Welle bringt eine Perle.”$"

HalunaPerlendorf_Text_Diver:
	.string "Ich tauche jeden Morgen nach\n"
	.string "Perlen. Die Perlu hier helfen mir\l"
	.string "beim Suchen!$"

HalunaPerlendorf_Text_OldWoman:
	.string "Früher kamen Händler von allen\n"
	.string "Inseln, um unsere Perlen zu kaufen.\l"
	.string "Heute kommen nur noch Trainer.$"

HalunaPerlendorf_Text_Boy:
	.string "Im hohen Gras wohnen Krabbox! Sie\n"
	.string "boxen gegen die Palmen, bis die\l"
	.string "Kokosnüsse fallen.$"

HalunaPerlendorf_Text_Hiker:
	.string "In der Höhle da drüben leuchtet\n"
	.string "nachts etwas wie der Mond. Man\l"
	.string "nennt sie die Mondgrotte.$"
