#!/usr/bin/env python3
"""
Replaces the copyright line on the title screen banner
(graphics/title_screen/press_start.png, rows 8..15) with "(c) 2027 WARGUN"
in the same outlined 5-row style. "PRESS START" stays as it is.

Run from the repository root:  python3 tools/haluna_ui/copyright_banner.py
"""
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PATH = os.path.join(ROOT, "graphics", "title_screen", "press_start.png")
TEXT = "2027 WARGUN"
ROW_COLOURS = [5, 5, 4, 3, 3]   # top to bottom, like the original letters
GLYPHS = {
    "2": ["XXXXXX.", ".....XX", "XXXXXXX", "XX.....", "XXXXXXX"],
    "0": ["XXXXXXX", "XX...XX", "XX...XX", "XX...XX", "XXXXXXX"],
    "7": ["XXXXXXX", ".....XX", "....XX.", "...XX..", "..XX..."],
    "W": ["XX.XX.XX", "XX.XX.XX", "XX.XX.XX", "XX.XX.XX", "XXXXXXXX"],
    "A": ["XXXXXXX", "XX...XX", "XXXXXXX", "XX...XX", "XX...XX"],
    "R": ["XXXXXX.", "XX...XX", "XXXXXX.", "XX..XX.", "XX...XX"],
    "G": ["XXXXXXX", "XX.....", "XX..XXX", "XX...XX", "XXXXXXX"],
    "U": ["XX...XX", "XX...XX", "XX...XX", "XX...XX", "XXXXXXX"],
    "N": ["XXX..XX", "XXXX.XX", "XX.XXXX", "XX..XXX", "XX...XX"],
}


def main():
    im = Image.open(PATH)
    px = im.load()
    # keep the original (c) sign (x 8..16, y 8..14)
    copyright_sign = [[px[x, y] for x in range(8, 17)] for y in range(8, 15)]
    for y in range(8, 16):
        for x in range(160):
            px[x, y] = 0
    glyph_w = sum(len(GLYPHS[c][0]) + 2 if c != " " else 4 for c in TEXT)
    total = 9 + 4 + glyph_w
    x0 = (160 - total) // 2
    for dy, row in enumerate(copyright_sign):
        for dx, v in enumerate(row):
            px[x0 + dx, 8 + dy] = v
    stroke = set()
    x = x0 + 9 + 4
    for c in TEXT:
        if c == " ":
            x += 4
            continue
        g = GLYPHS[c]
        for r, line in enumerate(g):
            for k, ch in enumerate(line):
                if ch == "X":
                    stroke.add((x + k, 9 + r))
        x += len(g[0]) + 2
    for sx, sy in stroke:
        px[sx, sy] = ROW_COLOURS[sy - 9]
    for sx, sy in stroke:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                p = (sx + dx, sy + dy)
                if p not in stroke and 8 <= p[1] <= 14 and px[p] == 0:
                    px[p] = 1
    im.save(PATH)
    print("wrote", PATH)


if __name__ == "__main__":
    main()
