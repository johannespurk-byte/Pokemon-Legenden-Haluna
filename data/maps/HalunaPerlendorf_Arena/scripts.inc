HalunaPerlendorf_Arena_MapScripts::
	.byte 0

HalunaPerlendorf_Arena_EventScript_Leader::
	goto_if_not_defeated TRAINER_ANDREA, HalunaPerlendorf_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_CRISSY, HalunaPerlendorf_Arena_EventScript_LeaderWait
	goto_if_not_defeated TRAINER_BRIANNA, HalunaPerlendorf_Arena_EventScript_LeaderWait
	trainerbattle_single TRAINER_JUAN_1, HalunaPerlendorf_Arena_Text_LeaderIntro, HalunaPerlendorf_Arena_Text_LeaderDefeat, HalunaPerlendorf_Arena_EventScript_LeaderBeaten, NO_MUSIC
	goto_if_unset FLAG_DEFEATED_SOOTOPOLIS_GYM, HalunaPerlendorf_Arena_EventScript_LeaderBeaten
	goto_if_unset FLAG_RECEIVED_TM_WATER_PULSE, HalunaPerlendorf_Arena_EventScript_GiveTM
	msgbox HalunaPerlendorf_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_LeaderDefeated::
	message HalunaPerlendorf_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaPerlendorf_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_SOOTOPOLIS_GYM
	setflag FLAG_BADGE08_GET
	setvar VAR_0x8008, 8
	call Common_EventScript_SetGymTrainers
	goto HalunaPerlendorf_Arena_EventScript_GiveTM
	end

HalunaPerlendorf_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_CALM_MIND
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_WATER_PULSE
	msgbox HalunaPerlendorf_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	msgbox HalunaPerlendorf_Arena_Text_GiftZ, MSGBOX_DEFAULT
	giveitem ITEM_FAIRIUM_Z
	setflag FLAG_RECEIVED_HM_WATERFALL
	setvar VAR_0x8004, HALUNA_RIDE_GYARADOS
	call Common_EventScript_HalunaRegisterRide
	release
	end

HalunaPerlendorf_Arena_EventScript_Amelie::
	trainerbattle_single TRAINER_ANDREA, HalunaPerlendorf_Arena_Text_AmelieIntro, HalunaPerlendorf_Arena_Text_AmelieDefeat
	msgbox HalunaPerlendorf_Arena_Text_AmeliePost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Arena_EventScript_Bella::
	trainerbattle_single TRAINER_CRISSY, HalunaPerlendorf_Arena_Text_BellaIntro, HalunaPerlendorf_Arena_Text_BellaDefeat
	msgbox HalunaPerlendorf_Arena_Text_BellaPost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Arena_EventScript_Clara::
	trainerbattle_single TRAINER_BRIANNA, HalunaPerlendorf_Arena_Text_ClaraIntro, HalunaPerlendorf_Arena_Text_ClaraDefeat
	msgbox HalunaPerlendorf_Arena_Text_ClaraPost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Arena_Text_LeaderIntro:
	.string "Welcome, I'm PERLA.\p"
	.string "A pearl grows in its shell for many\n"
	.string "years, in total silence.\p"
	.string "That's how the strength of my Pokémon\n"
	.string "grew, too.\p"
	.string "Show me if you're ready for the Summit\n"
	.string "League!$"

HalunaPerlendorf_Arena_Text_LeaderDefeat:
	.string "How beautiful… You shine brighter than\n"
	.string "any pearl.$"

HalunaPerlendorf_Arena_Text_ReceivedBadge:
	.string "{PLAYER} received the PEARL SEAL from\n"
	.string "PERLA.$"

HalunaPerlendorf_Arena_Text_BadgeInfo:
	.string "With the PEARL SEAL, every Pokémon will\n"
	.string "obey you all the way to the League.\p"
	.string "Take this with you, too!$"

HalunaPerlendorf_Arena_Text_ExplainTM:
	.string "That's CALM MIND. It raises Special\n"
	.string "Attack and Special Defense.\p"
	.string "With all eight seals, you may challenge\n"
	.string "the Summit League on Sky Isle!$"

HalunaPerlendorf_Arena_Text_LeaderPostBattle:
	.string "The Summit League awaits. I believe in\n"
	.string "you!$"

HalunaPerlendorf_Arena_Text_AmelieIntro:
	.string "Can you smell that? My perfume makes\n"
	.string "my Pokémon irresistible!$"

HalunaPerlendorf_Arena_Text_AmelieDefeat:
	.string "Evaporated…$"

HalunaPerlendorf_Arena_Text_AmeliePost:
	.string "PERLA dives for pearls every morning.\n"
	.string "Without any air tank!$"

HalunaPerlendorf_Arena_Text_BellaIntro:
	.string "Fairy Pokémon are cute AND strong.\n"
	.string "Watch out!$"

HalunaPerlendorf_Arena_Text_BellaDefeat:
	.string "That ending wasn't cute at all!$"

HalunaPerlendorf_Arena_Text_BellaPost:
	.string "Fidough smells like fresh bread. It\n"
	.string "always makes me hungry.$"

HalunaPerlendorf_Arena_Text_ClaraIntro:
	.string "Never underestimate a small Pokémon\n"
	.string "with a big hammer!$"

HalunaPerlendorf_Arena_Text_ClaraDefeat:
	.string "Missed with my hammer!$"

