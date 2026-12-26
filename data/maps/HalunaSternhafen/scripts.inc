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
	lock
	faceplayer
	goto_if_set FLAG_IS_CHAMPION, HalunaSternhafen_EventScript_FerryOffer
	msgbox HalunaSternhafen_Text_FerrySailor, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_EventScript_FerryOffer::
	msgbox HalunaSternhafen_Text_FerryOffer, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HalunaSternhafen_EventScript_FerryDecline
	msgbox HalunaSternhafen_Text_FerryGo, MSGBOX_DEFAULT
	closemessage
	warp MAP_HALUNA_STERNENATOLL, 14, 17
	waitstate
	release
	end

HalunaSternhafen_EventScript_FerryDecline::
	msgbox HalunaSternhafen_Text_FerryDecline, MSGBOX_DEFAULT
	release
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
	goto HalunaSide_Horsea   @ tools/haluna_quests/sidequests.py

HalunaSternhafen_EventScript_OldMan::
	msgbox HalunaSternhafen_Text_OldMan, MSGBOX_NPC
	end

HalunaSternhafen_Text_FerryOffer:
	.string "Ah, the new CHAMPION! My boat now sails\n"
	.string "to STAR ATOLL.\p"
	.string "Pokémon live there that you can't see\n"
	.string "anywhere else. Want to come along?$"

HalunaSternhafen_Text_FerryGo:
	.string "Cast off! Hold on tight!$"

HalunaSternhafen_Text_FerryDecline:
	.string "No problem. I'll wait here whenever\n"
	.string "you're ready.$"

HalunaSternhafen_Text_TownSign:
	.string "STARHAVEN\n"
	.string "“Where ships follow the stars.”$"

HalunaSternhafen_Text_ParkSign:
	.string "STAR PARK\n"
	.string "Please don't feed the wild Pokémon!$"

HalunaSternhafen_Text_FerrySailor:
	.string "Route 8 begins behind the harbor. Far\n"
	.string "to the east, Sky Isle rises from the\l"
	.string "sea. Only those who can surf get there!$"

HalunaSternhafen_Text_Fisherman:
	.string "Finizen and Tatsugiri bite in the\n"
	.string "harbor basin. Sometimes even a huge\l"
	.string "fish!$"

HalunaSternhafen_Text_Merchant:
	.string "Fresh Berries from the market! Sadly, a\n"
	.string "Squawkabilly already stole the best\l"
	.string "ones.$"

HalunaSternhafen_Text_Woman:
	.string "At night the stars are reflected in the\n"
	.string "harbor basin. That's how the city got\l"
	.string "its name.$"

HalunaSternhafen_Text_Kid:
	.string "Alolan Meowth live in Star Park. They\n"
	.string "always steal my snacks!$"

HalunaSternhafen_Text_OldMan:
	.string "The desert lies to the south. On the\n"
	.string "coast to the west, there's said to be a\l"
	.string "cave of pure salt.$"
