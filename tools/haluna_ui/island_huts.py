#!/usr/bin/env python3
"""
Pokemon Legenden Haluna - island huts for the beach towns (gTileset_General + gTileset_Dewford).

Draws a thatched stilt hut (4x4 metatiles, door at local (1, 3)) and a longhouse
(5x4 metatiles, door at local (2, 3)), each in two colour schemes:
  palette 11: golden straw roof, bamboo walls
  palette 12: weathered brown roof, painted turquoise walls
The same tiles serve both schemes; only the palette differs.

Writes into data/tilesets/secondary/dewford/:
  tiles.png                 tile slots TILE_FIRST.. (cleared and refilled on every run)
  metatiles.bin / metatile_attributes.bin   metatiles METATILE_FIRST.. (truncated and re-appended)
  palettes/11.pal, palettes/12.pal
and a preview to docs/haluna_island_huts.png.
tools/haluna_map/build_maps.py places the huts via the metatile ids below.

Run from the repository root:  python3 tools/haluna_ui/island_huts.py
"""
import os
import random
import struct

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TS = os.path.join(ROOT, "data", "tilesets", "secondary", "dewford")
NUM_TILES_IN_PRIMARY = 512
TILE_FIRST = 343          # dewford metatiles reference tiles up to 342; the flag animation uses 170..175
TILE_END = 512
METATILE_FIRST = 379      # dewford has 379 metatiles of its own
SAND_BOTTOM = [(0x108, 5), (0x118, 5), (0x118, 5), (0x108, 5)]   # bottom layer of the sand metatile 0x124

MB_NORMAL = 0x00
MB_NON_ANIMATED_DOOR = 0x60
LAYER_NORMAL, LAYER_COVERED = 0, 1

PAL_A = [
    (115, 197, 164),   # 0 transparent
    (56, 36, 28),      # 1 outline
    (128, 80, 32),     # 2 straw dark
    (184, 128, 48),    # 3 straw
    (224, 176, 80),    # 4 straw light
    (248, 224, 144),   # 5 straw highlight
    (112, 88, 40),     # 6 wall dark
    (168, 144, 72),    # 7 wall
    (216, 200, 120),   # 8 wall light
    (40, 28, 36),      # 9 inside
    (96, 56, 32),      # 10 wood dark
    (152, 96, 56),     # 11 wood
    (240, 64, 88),     # 12 hibiscus
    (255, 224, 88),    # 13 pollen / lantern
    (40, 120, 64),     # 14 leaf dark
    (104, 192, 88),    # 15 leaf
]
PAL_B = list(PAL_A)
PAL_B[2:6] = [(96, 72, 56), (144, 112, 80), (184, 152, 112), (216, 200, 160)]
PAL_B[6:9] = [(40, 112, 128), (72, 168, 176), (160, 224, 216)]
PAL_B[12] = (248, 120, 176)
PAL_B[13] = (255, 248, 200)

# metatile ids (relative to the secondary tileset, add 0x200 for the map)
HUT_A = METATILE_FIRST            # 16 metatiles, 4x4, palette 11
HUT_B = HUT_A + 16                # 16 metatiles, palette 12
LONG_A = HUT_B + 16               # 20 metatiles, 5x4, palette 11
LONG_B = LONG_A + 20              # 20 metatiles, palette 12
METATILE_END = LONG_B + 20


class Pic:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[0] * w for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return 0

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def outline(self, c=1):
        """Dark outline around every opaque area (only on transparent neighbours)."""
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x]:
                    continue
                if any(self.get(x + dx, y + dy) not in (0, c) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    add.append((x, y))
        for x, y in add:
            self.px[y][x] = c


def hibiscus(p, cx, cy):
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1), (-1, -1), (1, 1)):
        p.set(cx + dx, cy + dy, 12)
    p.set(cx + 1, cy - 1, 12)
    p.set(cx - 1, cy + 1, 12)
    p.set(cx, cy, 13)


