"""Quest log of Pokemon Legenden Haluna (ISLAND PAD, src/haluna_quests.c).

Writes
  src/data/haluna_quests.h           the quest table (English texts, conditions, places)
  tools/haluna_lang/de/quests.txt    the German texts

A quest is done when all its flags are set and its variable has reached the value.
Main quests run in story order: the log shows the finished ones and the next open one.
Side quests show up once their unlock condition holds. The quests of the island people come from
sidequests.py.

Run from the repository root:  python3 tools/haluna_quests/quests.py
"""
import os
import sys

import sidequests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_map"))
import ritual_sites   # noqa: E402  (the places of the island trials)


def cond(flags=(), var=None, val=0):
    return {"flags": list(flags), "var": var, "val": val}


def q(title, de_title, goal, de_goal, place, done, unlock=None, progress=None):
    return dict(title=title, de_title=de_title, goal=goal, de_goal=de_goal, place=place,
                done=done, unlock=unlock or cond(), progress=progress)


CAPTAINS = [
    ("MARLIN", "in der LAGUNE DER WELLEN"),
    ("BALDUR", "auf der ASCHENLICHTUNG"),
    ("KIANA", "am LAVA-ALTAR"),
    ("AURO", "auf den WINDTERRASSEN"),
    ("MAILE", "auf der BLÜTENLICHTUNG"),
    ("KOA", "im STEINKREIS"),
    ("NOA", "auf dem STERNENHÜGEL"),
    ("LANI", "in der PERLENGROTTE"),
]
TRIALS = [
    # town, place, king, queen?
    ("PALMGROVE", "Palmenhain", "PALMENHAIN", "KORALIA", True),
    ("ASHVALE", "Aschental", "ASCHENTAL", "SANDRO", False),
    ("THERMAL CITY", "Thermalstadt", "THERMALSTADT", "HELIOS", False),
    ("FALLTOP", "Fallhöhe", "FALLHOEHE", "FALKO", False),
    ("VINEVILLE", "Lianendorf", "LIANENDORF", "FLORA", True),
    ("DUNE POST", "Dünenposten", "DUENENPOSTEN", "ROCCO", False),
    ("STARHAVEN", "Sternhafen", "STERNHAFEN", "SELENE", True),
    ("PEARLTON", "Perlendorf", "PERLENDORF", "PERLA", True),
]


def trial(i):
    """two quests: the captain's trial with the totem Pokemon (ritual_sites.py), then the king / queen"""
    en, de, sec, king, queen = TRIALS[i]
    title_en, title_de = ("Queen" if queen else "King"), ("Königin" if queen else "König")
    site = ritual_sites.SITES["Haluna" + "".join(w.capitalize() for w in sec.split("_"))]
    captain, at_de = CAPTAINS[i]
    return [
        q(f"Trial of {en.title()}", f"Prüfung: {de}",
          f"Captain {captain} and the TOTEM are waiting at the {site['en']}!",
          f"Captain {captain} und das TOTEM warten {at_de}!",
          site["mapsec"].replace("MAPSEC_HALUNA_", ""), cond([f"FLAG_HALUNA_TRIAL_{i + 1}"])),
        q(f"Arena of {en.title()}", f"Arena: {de}",
          f"Win the GRAND TRIAL against Island {title_en} {king}!",
          f"Gewinne die GROSSE PRÜFUNG gegen Insel{title_de.lower()} {king}!",
          sec, cond([f"FLAG_BADGE0{i + 1}_GET"])),
    ]


