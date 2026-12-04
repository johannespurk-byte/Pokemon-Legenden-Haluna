#!/usr/bin/env python3
"""
Battle graphic for the Inselkraft-Leiste (island power gauge):
graphics/battle_interface/island_gauge.png - 32x8 per frame, 11 frames stacked vertically:
  0-8  gauge filled 0/8 .. 8/8,   9  ready (glowing),   10  already used this battle
"""
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PAL = [(0, 0, 0), (24, 32, 56), (56, 64, 88), (255, 236, 120), (255, 176, 48), (216, 104, 24),
       (255, 255, 255), (120, 232, 255), (136, 136, 144), (176, 176, 184), (48, 176, 176),
       (24, 120, 136), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)]
SUN = ["..3...",
       ".343..",
       "34543.",
       ".343..",
       "..3...",
       "......"]
W, H, FRAMES = 32, 8, 11
BAR_X0, BAR_X1 = 7, 31          # outline box x range (inclusive start, exclusive end)


def frame(k):
    px = [[0] * W for _ in range(H)]
    used, ready = k == 10, k == 9
    # emblem: a small sun / island star
    for y, row in enumerate(SUN):
        for x, ch in enumerate(row):
            if ch != ".":
                v = int(ch)
                if used:
                    v = 8 if v != 5 else 9
                elif ready:
                    v = {3: 6, 4: 7, 5: 6}[v]
                px[y + 1][x] = v
    # bar outline
    for x in range(BAR_X0, BAR_X1):
        px[1][x] = px[6][x] = 1
    for y in range(1, 7):
        px[y][BAR_X0] = px[y][BAR_X1 - 1] = 1
    inner = range(BAR_X0 + 1, BAR_X1 - 1)       # 22 px
    level = 8 if ready else (0 if used else k)
    fill = len(inner) * level // 8
    for i, x in enumerate(inner):
        for y in range(2, 6):
            if used:
                v = 9 if y == 2 else 8
            elif i < fill:
                if ready:
                    v = 6 if y == 2 else (7 if y < 5 else 10)
                else:
                    v = 3 if y == 2 else (4 if y < 5 else 5)
            else:
                v = 2
            px[y][x] = v
    return px


im = Image.new("P", (W, H * FRAMES))
flat = [c for rgb in PAL for c in rgb]
im.putpalette(flat + [0] * (768 - len(flat)))
im.putdata([v for k in range(FRAMES) for row in frame(k) for v in row])
out = os.path.join(ROOT, "graphics", "battle_interface", "island_gauge.png")
im.save(out, bits=4)
print("wrote", out)
