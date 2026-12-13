#!/usr/bin/env python3
"""
Team Ebbe in the shaded Gen 3 style: battle pictures and overworld sprites.

Team Ebbe works on the mud flats at low tide, so the crew dresses for it:
  - grunts (m/f):    amber sou'wester with the petrol sign of the team, petrol waders with amber straps,
                     cream shirt, rubber boots; he carries a salt box, she has brown hair
  - Admin Marina:    diver with long turquoise hair, goggles, wetsuit and amber life jacket
  - Captain Grauwal: old sea captain, petrol cap with amber badge, grey full beard, striped shirt
                     under a long coat
  - Captain Brack:   the renegade: storm-grey suit, amber bandana, eye patch, lightning sign

Poses come from figures of the base game (tools/haluna_characters/ebbe_base/: pic_*.png for the
battle pictures, the others for the overworld); heads, hats and clothes are drawn below.

Writes graphics/trainers/front_pics/{aqua_grunt_m,aqua_grunt_f,aqua_admin_f,aqua_leader_archie,
aqua_admin_m}.png, the overworld sheets in graphics/object_events/pics/people/team_*/ (each with
its own 16-colour palette) and docs/haluna_ebbe.png.

Run from the repository root:  python3 tools/haluna_characters/ebbe.py
"""
import os

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ebbe_base")
PEOPLE = os.path.join(ROOT, "graphics", "object_events", "pics", "people")
FRONT = os.path.join(ROOT, "graphics", "trainers", "front_pics")

TAN = {1: (250, 208, 166), 2: (230, 170, 122), 3: (188, 122, 86), 4: (106, 62, 50)}
PALE = {1: (255, 222, 192), 2: (246, 192, 150), 3: (214, 142, 108), 4: (112, 62, 52)}
PETROL = [(96, 156, 166), (58, 110, 124), (34, 72, 88), (16, 34, 46)]
AMBER = [(252, 204, 92), (222, 146, 44), (124, 70, 24)]
CREAM = [(240, 230, 208), (194, 178, 152)]
TURQUOISE = [(150, 240, 218), (66, 190, 178), (24, 116, 124)]
GREY = [(226, 230, 236), (164, 172, 184)]
BLACK = {15: (8, 10, 18)}


def setpal(im, changes):
    p = (im.getpalette() + [0] * 48)[:48]
    for i, c in changes.items():
        p[3 * i:3 * i + 3] = c
    im.putpalette(p + [0] * (768 - 48))
    return im


def rows(text):
    return text.split()


def stamp(px, text, x0, y0, remap=None):
    """draws a hex picture: '.' is left as it is, '_' clears"""
    for y, row in enumerate(rows(text)):
        for x, c in enumerate(row):
            if c != ".":
                v = 0 if c == "_" else int(c, 16)
                px[x0 + x, y0 + y] = (remap or {}).get(v, v)


def clear(px, x0, y0, x1, y1):
    for y in range(y0, y1):
        for x in range(x0, x1):
            px[x, y] = 0


def recolour(px, box, table):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            px[x, y] = table.get(px[x, y], px[x, y])


def load(name):
    im = Image.open(os.path.join(BASE, name)).copy()
    return im, im.load()


# ================================================================ battle pictures (64x64)
# sou'wester: 8 light, 9 mid, 6 dark; the petrol sign is stamped on it afterwards
HAT = """
.....6666666.......
...66888999966.....
..6888889999996....
..6888889999996....
.688888999999996...
.688889999999996...
.688999999999996...
.66666666666999996.
68888888999666999966
66666666999999669996
......6666666.566996
............55556996
..............566996
...............5666.
"""


# the sign of Team Ebbe (tools/haluna_ui/ebbe_sign.py): crescent moon with the waves running out, an "E"
SIGN = ".FFFF. FF.... FFFFFF FF.... .FFFF."
SIGN_SMALL = ".FF F.. FFF F.. .FF"


def mirrored(text):
    w = max(len(r) for r in rows(text))
    return "\n".join(r.ljust(w, ".")[::-1] for r in rows(text))


