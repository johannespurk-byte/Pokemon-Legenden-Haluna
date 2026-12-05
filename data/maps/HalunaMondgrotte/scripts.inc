HalunaMondgrotte_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaStory_Mondgrotte_OnTransition
	.byte 0

HalunaMondgrotte_EventScript_Psychic::
	msgbox HalunaMondgrotte_Text_Psychic, MSGBOX_NPC
	end

HalunaMondgrotte_EventScript_HexManiac::
	msgbox HalunaMondgrotte_Text_HexManiac, MSGBOX_NPC
	end

HalunaMondgrotte_Text_Psychic:
	.string "This little island lies right in the\n"
	.string "middle of Moon Lake. At full moon,\l"
	.string "Clefairy dance here!$"

HalunaMondgrotte_Text_HexManiac:
	.string "Hehehe… In the darkness, Lunatone and\n"
	.string "Solrock glow. But never both at once…$"
