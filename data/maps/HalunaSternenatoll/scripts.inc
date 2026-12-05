HalunaSternenatoll_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSternenatoll_OnTransition
	.byte 0

HalunaSternenatoll_OnTransition:
	setflag FLAG_VISITED_HALUNA_STERNENATOLL
	call HalunaStory_Sternenatoll_Rift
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
	.string "STAR ATOLL\n"
	.string "“For Champions only.”$"

HalunaSternenatoll_Text_Sailor:
	.string "Back to Starhaven?$"

HalunaSternenatoll_Text_SailorStay:
	.string "All right, I'll wait at the pier.$"

HalunaSternenatoll_Text_Cooltrainer:
	.string "Beyond the atoll lies an ancient\n"
	.string "forest. Dragon Pokémon live there just\l"
	.string "like a thousand years ago!$"

HalunaSternenatoll_Text_Expert:
	.string "They say the four guardians of the\n"
	.string "archipelago sleep in a shrine on this\l"
	.string "island.$"
