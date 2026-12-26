#!/usr/bin/env python3
"""
Wild encounter tables for the Haluna-Archipel (Pokemon Legenden ALOLA).

Alola species and Alolan forms make up most of every table; the remaining
slots hold species that fit the place (coast, volcano, jungle, desert, ...).
With WE_OW_ENCOUNTERS = TRUE and WE_VANILLA_RANDOM = FALSE the land and water
tables spawn as visible overworld Pokemon. Fishing and Rock Smash stay as
action encounters, since they cannot be seen beforehand.

Usage (from the repository root):
  python3 tools/haluna_map/encounters.py            # validate + print an overview
  python3 tools/haluna_map/encounters.py --merge    # add/update the tables of every
                                                    # Haluna map that already exists in
                                                    # src/data/wild_encounters.json
Maps are expected to be named MAP_HALUNA_<PLACE>, e.g. MAP_HALUNA_ROUTE_1.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WILD_JSON = os.path.join(ROOT, "src", "data", "wild_encounters.json")
SPECIES_H = os.path.join(ROOT, "include", "constants", "species.h")

# Slot rates come from the "gWildMonHeaders" group in wild_encounters.json:
#   land  (12): 20 20 10 10 10 10 5 5 4 4 1 1
#   water  (5): 60 30 5 4 1
#   rock   (5): 60 30 5 4 1
#   fishing(10): old rod 70 30 | good rod 60 20 20 | super rod 40 40 15 4 1
LAND_RATES = [20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1]
FIVE_RATES = [60, 30, 5, 4, 1]

ALOLA = {
    "PIKIPEK", "TRUMBEAK", "TOUCANNON", "YUNGOOS", "GUMSHOOS", "GRUBBIN", "CHARJABUG",
    "VIKAVOLT", "CRABRAWLER", "CRABOMINABLE", "ORICORIO", "ORICORIO_POM_POM", "ORICORIO_PAU",
    "ORICORIO_SENSU", "CUTIEFLY", "RIBOMBEE", "ROCKRUFF", "LYCANROC", "LYCANROC_MIDNIGHT",
    "LYCANROC_DUSK", "WISHIWASHI", "MAREANIE", "TOXAPEX", "MUDBRAY", "MUDSDALE", "DEWPIDER",
    "ARAQUANID", "FOMANTIS", "LURANTIS", "MORELULL", "SHIINOTIC", "SALANDIT", "SALAZZLE",
    "STUFFUL", "BEWEAR", "BOUNSWEET", "STEENEE", "TSAREENA", "COMFEY", "ORANGURU",
    "PASSIMIAN", "WIMPOD", "GOLISOPOD", "SANDYGAST", "PALOSSAND", "PYUKUMUKU", "MINIOR",
    "KOMALA", "TURTONATOR", "TOGEDEMARU", "MIMIKYU", "BRUXISH", "DRAMPA", "DHELMISE",
    "JANGMO_O", "HAKAMO_O", "KOMMO_O",
    "RATTATA_ALOLA", "RATICATE_ALOLA", "SANDSHREW_ALOLA", "SANDSLASH_ALOLA", "VULPIX_ALOLA",
    "NINETALES_ALOLA", "DIGLETT_ALOLA", "DUGTRIO_ALOLA", "MEOWTH_ALOLA", "GEODUDE_ALOLA",
    "GRAVELER_ALOLA", "GOLEM_ALOLA", "GRIMER_ALOLA", "MUK_ALOLA", "MAROWAK_ALOLA",
    "PERSIAN_ALOLA", "RAICHU_ALOLA", "EXEGGUTOR_ALOLA",
    # the Pokémon only found in Haluna
    "KOKOLU", "PALMAGON", "FUNKINI", "MAGMAROK", "MUSCHLI", "KORALLON",
}
HALUNA = set()   # filled below from tools/haluna_mons/species2.py


def land(lo, hi, species):
    assert len(species) == 12
    span = hi - lo
    mons = []
    for i, s in enumerate(species):
        # common slots sit at the low end, rare slots at the high end
        a = lo + (span * i) // 22
        b = min(hi, a + max(1, span // 2))
        mons.append((a, b, s))
    return {"encounter_rate": 20, "mons": mons}


def five(lo, hi, species, rate=4):
    assert len(species) == 5
    return {"encounter_rate": rate, "mons": [(lo, hi, s) for s in species]}


def fishing(old, good, sup, rate=30):
    """old: (lo,hi,[2]) good: (lo,hi,[3]) super: (lo,hi,[5])"""
    mons = []
    for lo, hi, sp, n in (old + (2,), good + (3,), sup + (5,)):
        assert len(sp) == n
        mons += [(lo, hi, s) for s in sp]
    return {"encounter_rate": rate, "mons": mons}


SEA_FISH_EARLY = fishing((5, 10, ["WISHIWASHI", "ARROKUDA"]),
                         (10, 20, ["TATSUGIRI", "ALOMOMOLA", "CLAUNCHER"]),
                         (20, 30, ["BRUXISH", "SKRELP", "QWILFISH_HISUI", "RELICANTH", "DONDOZO"]))

# Exotic edition: one Alola anchor per place, the rest are regional forms (Galar, Hisui, Paldea),
# rare Gen 8/9 species and pseudo-legendary babies as rare finds.
TABLES = {
    # ------------------------------------------------------------ Korallinsel
    "MAP_HALUNA_ROUTE_1": {
        "land_mons": land(2, 5, [
            "PIKIPEK", "FIDOUGH", "TANDEMAUS", "SMOLIV", "PAWMI", "ZIGZAGOON_GALAR",
            "NYMBLE", "LECHONK", "MILCERY", "FLITTLE", "TOGEDEMARU", "EEVEE"]),
        "water_mons": five(3, 6, ["WOOPER_PALDEA", "CHEWTLE", "DEWPIDER", "TADBULB", "FEEBAS"]),
        "fishing_mons": fishing((3, 6, ["WISHIWASHI", "ARROKUDA"]),
                                (8, 15, ["CHEWTLE", "BASCULIN_WHITE_STRIPED", "FEEBAS"]),
                                (15, 25, ["ARROKUDA", "BASCULIN_WHITE_STRIPED", "STUNFISK_GALAR", "BARRASKEWDA", "DONDOZO"])),
        "rock_smash_mons": five(3, 6, ["ROLYCOLY", "NACLI", "GLIMMET", "MINIOR", "KLAWF"], rate=20),
    },
    "MAP_HALUNA_PALMENHAIN": {
        "land_mons": land(4, 7, [
            "CUTIEFLY", "BOUNSWEET", "PETILIL", "SMOLIV", "BRAMBLIN", "SHROODLE",
            "FOMANTIS", "MORELULL", "FLABEBE", "KOKOLU", "COMFEY", "HATENNA"]),
    },
    "MAP_HALUNA_MUSCHELBUCHT": {
        "water_mons": five(10, 15, ["FINIZEN", "WISHIWASHI", "PYUKUMUKU", "MUSCHLI", "CORSOLA_GALAR"]),
        "fishing_mons": SEA_FISH_EARLY,
    },
    "MAP_HALUNA_KORALLENRIFF": {
        "land_mons": land(6, 9, [
            "WIMPOD", "CRABRAWLER", "KLAWF", "CORSOLA_GALAR", "PINCURCHIN", "CLOBBOPUS",
            "SHELLOS", "DWEBBLE", "BINACLE", "MUSCHLI", "SANDYGAST", "DHELMISE"]),
        "rock_smash_mons": five(6, 10, ["BINACLE", "CORSOLA_GALAR", "DWEBBLE", "MINIOR", "RELICANTH"], rate=20),
        "water_mons": five(8, 12, ["FINIZEN", "CORSOLA_GALAR", "MAREANIE", "CLAMPERL", "DHELMISE"]),
        "fishing_mons": fishing((6, 10, ["ARROKUDA", "WISHIWASHI"]),
                                (10, 15, ["SKRELP", "CLAUNCHER", "BRUXISH"]),
                                (15, 25, ["TATSUGIRI", "BRUXISH", "QWILFISH_HISUI", "ALOMOMOLA", "DHELMISE"])),
    },
    "MAP_HALUNA_ROUTE_2": {
        "water_mons": five(8, 12, ["FINIZEN", "WATTREL", "WIGLETT", "MAREANIE", "BRUXISH"]),
        "fishing_mons": SEA_FISH_EARLY,
    },
    # -------------------------------------------------------------- Glutinsel
    "MAP_HALUNA_ROUTE_3": {
        "land_mons": land(12, 16, [
            "MUDBRAY", "SALANDIT", "CAPSAKID", "SIZZLIPEDE", "ROLYCOLY", "CHARCADET",
            "GROWLITHE_HISUI", "ORICORIO", "LITLEO", "FUNKINI", "TURTONATOR", "LARVESTA"]),
        "rock_smash_mons": five(12, 16, ["ROLYCOLY", "NACLI", "GLIMMET", "MINIOR", "KLAWF"], rate=20),
    },
    "MAP_HALUNA_ASCHENTAL": {
        "rock_smash_mons": five(12, 16, ["ROLYCOLY", "GLIMMET", "NACLI", "MINIOR", "CARKOL"], rate=20),
    },
    "MAP_HALUNA_THERMALSTADT": {
        "water_mons": five(15, 20, ["SLOWPOKE_GALAR", "WOOPER_PALDEA", "PYUKUMUKU", "TADBULB", "MAREANIE"]),
    },
    "MAP_HALUNA_GLUTKRATER": {
        "land_mons": land(17, 21, [
            "SALANDIT", "ROLYCOLY", "CHARCADET", "SIZZLIPEDE", "TURTONATOR", "CARKOL",
            "HEATMOR", "VAROOM", "LARVESTA", "GLIMMET", "SALAZZLE", "TURTONATOR"]),
        "rock_smash_mons": five(17, 22, ["ROLYCOLY", "GLIMMET", "CARKOL", "MINIOR", "NACLSTACK"], rate=20),
    },
    "MAP_HALUNA_ROUTE_4": {
        "water_mons": five(18, 22, ["FINIZEN", "WATTREL", "MANTYKE", "MAREANIE", "LAPRAS"]),
        "fishing_mons": fishing((10, 15, ["ARROKUDA", "WISHIWASHI"]),
                                (15, 22, ["SKRELP", "BRUXISH", "QWILFISH_HISUI"]),
                                (22, 30, ["BARRASKEWDA", "BRUXISH", "VELUZA", "DONDOZO", "DHELMISE"])),
    },
    # --------------------------------------------------------- Nebelwaldinsel
    "MAP_HALUNA_ROUTE_5": {
        "land_mons": land(22, 26, [
            "FOMANTIS", "MORELULL", "PASSIMIAN", "ORANGURU", "SHROODLE", "TOEDSCOOL",
            "BRAMBLIN", "NYMBLE", "TROPIUS", "ORICORIO_PAU", "KOMALA", "MIMIKYU"]),
        "rock_smash_mons": five(22, 26, ["DWEBBLE", "GLIMMET", "NACLI", "MINIOR", "SHUCKLE"], rate=20),
        "water_mons": five(22, 27, ["DEWPIDER", "WOOPER_PALDEA", "CHEWTLE", "ARAQUANID", "BASCULIN_WHITE_STRIPED"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "CHEWTLE"]),
                                (15, 25, ["BASCULIN_WHITE_STRIPED", "FEEBAS", "ARROKUDA"]),
                                (25, 35, ["DREDNAW", "BASCULIN_WHITE_STRIPED", "STUNFISK_GALAR", "BARRASKEWDA", "MILOTIC"])),
    },
    "MAP_HALUNA_FALLHOEHE": {
        "water_mons": five(25, 30, ["DEWPIDER", "WOOPER_PALDEA", "ARAQUANID", "CHEWTLE", "FEEBAS"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "CHEWTLE"]),
                                (20, 28, ["BASCULIN_WHITE_STRIPED", "FEEBAS", "ARROKUDA"]),
                                (28, 38, ["DREDNAW", "BASCULIN_WHITE_STRIPED", "STUNFISK_GALAR", "BARRASKEWDA", "MILOTIC"])),
    },
    "MAP_HALUNA_LIANENDORF": {
        "land_mons": land(25, 29, [
            "TRUMBEAK", "CHARJABUG", "PASSIMIAN", "SQUAWKABILLY", "ORANGURU", "TANDEMAUS",
            "RIBOMBEE", "TROPIUS", "COMFEY", "TSAREENA", "TOUCANNON", "PALMAGON"]),
    },
    "MAP_HALUNA_DSCHUNGELRUINEN": {
        "land_mons": land(27, 31, [
            "ORICORIO_SENSU", "SINISTEA", "GREAVARD", "MAROWAK_ALOLA", "ZORUA_HISUI", "YAMASK_GALAR",
            "IMPIDIMP", "GOLETT", "BRONZOR", "SABLEYE", "MIMIKYU", "DREEPY"]),
    },
    "MAP_HALUNA_ROUTE_6": {
        "water_mons": five(30, 34, ["FINIZEN", "WATTREL", "MANTYKE", "MAREANIE", "GOLISOPOD"]),
        "fishing_mons": fishing((10, 15, ["ARROKUDA", "WISHIWASHI"]),
                                (20, 30, ["SKRELP", "CLAUNCHER", "ALOMOMOLA"]),
                                (30, 40, ["BARRASKEWDA", "VELUZA", "TOXAPEX", "DRAGALGE", "DONDOZO"])),
    },
    # ------------------------------------------------------------ Sichelinsel
    "MAP_HALUNA_ROUTE_7": {
        "land_mons": land(34, 38, [
            "SANDYGAST", "DIGLETT_ALOLA", "SILICOBRA", "CAPSAKID", "ORICORIO_POM_POM", "HIPPOPOTAS",
            "BRAMBLIN", "ORTHWORM", "EXEGGUTOR_ALOLA", "LYCANROC", "PALOSSAND", "GIBLE"]),
        "rock_smash_mons": five(34, 38, ["NACLI", "KLAWF", "GLIMMET", "MINIOR", "GIBLE"], rate=20),
    },
    "MAP_HALUNA_DUENENPOSTEN": {
        "water_mons": five(34, 38, ["WOOPER_PALDEA", "BARBOACH", "ARAQUANID", "TADBULB", "DEWPIDER"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "CHEWTLE"]),
                                (20, 30, ["BARBOACH", "STUNFISK_GALAR", "FEEBAS"]),
                                (30, 40, ["WHISCASH", "STUNFISK_GALAR", "BASCULIN_WHITE_STRIPED", "DREDNAW", "MILOTIC"])),
    },
    "MAP_HALUNA_STERNHAFEN": {
        "land_mons": land(30, 35, [
            "MEOWTH_ALOLA", "GRIMER_ALOLA", "TANDEMAUS", "SQUAWKABILLY", "PAWMI", "MORPEKO",
            "TOGEDEMARU", "ORICORIO_POM_POM", "INDEEDEE", "PERSIAN_ALOLA", "MUK_ALOLA", "RAICHU_ALOLA"]),
        "water_mons": five(30, 35, ["FINIZEN", "WATTREL", "WIGLETT", "MANTINE", "VELUZA"]),
        "fishing_mons": fishing((10, 15, ["ARROKUDA", "WISHIWASHI"]),
                                (20, 30, ["TATSUGIRI", "BRUXISH", "ALOMOMOLA"]),
                                (30, 40, ["BARRASKEWDA", "BRUXISH", "CLAWITZER", "DRAGALGE", "DONDOZO"])),
    },
    "MAP_HALUNA_SALZHOEHLE": {
        "land_mons": land(38, 42, [
            "SANDSHREW_ALOLA", "VULPIX_ALOLA", "NACLI", "CETODDLE", "SNOM", "FRIGIBAX",
            "SANDSLASH_ALOLA", "CRABOMINABLE", "BERGMITE", "EISCUE", "NINETALES_ALOLA", "CARBINK"]),
        "rock_smash_mons": five(38, 43, ["NACLSTACK", "CARBINK", "GLIMMET", "MINIOR", "FRIGIBAX"], rate=20),
        "water_mons": five(38, 42, ["CETODDLE", "SPHEAL", "CLAMPERL", "EISCUE", "LAPRAS"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "ARROKUDA"]),
                                (25, 35, ["CLAMPERL", "SPHEAL", "FEEBAS"]),
                                (35, 45, ["SEALEO", "CLOYSTER", "BRUXISH", "RELICANTH", "LAPRAS"])),
    },
    "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER": {
        "land_mons": land(41, 45, [
            "SNORUNT", "GLIMMET", "VANILLITE", "CUBCHOO", "BERGMITE", "SNOM",
            "CRYOGONAL", "SNEASEL_HISUI", "AMAURA", "FROSMOTH", "GLIMMORA", "AVALUGG_HISUI"]),
        "rock_smash_mons": five(40, 46, ["NACLSTACK", "ROGGENROLA", "GLIMMET", "CARBINK", "GARGANACL"], rate=20),
    },
    "MAP_HALUNA_ROUTE_8": {
        "water_mons": five(40, 44, ["FINIZEN", "WATTREL", "TOXAPEX", "MANTINE", "LAPRAS"]),
        "fishing_mons": fishing((10, 15, ["ARROKUDA", "WISHIWASHI"]),
                                (25, 35, ["SKRELP", "BRUXISH", "TATSUGIRI"]),
                                (38, 48, ["DRAGALGE", "VELUZA", "DHELMISE", "DONDOZO", "DRATINI"])),
    },
    # ------------------------------------------------------------ Himmelsinsel
    "MAP_HALUNA_HIMMELSPFAD": {
        "land_mons": land(45, 52, [
            "HAKAMO_O", "MINIOR", "GOLEM_ALOLA", "DEINO", "GOOMY", "FRIGIBAX",
            "AXEW", "BAGON", "LARVITAR", "DREEPY", "KOMMO_O", "DURALUDON"]),
        "rock_smash_mons": five(45, 50, ["GLIMMET", "MINIOR", "CARBINK", "BELDUM", "JANGMO_O"], rate=20),
        "water_mons": five(45, 50, ["DRATINI", "ARAQUANID", "FRILLISH", "DRAGONAIR", "BRUXISH"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "DRATINI"]),
                                (30, 40, ["DRATINI", "FEEBAS", "BASCULIN_WHITE_STRIPED"]),
                                (40, 50, ["DRAGONAIR", "MILOTIC", "DRAGALGE", "GYARADOS", "DRATINI"])),
    },
    # --------------------------------------------------------- Zusatzinseln
    "MAP_HALUNA_PERLENDORF": {
        "land_mons": land(28, 34, [
            "CRABRAWLER", "SANDYGAST", "SHELLOS", "CORSOLA", "EXEGGCUTE", "ORICORIO_PAU",
            "WINGULL", "BUIZEL", "PYUKUMUKU", "TROPIUS", "EXEGGUTOR_ALOLA", "PALOSSAND"]),
        "water_mons": five(28, 34, ["CLAMPERL", "LUVDISC", "MANTYKE", "KORALLON", "GOREBYSS"]),
        "fishing_mons": fishing((10, 15, ["LUVDISC", "WISHIWASHI"]),
                                (20, 30, ["CLAMPERL", "CORSOLA", "SHELLDER"]),
                                (30, 38, ["HUNTAIL", "GOREBYSS", "CLOYSTER", "RELICANTH", "LUVDISC"])),
    },
    "MAP_HALUNA_MONDGROTTE": {
        "land_mons": land(34, 40, [
            "CLEFAIRY", "ZUBAT", "MUNNA", "MORELULL", "LUNATONE", "SOLROCK",
            "SABLEYE", "DUSKULL", "MIMIKYU", "SHIINOTIC", "CLEFABLE", "MUSHARNA"]),
        "rock_smash_mons": five(34, 40, ["ROGGENROLA", "LUNATONE", "SOLROCK", "CARBINK", "MINIOR"], rate=20),
        "water_mons": five(34, 40, ["DEWPIDER", "CHINCHOU", "FRILLISH", "ARAQUANID", "LANTURN"]),
    },
    "MAP_HALUNA_ROUTE_9": {
        "water_mons": five(30, 36, ["TENTACOOL", "FINIZEN", "PELIPPER", "MANTINE", "WAILMER"]),
        "fishing_mons": fishing((10, 15, ["ARROKUDA", "WISHIWASHI"]),
                                (20, 30, ["CHINCHOU", "SKRELP", "BRUXISH"]),
                                (30, 40, ["LANTURN", "SHARPEDO", "DHELMISE", "VELUZA", "WAILORD"])),
    },
    "MAP_HALUNA_BLUETENHAIN": {
        "land_mons": land(30, 36, [
            "FLABEBE", "CUTIEFLY", "PETILIL", "COTTONEE", "CHERUBI", "BOUNSWEET",
            "ORICORIO_SENSU", "SKIDDO", "COMFEY", "STEENEE", "LILLIGANT_HISUI", "TSAREENA"]),
        "water_mons": five(30, 36, ["SURSKIT", "LOTAD", "WOOPER_PALDEA", "LOMBRE", "MASQUERAIN"]),
        "fishing_mons": fishing((10, 15, ["MAGIKARP", "GOLDEEN"]),
                                (20, 30, ["BASCULIN_RED_STRIPED", "BARBOACH", "GOLDEEN"]),
                                (30, 38, ["SEAKING", "WHISCASH", "BASCULIN_BLUE_STRIPED", "FEEBAS", "GYARADOS"])),
    },
    "MAP_HALUNA_ROUTE_10": {
        "water_mons": five(28, 34, ["WINGULL", "FINIZEN", "LUVDISC", "MANTYKE", "LAPRAS"]),
        "fishing_mons": fishing((10, 15, ["ARROKUDA", "LUVDISC"]),
                                (20, 30, ["TATSUGIRI", "ALOMOMOLA", "CLAUNCHER"]),
                                (30, 38, ["CLAWITZER", "BRUXISH", "QWILFISH_HISUI", "RELICANTH", "DONDOZO"])),
    },
    "MAP_HALUNA_STURMFELS": {
        "land_mons": land(36, 42, [
            "WATTREL", "PAWMI", "TYNAMO", "HELIOPTILE", "EMOLGA", "ROOKIDEE",
            "NOIBAT", "BLITZLE", "KILOWATTREL", "CORVISQUIRE", "ZEBSTRIKA", "NOIVERN"]),
        "rock_smash_mons": five(36, 42, ["ROGGENROLA", "GEODUDE_ALOLA", "NOSEPASS", "KLAWF", "STONJOURNER"], rate=20),
    },
    "MAP_HALUNA_ROUTE_11": {
        "water_mons": five(26, 32, ["WATTREL", "TENTACOOL", "PELIPPER", "MANTINE", "KILOWATTREL"]),
        "fishing_mons": fishing((10, 15, ["ARROKUDA", "WISHIWASHI"]),
                                (20, 28, ["CHINCHOU", "FINNEON", "BRUXISH"]),
                                (28, 36, ["LANTURN", "LUMINEON", "EELEKTRIK", "BARRASKEWDA", "DONDOZO"])),
    },
    "MAP_HALUNA_GLASSTRAND": {
        "land_mons": land(32, 38, [
            "SIZZLIPEDE", "ROLYCOLY", "SALANDIT", "SANDILE", "LITLEO", "CHARCADET",
            "TURTONATOR", "HEATMOR", "TORKOAL", "CARKOL", "SALAZZLE", "MAGMAROK"]),
        "water_mons": five(32, 38, ["MAREANIE", "CLOBBOPUS", "WIMPOD", "TOXAPEX", "GOLISOPOD"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "ARROKUDA"]),
                                (20, 30, ["CLOBBOPUS", "SKRELP", "QWILFISH_HISUI"]),
                                (30, 38, ["GRAPPLOCT", "DRAGALGE", "OVERQWIL", "BRUXISH", "DHELMISE"])),
    },
    "MAP_HALUNA_ROUTE_12": {
        "water_mons": five(26, 32, ["FINIZEN", "WINGULL", "MAREANIE", "MANTYKE", "MANTINE"]),
        "fishing_mons": fishing((10, 15, ["ARROKUDA", "WISHIWASHI"]),
                                (18, 26, ["SKRELP", "CLAUNCHER", "BRUXISH"]),
                                (26, 34, ["DRAGALGE", "CLAWITZER", "BARRASKEWDA", "DHELMISE", "VELUZA"])),
    },
    # --------------------------------------------------------- Post-Game
    "MAP_HALUNA_UNTERWASSER_KORALLENRIFF": {
        "land_mons": land(42, 48, [
            "CORSOLA", "CHINCHOU", "CLAMPERL", "MUSCHLI", "HORSEA", "MAREANIE",
            "KORALLON", "PYUKUMUKU", "LANTURN", "SEADRA", "RELICANTH", "DHELMISE"])},
    "MAP_HALUNA_UNTERWASSER_ROUTE_8": {
        "land_mons": land(48, 52, [
            "CLAMPERL", "HORSEA", "CHINCHOU", "SKRELP", "FRILLISH", "LUVDISC",
            "SEADRA", "LANTURN", "HUNTAIL", "GOREBYSS", "RELICANTH", "DRAGALGE"])},
    "MAP_HALUNA_UNTERWASSER_ROUTE_9": {
        "land_mons": land(50, 54, [
            "STARYU", "CLAMPERL", "MUSCHLI", "CLAUNCHER", "TENTACRUEL", "KORALLON",
            "FEEBAS", "OCTILLERY", "CLAWITZER", "STARMIE", "RELICANTH", "MILOTIC"])},
    "MAP_HALUNA_UNTERWASSER_ROUTE_12": {
        "land_mons": land(54, 58, [
            "BRUXISH", "SHELLDER", "LANTURN", "TENTACRUEL", "VELUZA", "DHELMISE",
            "OVERQWIL", "CLOYSTER", "HUNTAIL", "GOREBYSS", "RELICANTH", "KINGDRA"])},
    "MAP_HALUNA_QUELLGROTTE": {
        "land_mons": land(54, 58, [
            "GOLBAT", "WOOPER", "QUAGSIRE", "BOLDORE", "SHELLOS", "SWOOBAT",
            "GASTRODON", "CARBINK", "GIGALITH", "CROBAT", "AXEW", "FRAXURE"]),
        "water_mons": five(54, 58, ["MARILL", "POLIWHIRL", "AZUMARILL", "SEAKING", "LAPRAS"]),
        "fishing_mons": fishing((20, 30, ["GOLDEEN", "FEEBAS"]),
                                (40, 48, ["BASCULIN_WHITE_STRIPED", "FEEBAS", "DRATINI"]),
                                (54, 60, ["BASCULEGION", "DRAGONAIR", "MILOTIC", "GYARADOS", "DRATINI"]))},
    "MAP_HALUNA_TIEFENTEMPEL": {
        "land_mons": land(72, 78, [
            "GOLURK", "SABLEYE", "GOLBAT", "RUNERIGUS", "FRILLISH", "CROBAT",
            "JELLICENT", "MISMAGIUS", "CARRACOSTA", "OMASTAR", "SPIRITOMB", "KABUTOPS"]),
        "water_mons": five(72, 78, ["TENTACRUEL", "LANTURN", "JELLICENT", "DRAGALGE", "KINGDRA"]),
        "fishing_mons": fishing((20, 30, ["HORSEA", "FEEBAS"]),
                                (50, 60, ["SEADRA", "DHELMISE", "FEEBAS"]),
                                (72, 80, ["DRAGALGE", "MILOTIC", "DHELMISE", "KINGDRA", "GYARADOS"]))},
    "MAP_HALUNA_WOLKENINSELN": {
        "land_mons": land(70, 78, [
            "ALTARIA", "SKARMORY", "MINIOR", "TOGETIC", "BRAVIARY", "HAHNOA",
            "DRAMPA", "NOIVERN", "CORVIKNIGHT", "DRAGONAIR", "DONNERFALK", "DRAGONITE"])},
    "MAP_HALUNA_STERNENATOLL": {
        "water_mons": five(60, 66, ["MANTINE", "WAILORD", "LAPRAS", "DONDOZO", "VELUZA"]),
        "fishing_mons": fishing((20, 30, ["LUVDISC", "WISHIWASHI"]),
                                (40, 50, ["BRUXISH", "DHELMISE", "FEEBAS"]),
                                (60, 68, ["DRAGONAIR", "MILOTIC", "GYARADOS", "KINGDRA", "DRATINI"])),
    },
    "MAP_HALUNA_URZEITWALD": {
        "land_mons": land(60, 68, [
            "ZWEILOUS", "SHELGON", "PUPITAR", "GABITE", "SLIGGOO", "HAKAMO_O",
            "METANG", "DRAKLOAK", "ARCTIBAX", "FRAXURE", "DRAGONITE", "TYRANITAR"]),
        "rock_smash_mons": five(60, 66, ["CARBINK", "GLIMMET", "NACLSTACK", "MINIOR", "BELDUM"], rate=20),
    },
    "MAP_HALUNA_WAECHTERSCHREIN": {
        "land_mons": land(62, 70, [
            "ORICORIO", "ORICORIO_PAU", "ORICORIO_POM_POM", "ORICORIO_SENSU", "COMFEY", "MIMIKYU",
            "ORANGURU", "PASSIMIAN", "TURTONATOR", "DRAMPA", "KOMMO_O", "SALAZZLE"]),
        "rock_smash_mons": five(62, 68, ["MINIOR", "CARBINK", "GLIMMORA", "NACLSTACK", "LYCANROC"], rate=20),
        "water_mons": five(62, 68, ["WISHIWASHI", "PYUKUMUKU", "BRUXISH", "DHELMISE", "LAPRAS"]),
    },
}

# ---------------------------------------------------------------------------------------------
# The wild Haluna Pokémon (tools/haluna_mons/species2.py), by day and by night.
# "kind slot:SPECIES ..." replaces slots of the day table; the night table starts from the day
# table and replaces its own slots. land slots 0-11 (20 20 10 10 10 10 5 5 4 4 1 1),
# water/rock 0-4 (60 30 5 4 1), fish 0-9 (old 0-1, good 2-4, super 5-9).
# Fishing at night also gets Aali / Flunki on the old and good rod by default (see night_fishing).
# ---------------------------------------------------------------------------------------------
DAY = {
    "MAP_HALUNA_ROUTE_1": "land 2:LEILI 3:MUNGINO 4:KUEKI 9:KOKOLU | water 1:SURFLI | rock 2:SANDOLI",
    "MAP_HALUNA_PALMENHAIN": "land 0:LEILI 4:BANANI 5:KUEKI",
    "MAP_HALUNA_MUSCHELBUCHT": "water 1:SURFLI | fish 4:SCHRIMPO",
    "MAP_HALUNA_KORALLENRIFF": "land 1:SANDOLI 4:SCHRIMPO | rock 1:SANDOLI 2:SCHRIMPO | water 1:MUSCHLI",
    "MAP_HALUNA_ROUTE_2": "water 1:SURFLI 3:MUSCHLI",
    "MAP_HALUNA_ROUTE_3": "land 3:FACKLI 5:GEWITTI 9:LAVADI",
    "MAP_HALUNA_ASCHENTAL": "rock 2:SALZI 3:FUNKINI 4:LAVADI",
    "MAP_HALUNA_THERMALSTADT": "water 2:MUSCHLI 3:HONUMI",
    "MAP_HALUNA_GLUTKRATER": "land 4:LAVADI 6:FUNKINI 9:FACKLI 11:MAGMAROK",
    "MAP_HALUNA_ROUTE_4": "water 0:SURFLI 3:MUSCHLI | fish 4:SCHRIMPO",
    "MAP_HALUNA_ROUTE_5": "land 7:CARNIVINE 2:BANANI 3:LEILI 5:HORNI 8:KOKOLU 10:HULALA | rock 1:HORNI",
    "MAP_HALUNA_FALLHOEHE": "water 2:MUSCHLI 4:KORALLON",
    "MAP_HALUNA_LIANENDORF": "land 8:CHATOT 1:BANANI 3:KUEKI 5:HORNI 9:HAHNOA",
    "MAP_HALUNA_DSCHUNGELRUINEN": "land 1:TIKIWI 4:STAUBI 10:TOTEMOA",
    "MAP_HALUNA_ROUTE_6": "water 0:SURFLI 3:BRANDOR | fish 7:PANZRIMP",
    "MAP_HALUNA_ROUTE_7": "land 3:MARACTUS 1:SANDOLI 4:WURMI 9:DUENKRAB | rock 1:SANDOLI",
    "MAP_HALUNA_DUENENPOSTEN": "water 1:MUSCHLI 3:HONUMI",
    "MAP_HALUNA_STERNHAFEN": "land 0:MUNGINO 2:KUEKI 9:MUNGARD | water 1:SURFLI 4:BRANDOR",
    "MAP_HALUNA_SALZHOEHLE": "land 1:SALZI 3:QUALLMI 4:SIRUPI 10:KRISTOLL | rock 1:SALZI | water 2:QUALLMI",
    "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER": "land 3:KRISTOLL 9:EISQUALLE 10:SIRUPFEE | rock 1:SALZI 3:KRISTOLL",
    "MAP_HALUNA_ROUTE_8": "water 1:BRANDOR 2:HONUMI | fish 7:PANZRIMP",
    "MAP_HALUNA_HIMMELSPFAD": "land 1:GEWITTI 4:DONNERFALK 10:VULKADRAK | rock 1:SALZI",
    "MAP_HALUNA_PERLENDORF": "land 1:SANDOLI 3:HONUMI 5:SIRUPI 10:HULALA | water 2:HONUMI",
    "MAP_HALUNA_MONDGROTTE": "land 1:SPUKPILZ 2:TIKIWI 3:QUALLMI | water 2:QUALLMI",
    "MAP_HALUNA_ROUTE_9": "water 1:SURFLI 2:HONUMI 4:BRANDOR",
    "MAP_HALUNA_BLUETENHAIN": "land 6:KOMALA 0:LEILI 4:SIRUPI 5:BANANI 9:HULALA | water 1:SURFLI",
    "MAP_HALUNA_ROUTE_10": "water 0:SURFLI 2:HONUMI | fish 4:SCHRIMPO",
    "MAP_HALUNA_STURMFELS": "land 0:GEWITTI 5:HAHNOA 9:DONNERFALK | rock 1:SALZI",
    "MAP_HALUNA_ROUTE_11": "water 0:SURFLI 2:FLUNKI",
    "MAP_HALUNA_GLASSTRAND": "land 3:SANDOLI 5:LAVADI 10:DUENKRAB | water 1:MUSCHLI",
    "MAP_HALUNA_ROUTE_12": "water 0:SURFLI 3:SCHRIMPO 4:BRANDOR",
    "MAP_HALUNA_STERNENATOLL": "water 0:BRANDOR 2:KORALLON 3:HONUSTAR",
    "MAP_HALUNA_URZEITWALD": "land 3:BANAFFE 4:HORNKAEFER 5:PALMAGON 10:VULKADRAK",
    "MAP_HALUNA_WAECHTERSCHREIN": "land 0:HULALA 4:HAHNOA 5:TOTEMOA | water 1:KORALLON",
}
NIGHT = {
    "MAP_HALUNA_ROUTE_1": "land 2:FRUCHTI 3:FACKLI 4:TAUSI 9:AALI | water 1:SKRAITI",
    "MAP_HALUNA_PALMENHAIN": "land 0:FRUCHTI 1:TAUSI 3:TIKIWI 4:BANANI 5:SPUKPILZ",
    "MAP_HALUNA_MUSCHELBUCHT": "water 0:FLUNKI 1:MUSCHLI 2:SKRAITI 3:AALI",
    "MAP_HALUNA_KORALLENRIFF": "land 3:SKRAITI 5:AALI | water 1:FLUNKI 2:SKRAITI",
    "MAP_HALUNA_ROUTE_2": "water 1:FLUNKI 3:AALI",
    "MAP_HALUNA_ROUTE_3": "land 1:FACKLI 2:TAUSI 4:GEWITTI 8:LAVADI",
    "MAP_HALUNA_ASCHENTAL": "rock 2:STAUBI",
    "MAP_HALUNA_THERMALSTADT": "water 2:AALI 3:SKRAITI",
    "MAP_HALUNA_GLUTKRATER": "land 2:LAVADI 5:STAUBI 9:FACKLI 10:LAVADI",
    "MAP_HALUNA_ROUTE_4": "water 0:FLUNKI 2:SKRAITI 3:AALI",
    "MAP_HALUNA_ROUTE_5": "land 2:TIKIWI 3:TAUSI 4:FRUCHTI 5:SPUKPILZ 10:TAUSENDRA | water 1:AALI | rock 1:STAUBI",
    "MAP_HALUNA_FALLHOEHE": "water 1:AALI 2:FLUNKI",
    "MAP_HALUNA_LIANENDORF": "land 1:FRUCHTI 3:TIKIWI 5:FACKLI 9:TAUSI",
    "MAP_HALUNA_DSCHUNGELRUINEN": "land 0:TIKIWI 2:SPUKPILZ 4:FRUCHTI 9:TOTEMOA 10:MODERPILZ",
    "MAP_HALUNA_ROUTE_6": "water 0:FLUNKI 3:ROCHVOLT 4:SKRAITOR | fish 7:NACHTAAL",
    "MAP_HALUNA_ROUTE_7": "land 1:STAUBI 3:WURMI 9:STAUBSPUK 11:DUENDRACHE | rock 1:STAUBI",
    "MAP_HALUNA_DUENENPOSTEN": "water 2:AALI 3:SKRAITI",
    "MAP_HALUNA_STERNHAFEN": "land 1:FACKLI 2:FRUCHTI 3:TAUSI 10:FACKELHUND | water 1:FLUNKI 4:ROCHVOLT",
    "MAP_HALUNA_SALZHOEHLE": "land 0:SALZI 2:QUALLMI 5:SIRUPI 10:EISQUALLE | water 2:QUALLMI",
    "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER": "land 4:KRISTOLL 9:SIRUPFEE 10:EISQUALLE",
    "MAP_HALUNA_ROUTE_8": "water 1:ROCHVOLT 2:NAUTI 3:SKRAITOR 4:NAUTILOR",
    "MAP_HALUNA_HIMMELSPFAD": "land 2:DONNERFALK 9:DRAKFRU 11:DUENDRACHE",
    "MAP_HALUNA_PERLENDORF": "land 2:SKRAITI 3:FRUCHTI 4:FACKLI 10:HULALA | water 1:FLUNKI 2:NAUTI",
    "MAP_HALUNA_MONDGROTTE": "land 0:SPUKPILZ 1:TIKIWI 9:MODERPILZ 10:TOTEMOA | water 2:NAUTI",
    "MAP_HALUNA_ROUTE_9": "water 1:FLUNKI 2:NAUTI 4:ROCHVOLT",
    "MAP_HALUNA_BLUETENHAIN": "land 2:HULALA 3:TAUSI 4:SPUKPILZ 5:FRUCHTI | water 1:AALI",
    "MAP_HALUNA_ROUTE_10": "water 0:FLUNKI 2:NAUTI 3:SKRAITI",
    "MAP_HALUNA_STURMFELS": "land 1:GEWITTI 3:FRUCHTI 4:DONNERFALK",
    "MAP_HALUNA_ROUTE_11": "water 1:AALI 3:ROCHVOLT 4:NACHTAAL",
    "MAP_HALUNA_GLASSTRAND": "land 3:STAUBI 4:LAVADI 9:FACKELHUND | water 3:SKRAITOR",
    "MAP_HALUNA_ROUTE_12": "water 0:FLUNKI 2:SKRAITI 4:PANZRIMP",
    "MAP_HALUNA_STERNENATOLL": "water 0:ROCHVOLT 2:NAUTILOR 3:SKRAITOR 4:NACHTAAL",
    "MAP_HALUNA_URZEITWALD": "land 2:DRAKFRU 3:TAUSENDRA 4:MODERPILZ 9:TOTEMOA",
    "MAP_HALUNA_WAECHTERSCHREIN": "land 0:TOTEMOA 4:MODERPILZ 5:STAUBSPUK 9:EISQUALLE",
}
KIND = {"land": "land_mons", "water": "water_mons", "rock": "rock_smash_mons", "fish": "fishing_mons"}


def apply_changes(table, spec):
    import copy
    t = copy.deepcopy(table)
    for part in spec.split("|"):
        words = part.split()
        if not words:
            continue
        kind = KIND[words[0]]
        if kind not in t:
            raise SystemExit(f"{spec}: table has no {kind}")
        mons = [list(m) for m in t[kind]["mons"]]
        for w in words[1:]:
            slot, sp = w.split(":")
            mons[int(slot)][2] = sp
        t[kind]["mons"] = [tuple(m) for m in mons]
    return t


def night_fishing(t):
    if "fishing_mons" not in t:
        return t
    mons = [list(m) for m in t["fishing_mons"]["mons"]]
    mons[1][2] = "AALI"
    mons[2][2] = "FLUNKI"
    t["fishing_mons"]["mons"] = [tuple(m) for m in mons]
    return t


def build_tables():
    sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_mons"))
    from species2 import SPECIES
    HALUNA.update(s["name"].upper() for s in SPECIES)
    ALOLA.update(HALUNA)
    day, night = {}, {}
    for m, t in TABLES.items():
        d = apply_changes(t, DAY.get(m, ""))
        day[m] = d
        n = night_fishing(apply_changes(d, NIGHT.get(m, "")))
        if n != d:
            night[m] = n
    return day, night


FISH_RATES = [70, 30, 60, 20, 20, 40, 40, 15, 4, 1]
RATES = {"land_mons": LAND_RATES, "water_mons": FIVE_RATES,
         "rock_smash_mons": FIVE_RATES, "fishing_mons": FISH_RATES}


def known_species():
    with open(SPECIES_H, encoding="utf-8") as f:
        return set(re.findall(r"\bSPECIES_([A-Z0-9_]+)\b", f.read()))


def validate(day, night):
    names = known_species()
    bad = sorted({s for tabs in (day, night) for t in tabs.values() for f in t.values() for *_, s in f["mons"]} - names)
    if bad:
        raise SystemExit("unknown species: " + ", ".join(bad))


def alola_share(field, kind):
    rates = RATES[kind]
    if kind == "fishing_mons":   # weight each rod equally
        groups = [(0, 2), (2, 5), (5, 10)]
        share = 0
        for a, b in groups:
            tot = sum(rates[a:b])
            share += sum(r for r, (*_, s) in zip(rates[a:b], field["mons"][a:b]) if s in ALOLA) / tot
        return 100 * share / 3
    return sum(r for r, (*_, s) in zip(rates, field["mons"]) if s in ALOLA) * 100 / sum(rates)


def overview(day, night):
    for m, t in day.items():
        hal_d = sorted({s for f in t.values() for *_, s in f["mons"] if s in HALUNA})
        hal_n = sorted({s for f in night.get(m, t).values() for *_, s in f["mons"] if s in HALUNA})
        print(f"{m:38s} day: {', '.join(hal_d)}\n{'':38s} night: {', '.join(hal_n)}")


def to_json(m, t, suffix=""):
    entry = {"map": m, "base_label": "g" + "".join(w.capitalize() for w in m[4:].split("_")) + suffix}
    for kind, f in t.items():
        entry[kind] = {
            "encounter_rate": f["encounter_rate"],
            "mons": [{"min_level": a, "max_level": b, "species": "SPECIES_" + s} for a, b, s in f["mons"]],
        }
    return entry


def existing_maps():
    ids = set()
    for p in glob.glob(os.path.join(ROOT, "data", "maps", "*", "map.json")):
        with open(p, encoding="utf-8") as f:
            ids.add(json.load(f).get("id"))
    return ids


def merge(day, night):
    maps = existing_maps()
    with open(WILD_JSON, encoding="utf-8") as f:
        data = json.load(f)
    group = next(g for g in data["wild_encounter_groups"] if g["label"] == "gWildMonHeaders")
    enc = group["encounters"]
    done = []
    for m in day:
        if m not in maps:
            continue
        enc[:] = [e for e in enc if e.get("map") != m]
        enc.append(to_json(m, day[m]))
        if m in night:
            enc.append(to_json(m, night[m], "_Night"))
        done.append(m)
    with open(WILD_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    missing = [m for m in TABLES if m not in maps]
    print(f"merged {len(done)} tables" + (f"; maps not built yet: {', '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    day, night = build_tables()
    validate(day, night)
    if "--merge" in sys.argv:
        merge(day, night)
    else:
        overview(day, night)
