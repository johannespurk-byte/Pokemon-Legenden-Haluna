HalunaSternenatoll_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSternenatoll_OnTransition
	.byte 0

HalunaSternenatoll_OnTransition:
	setflag FLAG_VISITED_HALUNA_STERNENATOLL
	end

HalunaSternenatoll_EventScript_Sign::
	msgbox HalunaSternenatoll_Text_Sign, MSGBOX_SIGN
	end

HalunaSternenatoll_EventScript_Sailor::
	lock
	faceplayer
	msgbox HalunaSternenatoll_Text_Sailor, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HalunaSternenatoll_EventScript_SailorStay
	closemessage
	warp MAP_HALUNA_STERNHAFEN, 26, 6
	waitstate
	release
	end

HalunaSternenatoll_EventScript_SailorStay::
	msgbox HalunaSternenatoll_Text_SailorStay, MSGBOX_DEFAULT
	release
	end

HalunaSternenatoll_EventScript_Cooltrainer::
	msgbox HalunaSternenatoll_Text_Cooltrainer, MSGBOX_NPC
	end

HalunaSternenatoll_EventScript_Expert::
	msgbox HalunaSternenatoll_Text_Expert, MSGBOX_NPC
	end

HalunaSternenatoll_Text_Sign:
	.string "STERNENATOLL\n"
	.string "“Nur für Champions.”$"

HalunaSternenatoll_Text_Sailor:
	.string "Zurück nach Sternhafen?$"

HalunaSternenatoll_Text_SailorStay:
	.string "Gut, ich warte am Steg.$"

HalunaSternenatoll_Text_Cooltrainer:
	.string "Hinter dem Atoll liegt ein uralter\n"
	.string "Wald. Dort leben Drachen-Pokémon\l"
	.string "wie vor tausend Jahren!$"

HalunaSternenatoll_Text_Expert:
	.string "Man sagt, die vier Wächter des\n"
	.string "Archipels schlafen in einem Schrein\l"
	.string "auf dieser Insel.$"
