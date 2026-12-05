#!/usr/bin/env python3
"""
Pokemon Legenden Haluna - German Pokedex entries.

Reads every English Pokedex text of the game (species_info/gen_*_families.h and
shared_dex_text.h) and the official German Pokedex texts from the PokeAPI table
pokemon_species_flavor_text.csv (https://github.com/PokeAPI/pokeapi, data/v2/csv).
For each entry it picks the game version whose English text is closest to the game's
English text and takes the German text of that version (the same entry in the same
game), wrapped to the Pokedex window (4 lines, DEX_WIDTH pixels).
Writes tools/haluna_lang/de/pokedex.tsv ("=English<TAB>German" or "gXPokedexText<TAB>German");
tools/haluna_lang/lang.py puts it into the German text table.

    python3 tools/haluna_lang/dex.py <folder with the PokeAPI csv files>

Entries without a German text that fits (forms PokeAPI has no text for) are listed in
tools/haluna_lang/dex_report.txt and stay English. Hand translations go into
tools/haluna_lang/dex_extra.tsv ("key<TAB>German" on one line, unwrapped - dex.py wraps it);
they win over the PokeAPI texts.
"""
import csv
import difflib
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import lang  # noqa: E402
from names import norm  # noqa: E402

ROOT = lang.ROOT
OUT = os.path.join(ROOT, "tools", "haluna_lang", "de", "pokedex.tsv")
EXTRA = os.path.join(ROOT, "tools", "haluna_lang", "dex_extra.tsv")
CAT_OUT = os.path.join(ROOT, "tools", "haluna_lang", "de", "names_categories.tsv")
CAT_EXTRA = os.path.join(ROOT, "tools", "haluna_lang", "categories_extra.tsv")
REPORT = os.path.join(ROOT, "tools", "haluna_lang", "dex_report.txt")
DEX_WIDTH = 228
DEX_LINES = 4
MIN_MATCH = 0.45   # below this the English entry is about something PokeAPI has no text for (Megas, forms)
DE, EN = "6", "9"
MISSING = []   # (key, species name, English text) of entries left English

STR = r'"((?:[^"\\]|\\.)*)"'


def game_entries():
    """[(key, species name, English text)] - key is the lang.py label of the text."""
    out = []
    shared = open(os.path.join(ROOT, "src/data/pokemon/species_info/shared_dex_text.h"), encoding="utf-8").read()
    shared_txt = {}
    for m in re.finditer(r'\b(g[A-Za-z0-9_]+PokedexText)\s*\[\s*\]\s*=\s*_\(((?:\s*' + STR + r')+)\s*\)', shared):
        shared_txt[m.group(1)] = "".join(re.findall(STR, m.group(2)))
    seen = set()
    for f in sorted(glob.glob(os.path.join(ROOT, "src/data/pokemon/species_info/gen_*_families.h"))):
        src = open(f, encoding="utf-8").read()
        name = None
        for m in re.finditer(r'\.speciesName\s*=\s*_\(' + STR + r'\)|\.description\s*=\s*(?:COMPOUND_STRING\(((?:\s*' + STR
                             + r')+)\s*\)|(g[A-Za-z0-9_]+PokedexText))', src):
            if m.group(1) is not None:
                name = m.group(1)
            elif m.group(2) is not None:
                text = "".join(re.findall(STR, m.group(2)))
                key = "=" + text
                if key not in seen:
                    seen.add(key)
                    out.append((key, name, text))
            elif m.group(4) in shared_txt and m.group(4) not in seen and name:
                seen.add(m.group(4))
                out.append((m.group(4), name, shared_txt[m.group(4)]))
    return out


CAPS = {}   # "BISAKNOSP" -> "Bisaknosp" (old games write Pokemon names in capitals)
KEEP_HYPHEN = ("und", "oder", "bis", "als", "wie")


def clean(s, pkmn="Pokémon"):
    s = s.replace("\u00ad-", "-").replace("­", "").replace("\f", " ").replace("\n", " ").replace(" ", " ")
    s = re.sub(r"„(.*?)[“”]", r"“\1”", s)
    s = s.replace("„", "“").replace("’", "'").replace("–", "-").replace("−", "-")
    s = re.sub(r"\s*(?:°|º)\s*C\b|\s*℃", " Grad", s).replace("°", " Grad").replace("º", " Grad")
    s = re.sub(r"([a-zäöüß])([A-ZÄÖÜ][a-zäöü])", r"\1 \2", s)
    s = s.replace("POKéMON", "Pokémon").replace("POKEMON", "Pokémon").replace("PKMN", pkmn)
    s = re.sub(r"\b[A-ZÄÖÜ][A-ZÄÖÜß2-]{2,}\b", lambda m: CAPS.get(m.group(0), m.group(0)), s)
    # line-end hyphenation of old games: "Rü- cken" -> "Rücken"
    s = re.sub(r"([a-zäöüß])- ([a-zäöüß]+)", lambda m: m.group(0) if m.group(2) in KEEP_HYPHEN
               else m.group(1) + m.group(2), s)
    return re.sub(r"\s+", " ", s).strip()


