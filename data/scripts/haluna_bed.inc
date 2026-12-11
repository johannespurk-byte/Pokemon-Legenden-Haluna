@ Pokemon Legenden Haluna: the bed in the island Pokemon Centers (src/haluna_bed.c).
@ By day it sleeps until the night, in the evening and at night until the next morning.
HalunaBed_EventScript_Bed::
	lockall
	specialvar VAR_RESULT, HalunaBed_IsNight
	goto_if_eq VAR_RESULT, TRUE, HalunaBed_EventScript_AskMorning
	msgbox HalunaBed_Text_AskNight, MSGBOX_YESNO
	goto HalunaBed_EventScript_Answer

HalunaBed_EventScript_AskMorning:
	msgbox HalunaBed_Text_AskMorning, MSGBOX_YESNO
HalunaBed_EventScript_Answer:
	goto_if_eq VAR_RESULT, NO, HalunaBed_EventScript_End
	fadescreen FADE_TO_BLACK
	playfanfare MUS_HEAL
	waitfanfare
	special HalunaBed_Sleep
	fadescreen FADE_FROM_BLACK
	msgbox HalunaBed_Text_Rested, MSGBOX_DEFAULT
HalunaBed_EventScript_End:
	releaseall
	end

HalunaBed_Text_AskNight:
	.string "A soft island bed for travelers.\p"
	.string "Sleep until the night?$"

HalunaBed_Text_AskMorning:
	.string "A soft island bed for travelers.\p"
	.string "Sleep until the morning?$"

HalunaBed_Text_Rested:
	.string "{PLAYER} had a good rest!$"