MAIN = [
    q("A first partner", "Der erste Partner",
      "Get your first POKéMON from PROF. MARINO in the beach lab.",
      "Hol dir im Strand-Labor von PROF. MARINO dein erstes POKéMON.",
      "MUSCHELBUCHT", cond(["FLAG_SYS_POKEMON_GET"])),
    q("Trouble at the reef", "Ärger am Riff",
      "TEAM EBB is drilling at the CORAL REEF. Drive the grunts away!",
      "TEAM EBBE bohrt am KORALLENRIFF. Vertreibe die Rüpel!",
      "KORALLENRIFF", cond(["FLAG_HALUNA_REEF_CLEARED"])),
    *trial(0), *trial(1), *trial(2),
    q("The Ember Crater", "Der Glutkrater",
      "Beat Admiral MARINA in the EMBER CRATER to free the harbour!",
      "Besiege Admiralin MARINA im GLUTKRATER. Dann ist der Hafen frei!",
      "GLUTKRATER", cond(["FLAG_HALUNA_CRATER_CLEARED"])),
    *trial(3),
    q("The Jungle Ruins", "Die Dschungelruinen",
      "TEAM EBB digs for the TIDE STONE in the JUNGLE RUINS!",
      "TEAM EBBE gräbt in den RUINEN nach dem GEZEITENSTEIN!",
      "DSCHUNGELRUINEN", cond(["FLAG_HALUNA_RUINS_DONE"])),
    *trial(4), *trial(5),
    q("The hideout", "Das Versteck",
      "Storm the hideout in the SALT CAVE and beat Captain GRAUWAL!",
      "Stürme das Versteck in der SALZHÖHLE und besiege Kapitän GRAUWAL!",
      "SALZHOEHLE", cond(["FLAG_HALUNA_HIDEOUT_DONE"])),
    *trial(6), *trial(7),
    q("The summit path", "Der Gipfelweg",
      "Climb the SKY PATH. JONAH is waiting for one last battle.",
      "Steig den HIMMELSPFAD hinauf. JONAH wartet auf einen letzten Kampf.",
      "HIMMELSPFAD", cond(["FLAG_HALUNA_JONAH_5"])),
    q("The Summit League", "Die Gipfelliga",
      "Beat the ELITE FOUR and the Champion of the SUMMIT LEAGUE.",
      "Besiege die TOP VIER und den Champion der GIPFELLIGA.",
      "GIPFELLIGA", cond(["FLAG_SYS_GAME_CLEAR"])),
    # ---- post-game story
    q("An apology", "Eine Entschuldigung",
      "GRAUWAL and MARINA are waiting for you on STAR ATOLL.",
      "GRAUWAL und MARINA warten auf dem STERNENATOLL auf dich.",
      "STERNENATOLL", cond(["FLAG_HALUNA_GRAUWAL_GIFT"])),
    q("The storm surge", "Die Sturmflut",
      "Captain BRACK calls up storms at STORMROCK. Stop him!",
      "Captain BRACK ruft am STURMFELS Stürme herbei. Halte ihn auf!",
      "STURMFELS", cond(var="VAR_HALUNA_FLOOD", val=1)),
    q("Moonlit shards", "Mondlicht-Splitter",
      "BRACK's crew charges shards in MOON GROTTO. Beat them!",
      "Bracks Crew lädt in der MONDGROTTE Splitter auf. Besiege sie!",
      "MONDGROTTE", cond(var="VAR_HALUNA_FLOOD", val=2)),
    q("Glass Beach", "Der Glasstrand",
      "BRACK wants to wake a sea POKéMON at GLASS BEACH. Stop him!",
      "BRACK will am GLASSTRAND ein Meeres-POKéMON wecken. Halte ihn auf!",
      "GLASSTRAND", cond(var="VAR_HALUNA_FLOOD", val=3)),
    q("Jonah's news", "Jonahs Nachricht",
      "JONAH waits in SHELLCOVE. He saw something in the sky.",
      "JONAH wartet in MUSCHELBUCHT auf dich. Er hat etwas am Himmel gesehen.",
      "MUSCHELBUCHT", cond(var="VAR_HALUNA_RIFT", val=1)),
    q("Rifts in the sky", "Risse im Himmel",
      "A rift opened above BLOOMGROVE. NOVA wants to test you.",
      "Über BLÜTENHAIN ist ein Riss. NOVA will dich testen.",
      "BLUETENHAIN", cond(var="VAR_HALUNA_RIFT", val=2)),
    q("The Primeval Forest", "Der Urzeitwald",
      "JONAH wants a sixth battle in the PRIMEVAL FOREST.",
      "JONAH will im URZEITWALD ein sechstes Mal gegen dich kämpfen.",
      "URZEITWALD", cond(var="VAR_HALUNA_RIFT", val=3)),
    q("Nova's last battle", "Novas Endkampf",
      "NOVA is waiting on STAR ATOLL for her final battle.",
      "NOVA wartet auf dem STERNENATOLL auf den Endkampf.",
      "STERNENATOLL", cond(var="VAR_HALUNA_RIFT", val=4)),
    q("Under the crater", "Unter dem Krater",
      "Something stirs under the crater. King HELIOS waits there.",
      "Unter dem GLUTKRATER regt sich etwas. König HELIOS wartet dort.",
      "GLUTKRATER", cond(var="VAR_HALUNA_LEGEND", val=1)),
    q("Above the clouds", "Über den Wolken",
      "DRACO of the ELITE FOUR tests you on the SKY PATH.",
      "DRACO aus den TOP VIER prüft dich auf dem HIMMELSPFAD.",
      "HIMMELSPFAD", cond(var="VAR_HALUNA_LEGEND", val=2)),
    q("Champ vs. Champ", "Champ gegen Champ",
      "Champion AURELIA challenges you in the PEARL HALL.",
      "Championesse AURELIA fordert dich in der PERLENHALLE heraus.",
      "PERLENDORF", cond(var="VAR_HALUNA_LEGEND", val=3)),
    q("The treasure map", "Die Schatzkarte",
      "MARINA has the first piece of the treasure map on STAR ATOLL.",
      "MARINA hat auf dem STERNENATOLL das erste Stück der Schatzkarte.",
      "STERNENATOLL", cond(var="VAR_HALUNA_TREASURE", val=1)),
    q("The treasure hunter", "Der Schatzjäger",
      "Treasure hunter SILAS digs in DUNE POST. Win his piece of the map!",
      "SILAS gräbt in DÜNENPOSTEN. Gewinne sein Kartenstück!",
      "DUENENPOSTEN", cond(var="VAR_HALUNA_TREASURE", val=2)),
    q("The last map piece", "Das letzte Kartenstück",
      "Queen FLORA guards the last piece in VINEVILLE. Beat her again!",
      "Königin FLORA hütet in LIANENDORF das letzte Stück. Besiege sie noch einmal!",
      "LIANENDORF", cond(var="VAR_HALUNA_TREASURE", val=3)),
    q("The crystal heart", "Das Kristallherz",
      "SILAS dug through to the CRYSTAL CHAMBER. Follow him!",
      "SILAS hat sich zur KRISTALLKAMMER durchgegraben. Folge ihm!",
      "SALZHOEHLE", cond(var="VAR_HALUNA_TREASURE", val=4)),
    q("Tourney: round 1", "Turnier: Runde 1",
      "KORALIA and SANDRO fight you one after the other in PALMGROVE.",
      "KORALIA und SANDRO kämpfen in PALMENHAIN nacheinander gegen dich.",
      "PALMENHAIN", cond(var="VAR_HALUNA_TOURNEY", val=1)),
    q("Tourney: round 2", "Turnier: Runde 2",
      "FALKO and ROCCO are waiting in FALLTOP.",
      "FALKO und ROCCO warten in FALLHÖHE.",
      "FALLHOEHE", cond(var="VAR_HALUNA_TOURNEY", val=2)),
    q("Tourney: the final", "Turnier: Finale",
      "Beat SELENE and PERLA for the CROWN OF ALL ISLANDS!",
      "Besiege SELENE und PERLA für die KRONE ALLER INSELN!",
      "PERLENDORF", cond(var="VAR_HALUNA_TOURNEY", val=3)),
    q("The island guardians", "Die Inselwächter",
      "Call GEZEITORA, SELENARA (at night) and SOLKOA (by day)!",
      "Ruf GEZEITORA, SELENARA (nachts) und SOLKOA (am Tag)!",
      "KORALLENRIFF", cond(["FLAG_HALUNA_MET_GEZEITORA", "FLAG_HALUNA_MET_SELENARA", "FLAG_HALUNA_MET_SOLKOA"])),
    q("The song of the deep", "Das Lied der Tiefe",
      "PERLA hears a song from the sea. Visit her in PEARLTON!",
      "PERLA hört ein Lied aus dem Meer. Besuch sie in PERLENDORF!",
      "PERLENDORF", cond(var="VAR_HALUNA_DEPTH", val=1)),
    q("The tide tablets", "Die Gezeitentafeln",
      "Dive below the CORAL REEF, ROUTE 8 and ROUTE 9 for three tablets!",
      "Tauch unter KORALLENRIFF, ROUTE 8 und ROUTE 9 nach drei Tafeln!",
      "ROUTE_8", cond(var="VAR_HALUNA_DEPTH", val=2)),
    q("The sunken temple", "Der versunkene Tempel",
      "Dive on ROUTE 12 and go through the open gate!",
      "Tauch auf ROUTE 12 und geh durch das offene Tor!",
      "ROUTE_12", cond(var="VAR_HALUNA_DEPTH", val=3)),
    q("Perla's treasure", "Perlas Schatz",
      "Tell PERLA in PEARLTON who was singing in the temple.",
      "Erzähl PERLA in PERLENDORF, wer im Tempel gesungen hat.",
      "PERLENDORF", cond(var="VAR_HALUNA_DEPTH", val=4)),
]