def grunt_m():
    im, px = load("pic_engineer.png")
    # bare hand at the hat, striped-off work shirt, waders with a bib, a salt box in the hand
    recolour(px, (14, 6, 27, 18), {6: 5, 7: 1 + 1, 8: 2, 9: 3, 1: 5})
    recolour(px, (19, 18, 27, 26), {10: 12, 14: 11, 15: 12, 13: 11})
    recolour(px, (37, 18, 52, 26), {10: 12, 14: 11, 15: 12, 13: 11})
    recolour(px, (27, 12, 38, 17), {6: 15})
    clear(px, 25, 0, 42, 8)
    for y in range(8, 12):
        for x in range(26, 42):
            px[x, y] = 0
    for y in range(10, 13):                 # forehead and hair under the brim
        for x in range(27, 38):
            if px[x, y] in (0, 13, 14, 15):
                px[x, y] = 4
    stamp(px, HAT, 23, 0)
    stamp(px, SIGN, 29, 2)
    for y in range(19, 28):                 # amber straps of the waders
        for x in (28, 36):
            px[x, y] = 9 if y % 4 else 8
    stamp(px, SIGN_SMALL, 31, 23, {15: 9})  # sign on the bib
    return setpal(im, {
        1: (12, 20, 28), 2: TAN[1], 3: TAN[2], 4: TAN[3], 5: TAN[4],
        6: AMBER[2], 8: AMBER[0], 9: AMBER[1], 7: (255, 255, 255),
        10: PETROL[2], 13: PETROL[0], 14: PETROL[1], 15: PETROL[3],
        11: CREAM[0], 12: CREAM[1]})


def grunt_f():
    im, px = load("pic_grunt_f.png")
    clear(px, 18, 0, 45, 12)
    # hair brown, the bare belly becomes the bib of the waders, boots
    recolour(px, (18, 12, 45, 20), {12: 11, 13: 11, 10: 4})
    recolour(px, (27, 22, 37, 27), {15: 7, 8: 7, 9: 6, 14: 6})
    for y in range(27, 35):
        xs = [x for x in range(26, 42) if px[x, y]]
        for x in xs[1:-1]:
            if px[x, y] in (1, 2, 3, 4, 9, 15):
                px[x, y] = {1: 6, 2: 6, 3: 7, 4: 7, 9: 5, 15: 7}[px[x, y]]
    recolour(px, (24, 50, 40, 63), {5: 12, 6: 12, 7: 13, 8: 10})
    recolour(px, (24, 57, 40, 63), {4: 10, 3: 13})
    for x, y in ((27, 12), (28, 12), (29, 12), (30, 12), (31, 12), (32, 12)):
        px[x, y] = 4
    for x in range(29, 40):                 # forehead in the shade of the brim
        px[x, 11] = 4
        px[x, 12] = px[x, 12] if px[x, 12] == 15 else 3
    stamp(px, mirrored(HAT), 23, 1, {8: 12, 9: 13, 6: 10, 5: 4, 15: 8})
    stamp(px, SIGN, 31, 3, {15: 8})
    for y in range(22, 30):                 # straps
        for x in (28, 35):
            if px[x, y]:
                px[x, y] = 13 if y % 4 else 12
    return setpal(im, {
        **PALE, 5: PETROL[0], 6: PETROL[1], 7: PETROL[2], 8: PETROL[3], 9: CREAM[0],
        10: AMBER[2], 12: AMBER[0], 13: AMBER[1], 11: (146, 94, 66), **BLACK})


# A/C/D turquoise hair, 9/B amber, 5/6 goggle glass
MARINA_HAIR = """
......4444444.....
....44ACCCCCD44...
...4ACCACCCCDDD4..
..4ACCACCCCCDDDD4.
..4C9999999999994.
.4CC9B5E69B5E694D4
.4CD9B5669B5669DD4
.4CCDD9999D9999D4.
.4CCDD........D4..
"""


def marina():
    im, px = load("pic_shelly.png")
    recolour(px, (26, 14, 44, 29), {5: 11, 6: 11, 7: 9, 8: 4})       # life jacket
    for y in range(17, 33):                                          # wetsuit over the bare belly
        for x in range(28, 38):
            v = px[x, y]
            if v in (1, 2, 3) and not (x < 31 and px[x - 1, y] in (0, 1, 2, 4)):
                px[x, y] = {1: 7, 2: 8, 3: 8}[v]
            elif v == 15 and px[x - 1, y] and px[x + 1, y]:
                px[x, y] = 8
    recolour(px, (23, 32, 41, 59), {12: 11, 13: 9})                  # amber stripe of the trousers
    recolour(px, (13, 59, 56, 64), {12: 11, 13: 9})                  # shoes
    recolour(px, (32, 9, 40, 13), {12: 3, 13: 4})                    # mouth
    clear(px, 20, 0, 45, 7)
    clear(px, 20, 7, 31, 9)
    stamp(px, MARINA_HAIR, 26, 0)
    stamp(px, SIGN_SMALL, 33, 22, {15: 11})
    return setpal(im, {
        **PALE, 10: TURQUOISE[0], 12: TURQUOISE[1], 13: TURQUOISE[2],
        5: PETROL[0], 6: PETROL[1], 7: PETROL[2], 8: PETROL[3],
        11: AMBER[0], 9: AMBER[1], **BLACK})


