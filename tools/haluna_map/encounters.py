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
}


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


SEA_FISH_EARLY = fishing((5, 10, ["MAGIKARP", "WISHIWASHI"]),
                         (10, 20, ["WISHIWASHI", "LUVDISC", "CORSOLA"]),
                         (20, 30, ["WISHIWASHI", "BRUXISH", "MAREANIE", "WAILMER", "LAPRAS"]))

TABLES = {
    # ------------------------------------------------------------ Korallinsel
    "MAP_HALUNA_ROUTE_1": {
        "land_mons": land(2, 5, [
            "PIKIPEK", "YUNGOOS", "RATTATA_ALOLA", "GRUBBIN", "BOUNSWEET", "CUTIEFLY",
            "ROCKRUFF", "PICHU", "WINGULL", "HAPPINY", "TOGEDEMARU", "EEVEE"]),
        "water_mons": five(3, 6, ["WISHIWASHI", "SURSKIT", "POLIWAG", "DEWPIDER", "PSYDUCK"]),
        "fishing_mons": fishing((3, 6, ["WISHIWASHI", "MAGIKARP"]),
                                (8, 15, ["WISHIWASHI", "POLIWAG", "GOLDEEN"]),
                                (15, 25, ["WISHIWASHI", "POLIWHIRL", "GOLDEEN", "BASCULIN", "GYARADOS"])),
        "rock_smash_mons": five(3, 6, ["GEODUDE_ALOLA", "ROCKRUFF", "ROGGENROLA", "MINIOR", "SHUCKLE"], rate=20),
    },
    "MAP_HALUNA_PALMENHAIN": {
        "land_mons": land(4, 7, [
            "CUTIEFLY", "BOUNSWEET", "PIKIPEK", "YUNGOOS", "FOMANTIS", "PETILIL",
            "COMBEE", "MORELULL", "FLABEBE", "HOPPIP", "COMFEY", "RIBOMBEE"]),
    },
    "MAP_HALUNA_MUSCHELBUCHT": {
        "water_mons": five(10, 15, ["WISHIWASHI", "WINGULL", "PYUKUMUKU", "TENTACOOL", "CORSOLA"]),
        "fishing_mons": SEA_FISH_EARLY,
    },
    "MAP_HALUNA_KORALLENRIFF": {
        "land_mons": land(6, 9, [
            "WIMPOD", "CRABRAWLER", "CORSOLA", "MAREANIE", "PYUKUMUKU", "DEWPIDER",
            "SHELLDER", "STARYU", "KRABBY", "CLAUNCHER", "SANDYGAST", "DHELMISE"]),
        "rock_smash_mons": five(6, 10, ["GEODUDE_ALOLA", "CORSOLA", "DWEBBLE", "MINIOR", "SHUCKLE"], rate=20),
        "water_mons": five(8, 12, ["WISHIWASHI", "CORSOLA", "MAREANIE", "LUVDISC", "DHELMISE"]),
        "fishing_mons": fishing((6, 10, ["MAGIKARP", "WISHIWASHI"]),
                                (10, 15, ["WISHIWASHI", "CORSOLA", "BRUXISH"]),
                                (15, 25, ["WISHIWASHI", "BRUXISH", "MAREANIE", "CORSOLA", "DHELMISE"])),
    },
    "MAP_HALUNA_ROUTE_2": {
        "water_mons": five(8, 12, ["WISHIWASHI", "WINGULL", "PYUKUMUKU", "MAREANIE", "BRUXISH"]),
        "fishing_mons": SEA_FISH_EARLY,
    },
    # -------------------------------------------------------------- Glutinsel
    "MAP_HALUNA_ROUTE_3": {
        "land_mons": land(12, 16, [
            "MUDBRAY", "SALANDIT", "CRABRAWLER", "GEODUDE_ALOLA", "STUFFUL", "ORICORIO",
            "SLUGMA", "NUMEL", "FLETCHLING", "TOGEDEMARU", "GROWLITHE", "TURTONATOR"]),
        "rock_smash_mons": five(12, 16, ["GEODUDE_ALOLA", "ROGGENROLA", "GRAVELER_ALOLA", "MINIOR", "NOSEPASS"], rate=20),
    },
    "MAP_HALUNA_ASCHENTAL": {
        "rock_smash_mons": five(12, 16, ["GEODUDE_ALOLA", "ROGGENROLA", "SLUGMA", "MINIOR", "NUMEL"], rate=20),
    },
    "MAP_HALUNA_THERMALSTADT": {
        "water_mons": five(15, 20, ["WISHIWASHI", "PSYDUCK", "PYUKUMUKU", "SLOWPOKE", "MAREANIE"]),
    },
    "MAP_HALUNA_GLUTKRATER": {
        "land_mons": land(17, 21, [
            "SALANDIT", "GEODUDE_ALOLA", "SALANDIT", "GEODUDE_ALOLA", "SLUGMA", "TURTONATOR",
            "GRAVELER_ALOLA", "NUMEL", "TORKOAL", "MUDBRAY", "SALAZZLE", "LARVESTA"]),
        "rock_smash_mons": five(17, 22, ["GEODUDE_ALOLA", "ROGGENROLA", "GRAVELER_ALOLA", "MINIOR", "NOSEPASS"], rate=20),
    },
    "MAP_HALUNA_ROUTE_4": {
        "water_mons": five(18, 22, ["WISHIWASHI", "PELIPPER", "MAREANIE", "TENTACRUEL", "LAPRAS"]),
        "fishing_mons": fishing((10, 15, ["MAGIKARP", "WISHIWASHI"]),
                                (15, 22, ["WISHIWASHI", "BRUXISH", "CORSOLA"]),
                                (22, 30, ["WISHIWASHI", "BRUXISH", "MAREANIE", "GYARADOS", "DHELMISE"])),
    },
    # --------------------------------------------------------- Nebelwaldinsel
    "MAP_HALUNA_ROUTE_5": {
        "land_mons": land(22, 26, [
            "FOMANTIS", "MORELULL", "PASSIMIAN", "ORANGURU", "TRUMBEAK", "DEWPIDER",
            "STEENEE", "HERACROSS", "TROPIUS", "ORICORIO_PAU", "KOMALA", "MIMIKYU"]),
        "rock_smash_mons": five(22, 26, ["GEODUDE_ALOLA", "DWEBBLE", "ROGGENROLA", "MINIOR", "SHUCKLE"], rate=20),
        "water_mons": five(22, 27, ["DEWPIDER", "POLIWAG", "PSYDUCK", "ARAQUANID", "GOLDUCK"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "MAGIKARP"]),
                                (15, 25, ["WISHIWASHI", "GOLDEEN", "POLIWAG"]),
                                (25, 35, ["WISHIWASHI", "POLIWHIRL", "BASCULIN", "SEAKING", "GYARADOS"])),
    },
    "MAP_HALUNA_FALLHOEHE": {
        "water_mons": five(25, 30, ["WISHIWASHI", "DEWPIDER", "ARAQUANID", "POLIWHIRL", "GOLDUCK"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "MAGIKARP"]),
                                (20, 28, ["WISHIWASHI", "GOLDEEN", "POLIWAG"]),
                                (28, 38, ["WISHIWASHI", "POLIWHIRL", "BASCULIN", "SEAKING", "GYARADOS"])),
    },
    "MAP_HALUNA_LIANENDORF": {
        "land_mons": land(25, 29, [
            "TRUMBEAK", "CHARJABUG", "PASSIMIAN", "STEENEE", "ORANGURU", "AIPOM",
            "RIBOMBEE", "TROPIUS", "COMFEY", "TSAREENA", "TOUCANNON", "VIKAVOLT"]),
    },
    "MAP_HALUNA_DSCHUNGELRUINEN": {
        "land_mons": land(27, 31, [
            "SHIINOTIC", "ORICORIO_SENSU", "GOLETT", "MAROWAK_ALOLA", "LURANTIS", "BALTOY",
            "KOMALA", "MIMIKYU", "BRONZOR", "SABLEYE", "MIMIKYU", "ORANGURU"]),
    },
    "MAP_HALUNA_ROUTE_6": {
        "water_mons": five(30, 34, ["WISHIWASHI", "PELIPPER", "MAREANIE", "MANTINE", "GOLISOPOD"]),
        "fishing_mons": fishing((10, 15, ["MAGIKARP", "WISHIWASHI"]),
                                (20, 30, ["WISHIWASHI", "BRUXISH", "LUVDISC"]),
                                (30, 40, ["WISHIWASHI", "BRUXISH", "TOXAPEX", "SHARPEDO", "DHELMISE"])),
    },
    # ------------------------------------------------------------ Sichelinsel
    "MAP_HALUNA_ROUTE_7": {
        "land_mons": land(34, 38, [
            "SANDYGAST", "DIGLETT_ALOLA", "MUDSDALE", "GUMSHOOS", "ORICORIO_POM_POM", "TRAPINCH",
            "CACNEA", "EXEGGUTOR_ALOLA", "LYCANROC", "DUGTRIO_ALOLA", "PALOSSAND", "SILICOBRA"]),
        "rock_smash_mons": five(34, 38, ["GRAVELER_ALOLA", "ROCKRUFF", "BOLDORE", "MINIOR", "SILICOBRA"], rate=20),
    },
    "MAP_HALUNA_DUENENPOSTEN": {
        "water_mons": five(34, 38, ["WISHIWASHI", "BARBOACH", "ARAQUANID", "WHISCASH", "DEWPIDER"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "MAGIKARP"]),
                                (20, 30, ["WISHIWASHI", "BARBOACH", "GOLDEEN"]),
                                (30, 40, ["WISHIWASHI", "WHISCASH", "SEAKING", "BASCULIN", "GYARADOS"])),
    },
    "MAP_HALUNA_STERNHAFEN": {
        "land_mons": land(30, 35, [
            "MEOWTH_ALOLA", "GRIMER_ALOLA", "RATICATE_ALOLA", "GUMSHOOS", "TRUBBISH", "PIKACHU",
            "TOGEDEMARU", "ORICORIO_POM_POM", "GLAMEOW", "PERSIAN_ALOLA", "MUK_ALOLA", "RAICHU_ALOLA"]),
        "water_mons": five(30, 35, ["WISHIWASHI", "PELIPPER", "WINGULL", "TENTACRUEL", "MANTINE"]),
        "fishing_mons": fishing((10, 15, ["MAGIKARP", "WISHIWASHI"]),
                                (20, 30, ["WISHIWASHI", "LUVDISC", "BRUXISH"]),
                                (30, 40, ["WISHIWASHI", "BRUXISH", "WAILMER", "MAREANIE", "DHELMISE"])),
    },
    "MAP_HALUNA_SALZHOEHLE": {
        "land_mons": land(38, 42, [
            "SANDSHREW_ALOLA", "VULPIX_ALOLA", "PALOSSAND", "DIGLETT_ALOLA", "CARBINK", "SNORUNT",
            "SANDSLASH_ALOLA", "CRABOMINABLE", "BERGMITE", "MINIOR", "NINETALES_ALOLA", "NACLI"]),
        "rock_smash_mons": five(38, 43, ["GRAVELER_ALOLA", "CARBINK", "MINIOR", "BOLDORE", "SANDSHREW_ALOLA"], rate=20),
        "water_mons": five(38, 42, ["WISHIWASHI", "SEEL", "SPHEAL", "CLOYSTER", "LAPRAS"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "MAGIKARP"]),
                                (25, 35, ["WISHIWASHI", "SHELLDER", "SPHEAL"]),
                                (35, 45, ["WISHIWASHI", "CLOYSTER", "SEALEO", "BRUXISH", "LAPRAS"])),
    },
    "MAP_HALUNA_ROUTE_8": {
        "water_mons": five(40, 44, ["WISHIWASHI", "PELIPPER", "TOXAPEX", "MANTINE", "LAPRAS"]),
        "fishing_mons": fishing((10, 15, ["MAGIKARP", "WISHIWASHI"]),
                                (25, 35, ["WISHIWASHI", "BRUXISH", "LUVDISC"]),
                                (38, 48, ["WISHIWASHI", "BRUXISH", "DHELMISE", "GYARADOS", "DRATINI"])),
    },
    # ------------------------------------------------------------ Himmelsinsel
    "MAP_HALUNA_HIMMELSPFAD": {
        "land_mons": land(45, 52, [
            "HAKAMO_O", "MINIOR", "GOLEM_ALOLA", "LYCANROC_MIDNIGHT", "DRAMPA", "SKARMORY",
            "BEWEAR", "GABITE", "MAROWAK_ALOLA", "ZWEILOUS", "KOMMO_O", "LYCANROC_DUSK"]),
        "rock_smash_mons": five(45, 50, ["GRAVELER_ALOLA", "MINIOR", "CARBINK", "BOLDORE", "JANGMO_O"], rate=20),
        "water_mons": five(45, 50, ["WISHIWASHI", "ARAQUANID", "GOLDUCK", "DRAGONAIR", "BRUXISH"]),
        "fishing_mons": fishing((10, 15, ["WISHIWASHI", "MAGIKARP"]),
                                (30, 40, ["WISHIWASHI", "DRATINI", "BASCULIN"]),
                                (40, 50, ["WISHIWASHI", "DRAGONAIR", "GYARADOS", "BRUXISH", "DRATINI"])),
    },
}

