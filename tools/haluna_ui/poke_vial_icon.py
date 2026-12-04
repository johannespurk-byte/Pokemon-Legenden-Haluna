#!/usr/bin/env python3
"""Item icon for the Poke-Phiole (graphics/items/icons/poke_vial.png + icon_palettes/poke_vial.pal)."""
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PAL = [(255, 255, 255), (32, 32, 40), (240, 248, 255), (176, 200, 216), (104, 128, 152),  # 0 bg, outline, glass
       (255, 120, 150), (232, 64, 104), (160, 32, 72),                                   # 5-7 pink liquid
       (248, 216, 96), (208, 160, 40), (128, 96, 24),                                    # 8-10 gold cap
       (255, 255, 255), (232, 64, 64), (0, 0, 0), (0, 0, 0), (0, 0, 0)]
ART = [
    "........................",
    "..........1111..........",
    ".........188891.........",
    ".........189991.........",
    ".........1AAAA1.........",
    "..........1221..........",
    "..........1231..........",
    ".........112311.........",
    "........12222331........",
    ".......1222223341.......",
    "......122222233341......",
    "......155555555541......",
    ".....15555B55555641.....",
    ".....155BBB5555666 1....",
    ".....1555B55556666 1....",
    ".....155555566666661....",
    ".....155555666667761....",
    ".....155556666677761....",
    "......1566666777761.....",
    "......1566667777761.....",
    ".......16677777761......",
    "........117777711.......",
    "..........11111.........",
    "........................",
]
KEY = {".": 0, " ": 6, "1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "A": 10, "B": 11}

im = Image.new("P", (24, 24))
flat = [c for rgb in PAL for c in rgb]
im.putpalette(flat + [0] * (768 - len(flat)))
im.putdata([KEY[ch] for row in ART for ch in row.ljust(24, ".")[:24]])
im.save(os.path.join(ROOT, "graphics", "items", "icons", "poke_vial.png"), bits=4)
with open(os.path.join(ROOT, "graphics", "items", "icon_palettes", "poke_vial.pal"), "w", newline="\r\n") as f:
    f.write("JASC-PAL\n0100\n16\n" + "".join(f"{r} {g} {b}\n" for r, g, b in PAL))
print("wrote poke_vial icon")
