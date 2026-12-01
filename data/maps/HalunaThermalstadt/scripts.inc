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
	.string "THERMALSTADT\n"
	.string "“Heiße Quellen für Mensch und Pokémon.”$"

HalunaThermalstadt_Text_Bather:
	.string "Ahhh ... Die Quellen werden direkt\n"
	.string "vom Vulkan geheizt. Herrlich!$"

HalunaThermalstadt_Text_Gentleman:
	.string "Thermalstadt ist der berühmteste\n"
	.string "Kurort des Haluna-Archipels.\l"
	.string "Sogar Pokémon kommen zum Baden!$"

HalunaThermalstadt_Text_Sailor:
	.string "Südlich von hier liegt Route 4.\n"
	.string "Dahinter der Nebel über der\l"
	.string "Nebelwaldinsel.$"

HalunaThermalstadt_Text_Girl:
	.string "Ein Togedemaru hat sich in der\n"
	.string "Quelle eingerollt und schläft!$"
