HalunaUrzeitwald_MapScripts::
	.byte 0

HalunaUrzeitwald_EventScript_Sign::
	msgbox HalunaUrzeitwald_Text_Sign, MSGBOX_SIGN
	end

HalunaUrzeitwald_EventScript_Researcher::
	msgbox HalunaUrzeitwald_Text_Researcher, MSGBOX_NPC
	end

HalunaUrzeitwald_EventScript_Cooltrainer::
	msgbox HalunaUrzeitwald_Text_Cooltrainer, MSGBOX_NPC
	end

HalunaUrzeitwald_Text_Sign:
	.string "URZEITWALD\n"
	.string "Achtung: wilde Drachen-Pokémon!$"

HalunaUrzeitwald_Text_Researcher:
	.string "Dieser Wald hat sich seit Urzeiten\n"
	.string "nicht verändert. Hier leben die\l"
	.string "Vorfahren der stärksten Drachen.\p"
	.string "Mit etwas Glück siehst du sogar\n"
	.string "ein Dragoran oder Despotar!$"

HalunaUrzeitwald_Text_Cooltrainer:
	.string "Ganz im Norden steht ein alter\n"
	.string "Steinhügel. Er ist verschlossen,\l"
	.string "aber man hört etwas darin…$"
