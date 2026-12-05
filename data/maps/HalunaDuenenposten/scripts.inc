HalunaDuenenposten_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaDuenenposten_OnTransition
	.byte 0

HalunaDuenenposten_OnTransition:
	setflag FLAG_VISITED_HALUNA_DUENENPOSTEN
	call HalunaStory_Duenenposten_Treasure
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
	.string "DUNE POST\n"
	.string "“The last oasis before the desert.”$"

HalunaDuenenposten_Text_Hiker:
	.string "West of here, the desert of Route 7\n"
	.string "begins. Take plenty of water!$"

HalunaDuenenposten_Text_Woman:
	.string "Paldean Wooper live in the oasis.\n"
	.string "They're poisonous, but very laid-back.$"

HalunaDuenenposten_Text_Sailor:
	.string "The ferry to Vineville goes east across\n"
	.string "Route 6.$"
