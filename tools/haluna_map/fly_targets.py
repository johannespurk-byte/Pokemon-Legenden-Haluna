#!/usr/bin/env python3
"""
Makes every Haluna town with a Pokemon Center a Fly destination.

For each town in TOWNS it
  - defines FLAG_VISITED_HALUNA_<TOWN> in include/constants/flags.h (on a free flag),
  - sets that flag when the town is entered (MAP_SCRIPT_ON_TRANSITION in its scripts.inc
    and in the matching script string of build_maps.py),
  - adds the town to GetMapsecType, sMapHealLocations and sFlyLocations in src/region_map.c.

Run from the repository root:  python3 tools/haluna_map/fly_targets.py
Re-running is safe.
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# (folder name in data/maps, constant suffix, free flag id)
TOWNS = [
    ("Muschelbucht", "MUSCHELBUCHT", 0x21),
    ("Palmenhain", "PALMENHAIN", 0x22),
    ("Aschental", "ASCHENTAL", 0x23),
    ("Thermalstadt", "THERMALSTADT", 0x24),
    ("Fallhoehe", "FALLHOEHE", 0x25),
    ("Lianendorf", "LIANENDORF", 0x26),
    ("Duenenposten", "DUENENPOSTEN", 0x27),
    ("Sternhafen", "STERNHAFEN", 0x28),
    ("Gipfelliga", "GIPFELLIGA", 0x29),
    ("Perlendorf", "PERLENDORF", 0x2A),
    ("Bluetenhain", "BLUETENHAIN", 0x2B),
    ("Sternenatoll", "STERNENATOLL", 0x2C),
]


def rw(path, fn):
    p = os.path.join(ROOT, path)
    with open(p, encoding="utf-8") as f:
        old = f.read()
    new = fn(old)
    if new != old:
        with open(p, "w", encoding="utf-8") as f:
            f.write(new)


def flags(text):
    for _, suf, fid in TOWNS:
        unused = f"#define FLAG_UNUSED_0x{fid:03X}    0x{fid:X} // Unused Flag"
        mine = f"#define FLAG_VISITED_HALUNA_{suf} 0x{fid:X} // Pokemon Legenden Haluna: Fly destination"
        if mine not in text:
            assert unused in text, unused
            text = text.replace(unused, mine)
    return text


def town_script(folder, suf):
    head_old = f"Haluna{folder}_MapScripts::\n\t.byte 0\n"
    head_new = (f"Haluna{folder}_MapScripts::\n"
                f"\tmap_script MAP_SCRIPT_ON_TRANSITION, Haluna{folder}_OnTransition\n"
                f"\t.byte 0\n\n"
                f"Haluna{folder}_OnTransition:\n"
                f"\tsetflag FLAG_VISITED_HALUNA_{suf}\n"
                f"\tend\n")

    def fn(text):
        if f"FLAG_VISITED_HALUNA_{suf}" in text:
            return text
        assert head_old in text, folder
        return text.replace(head_old, head_new, 1)
    return fn


def region_map(text):
    # GetMapsecType: insert before the default of that switch
    anchor = "    case MAPSEC_ROUTE_10_POKECENTER:\n        return FlagGet(FLAG_WORLD_MAP_ROUTE10_POKEMON_CENTER_1F) ? MAPSECTYPE_CITY_CANFLY : MAPSECTYPE_CITY_CANTFLY;\n"
    assert anchor in text
    add = "".join(f"    case MAPSEC_HALUNA_{suf}:\n        return FlagGet(FLAG_VISITED_HALUNA_{suf}) ? MAPSECTYPE_CITY_CANFLY : MAPSECTYPE_CITY_CANTFLY;\n"
                  for _, suf, _ in TOWNS if f"case MAPSEC_HALUNA_{suf}:" not in text)
    text = text.replace(anchor, anchor + add)

    # sMapHealLocations: append inside the array
    m = re.search(r"static const u8 sMapHealLocations\[\]\[3\] =\n\{\n(.*?)\n\};", text, re.S)
    body = m.group(1)
    extra = "".join(f"\n    [MAPSEC_HALUNA_{suf}] = {{MAP_GROUP(MAP_HALUNA_{suf}), MAP_NUM(MAP_HALUNA_{suf}), HEAL_LOCATION_HALUNA_{suf}}},"
                    for _, suf, _ in TOWNS if f"[MAPSEC_HALUNA_{suf}]" not in body)
    text = text[:m.end(1)] + extra + text[m.end(1):]

    # sFlyLocations: append inside the array
    m = re.search(r"static const struct FlyLocation sFlyLocations\[\] =\n\{\n(.*?)\n\};", text, re.S)
    body = m.group(1)
    extra = "".join(f"\n    {{\n        .regionMapType = REGION_MAP_HOENN,\n        .mapsec = MAPSEC_HALUNA_{suf},\n"
                    f"        .flag = FLAG_VISITED_HALUNA_{suf},\n    }},"
                    for _, suf, _ in TOWNS if f".mapsec = MAPSEC_HALUNA_{suf}," not in body)
    text = text[:m.end(1)] + extra + text[m.end(1):]
    return text


def generator(text):
    for folder, suf, _ in TOWNS:
        old = f"Haluna{folder}_MapScripts::\n\t.byte 0\n"
        new = (f"Haluna{folder}_MapScripts::\n"
               f"\tmap_script MAP_SCRIPT_ON_TRANSITION, Haluna{folder}_OnTransition\n"
               f"\t.byte 0\n\n"
               f"Haluna{folder}_OnTransition:\n"
               f"\tsetflag FLAG_VISITED_HALUNA_{suf}\n"
               f"\tend\n")
        if f"FLAG_VISITED_HALUNA_{suf}" not in text and old in text:
            text = text.replace(old, new, 1)
    return text


if __name__ == "__main__":
    rw("include/constants/flags.h", flags)
    for folder, suf, _ in TOWNS:
        rw(f"data/maps/Haluna{folder}/scripts.inc", town_script(folder, suf))
    rw("src/region_map.c", region_map)
    rw("tools/haluna_map/build_maps.py", generator)
    print(f"{len(TOWNS)} fly destinations")
