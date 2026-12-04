HalunaRoute6_MapScripts::
	.byte 0

HalunaRoute6_EventScript_SwimmerF::
	msgbox HalunaRoute6_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute6_EventScript_SwimmerM::
	msgbox HalunaRoute6_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute6_EventScript_Fisherman::
	msgbox HalunaRoute6_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute6_Text_SwimmerF:
	.string "To the west you can already see the\n"
	.string "yellow dunes of Sickle Isle!$"

HalunaRoute6_Text_SwimmerM:
	.string "A giant shadow just swam past beneath\n"
	.string "me. I'm swimming faster now!$"

HalunaRoute6_Text_Fisherman:
	.string "A Finizen bit today. It was faster than\n"
	.string "my rod!$"
