HalunaPerlendorf_Perlenhalle_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaStory_Perlenhalle_OnTransition
	.byte 0

HalunaPerlendorf_Perlenhalle_EventScript_Npc1::
	msgbox HalunaPerlendorf_Perlenhalle_Text_Npc1, MSGBOX_NPC
	end

HalunaPerlendorf_Perlenhalle_Text_Npc1:
	.string "Welcome to Pearl Hall! Here we display\n"
	.string "the most beautiful pearls of the\l"
	.string "archipelago.$"

HalunaPerlendorf_Perlenhalle_EventScript_Npc2::
	msgbox HalunaPerlendorf_Perlenhalle_Text_Npc2, MSGBOX_NPC
	end

HalunaPerlendorf_Perlenhalle_Text_Npc2:
	.string "A Clamperl guarded this giant pearl for\n"
	.string "over a hundred years. It even glows in\l"
	.string "the dark!$"

HalunaPerlendorf_Perlenhalle_EventScript_Npc3::
	msgbox HalunaPerlendorf_Perlenhalle_Text_Npc3, MSGBOX_NPC
	end

HalunaPerlendorf_Perlenhalle_Text_Npc3:
	.string "I want to be a pearl diver too! But\n"
	.string "first I'm learning to swim.$"