SHRINE_MONS = [("TIKIVOLT", "TIKIVOLT", "TIKIVOLT", "an ELECTRIC", "ein ELEKTRO"),
         ("TRAUMOAI", "TRAUMOAI", "TRAUMOAI", "a PSYCHIC", "ein PSYCHO"),
         ("URWALEON", "URWALEON", "URWALEON", "a GRASS", "ein PFLANZEN"),
         ("ATOLLORA", "ATOLLORA", "ATOLLORA", "a WATER", "ein WASSER")]


def legendary(en, de, place, flag, unlock, en_where, de_where):
    return q(en, de, f"{en} waits {en_where}. Catch or beat it!",
             f"{de} wartet {de_where}. Fang oder besiege es!", place, cond([flag]), unlock)


SIDE = [
    q("Catch goals", "Fangziele",
      "Catch many kinds of POKéMON! PROF. MARINO sends rewards by parcel.",
      "Fang viele POKéMON-Arten! PROF. MARINO schickt dir die Belohnungen.",
      "MUSCHELBUCHT", cond(var="VAR_HALUNA_DEX_REWARDS", val=12), cond(["FLAG_SYS_POKEMON_GET"]),
      progress=("VAR_HALUNA_DEX_REWARDS", 12)),
] + [
    q(en, de, f"Bring {a} POKéMON to the call stone in the GUARDIAN SHRINE.",
      f"Bring {b}-POKéMON zum Rufstein im WÄCHTERSCHREIN.",
      "WAECHTERSCHREIN", cond([f"FLAG_HALUNA_MET_{up}"]), cond(["FLAG_HALUNA_GRAUWAL_GIFT"]))
    for up, en, de, a, b in SHRINE_MONS
] + [
    legendary("KYOGRE", "KYOGRE", "GLASSTRAND", "FLAG_HALUNA_MET_KYOGRE", cond(var="VAR_HALUNA_FLOOD", val=3),
              "at GLASS BEACH", "am GLASSTRAND"),
    legendary("NIHILEGO", "ANEGO", "BLUETENHAIN", "FLAG_HALUNA_MET_NIHILEGO", cond(var="VAR_HALUNA_RIFT", val=2),
              "above BLOOMGROVE", "über BLÜTENHAIN"),
    legendary("BUZZWOLE", "MASSKITO", "URZEITWALD", "FLAG_HALUNA_MET_BUZZWOLE", cond(var="VAR_HALUNA_RIFT", val=3),
              "in the PRIMEVAL FOREST", "im URZEITWALD"),
    legendary("CELESTEELA", "KOPPLOSIO", "STERNENATOLL", "FLAG_HALUNA_MET_CELESTEELA", cond(var="VAR_HALUNA_RIFT", val=4),
              "on STAR ATOLL", "auf dem STERNENATOLL"),
    legendary("GROUDON", "GROUDON", "GLUTKRATER", "FLAG_HALUNA_MET_GROUDON", cond(var="VAR_HALUNA_LEGEND", val=1),
              "in the EMBER CRATER", "im GLUTKRATER"),
    q("RAYQUAZA", "RAYQUAZA",
      "Catch RAYQUAZA on the SKY PATH! It can carry you above the clouds.",
      "Fang RAYQUAZA auf dem HIMMELSPFAD! Es trägt dich über die Wolken.",
      "HIMMELSPFAD", cond(["FLAG_HALUNA_RIDE_RAYQUAZA"]), cond(var="VAR_HALUNA_LEGEND", val=2)),
    q("Isles in the sky", "Die Wolkeninseln",
      "Tap RAYQUAZA in the ISLAND PAD and beat AERIA above the clouds!",
      "Tipp im INSELPAD auf RAYQUAZA und besiege AERIA über den Wolken!",
      "HIMMELSPFAD", cond(var="VAR_HALUNA_SKY", val=1), cond(["FLAG_HALUNA_RIDE_RAYQUAZA"])),
    legendary("HO-OH", "HO-OH", "HIMMELSPFAD", "FLAG_HALUNA_MET_HOOH", cond(var="VAR_HALUNA_SKY", val=1),
              "on the SKY THRONE", "auf dem HIMMELSTHRON"),
    legendary("LUGIA", "LUGIA", "ROUTE_12", "FLAG_HALUNA_MET_LUGIA", cond(var="VAR_HALUNA_DEPTH", val=3),
              "in the SUNKEN TEMPLE", "im VERSUNKENEN TEMPEL"),
    q("Three hidden springs", "Drei verborgene Quellen",
      "Touch the spring stones behind three waterfalls to meet SUICUNE!",
      "Berühre die Quellsteine hinter drei Wasserfällen, dann kommt SUICUNE!",
      "FALLHOEHE", cond(["FLAG_HALUNA_MET_SUICUNE"]), cond(["FLAG_SYS_GAME_CLEAR", "FLAG_RECEIVED_HM_WATERFALL"])),
    legendary("DIANCIE", "DIANCIE", "SALZHOEHLE", "FLAG_HALUNA_MET_DIANCIE", cond(var="VAR_HALUNA_TREASURE", val=4),
              "in the CRYSTAL CHAMBER", "in der KRISTALLKAMMER"),
    q("Tree Master LIANA", "Baumherrin LIANA",
      "Win 20 battles in a row in the BATTLE TREE to meet LIANA.",
      "Gewinne im KAMPFBAUM 20 Kämpfe am Stück, dann kommt LIANA.",
      "GIPFELLIGA", cond(var="VAR_HALUNA_TREE_BEST", val=20), cond(["FLAG_SYS_GAME_CLEAR"]),
      progress=("VAR_HALUNA_TREE_BEST", 20)),
    q("LIANA at full power", "LIANA mit voller Kraft",
      "Reach a streak of 50 in the BATTLE TREE. LIANA uses six POKéMON!",
      "Schaffe im KAMPFBAUM eine Serie von 50. LIANA hat sechs POKéMON!",
      "GIPFELLIGA", cond(var="VAR_HALUNA_TREE_BEST", val=50), cond(var="VAR_HALUNA_TREE_BEST", val=20),
      progress=("VAR_HALUNA_TREE_BEST", 50)),
]

