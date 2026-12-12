#!/usr/bin/env python3
"""Lists trainers that talk about a Pokemon they do not have.

Goes through every trainer battle of the Haluna maps and compares the species named in the intro, defeat and
after-battle texts (English and German) with the party in src/data/trainers.party.

Run from the repository root:  python3 tools/haluna_trainers/check_texts.py      (exit code 1 if one is found)
"""
import glob
import os
import re
import sys

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

# these talk about somebody else's Pokemon
ALLOWED = {("HalunaPerlendorf_Arena_Text_ClaraPost", "Tinkaton"),    # the queen's Tinkaton
           ("HalunaStory_Moon_Text_Grunt2Post", "Clefairy")}        # the wild ones that ran away


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def species_names():
    names = set()
    for path in glob.glob("src/data/pokemon/species_info/*.h"):
        names |= set(re.findall(r'speciesName = _\("(.*?)"\)', read(path)))
    return {n for n in names if len(n) > 3 and n[0].isalpha()}


def german(names):
    out = {}
    for path in glob.glob("tools/haluna_lang/de/names*.tsv"):
        for line in read(path).splitlines():
            a = line.lstrip("=~").split("\t")
            if len(a) == 2 and a[0] in names:
                out[a[0]] = a[1]
    return out


def parties():
    out = {}
    for tid, block in re.findall(r"=== (TRAINER_\w+) ===\n(.*?)(?=\n=== |\Z)", read("src/data/trainers.party"), re.S):
        mons = [b.split("\n")[0] for b in block.split("\n\n")[1:] if "Level:" in b]
        out[tid] = [re.sub(r" @ .*| \(.*", "", m).strip() for m in mons]
    return out


def main():
    names = species_names()
    de_names = german(names)
    party = parties()
    de = {}
    for path in glob.glob("tools/haluna_lang/de/*.txt"):
        for block in re.split(r"\n\s*\n", read(path)):
            lines = block.strip().split("\n")
            de[lines[0].split()[0] if lines[0] else ""] = " ".join(lines[1:])
    files = glob.glob("data/maps/Haluna*/scripts.inc") + glob.glob("data/scripts/haluna*.inc")
    texts, battles = {}, []
    for path in files:
        s = read(path)
        for label, body in re.findall(r'^(\w+):+[^\n]*\n((?:\s*\.string "[^\n]*\n)+)', s, re.M):
            texts[label] = "".join(re.findall(r'\.string "(.*)"', body))
        for m in re.finditer(r"^\s*trainerbattle\w*\s+([^\n]*)", s, re.M):
            args = re.findall(r"\w+", m.group(1))
            tid = next((a for a in args if a.startswith("TRAINER_") and a in party), None)
            # the texts of the same script: from its label to its end
            start = s.rfind("::", 0, m.start())
            end = re.search(r"\n\tend\b", s[m.end():])
            part = s[start:m.end() + (end.start() if end else 0)]
            battles.append((path, tid, [w for w in re.findall(r"\w+", part) if "_Text_" in w]))
    bad, seen = 0, set()
    teams = {}
    for _, tid, labels in battles:
        for label in labels:
            teams.setdefault(label, set()).update(party.get(tid, []))
    for path, tid, labels in battles:
        for label in labels:
            for name in names:
                de_name = de_names.get(name, name)
                hit = re.search(rf"\b{re.escape(name)}\b", texts.get(label, "").replace("\\n", " ").replace("\\l", " "), re.I) \
                    or re.search(rf"\b{re.escape(de_name)}\b", de.get(label, ""), re.I)
                if hit and name not in teams[label] and (label, name) not in ALLOWED and (label, name) not in seen:
                    seen.add((label, name))
                    bad += 1
                    print(f"{tid} {label}: {name} / {de_name}, team: {', '.join(party.get(tid, []))}")
    print(f"{len(battles)} battles, {bad} texts name a Pokemon that is not in the team")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
