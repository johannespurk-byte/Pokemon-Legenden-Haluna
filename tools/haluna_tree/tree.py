#!/usr/bin/env python3
"""
Battle Tree (Kampfbaum) of Pokemon Legenden Haluna - post-game facility on the Summit League plateau.

The champion battles one trainer after another. The team is healed after every win, a loss
never whites out (B_FLAG_NO_WHITEOUT) and only ends the streak. Every win earns Battle Points (BP),
which the clerk in the lobby trades for competitive items. Tree Master LIANA waits at battle 20
(silver) and every 50th battle (gold).

Writes
  - the tree trainer parties into src/data/trainers.party (unused vanilla trainer ids),
  - all scripts into data/scripts/haluna_tree.inc (included once from event_scripts.s).
tools/haluna_map/build_maps.py builds the lobby, the battle room and the guide on the plateau.

Run from the repository root:  python3 tools/haluna_tree/tree.py   (re-running is safe)
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_gyms"))
import trainers as gym  # noqa: E402

SCRIPTS = os.path.join(ROOT, "data", "scripts", "haluna_tree.inc")
ANCHOR = '\t.include "data/scripts/haluna_story.inc"\n'
INCLUDE = '\t.include "data/scripts/haluna_tree.inc"\n'

STREAK, BEST, BP = "VAR_HALUNA_TREE_STREAK", "VAR_HALUNA_TREE_BEST", "VAR_HALUNA_TREE_BP"
OPP = "LOCALID_HALUNA_TREE_OPPONENT"
BOSS_SILVER_AT = 20                       # battle number of the silver fight
BOSS_GOLD_EVERY = 50                      # gold fight at 50, 100, 150, ...
BOSS_GOLD_UP_TO = 1000

# tier -> list of (trainer id, name, class, pic, gender, music, gfx, party, intro, defeat)
# tier 1 (battles 1-10): 3 Pokemon, tier 2 (11-30): 4 Pokemon with items, tier 3 (31+): 6 Pokemon
TIERS = [
    [
        ("TRAINER_AIDAN", "KAI", "Black Belt", "Black Belt", "Male", "Intense", "BLACK_BELT",
         [("Hawlucha", 50), ("Crabominable", 50), ("Lycanroc", 50)],
         "My fists were forged in the waves of\\nPALMGROVE. Hyah!", "My guard… was down."),
        ("TRAINER_AISHA", "LANI", "Beauty", "Beauty", "Female", "Female", "BEAUTY",
         [("Florges", 50), ("Comfey", 50), ("Shiinotic", 50)],
         "Flowers bloom brightest at the top\\nof the tree. Shall we?", "Petals in the wind…"),
        ("TRAINER_ALAN", "MANU", "Hiker", "Hiker", "Male", "Hiker", "HIKER",
         [("Garganacl", 50), ("Mudsdale", 50), ("Excadrill", 50)],
         "I climbed every peak in HALUNA.\\nThis tree is next!", "Rockslide! Right on me!"),
        ("TRAINER_ALBERT", "KEOLA", "Swimmer M", "Swimmer M", "Male", "Swimmer", "SWIMMER_M",
         [("Pelipper", 50), ("Wishiwashi", 50), ("Golisopod", 50)],
         "I swam here from GLASS BEACH.\\nI'm still dripping, but ready!", "Swept out to sea…"),
        ("TRAINER_ALEX", "MAILE", "Pkmn Ranger", "Pokemon Ranger F", "Female", "Cool", "PICNICKER",
         [("Decidueye", 50), ("Toucannon", 50), ("Tsareena", 50)],
         "The jungle taught me patience.\\nAnd how to strike!", "The jungle is quiet now."),
        ("TRAINER_ALEXA", "IKAIKA", "Camper", "Camper", "Male", "Male", "CAMPER",
         [("Fackelhund", 50), ("Turtonator", 50), ("Salazzle", 50)],
         "My campfire burns all night.\\nSo does my fighting spirit!", "My fire… went out."),
    ],
    [
        ("TRAINER_ALEXIS", "HOKU", "Psychic", "Psychic M", "Male", "Intense", "PSYCHIC_M",
         [("Espathra", 50, "Twisted Spoon"), ("Hatterene", 50, "Leftovers"), ("Oranguru", 50, "Sitrus Berry"),
          ("Xatu", 50, "Wise Glasses")],
         "I foresaw your arrival.\\nI also foresaw your defeat.", "That was not in the stars…"),
        ("TRAINER_ALICE", "MALIA", "Hex Maniac", "Hex Maniac", "Female", "Suspicious", "HEX_MANIAC",
         [("Gengar", 50, "Focus Sash"), ("Staubspuk", 50, "Leftovers"), ("Moderpilz", 50, "Sitrus Berry"),
          ("Zoroark", 50, "Life Orb")],
         "The spirits of the tree whisper\\nyour name… hehehe.", "The spirits… have left me."),
        ("TRAINER_ALIX", "PUA", "Pkmn Breeder", "Pokemon Breeder F", "Female", "Female", "WOMAN_2",
         [("Blissey", 50, "Leftovers"), ("Primarina", 50, "Mystic Water"), ("Lapras", 50, "Sitrus Berry"),
          ("Sylveon", 50, "Pixie Plate")],
         "I raised every one of them with\\nlove. And with training!", "You raised yours well too."),
        ("TRAINER_ALLEN", "KONA", "Expert", "Expert M", "Male", "Intense", "EXPERT_M",
         [("Kommo-o", 50, "Sitrus Berry"), ("Hawlucha", 50, "Life Orb"), ("Incineroar", 50, "Leftovers"),
          ("Lycanroc", 50, "Focus Sash")],
         "Forty years of training.\\nShow me what a CHAMPION knows!", "Hmph. Still learning, I see."),
        ("TRAINER_ALLISON", "LEILANI", "Cooltrainer", "Cooltrainer F", "Female", "Cool", "WOMAN_5",
         [("Kingdra", 50, "Choice Specs"), ("Toxapex", 50, "Black Sludge"), ("Korallon", 50, "Sitrus Berry"),
          ("Araquanid", 50, "Leftovers")],
         "My water team has never lost\\nin the tree. Until today?", "The tide turned on me."),
        ("TRAINER_ALVARO", "NALU", "Gentleman", "Gentleman", "Male", "Rich", "GENTLEMAN",
         [("Corviknight", 50, "Leftovers"), ("Gholdengo", 50, "Choice Specs"), ("Metagross", 50, "Sitrus Berry"),
          ("Skarmory", 50, "Rocky Helmet")],
         "Steel, my friend, is the noblest\\nof all types. Allow me.", "A splendid battle, truly."),
    ],
    [
        ("TRAINER_ALYSSA", "KIANI", "Dragon Tamer", "Dragon Tamer", "Male", "Intense", "MAN_5",
         [("Dragapult", 50, "Choice Specs"), ("Garchomp", 50, "Life Orb"), ("Goodra", 50, "Assault Vest"),
          ("Baxcalibur", 50, "Choice Band"), ("Duendrache", 50, "Leftovers"), ("Dragonite", 50, "Sitrus Berry")],
         "Dragons rule the highest branches\\nof this tree!", "Even dragons fall…"),
        ("TRAINER_ANGELICA", "AULANI", "Expert", "Expert F", "Female", "Intense", "EXPERT_F",
         [("Weavile", 50, "Focus Sash"), ("Kingambit", 50, "Leftovers"), ("Grimmsnarl", 50, "Light Clay"),
          ("Honchkrow", 50, "Life Orb"), ("Zoroark", 50, "Choice Specs"), ("Tyranitar", 50, "Sitrus Berry")],
         "Darkness is not evil, child.\\nIt is simply strong.", "The night is over."),
        ("TRAINER_ANGELINA", "KEANU", "Cooltrainer", "Cooltrainer M", "Male", "Cool", "MAN_3",
         [("Charizard", 50, "Life Orb"), ("Gardevoir", 50, "Choice Specs"), ("Excadrill", 50, "Focus Sash"),
          ("Primarina", 50, "Leftovers"), ("Corviknight", 50, "Rocky Helmet"), ("Glimmora", 50, "Sitrus Berry")],
         "A balanced team beats any trick.\\nLet me prove it!", "Perfect balance… broken."),
        ("TRAINER_ANTHONY", "MAHINA", "Psychic", "Psychic F", "Female", "Intense", "LASS",
         [("Alakazam", 50, "Focus Sash"), ("Hatterene", 50, "Leftovers"), ("Espathra", 50, "Life Orb"),
          ("Metagross", 50, "Assault Vest"), ("Slowking", 50, "Sitrus Berry"), ("Gardevoir", 50, "Choice Scarf")],
         "The moon over the MOON GROTTO showed me\\nthis battle long ago.", "The moon lied to me."),
        ("TRAINER_ATHENA", "LOKE", "Ninja Boy", "Ninja Boy", "Male", "Intense", "NINJA_BOY",
         [("Weavile", 50, "Choice Band"), ("Dragapult", 50, "Life Orb"), ("Zoroark", 50, "Focus Sash"),
          ("Hawlucha", 50, "Sitrus Berry"), ("Ceruledge", 50, "Leftovers"), ("Kilowattrel", 50, "Choice Scarf")],
         "You did not see me coming.\\nNobody ever does!", "Spotted… and beaten."),
        ("TRAINER_ATSUSHI", "ALANI", "Pkmn Ranger", "Pokemon Ranger M", "Male", "Cool", "YOUNGSTER",
         [("Tsareena", 50, "Choice Band"), ("Decidueye", 50, "Life Orb"), ("Palmagon", 50, "Leftovers"),
          ("Banaffe", 50, "Sitrus Berry"), ("Tyranitar", 50, "Assault Vest"), ("Togekiss", 50, "Focus Sash")],
         "I protect the PRIMEVAL FOREST.\\nToday I protect this branch!", "The forest is in good hands."),
    ],
]

BOSS_SILVER = ("TRAINER_AURON", [("Korallon", 50, "Leftovers"), ("Tsareena", 50, "Life Orb"),
                                 ("Toucannon", 50, "Choice Band"), ("Primarina", 50, "Sitrus Berry")])
BOSS_GOLD = ("TRAINER_AUTUMN", [("Primarina", 50, "Leftovers"), ("Kommo-o", 50, "Life Orb"),
                                ("Togekiss", 50, "Focus Sash"), ("Garchomp", 50, "Choice Scarf"),
                                ("Metagross", 50, "Assault Vest"), ("Korallon", 50, "Sitrus Berry")])

# BP shop: (item constant, shown name, price)
SHOP = [
    ("ITEM_RARE_CANDY", "Rare Candy", 5),
    ("ITEM_BOTTLE_CAP", "Bottle Cap", 20),
    ("ITEM_GOLD_BOTTLE_CAP", "Gold Bottle Cap", 50),
    ("ITEM_ABILITY_CAPSULE", "Ability Capsule", 20),
    ("ITEM_ABILITY_PATCH", "Ability Patch", 50),
    ("ITEM_ADAMANT_MINT", "Adamant Mint", 10),
    ("ITEM_MODEST_MINT", "Modest Mint", 10),
    ("ITEM_JOLLY_MINT", "Jolly Mint", 10),
    ("ITEM_TIMID_MINT", "Timid Mint", 10),
    ("ITEM_CHOICE_BAND", "Choice Band", 30),
    ("ITEM_CHOICE_SPECS", "Choice Specs", 30),
    ("ITEM_CHOICE_SCARF", "Choice Scarf", 30),
    ("ITEM_LIFE_ORB", "Life Orb", 30),
    ("ITEM_FOCUS_SASH", "Focus Sash", 25),
    ("ITEM_LEFTOVERS", "Leftovers", 30),
    ("ITEM_ASSAULT_VEST", "Assault Vest", 30),
]
BP_MAX = 9999

# level scaling: tier 1 at the player's highest level, then higher (src/data/level_scaling_rules.h)
LEVEL_ADD = {1: 0, 2: 2, 3: 4, "silver": 5, "gold": 8}


def all_trainers():
    """Yields (index, tier key, entry) for every tree trainer; the bosses come last."""
    i = 0
    for t, tier in enumerate(TIERS, 1):
        for e in tier:
            yield i, t, e
            i += 1
    yield i, "silver", None
    yield i + 1, "gold", None


def trainer_blocks():
    out = {}
    for _, t, e in all_trainers():
        if e is None:
            tid, mons = BOSS_SILVER if t == "silver" else BOSS_GOLD
            block = gym.trainer("LIANA", "Pike Queen", "Pike Queen Lucy", "Female", "Female", mons,
                                items=["Full Restore", "Full Restore"], ai="Smart Trainer")
        else:
            tid, name, cls, pic, gender, music, _gfx, mons, _i, _d = e
            items = ["Full Restore"] if t == 3 else None
            block = gym.trainer(name, cls, pic, gender, music, mons, items=items,
                                ai="Smart Trainer" if t > 1 else "Check Bad Move")
        if t != 1:
            block = block.replace("IVs: 20 HP / 20 Atk / 20 Def / 20 SpA / 20 SpD / 20 Spe",
                                  "IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe")
        out[tid] = block
    return out


def scaling_rules():
    lines = []
    for _, t, e in all_trainers():
        tid = e[0] if e else (BOSS_SILVER if t == "silver" else BOSS_GOLD)[0]
        if LEVEL_ADD[t]:
            lines.append(f"    [{tid}] = TREE_SCALING({LEVEL_ADD[t]}),")
    return lines


def wrap(s, width=34):
    """Re-wraps a text: paragraphs split at \\p, lines joined with \\n then \\l."""
    paras = []
    for para in s.split("\\p"):
        words = para.replace("\\n", " ").replace("\\l", " ").split()
        lines, cur = [], ""
        for wd in words:
            if cur and len(cur) + 1 + len(wd) > width:
                lines.append(cur)
                cur = wd
            else:
                cur = f"{cur} {wd}" if cur else wd
        lines.append(cur)
        paras.append("\\n".join(lines[:1]) + "".join("\\n" + l if i == 0 else "\\l" + l
                                                       for i, l in enumerate(lines[1:])))
    return "\\p".join(paras)


def text(label, s):
    out = [f"{label}:"]
    w = wrap(s)
    # one .string per line for readability
    for part in w.replace("\\n", "\\n\n").replace("\\l", "\\l\n").replace("\\p", "\\p\n").split("\n"):
        out.append(f'\t.string "{part}"')
    out[-1] = out[-1][:-1] + '$"'
    return "\n".join(out) + "\n\n"


def script():
    L = []
    w = L.append
    # ---------------------------------------------------------------- guide on the plateau
    w(f"""@ Generated by tools/haluna_tree/tree.py - do not edit by hand.