def wrap(text):
    """Greedy wrap to DEX_WIDTH; returns the game string with \\n or None if it needs too many lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word) if cur else word
        if lang.width(test) <= DEX_WIDTH:
            cur = test
        else:
            if not cur or lang.width(word) > DEX_WIDTH:
                return None
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return "\\n".join(lines) if len(lines) <= DEX_LINES else None


def simple(s):
    return re.sub(r"[^a-z ]", "", s.replace("\\n", " ").lower())


def main(folder):
    ids = {}
    for r in csv.DictReader(open(os.path.join(folder, "pokemon_species_names.csv"), encoding="utf-8")):
        if r["local_language_id"] == EN:
            ids[norm(r["name"])] = r["pokemon_species_id"]
        elif r["local_language_id"] == DE:
            CAPS[r["name"].upper()] = r["name"]
    flavor = {}   # species id -> version id -> {lang: text}
    for r in csv.DictReader(open(os.path.join(folder, "pokemon_species_flavor_text.csv"), encoding="utf-8")):
        if r["language_id"] in (DE, EN):
            flavor.setdefault(r["species_id"], {}).setdefault(int(r["version_id"]), {})[r["language_id"]] = r["flavor_text"]

    extra = {}
    if os.path.exists(EXTRA):
        for line in open(EXTRA, encoding="utf-8"):
            if "\t" in line and not line.startswith("#"):
                k, v = line.rstrip("\n").split("\t", 1)
                extra[k] = v

    rows, report, used = [], [], set()
    MISSING.clear()
    for key, name, text in game_entries():
        if key in extra:
            w = wrap(clean(extra[key]))
            if not w:
                raise SystemExit(f"dex: hand translation for {name} does not fit {DEX_LINES} lines: {extra[key]}")
            rows.append((key, w))
            continue
        sid = ids.get(norm(name or ""))
        versions = flavor.get(sid, {})
        en = simple(text)
        scored = []
        for v, t in versions.items():
            if DE in t:
                r = difflib.SequenceMatcher(None, en, simple(clean(t.get(EN, "")))).ratio() if EN in t else 0
                scored.append((r, v, t[DE]))
        scored.sort(key=lambda x: (-x[0], -x[1]))
        best = scored[0][0] if scored else 0
        pick = None
        if best >= MIN_MATCH:
            close = [c for c in scored if c[0] >= best - 0.15]
            rest = sorted([c for c in scored if c[0] < best - 0.15], key=lambda x: -x[1])
            for group, pkmn in ((close, "Pokémon"), (close, "PKMN"), (rest, "Pokémon")):
                for r, v, de in group:
                    pick = wrap(clean(de, pkmn))
                    if pick:
                        break
                if pick:
                    break
        if pick is None:
            MISSING.append((key, name, text))
            report.append(f"{name}: {'no German text' if not scored else f'best match {best:.2f}'} - "
                          + text.replace("\\n", " "))
            continue
        rows.append((key, pick))
        used.add(name)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# Generated by tools/haluna_lang/dex.py from the PokeAPI Pokedex texts - do not edit,\n"
                "# put corrections into tools/haluna_lang/dex_extra.tsv.\n")
        for key, de in rows:
            f.write(f"{key}\t{de}\n")
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")
    print(f"dex: {len(rows)} German entries, {len(report)} left English (see {os.path.relpath(REPORT, ROOT)})")


def same_genus(a, b):
    """English genus of PokeAPI vs the game's category (shortened to 12 letters: "Gloomdwellr")."""
    return a == b or (len(b) >= 8 and a.startswith(b)) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.85


def categories(folder):
    """Pokedex categories: "Seed POKéMON" (as CopyMonCategoryText builds it) -> "Samen-Pokémon"
    (the official German genus). Several species can share an English category; the German genus
    most of them have wins."""
    ids, genus, en_genus = {}, {}, {}
    for r in csv.DictReader(open(os.path.join(folder, "pokemon_species_names.csv"), encoding="utf-8")):
        if r["local_language_id"] == EN:
            ids[norm(r["name"])] = r["pokemon_species_id"]
            en_genus[r["pokemon_species_id"]] = norm(r["genus"].replace("Pokémon", ""))
        elif r["local_language_id"] == DE and r["genus"]:
            g = r["genus"].replace("\u00ad", "").strip()
            genus[r["pokemon_species_id"]] = g if g.endswith("Pokémon") else g + "-Pokémon"
    extra = {}   # categories PokeAPI has no matching genus for (forms, Haluna Pokemon)
    if os.path.exists(CAT_EXTRA):
        for line in open(CAT_EXTRA, encoding="utf-8"):
            if "\t" in line and not line.startswith("#"):
                k, v = line.rstrip("\n").split("\t", 1)
                extra[k] = v
    votes, seen = {}, set()
    for f in sorted(glob.glob(os.path.join(ROOT, "src/data/pokemon/species_info/gen_*_families.h"))):
        src = open(f, encoding="utf-8").read()
        name = None
        seen.update(re.findall(r'\.categoryName\s*=\s*_\(' + STR + r'\)', src))
        for m in re.finditer(r'\.speciesName\s*=\s*_\(' + STR + r'\)|\.categoryName\s*=\s*_\(' + STR + r'\)', src):
            if m.group(1) is not None:
                name = m.group(1)
            elif m.group(2) in extra:
                votes.setdefault(m.group(2), {extra[m.group(2)]: 1})
            elif name and ids.get(norm(name)) in genus and same_genus(en_genus[ids[norm(name)]], norm(m.group(2))):
                g = genus[ids[norm(name)]]
                votes.setdefault(m.group(2), {}).setdefault(g, 0)
                votes[m.group(2)][g] += 1
    rows, report = [], [f"no German category: {c}" for c in sorted(seen - set(votes))]
    for cat in sorted(votes):
        g = max(votes[cat].items(), key=lambda x: (x[1], x[0]))[0]
        if len(g) > 28:
            report.append(f"category too long: {cat} -> {g}")
            continue
        rows.append((cat + " POKéMON", g))
    with open(CAT_OUT, "w", encoding="utf-8") as f:
        f.write("# Generated by tools/haluna_lang/dex.py from the PokeAPI genus column - do not edit.\n")
        for e, g in rows:
            f.write(f"{e}\t{g}\n")
    print(f"dex: {len(rows)} German categories" + "".join("\n  " + r for r in report))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
    categories(sys.argv[1])
