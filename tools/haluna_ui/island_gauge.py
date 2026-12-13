#!/usr/bin/env python3
"""
Battle graphics of the island power (Inselkraft):
  graphics/battle_interface/island_gauge.png   - the gauge, 32x8 per frame, 28 frames stacked vertically:
      0-22  filled pixel by pixel, 23-26 ready (a shine runs through the bar), 27 already used this battle
  graphics/battle_interface/island_trigger.png - the button next to the move menu: a hibiscus blossom,
      closed and grey-blue while off, glowing coral while on

Usage (from the repository root):  python3 tools/haluna_ui/island_gauge.py
"""
import math
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "graphics", "battle_interface")

# ------------------------------------------------------------------ gauge
PAL = [(0, 0, 0), (24, 40, 72), (48, 72, 104), (160, 248, 240), (64, 208, 208), (24, 144, 168),     # outline, empty, lagoon
       (255, 255, 255), (255, 232, 120), (136, 136, 144), (184, 184, 192),                           # shine, gold, used
       (255, 112, 104), (208, 56, 80), (255, 184, 64), (0, 0, 0), (0, 0, 0), (0, 0, 0)]              # blossom, ready
BLOSSOM = ["..aa...",
           "aaabaa.",
           "aab7baa",
           ".ab7ba.",
           "aab7baa",
           "aa.aaba",
           "...aa.."]
W, H, STEPS, READY, USED, FRAMES = 32, 8, 22, 23, 27, 28
X0 = 9


def gauge(k):
    px = [[0] * W for _ in range(H)]
    for x in range(X0, W):                      # rounded bar
        px[1][x] = px[6][x] = 1
    for y in range(2, 6):
        px[y][X0 - 1] = px[y][W - 1] = 1
    px[1][W - 1] = px[6][W - 1] = 0
    for i in range(STEPS):
        x = X0 + i
        for y in range(2, 6):
            if k == USED:
                v = 9 if y == 2 else 8
            elif READY <= k < USED:                 # gold, with a wandering shine
                v = (7, 12, 12, 10)[y - 2]
                if (i + y + (k - READY) * 6) % 24 < 3:
                    v = 6
            elif i < k:                             # lagoon with a foam edge
                v = (3, 4, 4, 5)[y - 2]
                if i == k - 1 or (i == k - 2 and y in (2, 3)):
                    v = 6
            else:
                v = 2
            px[y][x] = v
    for y, row in enumerate(BLOSSOM):
        for x, ch in enumerate(row):
            if ch != ".":
                v = int(ch, 16)
                if k == USED:
                    v = {10: 8, 11: 1, 7: 9}[v]
                px[y][x] = v
    return px


def save(path, w, h, pal, data):
    im = Image.new("P", (w, h))
    flat = [c for rgb in pal for c in rgb]
    im.putpalette(flat + [0] * (768 - len(flat)))
    im.putdata(data)
    im.save(path, bits=4)
    print("wrote", path)


# ------------------------------------------------------------------ button
BPAL = [(185, 207, 163), (232, 240, 248), (176, 196, 212), (128, 152, 176), (88, 108, 136), (64, 80, 108),
        (123, 151, 135), (77, 105, 97), (0, 0, 0), (0, 0, 0),
        (255, 248, 200), (255, 152, 128), (248, 88, 88), (184, 40, 80), (255, 208, 72), (112, 24, 64)]


def button(on):
    px = [[0] * 32 for _ in range(32)]
    for y in range(8, 19):                          # foot that joins the healthbox
        for x in range(32):
            left = 16 - (y - 4)
            if left <= x < 26:
                px[y][x] = 6 if x == left or y == 18 else 7
    outline, dark, mid, light, heart, stamen = (15, 13, 12, 11, 14, 10) if on else (5, 4, 3, 2, 2, 1)
    cx, cy, size = 15.5, 9.5, 9.4
    for y in range(20):
        for x in range(32):
            dx, dy = x - cx, (y - cy) * 1.02
            r, a = math.hypot(dx, dy), math.atan2(dy, dx) + math.pi / 2
            p = (a % (2 * math.pi / 5)) / (2 * math.pi / 5) - 0.5       # five petals, -0.5..0.5 across each
            p = ((a + math.pi / 5) % (2 * math.pi / 5)) / (2 * math.pi / 5) - 0.5
            edge = size * (0.62 + 0.38 * math.cos(p * math.pi * 0.95))
            if r > edge:
                continue
            if r > edge - 1.15:
                v = outline
            elif abs(p) > 0.40:
                v = dark
            elif r < 2.2:
                v = heart
            elif r < 3.6:
                v = dark
            else:
                v = light if p < -0.02 and r > 4.5 else mid
            px[y][x] = v
    for x, y in ((16, 8), (17, 7), (18, 6), (18, 5), (19, 6)):           # stamen
        px[y][x] = stamen if (x, y) != (16, 8) else heart
    return px


save(os.path.join(OUT, "island_gauge.png"), W, H * FRAMES, PAL, [v for k in range(FRAMES) for row in gauge(k) for v in row])
save(os.path.join(OUT, "island_trigger.png"), 32, 64, BPAL, [v for on in (0, 1) for row in button(on) for v in row])
