HalunaSalzhoehle_Kristallkammer_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaStory_Kammer_OnTransition
	.byte 0

HalunaSalzhoehleKammer_EventScript_Scientist::
	msgbox HalunaSalzhoehleKammer_Text_Scientist, MSGBOX_NPC
	end

HalunaSalzhoehleKammer_Text_Scientist:
	.string "These crystals are salt that has grown\n"
	.string "over thousands of years.\p"
	.string "The Pokémon here eat it. That's why\n"
	.string "they're so sturdy!$"
