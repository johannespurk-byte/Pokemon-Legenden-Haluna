HalunaAschental_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaAschental_OnTransition
	.byte 0

HalunaAschental_OnTransition:
	setflag FLAG_VISITED_HALUNA_ASCHENTAL
	end

HalunaAschental_EventScript_TownSign::
	msgbox HalunaAschental_Text_TownSign, MSGBOX_SIGN
	end

HalunaAschental_EventScript_OldMan::
	msgbox HalunaAschental_Text_OldMan, MSGBOX_NPC
	end

HalunaAschental_EventScript_Hiker::
	msgbox HalunaAschental_Text_Hiker, MSGBOX_NPC
	end

HalunaAschental_EventScript_Sailor::
	msgbox HalunaAschental_Text_Sailor, MSGBOX_NPC
	end

HalunaAschental_Text_TownSign:
	.string "ASCHENTAL\n"
	.string "“Am Fuß des grollenden Berges.”$"

HalunaAschental_Text_OldMan:
	.string "Der Vulkan spuckt jeden Tag ein\n"
	.string "bisschen Asche. Unsere Dächer sind\l"
	.string "deshalb alle aus Stroh!$"

HalunaAschental_Text_Hiker:
	.string "Östlich von hier führt Route 3 an\n"
	.string "den Glutkrater vorbei bis nach\l"
	.string "Thermalstadt. Pass auf Salandit auf!$"

HalunaAschental_Text_Sailor:
	.string "Mit dem Boot sind es nur ein paar\n"
	.string "Stunden bis Palmenhain.$"