GRAUWAL_BEARD = """
.9......99..
99.9EEE9EE9.
9999E448E99F
F99EEEE9E9F.
F99EEEEE99F.
.F9EEEE99F..
..F9EE99F...
...F999F....
....FFF.....
"""


def grauwal():
    im, px = load("pic_drake.png")
    recolour(px, (14, 1, 33, 10), {14: 12, 9: 13, 5: 13, 6: 7})      # petrol captain's cap
    for y in range(17, 33):                                          # striped shirt, no bare chest
        for x in range(22, 34):
            if px[x, y] in (1, 2, 3, 4) and x < 31:
                px[x, y] = 14 if y % 4 < 2 else 13
    stamp(px, GRAUWAL_BEARD, 21, 13)
    stamp(px, "CCCC CCCC CCCC CCCC CCCC", 26, 3)                          # sign instead of the old badge
    stamp(px, SIGN_SMALL, 27, 3, {15: 10})
    return setpal(im, {
        **TAN, 4: (96, 52, 40), 5: (112, 124, 142), 6: (78, 88, 106), 7: (38, 64, 78), 8: (22, 40, 52),
        9: GREY[1], 14: GREY[0], 10: AMBER[0], 11: AMBER[1],
        12: PETROL[1], 13: PETROL[2], **BLACK})


def brack():
    im, px = load("pic_archie.png")
    recolour(px, (28, 0, 42, 9), {9: 12, 14: 12})                    # new sign: dark lightning
    stamp(px, "..BB .BB. BBBB .BB. BB..", 30, 2)
    # torn ends of the bandana
    stamp(px, "AA.... ADDAA. .ACDDA ..AADA ....AA", 40, 5)
    stamp(px, "..FF.. FFFFFF .FFFF. ..FF..", 33, 7)                  # eye patch with its band
    for x, y in ((31, 6), (32, 7), (39, 8), (40, 9)):
        px[x, y] = 15
    recolour(px, (34, 27, 42, 33), {9: 8, 14: 8, 6: 8, 7: 8})
    stamp(px, "...CC ..CD. .CCCC ..DC. .CD.. .D...", 35, 27)         # lightning
    stamp(px, "CCCCCCCCCCCCCCCC", 27, 36)
    for x in range(26, 44):                                          # belt
        if px[x, 36] == 12 or px[x, 37]:
            px[x, 36] = 13 if px[x, 37] not in (0, 15) else px[x, 36]
    return setpal(im, {
        **TAN, 5: (146, 142, 172), 6: (112, 108, 142), 7: (84, 80, 114), 8: (54, 50, 80),
        9: GREY[0], 14: (255, 255, 255), 10: AMBER[2], 12: AMBER[0], 13: AMBER[1],
        11: (30, 28, 48), **BLACK})


PICS = {
    "aqua_grunt_m": grunt_m, "aqua_grunt_f": grunt_f, "aqua_admin_f": marina,
    "aqua_leader_archie": grauwal, "aqua_admin_m": brack,
}

# ================================================================ overworld (9 frames 16x32)
FRONTS, BACKS, SIDES = (0, 3, 4), (1, 5, 6), (2, 7, 8)

# 8/9/A amber, 7 petrol sign
SW_DOWN = """
......AAAA......
....AA8899AA....
...A88889999A...
..A8877779999A..
..A8779999999A..
..A8777779999A..
.A887799999999A.
.AAAA7777AAAAAA.
"""
SW_UP = """
......AAAA......
....AA8899AA....
...A88889999A...
..A8888999999A..
..A8888899999A..
..A8888899999A..
.A888888999999A.
.AA9999999999AA.
.A999999999999A.
..AA99999999AA..
....AAAAAAAA....
"""
SW_SIDE = """
.....AAAAA......
...AA88999AA....
..A888899999A...
..A8888999999A..
.A88888999999A..
.A88888899999A..
A8888888999999A.
AAAAAAAA999999A.
........AA9999A.
.........AA99A..
...........AA...
"""


def sheet(base):
    im, px = load(base)
    return im, px


