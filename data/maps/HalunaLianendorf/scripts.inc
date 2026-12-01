HalunaLianendorf_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaLianendorf_OnTransition
	.byte 0

HalunaLianendorf_OnTransition:
	setflag FLAG_VISITED_HALUNA_LIANENDORF
	end

HalunaLianendorf_EventScript_TownSign::
	msgbox HalunaLianendorf_Text_TownSign, MSGBOX_SIGN
	end

HalunaLianendorf_EventScript_Boy::
	msgbox HalunaLianendorf_Text_Boy, MSGBOX_NPC
	end

HalunaLianendorf_EventScript_Woman::
	msgbox HalunaLianendorf_Text_Woman, MSGBOX_NPC
	end

HalunaLianendorf_EventScript_Sailor::
	msgbox HalunaLianendorf_Text_Sailor, MSGBOX_NPC
	end

HalunaLianendorf_Text_TownSign:
	.string "LIANENDORF\n"
	.string "“Wir wohnen mit den Pokémon in\l"
	.string "den Baumkronen.”$"

HalunaLianendorf_Text_Boy:
	.string "Ich kann schneller klettern als\n"
	.string "ein Passimian! Na gut, fast.$"

HalunaLianendorf_Text_Woman:
	.string "Im Dschungel südlich vom Dorf\n"
	.string "liegen alte Ruinen. Dort spukt es\l"
	.string "angeblich ...$"

HalunaLianendorf_Text_Sailor:
	.string "Westlich von hier liegt Route 6.\n"
	.string "Sie führt übers Meer bis zur\l"
	.string "Sichelinsel.$"
