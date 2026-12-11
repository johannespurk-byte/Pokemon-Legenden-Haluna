#!/usr/bin/env python3
"""
Professor Marino, in the shaded style of the Gen 3 character sprites.

Base: the original field-researcher professor of the base game (beard, open lab coat, shorts,
sandals), kept in tools/haluna_characters/marino_base/. On top of it Marino gets his own look:
tanned skin, dark wavy hair, a hibiscus shirt with blossoms under the coat, sand-coloured shorts
and teal sunglasses pushed up into his hair.

Writes
  - graphics/object_events/pics/people/prof_birch.png  (overworld, 9 frames 16x32, own palette)
  - graphics/birch_speech/birch.png                    (the 64x64 picture of the new-game speech)
  - docs/haluna_marino.png                             (preview: base | Marino)

Run from the repository root:  python3 tools/haluna_characters/marino.py
"""
import os

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "marino_base")
TEAL = (40, 168, 184)


def setpal(im, changes):
    p = im.getpalette()[:48]
    for i, c in changes.items():
        p[3 * i:3 * i + 3] = c
    im.putpalette(p + [0] * (768 - 48))


# ---------------------------------------------------------------- picture (64x64)
def portrait():
    im = Image.open(os.path.join(BASE, "birch.png")).copy()
    px = im.load()
    # free two indices: 7 (mid hair) and 4 (dark brown, nearly the same as 8) merge into 8
    for y in range(64):
        for x in range(64):
            if px[x, y] in (4, 7):
                px[x, y] = 8
    # the shirt is the grey/dark part between the coat lapels: 5 there becomes the light shirt tone (4),
    # 6 stays the dark shirt tone; 6 elsewhere (sandal straps, edges) moves to dark brown / outline
    for y in range(64):
        for x in range(64):
            in_shirt = 27 <= x <= 37 and 17 <= y <= 42
            if px[x, y] == 5 and in_shirt:
                px[x, y] = 4
            elif px[x, y] == 6 and not in_shirt:
                px[x, y] = 13 if y > 50 else 15
    setpal(im, {
        1: (246, 206, 164), 2: (222, 164, 116), 3: (182, 120, 80),    # tanned skin
        8: (84, 52, 38), 13: (46, 28, 20),                            # dark hair and beard
        4: (238, 88, 92), 6: (156, 36, 60),                           # hibiscus shirt
        11: (226, 196, 130), 12: (168, 136, 80),                      # sand shorts
        7: TEAL,
    })
    # blossoms on the shirt: a white centre with petals in the light shirt tone
    for cx, cy in ((31, 24), (34, 29), (30, 33), (34, 37), (33, 21)):
        if px[cx, cy] in (5, 6):
            px[cx, cy] = 14
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if px[cx + dx, cy + dy] == 6:
                    px[cx + dx, cy + dy] = 4
    # sunglasses pushed up into the hair, above the forehead
    for x in range(26, 39):
        if x == 32:
            px[x, 3] = 15           # bridge
            continue
        px[x, 2] = 15               # frame
        px[x, 3] = 7
        px[x, 4] = 15 if x in (26, 31, 33, 38) else 7
    px[27, 3] = px[34, 3] = 14      # glint
    return im


# ---------------------------------------------------------------- overworld (9 frames 16x32)
DOWN, UP, SIDE = (0, 3, 4), (1, 5, 6), (2, 7, 8)


def overworld():
    im = Image.open(os.path.join(BASE, "prof_birch.png")).copy()
    px = im.load()
    W = im.width
    # index 9 (mid shirt green, few pixels) becomes the sunglasses colour
    for y in range(32):
        for x in range(W):
            if px[x, y] == 9:
                px[x, y] = 8
    setpal(im, {
        1: (248, 204, 160), 2: (228, 168, 120), 3: (186, 120, 84),    # tanned skin
        8: (246, 96, 96), 10: (150, 32, 56),                          # hibiscus shirt
        11: (132, 86, 58), 12: (88, 54, 36), 13: (52, 30, 20),        # dark hair
        9: TEAL,
    })
    for f in DOWN + SIDE:
        x0 = f * 16
        skin = [(x, y) for y in range(11, 22) for x in range(x0, x0 + 16) if px[x, y] in (1, 2, 3)]
        if not skin:
            continue
        top = min(y for _, y in skin)
        xs = [x for x, y in skin if y == top]
        y = top - 1             # the hair row right above the forehead gets the sunglasses
        for x in range(min(xs) - 1, max(xs) + 2):
            if px[x, y] in (11, 12, 13):
                px[x, y] = 9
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
    base_ow = Image.open(os.path.join(BASE, "prof_birch.png"))
    base_pic = Image.open(os.path.join(BASE, "birch.png"))
    prev = Image.new("RGBA", (2 * 272 + 48 * 4 + 8, 272), (34, 40, 52, 255))
    for k, (o, p) in enumerate(((base_ow, base_pic), (ow, pic))):
        prev.alpha_composite(rgba(p, 4), (k * 272 + 8, 8))
        prev.alpha_composite(rgba(o.crop((0, 0, 48, 32)), 4), (2 * 272, 8 + k * 136))
    prev.convert("RGB").save(os.path.join(ROOT, "docs", "haluna_marino.png"))
    print("marino: overworld and picture drawn")


if __name__ == "__main__":
    main()