HalunaPerlendorf_Arena_Text_ClaraPost:
	.string "PERLA's Tinkaton has the biggest\n"
	.string "hammer of them all.$"

HalunaPerlendorf_Arena_EventScript_LeaderWait::
	msgbox HalunaPerlendorf_Arena_Text_LeaderWait, MSGBOX_NPC
	end

HalunaPerlendorf_Arena_EventScript_LeaderBeaten::
	msgbox HalunaPerlendorf_Arena_Text_LeaderBeaten, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain LANI ----
HalunaPerlendorf_Arena_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_SOOTOPOLIS_GYM, HalunaPerlendorf_Arena_EventScript_CaptainAfter
	goto_if_not_defeated TRAINER_ANDREA, HalunaPerlendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_CRISSY, HalunaPerlendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_BRIANNA, HalunaPerlendorf_Arena_EventScript_CaptainStart
	goto_if_not_defeated TRAINER_JUAN_1, HalunaPerlendorf_Arena_EventScript_CaptainKing
	msgbox HalunaPerlendorf_Arena_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_CaptainStart::
	msgbox HalunaPerlendorf_Arena_Text_Captain, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_CaptainKing::
	msgbox HalunaPerlendorf_Arena_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_CaptainAfter::
	msgbox HalunaPerlendorf_Arena_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
HalunaPerlendorf_Arena_EventScript_Totem::
	lock
	goto_if_not_defeated TRAINER_ANDREA, HalunaPerlendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_CRISSY, HalunaPerlendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_BRIANNA, HalunaPerlendorf_Arena_EventScript_TotemWait
	goto_if_not_defeated TRAINER_JUAN_1, HalunaPerlendorf_Arena_EventScript_TotemWaitKing
	msgbox HalunaPerlendorf_Arena_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_MIMIKYU, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, 1, 1, 1, 0, 0
	setwildbattle SPECIES_MIMIKYU, 56
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaPerlendorf_Arena_EventScript_TotemStay
	setflag FLAG_HALUNA_TRIAL_8
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox HalunaPerlendorf_Arena_Text_TrialCleared, MSGBOX_DEFAULT
	goto HalunaPerlendorf_Arena_EventScript_LeaderDefeated
	end

HalunaPerlendorf_Arena_EventScript_TotemWait::
	msgbox HalunaPerlendorf_Arena_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_TotemWaitKing::
	msgbox HalunaPerlendorf_Arena_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_TotemStay::
	release
	end

HalunaPerlendorf_Arena_Text_Captain:
	.string "Welcome! I'm Captain LANI.\p"
	.string "This is where the ISLAND TRIAL of\n"
	.string "Pearlton begins!\p"
	.string "First, defeat the three Pearl Divers in\n"
	.string "this hall.\p"
	.string "Then challenge Island Queen PERLA.\p"
	.string "Finally, the TOTEM POKéMON awaits at\n"
	.string "the altar!\p"
	.string "PERLA is the strongest queen of the\n"
	.string "archipelago. Her Fairy Pokémon are\l"
	.string "tougher than they look.\p"
	.string "Poison and Steel moves will help you\n"
	.string "the most here!$"

HalunaPerlendorf_Arena_Text_CaptainKing:
	.string "The three Pearl Divers have been\n"
	.string "beaten!\p"
	.string "Now Island Queen PERLA awaits. She\n"
	.string "battles with six Pokémon and sees\l"
	.string "through every trick!$"

HalunaPerlendorf_Arena_Text_CaptainAltar:
	.string "You defeated PERLA!\p"
	.string "Now only the TOTEM POKéMON at the\n"
	.string "altar is left.\p"
	.string "Careful: an aura boosts its ATK, DEF\n"
	.string "and SPEED!\p"
	.string "You can't run away!$"

HalunaPerlendorf_Arena_Text_CaptainAfter:
	.string "All eight seals! Now only the Summit\n"
	.string "League awaits!$"

HalunaPerlendorf_Arena_Text_TotemWait:
	.string "A mighty aura hangs over the altar…\p"
	.string "First, defeat Captain LANI's three\n"
	.string "Pearl Divers!$"

HalunaPerlendorf_Arena_Text_TotemWaitKing:
	.string "A mighty aura hangs over the altar…\p"
	.string "The TOTEM POKéMON only appears once\n"
	.string "PERLA is defeated!$"

HalunaPerlendorf_Arena_Text_TotemAppears:
	.string "A shadow darts past…\p"
	.string "The TOTEM POKéMON appears!$"

HalunaPerlendorf_Arena_Text_TrialCleared:
	.string "The TOTEM POKéMON withdraws.\p"
	.string "You have passed the ISLAND TRIAL of\n"
	.string "Pearlton!$"

HalunaPerlendorf_Arena_Text_LeaderWait:
	.string "I'm PERLA, the Island Queen of\n"
	.string "Pearlton.\p"
	.string "First, defeat Captain LANI's three\n"
	.string "Pearl Divers. Then we'll battle!$"

HalunaPerlendorf_Arena_Text_LeaderBeaten:
	.string "Strong! But your trial isn't over yet.\p"
	.string "The TOTEM POKéMON awaits at the altar.\p"
	.string "Defeat it, and my seal is yours!$"

HalunaPerlendorf_Arena_Text_GiftZ:
	.string "Last, the FAIRIUM Z. May it make your\n"
	.string "Fairy-type moves shine!$"

