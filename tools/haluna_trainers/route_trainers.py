#!/usr/bin/env python3
"""
Trainers on the Haluna routes.

Each trainer reuses the id of an unused Hoenn route trainer. This script
  - rewrites those trainers in src/data/trainers.party (name, class, party),
  - writes their battle scripts to data/scripts/haluna_route_trainers.inc
    (included once from data/event_scripts.s).
tools/haluna_map/build_maps.py places the trainers on the maps via objects_for(map_id).

Run from the repository root:  python3 tools/haluna_trainers/route_trainers.py   (re-running is safe)
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_gyms"))
import trainers as gym  # noqa: E402  (trainer() and the party writer)

SCRIPTS = os.path.join(ROOT, "data", "scripts", "haluna_route_trainers.inc")
ANCHOR = '\t.include "data/maps/DewfordTown/scripts.inc"\n'
INCLUDE = '\t.include "data/scripts/haluna_route_trainers.inc"\n'

# class -> (party Class, Pic, Gender, Music, overworld sprite)
CLASSES = {
    "youngster": ("Youngster", "Youngster", "Male", "Male", "OBJ_EVENT_GFX_YOUNGSTER"),
    "lass": ("Lass", "Lass", "Female", "Female", "OBJ_EVENT_GFX_LASS"),
    "bug": ("Bug Catcher", "Bug Catcher", "Male", "Male", "OBJ_EVENT_GFX_BUG_CATCHER"),
    "fisher": ("Fisherman", "Fisherman", "Male", "Hiker", "OBJ_EVENT_GFX_FISHERMAN"),
    "swimmer_m": ("Swimmer M", "Swimmer M", "Male", "Swimmer", "OBJ_EVENT_GFX_SWIMMER_M"),
    "swimmer_f": ("Swimmer F", "Swimmer F", "Female", "Swimmer", "OBJ_EVENT_GFX_SWIMMER_F"),
    "hiker": ("Hiker", "Hiker", "Male", "Hiker", "OBJ_EVENT_GFX_HIKER"),
    "picnicker": ("Picnicker", "Picnicker", "Female", "Girl", "OBJ_EVENT_GFX_PICNICKER"),
    "camper": ("Camper", "Camper", "Male", "Male", "OBJ_EVENT_GFX_CAMPER"),
    "kindler": ("Kindler", "Kindler", "Male", "Hiker", "OBJ_EVENT_GFX_MANIAC"),
    "ruinmaniac": ("Ruin Maniac", "Ruin Maniac", "Male", "Hiker", "OBJ_EVENT_GFX_HIKER"),
    "hexmaniac": ("Hex Maniac", "Hex Maniac", "Female", "Suspicious", "OBJ_EVENT_GFX_HEX_MANIAC"),
    "ace_m": ("Cooltrainer", "Cooltrainer M", "Male", "Cool", "OBJ_EVENT_GFX_MAN_3"),
    "ace_f": ("Cooltrainer", "Cooltrainer F", "Female", "Cool", "OBJ_EVENT_GFX_WOMAN_5"),
    "dragon": ("Dragon Tamer", "Dragon Tamer", "Male", "Intense", "OBJ_EVENT_GFX_MAN_5"),
    "psychic": ("Psychic", "Psychic M", "Male", "Intense", "OBJ_EVENT_GFX_PSYCHIC_M"),
    "bird": ("Bird Keeper", "Bird Keeper", "Male", "Cool", "OBJ_EVENT_GFX_MAN_5"),
}


def t(tid, name, cls, x, y, facing, sight, mons, intro, defeat, post, water=False):
    return dict(tid=tid, name=name, cls=cls, x=x, y=y, facing=facing, sight=sight, mons=mons,
                intro=intro, defeat=defeat, post=post, water=water)


# map id -> trainers
ROUTES = {
    # ------------------------------------------------------------ Korallinsel
    "MAP_HALUNA_ROUTE_1": [
        t("TRAINER_CALVIN_1", "MAX", "youngster", 10, 8, "DOWN", 3, [("Mungino", 5), ("Kueki", 5)],
          ["Hey! You just got your first Pokémon", "too, didn't you?"],
          ["My Mungino was too sleepy…"],
          ["I'm training every day now. Next time", "I'll win!"]),
        t("TRAINER_TIANA", "LINA", "lass", 20, 20, "LEFT", 3, [("Leili", 6)],
          ["My Leili wove me a flower lei! Want", "to battle?"],
          ["Oh no, my lei is all squished!"],
          ["If a Leili sits on your doorstep,", "guests will come soon!"]),
    ],
    "MAP_HALUNA_ROUTE_2": [
        t("TRAINER_PETE", "TOM", "swimmer_m", 24, 8, "LEFT", 3, [("Finizen", 9), ("Surfli", 9)],
          ["Swimming is the best training! Here we", "go!"],
          ["I sank like a stone…"],
          ["It's not far to Ashvale now. Hang in", "there!"], water=True),
        t("TRAINER_ISABELLE", "MIA", "swimmer_f", 44, 14, "UP", 3, [("Mareanie", 9), ("Skraiti", 10)],
          ["See the coral beneath us? Watch where", "you swim!"],
          ["Ouch! I lost!"],
          ["Mareanie are poisonous. I learned that", "the hard way."], water=True),
    ],
    "MAP_HALUNA_KORALLENRIFF": [
        t("TRAINER_RICK", "BEN", "bug", 11, 10, "RIGHT", 3, [("Wimpod", 10), ("Sandoli", 10)],
          ["The reef has the coolest Bug Pokémon!"],
          ["My Wimpod ran away…"],
          ["Wimpod always run away. But they come", "back, too."]),
        t("TRAINER_ANDREW", "OLAF", "fisher", 24, 13, "DOWN", 2, [("Schrimpo", 10), ("Bruxish", 11)],
          ["Shh! You're scaring off my fish! Now", "you have to battle!"],
          ["My catch got away!"],
          ["Bruxish bite at the reef. They'll even", "show you their teeth!"]),
    ],
    # ------------------------------------------------------------ Glutinsel
    "MAP_HALUNA_ROUTE_3": [
        t("TRAINER_BILLY", "GUNNAR", "hiker", 14, 11, "DOWN", 3, [("Rolycoly", 13), ("Salzi", 14)],
          ["The ash crunches under my boots!", "Battle me!"],
          ["Buried…"],
          ["It's even hotter in Ember Crater. Bring", "Burn Heals!"]),
        t("TRAINER_HALEY_1", "PIA", "picnicker", 35, 10, "LEFT", 3, [("Fackli", 14), ("Leili", 13)],
          ["A picnic in the ash? Sure, why not! But", "first, a battle!"],
          ["My sandwich is full of ash…"],
          ["Fackli loves warm stones. It lies", "down on every one."]),
    ],
    "MAP_HALUNA_GLUTKRATER": [
        t("TRAINER_MARCOS", "FIDO", "kindler", 6, 8, "RIGHT", 3, [("Salandit", 17), ("Lavadi", 17)],
          ["This lava lake is my home! Feel the", "heat!"],
          ["Burned out…"],
          ["Salandit come out of the lava.", "Honestly!"]),
        t("TRAINER_RHETT", "BERT", "hiker", 26, 9, "LEFT", 3, [("Rolycoly", 17), ("Torkoal", 18)],
          ["I've circled the crater three times.", "You're my target!"],
          ["The heat got me there."],
          ["Torkoal smokes like a chimney. But it's", "very cozy."]),
        t("TRAINER_WINSTON_1", "KURT", "camper", 21, 19, "UP", 3, [("Fackli", 18), ("Turtonator", 19)],
          ["My Turtonator is as hot as the crater", "itself!"],
          ["My shell is cracked!"],
          ["Watch out for Turtonator's back. It", "likes to explode!"]),
    ],
    "MAP_HALUNA_ROUTE_4": [
        t("TRAINER_DAISY", "NINA", "swimmer_f", 12, 6, "DOWN", 3, [("Mantyke", 19), ("Surfli", 19)],
          ["I swim from Thermal City to Falltop", "every day!"],
          ["I'm out of breath."],
          ["Along the way, you can take a break on", "the sandbanks."], water=True),
        t("TRAINER_MIGUEL_1", "LEON", "swimmer_m", 16, 20, "RIGHT", 3, [("Flunki", 20), ("Bruxish", 21)],
          ["I'm training for the island swimming", "championship!"],
          ["Disqualified…"],
          ["To the south you can already see the", "Mistwood!"], water=True),
        t("TRAINER_CINDY_1", "HANNA", "picnicker", 23, 23, "DOWN", 3, [("Wiglett", 20), ("Muschli", 20)],
          ["I found my own sandbank. And I found", "you!"],
          ["Washed away!"],
          ["Wiglett vanish into the sand when you", "get close. So shy!"]),
    ],
    # ------------------------------------------------------------ Nebelwaldinsel
    "MAP_HALUNA_ROUTE_5": [
        t("TRAINER_JOSE", "FELIX", "bug", 22, 18, "DOWN", 3, [("Tausi", 25), ("Fomantis", 25), ("Hulala", 26)],
          ["Things crawl everywhere in the", "Mistwood! My bugs are the best!"],
          ["Squashed…"],
          ["Fomantis look like leaves. They're", "easy to overlook."]),
        t("TRAINER_KAREN_1", "SOPHIE", "picnicker", 26, 9, "LEFT", 3, [("Banani", 25), ("Comfey", 26)],
          ["It's so lovely by the pond. Let's", "battle here!"],
          ["My picnic is ruined!"],
          ["Comfey collect flowers and give them", "away. How sweet!"]),
        t("TRAINER_JOEY", "JAKOB", "camper", 4, 13, "RIGHT", 3, [("Kueki", 25), ("Passimian", 27)],
          ["I've been camping in the jungle for", "three weeks. I'm ready!"],
          ["My tent collapsed…"],
          ["Passimian love playing ball. Usually", "with Berries."]),
    ],
    "MAP_HALUNA_DSCHUNGELRUINEN": [
        t("TRAINER_CLARK", "ARNO", "ruinmaniac", 12, 12, "DOWN", 3, [("Staubi", 28), ("Golett", 28)],
          ["These ruins are older than the", "archipelago! Don't disturb my", "research!"],
          ["My notes are all mixed up!"],
          ["The pillars in the great hall tell an", "ancient story."]),
        t("TRAINER_JERRY_1", "ZORA", "hexmaniac", 23, 4, "DOWN", 3, [("Mimikyu", 29), ("Tikiwi", 29)],
          ["Hehehe… The ghosts of the ruins have", "been expecting you…"],
          ["The ghosts are laughing at me…"],
          ["Mimikyu only wants to make friends. But", "nobody dares…"]),
    ],
    "MAP_HALUNA_ROUTE_6": [
        t("TRAINER_ISAIAH_1", "PAUL", "swimmer_m", 14, 6, "RIGHT", 3, [("Flunki", 28), ("Skraitor", 29)],
          ["The current between the islands is", "strong here. Keep up!"],
          ["Swept away…"],
          ["Sickle Isle lies to the west. It's hot", "and dry there."], water=True),
        t("TRAINER_LYDIA_1", "EMMA", "swimmer_f", 40, 8, "DOWN", 3, [("Brandor", 29), ("Alomomola", 30)],
          ["I swim to Blossom Isle and back every", "day!"],
          ["I feel dizzy…"],
          ["Blossom Isle smells like a flower shop!"], water=True),
        t("TRAINER_DYLAN_1", "HENRI", "fisher", 53, 13, "DOWN", 3, [("Bruxish", 30), ("Panzrimp", 30), ("Skrelp", 30)],
          ["Finally someone to battle! The fish", "aren't biting today."],
          ["My line snapped!"],
          ["Skrelp look just like seaweed. I've", "thrown back more than one!"]),
    ],
    # ------------------------------------------------------------ Sichelinsel
    "MAP_HALUNA_ROUTE_7": [
        t("TRAINER_MARIA_1", "LEA", "picnicker", 20, 17, "DOWN", 3, [("Sandile", 35), ("Duenkrab", 35), ("Staubspuk", 36)],
          ["You can't see anything in a sandstorm!", "But I saw you!"],
          ["Sand in my eyes…"],
          ["Sometimes you can find fossils between", "the dunes!"]),
        t("TRAINER_DEREK", "OSKAR", "hiker", 12, 9, "RIGHT", 3, [("Wurmi", 35), ("Silicobra", 36)],
          ["I'm crossing the desert on foot! And", "you're in my way!"],
          ["Dying of thirst… almost."],
          ["Starhaven lies farther north. Finally", "some shade there!"]),
        t("TRAINER_BRANDI", "TINA", "ace_f", 30, 30, "LEFT", 3, [("Dugtrio", 36), ("Duendrache", 37)],
          ["Whoever masters the desert masters", "every battle!"],
          ["I need to train even more."],
          ["Duendrache is the ruler of the", "desert. Respect!"]),
    ],
    "MAP_HALUNA_SALZHOEHLE": [
        t("TRAINER_ELLIOT_1", "UWE", "hiker", 4, 13, "RIGHT", 3, [("Salzi", 38), ("Kristoll", 40)],
          ["This cave is made of pure salt. So are", "my Pokémon!"],
          ["Washed away like salt in water!"],
          ["Kristoll is a walking mountain of", "salt. Impressive!"]),
        t("TRAINER_CAROLINE", "EVA", "ace_f", 24, 13, "LEFT", 3, [("Quallmi", 39), ("Bergmite", 39), ("Sirupfee", 40)],
          ["It's cold here, right? My Pokémon love", "it!"],
          ["Now I'm freezing after all…"],
          ["Farther back there's a chamber full of", "salt crystals."]),
    ],
    "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER": [
        t("TRAINER_AARON", "IGOR", "ace_m", 18, 8, "LEFT", 3, [("Eisqualle", 42), ("Glimmet", 41), ("Frosmoth", 42)],
          ["The crystals amplify my Pokémon's", "power!"],
          ["Shattered…"],
          ["Frosmoth looks like a snowflake.", "Dangerously beautiful."]),
        t("TRAINER_PERRY", "RITA", "hexmaniac", 6, 14, "DOWN", 3, [("Sirupfee", 41), ("Sneasel", 42)],
          ["Hehehe… I see your future in the", "crystals…"],
          ["The crystals lied…"],
          ["I see a summit in your future. Hehehe…"]),
    ],
    "MAP_HALUNA_ROUTE_8": [
        t("TRAINER_HUGH", "MORITZ", "swimmer_m", 28, 10, "RIGHT", 3, [("Skraitor", 41), ("Mantine", 42)],
          ["Only those who beat me get through the", "reef!"],
          ["Crashed into the reef…"],
          ["The gaps in the reef are narrow. But", "you'll find them!"], water=True),
        t("TRAINER_BRYAN", "JULIA", "swimmer_f", 52, 18, "UP", 3, [("Nautilor", 42), ("Lapras", 43)],
          ["I'm swimming all the way to Sky Isle!", "Want to come?"],
          ["I'll take a break…"],
          ["Lapras sometimes carries swimmers on", "its back. How nice!"], water=True),
        t("TRAINER_BRANDEN", "KAI", "fisher", 25, 15, "DOWN", 3, [("Dragalge", 43), ("Rochvolt", 43)],
          ["The big fish bite out here. And so do I!"],
          ["Shot down!"],
          ["Mantodon is the biggest thing I ever", "had on my line!"]),
    ],
    # ------------------------------------------------------------ Himmelsinsel
    "MAP_HALUNA_HIMMELSPFAD": [
        t("TRAINER_SAWYER_1", "FRANZ", "ace_m", 17, 33, "DOWN", 3, [("Hakamo-o", 47), ("Donnerfalk", 48), ("Goodra", 48)],
          ["Anyone who wants to reach the Summit", "League has to get past me first!"],
          ["You're ready for the summit."],
          ["Farther up, the mist gets thicker. Stay", "on the path!"]),
        t("TRAINER_GABRIELLE_1", "ALINA", "ace_f", 26, 19, "LEFT", 3, [("Vulkadrak", 48), ("Mimikyu", 48), ("Hulala", 49)],
          ["I train up here every day. The air is", "thin, but clear!"],
          ["I'm running out of air…"],
          ["Eight seals and a strong team. That's", "all you need."]),
        t("TRAINER_MARCEL", "GORM", "dragon", 22, 11, "LEFT", 3, [("Shelgon", 49), ("Drakfru", 49), ("Duendrache", 50)],
          ["The dragons of the Sky Path fear no", "one!"],
          ["My dragons bow to you."],
          ["DRACO awaits up in the League. He's", "much stronger than me."]),
    ],
    # ------------------------------------------------------------ Zusatzinseln
    "MAP_HALUNA_ROUTE_9": [
        t("TRAINER_ALBERTO", "LUKA", "swimmer_m", 8, 16, "RIGHT", 3, [("Flunki", 32), ("Wailmer", 33)],
          ["I love swimming in the channel between", "the rocks!"],
          ["Bumped into a rock…"],
          ["In Pearlton they dive for pearls. Go", "and see!"], water=True),
        t("TRAINER_ED", "IDA", "swimmer_f", 42, 8, "DOWN", 3, [("Honumi", 32), ("Brandor", 33)],
          ["Honumi bring good luck! Let's see if", "it's enough!"],
          ["My luck is gone…"],
          ["Honumi steer by the stars. I just", "swim after mine!"], water=True),
    ],
    "MAP_HALUNA_MONDGROTTE": [
        t("TRAINER_DECLAN", "SELMA", "hexmaniac", 5, 12, "RIGHT", 3, [("Sableye", 36), ("Spukpilz", 36), ("Moderpilz", 37)],
          ["Hehehe… Moon Lake shows me your", "future…"],
          ["The moon has hidden itself…"],
          ["Sableye only wants to eat the", "crystals by the lake. Hehehe…"]),
        t("TRAINER_ZANDER", "MILAN", "psychic", 24, 17, "LEFT", 3, [("Nauti", 36), ("Lunatone", 37), ("Nautilor", 37)],
          ["I meditate by Moon Lake. Don't disturb", "me… too late!"],
          ["My concentration is gone."],
          ["When the moon is full, my Lunatone", "glows. I've seen it!"]),
    ],
    "MAP_HALUNA_ROUTE_10": [
        t("TRAINER_LEAH", "ROSI", "swimmer_f", 16, 13, "LEFT", 3, [("Lotad", 30), ("Honumi", 31)],
          ["From here you can already smell the", "flowers of Bloomgrove!"],
          ["I'd rather go pick flowers."],
          ["My Lotad carries flowers on its leaf.", "Right across the lake!"], water=True),
        t("TRAINER_ROSE_1", "MATS", "swimmer_m", 4, 19, "UP", 3, [("Mantyke", 31), ("Surfli", 30)],
          ["I swim a lap around Blossom Isle every", "morning!"],
          ["Cramp! Time out!"],
          ["Mantyke swim in groups. It looks like a", "ballet."], water=True),
    ],
    "MAP_HALUNA_STURMFELS": [
        t("TRAINER_VIOLET", "VOLT", "ace_m", 16, 15, "DOWN", 3, [("Emolga", 38), ("Donnerfalk", 39), ("Zebstrika", 40)],
          ["Can you feel the tension in the air?", "Something's about to crackle!"],
          ["Short circuit!"],
          ["During thunderstorms, my team charges", "up all by itself."]),
        t("TRAINER_DUSTY_1", "STORM", "bird", 27, 11, "LEFT", 3, [("Hahnoa", 38), ("Kilowattrel", 40)],
          ["Only the strongest birds fly through", "this storm!"],
          ["Struck by lightning…"],
          ["Kilowattrel love thunderstorms. They", "fly right into them!"]),
    ],
    "MAP_HALUNA_ROUTE_11": [
        t("TRAINER_CHIP", "REGINA", "swimmer_f", 30, 9, "LEFT", 3, [("Aali", 28), ("Gewitti", 29)],
          ["Rain while swimming? I'm getting wet", "anyway!"],
          ["Sunk…"],
          ["On Stormrock it thunders nonstop. Take", "care!"], water=True),
    ],
    "MAP_HALUNA_GLASSTRAND": [
        t("TRAINER_FOSTER", "FLINT", "kindler", 8, 12, "RIGHT", 3, [("Lavadi", 34), ("Charcadet", 35), ("Fackelhund", 35)],
          ["The volcanic glass beach is my turf!"],
          ["My fire has gone out."],
          ["Fackelhund never gets cold. I use", "mine as a campfire!"]),
        t("TRAINER_LOLA_1", "LAVA", "ace_f", 21, 13, "LEFT", 3, [("Salazzle", 36), ("Vulkadrak", 37)],
          ["The lagoon is warm, and I'm hot. Let's", "go!"],
          ["Cooled off…"],
          ["Vulkadrak breathes fire as hot as an", "oven. Don't stand too close!"]),
    ],
    "MAP_HALUNA_ROUTE_12": [
        t("TRAINER_AUSTINA", "BJORN", "swimmer_m", 24, 5, "LEFT", 3, [("Schrimpo", 28), ("Skraitor", 29)],
          ["The water keeps getting warmer here.", "Perfect for battling!"],
          ["I got too hot."],
          ["On Glass Beach the sand sparkles like", "stars."], water=True),
    ],
}


sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_story"))
import depths_sky_story  # noqa: E402  (the seabed, the Spring Grotto, the Sunken Temple, the sky)
ROUTES.update(depths_sky_story.routes(t))


def _strings(lines):
    out = []
    for i, line in enumerate(lines):
        end = "$" if i == len(lines) - 1 else ("\\n" if i == 0 else "\\l")
        out.append(f'\t.string "{line}{end}"')
    return "\n".join(out)


def label(tr):
    return "HalunaRouteTrainer_" + tr["tid"][len("TRAINER_"):].title().replace("_", "")


def objects_for(map_id):
    """Object events for build_maps.py."""
    objs = []
    for tr in ROUTES.get(map_id, []):
        gfx = CLASSES[tr["cls"]][4]
        objs.append({
            "graphics_id": gfx, "x": tr["x"], "y": tr["y"], "elevation": 1 if tr["water"] else 3,
            # trainers look around and see in all directions, so they spot the player from any side
            "movement_type": "MOVEMENT_TYPE_LOOK_AROUND", "movement_range_x": 0, "movement_range_y": 0,
            "trainer_type": "TRAINER_TYPE_SEE_ALL_DIRECTIONS", "trainer_sight_or_berry_tree_id": str(tr["sight"]),
            "script": label(tr) + "_EventScript", "flag": "0",
        })
    return objs


def write_scripts():
    parts = ["@ Generated by tools/haluna_trainers/route_trainers.py - do not edit by hand\n"]
    for trs in ROUTES.values():
        for tr in trs:
            L = label(tr)
            parts.append(f"""{L}_EventScript::
	trainerbattle_single {tr['tid']}, {L}_Text_Intro, {L}_Text_Defeat
	msgbox {L}_Text_Post, MSGBOX_AUTOCLOSE
	end

{L}_Text_Intro:
{_strings(tr['intro'])}

{L}_Text_Defeat:
{_strings(tr['defeat'])}

{L}_Text_Post:
{_strings(tr['post'])}
""")
    with open(SCRIPTS, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    es = os.path.join(ROOT, "data", "event_scripts.s")
    with open(es, encoding="utf-8") as f:
        text = f.read()
    if INCLUDE not in text:
        assert ANCHOR in text
        text = text.replace(ANCHOR, ANCHOR + INCLUDE)
        with open(es, "w", encoding="utf-8") as f:
            f.write(text)


def write_parties():
    blocks = {}
    for trs in ROUTES.values():
        for tr in trs:
            cls, pic, gender, music, _ = CLASSES[tr["cls"]]
            blocks[tr["tid"]] = gym.trainer(tr["name"], cls, pic, gender, music, tr["mons"], ai="Check Bad Move")
    gym.TRAINERS.clear()
    gym.TRAINERS.update(blocks)
    gym.main()


if __name__ == "__main__":
    write_parties()
    write_scripts()
    print(sum(len(v) for v in ROUTES.values()), "route trainers")