# ---- where ISLAND ROTOM points to (src/haluna_rotom.c), keyed by the English title.
# ("s", map, script)  a person / sign with that script (skipped in the game while its object is hidden)
# ("w", map, dest)    the door / cave entrance of that map leading to dest
# an optional last element: a flag that makes this target done (e.g. one of several guardians)
def S(m, label, done=None):
    return ("s", m, label, done)


def Wp(m, dest, done=None):
    return ("w", m, dest, done)


def trial_targets(town):
    """(the trial at its site, the king / queen in the arena)"""
    t = town.upper()
    cap = "Haluna" + "".join(p.capitalize() for p in town.split("_"))
    host = ritual_sites.SITES[cap]["host"].replace("MAP_HALUNA_", "")
    way = [Wp("PERLENDORF", "MONDGROTTE")] if host == "MONDGROTTE" else []
    return (way + [S(host, f"{cap}_Ritual_EventScript_Enter"),
                   S(t + "_RITUAL", f"{cap}_Ritual_EventScript_Totem"),
                   S(t + "_RITUAL", f"{cap}_Ritual_EventScript_Captain")],
            [Wp(t, t + "_ARENA"), S(t + "_ARENA", f"{cap}_Arena_EventScript_Leader")])


TARGETS = {
    "A first partner": [Wp("MUSCHELBUCHT", "MUSCHELBUCHT_STRANDLABOR"),
                        S("MUSCHELBUCHT_STRANDLABOR", "HalunaMuschelbucht_Strandlabor_EventScript_Professor")],
    "Trouble at the reef": [S("KORALLENRIFF", "HalunaStory_Reef_Leader"), S("KORALLENRIFF", "HalunaStory_Reef_Grunt1"),
                            S("KORALLENRIFF", "HalunaStory_Reef_Grunt2")],
    "The Ember Crater": [S("GLUTKRATER", "HalunaStory_Crater_Marina")],
    "The Jungle Ruins": [Wp("ROUTE_5", "DSCHUNGELRUINEN"), S("DSCHUNGELRUINEN", "HalunaStory_Ruins_Leader")],
    "The hideout": [Wp("ROUTE_7", "SALZHOEHLE"), S("SALZHOEHLE", "HalunaStory_Hideout_Marina"),
                    Wp("SALZHOEHLE", "SALZHOEHLE_KRISTALLKAMMER"),
                    S("SALZHOEHLE_KRISTALLKAMMER", "HalunaStory_Hideout_Grauwal")],
    "The summit path": [S("HIMMELSPFAD", "HalunaStory_Himmelspfad_Jonah")],
    "The Summit League": [Wp("GIPFELLIGA", "GIPFELLIGA_HALLE")],
    "An apology": [S("STERNENATOLL", "HalunaStory_Atoll_Grauwal")],
    "The storm surge": [S("STURMFELS", "HalunaStory_Storm_Brack")],
    "Moonlit shards": [Wp("PERLENDORF", "MONDGROTTE"), S("MONDGROTTE", "HalunaStory_Moon_Grunt1"),
                       S("MONDGROTTE", "HalunaStory_Moon_Grunt2"), S("MONDGROTTE", "HalunaStory_Moon_Grunt3")],
    "Glass Beach": [S("GLASSTRAND", "HalunaStory_Glass_Brack")],
    "Jonah's news": [S("MUSCHELBUCHT", "HalunaStory_Rift_JonahHome")],
    "Rifts in the sky": [S("BLUETENHAIN", "HalunaStory_Rift_Nova1")],
    "The Primeval Forest": [S("URZEITWALD", "HalunaStory_Rift_JonahForest")],
    "Nova's last battle": [S("STERNENATOLL", "HalunaStory_Rift_Nova2")],
    "Under the crater": [S("GLUTKRATER", "HalunaStory_Legend_Helios")],
    "Above the clouds": [S("HIMMELSPFAD", "HalunaStory_Legend_Draco")],
    "Champ vs. Champ": [Wp("PERLENDORF", "PERLENDORF_PERLENHALLE"),
                        S("PERLENDORF_PERLENHALLE", "HalunaStory_Legend_Aurelia")],
    "The treasure map": [S("STERNENATOLL", "HalunaStory_Atoll_Marina")],
    "The treasure hunter": [S("DUENENPOSTEN", "HalunaStory_Treasure_Silas1")],
    "The last map piece": [S("LIANENDORF", "HalunaStory_Treasure_Flora")],
    "The crystal heart": [Wp("ROUTE_7", "SALZHOEHLE"), Wp("SALZHOEHLE", "SALZHOEHLE_KRISTALLKAMMER"),
                          S("SALZHOEHLE_KRISTALLKAMMER", "HalunaStory_Treasure_Silas2")],
    "Tourney: round 1": [S("PALMENHAIN", "HalunaStory_Tourney_Round1")],
    "Tourney: round 2": [S("FALLHOEHE", "HalunaStory_Tourney_Round2")],
    "Tourney: the final": [S("PERLENDORF", "HalunaStory_Tourney_Round3")],
    "The island guardians": [S("KORALLENRIFF", "HalunaStory_Call_Gezeitora", "FLAG_HALUNA_MET_GEZEITORA"),
                             Wp("PERLENDORF", "MONDGROTTE", "FLAG_HALUNA_MET_SELENARA"),
                             S("MONDGROTTE", "HalunaStory_Call_Selenara", "FLAG_HALUNA_MET_SELENARA"),
                             S("ROUTE_7", "HalunaStory_Call_Solkoa", "FLAG_HALUNA_MET_SOLKOA")],
    "The song of the deep": [S("PERLENDORF", "HalunaDeep_EventScript_Perla")],
    "The tide tablets": [S("UNTERWASSER_KORALLENRIFF", "HalunaDeep_EventScript_Tablet1", "FLAG_HALUNA_TIDE_TABLET_1"),
                         S("UNTERWASSER_ROUTE_8", "HalunaDeep_EventScript_Tablet2", "FLAG_HALUNA_TIDE_TABLET_2"),
                         S("UNTERWASSER_ROUTE_9", "HalunaDeep_EventScript_Tablet3", "FLAG_HALUNA_TIDE_TABLET_3")],
    "The sunken temple": [Wp("UNTERWASSER_ROUTE_12", "UNTERWASSER_TEMPEL"), S("TIEFENTEMPEL", "HalunaDeep_EventScript_Murena")],
    "Perla's treasure": [S("PERLENDORF", "HalunaDeep_EventScript_Perla")],
    "Isles in the sky": [S("WOLKENINSELN", "HalunaSky_EventScript_Aeria")],
    "HO-OH": [Wp("WOLKENINSELN", "HIMMELSTHRON"), S("HIMMELSTHRON", "HalunaSky_EventScript_HoOh")],
    "LUGIA": [Wp("UNTERWASSER_ROUTE_12", "UNTERWASSER_TEMPEL"), S("TIEFENTEMPEL", "HalunaDeep_EventScript_Lugia")],
    "Three hidden springs": [S("URZEITWALD", "HalunaDeep_EventScript_Spring2", "FLAG_HALUNA_SPRING_2"),
                             S("MONDGROTTE", "HalunaDeep_EventScript_Spring3", "FLAG_HALUNA_SPRING_3"),
                             S("QUELLGROTTE", "HalunaDeep_EventScript_Spring1", "FLAG_HALUNA_SPRING_1"),
                             Wp("FALLHOEHE", "QUELLGROTTE"), S("QUELLGROTTE", "HalunaDeep_EventScript_Suicune")],
    "Catch goals": [],   # the rewards come by parcel
    "KYOGRE": [S("GLASSTRAND", "HalunaStory_Glass_Kyogre")],
    "NIHILEGO": [S("BLUETENHAIN", "HalunaStory_Rift_Nihilego")],
    "BUZZWOLE": [S("URZEITWALD", "HalunaStory_Rift_Buzzwole")],
    "CELESTEELA": [S("STERNENATOLL", "HalunaStory_Rift_Celesteela")],
    "GROUDON": [S("GLUTKRATER", "HalunaStory_Legend_Groudon")],
    "RAYQUAZA": [S("HIMMELSPFAD", "HalunaStory_Legend_Rayquaza")],
    "DIANCIE": [Wp("ROUTE_7", "SALZHOEHLE"), Wp("SALZHOEHLE", "SALZHOEHLE_KRISTALLKAMMER"),
                S("SALZHOEHLE_KRISTALLKAMMER", "HalunaStory_Treasure_Diancie")],
    "Tree Master LIANA": [Wp("GIPFELLIGA", "KAMPFBAUM"), S("KAMPFBAUM", "HalunaTree_EventScript_Receptionist")],
    "LIANA at full power": [Wp("GIPFELLIGA", "KAMPFBAUM"), S("KAMPFBAUM", "HalunaTree_EventScript_Receptionist")],
}
for _i, (_en, _de, _town, _king, _queen) in enumerate(TRIALS):
    TARGETS[f"Trial of {_en.title()}"], TARGETS[f"Arena of {_en.title()}"] = trial_targets(_town)
