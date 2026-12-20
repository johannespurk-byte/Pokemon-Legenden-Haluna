#!/usr/bin/env python3
"""
Pokemon Legenden Haluna - the island look of the Pokemon Centers and Marts, seen from outside.

Both are stilt houses (4x4 metatiles, door at local (1, 3)): a painted palm roof with a straw
eave, bamboo walls, a wooden deck with flowers and a glass sliding door. The Center has the red
roof, the Mart the blue one (same tiles, palette 1 or 0), so both are still easy to recognise.

Everything lives in the PRIMARY tileset gTileset_General with its normal palettes 0, 1, 2 and 5:
  - every town can use the buildings, whatever its secondary tileset is
  - tools/haluna_map/seams.py only touches secondary metatiles, so it can't break them any more
Writes:
  data/tilesets/primary/general/tiles.png                     only tile slots no tileset used (FREE_TILES)
  data/tilesets/primary/general/metatiles.bin, metatile_attributes.bin
        the old building ids (grass around them) and SAND_IDS (sand around them)
  graphics/door_anims/poke_center.png, poke_mart.png          the opening door (palette 5 in src/field_door.c)
  docs/haluna_center_mart_outside.png                         preview
tools/haluna_map/build_maps.py places them with center() and mart() from this file.

Run from the repository root:  python3 tools/haluna_ui/island_shops.py
"""
import os
import struct

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TS = os.path.join(ROOT, "data", "tilesets", "primary", "general")

# slots that no metatile of General or of any tileset used together with it refers to
# (467 and 469 are free too, but the sand water animation overwrites them)
FREE_TILES = [15, 26, 31, 42, 58, 167, 168, 169, 183, 186, 197, 219, 220, 221, 235, 237, 258, 290, 306, 315,
              322, 331, 338, 346, 348, 349, 362, 364, 365, 370, 378, 380, 381, 394, 397, 409, 413, 422, 423,
              425, 427, 428, 429, 490, 491, 492, 493, 494, 495, 502, 503, 504, 505, 506, 507]

CENTER_IDS = [[0x48, 0x49, 0x4A, 0x4B], [0x50, 0x51, 0x52, 0x53], [0x58, 0x59, 0x5A, 0x5B], [0x60, 0x61, 0x62, 0x63]]
# 0x29 was used twice and 0x60 was shared with the Center: the Mart gets unused ids there
MART_IDS = [[0x28, 0x29, 0x2E, 0x2B], [0x30, 0x31, 0x32, 0x33], [0x38, 0x39, 0x3A, 0x3B], [0x2F, 0x41, 0x42, 0x43]]
# metatiles that no layout used: the cells around which the ground is visible, on sand
EDGE = [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (3, 1), (0, 2), (3, 2), (0, 3), (3, 3)]
SAND_FREE = [0x5C, 0x7E, 0x7F, 0x97, 0x9D, 0x9E, 0xA5, 0xA6, 0xAD, 0xAE,
             0xB5, 0xB7, 0xBD, 0xCD, 0xD7, 0xDE, 0xE3, 0xE4, 0xE5, 0xE6]
CENTER_SAND = dict(zip(EDGE, SAND_FREE[:10]))
MART_SAND = dict(zip(EDGE, SAND_FREE[10:]))

GRASS_GROUND = [(2, 2), (3, 2), (3, 2), (2, 2)]
SAND_GROUND = [(0x108, 5), (0x118, 5), (0x118, 5), (0x108, 5)]
DOOR = (1, 3)
MB_DOOR = 0x69
COVERED = 1
ROOF = "roof"                        # palette 1 (Center) or 0 (Mart)

FONT = {"P": ("110", "101", "110", "100", "100"), "C": ("011", "100", "100", "100", "011"),
        "M": ("10001", "11011", "10101", "10001", "10001"), "A": ("010", "101", "111", "101", "101"),
        "R": ("110", "101", "110", "101", "101"), "T": ("111", "010", "010", "010", "010"), ".": ("0", "0", "0", "0", "1")}


def _blocks(center, sand):
    ids = [list(r) for r in (CENTER_IDS if center else MART_IDS)]
    if sand:
        for (x, y), v in (CENTER_SAND if center else MART_SAND).items():
            ids[y][x] = v
    # as in the old buildings: you can walk behind the top row, the door opens by its behavior
    return [[blk | ((0 if y == 0 else 1) << 10) | ((3 if y == 0 else 0) << 12) for blk in r] for y, r in enumerate(ids)]


