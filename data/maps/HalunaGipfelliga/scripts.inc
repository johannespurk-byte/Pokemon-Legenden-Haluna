HalunaGipfelliga_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaGipfelliga_OnTransition
	.byte 0

HalunaGipfelliga_OnTransition:
	setflag FLAG_VISITED_HALUNA_GIPFELLIGA
	end

HalunaGipfelliga_EventScript_Sign::
	msgbox HalunaGipfelliga_Text_Sign, MSGBOX_SIGN
	end

HalunaGipfelliga_EventScript_CooltrainerM::
	msgbox HalunaGipfelliga_Text_CooltrainerM, MSGBOX_NPC
	end

HalunaGipfelliga_EventScript_CooltrainerF::
	msgbox HalunaGipfelliga_Text_CooltrainerF, MSGBOX_NPC
	end

HalunaGipfelliga_EventScript_OldMan::
	msgbox HalunaGipfelliga_Text_OldMan, MSGBOX_NPC
	end

HalunaGipfelliga_Text_Sign:
	.string "SUMMIT LEAGUE\n"
	.string "“Above the clouds, the title awaits.”$"

HalunaGipfelliga_Text_CooltrainerM:
	.string "I traveled all five islands to stand up\n"
	.string "here. And now my knees are shaking…$"

HalunaGipfelliga_Text_CooltrainerF:
	.string "The flowers up here bloom all year\n"
	.string "round. The clouds give them enough\l"
	.string "water.$"

HalunaGipfelliga_Text_OldMan:
	.string "From up here you can see the whole\n"
	.string "Haluna Archipelago. Every island has\l"
	.string "its own Pokémon!$"
