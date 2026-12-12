#!/usr/bin/env python3
"""
Professor Marino, in the shaded style of the Gen 3 character sprites.

A lanky, laid-back island researcher: slim body, long face, sunglasses on the nose, short
dreadlocks, a goatee and a shirt in reggae colours under an open short-sleeved lab coat.

The bodies are slim figures of the base game, kept in tools/haluna_characters/marino_base/
(body.png for the 64x64 picture, body_ow.png for the overworld). The heads are drawn below.

Writes
  - graphics/object_events/pics/people/prof_birch.png  (overworld, 9 frames 16x32, own palette)
  - graphics/birch_speech/birch.png                    (the 64x64 picture of the new-game speech)
  - docs/haluna_marino.png                             (preview)

Run from the repository root:  python3 tools/haluna_characters/marino.py
"""
import os

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "marino_base")

SKIN = {1: (244, 204, 160), 2: (220, 162, 114), 3: (178, 116, 78)}
RED, YELLOW, GREEN = (222, 66, 62), (250, 204, 72), (52, 150, 86)


def setpal(im, changes):
    p = (im.getpalette() + [0] * 48)[:48]
    for i, c in changes.items():
        p[3 * i:3 * i + 3] = c
    im.putpalette(p + [0] * (768 - 48))


def stamp(px, rows, x0, y0):
    """draws a hex picture; '.' is left as it is"""
    for y, row in enumerate(rows.split()):
        for x, c in enumerate(row):
            if c != ".":
                px[x0 + x, y0 + y] = int(c, 16)


# ---------------------------------------------------------------- picture (64x64)
# 1-3 skin, 4 outline of skin, 8 dark lens, 9/E glint, C/D dreadlocks, F outline
HEAD = """
.....FF..FF.FF......
...FFDCFFDCFDCFFF...
.FFDCDDCFDDCFDDCDCF.
FDCFDDCFDDCDDCFFDDCF
FDFFDCDFDCDDFDCFFFDF
.FFDCDFDDFDDCFDCDFF.
.FDCDFDDF22FFDCFDDF.
FDCFDF2F11112FFDFDCF
FDFFDF11111122FDFFDF
.F.FDF11111112FDF.F.
..FDF344111443FDF...
.FDCFFFFFFFFFFFFDCF.
.FDF2F9E8F1F9EF3FDF.
FDCF2F988F1F98F3FDCF
FDFF2F888F1F88F3FFDF
.F.F32FFF12FFF23F.F.
...F321111322223F...
....F3211133423F....
....F3214444223F....
....F3211222233F....
.....F32DDDD23F.....
......F3DCCD3F......
.......FDCDDF.......
........FDDF........
"""


def join(s):
    return "\n".join(line.replace(" ", "") for line in s.strip().splitlines())


def portrait():
    src = Image.open(os.path.join(BASE, "body.png"))
    im = Image.new("P", (64, 64), 0)
    im.putpalette(src.getpalette())
    s, px = src.load(), im.load()
    # three rows of the legs make room for the long face and neck
    rows = [y for y in range(64) if y not in (44, 47, 51)]
    for y, sy in enumerate(rows, 3):
        for x in range(64):
            px[x, y] = s[x, sy]
    # head and cap of the base go, the turned-up collar (now from row 16) stays
    for y in range(22):
        for x in range(64):
            if y < 16 or px[x, y] not in (5, 6, 7, 9, 14):
                if y < 19 or 30 <= x <= 38:
                    px[x, y] = 0
    for y in range(3, 64):
        for x in range(64):
            v = px[x, y]
            if v == 6 and y >= 37 and x >= 22:       # the coat behind the legs, lighter than the trousers
                px[x, y] = 5
            if v == 7 and (x < 28 or y < 37):        # coat seams; the green index is for the shirt
                px[x, y] = 6
            if v == 7 and y >= 37:                   # light side of the trousers
                px[x, y] = 6
            if v == 4 and 38 <= y <= 46 and x < 28:  # the glove becomes a bare hand
                px[x, y] = 3 if y > 43 and x % 2 else 1 if y < 43 and x < 23 else 2
            if y > 55 and v in (11, 12, 13):         # sandals
                px[x, y] = {11: 12, 12: 12, 13: 13}[v]
            # shirt
            if v == 8 and 22 <= y <= 36 and 28 <= x <= 37:
                px[x, y] = (11, 11, 10, 10, 7, 7)[(y - 22) % 6]
    # neck
    for y in range(17, 25):
        for x in range(31, 37):
            if y < 22 or px[x, y] in (1, 2, 3, 4):
                px[x, y] = 3 if y < 22 or x > 33 else 2
    # short sleeves over the bare arms
    for y in range(22, 30):
        for x in range(64):
            if px[x, y] in (1, 2, 3, 4) and (x < 26 or x > 36):
                px[x, y] = {1: 14, 2: 9, 3: 5, 4: 6}[px[x, y]] if y < 29 else 6
    stamp(px, join(HEAD), 23, 0)
    setpal(im, {
        **SKIN, 4: (96, 58, 42),
        5: (168, 170, 192), 6: (96, 104, 138), 8: (46, 50, 78), 9: (218, 216, 240),
        7: GREEN, 10: YELLOW, 11: RED,
        12: (150, 96, 56), 13: (90, 54, 34),
    })
    return im