HalunaTree_EventScript_Guide::
	lock
	faceplayer
	goto_if_unset FLAG_IS_CHAMPION, HalunaTree_EventScript_GuideClosed
	msgbox HalunaTree_Text_GuideAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HalunaTree_EventScript_GuideNo
	msgbox HalunaTree_Text_GuideGo, MSGBOX_DEFAULT
	closemessage
	warp MAP_HALUNA_KAMPFBAUM, 0
	waitstate
	release
	end

HalunaTree_EventScript_GuideClosed:
	msgbox HalunaTree_Text_GuideClosed, MSGBOX_DEFAULT
	release
	end

HalunaTree_EventScript_GuideNo:
	msgbox HalunaTree_Text_GuideNo, MSGBOX_DEFAULT
	release
	end

@ ---------------------------------------------------------------- lobby
HalunaKampfbaum_OnTransition::
	setflag FLAG_VISITED_HALUNA_GIPFELLIGA
	end

HalunaTree_EventScript_Receptionist::
	lock
	faceplayer
	msgbox HalunaTree_Text_Welcome, MSGBOX_DEFAULT
	goto_if_set FLAG_HALUNA_TREE_RULES, HalunaTree_EventScript_Ask
	setflag FLAG_HALUNA_TREE_RULES
	msgbox HalunaTree_Text_Rules, MSGBOX_DEFAULT
