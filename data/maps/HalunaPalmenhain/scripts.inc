HalunaPalmenhain_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPalmenhain_OnTransition
	.byte 0

HalunaPalmenhain_OnTransition:
	setflag FLAG_VISITED_HALUNA_PALMENHAIN
	call HalunaStory_Palmenhain_Tourney
	end

HalunaPalmenhain_EventScript_TownSign::
	msgbox HalunaPalmenhain_Text_TownSign, MSGBOX_SIGN
	end

HalunaPalmenhain_EventScript_OldWoman::
	msgbox HalunaPalmenhain_Text_OldWoman, MSGBOX_NPC
	end

HalunaPalmenhain_EventScript_Sailor::
	msgbox HalunaPalmenhain_Text_Sailor, MSGBOX_NPC
	end

HalunaPalmenhain_EventScript_Girl::
	msgbox HalunaPalmenhain_Text_Girl, MSGBOX_NPC
	end

HalunaPalmenhain_Text_TownSign:
	.string "PALMGROVE\n"
	.string "“Where flowers and palms dance.”$"

HalunaPalmenhain_Text_OldWoman:
	.string "A shy Comfey lives in my flower meadow.\n"
	.string "It flees as soon as anyone comes near.$"

HalunaPalmenhain_Text_Sailor:
	.string "Route 2 lies east of here. But without\n"
	.string "Surf, you can't reach Ember Isle.$"

HalunaPalmenhain_Text_Girl:
	.string "The palms here are older than the whole\n"
	.string "village!$"
