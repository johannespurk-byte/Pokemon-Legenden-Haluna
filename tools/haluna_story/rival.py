#!/usr/bin/env python3
"""
Rival Jonah: six battles, each in three variants (he takes the Alola starter with the
type advantage over the player's choice). Reuses the Hoenn rival trainer ids
(Brendan's TREECKO / TORCHIC / MUDKIP variants = Jonah with Rowlet / Litten / Popplio).

Run from the repository root:  python3 tools/haluna_story/rival.py   (re-running is safe)
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_gyms"))
import trainers as gym  # noqa: E402

LINES = {
    "TREECKO": ["Rowlet", "Dartrix", "Decidueye"],
    "TORCHIC": ["Litten", "Torracat", "Incineroar"],
    "MUDKIP": ["Popplio", "Brionne", "Primarina"],
}

# battle -> (id template, picture, starter level, starter stage, team mates)
BATTLES = [
    ("TRAINER_BRENDAN_ROUTE_103_{}", "RS Brendan", 5, 0, []),
    ("TRAINER_BRENDAN_ROUTE_110_{}", "RS Brendan", 15, 1, [("Kueki", 12), ("Mungino", 13)]),
    ("TRAINER_BRENDAN_ROUTE_119_{}", "RS Brendan", 31, 1,
     [("Hahnoa", 28), ("Mungard", 29), ("Crabrawler", 29)]),
    ("TRAINER_BRENDAN_RUSTBORO_{}", "RS Brendan", 44, 2,
     [("Hahnoa", 41), ("Mungard", 41), ("Crabominable", 42), ("Lycanroc", 43)]),
    ("TRAINER_BRENDAN_LILYCOVE_{}", "RS Brendan", 53, 2,
     [("Hahnoa", 50), ("Crabominable", 50), ("Lycanroc", 51), ("Kommo-o", 51), ("Banaffe", 51)]),
    # post-game "Rifts in the Sky": Jonah in the Urzeitwald
    ("TRAINER_MAY_LILYCOVE_{}", "RS Brendan", 70, 2,
     [("Hahnoa", 67), ("Crabominable", 67), ("Lycanroc", 68), ("Kommo-o", 68), ("Banaffe", 69)]),
]


def main():
    gym.TRAINERS.clear()
    for tid, pic, lvl, stage, mates in BATTLES:
        for variant, line in LINES.items():
            mons = list(mates) + [(line[stage], lvl, "Oran Berry" if lvl < 20 else "Sitrus Berry")]
            gym.TRAINERS[tid.format(variant)] = gym.trainer(
                "JONAH", "Rival", pic, "Male", "Male", mons,
                items=None if lvl < 40 else ["Hyper Potion", "Hyper Potion"])
    gym.main()


if __name__ == "__main__":
    main()