for _up, _en, *_ in SHRINE_MONS:
    TARGETS[_en] = [Wp("URZEITWALD", "WAECHTERSCHREIN"),
                    S("WAECHTERSCHREIN", f"HalunaWaechterschrein_EventScript_Call{_up.capitalize()}")]


# ---- the quests of the island people: open as soon as the town was visited
for _q in sidequests.QUESTS:
    _town = _q["town"].upper()
    _done = sidequests.done_flag(_q)
    # maps without a map section of their own: the place they belong to
    _place = {"QUELLGROTTE": "FALLHOEHE", "TIEFENTEMPEL": "ROUTE_12", "WOLKENINSELN": "HIMMELSPFAD"}.get(_town, _town)
    SIDE.append(q(*_q["title"], *_q["goal"], _place, cond([_done]),
                  cond(["FLAG_SYS_POKEMON_GET"] + _q.get("unlock", [f"FLAG_VISITED_HALUNA_{_town}"]))))

    def _person(who, done=None):
        where, _, house = who[0].partition("_")
        mid = who[0].upper()
        door = [Wp(where.upper(), mid, done)] if house else []
        return door + [S(mid, f"Haluna{who[0]}_EventScript_{who[1]}", done)]

    _t = _person(_q["giver"], sidequests.step_flag(_q) if _q["kind"] == "parcel" else None)
    if _q["kind"] == "parcel":
        _t += _person(_q["to"])
    if _q["kind"] == "lost":
        _t.append(S(_q["at"][0], sidequests.lost_label(_q)))
    assert _q["title"][0] not in TARGETS
    TARGETS[_q["title"][0]] = _t


