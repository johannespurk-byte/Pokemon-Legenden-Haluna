#!/usr/bin/env python3
"""
Rival Jonah: five battles, each in three variants (he takes the Alola starter with the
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
    ("TRAINER_BRENDAN_ROUTE_103_{}", "Youngster", 5, 0, []),
    ("TRAINER_BRENDAN_ROUTE_110_{}", "Youngster", 15, 1, [("Pikipek", 12), ("Yungoos", 13)]),
    ("TRAINER_BRENDAN_ROUTE_119_{}", "Cooltrainer M", 31, 1,
     [("Trumbeak", 28), ("Gumshoos", 29), ("Crabrawler", 29)]),
    ("TRAINER_BRENDAN_RUSTBORO_{}", "Cooltrainer M", 44, 2,
     [("Toucannon", 41), ("Gumshoos", 41), ("Crabominable", 42), ("Lycanroc", 43)]),
    ("TRAINER_BRENDAN_LILYCOVE_{}", "Cooltrainer M", 53, 2,
     [("Toucannon", 50), ("Crabominable", 50), ("Lycanroc", 51), ("Kommo-o", 51), ("Mudsdale", 51)]),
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
