HalunaRoute2_MapScripts::
	.byte 0

HalunaRoute2_EventScript_SwimmerM::
	msgbox HalunaRoute2_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute2_EventScript_SwimmerF::
	msgbox HalunaRoute2_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute2_Text_SwimmerM:
	.string "Siehst du die Rauchwolke im Osten?\n"
	.string "Das ist der Vulkan der Glutinsel!$"

HalunaRoute2_Text_SwimmerF:
	.string "Wenn das Wasser plötzlich brodelt,\n"
	.string "ist ein ganzer Schwarm Wishiwashi\l"
	.string "in der Nähe. Lieber weiterschwimmen!$"
