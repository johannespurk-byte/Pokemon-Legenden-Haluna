HalunaFallhoehe_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaFallhoehe_OnTransition
	.byte 0

HalunaFallhoehe_OnTransition:
	setflag FLAG_VISITED_HALUNA_FALLHOEHE
	end

HalunaFallhoehe_EventScript_TownSign::
	msgbox HalunaFallhoehe_Text_TownSign, MSGBOX_SIGN
	end

HalunaFallhoehe_EventScript_Fisherman::
	msgbox HalunaFallhoehe_Text_Fisherman, MSGBOX_NPC
	end

HalunaFallhoehe_EventScript_Girl::
	msgbox HalunaFallhoehe_Text_Girl, MSGBOX_NPC
	end

HalunaFallhoehe_EventScript_Sailor::
	msgbox HalunaFallhoehe_Text_Sailor, MSGBOX_NPC
	end

HalunaFallhoehe_Text_TownSign:
	.string "FALLHÖHE\n"
	.string "“Wo der Nebel vom Wasserfall kommt.”$"

HalunaFallhoehe_Text_Fisherman:
	.string "Im Becken unter dem Wasserfall\n"
	.string "schwimmen sogar Barschuft!$"

HalunaFallhoehe_Text_Girl:
	.string "Der Nebel hier kommt vom Wasserfall.\n"
	.string "Im Wald dahinter wird er noch\l"
	.string "dichter. Verlauf dich nicht!$"

HalunaFallhoehe_Text_Sailor:
	.string "Die Fähre zurück nach Thermalstadt\n"
	.string "fährt, sobald sich der Nebel lichtet.$"
