HalunaRoute2_MapScripts::
	.byte 0

HalunaRoute2_EventScript_SwimmerM::
	msgbox HalunaRoute2_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute2_EventScript_SwimmerF::
	msgbox HalunaRoute2_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute2_Text_SwimmerM:
	.string "See the smoke cloud to the east?\n"
	.string "That's the volcano on Ember Isle!$"

HalunaRoute2_Text_SwimmerF:
	.string "When the water suddenly bubbles, a\n"
	.string "whole school of Wishiwashi is nearby.\l"
	.string "Better keep swimming!$"