HalunaTree_EventScript_Ask:
	msgbox HalunaTree_Text_Ask, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HalunaTree_EventScript_Decline
	msgbox HalunaTree_Text_Start, MSGBOX_DEFAULT
	closemessage
	special HealPlayerParty
	setvar {STREAK}, 0
	warp MAP_HALUNA_KAMPFBAUM_RAUM, 5, 4
	waitstate
	release
	end

HalunaTree_EventScript_Decline:
	msgbox HalunaTree_Text_Decline, MSGBOX_DEFAULT
	release
	end

HalunaTree_EventScript_Record::
	lock
	faceplayer
	buffernumberstring STR_VAR_1, {BEST}
	buffernumberstring STR_VAR_2, {BP}
	msgbox HalunaTree_Text_Record, MSGBOX_DEFAULT
	goto_if_ge {BEST}, {BOSS_SILVER_AT}, HalunaTree_EventScript_RecordSilver
	msgbox HalunaTree_Text_RecordHint, MSGBOX_DEFAULT
	release
	end

HalunaTree_EventScript_RecordSilver:
	goto_if_ge {BEST}, {BOSS_GOLD_EVERY}, HalunaTree_EventScript_RecordGold
	msgbox HalunaTree_Text_RecordSilver, MSGBOX_DEFAULT
	release
	end

