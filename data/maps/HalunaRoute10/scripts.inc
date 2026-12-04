HalunaRoute10_MapScripts::
	.byte 0

HalunaRoute10_EventScript_SwimmerF::
	msgbox HalunaRoute10_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute10_EventScript_SwimmerM::
	msgbox HalunaRoute10_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute10_EventScript_Picnicker::
	msgbox HalunaRoute10_Text_Picnicker, MSGBOX_NPC
	end

HalunaRoute10_Text_SwimmerF:
	.string "Can you smell that? The wind carries\n"
	.string "the scent of flowers from Bloomgrove\l"
	.string "all the way out to sea!$"

HalunaRoute10_Text_SwimmerM:
	.string "Alomomola swim around here in a heart\n"
	.string "shape. Well, almost.$"

HalunaRoute10_Text_Picnicker:
	.string "A picnic on a sandbank! Only the Wingull\n"
	.string "keep trying to steal my sandwich.$"