def resolve(spec):
    """(map id, x, y, object flag) of a target"""
    import json
    kind, m, what, _ = spec
    mid = "MAP_HALUNA_" + m
    path = None
    for f in os.listdir(os.path.join(ROOT, "data", "maps")):
        p = os.path.join(ROOT, "data", "maps", f, "map.json")
        if f.startswith("Haluna") and os.path.exists(p):
            j = json.load(open(p, encoding="utf-8"))
            if j["id"] == mid:
                path = j
                break
    assert path, "no map " + mid
    if kind == "w":
        for w in path.get("warp_events", []):
            if w["dest_map"] == "MAP_HALUNA_" + what:
                return mid, w["x"], w["y"], "0"
        raise SystemExit(f"quests: no warp {mid} -> {what}")
    for o in path.get("object_events", []):
        if o.get("script") == what:
            flag = o.get("flag", "0") or "0"
            return mid, o["x"], o["y"], flag
    for b in path.get("coord_events", []) + path.get("bg_events", []):
        if b.get("script") == what:
            return mid, b["x"], b["y"], "0"
    raise SystemExit(f"quests: no {what} on {mid}")


# the speech bubble of the pad: two lines of the narrow font (~172 px)
LINE = 36


def wrap(text, width=LINE):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    lines.append(cur)
    assert len(lines) <= 2, "too long for the speech bubble: " + text
    return "\\n".join(lines)


