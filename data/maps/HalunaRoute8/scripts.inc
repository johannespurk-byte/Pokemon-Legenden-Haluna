HalunaRoute8_MapScripts::
	.byte 0

HalunaRoute8_EventScript_SwimmerM::
	msgbox HalunaRoute8_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute8_EventScript_SwimmerF::
	msgbox HalunaRoute8_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute8_EventScript_Fisherman::
	msgbox HalunaRoute8_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute8_EventScript_Tuber::
	msgbox HalunaRoute8_Text_Tuber, MSGBOX_NPC
	end

HalunaRoute8_Text_SwimmerM:
	.string "There's a reef in the middle of the sea.\n"
	.string "You can only get to the other side\l"
	.string "through three gaps!$"

HalunaRoute8_Text_SwimmerF:
	.string "Every day I swim a little closer to Sky\n"
	.string "Isle. Someday I'll make it!$"

HalunaRoute8_Text_Fisherman:
	.string "Dragalge bite out here. And if you're\n"
	.string "really lucky, even a Dratini!$"

HalunaRoute8_Text_Tuber:
	.string "From this sandbank you can see the\n"
	.string "clouds around the peak of Sky Isle!$"
