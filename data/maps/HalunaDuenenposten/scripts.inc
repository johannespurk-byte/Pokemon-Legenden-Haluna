HalunaDuenenposten_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaDuenenposten_OnTransition
	.byte 0

HalunaDuenenposten_OnTransition:
	setflag FLAG_VISITED_HALUNA_DUENENPOSTEN
	end

HalunaDuenenposten_EventScript_TownSign::
	msgbox HalunaDuenenposten_Text_TownSign, MSGBOX_SIGN
	end

HalunaDuenenposten_EventScript_Hiker::
	msgbox HalunaDuenenposten_Text_Hiker, MSGBOX_NPC
	end

HalunaDuenenposten_EventScript_Woman::
	msgbox HalunaDuenenposten_Text_Woman, MSGBOX_NPC
	end

HalunaDuenenposten_EventScript_Sailor::
	msgbox HalunaDuenenposten_Text_Sailor, MSGBOX_NPC
	end

HalunaDuenenposten_Text_TownSign:
	.string "DÜNENPOSTEN\n"
	.string "“Die letzte Oase vor der Wüste.”$"

HalunaDuenenposten_Text_Hiker:
	.string "Westlich von hier beginnt die\n"
	.string "Wüste von Route 7. Nimm genug\l"
	.string "Wasser mit!$"

HalunaDuenenposten_Text_Woman:
	.string "In der Oase leben Felino.\n"
	.string "Die sind giftig, aber sehr\l"
	.string "gemütlich.$"

HalunaDuenenposten_Text_Sailor:
	.string "Die Fähre nach Lianendorf fährt\n"
	.string "über Route 6 nach Osten.$"
