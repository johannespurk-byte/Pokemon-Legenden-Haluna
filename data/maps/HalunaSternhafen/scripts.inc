HalunaSternhafen_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSternhafen_OnTransition
	.byte 0

HalunaSternhafen_OnTransition:
	setflag FLAG_VISITED_HALUNA_STERNHAFEN
	end

HalunaSternhafen_EventScript_TownSign::
	msgbox HalunaSternhafen_Text_TownSign, MSGBOX_SIGN
	end

HalunaSternhafen_EventScript_ParkSign::
	msgbox HalunaSternhafen_Text_ParkSign, MSGBOX_SIGN
	end

HalunaSternhafen_EventScript_FerrySailor::
	msgbox HalunaSternhafen_Text_FerrySailor, MSGBOX_NPC
	end

HalunaSternhafen_EventScript_Fisherman::
	msgbox HalunaSternhafen_Text_Fisherman, MSGBOX_NPC
	end

HalunaSternhafen_EventScript_Merchant::
	msgbox HalunaSternhafen_Text_Merchant, MSGBOX_NPC
	end

HalunaSternhafen_EventScript_Woman::
	msgbox HalunaSternhafen_Text_Woman, MSGBOX_NPC
	end

HalunaSternhafen_EventScript_Kid::
	msgbox HalunaSternhafen_Text_Kid, MSGBOX_NPC
	end

HalunaSternhafen_EventScript_OldMan::
	msgbox HalunaSternhafen_Text_OldMan, MSGBOX_NPC
	end

HalunaSternhafen_Text_TownSign:
	.string "STERNHAFEN\n"
	.string "“Wo Schiffe den Sternen folgen.”$"

HalunaSternhafen_Text_ParkSign:
	.string "STERNPARK\n"
	.string "Bitte keine wilden Pokémon füttern!$"

HalunaSternhafen_Text_FerrySailor:
	.string "Hinter dem Hafen beginnt Route 8.\n"
	.string "Ganz im Osten ragt die Himmelsinsel\l"
	.string "aus dem Meer. Nur wer surfen kann,\l"
	.string "kommt dorthin!$"

HalunaSternhafen_Text_Fisherman:
	.string "Im Hafenbecken beißen Agiluza und\n"
	.string "Nigiragi. Manchmal sogar ein\l"
	.string "Riesenfisch!$"

HalunaSternhafen_Text_Merchant:
	.string "Frische Beeren vom Markt! Leider\n"
	.string "hat ein Squawkabilly die besten\l"
	.string "schon gestohlen.$"

HalunaSternhafen_Text_Woman:
	.string "Nachts spiegeln sich die Sterne im\n"
	.string "Hafenbecken. Daher hat die Stadt\l"
	.string "ihren Namen.$"

HalunaSternhafen_Text_Kid:
	.string "Im Sternpark leben Alola-Mauzi.\n"
	.string "Sie klauen mir immer die Snacks!$"

HalunaSternhafen_Text_OldMan:
	.string "Im Süden liegt die Wüste. Im Westen\n"
	.string "an der Küste soll es eine Höhle aus\l"
	.string "reinem Salz geben.$"
