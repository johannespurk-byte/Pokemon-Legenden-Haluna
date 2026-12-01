HalunaSalzhoehle_MapScripts::
	.byte 0

HalunaSalzhoehle_EventScript_Hiker::
	msgbox HalunaSalzhoehle_Text_Hiker, MSGBOX_NPC
	end

HalunaSalzhoehle_EventScript_Fisherman::
	msgbox HalunaSalzhoehle_Text_Fisherman, MSGBOX_NPC
	end

HalunaSalzhoehle_Text_Hiker:
	.string "Die Wände hier sind aus reinem\n"
	.string "Salz. Leck lieber nicht daran,\l"
	.string "ich habe es schon probiert…$"

HalunaSalzhoehle_Text_Fisherman:
	.string "Der Salzsee ist so salzig, dass\n"
	.string "man fast darauf laufen kann. Und\l"
	.string "trotzdem beißt hier etwas an!$"
