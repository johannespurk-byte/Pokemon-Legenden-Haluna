HalunaRoute12_MapScripts::
	.byte 0

HalunaRoute12_EventScript_SwimmerF::
	msgbox HalunaRoute12_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute12_EventScript_Tuber::
	msgbox HalunaRoute12_Text_Tuber, MSGBOX_NPC
	end

HalunaRoute12_EventScript_SwimmerM::
	msgbox HalunaRoute12_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute12_Text_SwimmerF:
	.string "The water gets warmer the closer you\n"
	.string "get to Glass Beach. Almost like a hot\l"
	.string "spring!$"

HalunaRoute12_Text_Tuber:
	.string "See the smoke cloud to the south?\n"
	.string "There's a little volcanic island there!$"

HalunaRoute12_Text_SwimmerM:
	.string "Mareanie swim around here. Don't touch\n"
	.string "their spikes!$"
