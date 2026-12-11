#!/usr/bin/env python3
"""
Pokemon Legenden Haluna - Professor Marino's beach lab as an island lab.

Builds the secondary tileset gTileset_HalunaLab (data/tilesets/secondary/haluna_lab, from the Emerald
lab tileset, which stays untouched) and the layout LAYOUT_HALUNA_LAB (13x13, from Birch's lab):

  - warm wooden planks instead of the tiled floor, a woven rug in front of the professor
  - a big coral-reef aquarium instead of the two bookshelves on the left
  - crates with shells, coral jars and coconuts instead of the cardboard boxes
  - a surfboard leaning in the corner, tiki mask and surfboard on the wall, hibiscus pots

Desks, computers, the bookcase in the corner and the machine stay: it is still a research lab.
New art uses palette 12, which the lab tileset leaves free. tools/haluna_map/build_maps.py puts
the Strandlabor on this layout (island_upgrade).

Run from the repository root:  python3 tools/haluna_ui/island_lab.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import island_interiors as ii  # noqa: E402
from island_huts import Pic  # noqa: E402
from island_interiors import (O, WD, W, BB, ST, CO, CL, HI, YE, LD, LF, LL, TQ, TL, WH,  # noqa: E402
                              MB_NORMAL, LAYER_COVERED, LAYER_NORMAL, grid, put, hibiscus_c)

ii.ART_PAL = 12          # palettes 6-11 belong to the lab tileset
W_, H_ = 13, 13
FLOOR = 0x202
WALL0, WALL1 = 0x208, 0x20A
SHADOW_FLOOR = {0x204, 0x222, 0x223, 0x233, 0x22A, 0x23D, 0x23E, 0x23F, 0x247, 0x24F}   # tiled floor with a furniture shadow


# ---------------------------------------------------------------- art ----
def planks(shadow=False):
    """16x16 warm wooden floor planks, staggered joints; shadow: darker at the top (under furniture)"""
    p = Pic(16, 16)
    for y in range(16):
        for x in range(16):
            row = y // 4
            c = BB if (x + row * 3) % 7 else ST
            if y % 4 == 3:
                c = W
            if (x + row * 8) % 16 == 0 and y % 4 != 3:
                c = W
            if shadow and y < 5:
                c = WD if c == W else W
            p.set(x, y, c)
    return p


def aquarium():
    """64x48 coral-reef aquarium in a wooden cabinet"""
    p = Pic(64, 48)
    p.rect(0, 0, 63, 47, WD)
    p.rect(0, 0, 63, 3, W)                        # lid
    p.rect(0, 1, 63, 1, BB)
    # water: light at the top, deeper below
    for y in range(5, 36):
        for x in range(3, 61):
            p.set(x, y, TL if y < 12 else TQ)
    for x in range(3, 61):                         # surface shimmer
        if x % 6 < 3:
            p.set(x, 5, WH)
    # sand
    for y in range(31, 36):
        for x in range(3, 61):
            if y > 32 or (x * 7) % 5 < 3:
                p.set(x, y, ST)
    # coral branches
    for bx, c, cl in ((10, CO, CL), (40, HI, CL), (52, CO, YE)):
        for i in range(10):
            p.set(bx, 32 - i, c)
            if i in (3, 6):
                for k in range(1, 4):
                    p.set(bx - k, 32 - i - k, c)
                    p.set(bx + k, 32 - i - k + 1, c)
        p.set(bx, 22, cl)
    # seaweed
    for sx in (20, 29, 33):
        for i in range(14):
            p.set(sx + (1 if (i // 3) % 2 else 0), 32 - i, LF if i % 2 else LL)
    # fish
    for fx, fy, c in ((24, 12, YE), (44, 9, CO), (14, 18, YE), (50, 19, WH)):
        p.rect(fx, fy, fx + 4, fy + 2, c)
        p.set(fx + 5, fy, c)
        p.set(fx + 5, fy + 2, c)
        p.set(fx + 1, fy + 1, O)
    # bubbles
    for bx, by in ((36, 8), (37, 13), (35, 18), (8, 10)):
        p.set(bx, by, WH)
    # glass frame and cabinet
    p.rect(2, 4, 61, 4, O)
    p.rect(2, 36, 61, 36, O)
    p.rect(2, 4, 2, 36, O)
    p.rect(61, 4, 61, 36, O)
    p.rect(0, 37, 63, 38, W)
    for x in range(4, 60, 14):                     # cabinet doors
        p.rect(x, 40, x + 11, 45, W)
        p.set(x + 10, 42, YE)
    p.outline(O)
    return p


def specimen_crates():
    """32x32: a crate with shells and a coral jar, a crate with coconuts"""
    p = Pic(32, 32)
    for bx in (1, 16):
        p.rect(bx, 14, bx + 14, 30, W)
        for y in (19, 25):
            p.rect(bx, y, bx + 14, y, WD)
        p.rect(bx, 14, bx, 30, WD)
        p.rect(bx + 14, 14, bx + 14, 30, WD)
        p.rect(bx, 30, bx + 14, 30, WD)
    # shells on the left crate
    for k, c in enumerate((CL, WH, CL)):
        cx = 4 + k * 4
        p.rect(cx - 1, 10, cx + 1, 13, c)
        p.set(cx, 9, c)
        p.set(cx, 11, CO)
    # glass jar with a coral twig
    p.rect(9, 2, 14, 13, TL)
    p.rect(9, 1, 14, 1, WD)
    p.set(11, 10, CO)
    p.set(12, 8, CO)
    p.set(11, 7, CO)
    p.set(12, 5, CO)
    p.set(10, 6, CO)
    p.set(9, 3, WH)
    # coconuts on the right crate
    for cx, cy in ((20, 11), (25, 11), (22, 7), (28, 10)):
        for y in range(cy - 2, cy + 3):
            for x in range(cx - 2, cx + 3):
                if (x - cx) ** 2 + (y - cy) ** 2 <= 5:
                    p.set(x, y, WD)
        p.set(cx - 1, cy - 1, W)
    p.outline(O)
    return p


def surfboard_stand():
    """16x32 surfboard leaning against the wall"""
    p = Pic(16, 32)
    for y in range(1, 31):
        half = 4 if 7 < y < 25 else (3 if 3 < y < 28 else 2)
        cx = 8
        for x in range(cx - half, cx + half):
            p.set(x, y, YE)
        p.set(cx - 1, y, WH)
    for y in (11, 12, 19, 20):
        for x in range(2, 14):
            if p.get(x, y):
                p.set(x, y, CO)
    hibiscus_c(p, 8, 15)
    p.outline(O)
    return p


def pot():
    return ii.flower_pot()


# ------------------------------------------------------------- layout ----
def build():
    m = ii.read_layout("LittlerootTown_ProfessorBirchsLab", W_, H_)
    ts = ii.Tileset("lab", "haluna_lab")
    # metatiles that leave the room: bookshelves on the left, cardboard boxes
    drop = {0x224, 0x225, 0x236, 0x237, 0x22C, 0x22D, 0x234, 0x235, 0x229, 0x231}
    keep = {v & 0x3FF for row in m for v in row} - drop
    keep |= {FLOOR, WALL0, WALL1}
    ts.reserve(keep)

    plank = ts.add_art(planks(), [[FLOOR]], [[MB_NORMAL]], [[LAYER_COVERED]])[0][0]
    shade = ts.add_art(planks(True), [[FLOOR]], [[MB_NORMAL]], [[LAYER_COVERED]])[0][0]
    aqua = ts.add_art(aquarium(), grid(4, 3, FLOOR), grid(4, 3, MB_NORMAL), grid(4, 3, LAYER_COVERED))
    crates = ts.add_art(specimen_crates(), grid(2, 2, FLOOR), grid(2, 2, MB_NORMAL),
                        [[LAYER_NORMAL] * 2, [LAYER_COVERED] * 2])
    board = ts.add_art(surfboard_stand(), [[FLOOR], [FLOOR]], [[MB_NORMAL], [MB_NORMAL]],
                       [[LAYER_NORMAL], [LAYER_COVERED]])
    deco = ts.add_art(ii.wall_decor(), [[WALL0, WALL0], [WALL1, WALL1]], grid(2, 2, MB_NORMAL), grid(2, 2, LAYER_COVERED))
    flowers = ts.add_art(pot(), [[FLOOR]], [[MB_NORMAL]], [[LAYER_COVERED]])
    rug = ts.add_art(ii.rug(), grid(4, 3, FLOOR), grid(4, 3, MB_NORMAL), grid(4, 3, LAYER_COVERED))

    # wooden floor everywhere the tiled floor was
    for y in range(H_):
        for x in range(W_):
            if m[y][x] & 0x3FF == FLOOR:
                m[y][x] = plank | (m[y][x] & 0xC00)
            elif m[y][x] & 0x3FF in SHADOW_FLOOR:
                m[y][x] = shade | (m[y][x] & 0xC00)
    put(m, 0, 5, aqua)                 # aquarium instead of the two bookshelves
    put(m, 9, 3, crates)               # specimen crates instead of the cardboard boxes
    put(m, 12, 10, board)              # surfboard in the corner instead of the box
    put(m, 11, 0, deco)                # tiki mask and surfboard on the wall
    put(m, 5, 6, rug, collide=False)   # woven rug in front of the professor
    # hibiscus pots, also instead of the three potted plants of the old lab
    m[1][2] = WALL1 | 0xC00
    m[11][3] = plank
    m[8][12] = shade
    for x, y in ((0, 4), (12, 4), (2, 2), (3, 12), (12, 9)):
        put(m, x, y, flowers)
    ii.write_layout("HalunaLab", m, "LittlerootTown_ProfessorBirchsLab")
    ii.register_layout("LAYOUT_HALUNA_LAB", "HalunaLab", W_, H_, "gTileset_HalunaLab", "LittlerootTown_ProfessorBirchsLab")
    ts.save({ii.ART_PAL: ii.PAL})


def register_tileset():
    """gTileset_HalunaLab next to gTileset_HalunaCenter in the C sources (once)"""
    root = ii.ROOT
    edits = [
        ("include/tilesets.h", "extern const struct Tileset gTileset_HalunaCenter;\n",
         "extern const struct Tileset gTileset_HalunaLab;\n"),
        ("src/data/tilesets/metatiles.h",
         'const u16 gMetatiles_HalunaCenter[] = INCBIN_U16("data/tilesets/secondary/haluna_center/metatiles.bin");\n',
         'const u16 gMetatiles_HalunaLab[] = INCBIN_U16("data/tilesets/secondary/haluna_lab/metatiles.bin");\n'
         'const u16 gMetatileAttributes_HalunaLab[] = INCBIN_U16("data/tilesets/secondary/haluna_lab/metatile_attributes.bin");\n'),
        ("src/data/tilesets/graphics.h",
         'const u32 gTilesetTiles_HalunaCenter[] = INCGFX_U32("data/tilesets/secondary/haluna_center/tiles.png", ".4bpp.fastSmol");\n',
         'const u32 gTilesetTiles_HalunaLab[] = INCGFX_U32("data/tilesets/secondary/haluna_lab/tiles.png", ".4bpp.fastSmol");\n\n'
         'const u16 gTilesetPalettes_HalunaLab[][16] =\n{\n'
         + "".join(f'    INCGFX_U16("data/tilesets/secondary/haluna_lab/palettes/{i:02d}.pal", ".gbapal"),\n' for i in range(16))
         + "};\n\n"),
        ("src/data/tilesets/headers.h", "const struct Tileset gTileset_HalunaCenter =\n",
         "const struct Tileset gTileset_HalunaLab =\n{\n    .isCompressed = TRUE,\n    .isSecondary = TRUE,\n"
         "    .tiles = gTilesetTiles_HalunaLab,\n    .palettes = gTilesetPalettes_HalunaLab,\n"
         "    .metatiles = gMetatiles_HalunaLab,\n    .metatileAttributes = gMetatileAttributes_HalunaLab,\n"
         "    .callback = NULL,\n};\n\n"),
    ]
    for f, anchor, new in edits:
        p = os.path.join(root, f)
        s = open(p, encoding="utf-8").read()
        if "HalunaLab" in s:
            continue
        assert s.count(anchor) == 1, (f, anchor)
        s = s.replace(anchor, new + anchor)
        open(p, "w", encoding="utf-8").write(s)


def main():
    build()
    register_tileset()
    sys.path.insert(0, os.path.join(ii.ROOT, "tools", "haluna_map"))
    from preview import render
    render("HalunaLab", os.path.join(ii.ROOT, "docs", "haluna_lab.png"), 3)
    print("island_lab: tileset haluna_lab, layout HalunaLab")


if __name__ == "__main__":
    main()
