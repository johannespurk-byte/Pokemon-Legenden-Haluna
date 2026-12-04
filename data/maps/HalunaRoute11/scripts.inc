HalunaRoute11_MapScripts::
	.byte 0

HalunaRoute11_EventScript_SwimmerM::
	msgbox HalunaRoute11_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute11_EventScript_Fisherman::
	msgbox HalunaRoute11_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute11_EventScript_SwimmerF::
	msgbox HalunaRoute11_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute11_Text_SwimmerM:
	.string "See the dark clouds to the south?\n"
	.string "Stormrock lies beneath them. The rain\l"
	.string "never stops there!$"

HalunaRoute11_Text_Fisherman:
	.string "Eelektrik bite here during\n"
	.string "thunderstorms. The shock on the rod is\l"
	.string "no joke!$"

HalunaRoute11_Text_SwimmerF:
	.string "Swimming in the rain is wonderful! I'm\n"
	.string "wet anyway.$"
