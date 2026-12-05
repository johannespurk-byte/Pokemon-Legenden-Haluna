HalunaGlasstrand_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaStory_Glasstrand_OnTransition
	.byte 0

HalunaGlasstrand_EventScript_Camper::
	msgbox HalunaGlasstrand_Text_Camper, MSGBOX_NPC
	end

HalunaGlasstrand_EventScript_Fisherman::
	msgbox HalunaGlasstrand_Text_Fisherman, MSGBOX_NPC
	end

HalunaGlasstrand_EventScript_Picnicker::
	msgbox HalunaGlasstrand_Text_Picnicker, MSGBOX_NPC
	end

HalunaGlasstrand_Text_Camper:
	.string "This beach is made of volcanic glass. At\n"
	.string "sunset it sparkles like a thousand\l"
	.string "stars!$"

HalunaGlasstrand_Text_Fisherman:
	.string "The lagoon is as warm as a bathtub. The\n"
	.string "Pokémon in it still bite, though!$"

HalunaGlasstrand_Text_Picnicker:
	.string "Careful in the ash! Sizzlipede hide\n"
	.string "there. They're hotter than my tea!$"
