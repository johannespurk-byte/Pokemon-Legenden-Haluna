HalunaHimmelspfad_MapScripts::
	.byte 0

HalunaHimmelspfad_EventScript_Sign::
	msgbox HalunaHimmelspfad_Text_Sign, MSGBOX_SIGN
	end

HalunaHimmelspfad_EventScript_Hiker::
	msgbox HalunaHimmelspfad_Text_Hiker, MSGBOX_NPC
	end

HalunaHimmelspfad_EventScript_BlackBelt::
	msgbox HalunaHimmelspfad_Text_BlackBelt, MSGBOX_NPC
	end

HalunaHimmelspfad_EventScript_Expert::
	msgbox HalunaHimmelspfad_Text_Expert, MSGBOX_NPC
	end

HalunaHimmelspfad_Text_Sign:
	.string "HIMMELSPFAD\n"
	.string "Norden: GIPFELLIGA\l"
	.string "Nur für Trainer mit acht Siegeln!$"

HalunaHimmelspfad_Text_Hiker:
	.string "Je höher man steigt, desto dichter\n"
	.string "wird der Nebel. Und desto stärker\l"
	.string "werden die Pokémon!$"

HalunaHimmelspfad_Text_BlackBelt:
	.string "Ich trainiere hier mit einem\n"
	.string "Grandiras. Seine Schuppen klingen\l"
	.string "wie Becken beim Kampf!$"

HalunaHimmelspfad_Text_Expert:
	.string "In diesem Bergsee leben Dratini.\n"
	.string "Man sagt, sie seien vom Himmel\l"
	.string "gefallen wie Meteno.$"
