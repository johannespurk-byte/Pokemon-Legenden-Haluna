HalunaRoute9_MapScripts::
	.byte 0

HalunaRoute9_EventScript_SwimmerF::
	msgbox HalunaRoute9_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute9_EventScript_SwimmerM::
	msgbox HalunaRoute9_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute9_EventScript_Fisherman::
	msgbox HalunaRoute9_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute9_EventScript_Tuber::
	msgbox HalunaRoute9_Text_Tuber, MSGBOX_NPC
	end

HalunaRoute9_Text_SwimmerF:
	.string "The rocks here form a channel. Follow it\n"
	.string "and you'll safely reach Pearlton!$"

HalunaRoute9_Text_SwimmerM:
	.string "At night, Chinchou glow underwater\n"
	.string "here. It looks like a starry sky in the\l"
	.string "sea!$"

HalunaRoute9_Text_Fisherman:
	.string "I once saw a Wailord here with my Super\n"
	.string "Rod. I didn't catch it, of course…$"

HalunaRoute9_Text_Tuber:
	.string "I'm waiting for low tide. Then I can\n"
	.string "walk all the way to Pearlton!\l"
	.string "…I think.$"
