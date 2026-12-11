#!/usr/bin/env python3
"""
Team Ebbe overworld sprites in the shaded Gen 3 style.

Base: the original villain-team sprites of the base game (kept in tools/haluna_characters/ebbe_base/).
Team Ebbe colours: dark petrol like wet mud flats at low tide, amber like dry sand, tanned skin.
The white team emblem on the bandanas becomes an amber one.

Each sheet carries its own 16-colour palette (OBJ_EVENT_PAL_TAG_HALUNA_EBBE_M/_F, _MARINA, _GRAUWAL
read the palette straight from the PNG).

Run from the repository root:  python3 tools/haluna_characters/ebbe.py
"""
import os

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ebbe_base")
PEOPLE = os.path.join(ROOT, "graphics", "object_events", "pics", "people")

TAN = {1: (250, 208, 166), 2: (230, 170, 122), 3: (188, 122, 86), 4: (112, 62, 48)}
PALE = {1: (255, 222, 192), 2: (246, 192, 150), 3: (214, 142, 108), 4: (120, 66, 56)}
PETROL = [(84, 138, 150), (44, 78, 92), (14, 26, 36)]
AMBER = [(248, 192, 80), (206, 132, 40), (112, 64, 20)]

# sheet -> (base file, palette changes, emblem index or None)
SHEETS = {
    "team_aqua/aqua_member_m": ("aqua_member_m.png", {
        **TAN, 5: PETROL[0], 6: PETROL[1], 7: PETROL[2],
        8: AMBER[0], 9: AMBER[1], 10: AMBER[2],
        11: (232, 176, 72), 12: (62, 92, 104), 13: (30, 44, 54)}, 8),
    "team_aqua/aqua_member_f": ("aqua_member_f.png", {
        **PALE, 5: PETROL[0], 6: PETROL[1], 7: PETROL[2],
        8: (124, 92, 72), 9: (82, 56, 44), 10: (44, 28, 24),       # dark brown hair
        11: (232, 176, 72), 12: (62, 92, 104), 13: (30, 44, 54)}, 11),
    "team_magma/magma_member_f": ("magma_member_f.png", {           # Marina
        **PALE, 5: AMBER[0], 6: AMBER[1], 7: AMBER[2],
        8: PETROL[0], 9: PETROL[1], 10: PETROL[2],
        11: (104, 210, 190), 12: (44, 150, 140), 13: (16, 66, 70)}, None),
    "team_aqua/archie": ("archie.png", {                             # Kapitän Grauwal
        **TAN, 5: (214, 218, 222), 6: (158, 164, 172), 7: (96, 100, 110),
        8: (70, 108, 122), 9: (36, 62, 76), 10: (12, 20, 28),
        11: AMBER[0], 12: AMBER[1], 13: AMBER[2]}, 11),
}


def build(sheet, base, changes, emblem):
    im = Image.open(os.path.join(BASE, base)).copy()
    px = im.load()
    if emblem is not None:
        # the white emblem on the bandana (white pixels in the head, above the eyes) turns amber
        bandana = {5, 6, 7, 8, 9, 10}
        for f in range(im.width // 16):
            changed = True
            while changed:          # grow from the bandana into the whole white emblem
                changed = False
                for y in range(8, 18):
                    for x in range(f * 16, f * 16 + 16):
                        if px[x, y] == 14 and any(px[x + dx, y + dy] in bandana | {emblem}
                                                  for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                                  if f * 16 <= x + dx < f * 16 + 16 and 0 <= y + dy < 32):
                            px[x, y] = emblem
                            changed = True
    p = im.getpalette()[:48]
    for i, c in changes.items():
        p[3 * i:3 * i + 3] = c
    im.putpalette(p + [0] * (768 - 48))
    im.save(os.path.join(PEOPLE, sheet + ".png"), bits=4)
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
    prev = Image.new("RGBA", (2 * 9 * 16 * 3 + 24, len(SHEETS) * 100), (34, 40, 52, 255))
    for k, (sheet, (base, changes, emblem)) in enumerate(SHEETS.items()):
        new = build(sheet, base, changes, emblem)
        prev.alpha_composite(rgba(Image.open(os.path.join(BASE, base)), 3), (0, k * 100))
        prev.alpha_composite(rgba(new, 3), (9 * 16 * 3 + 24, k * 100))
    prev.convert("RGB").save(os.path.join(ROOT, "docs", "haluna_ebbe.png"))
    print("ebbe: %d sheets" % len(SHEETS))


if __name__ == "__main__":
    main()