def center(sand=False):
    """4x4 map blocks of the Pokemon Center, door at (1, 3)."""
    return _blocks(True, sand)


def mart(sand=False):
    return _blocks(False, sand)


def draw(is_center, opening=0):
    """64x64 colour indices. The palette belongs to the 8x8 cell, see cell_palette()."""
    px = [[0] * 64 for _ in range(64)]

    def put(x, y, c):
        if 0 <= x < 64 and 0 <= y < 64:
            px[y][x] = c

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                put(x, y, c)

    def thatch(x, y, top, ramp, half):
        """palm leaves in overlapping rows; mirrored left and right"""
        d = min(x, 63 - x)
        row, line = (y - top) // 5, (y - top) % 5
        light, mid, dark, deep = ramp
        c = mid
        if line == 0:
            c = light
        elif line == 4:
            c = deep if (d + row * 2) % 4 else dark
        elif (d + row * 2) % 4 == 0:
            c = dark
        elif line == 1 and (d + row) % 3 == 0:
            c = light
        if abs(x - 31.5) > half - 2:
            c = dark if c != deep else deep
        return c

    # --- painted palm roof, y 2..23 ------------------------------------------------
    for y in range(4, 24):
        half = 17 + (y - 4) * 12 / 19
        for x in range(64):
            a = abs(x - 31.5)
            if a < half:
                put(x, y, thatch(x, y, 4, (11, 12, 13, 14), half))
            elif a < half + 1:
                put(x, y, 7)
    rect(14, 2, 49, 4, 13)                           # ridge pole with its crossed ends
    rect(15, 2, 48, 2, 11)
    rect(14, 1, 49, 1, 7)
    for x in range(14, 50):
        put(x, 5, 14)
    for k in range(4):
        for s in (13 - k, 50 + k):
            put(s, 3 - k, 13)
            put(s, 4 - k, 7)
        put(12 - k, 3 - k, 7)
        put(51 + k, 3 - k, 7)
    # --- straw eave, y 24..41 ----------------------------------------------------------
    for y in range(24, 40):
        half = min(32, 29 + (y - 24) * 4 / 10)
        for x in range(64):
            a = abs(x - 31.5)
            if a < half:
                put(x, y, thatch(x, y, 24, (11, 12, 13, 14), half) if y > 24 else 6)
    for y in range(25, 40):
        for x in (0, 1, 2, 3, 60, 61, 62, 63):
            a, half = abs(x - 31.5), min(32, 29 + (y - 24) * 4 / 10)
            if half - 1 <= a < half:
                put(x, y, 7)
    # --- walls ------------------------------------------------------------------------------
    for y in range(40, 56):
        for x in range(3, 61):
            d = min(x, 63 - x)
            c = (13, 12, 11, 12)[d % 4]
            if (y + d // 4 * 5) % 8 == 3:
                c = 14
            if y < 43:
                c = 14 if y < 42 else 13             # shadow below the eave
            put(x, y, c)
    for x in (3, 4, 59, 60):
        rect(x, 40, x, 55, 7 if x in (3, 60) else 14)
    for x in range(64):                               # fringe of the straw
        d = min(x, 63 - x)
        rect(x, 40, x, 40 + (d * 3 % 4 == 1) + (d % 3 == 0), 14 if d % 2 else 13)
        put(x, 39, 6 if d % 4 == 2 else 14)
    # window on the left (palette 5 in row 5)
    rect(7, 42, 15, 47, 7)
    rect(8, 43, 14, 47, 10)
    rect(8, 43, 14, 43, 4)
    for k in range(4):
        put(9 + k, 47 - k, 9)
        put(10 + k, 47 - k, 1)
    # --- deck with flowers (palette 2, rows 6 and 7) --------------------------------------------
    for x in list(range(0, 16)) + list(range(56, 64)):
        for y in range(48, 56):
            if x in range(3, 61):
                put(x, y, (7, 5, 9, 5)[min(x, 63 - x) % 4] if y < 55 else 6)
    for x in (3, 60):
        rect(x, 48, x, 55, 8)

    def bush(x0, x1, blossoms):
        for x in range(x0, x1 + 1):
            top = 49 + (x * 5 % 3)
            for y in range(top, 56):
                put(x, y, (2, 1, 3, 2, 3)[(x * 2 + y * 3) % 5])
            put(x, top, 3)
            put(x, 55, 4)
        for bx, by in blossoms:
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                put(bx + dx, by + dy, 11 if dy == 1 else 10)
            put(bx, by, 9)
    bush(1, 14, [(4, 52), (9, 51), (12, 54)])
    bush(57, 62, [(59, 52)])
    for x in list(range(0, 16)) + list(range(32, 64)):
        for y, c in ((56, 8), (57, 9), (58, 5), (59, 7), (60, 8)):
            put(x, y, c)
        if x % 8 == 5:
            rect(x, 57, x, 59, 8)
        if 8 <= x <= 55:
            rect(x, 61, x, 63, 8)
        elif 2 <= x <= 61:
            put(x, 61, 8)
            put(x, 62, 8)
    for x in (4, 12, 36, 44, 52, 60):
        rect(x - 1, 61, x, 62, 7)
        put(x - 1, 62, 6)
    for y in range(57, 60):
        put(0, y, 8)
        put(63, y, 8)
    # --- sliding door (palette 5) -----------------------------------------------------------------
    rect(16, 42, 31, 63, 7)
    rect(17, 43, 30, 63, 12)
    rect(17, 43, 30, 43, 11)
    rect(19, 46, 28, 60, 8)
    rect(18, 45, 29, 45, 14)
    if opening:
        rect(19, 50, 28, 60, 13)                      # the bright room behind
        rect(19, 47, 28, 49, 14)
        rect(19, 46, 28, 46, 8)
    shift = (0, 1, 3, 5)[opening]
    for x in range(19, 29):
        left = x <= 23
        src = x + shift if left else x - shift
        if (left and src > 23) or (not left and src < 24):
            continue
        for y in range(46, 61):
            c = 10
            if src in (23, 24):
                c = 3 if src == 24 else 4
            elif y in (46, 60) or src in (19, 28):
                c = 4
            elif (src + y) % 9 in (0, 1):
                c = 9 if (src + y) % 9 else 1
            put(x, y, c)
    rect(17, 61, 30, 61, 11)
    rect(17, 62, 30, 62, 13)
    rect(16, 63, 31, 63, 7)
    # --- name board (palette 1) ---------------------------------------------------------------------
    rect(32, 40, 55, 55, 7)                           # fills its cells: no wall in palette 1 needed
    rect(33, 42, 54, 54, 14 if is_center else 10)
    rect(33, 42, 54, 42, 12 if is_center else 9)
    rect(34, 43, 53, 53, 7)
    rect(35, 44, 52, 52, 1)
    rect(35, 51, 52, 52, 2)
    text = "P.C" if is_center else "MART"
    w = sum(len(FONT[ch][0]) for ch in text) + len(text) - 1
    x = 35 + (18 - w) // 2
    for ch in text:
        for dy, r in enumerate(FONT[ch]):
            for dx, v in enumerate(r):
                if v == "1":
                    put(x + dx, 46 + dy, 14 if is_center else 8)
        x += len(FONT[ch][0]) + 1
    # --- emblem on the roof (roof palette) ------------------------------------------------------------
    for y in range(8, 24):
        for x in range(24, 40):
            r = ((x - 31.5) ** 2 + (y - 15.5) ** 2) ** 0.5
            if r > 7.9:
                continue
            d = min(x, 63 - x) - 24                  # 0..7 from the rim to the middle
            c = 1
            if r > 6.9:
                c = 7
            elif is_center:
                if r < 1.5:
                    c = 1
                elif r < 2.8 or y in (15, 16):
                    c = 7
                elif y < 15:
                    c = 14 if r > 5.5 else 13
                elif r > 5.5:
                    c = 3
            else:                                     # a shopping basket
                if r > 5.9:
                    c = 3
                if y == 14 and d >= 2:
                    c = 7                             # rim
                elif 15 <= y <= 18 and d >= 3:
                    c = 7 if d == 3 else (12 if (d + y) % 2 else 14)
                elif y == 19 and d >= 4:
                    c = 7
                elif (y in (12, 13) and d == 4) or (y == 11 and d == 5) or (y == 10 and d >= 6):
                    c = 7                             # handle
            put(x, y, c)
    return px


def cell_palette(tx, ty, is_center):
    if ty < 3:
        return 1 if is_center else 0
    if 2 <= tx <= 3 or ty < 5:
        return 5
    if 4 <= tx <= 6 and ty < 7:
        return 1
    return 5 if ty == 5 else 2


def cell(px, tx, ty):
    return tuple(px[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))


def flips(t):
    rows = [t[i * 8:i * 8 + 8] for i in range(8)]
    return [(t, 0), (tuple(v for r in rows for v in r[::-1]), 1), (tuple(v for r in rows[::-1] for v in r), 2),
            (tuple(v for r in rows[::-1] for v in r[::-1]), 3)]


def main():
    im = Image.open(os.path.join(TS, "tiles.png"))
    img = im.load()
    cols = im.width // 8
    lookup, free = {}, list(FREE_TILES)

    def entry(t, pal):
        if not any(t):
            return 0
        if t not in lookup:
            if not free:
                raise SystemExit("island_shops: out of tile slots")
            i = free.pop(0)
            for y in range(8):
                for x in range(8):
                    img[(i % cols) * 8 + x, (i // cols) * 8 + y] = t[y * 8 + x]
            for ft, f in flips(t):
                lookup.setdefault(ft, (i, f))
        i, f = lookup[t]
        return i | (f << 10) | (pal << 12)

    mt_path, at_path = os.path.join(TS, "metatiles.bin"), os.path.join(TS, "metatile_attributes.bin")
    mt, at = bytearray(open(mt_path, "rb").read()), bytearray(open(at_path, "rb").read())

    def write(mid, entries, attr):
        struct.pack_into("<8H", mt, mid * 16, *entries)
        struct.pack_into("<H", at, mid * 2, attr)

    for is_center, ids, sand in ((True, CENTER_IDS, CENTER_SAND), (False, MART_IDS, MART_SAND)):
        px = draw(is_center)
        for my in range(4):
            for mx in range(4):
                cells = [(mx * 2 + dx, my * 2 + dy) for dy in (0, 1) for dx in (0, 1)]
                tiles = [cell(px, *c) for c in cells]
                top = [entry(t, cell_palette(*c, is_center)) for t, c in zip(tiles, cells)]
                attr = (COVERED << 12 if my == 3 else 0) | (MB_DOOR if (mx, my) == DOOR else 0)
                solid = all(all(t) for t in tiles)
                assert solid == ((mx, my) not in EDGE), (is_center, mx, my)
                if solid:
                    # the upper rows also go into the top layer, or fog would drift over the middle only
                    write(ids[my][mx], top + (top if my < 3 else [0] * 4), attr)
                else:
                    write(ids[my][mx], [t | (p << 12) for t, p in GRASS_GROUND] + top, attr)
                    write(sand[(mx, my)], [t | (p << 12) for t, p in SAND_GROUND] + top, attr)
        name = os.path.join(ROOT, "graphics", "door_anims", "poke_center.png" if is_center else "poke_mart.png")
        old = Image.open(name)
        new = Image.new("P", (16, 96))
        new.putpalette(old.getpalette())
        for f in range(3):
            p = draw(is_center, f + 1)
            for y in range(32):
                for x in range(16):
                    new.putpixel((x, f * 32 + y), p[32 + y][16 + x])
        new.save(name, bits=4)
    im.save(os.path.join(TS, "tiles.png"), bits=4)
    open(mt_path, "wb").write(mt)
    open(at_path, "wb").write(at)

    pals = {i: [tuple(map(int, l.split())) for l in open(os.path.join(TS, "palettes", f"{i:02d}.pal")).read().split("\n")[3:19]]
            for i in (0, 1, 2, 5)}
    prev = Image.new("RGB", (160, 160), (115, 197, 164))
    for row, colour in enumerate(((115, 197, 164), (222, 205, 131))):
        prev.paste(colour, (0, row * 80, 160, row * 80 + 80))
        for col in (0, 1):
            px = draw(col == 0, row * 3)
            for y in range(64):
                for x in range(64):
                    if px[y][x]:
                        prev.putpixel((8 + col * 80 + x, 8 + row * 80 + y), pals[cell_palette(x // 8, y // 8, col == 0)][px[y][x]])
    prev.resize((960, 960), Image.NEAREST).save(os.path.join(ROOT, "docs", "haluna_center_mart_outside.png"))
    print(f"island_shops: {len(FREE_TILES) - len(free)} tiles used, {len(free)} slots left")


if __name__ == "__main__":
    main()