HalunaTree_EventScript_RecordGold:
	msgbox HalunaTree_Text_RecordGold, MSGBOX_DEFAULT
	release
	end

HalunaTree_EventScript_Fan::
	msgbox HalunaTree_Text_Fan, MSGBOX_NPC
	end

@ ---------------------------------------------------------------- BP shop
HalunaTree_EventScript_Shop::
	lock
	faceplayer
	msgbox HalunaTree_Text_ShopHello, MSGBOX_DEFAULT
HalunaTree_EventScript_ShopMenu:
	buffernumberstring STR_VAR_1, {BP}
	message HalunaTree_Text_ShopWhich
	waitmessage
""")
    for i, (_item, name, price) in enumerate(SHOP):
        w(f"\tdynmultipush HalunaTree_Text_Shop{i}, {i}\n")
    w(f"\tdynmultipush HalunaTree_Text_ShopExit, {len(SHOP)}\n")
    w("\tdynmultistack 0, 0, FALSE, 6, FALSE, 0, DYN_MULTICHOICE_CB_NONE\n")
    w("\tswitch VAR_RESULT\n")
    for i in range(len(SHOP)):
        w(f"\tcase {i}, HalunaTree_EventScript_Shop{i}\n")
    w("\tgoto HalunaTree_EventScript_ShopBye\n\n")
    for i, (item, _name, price) in enumerate(SHOP):
        w(f"HalunaTree_EventScript_Shop{i}:\n\tsetvar VAR_0x8004, {price}\n\tsetvar VAR_0x8005, {item}\n"
          f"\tgoto HalunaTree_EventScript_Buy\n\n")
    w(f"""HalunaTree_EventScript_Buy:
	goto_if_lt {BP}, VAR_0x8004, HalunaTree_EventScript_NoBP
	checkitemspace VAR_0x8005
	goto_if_eq VAR_RESULT, FALSE, HalunaTree_EventScript_NoSpace
	subvar {BP}, VAR_0x8004
	giveitem VAR_0x8005
	goto HalunaTree_EventScript_ShopMenu