def waders(px, f):
    """petrol waders with amber straps over a cream shirt, amber boots"""
    x0, w = f * 16, int(f > 2)
    for y in range(21 + w, 32):
        for x in range(16):
            v = px[x0 + x, y]
            if v == 13:
                px[x0 + x, y] = 7
            if y >= 28 + w and v in (12, 13, 11):
                px[x0 + x, y] = 9 if v == 13 else 8
            if y >= 28 + w and v in (5, 6) and f > 6:
                px[x0 + x, y] = 6
    if f in FRONTS:
        stamp(px, "8BBBB8 856658 665566 666666", x0 + 5, 23 + w)
    elif f in BACKS:
        stamp(px, "8BBBB8 B8BB8B BB88BB 666666", x0 + 5, 23 + w)
    else:
        stamp(px, "8B 86 66", x0 + 7, 22 + w)


def ow_grunt(base, female):
    im, px = sheet(base)
    body = Image.open(os.path.join(BASE, "aqua_member_m.png")).load()
    for f in range(9):
        x0, w = f * 16, int(f > 2)
        if female:
            recolour(px, (x0, 17 + w, x0 + 16, 22 + w), {8: 13, 9: 13, 10: 4})
            for y in range(22 + w, 32):
                for x in range(x0, x0 + 16):
                    hair = y == 22 + w and px[x, y] in (9, 10)
                    px[x, y] = 13 if hair else body[x, y]
        clear(px, x0, 8, x0 + 16, 18 + w)
        if f in BACKS:
            for y in range(18 + w, 21 + w):
                for x in range(x0 + 3, x0 + 13):
                    px[x, y] = 13 if female else 15
        if f in SIDES:
            recolour(px, (x0, 18 + w, x0 + 16, 21 + w), {7: 13 if female else 15})
        waders(px, f)
        hat = SW_SIDE if f in SIDES else SW_DOWN if f in FRONTS else SW_UP
        stamp(px, hat, x0, 10 + w)
    return setpal(im, {
        **(PALE if female else TAN), 5: PETROL[0], 6: PETROL[1], 7: PETROL[3],
        8: AMBER[0], 9: AMBER[1], 10: AMBER[2], 11: CREAM[0], 12: CREAM[1],
        13: (124, 78, 54), **BLACK})


def ow_marina():
    im, px = sheet("aqua_member_f.png")
    for f in range(9):
        x0, w = f * 16, int(f > 2)
        # bandana -> hair
        recolour(px, (x0, 8, x0 + 16, (22 if f in BACKS else 18) + w), {5: 8, 6: 9, 7: 10, 14: 8, 11: 9})
        if f in FRONTS:
            clear(px, x0, 12 + w, x0 + 2, 16 + w)
            px[x0 + 2, 14 + w] = px[x0 + 2, 15 + w] = 10
            stamp(px, "BCCCCCCCCB CE6CCCCE6C .CCC99CCC.", x0 + 3, 14 + w)
            stamp(px, "A9......9A A8......8A .A......A.", x0 + 3, 21 + w)
            stamp(px, "BCCCCB BC66CB BCCCCB", x0 + 5, 23 + w)
        elif f in BACKS:
            clear(px, x0 + 14, 12 + w, x0 + 16, 16 + w)
            px[x0 + 13, 14 + w] = px[x0 + 13, 15 + w] = 10
            stamp(px, "CCCCCCCCCC", x0 + 3, 15 + w)
            stamp(px, "A98998998A A89989989A .A899899A. .A989989A. ..A8998A.. ...A99A...", x0 + 3, 20 + w)
        else:
            clear(px, x0 + 13, 12 + w, x0 + 16, 15 + w)
            stamp(px, "CCCCCCCCCC CE6CBBBBBC .CC", x0 + 2, 14 + w)
            stamp(px, "A998A A989A .A99A .A89A ..AA.", x0 + 9, 21 + w)
            stamp(px, "BC BC BC", x0 + 6, 23 + w)
        recolour(px, (x0 + 4, 24 + w, x0 + 12, 27 + w), {3: 6, 2: 6})    # wetsuit, no bare belly
        recolour(px, (x0, 28 + w, x0 + 16, 32), {8: 11, 9: 12, 10: 7})
    return setpal(im, {
        **PALE, 5: PETROL[0], 6: PETROL[1], 7: PETROL[3],
        8: TURQUOISE[0], 9: TURQUOISE[1], 10: TURQUOISE[2], 11: AMBER[0], 12: AMBER[1],
        13: CREAM[1], **BLACK})


