HalunaSturmfels_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaStory_Sturmfels_OnTransition
	.byte 0

HalunaSturmfels_EventScript_Scientist::
	msgbox HalunaSturmfels_Text_Scientist, MSGBOX_NPC
	end

HalunaSturmfels_EventScript_Hiker::
	msgbox HalunaSturmfels_Text_Hiker, MSGBOX_NPC
	end

HalunaSturmfels_Text_Scientist:
	.string "Lightning strikes over Stormrock\n"
	.string "almost every day. The Electric Pokémon\l"
	.string "here charge up on it!$"

HalunaSturmfels_Text_Hiker:
	.string "In weather like this, only Murkrow and\n"
	.string "Corviknight fly. Even the Wingull stay\l"
	.string "home.$"
