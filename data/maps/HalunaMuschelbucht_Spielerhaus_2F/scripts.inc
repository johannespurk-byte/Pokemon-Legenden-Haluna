HalunaMuschelbucht_Spielerhaus_2F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaMuschelbucht_Spielerhaus_2F_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HalunaMuschelbucht_Spielerhaus_2F_OnFrame
	.byte 0

HalunaMuschelbucht_Spielerhaus_2F_OnTransition:
	goto_if_set FLAG_HALUNA_WOKE_UP, HalunaMuschelbucht_Spielerhaus_2F_EventScript_Awake
	setvar VAR_TEMP_1, 1
HalunaMuschelbucht_Spielerhaus_2F_EventScript_Awake::
	end

HalunaMuschelbucht_Spielerhaus_2F_OnFrame:
	map_script_2 VAR_TEMP_1, 1, HalunaMuschelbucht_Spielerhaus_2F_EventScript_WakeUp
	.2byte 0

HalunaMuschelbucht_Spielerhaus_2F_EventScript_WakeUp::
	lockall
	delay 40
	applymovement LOCALID_PLAYER, HalunaMuschelbucht_Spielerhaus_2F_Movement_Stretch
	waitmovement 0
	msgbox HalunaMuschelbucht_Spielerhaus_2F_Text_WakeUp, MSGBOX_DEFAULT
	closemessage
	playse SE_LEDGE
	applymovement LOCALID_PLAYER, HalunaMuschelbucht_Spielerhaus_2F_Movement_OutOfBed
	waitmovement 0
	msgbox HalunaMuschelbucht_Spielerhaus_2F_Text_Today, MSGBOX_DEFAULT
	setflag FLAG_HALUNA_WOKE_UP
	setvar VAR_TEMP_1, 0
	releaseall
	end

HalunaMuschelbucht_Spielerhaus_2F_Movement_Stretch:
	face_left
	delay_16
	face_right
	delay_16
	face_down
	delay_8
	step_end

HalunaMuschelbucht_Spielerhaus_2F_Movement_OutOfBed:
	jump_right
	face_down
	step_end

HalunaMuschelbucht_Spielerhaus_2F_Text_WakeUp:
	.string "Yaaawn…\p"
	.string "The sun is already shining into the\n"
	.string "room. Time to get up!$"

HalunaMuschelbucht_Spielerhaus_2F_Text_Today:
	.string "Today is the big day!\p"
	.string "Professor Marino is waiting for me at\n"
	.string "the Beach Lab.$"
