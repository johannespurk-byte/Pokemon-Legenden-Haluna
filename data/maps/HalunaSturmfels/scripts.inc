HalunaSturmfels_MapScripts::
	.byte 0

HalunaSturmfels_EventScript_Scientist::
	msgbox HalunaSturmfels_Text_Scientist, MSGBOX_NPC
	end

HalunaSturmfels_EventScript_Hiker::
	msgbox HalunaSturmfels_Text_Hiker, MSGBOX_NPC
	end

HalunaSturmfels_Text_Scientist:
	.string "Über Sturmfels blitzt es fast\n"
	.string "jeden Tag. Die Elektro-Pokémon hier\l"
	.string "laden sich an den Blitzen auf!$"

HalunaSturmfels_Text_Hiker:
	.string "Bei diesem Wetter fliegen nur\n"
	.string "Kramurx und Krarmor. Selbst die\l"
	.string "Wingull bleiben zu Hause.$"
