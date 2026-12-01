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
	.string "GIPFELLIGA\n"
	.string "“Über den Wolken wartet der Titel.”$"

HalunaGipfelliga_Text_CooltrainerM:
	.string "Ich habe alle fünf Inseln bereist,\n"
	.string "um hier oben zu stehen. Und jetzt\l"
	.string "zittern mir die Knie…$"

HalunaGipfelliga_Text_CooltrainerF:
	.string "Die Blumen hier oben blühen das\n"
	.string "ganze Jahr. Die Wolken geben ihnen\l"
	.string "genug Wasser.$"

HalunaGipfelliga_Text_OldMan:
	.string "Von hier oben sieht man das ganze\n"
	.string "Haluna-Archipel. Jede Insel hat\l"
	.string "ihre eigenen Pokémon!$"
