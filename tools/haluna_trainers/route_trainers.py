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
    "ace_m": ("Cooltrainer", "Cooltrainer M", "Male", "Cool", "OBJ_EVENT_GFX_COOLTRAINER_M"),
    "ace_f": ("Cooltrainer", "Cooltrainer F", "Female", "Cool", "OBJ_EVENT_GFX_COOLTRAINER_F"),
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
        t("TRAINER_CALVIN_1", "MAX", "youngster", 10, 8, "DOWN", 3, [("Yungoos", 5), ("Pikipek", 5)],
          ["Hey! Du hast doch auch gerade", "dein erstes Pokémon bekommen?"],
          ["Mein Manguspektor war zu müde…"],
          ["Ich trainiere jetzt jeden Tag.", "Nächstes Mal gewinne ich!"]),
        t("TRAINER_TIANA", "LINA", "lass", 20, 20, "LEFT", 3, [("Bounsweet", 6)],
          ["Mein Frubberl duftet so süß!", "Willst du kämpfen?"],
          ["Oh nein, es ist ganz zerdrückt!"],
          ["Frubberl riechen nach Früchten.", "Wilde Pokémon lieben das."]),
    ],
    "MAP_HALUNA_ROUTE_2": [
        t("TRAINER_PETE", "TOM", "swimmer_m", 24, 8, "LEFT", 3, [("Finizen", 9), ("Wingull", 9)],
          ["Schwimmen ist das beste", "Training! Los geht's!"],
          ["Ich bin baden gegangen…"],
          ["Nach Aschental ist es nicht mehr", "weit. Halte durch!"], water=True),
        t("TRAINER_ISABELLE", "MIA", "swimmer_f", 44, 14, "UP", 3, [("Mareanie", 10)],
          ["Siehst du die Korallen unter uns?", "Pass auf, wo du hinschwimmst!"],
          ["Autsch! Verloren!"],
          ["Garstella sind giftig. Ich habe", "es auf die harte Tour gelernt."], water=True),
    ],
    "MAP_HALUNA_KORALLENRIFF": [
        t("TRAINER_RICK", "BEN", "bug", 11, 10, "RIGHT", 3, [("Wimpod", 10), ("Dewpider", 10)],
          ["Am Riff gibt es die coolsten", "Käfer-Pokémon!"],
          ["Mein Wimpod ist weggelaufen…"],
          ["Wimpod laufen immer weg. Aber", "sie kommen auch wieder."]),
        t("TRAINER_ANDREW", "OLAF", "fisher", 24, 13, "DOWN", 2, [("Wishiwashi", 10), ("Bruxish", 11)],
          ["Psst! Du verscheuchst mir die", "Fische! Jetzt musst du kämpfen!"],
          ["Mir ist der Fang entwischt!"],
          ["Am Riff beißen Knirfish. Die", "zeigen dir sogar die Zähne!"]),
    ],
    # ------------------------------------------------------------ Glutinsel
    "MAP_HALUNA_ROUTE_3": [
        t("TRAINER_BILLY", "GUNNAR", "hiker", 14, 11, "DOWN", 3, [("Rolycoly", 13), ("Geodude", 14)],
          ["Die Asche knirscht unter meinen", "Stiefeln! Kämpf mit mir!"],
          ["Verschüttet…"],
          ["Im Glutkrater ist es noch heißer.", "Nimm Brandheiler mit!"]),
        t("TRAINER_HALEY_1", "PIA", "picnicker", 35, 10, "LEFT", 3, [("Litleo", 14), ("Cutiefly", 13)],
          ["Ein Picknick in der Asche? Klar,", "warum nicht! Erst ein Kampf!"],
          ["Mein Sandwich ist voller Asche…"],
          ["Leufeo liebt warme Steine. Es legt", "sich überall drauf."]),
    ],
    "MAP_HALUNA_GLUTKRATER": [
        t("TRAINER_MARCOS", "FIDO", "kindler", 6, 8, "RIGHT", 3, [("Salandit", 17), ("Sizzlipede", 17)],
          ["Hier am Lavasee ist mein Zuhause!", "Spür die Hitze!"],
          ["Ausgebrannt…"],
          ["Molunk kommen aus der Lava. Ehrlich!"]),
        t("TRAINER_RHETT", "BERT", "hiker", 26, 9, "LEFT", 3, [("Rolycoly", 17), ("Torkoal", 18)],
          ["Ich habe den Krater dreimal", "umrundet. Du bist mein Ziel!"],
          ["Da hat mich die Hitze erwischt."],
          ["Qurtel raucht wie ein Schornstein.", "Aber es ist sehr gemütlich."]),
        t("TRAINER_WINSTON_1", "KURT", "camper", 21, 19, "UP", 3, [("Turtonator", 19)],
          ["Mein Chelterrar ist so heiß wie", "der Krater selbst!"],
          ["Mein Panzer ist geknackt!"],
          ["Pass auf den Rücken von Chelterrar", "auf. Der explodiert gern!"]),
    ],
    "MAP_HALUNA_ROUTE_4": [
        t("TRAINER_DAISY", "NINA", "swimmer_f", 12, 6, "DOWN", 3, [("Mantyke", 19), ("Finizen", 19)],
          ["Von Thermalstadt bis Fallhöhe", "schwimme ich jeden Tag!"],
          ["Mir ist die Puste ausgegangen."],
          ["Unterwegs kann man auf den", "Sandbänken Pause machen."], water=True),
        t("TRAINER_MIGUEL_1", "LEON", "swimmer_m", 16, 20, "RIGHT", 3, [("Tentacool", 20), ("Bruxish", 21)],
          ["Ich trainiere für die Insel-", "Meisterschaft im Schwimmen!"],
          ["Disqualifiziert…"],
          ["Im Süden sieht man schon den", "Nebelwald!"], water=True),
        t("TRAINER_CINDY_1", "HANNA", "picnicker", 23, 23, "DOWN", 3, [("Wiglett", 20), ("Pyukumuku", 20)],
          ["Ich habe mir eine eigene Sandbank", "gesucht. Und dich gefunden!"],
          ["Weggespült!"],
          ["Gufa spucken ihre Innereien aus,", "wenn man drauftritt. Igitt!"]),
    ],
    # ------------------------------------------------------------ Nebelwaldinsel
    "MAP_HALUNA_ROUTE_5": [
        t("TRAINER_JOSE", "FELIX", "bug", 22, 18, "DOWN", 3, [("Dewpider", 25), ("Fomantis", 25), ("Cutiefly", 26)],
          ["Im Nebelwald krabbelt es überall!", "Meine Käfer sind die besten!"],
          ["Zerquetscht…"],
          ["Mantidea sehen aus wie Blätter.", "Man übersieht sie leicht."]),
        t("TRAINER_KAREN_1", "SOPHIE", "picnicker", 26, 9, "LEFT", 3, [("Bounsweet", 25), ("Comfey", 26)],
          ["Am Teich ist es so schön. Lass", "uns hier kämpfen!"],
          ["Mein Picknick ist ruiniert!"],
          ["Curelei sammeln Blumen und", "verschenken sie. Wie süß!"]),
        t("TRAINER_JOEY", "JAKOB", "camper", 4, 13, "RIGHT", 3, [("Pikipek", 25), ("Passimian", 27)],
          ["Ich zelte schon drei Wochen im", "Dschungel. Ich bin bereit!"],
          ["Zelt eingestürzt…"],
          ["Quartermak spielen gerne Ball.", "Mit Beeren, meistens."]),
    ],
    "MAP_HALUNA_DSCHUNGELRUINEN": [
        t("TRAINER_CLARK", "ARNO", "ruinmaniac", 12, 12, "DOWN", 3, [("Sandygast", 28), ("Golett", 28)],
          ["Diese Ruinen sind älter als das", "Archipel! Störe meine Forschung", "nicht!"],
          ["Meine Notizen sind durcheinander!"],
          ["Die Pfeiler in der großen Halle", "erzählen eine alte Geschichte."]),
        t("TRAINER_JERRY_1", "ZORA", "hexmaniac", 23, 4, "DOWN", 3, [("Mimikyu", 29), ("Dhelmise", 29)],
          ["Hihihi… Die Geister der Ruinen", "haben dich schon erwartet…"],
          ["Die Geister lachen über mich…"],
          ["Mimigma will nur Freunde finden.", "Aber niemand traut sich…"]),
    ],
    "MAP_HALUNA_ROUTE_6": [
        t("TRAINER_ISAIAH_1", "PAUL", "swimmer_m", 14, 6, "RIGHT", 3, [("Wishiwashi", 28), ("Mareanie", 29)],
          ["Hier zwischen den Inseln ist die", "Strömung stark. Halte mit!"],
          ["Abgetrieben…"],
          ["Im Westen liegt die Sichelinsel.", "Dort ist es heiß und trocken."], water=True),
        t("TRAINER_LYDIA_1", "EMMA", "swimmer_f", 40, 8, "DOWN", 3, [("Finizen", 29), ("Alomomola", 30)],
          ["Ich schwimme jeden Tag zur", "Blüteninsel und zurück!"],
          ["Mir ist schwindelig…"],
          ["Auf der Blüteninsel riecht es wie", "in einem Blumenladen!"], water=True),
        t("TRAINER_DYLAN_1", "HENRI", "fisher", 53, 13, "DOWN", 3, [("Bruxish", 30), ("Clauncher", 30), ("Skrelp", 30)],
          ["Endlich jemand zum Kämpfen! Die", "Fische beißen heute nicht."],
          ["Schnur gerissen!"],
          ["Mit der Superangel fängt man hier", "sogar Riesakuda. Viel Glück!"]),
    ],
    # ------------------------------------------------------------ Sichelinsel
    "MAP_HALUNA_ROUTE_7": [
        t("TRAINER_MARIA_1", "LEA", "picnicker", 20, 17, "DOWN", 3, [("Sandile", 35), ("Hippopotas", 35), ("Sandygast", 36)],
          ["Im Sandsturm sieht man nichts!", "Aber dich habe ich gesehen!"],
          ["Sand in den Augen…"],
          ["Zwischen den Dünen findet man", "manchmal Fossilien!"]),
        t("TRAINER_DEREK", "OSKAR", "hiker", 12, 9, "RIGHT", 3, [("Mudbray", 35), ("Silicobra", 36)],
          ["Ich durchquere die Wüste zu Fuß!", "Und du stehst mir im Weg!"],
          ["Verdurstet… fast."],
          ["Weiter nördlich liegt Sternhafen.", "Dort gibt es endlich Schatten!"]),
        t("TRAINER_BRANDI", "TINA", "ace_f", 30, 30, "LEFT", 3, [("Dugtrio", 36), ("Krookodile", 37)],
          ["Wer die Wüste meistert, meistert", "auch jeden Kampf!"],
          ["Ich muss noch mehr trainieren."],
          ["Rasaff ist der Herrscher der", "Wüste. Respekt!"]),
    ],
    "MAP_HALUNA_SALZHOEHLE": [
        t("TRAINER_ELLIOT_1", "UWE", "hiker", 4, 13, "RIGHT", 3, [("Nacli", 38), ("Naclstack", 40)],
          ["Diese Höhle ist aus reinem Salz.", "Meine Pokémon auch!"],
          ["Weggespült wie Salz im Wasser!"],
          ["Monumentos ist ein wandelnder", "Salzberg. Beeindruckend!"]),
        t("TRAINER_CAROLINE", "EVA", "ace_f", 24, 13, "LEFT", 3, [("Cetoddle", 39), ("Bergmite", 39), ("Sandslash", 40)],
          ["Kalt hier, oder? Meine Pokémon", "lieben es!"],
          ["Ich friere jetzt doch…"],
          ["Weiter hinten liegt eine Kammer", "voller Salzkristalle."]),
    ],
    "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER": [
        t("TRAINER_AARON", "IGOR", "ace_m", 18, 8, "LEFT", 3, [("Cryogonal", 42), ("Glimmet", 41), ("Frosmoth", 42)],
          ["Die Kristalle verstärken die Kraft", "meiner Pokémon!"],
          ["Zersplittert…"],
          ["Kryppuk sieht aus wie eine", "Schneeflocke. Gefährlich schön."]),
        t("TRAINER_PERRY", "RITA", "hexmaniac", 6, 14, "DOWN", 3, [("Snorunt", 41), ("Sneasel", 42)],
          ["Hihihi… In den Kristallen sehe", "ich deine Zukunft…"],
          ["Die Kristalle haben gelogen…"],
          ["Ich sehe einen Gipfel in deiner", "Zukunft. Hihihi…"]),
    ],
    "MAP_HALUNA_ROUTE_8": [
        t("TRAINER_HUGH", "MORITZ", "swimmer_m", 28, 10, "RIGHT", 3, [("Toxapex", 41), ("Mantine", 42)],
          ["Durch das Riff kommt nur, wer", "mich besiegt!"],
          ["Ins Riff gekracht…"],
          ["Die Lücken im Riff sind schmal.", "Aber du findest sie!"], water=True),
        t("TRAINER_BRYAN", "JULIA", "swimmer_f", 52, 18, "UP", 3, [("Finizen", 42), ("Lapras", 43)],
          ["Ich schwimme bis zur Himmelsinsel!", "Kommst du mit?"],
          ["Ich mache eine Pause…"],
          ["Lapras trägt manchmal Schwimmer", "auf dem Rücken. Wie nett!"], water=True),
        t("TRAINER_BRANDEN", "KAI", "fisher", 25, 15, "DOWN", 3, [("Dragalge", 43), ("Veluza", 43)],
          ["Hier draußen beißen die großen", "Fische. Und ich auch!"],
          ["Abgeblitzt!"],
          ["Mit Glück beißt hier ein Dratini", "an. Ich warte noch."]),
    ],
    # ------------------------------------------------------------ Himmelsinsel
    "MAP_HALUNA_HIMMELSPFAD": [
        t("TRAINER_SAWYER_1", "FRANZ", "ace_m", 17, 33, "DOWN", 3, [("Hakamo-o", 47), ("Lycanroc", 48), ("Goodra", 48)],
          ["Wer zur Gipfelliga will, muss erst", "an mir vorbei!"],
          ["Du bist bereit für den Gipfel."],
          ["Weiter oben wird der Nebel dichter.", "Bleib auf dem Pfad!"]),
        t("TRAINER_GABRIELLE_1", "ALINA", "ace_f", 26, 19, "LEFT", 3, [("Salazzle", 48), ("Mimikyu", 48), ("Ribombee", 49)],
          ["Ich trainiere hier oben jeden Tag.", "Die Luft ist dünn, aber klar!"],
          ["Mir geht die Luft aus…"],
          ["Acht Siegel und ein starkes Team.", "Mehr braucht man nicht."]),
        t("TRAINER_MARCEL", "GORM", "dragon", 22, 11, "LEFT", 3, [("Shelgon", 49), ("Zweilous", 49), ("Dragonair", 50)],
          ["Die Drachen des Himmelspfads", "fürchten niemanden!"],
          ["Meine Drachen verneigen sich."],
          ["Oben in der Liga wartet DRACO. Er", "ist noch viel stärker als ich."]),
    ],
    # ------------------------------------------------------------ Zusatzinseln
    "MAP_HALUNA_ROUTE_9": [
        t("TRAINER_ALBERTO", "LUKA", "swimmer_m", 8, 16, "RIGHT", 3, [("Chinchou", 32), ("Wailmer", 33)],
          ["Im Kanal zwischen den Felsen", "schwimme ich am liebsten!"],
          ["Gegen einen Felsen gestoßen…"],
          ["In Perlendorf tauchen sie nach", "Perlen. Schau es dir an!"], water=True),
        t("TRAINER_ED", "IDA", "swimmer_f", 42, 8, "DOWN", 3, [("Luvdisc", 32), ("Pelipper", 33)],
          ["Liebiskus bringen Glück! Mal", "sehen, ob es reicht!"],
          ["Das Glück ist weg…"],
          ["Lanturn leuchten nachts im Wasser.", "Wunderschön!"], water=True),
    ],
    "MAP_HALUNA_MONDGROTTE": [
        t("TRAINER_DECLAN", "SELMA", "hexmaniac", 5, 12, "RIGHT", 3, [("Sableye", 36), ("Duskull", 36), ("Shiinotic", 37)],
          ["Hihihi… Der Mondsee zeigt mir", "deine Zukunft…"],
          ["Der Mond hat sich versteckt…"],
          ["Lunastein und Sonnfel streiten sich", "seit Jahrhunderten. Hihihi…"]),
        t("TRAINER_ZANDER", "MILAN", "psychic", 24, 17, "LEFT", 3, [("Munna", 36), ("Lunatone", 37), ("Solrock", 37)],
          ["Ich meditiere am Mondsee. Störe", "mich nicht… zu spät!"],
          ["Meine Konzentration ist dahin."],
          ["Bei Vollmond tanzen hier Piepi.", "Ich habe es gesehen!"]),
    ],
    "MAP_HALUNA_ROUTE_10": [
        t("TRAINER_LEAH", "ROSI", "swimmer_f", 16, 13, "LEFT", 3, [("Lotad", 30), ("Luvdisc", 31)],
          ["Von hier aus riecht man schon die", "Blumen von Blütenhain!"],
          ["Ich gehe lieber Blumen pflücken."],
          ["In Blütenhain gibt es Flabébé in", "allen Farben."], water=True),
        t("TRAINER_ROSE_1", "MATS", "swimmer_m", 4, 19, "UP", 3, [("Mantyke", 31), ("Wingull", 30)],
          ["Ich schwimme jeden Morgen eine", "Runde um die Blüteninsel!"],
          ["Krampf! Pause!"],
          ["Mantirps schwimmen in Gruppen.", "Sieht aus wie ein Ballett."], water=True),
    ],
    "MAP_HALUNA_STURMFELS": [
        t("TRAINER_VIOLET", "VOLT", "ace_m", 16, 15, "DOWN", 3, [("Emolga", 38), ("Heliolisk", 39), ("Zebstrika", 40)],
          ["Spürst du die Spannung in der", "Luft? Gleich knallt es!"],
          ["Kurzschluss!"],
          ["Bei Gewitter lädt sich mein Team", "von selbst auf."]),
        t("TRAINER_DUSTY_1", "STORM", "bird", 27, 11, "LEFT", 3, [("Corvisquire", 38), ("Kilowattrel", 40)],
          ["Nur die stärksten Vögel fliegen", "durch dieses Gewitter!"],
          ["Vom Blitz getroffen…"],
          ["Kilowattrel lieben Gewitter.", "Sie fliegen mitten hinein!"]),
    ],
    "MAP_HALUNA_ROUTE_11": [
        t("TRAINER_CHIP", "REGINA", "swimmer_f", 30, 9, "LEFT", 3, [("Finneon", 28), ("Wattrel", 29)],
          ["Regen beim Schwimmen? Ich werde", "doch sowieso nass!"],
          ["Untergegangen…"],
          ["Auf Sturmfels donnert es ohne", "Pause. Pass auf dich auf!"], water=True),
    ],
    "MAP_HALUNA_GLASSTRAND": [
        t("TRAINER_FOSTER", "FLINT", "kindler", 8, 12, "RIGHT", 3, [("Rolycoly", 34), ("Charcadet", 35), ("Heatmor", 35)],
          ["Der Strand aus Vulkanglas ist", "mein Revier!"],
          ["Mein Feuer ist erloschen."],
          ["Barschwa sehen aus wie Ameisen-", "bären. Sie lieben Hitze!"]),
        t("TRAINER_LOLA_1", "LAVA", "ace_f", 21, 13, "LEFT", 3, [("Salazzle", 36), ("Centiskorch", 37)],
          ["Die Lagune ist warm, ich bin", "heiß. Los geht's!"],
          ["Abgekühlt…"],
          ["Infernopod ist lang wie ein Zug.", "Und heiß wie ein Ofen."]),
    ],
    "MAP_HALUNA_ROUTE_12": [
        t("TRAINER_AUSTINA", "BJÖRN", "swimmer_m", 24, 5, "LEFT", 3, [("Mareanie", 28), ("Skrelp", 29)],
          ["Das Wasser wird hier immer wärmer.", "Perfekt zum Kämpfen!"],
          ["Mir ist zu heiß geworden."],
          ["Auf dem Glasstrand funkelt der", "Sand wie Sterne."], water=True),
    ],
}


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
