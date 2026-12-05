HalunaLianendorf_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaLianendorf_OnTransition
	.byte 0

HalunaLianendorf_OnTransition:
	setflag FLAG_VISITED_HALUNA_LIANENDORF
	call HalunaStory_Lianendorf_Treasure
	end

HalunaLianendorf_EventScript_TownSign::
	msgbox HalunaLianendorf_Text_TownSign, MSGBOX_SIGN
	end

HalunaLianendorf_EventScript_Boy::
	msgbox HalunaLianendorf_Text_Boy, MSGBOX_NPC
	end

HalunaLianendorf_EventScript_Woman::
	msgbox HalunaLianendorf_Text_Woman, MSGBOX_NPC
	end

HalunaLianendorf_EventScript_Sailor::
	msgbox HalunaLianendorf_Text_Sailor, MSGBOX_NPC
	end

HalunaLianendorf_Text_TownSign:
	.string "VINEVILLE\n"
	.string "“We live with the Pokémon\l"
	.string "in the treetops.”$"

HalunaLianendorf_Text_Boy:
	.string "I can climb faster than a Passimian!\n"
	.string "Well, almost.$"

HalunaLianendorf_Text_Woman:
	.string "There are old ruins in the jungle south\n"
	.string "of the village. They say they're\l"
	.string "haunted…$"

HalunaLianendorf_Text_Sailor:
	.string "West of here lies Route 6. It leads\n"
	.string "across the sea to Sickle Isle.$"
