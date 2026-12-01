HalunaRoute11_MapScripts::
	.byte 0

HalunaRoute11_EventScript_SwimmerM::
	msgbox HalunaRoute11_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute11_EventScript_Fisherman::
	msgbox HalunaRoute11_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute11_EventScript_SwimmerF::
	msgbox HalunaRoute11_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute11_Text_SwimmerM:
	.string "Siehst du die dunklen Wolken im\n"
	.string "Süden? Darunter liegt Sturmfels.\l"
	.string "Dort hört der Regen nie auf!$"

HalunaRoute11_Text_Fisherman:
	.string "Bei Gewitter beißen hier Eelektrik\n"
	.string "an. Der Schlag an der Angel ist\l"
	.string "nicht von schlechten Eltern!$"

HalunaRoute11_Text_SwimmerF:
	.string "Im Regen zu schwimmen ist herrlich!\n"
	.string "Nass bin ich ja sowieso.$"