FISH_RATES = [70, 30, 60, 20, 20, 40, 40, 15, 4, 1]
RATES = {"land_mons": LAND_RATES, "water_mons": FIVE_RATES,
         "rock_smash_mons": FIVE_RATES, "fishing_mons": FISH_RATES}


def known_species():
    with open(SPECIES_H, encoding="utf-8") as f:
        return set(re.findall(r"\bSPECIES_([A-Z0-9_]+)\b", f.read()))


def validate():
    names = known_species()
    bad = sorted({s for t in TABLES.values() for f in t.values() for *_, s in f["mons"]} - names)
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


def overview():
    for m, t in TABLES.items():
        parts = []
        for kind, f in t.items():
            parts.append(f"{kind.split('_')[0]} {alola_share(f, kind):.0f}% Alola")
        print(f"{m:32s} " + ", ".join(parts))


def to_json(m, t):
    entry = {"map": m, "base_label": "g" + "".join(w.capitalize() for w in m[4:].split("_"))}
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


def merge():
    maps = existing_maps()
    with open(WILD_JSON, encoding="utf-8") as f:
        data = json.load(f)
    group = next(g for g in data["wild_encounter_groups"] if g["label"] == "gWildMonHeaders")
    enc = group["encounters"]
    done = []
    for m, t in TABLES.items():
        if m not in maps:
            continue
        new = to_json(m, t)
        for i, e in enumerate(enc):
            if e.get("map") == m:
                enc[i] = new
                break
        else:
            enc.append(new)
        done.append(m)
    with open(WILD_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    missing = [m for m in TABLES if m not in maps]
    print(f"merged {len(done)} tables" + (f"; maps not built yet: {', '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    validate()
    if "--merge" in sys.argv:
        merge()
    else:
        overview()
