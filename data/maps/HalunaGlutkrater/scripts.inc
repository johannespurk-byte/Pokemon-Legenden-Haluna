HalunaGlutkrater_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaStory_Glutkrater_OnTransition
	.byte 0

HalunaGlutkrater_EventScript_Hiker::
	msgbox HalunaGlutkrater_Text_Hiker, MSGBOX_NPC
	end

HalunaGlutkrater_Text_Hiker:
	.string "Phew, it's hot in here! I saw a\n"
	.string "Turtonator sleeping by the lava lake.\l"
	.string "Don't wake it up!$"
