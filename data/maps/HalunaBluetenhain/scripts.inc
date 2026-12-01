HalunaBluetenhain_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaBluetenhain_OnTransition
	.byte 0

HalunaBluetenhain_OnTransition:
	setflag FLAG_VISITED_HALUNA_BLUETENHAIN
	end

HalunaBluetenhain_EventScript_TownSign::
	msgbox HalunaBluetenhain_Text_TownSign, MSGBOX_SIGN
	end

HalunaBluetenhain_EventScript_Lass::
	msgbox HalunaBluetenhain_Text_Lass, MSGBOX_NPC
	end

HalunaBluetenhain_EventScript_OldWoman::
	msgbox HalunaBluetenhain_Text_OldWoman, MSGBOX_NPC
	end

HalunaBluetenhain_EventScript_BugCatcher::
	msgbox HalunaBluetenhain_Text_BugCatcher, MSGBOX_NPC
	end

HalunaBluetenhain_EventScript_Girl::
	msgbox HalunaBluetenhain_Text_Girl, MSGBOX_NPC
	end

HalunaBluetenhain_Text_TownSign:
	.string "BLÜTENHAIN\n"
	.string "“Hier blüht es das ganze Jahr.”$"

HalunaBluetenhain_Text_Lass:
	.string "Jede Blume hier hat ihr eigenes\n"
	.string "Flabébé. Ich habe schon fünf\l"
	.string "Farben gezählt!$"

HalunaBluetenhain_Text_OldWoman:
	.string "Im Teich wachsen Seerosen. Darauf\n"
	.string "sitzen manchmal Loturzel und\l"
	.string "sonnen sich.$"

HalunaBluetenhain_Text_BugCatcher:
	.string "In den Blumenwiesen leben Wommel!\n"
	.string "Sie sind winzig, aber stechen\l"
	.string "ganz schön zu.$"

HalunaBluetenhain_Text_Girl:
	.string "Ein Curelei hat mir einen\n"
	.string "Blumenkranz geschenkt. Ich trage\l"
	.string "ihn jeden Tag!$"
