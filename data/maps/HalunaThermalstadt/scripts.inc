HalunaThermalstadt_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaThermalstadt_OnTransition
	.byte 0

HalunaThermalstadt_OnTransition:
	setflag FLAG_VISITED_HALUNA_THERMALSTADT
	end

HalunaThermalstadt_EventScript_CitySign::
	msgbox HalunaThermalstadt_Text_CitySign, MSGBOX_SIGN
	end

HalunaThermalstadt_EventScript_Bather::
	msgbox HalunaThermalstadt_Text_Bather, MSGBOX_NPC
	end

HalunaThermalstadt_EventScript_Gentleman::
	msgbox HalunaThermalstadt_Text_Gentleman, MSGBOX_NPC
	end

HalunaThermalstadt_EventScript_Sailor::
	msgbox HalunaThermalstadt_Text_Sailor, MSGBOX_NPC
	end

HalunaThermalstadt_EventScript_Girl::
	msgbox HalunaThermalstadt_Text_Girl, MSGBOX_NPC
	end

HalunaThermalstadt_Text_CitySign:
	.string "THERMAL CITY\n"
	.string "“Hot springs for people and Pokémon.”$"

HalunaThermalstadt_Text_Bather:
	.string "Ahhh… The springs are heated directly\n"
	.string "by the volcano. Wonderful!$"

HalunaThermalstadt_Text_Gentleman:
	.string "Thermal City is the most famous spa\n"
	.string "town in the Haluna Archipelago. Even\l"
	.string "Pokémon come to bathe!$"

HalunaThermalstadt_Text_Sailor:
	.string "Route 4 lies south of here. Beyond it,\n"
	.string "the mist over Mistwood Isle.$"

HalunaThermalstadt_Text_Girl:
	.string "A Togedemaru curled up in the spring\n"
	.string "and fell asleep!$"
