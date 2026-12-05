HalunaHimmelspfad_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaStory_Himmelspfad_OnTransition
	.byte 0

HalunaHimmelspfad_EventScript_Sign::
	msgbox HalunaHimmelspfad_Text_Sign, MSGBOX_SIGN
	end

HalunaHimmelspfad_EventScript_Hiker::
	msgbox HalunaHimmelspfad_Text_Hiker, MSGBOX_NPC
	end

HalunaHimmelspfad_EventScript_BlackBelt::
	msgbox HalunaHimmelspfad_Text_BlackBelt, MSGBOX_NPC
	end

HalunaHimmelspfad_EventScript_Expert::
	msgbox HalunaHimmelspfad_Text_Expert, MSGBOX_NPC
	end

HalunaHimmelspfad_Text_Sign:
	.string "SKY PATH\n"
	.string "North: SUMMIT LEAGUE\l"
	.string "Only for Trainers with eight seals!$"

HalunaHimmelspfad_Text_Hiker:
	.string "The higher you climb, the thicker the\n"
	.string "mist gets. And the stronger the\l"
	.string "Pokémon!$"

HalunaHimmelspfad_Text_BlackBelt:
	.string "I train here with a Kommo-o. Its scales\n"
	.string "clang like cymbals in battle!$"

HalunaHimmelspfad_Text_Expert:
	.string "Dratini live in this mountain lake. They\n"
	.string "say they fell from the sky, like Minior.$"