HalunaTree_EventScript_NoBP:
	msgbox HalunaTree_Text_NoBP, MSGBOX_DEFAULT
	goto HalunaTree_EventScript_ShopMenu

HalunaTree_EventScript_NoSpace:
	msgbox HalunaTree_Text_NoSpace, MSGBOX_DEFAULT
	goto HalunaTree_EventScript_ShopMenu

HalunaTree_EventScript_ShopBye:
	msgbox HalunaTree_Text_ShopBye, MSGBOX_DEFAULT
	release
	end

@ ---------------------------------------------------------------- battle room
HalunaKampfbaum_Raum_OnTransition::
	setflag FLAG_TEMP_2
	setvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_BOY_1
	end

HalunaKampfbaum_Raum_OnFrame::
	map_script_2 VAR_TEMP_0, 0, HalunaTree_EventScript_Enter
	.2byte 0

HalunaTree_EventScript_Enter:
	lockall
	setvar VAR_TEMP_0, 1
	setvar VAR_TEMP_2, 0xFFFF
	applymovement OBJ_EVENT_ID_PLAYER, Common_Movement_FaceUp
	waitmovement 0
HalunaTree_EventScript_Next:
	addvar {STREAK}, 1
	buffernumberstring STR_VAR_1, {STREAK}
	msgbox HalunaTree_Text_BattleNo, MSGBOX_DEFAULT
	subvar {STREAK}, 1
	call HalunaTree_EventScript_Choose
	clearflag FLAG_TEMP_2
	addobject {OPP}
	applymovement {OPP}, HalunaTree_Movement_Approach
	waitmovement 0
	@ trainerbattle moves VAR_LAST_TALKED (Movement_RevealTrainer) and the talk sound uses its voice:
	@ it must be the opponent, not someone from the lobby
	setvar VAR_LAST_TALKED, {OPP}
	call HalunaTree_EventScript_Intro
	setflag FLAG_HALUNA_TREE_CHALLENGE
	call HalunaTree_EventScript_Battle
	clearflag FLAG_HALUNA_TREE_CHALLENGE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, HalunaTree_EventScript_Lost
	addvar {STREAK}, 1
	call HalunaTree_EventScript_Reward
	goto_if_le {STREAK}, {BEST}, HalunaTree_EventScript_NoRecord
	copyvar {BEST}, {STREAK}
