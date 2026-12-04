HalunaSalzhoehle_MapScripts::
	.byte 0

HalunaSalzhoehle_EventScript_Hiker::
	msgbox HalunaSalzhoehle_Text_Hiker, MSGBOX_NPC
	end

HalunaSalzhoehle_EventScript_Fisherman::
	msgbox HalunaSalzhoehle_Text_Fisherman, MSGBOX_NPC
	end

HalunaSalzhoehle_Text_Hiker:
	.string "The walls here are pure salt. Better not\n"
	.string "lick them. I already tried…$"

HalunaSalzhoehle_Text_Fisherman:
	.string "The salt lake is so salty you can almost\n"
	.string "walk on it. And still something bites\l"
	.string "here!$"