# ---------------------------------------------------------------- overworld (9 frames 16x32)
# 1-3 skin, 4 outline of skin, 7 lens, E glint, C/D dreadlocks, F outline
OW_DOWN = """
....FF.FF.FF....
...FDCFDCFDCF...
..FDCDFDDFDDCF..
.FDFDDCFDCDFDDF.
.FFDCDFDDFDCFFF.
FDCFDF1221FFDFCF
FDFDF111111FDFDF
.F.FFFFFFFFFF.F.
.FDFE7FFE7FFDF..
.FCF77F1F77FCF..
..F421131224F...
....43244234....
.....43DD34.....
......4DD4......
"""
OW_UP = """
....FF.FF.FF....
...FDCFDCFDCF...
..FDCDFDDFDDCF..
.FDFDDCFDCDFDDF.
.FFDCDFDDFDCFFF.
FDCFDDFDCDFDDFCF
FDFDCDFDDFDCDFDF
.FFDDFDCDFDDFFF.
.FDCDFDDFDCDFDF.
.FCFDFDCFDDFDCF.
..F.FDFDDFDF.F..
....FDFFDCFF....
.....F.FDF......
.......FF.......
"""
OW_SIDE = """
.....FF.FF......
...FFDCFDCFFF...
..FDCDFDDFDCDF..
..FDDFDCDFDDFDF.
..FFFFDDFDCDFFCF
...411FFDCDFDFDF
...4112FDDFDDFF.
..FFFFFFFDFDCDF.
..FE7F23FDFDDFF.
..4F7F212FDFCF..
...421123F.FDF..
...444123F..F...
....DD23F.......
....DDFF........
"""


def overworld():
    src = Image.open(os.path.join(BASE, "body_ow.png"))
    im = Image.new("P", (144, 32), 0)
    im.putpalette(src.getpalette())
    s, px = src.load(), im.load()
    for f in range(9):
        x0, walk = f * 16, int(f > 2)
        side = f in (2, 7, 8)
        # front and back: one column less on each side makes the body slim
        cols = list(range(16)) if side else [x for x in range(16) if x not in (4, 11)]
        for y in range(22 + walk, 32):
            for x, sx in enumerate(cols, 0 if side else 1):
                px[x0 + x, y] = s[x0 + sx, y]
                if px[x0 + x, y] in (8, 9, 10):      # tie of the base
                    px[x0 + x, y] = 5
        if f in (0, 3, 4):
            for i, c in enumerate((11, 8, 9)):
                for x in (6, 7, 8, 9) if i else (7, 8):
                    px[x0 + x, 23 + walk + i] = c
            for y in (26, 27):                       # trousers between the open coat
                for x in (6, 7, 8, 9):
                    px[x0 + x, y + walk] = 7
        elif side:
            for i, c in enumerate((11, 8, 9)):
                for x in (6, 7):
                    px[x0 + x, 23 + walk + i] = c
        head = OW_SIDE if side else OW_DOWN if f in (0, 3, 4) else OW_UP
        stamp(px, join(head), x0, 9 + walk)
    setpal(im, {
        **SKIN, 4: (112, 66, 46), 7: (58, 62, 92), 6: (176, 178, 204), 5: (226, 226, 242),
        11: RED, 8: YELLOW, 9: GREEN, 12: (158, 102, 60), 13: (92, 54, 34),
    })
    return im


def rgba(im, scale):
    out = im.convert("RGBA")
    p, src = out.load(), im.load()
    for y in range(im.height):
        for x in range(im.width):
            if not src[x, y]:
                p[x, y] = (0, 0, 0, 0)
    return out.resize((im.width * scale, im.height * scale), Image.NEAREST)


def main():
    ow = overworld()
    ow.save(os.path.join(ROOT, "graphics", "object_events", "pics", "people", "prof_birch.png"), bits=4)
    pic = portrait()
    pic.save(os.path.join(ROOT, "graphics", "birch_speech", "birch.png"), bits=4)   # 16-colour palette
    prev = Image.new("RGBA", (528 + 5 * 64 * 2 + 8, 528), (120, 176, 168, 255))
    prev.alpha_composite(rgba(pic, 8), (8, 8))
    prev.alpha_composite(rgba(ow.crop((0, 0, 48, 32)), 8), (544, 0))
    prev.alpha_composite(rgba(ow.crop((48, 0, 144, 32)), 6), (544, 300))
    prev.convert("RGB").save(os.path.join(ROOT, "docs", "haluna_marino.png"))
    print("marino: overworld and picture drawn")


if __name__ == "__main__":
    main()