CAP_DOWN = """
....AAAAAAAA....
..AA88888999AA..
.A888888899999A.
.A8888BB999999A.
.AA99BBBB9999AA.
..ACBBBBBBBBCA..
..AFFFFFFFFFFA..
.41FFFFFFFFFF14.
.42634111143624.
..4632F11F2364..
...6552222556...
..F6555555556F..
.FFF65555556FFF.
......6556......
"""
CAP_UP = """
....AAAAAAAA....
..AA88888999AA..
.A888888899999A.
.A888888999999A.
.AA9999999999AA.
..ACBBBBBBBBCA..
..AA99999999AA..
.43A66666666A34.
.43666666666634.
..466565656664..
...F66666666F...
"""
CAP_SIDE = """
...AAAAAAAA.....
..A88889999AA...
.A888889999999A.
.ABB888999999A..
.ABBB9999999A...
..CBBBBBBBBCA...
FFFFFFAAAAAAA...
..FFF116666656..
..41124636656...
..411F23366566..
..455223656666..
..6555555566FF..
...65555.FFFF...
"""


def dark_suit(px, f):
    """the black clothes of the base: only the outline stays black"""
    x0, w = f * 16, int(f > 2)
    inner = [(x, y) for y in range(22 + w, 31) for x in range(x0 + 1, x0 + 15)
             if px[x, y] == 15 and all(px[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for p in inner:
        px[p] = 7


def ow_grauwal():
    im, px = sheet("archie.png")
    for f in range(9):
        x0, w = f * 16, int(f > 2)
        dark_suit(px, f)
        clear(px, x0, 8, x0 + 16, (22 if f in SIDES else 21) + w)
        stamp(px, CAP_SIDE if f in SIDES else CAP_DOWN if f in FRONTS else CAP_UP, x0, 10 + w)
        if f in FRONTS:
            stamp(px, "B..B B..B B..B", x0 + 6, 24 + w)      # two rows of buttons
    return setpal(im, {
        **TAN, 5: GREY[0], 6: GREY[1], 7: (44, 82, 98), 8: PETROL[1], 9: PETROL[2], 10: (14, 28, 38),
        11: AMBER[0], 12: AMBER[1], 13: (84, 50, 30), **BLACK})


def ow_brack():
    im, px = sheet("archie.png")
    for f in range(9):
        x0, w = f * 16, int(f > 2)
        dark_suit(px, f)
        recolour(px, (x0, 11, x0 + 16, 18 + w), {14: 8})
        if f in FRONTS:
            stamp(px, "..D. .DD. ..D. .DD. .D..", x0 + 6, 13 + w)   # lightning on the bandana
            stamp(px, "F.... .FFF. .FFF.", x0 + 7, 17 + w)     # eye patch
            stamp(px, ".BB. .CB. .B..", x0 + 6, 24 + w)        # lightning
        elif f in SIDES:
            stamp(px, "FFFF", x0 + 8, 18 + w)
        else:
            stamp(px, "CCCCCC", x0 + 5, 27 + w)
    return setpal(im, {
        **TAN, 7: (92, 88, 124), 8: AMBER[0], 9: AMBER[1], 10: AMBER[2],
        11: AMBER[0], 12: AMBER[1], 13: (44, 40, 66), **BLACK})


SHEETS = {
    "team_aqua/aqua_member_m": lambda: ow_grunt("aqua_member_m.png", False),
    "team_aqua/aqua_member_f": lambda: ow_grunt("aqua_member_f.png", True),
    "team_magma/magma_member_f": ow_marina,
    "team_aqua/archie": ow_grauwal,
    "team_magma/magma_member_m": ow_brack,
}


def rgba(im, scale):
    out = im.convert("RGBA")
    p, src = out.load(), im.load()
    for y in range(im.height):
        for x in range(im.width):
            if not src[x, y]:
                p[x, y] = (0, 0, 0, 0)
    return out.resize((im.width * scale, im.height * scale), Image.NEAREST)


def main():
    prev = Image.new("RGBA", (5 * 264, 264 + 5 * 100), (120, 176, 168, 255))
    for k, (name, draw) in enumerate(PICS.items()):
        pic = draw()
        pic.save(os.path.join(FRONT, name + ".png"), bits=4)
        prev.alpha_composite(rgba(pic, 4), (k * 264 + 4, 4))
    for k, (name, draw) in enumerate(SHEETS.items()):
        ow = draw()
        ow.save(os.path.join(PEOPLE, name + ".png"), bits=4)
        prev.alpha_composite(rgba(ow, 4).crop((0, 32, 576, 128)), (4, 264 + k * 100))
        prev.alpha_composite(rgba(ow.crop((0, 0, 48, 32)), 4).crop((0, 32, 192, 128)), (700, 264 + k * 100))
    prev.convert("RGB").save(os.path.join(ROOT, "docs", "haluna_ebbe.png"))
    print("ebbe: %d battle pictures, %d overworld sheets" % (len(PICS), len(SHEETS)))


if __name__ == "__main__":
    main()
