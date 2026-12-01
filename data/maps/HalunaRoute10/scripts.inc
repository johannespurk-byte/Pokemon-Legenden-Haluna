HalunaRoute10_MapScripts::
	.byte 0

HalunaRoute10_EventScript_SwimmerF::
	msgbox HalunaRoute10_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute10_EventScript_SwimmerM::
	msgbox HalunaRoute10_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute10_EventScript_Picnicker::
	msgbox HalunaRoute10_Text_Picnicker, MSGBOX_NPC
	end

HalunaRoute10_Text_SwimmerF:
	.string "Riechst du das? Der Wind trägt den\n"
	.string "Blumenduft von Blütenhain bis\l"
	.string "aufs Meer hinaus!$"

HalunaRoute10_Text_SwimmerM:
	.string "Liebiskus schwimmen hier in\n"
	.string "Herzform. Na ja, fast.$"

HalunaRoute10_Text_Picnicker:
	.string "Ein Picknick auf einer Sandbank!\n"
	.string "Nur die Wingull wollen ständig\l"
	.string "mein Sandwich klauen.$"
