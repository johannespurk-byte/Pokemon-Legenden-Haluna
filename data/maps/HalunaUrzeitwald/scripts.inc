HalunaUrzeitwald_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaStory_Urzeitwald_OnTransition
	.byte 0

HalunaUrzeitwald_EventScript_Sign::
	msgbox HalunaUrzeitwald_Text_Sign, MSGBOX_SIGN
	end

HalunaUrzeitwald_EventScript_Researcher::
	msgbox HalunaUrzeitwald_Text_Researcher, MSGBOX_NPC
	end

HalunaUrzeitwald_EventScript_Cooltrainer::
	msgbox HalunaUrzeitwald_Text_Cooltrainer, MSGBOX_NPC
	end

HalunaUrzeitwald_Text_Sign:
	.string "PRIMEVAL FOREST\n"
	.string "Warning: wild Dragon Pokémon!$"

HalunaUrzeitwald_Text_Researcher:
	.string "This forest hasn't changed since\n"
	.string "ancient times. The ancestors of the\l"
	.string "strongest dragons live here.\p"
	.string "With a bit of luck, you might even see a\n"
	.string "Dragonite or Tyranitar!$"

HalunaUrzeitwald_Text_Cooltrainer:
	.string "Far to the north stands an old stone\n"
	.string "mound. It's sealed, but you can hear\l"
	.string "something inside…$"