HalunaTree_EventScript_NoRecord:
	applymovement {OPP}, HalunaTree_Movement_Leave
	waitmovement 0
	removeobject {OPP}
	setflag FLAG_TEMP_2
	special HealPlayerParty
	buffernumberstring STR_VAR_1, {STREAK}
	msgbox HalunaTree_Text_Continue, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, HalunaTree_EventScript_Next
	buffernumberstring STR_VAR_1, {STREAK}
	msgbox HalunaTree_Text_Quit, MSGBOX_DEFAULT
	goto HalunaTree_EventScript_Exit

HalunaTree_EventScript_Lost:
	special HealPlayerParty
	buffernumberstring STR_VAR_1, {STREAK}
	msgbox HalunaTree_Text_Lost, MSGBOX_DEFAULT
HalunaTree_EventScript_Exit:
	setvar {STREAK}, 0
	closemessage
	warp MAP_HALUNA_KAMPFBAUM, 6, 6
	waitstate
	releaseall
	end

@ BP for the win that was just counted in {STREAK}
@ (addvar only adds constants: a var as second argument would add the var's number, not its value)
HalunaTree_EventScript_Reward:
	goto_if_eq VAR_TEMP_1, {len(list(all_trainers())) - 2}, HalunaTree_EventScript_RewardSilver
	goto_if_eq VAR_TEMP_1, {len(list(all_trainers())) - 1}, HalunaTree_EventScript_RewardGold
	goto_if_le {STREAK}, 10, HalunaTree_EventScript_Reward1
	goto_if_le {STREAK}, 30, HalunaTree_EventScript_Reward2
	setvar VAR_0x8004, 3
	addvar {BP}, 3
	goto HalunaTree_EventScript_RewardCap

HalunaTree_EventScript_Reward1:
	setvar VAR_0x8004, 1
	addvar {BP}, 1
	goto HalunaTree_EventScript_RewardCap

HalunaTree_EventScript_Reward2:
	setvar VAR_0x8004, 2
	addvar {BP}, 2
	goto HalunaTree_EventScript_RewardCap

@ battle 20 (2 BP) plus 10, every 50th battle (3 BP) plus 20
HalunaTree_EventScript_RewardSilver:
	msgbox HalunaTree_Text_LianaSilverAfter, MSGBOX_DEFAULT
	setvar VAR_0x8004, 12
	addvar {BP}, 12
	goto HalunaTree_EventScript_RewardCap

HalunaTree_EventScript_RewardGold:
	msgbox HalunaTree_Text_LianaGoldAfter, MSGBOX_DEFAULT
	setvar VAR_0x8004, 23
	addvar {BP}, 23
HalunaTree_EventScript_RewardCap:
	goto_if_le {BP}, {BP_MAX}, HalunaTree_EventScript_RewardShow
	setvar {BP}, {BP_MAX}
HalunaTree_EventScript_RewardShow:
	buffernumberstring STR_VAR_1, {STREAK}
	buffernumberstring STR_VAR_2, VAR_0x8004
	playfanfare MUS_OBTAIN_SYMBOL
	msgbox HalunaTree_Text_Won, MSGBOX_DEFAULT
	waitfanfare
	return

HalunaTree_Movement_Approach:
	walk_down
	walk_down
	step_end

HalunaTree_Movement_Leave:
	walk_up
	walk_up
	step_end

@ picks the next opponent into VAR_TEMP_1 (never the same one twice in a row) and sets its graphics
HalunaTree_EventScript_Choose:
""")
    n = len(list(all_trainers()))
    silver, gold = n - 2, n - 1
    w(f"\tgoto_if_eq {STREAK}, {BOSS_SILVER_AT - 1}, HalunaTree_EventScript_ChooseSilver\n")
    for k in range(BOSS_GOLD_EVERY, BOSS_GOLD_UP_TO + 1, BOSS_GOLD_EVERY):
        w(f"\tgoto_if_eq {STREAK}, {k - 1}, HalunaTree_EventScript_ChooseGold\n")
    # random pick per tier as a switch on VAR_RESULT (keeps tools/haluna_test/progression.py finite)
    w(f"""HalunaTree_EventScript_ChooseAgain:
	goto_if_lt {STREAK}, 10, HalunaTree_EventScript_ChooseTier1
	goto_if_lt {STREAK}, 30, HalunaTree_EventScript_ChooseTier2
	goto HalunaTree_EventScript_ChooseTier3

""")
    first = 0
    for t, tier in enumerate(TIERS, 1):
        w(f"HalunaTree_EventScript_ChooseTier{t}:\n\trandom {len(tier)}\n\tswitch VAR_RESULT\n")
        for k in range(len(tier)):
            w(f"\tcase {k}, HalunaTree_EventScript_Pick{first + k}\n")
        w(f"\tgoto HalunaTree_EventScript_Pick{first}\n\n")
        first += len(tier)
    for i in range(first):
        w(f"HalunaTree_EventScript_Pick{i}:\n\tsetvar VAR_TEMP_1, {i}\n\tgoto HalunaTree_EventScript_ChooseCheck\n\n")
    w(f"""HalunaTree_EventScript_ChooseCheck:
	goto_if_eq VAR_TEMP_1, VAR_TEMP_2, HalunaTree_EventScript_ChooseAgain
	goto HalunaTree_EventScript_ChooseGfx

HalunaTree_EventScript_ChooseSilver:
	setvar VAR_TEMP_1, {silver}
	goto HalunaTree_EventScript_ChooseGfx

HalunaTree_EventScript_ChooseGold:
	setvar VAR_TEMP_1, {gold}
HalunaTree_EventScript_ChooseGfx:
	copyvar VAR_TEMP_2, VAR_TEMP_1
	switch VAR_TEMP_1
""")
    for i, t, e in all_trainers():
        w(f"\tcase {i}, HalunaTree_EventScript_Gfx{i}\n")
    w("\treturn\n\n")
    for i, t, e in all_trainers():
        gfx = "LUCY" if e is None else e[6]
        w(f"HalunaTree_EventScript_Gfx{i}:\n\tsetvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_{gfx}\n\treturn\n\n")

    # intro texts and battles
    w("HalunaTree_EventScript_Intro:\n\tswitch VAR_TEMP_1\n")
    for i, t, e in all_trainers():
        w(f"\tcase {i}, HalunaTree_EventScript_Intro{i}\n")
    w("\treturn\n\n")
    for i, t, e in all_trainers():
        w(f"HalunaTree_EventScript_Intro{i}:\n\tmsgbox HalunaTree_Text_Intro{i}, MSGBOX_DEFAULT\n\tclosemessage\n\treturn\n\n")
    w("HalunaTree_EventScript_Battle:\n\tswitch VAR_TEMP_1\n")
    for i, t, e in all_trainers():
        w(f"\tcase {i}, HalunaTree_EventScript_Battle{i}\n")
    w("\treturn\n\n")
    for i, t, e in all_trainers():
        tid = e[0] if e else (BOSS_SILVER if t == "silver" else BOSS_GOLD)[0]
        w(f"HalunaTree_EventScript_Battle{i}:\n\tcleartrainerflag {tid}\n"
          f"\ttrainerbattle_no_intro {tid}, HalunaTree_Text_Defeat{i}\n\tcleartrainerflag {tid}\n\treturn\n\n")

    # ---------------------------------------------------------------- texts
    T = [
        ("GuideClosed", "The BATTLE TREE is open only to the\\nCHAMPION of the HALUNA ARCHIPELAGO.\\p"
                        "Come back once you hold the title!"),
        ("GuideAsk", "Welcome, CHAMPION!\\pBehind me grows the BATTLE TREE, where\\n"
                     "the strongest trainers gather.\\pShall I take you there?"),
        ("GuideGo", "Right this way!"),
        ("GuideNo", "The tree will be waiting for you."),
        ("Welcome", "Welcome to the BATTLE TREE!"),
        ("Rules", "Here you battle one trainer after\\nanother. Your team is healed after\\l"
                  "every win.\\pEach win earns you Battle Points (BP).\\n"
                  "The longer your streak, the more BP!\\pIf you lose, your streak ends, but you\\n"
                  "won't black out.\\pThe opponents match the level of your\\n"
                  "strongest Pokémon… and grow stronger\\l"
                  "the higher you climb.\\pAnd at battles 20 and 50 the TREE\\n"
                  "MASTER herself awaits!"),
        ("Ask", "Would you like to start a challenge?"),
        ("Start", "Then please step into the battle room.\\nGood luck!"),
        ("Decline", "We hope to see you again soon."),
        ("Record", "Your best streak: {STR_VAR_1} wins.\\nYour Battle Points: {STR_VAR_2} BP."),
        ("RecordHint", "Win 20 battles in a row and the TREE\\nMASTER will face you!"),
        ("RecordSilver", "You have beaten the TREE MASTER once.\\n"
                         "At battle 50 she fights at full\\lstrength!"),
        ("RecordGold", "You have beaten the TREE MASTER at full\\n"
                       "strength. She waits again every 50\\lbattles!"),
        ("Fan", "LIANA, the TREE MASTER, is said to have\\ngrown up in the PRIMEVAL FOREST.\\p"
                "Her Pokémon are as old and strong as\\nthe trees there!"),
        ("ShopHello", "This is the BP exchange counter.\\n"
                      "Trade your Battle Points for items!"),
        ("ShopWhich", "You have {STR_VAR_1} BP.\\nWhat would you like?"),
        ("ShopExit", "EXIT"),
        ("NoBP", "I'm sorry, you don't have enough BP."),
        ("NoSpace", "Your BAG is full."),
        ("ShopBye", "Please come again!"),
        ("BattleNo", "Battle {STR_VAR_1}!"),
        ("Won", "You won battle {STR_VAR_1}!\\n{PLAYER} got {STR_VAR_2} BP!"),
        ("Continue", "Your streak: {STR_VAR_1} wins.\\pYour team has been healed.\\n"
                     "Keep on battling?"),
        ("Quit", "You stopped at {STR_VAR_1} wins.\\nWell fought!"),
        ("Lost", "Your streak has ended at\\n{STR_VAR_1} wins.\\pYour team has been healed.\\n"
                 "Please come back anytime!"),
        ("LianaSilverAfter", "LIANA: You climbed all the way up to me.\\n"
                             "Impressive!\\pAt battle 50 I will not hold back.\\nTake these BP!"),
        ("LianaGoldAfter", "LIANA: The roots of this tree have never\\nshaken like this…\\p"
                           "You are the true master of the tree.\\nTake these BP!"),
    ]
    for i, (_item, name, price) in enumerate(SHOP):
        T.append((f"Shop{i}", f"{name} - {price} BP"))
    for i, t, e in all_trainers():
        if e is None:
            if t == "silver":
                intro = ("LIANA: I am LIANA, the TREE MASTER.\\p"
                         "Twenty wins… The tree tells me you\\nare worth a real test. Come!")
                defeat = "The tree has chosen well."
            else:
                intro = ("LIANA: Fifty steps up the tree.\\nNo more holding back!\\p"
                         "These are my true partners from the\\nPRIMEVAL FOREST. Show me everything!")
                defeat = "You have outgrown even me…"
        else:
            intro, defeat = e[8], e[9]
            intro = f"{e[1]}: {intro}"
        T.append((f"Intro{i}", intro))
        T.append((f"Defeat{i}", defeat))
    for label, s in T:
        w(text(f"HalunaTree_Text_{label}", s))
    return "".join(L)


def patch_scaling():
    p = os.path.join(ROOT, "src", "data", "level_scaling_rules.h")
    with open(p, encoding="utf-8") as f:
        src = f.read()
    start, end = "    // --- Battle Tree (tools/haluna_tree/tree.py) ---\n", "    // --- end Battle Tree ---\n"
    if start in src:
        a = src.index(start)
        b = src.index(end) + len(end)
        src = src[:a] + src[b:]
    block = start + "\n".join(scaling_rules()) + "\n" + end
    define = ("// Battle Tree: player's highest level plus a bonus that grows with the tier\n"
              "#define TREE_SCALING(n) { .mode = LEVEL_SCALING_PARTY_HIGHEST, .levelAugmentAdd = n, "
              ".maxLevel = 100, .excludeFainted = TRUE }\n\n")
    if "#define TREE_SCALING" not in src:
        src = src.replace("const struct LevelScalingConfig gTrainerLevelScalingRules", define +
                          "const struct LevelScalingConfig gTrainerLevelScalingRules", 1)
    k = src.rindex("\n};")
    src = src[:k + 1] + block + src[k + 1:]
    with open(p, "w", encoding="utf-8") as f:
        f.write(src)


def main():
    gym.TRAINERS.clear()
    gym.TRAINERS.update(trainer_blocks())
    gym.main()
    patch_scaling()
    with open(SCRIPTS, "w", encoding="utf-8") as f:
        f.write(script())
    es = os.path.join(ROOT, "data", "event_scripts.s")
    with open(es, encoding="utf-8") as f:
        t = f.read()
    if INCLUDE not in t:
        assert ANCHOR in t
        t = t.replace(ANCHOR, ANCHOR + INCLUDE)
        with open(es, "w", encoding="utf-8") as f:
            f.write(t)
    print("battle tree written")


if __name__ == "__main__":
    main()