def c_cond(c):
    flags = (c["flags"] + ["0"] * 4)[:4]
    return "{.flags = {%s}, .var = %s, .value = %d}" % (", ".join(flags), c["var"] or "0", c["val"])


def main():
    out = ["// Generated by tools/haluna_quests/quests.py - do not edit.", ""]
    de = ["# Quest log of the ISLAND PAD (generated by tools/haluna_quests/quests.py - do not edit).", ""]
    for kind, quests in (("QUEST_MAIN", MAIN), ("QUEST_SIDE", SIDE)):
        for x in quests:
            x["kind"] = kind
    allq = MAIN + SIDE
    # targets first: one table, every quest points to its slice
    out.append("static const struct HalunaQuestTarget sHalunaQuestTargets[] =\n{")
    starts, n = [], 0
    for x in allq:
        specs = TARGETS.get(x["title"], [])
        starts.append((n, len(specs)))
        for spec in specs:
            mid, tx, ty, flag = resolve(spec)
            out.append(f"    {{.map = {mid}, .x = {tx}, .y = {ty}, .hiddenFlag = {flag}, .doneFlag = {spec[3] or '0'}}},"
                       f"   // {x['title']}")
            n += 1
    out.append("};")
    out.append("")
    missing = [x["title"] for x in allq if x["title"] not in TARGETS]
    assert not missing, "quests without a target: " + ", ".join(missing)
    out.append("static const struct HalunaQuest sHalunaQuests[] =\n{")
    seen = set()
    for x, (t0, tn) in zip(allq, starts):
        prog = x["progress"]
        goal = wrap(x["goal"])
        out.append("    {")
        out.append(f'        .title = COMPOUND_STRING("{x["title"]}"),')
        out.append(f'        .goal = COMPOUND_STRING("{goal}"),')
        out.append(f'        .mapsec = MAPSEC_HALUNA_{x["place"]},')
        out.append(f'        .kind = {x["kind"]},')
        out.append(f'        .done = {c_cond(x["done"])},')
        out.append(f'        .unlock = {c_cond(x["unlock"])},')
        out.append(f'        .targetStart = {t0},')
        out.append(f'        .targetCount = {tn},')
        if prog:
            out.append(f'        .progressVar = {prog[0]},')
            out.append(f'        .progressMax = {prog[1]},')
        out.append("    },")
        for en, txt, tag in ((x["title"], x["de_title"], "raw"), (goal, x["de_goal"], "pad")):
            key = "=" + en
            if key in seen:
                continue
            seen.add(key)
            de += [f"{key} [{tag}]", txt, ""]
    out.append("};")
    out.append("")
    with open(os.path.join(ROOT, "src", "data", "haluna_quests.h"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    with open(os.path.join(ROOT, "tools", "haluna_lang", "de", "quests.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(de))
    print(f"quests: {len(MAIN)} main, {len(SIDE)} side")


if __name__ == "__main__":
    main()