def draw_hut(w, door_cols, window_cols, seed):
    """w = width in pixels (64 or 80). door/window x ranges are in pixels."""
    rng = random.Random(seed)
    p = Pic(w, 64)
    cx = (w - 1) / 2
    ridge_half = w / 2 - 22
    eave_y = 33
    # --- roof (hipped, thatched) -------------------------------------------------
    for y in range(3, eave_y + 1):
        t = (y - 3) / (eave_y - 3)
        half = ridge_half + t * (w / 2 - ridge_half)
        for x in range(w):
            if abs(x - cx) <= half:
                band = (y - 3) % 6
                c = 3
                if band == 0:
                    c = 2
                elif band == 1:
                    c = 4
                streak = (x * 7 + (y // 6) * 13) % 11
                if streak == 0:
                    c = 2 if c != 2 else 3
                elif streak == 5 and c == 3:
                    c = 4
                if abs(x - cx) > half - 1.5:                  # hip edge shading
                    c = 2
                elif x < cx - half * 0.55 and c == 3 and (x + y) % 3 == 0:
                    c = 4                                     # sun from the left
                elif x > cx + half * 0.55 and c in (3, 4) and (x + y) % 2 == 0:
                    c = 2 if c == 3 else 3
                p.set(x, y, c)
    # ridge cap with crossed sticks at both ends
    x0, x1 = int(round(cx - ridge_half)), int(round(cx + ridge_half))
    p.rect(x0, 2, x1, 4, 10)
    p.rect(x0 + 1, 2, x1 - 1, 2, 11)
    for k in range(4):
        p.set(x0 - 1 - k, 1 - k + 2, 10)
        p.set(x0 + 1 + k, 1 - k + 2, 10)
        p.set(x1 + 1 + k, 1 - k + 2, 10)
        p.set(x1 - 1 - k, 1 - k + 2, 10)
    # fringe under the eaves
    for x in range(w):
        drop = 1 + (rng.random() < 0.5) + ((x * 5) % 7 == 0)
        for y in range(eave_y + 1, eave_y + 1 + drop):
            p.set(x, y, 2 if y > eave_y + 1 else 3)
        p.set(x, eave_y, 5 if x % 4 == 1 else 4)
    # --- walls (bamboo) ----------------------------------------------------------
    wall_y0, wall_y1 = eave_y + 2, 55
    for y in range(wall_y0, wall_y1 + 1):
        for x in range(5, w - 5):
            if p.get(x, y) in (2, 3) and y <= eave_y + 3:
                continue                                      # fringe hangs in front
            c = (6, 7, 8, 7)[(x - 5) % 4]
            if (y + (x - 5) // 4 * 3) % 9 == 0:
                c = 6                                         # bamboo knots
            if y <= wall_y0 + 1:
                c = 6 if c != 8 else 7                         # shadow under the roof
            p.set(x, y, c)
    for x in range(5, w - 5):                                 # beam along the floor
        p.set(x, wall_y1, 10)
    for x in (5, w - 6):                                      # corner posts
        p.rect(x, wall_y0, x, wall_y1, 10)
    # --- windows -------------------------------------------------------------------
    for wx0, wx1 in window_cols:
        p.rect(wx0, 40, wx1, 48, 10)
        p.rect(wx0 + 1, 41, wx1 - 1, 47, 9)
        mid = (wx0 + wx1) // 2
        p.rect(mid, 41, mid, 47, 11)
        p.rect(wx0 + 1, 44, wx1 - 1, 44, 11)
        p.set(wx0 + 2, 42, 13)                                # warm light inside
        # flower box
        p.rect(wx0 - 1, 49, wx1 + 1, 51, 11)
        p.rect(wx0 - 1, 51, wx1 + 1, 51, 10)
        for fx in range(wx0, wx1 + 1, 3):
            p.set(fx, 48, 15)
            p.set(fx + 1, 48, 14)
        for fx in range(wx0 + 1, wx1, 4):
            hibiscus(p, fx, 47)
    # --- door ----------------------------------------------------------------------
    dx0, dx1 = door_cols
    p.rect(dx0, 40, dx1, 57, 10)
    p.rect(dx0 + 2, 42, dx1 - 2, 57, 9)
    p.rect(dx0 + 1, 39, dx1 - 1, 39, 10)
    for x in range(dx0 + 2, dx1 - 1, 2):                      # bead curtain
        for y in range(42, 52, 2):
            p.set(x, y, 11 if (x + y) % 4 else 13)
    p.set(dx1 + 2, 42, 13)                                    # lantern next to the door
    p.set(dx1 + 2, 43, 12)
    p.set(dx1 + 2, 41, 10)
    hibiscus(p, dx0 - 3, 44)
    p.set(dx0 - 3, 46, 14)
    p.set(dx0 - 4, 47, 15)
    # --- deck and stilts -----------------------------------------------------------
    for y in (56, 57, 58):
        for x in range(3, w - 3):
            c = 11 if y < 58 else 10
            if (x + (y - 56) * 5) % 9 == 0:
                c = 10
            p.set(x, y, c)
    for sx in [6, w // 2 + 8, w - 8] + ([w // 2 - 12] if w > 64 else []):
        if dx0 - 2 <= sx <= dx1 + 2:
            continue
        p.rect(sx, 59, sx + 2, 62, 10)
        p.rect(sx + 1, 59, sx + 1, 62, 11)
    # steps up to the door
    p.rect(dx0, 59, dx1, 60, 11)
    p.rect(dx0, 61, dx1, 61, 10)
    p.rect(dx0 + 1, 62, dx1 - 1, 62, 11)
    p.rect(dx0 + 1, 63, dx1 - 1, 63, 10)
    # palm leaf hanging over the right roof corner
    for i in range(10):
        p.set(w - 14 + i, 20 + i // 2, 15)
        p.set(w - 14 + i, 21 + i // 2, 14)
        if i % 2 == 0:
            p.set(w - 14 + i, 22 + i // 2, 14)
    p.outline(1)
    return p


def tile_of(p, tx, ty):
    return tuple(p.px[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))


def flips(t):
    rows = [t[i * 8:(i + 1) * 8] for i in range(8)]
    h = tuple(v for r in rows for v in r[::-1])
    v = tuple(v for r in rows[::-1] for v in r)
    hv = tuple(v for r in rows[::-1] for v in r[::-1])
    return {(t, 0), (h, 1), (v, 2), (hv, 3)}


def write_jasc(path, colors):
    with open(path, "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n16\n")
        for r, g, b in colors:
            f.write(f"{r} {g} {b}\n")


def main():
    hut = draw_hut(64, (17, 30), [(38, 51)], 1)
    long = draw_hut(80, (33, 46), [(12, 25), (54, 67)], 2)

    im = Image.open(os.path.join(TS, "tiles.png"))
    pal = im.getpalette()
    px = im.load()
    cols = im.size[0] // 8
    for i in range(TILE_FIRST, TILE_END):          # clear the reserved slots
        for y in range(8):
            for x in range(8):
                px[(i % cols) * 8 + x, (i // cols) * 8 + y] = 0

    lookup = {}
    nxt = [TILE_FIRST]

    def tile_entry(t, palno):
        if not any(t):
            return 0
        if t not in lookup:
            if nxt[0] >= TILE_END:
                raise SystemExit("island_huts: out of tile slots")
            i = nxt[0]
            nxt[0] += 1
            for y in range(8):
                for x in range(8):
                    px[(i % cols) * 8 + x, (i // cols) * 8 + y] = t[y * 8 + x]
            for ft, f in flips(t):
                lookup.setdefault(ft, (i, f))
        i, f = lookup[t]
        return (NUM_TILES_IN_PRIMARY + i) | (f << 10) | (palno << 12)

    metatiles, attrs = [], []

    def add(p, mw, door, palno):
        for my in range(4):
            for mx in range(mw):
                top = [tile_entry(tile_of(p, mx * 2 + dx, my * 2 + dy), palno) for dy in (0, 1) for dx in (0, 1)]
                bottom = [t | (pl << 12) for t, pl in SAND_BOTTOM]
                metatiles.append(bottom + top)
                layer = LAYER_NORMAL if my < 2 else LAYER_COVERED
                beh = MB_NON_ANIMATED_DOOR if (mx, my) == door else MB_NORMAL
                attrs.append(beh | (layer << 12))

    add(hut, 4, (1, 3), 11)
    add(hut, 4, (1, 3), 12)
    add(long, 5, (2, 3), 11)
    add(long, 5, (2, 3), 12)
    assert METATILE_FIRST + len(metatiles) == METATILE_END
    im.save(os.path.join(TS, "tiles.png"))

    mt_path = os.path.join(TS, "metatiles.bin")
    at_path = os.path.join(TS, "metatile_attributes.bin")
    mt = open(mt_path, "rb").read()[:METATILE_FIRST * 16]
    at = open(at_path, "rb").read()[:METATILE_FIRST * 2]
    mt += b"".join(struct.pack("<8H", *m) for m in metatiles)
    at += b"".join(struct.pack("<H", a) for a in attrs)
    open(mt_path, "wb").write(mt)
    open(at_path, "wb").write(at)
    write_jasc(os.path.join(TS, "palettes", "11.pal"), PAL_A)
    write_jasc(os.path.join(TS, "palettes", "12.pal"), PAL_B)

    # preview: both huts in both colour schemes on sand
    sand = (232, 216, 160)
    prev = Image.new("RGB", (64 + 80 + 24, 64 * 2 + 16), sand)
    for row, colors in enumerate((PAL_A, PAL_B)):
        for ox, p in ((4, hut), (84, long)):
            for y in range(64):
                for x in range(p.w):
                    c = p.px[y][x]
                    if c:
                        prev.putpixel((ox + x, 4 + row * 72 + y), colors[c])
    prev.resize((prev.width * 4, prev.height * 4), Image.NEAREST).save(os.path.join(ROOT, "docs", "haluna_island_huts.png"))
    print(f"island_huts: {nxt[0] - TILE_FIRST} tiles ({TILE_FIRST}..{nxt[0] - 1}), "
          f"metatiles {METATILE_FIRST}..{METATILE_END - 1}")


if __name__ == "__main__":
    main()
