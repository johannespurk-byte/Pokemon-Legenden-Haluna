#!/usr/bin/env python3
"""
Everybody else in Haluna, in the same shaded Gen 3 style as royals.py and gym_crew.py:

  CAPTAINS  the eight trial captains, the rival Jonah and the staff of centers, marts and stalls;
            own head + body combinations with their tools, each with its own palette
  PEOPLE    townsfolk and route trainers in the overworld: base game shapes with straw hats, flower
            crowns, leis, sunglasses ...; they share the island palettes NPC_1-4 and YOUTH_A-C
  CLASSES   battle pictures of the ordinary trainer classes: own island colours and a hibiscus badge

Run after npc_colors.py, island_people.py and trainer_colors.py (it replaces their results).
Run from the repository root:  python3 tools/haluna_characters/townsfolk.py
"""
import os
import re

from PIL import Image, ImageDraw

import gym_crew
from gym_crew import ARENAS, Crew
from paperdoll import write_jasc
from royals import OW_DARK, OW_TAN, PEOPLE, ROOT, TAN, Ow, Pic, VIEWS, rgba
from trainer_colors import LEIS, ORIG

FRONT = os.path.join(ROOT, "graphics", "trainers", "front_pics")
PALS = os.path.join(ROOT, "graphics", "object_events", "palettes")
HERE = os.path.dirname(os.path.abspath(__file__))
ROYALS = os.path.join(HERE, "royals_base")

LAGOON, CORAL = ARENAS[0][1], ARENAS[0][2]
TERRA, ASH = ARENAS[1][1], ARENAS[1][2]
FIRE, MANGO = ARENAS[2][1], ARENAS[2][2]
SKY, PALM, PINK = ARENAS[3][1], ARENAS[4][1], ARENAS[4][2]
SAND, VIOLET, ROSE, PEARL = ARENAS[5][1], ARENAS[6][1], ARENAS[7][1], ARENAS[7][2]
STRAW = ((250, 226, 160), (222, 182, 106), (140, 96, 56))
OCEAN = ((92, 130, 196), (52, 82, 148), (26, 42, 88))
SHELL = ((255, 250, 236), (226, 214, 192), (146, 128, 116))
HIBISCUS = ((255, 124, 112), (222, 56, 74), (122, 26, 52))
BROWN = ((150, 96, 64), (104, 62, 46), (56, 34, 34))
DARK = ((96, 84, 100), (62, 52, 68), (30, 24, 38))
BLOND = ((255, 226, 128), (230, 176, 74), (142, 92, 42))


# ================================================================ overworld helpers
def fam(to, black=None):
    """colour families 5-7, 8-A, B-D of a base sheet -> roles P (5), S (8), H (11)"""
    t = {5 + 3 * k + s: 5 + 3 * "PSH".index(f) + s for k, f in enumerate(to) for s in range(3)}
    if black:
        t[15] = black
    return t


def roles(p, main, second, hair, skin=OW_TAN, **extra):
    c = dict(skin)
    for k, r in enumerate((main, second, hair)):
        c.update({5 + 3 * k + s: r[s] for s in range(3)})
    return p.colours(c).colours({0: (115, 197, 164), 14: (255, 255, 255), 15: (16, 12, 24)})


def put(p, view, x, y, text, only=None):
    for f in range(p.w // 16):
        if VIEWS[f] in view:
            for j, row in enumerate(text.split()):
                for i, c in enumerate(row):
                    xx, yy = x + i, y + j + (f > 2)
                    if c != "." and 0 <= xx < 16 and 0 <= yy < p.h:
                        if only is None or p.px[f * 16 + xx, yy] in only:
                            p.px[f * 16 + xx, yy] = 0 if c == "_" else int(c, 16)


def three(text, c):
    """l, m, d, b -> the three shades of family c (first colour number) and the second family"""
    return text.translate({ord(a): "%X" % (c + k) for k, a in enumerate("lmd")})


def straw(p, c, band, y=10):
    for f in range(p.w // 16):                                  # nothing of the old head above the hat
        for yy in range(0, y + 5 + (f > 2)):
            for x in range(16):
                p.px[f * 16 + x, yy] = 0
    b = "%X" % band
    hat = ".....dddddd..... ...ddlllllmdd... ...dllllllmmd... ...dbbbbbbbbd... .ddllllllllmmdd. dllmmmmmmmmmmmmd .dddddddddddddd."
    put(p, "dul", 0, y, three(hat, c).replace("b", "X").translate({ord("X"): b}))


def flower(p, petal, x=10, y=12, views="dl"):
    t = (".c. cEc .c.").replace("c", "%X" % petal)
    if "d" in views:
        put(p, "d", x, y, t)
    if "l" in views:
        put(p, "l", 8, y, t)
    if "u" in views:
        put(p, "u", 3, y, t)


def crown(p, petal, leaf, y=12):
    a, b = "%X" % petal, "%X" % leaf
    put(p, "du", 2, y, f"...b{a}E{a}E{a}b... .b{a}E{a}b{a}E{a}b{a}b. b..........b".replace("b", b))
    put(p, "l", 2, y, f"...b{a}E{a}E{a}b... .b{a}E{a}b{a}E{a}b{a}b".replace("b", b))


def lei(p, petal, y=22):
    a = "%X" % petal
    put(p, "d", 4, y, f"{a}......{a} .E{a}EE{a}E.")
    put(p, "l", 5, y, f"{a}E{a}")


def shades(p, y=18):
    put(p, "d", 4, y, "FFFFFFFF .FF..FF.")
    put(p, "l", 3, y, "FFFFF .FE..")


def band(p, c, y=15):
    t = ("%X" % c)
    put(p, "du", 3, y, t * 10, only=range(5, 15))
    put(p, "l", 3, y, t * 10, only=range(5, 15))


def dots(p, c=14):
    for v, pts in (("d", ((5, 24), (8, 26), (10, 24), (7, 23))), ("u", ((5, 24), (8, 25), (10, 23), (7, 22))),
                   ("l", ((6, 24), (9, 25), (8, 23)))):
        for x, y in pts:
            put(p, v, x, y, "%X" % c, only=range(5, 14))


# ================================================================ captains, rival and staff
def marlin():
    """surfer with his board on the back"""
    p = Ow("wally", fam("SPH"), "youngster", fam("SPS"), neck=(22, 22, 22))
    board = "..AA.. .A99A. A98E9A A98E9A A98E9A A98E9A A98E9A A98E9A A5555A A98E9A A98E9A A98E9A .A99A. ..AA.."
    put(p, "u", 5, 15, board)
    for f in range(p.w // 16):                                  # behind the shoulder when he faces you
        if VIEWS[f] in "dl":
            for yy, row in enumerate(board.split()):
                for i, c in enumerate(row):
                    x, y = (11 if VIEWS[f] == "d" else 9) + i, 11 + yy + (f > 2)
                    if c != "." and x < 16 and (not p.px[16 * f + x, y] or (VIEWS[f] == "l" and i > 1)):
                        p.px[16 * f + x, y] = int(c, 16)
    shades(p, 18)
    lei(p, 8)
    return roles(p, LAGOON, CORAL, BLOND, OW_DARK)


def baldur():
    """wanderer of the ash fields: headband, terracotta cape, walking stick"""
    p = Ow("brandon", fam("SSH"), "brandon", fam("SPP"), neck=(22, 22, 22))
    band(p, 5, 15)
    put(p, "u", 8, 16, "55 65 .6 .6")
    put(p, "l", 12, 16, "55. .65 ..6")
    put(p, "d", 1, 15, "C D C C C C C C C C C C C C C")
    put(p, "l", 2, 17, "C D C C C C C C C C C C C")
    put(p, "du", 4, 25, "8A88A8A8")
    return roles(p, TERRA, ASH, DARK, OW_DARK)


def kiana():
    """guardian of the embers: flame-coloured hair, ember dress, flame clip"""
    p = Ow("woman_2", fam("SSP"), "woman_2", fam("SHP"), neck=(22, 23, 22))
    put(p, "d", 10, 10, ".8. 898 8E8 .8.")
    put(p, "l", 8, 10, ".8. 898 8E8 .8.")
    put(p, "du", 4, 27, "8.88.8.8")
    put(p, "l", 6, 27, "8.8")
    lei(p, 8)
    return roles(p, FIRE, MANGO, ((176, 60, 52), (126, 38, 44), (70, 24, 34)), OW_DARK)


def auro():
    """wind rider: goggles on the forehead, flying scarf"""
    p = Ow("man_5", fam("HPH"), "man_5", fam("SHP"), neck=(22, 22, 22))
    put(p, "d", 3, 14, "D8EDD8ED DDD..DDD".replace("8", "5"))
    put(p, "u", 3, 15, "DDDDDDDDDD")
    put(p, "l", 3, 14, "D5EDDDDDD")
    put(p, "d", 4, 22, "89888898 ......9A ......89 ......9.")
    put(p, "u", 4, 21, "88988988 ..89.... ...89... ..89.... ..9.....")
    put(p, "l", 5, 21, "8898898899 ......9889 .......99.")
    return roles(p, SKY, ((255, 255, 255), (224, 230, 244), (150, 162, 194)), BLOND)


def maile():
    """gardener of the vines: straw hat with a hibiscus, leaf dress"""
    p = Ow("girl_2", fam("SPH"), "girl_2", fam("PPP"), neck=(23, 23, 23))
    straw(p, 8, 5, 9)
    put(p, "d", 10, 10, ".E. EAE .E.")
    put(p, "l", 9, 10, ".E. EAE .E.")
    put(p, "du", 4, 26, "5.55.5.5")
    lei(p, 14)
    return roles(p, PALM, STRAW, ((98, 160, 88), (58, 112, 66), (30, 62, 46)), OW_DARK)


def koa():
    """guardian of the rocks: strong, stone headband and crystal pendant"""
    p = Ow("black_belt", {**fam("SSH"), 14: 5}, "black_belt", {**fam("SPS"), 14: 8}, neck=(21, 21, 21))
    put(p, "d", 7, 23, "66 56 6.")
    put(p, "l", 5, 23, "6")
    put(p, "d", 4, 27, "66666666")
    put(p, "u", 4, 26, "66666666")
    return roles(p, ((146, 226, 210), (62, 168, 162), (28, 92, 102)), SAND, DARK, OW_DARK)


def noa():
    """reader of the stars: lilac hair, night robe, star circlet"""
    p = Ow("hex_maniac", fam("PSH"), "hex_maniac", fam("PPH"), neck=(22, 26, 22), over=((2, 9, 26),))
    put(p, "d", 4, 14, "888E8888 ...88...".replace("888E8888", "89.EE.98"))
    put(p, "u", 5, 16, "8....... ....8... ........ .8....8. ........ ...8....")
    put(p, "l", 4, 14, "8E89.... ........ ......8. ........ .......8 ....8...")
    put(p, "d", 5, 26, "8..8.8")
    return roles(p, VIOLET, MANGO, ((222, 190, 250), (178, 136, 224), (98, 66, 146)))


def lani():
    """pearl diver: diving goggles on the forehead, pearls in the braids"""
    p = Ow("lass", fam("HPH"), "lass", fam("PSP"), neck=(22, 22, 22))
    put(p, "d", 4, 14, "78E77E87 .77..77.".replace("8", "5"))
    put(p, "u", 3, 15, "7777777777")
    put(p, "l", 3, 14, "75E777777")
    put(p, "d", 1, 21, "E............E")
    put(p, "du", 5, 26, "E.EE.E")
    return roles(p, LAGOON, ROSE, ((255, 214, 220), (238, 162, 180), (150, 82, 112)), OW_DARK)


def jonah():
    """the rival: sun-bleached hair, orange goggles, teal shirt, sand trousers"""
    p = Ow("wally", fam("SPH"), "wally", {**fam("PPS"), 14: 6}, neck=(22, 22, 22))
    put(p, "d", 3, 14, ".9EF99EF9. 9999999999".replace("F", "8"))
    put(p, "u", 2, 15, "999999999999")
    put(p, "l", 3, 14, "9E8999999. 9999999999")
    put(p, "d", 6, 23, "EEEE .EE. .EE.")
    put(p, "d", 6, 18, "F..F F..F")
    put(p, "l", 5, 18, "F F")
    p.remap((0, 27, p.w, 29), {8: 2, 9: 3, 10: 4})
    return roles(p, ((76, 206, 196), (30, 148, 148), (16, 78, 88)), ((255, 206, 120), (246, 142, 40), (160, 74, 26)), BLOND)


def nova():
    """traveller between the dimensions: silver hair, night blue suit with stars"""
    p = Ow("anabel", {8: 11, 9: 12, 10: 13}, "anabel", {5: 8, 6: 9, 7: 10, 8: 6, 9: 6, 10: 7, 11: 5, 12: 6, 13: 7},
           neck=(22, 22, 22))
    put(p, "d", 10, 12, ".8. 8E8 .8.")
    put(p, "l", 8, 12, ".8. 8E8 .8.")
    put(p, "d", 5, 25, "8....8 ..88..")
    put(p, "u", 5, 24, "8..... ...8.. .8...8")
    return roles(p, ((176, 236, 248), (46, 84, 160), (22, 34, 88)), MANGO, ((240, 246, 255), (184, 198, 226), (104, 112, 160)))


def nurse():
    """pink hair, white cap with a hibiscus, lagoon dress with white apron"""
    p = Crew(os.path.join(ROYALS, "ow_nurse.png"))
    n = p.w // 16
    for f in range(n):
        p.remap((16 * f, 0, 16 * f + 16, 22), fam("PSH"))
        p.remap((16 * f, 22, 16 * f + 16, 32), fam("PSS"))
    for f, (x, y) in ((0, (7, 11)), (2, (5, 11)), (3, (7, 12))):
        for j, row in enumerate(".B. BCB .B.".split()):
            for i, c in enumerate(row):
                if c != ".":
                    p.px[16 * f + x + i, y + j] = int(c, 16)
    return roles(p, ((255, 178, 200), (240, 124, 160), (150, 62, 104)), LAGOON, HIBISCUS)


def clerk():
    p = Ow("mart_employee", fam("PSH"), "mart_employee", fam("PSH"), neck=(22, 22, 22))
    put(p, "du", 3, 13, "8888888888 9999999999")
    put(p, "l", 2, 13, "88888888888 99999999999")
    flower(p, 5, 9, 10)
    dots(p, 5)
    return roles(p, CORAL, LAGOON, BROWN, OW_DARK)


def barista():
    """updo with a hibiscus, palm green apron"""
    p = Ow("girl_3", fam("PPH"), "girl_3", fam("SPH"), neck=(22, 22, 22))
    flower(p, 8, 10, 12, "dl")
    put(p, "d", 5, 24, "5EEEE5 5E55E5 555555 655556")
    put(p, "u", 5, 25, "E.55.E .E55E.")
    return roles(p, PALM, CORAL, BROWN)


def vendor():
    """fruit seller: straw hat, sunglasses, loud mango shirt"""
    p = Ow("fat_man", fam("SPH"), "fat_man", fam("SPH"), neck=(21, 21, 21))
    straw(p, 11, 8, 10)
    shades(p, 17)
    put(p, "du", 3, 23, "E...8..E.. ..8..E..8. .E...8...E")
    put(p, "l", 4, 23, "E..8.. ..E..8 8..E..")
    return roles(p, MANGO, HIBISCUS, STRAW, OW_DARK)


CAPTAINS = {
    "marlin": ("frontier_brains/tucker", marlin), "baldur": ("frontier_brains/brandon", baldur),
    "kiana": ("frontier_brains/anabel", kiana), "auro": ("frontier_brains/spenser", auro),
    "maile": ("frontier_brains/greta", maile), "koa": ("frontier_brains/noland", koa),
    "noa": ("frontier_brains/lucy", noa), "lani": ("scott", lani), "rival": ("wally", jonah),
    "nova": ("haluna_nova", nova), "nurse": ("nurse", nurse), "clerk": ("mart_employee", clerk), "barista": ("haluna_barista", barista),
    "vendor": ("haluna_vendor", vendor),
}

# ================================================================ townsfolk with shared palettes
YOUTH = {"YOUTH_A": (LAGOON, CORAL, BROWN), "YOUTH_B": (PALM, MANGO, DARK),
         "YOUTH_C": (PINK, SAND, ((190, 104, 70), (136, 66, 52), (74, 36, 38)))}
# sheet -> palette, families of head and body, details.  P S H = 1st, 2nd, 3rd family of that palette:
# NPC_1 coral / lagoon / sand, NPC_2 mango / hibiscus / brown, NPC_3 shell / green / red-brown,
# NPC_4 ocean / plumeria / grey, YOUTH_A lagoon / coral / brown, _B palm / mango / dark, _C pink / sand / auburn
PEOPLE_LOOKS = {
    "hiker": ("NPC_1", "PSH", "PSH", [(straw, 11, 5, 9), (lei, 5)]),
    "sailor": ("NPC_1", "PSH", "PPH", [(put, "d", 5, 20, "EEEEEE .EEEE."), (put, "l", 4, 20, "EEE .EE")]),
    "bug_catcher": ("NPC_1", "PPH", "PSH", [(flower, 5, 9, 10), (dots, 14)]),
    "woman_4": ("NPC_1", "PSH", "SPH", [(crown, 5, 9, 12), (dots, 14)]),
    "fat_man": ("NPC_1", "PSH", "PSH", [(shades, 17), (lei, 5), (dots, 14)]),
    "scientist_2": ("NPC_1", "PSH", "PSH", [(lei, 5), (flower, 5, 10, 12)]),
    "teala": ("NPC_1", "PHH", "SPH", [(crown, 5, 9, 12), (lei, 8)]),
    "old_man": ("NPC_1", "HSH", "HSH", [(straw, 11, 5, 9), (lei, 5)]),
    "fisherman": ("NPC_2", "PSH", "PSH", [(straw, 5, 8, 9), (dots, 14)]),
    "woman_5": ("NPC_2", "PSH", "PSH", [(crown, 8, 5, 11), (lei, 5)]),
    "man_5": ("NPC_2", "HSH", "PSS", [(band, 8, 15), (lei, 5)]),
    "woman_3": ("NPC_2", "PSH", "SPH", [(flower, 8, 10, 12), (lei, 5)]),
    "old_woman": ("NPC_3", "PSH", "PHS", [(crown, 11, 8, 12), (lei, 11)]),
    "scientist_1": ("NPC_3", "PSH", "PSH", [(lei, 8)]),
    "man_1": ("NPC_3", "PSH", "SHS", [(shades, 18), (dots, 14)]),
    "black_belt": ("NPC_3", "PSH", "PSH", [(band, 9, 15), (lei, 8)]),
    "gentleman": ("NPC_3", "PSH", "PSP", [(straw, 5, 11, 9), (lei, 11)]),
    "boy_1": ("NPC_3", "PSH", "SPS", [(band, 8, 15), (shades, 18)]),
    "girl_2": ("NPC_3", "PSH", "PSH", [(flower, 5, 10, 12), (lei, 11)]),
    "expert_m": ("NPC_4", "PSH", "SPH", [(band, 9, 14), (lei, 8)]),
    "expert_f": ("NPC_4", "PSH", "PSH", [(flower, 8, 10, 13), (lei, 5)]),
    "hex_maniac": ("NPC_4", "PSH", "PSH", ["witch"]),
    "maniac": ("NPC_4", "PSH", "PSP", [(band, 8, 14), (dots, 8)]),
    "psychic_m": ("NPC_4", "PSH", "PSH", [(band, 5, 15), (put, "d", 7, 14, "EE EE")]),
    "mom": ("NPC_4", "PSH", "SPH", [(flower, 8, 10, 12), (lei, 14)]),
    "youngster": ("YOUTH_A", "PSH", "PPH", [(dots, 14)]),
    "lass": ("YOUTH_A", "HPH", "PSP", [(flower, 8, 10, 11), (lei, 8)]),
    "girl_3": ("YOUTH_A", "SPH", "PSH", [(flower, 8, 10, 12), (lei, 14)]),
    "camper": ("YOUTH_B", "SPH", "SPH", [(straw, 8, 5, 9)]),
    "picnicker": ("YOUTH_B", "SPH", "SPH", [(flower, 8, 10, 11), (lei, 8)]),
    "beauty": ("YOUTH_C", "SHP", "PHS", [(shades, 18), (flower, 5, 10, 12)]),
    "woman_2": ("YOUTH_C", "SPH", "SPH", [(crown, 5, 8, 12), (lei, 8)]),
    "man_3": ("YOUTH_C", "HPH", "SPS", [(band, 5, 15), (dots, 14)]),
    "twin": ("NPC_2", "PSH", "PSH", [(flower, 8, 7, 11, "dlu"), (lei, 8, 24)]),
    "little_boy": ("NPC_4", "PSH", "PSS", [(band, 9, 18)]),
    "little_girl": ("NPC_2", "PSH", "PSH", [(crown, 8, 5, 17)]),
    "ninja_boy": ("NPC_1", "PSH", "PSS", [(band, 9, 19)]),
    "tuber_m": ("NPC_2", "PSH", "PSH", [(flower, 8, 10, 18)]),
    "tuber_f": ("NPC_1", "PSH", "SPH", [(flower, 5, 10, 17)]),
    "swimmer_f": ("NPC_2", "PHH", "PHH", [(flower, 8, 9, 18)]),
    "swimmer_m": ("NPC_1", "PPH", "PPH", []),
}


def person(name):
    pal, head, body, details = PEOPLE_LOOKS[name]
    path = os.path.join(ROYALS, "ow_" + name + ".png")
    if not os.path.exists(path):
        path = os.path.join(HERE, "original_people", name + ".png")
    short = Image.open(path).height == 16
    p = Crew(path, pad=short)
    for f in range(p.w // 16):
        w = int(f > 2)
        cut = 25 if short else 22
        p.remap((16 * f, 0, 16 * f + 16, cut + w), fam(head))
        p.remap((16 * f, cut + w, 16 * f + 16, 32), fam(body))
    for d in details:
        if d == "witch":
            for v in "dul":
                put(p, v, 1, 5, ".......AA..... ......A89A.... .....A899A.... ....A8999A.... ....A8899A.... ...A888999A... "
                                "...55555555... .A8899999999A. A899999999999A .AAAAAAAAAAAA.")
        else:
            d[0](p, *d[1:])
    if pal in YOUTH:
        colours = youth_palette(pal)
    else:
        with open(os.path.join(PALS, "haluna_" + pal.lower() + ".pal")) as f:
            colours = [tuple(map(int, l.split())) for l in f.read().split("\n")[3:19]]
    p.colours(dict(enumerate(colours)))
    im = p.done()
    return im.crop((0, 16, p.w, 32)) if short else im


def youth_palette(pal):
    cols = [(115, 197, 164)] + [OW_TAN[i] for i in range(1, 5)]
    for r in YOUTH[pal]:
        cols += r
    return cols + [(255, 255, 255), (16, 12, 24)]


def set_palette(name, pal):
    """the graphics info of this sheet uses the palette named in PEOPLE_LOOKS"""
    d = os.path.join(ROOT, "src", "data", "object_events")
    gfx = open(os.path.join(d, "object_event_graphics.h"), encoding="utf-8").read()
    tab = open(os.path.join(d, "object_event_pic_tables.h"), encoding="utf-8").read()
    path = os.path.join(d, "object_event_graphics_info.h")
    info = open(path, encoding="utf-8", newline="").read()
    pic = re.search(r"(gObjectEventPic_\w+)\[\] = INCGFX_U32\(\"graphics/object_events/pics/people/%s\.png" % name, gfx).group(1)
    for t in re.findall(r"(sPicTable_\w+)\[\] = \{\s*[^;]*?\b%s\b" % pic, tab):
        info = re.sub(r"(\.paletteTag = )\w+(,(?:(?!\n\};).)*?\.images = %s,)" % t,
                      r"\g<1>OBJ_EVENT_PAL_TAG_HALUNA_%s\2" % pal, info, flags=re.S)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(info)


# ================================================================ battle pictures
# class -> {ramp: colours "light/mid/dark"}, hibiscus places (gym_crew.CLASSES where nothing is given)
HIB = ".S.S. SSsSS .sws. SSsSS .S.S."
LOOKS = {
    "hiker": ("P:5/6 S:7/8/B", (TERRA, STRAW), [(33, 30)]),
    "swimmer_m": ("P:5/6/7 S:C/9/A", (HIBISCUS, MANGO), [(32, 49)]),
    "swimmer_f": ("P:A/C/D S:5/69/78", (LAGOON, BROWN), [(23, 8)]),
    "cooltrainer_m": ("P:5/67/8 S:C/D H:A/B/9", (OCEAN, MANGO, BROWN), [(27, 27)]),
    "cooltrainer_f": ("P:5/6/8 S:C/D/7 H:9/A/B", (PINK, SHELL, BROWN), [(34, 8)]),
    "hex_maniac": ("P:5/67/8 H:B/D/C", (PALM, PINK, HIBISCUS), [(32, 8)]),
    "picnicker": ("P:5/6/8 S:C/D H:A/B/9", (MANGO, HIBISCUS, BROWN), [(29, 12)]),
    "camper": ("P:5/6/8 S:C/D H:A/B/9", (PALM, MANGO, BROWN), [(30, 20)]),
    "fisherman": ("P:C/D/A S:7/8", (LAGOON, STRAW), []),
    "ruin_maniac": ("P:5/67/8 S:4/B", (STRAW, HIBISCUS), [(35, 41)]),
    "bug_catcher": ("S:5/6/7 P:C/D/8", (CORAL, STRAW), [(28, 21)]),
    "psychic_m": ("P:5/6/8 H:9/A/B S:C/7D", (ROSE, MANGO, VIOLET), [(36, 35)]),
    "psychic_f": ("P:5/6/8 H:9/A/B S:C/7D", (ROSE, MANGO, VIOLET), [(30, 37)]),
    "kindler": ("P:9/A/B S:6/7/8", (HIBISCUS, STRAW), [(30, 42)]),
    "dragon_tamer": ("P:5/6 S:8/9 H:7/B", (LAGOON, MANGO, OCEAN), []),
    "pokemon_breeder_f": ("P:7/5/A6 S:B/D/C", (MANGO, PALM), [(36, 5)]),
    "pokemon_ranger_m": ("P:B/C/D H:6/7/8", (LAGOON, CORAL, ASH), [(30, 9)]),
    "pokemon_ranger_f": ("P:B/C/D H:6/7/8", (LAGOON, CORAL, ASH), [(31, 5)]),
    "beauty": ("P:5/9/A S:B/C/D H:6/7/8", (ROSE, LAGOON, BROWN), [(27, 8)]),
    "expert_m": ("P:6/7/8 S:C/D", (PALM, PINK), [(34, 42)]),
    "expert_f": ("P:6/7/8 S:C/D", (VIOLET, PINK), [(36, 24)]),
    "bird_keeper": ("P:C/D/A H:6/7/8", (SKY, MANGO, BROWN), [(36, 30)]),
    "lass": ("P:C/D H:6/6/8 S:A/B", (CORAL, PINK, BROWN), [(40, 10)]),
    "ninja_boy": ("P:6/7/8 S:C/D/A", (PALM, HIBISCUS), []),
    "youngster": ("P:5/C/D S:A/B", (CORAL, LAGOON), [(30, 35)]),
    "black_belt": ("S:C/D P:7/7/8", (OCEAN, HIBISCUS), [(39, 33)]),
    "gentleman": ("P:5/6/7 S:C/D", (SHELL, LAGOON), [(27, 31)]),
    "sailor": ("P:B/6/7 S:C/D", (OCEAN, CORAL), [(33, 2)]),
}


def picture(cls):
    spec, ramps, places = LOOKS[cls]
    p = Crew(os.path.join(ORIG, cls + ".png"))
    ramp = dict(zip("PSH", ramps)) if len(ramps) == 3 else dict(zip("PS", ramps))
    if "H" in spec and "S:" not in spec and len(ramps) == 3:
        ramp = {"P": ramps[0], "H": ramps[2], "S": ramps[1]}
    num = {}
    for part in spec.split():
        r, idx = part.split(":")
        for k, group in enumerate(idx.split("/")):
            for c in group:
                p.colours({int(c, 16): ramp[r][k]})
                num[r, k] = int(c, 16)
    p.colours(TAN)
    if cls == "fisherman":
        p.colours({4: (70, 46, 50)})
        # a straw hat instead of the cap
        p.clear((41, 9, 60, 22), (9, 12, 13, 14, 6, 10))
        l, m, d = num["S", 0], num["S", 1], 4
        p.mass([(42, 20), (44, 12), (48, 9), (53, 9), (57, 13), (58, 20)], l, m, m, d, strand=0)
        p.mass([(37, 20), (42, 18), (58, 18), (62, 20), (58, 22), (42, 22)], l, l, m, d, strand=0)
        for x in range(44, 58):
            p.px[x, 17] = num["P", 1]
    if cls.startswith("pokemon_ranger"):                         # the open mouth shares the jacket's red
        for x, y in [(x, y) for x in range(29, 37) for y in (range(19, 23) if cls.endswith("_m") else range(15, 19))]:
            if p.px[x, y] in (11, 12, 13):
                p.px[x, y] = 4
    cols = [tuple(p.pal[3 * i:3 * i + 3]) for i in range(16)]
    near = lambda c: min(range(1, 16), key=lambda i: sum((a - b) ** 2 for a, b in zip(cols[i], c)))
    white = near((255, 255, 255))
    s0, s1 = (num.get(("S", 0)), num.get(("S", 1)))
    if s0 is None or cls in ("swimmer_f", "bug_catcher", "hiker", "ruin_maniac"):   # flowers in a warm colour of the picture
        s0, s1 = num["P", 0], num["P", 1]
    if cls in ("swimmer_m",):
        s0, s1 = white, num["S", 1]
    rim = num.get(("P", 2)) or 15
    for x0, x1, y0 in LEIS.get(cls, []):
        mid, half = (x0 + x1) / 2, max(1, (x1 - x0) / 2)
        for x in range(x0, x1 + 1):
            for t in (0, 1):
                y = y0 + round(3 * (1 - ((x - mid) / half) ** 2)) + t
                if p.px[x, y]:
                    p.px[x, y] = white if (x // 2) % 2 else s0
    for x, y in places:
        cells = [(x + i, y + j, c) for j, row in enumerate(HIB.split()) for i, c in enumerate(row) if c != "."]
        for cx, cy, _ in cells:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if p.px[cx + dx, cy + dy]:
                    p.px[cx + dx, cy + dy] = rim
        for cx, cy, c in cells:
            p.px[cx, cy] = {"S": s0, "s": s1, "w": white}[c]
    return p.done()


def jonah_pic():
    p = Pic("wally")
    p.remap((0, 42, 64, 59), {7: 12, 8: 12, 10: 3, 11: 4})            # sand trousers
    p.remap((0, 59, 64, 64), {12: 10})
    p.remap((0, 0, 64, 42), {10: 8})
    p.remap((20, 27, 46, 43), {14: 13})                                # teal shirt, white tee below
    p.remap((32, 28, 37, 43), {13: 14, 9: 14, 12: 14})
    for y in range(17, 19):                                            # goggles pushed into the hair
        for x in range(25, 43):
            if p.px[x, y] in (7, 8, 11):
                p.px[x, y] = 10
    p.art(27, 13, ".AAAA..AAAA. AEECAAAEECAA ACCCAAACCCAA .AAAA..AAAA.")
    p.art(31, 28, "E.A.A.E .E.E.E.")
    return p.colours({**TAN, 5: (22, 112, 118), 6: (14, 62, 76), 7: (255, 232, 144), 8: (236, 186, 86),
                      9: (40, 168, 166), 10: (246, 140, 40), 11: (146, 94, 44), 12: (240, 218, 170),
                      13: (104, 220, 208), 14: (255, 255, 255)}).done()


def nova_pic():
    p = Pic("anabel")
    p.remap((0, 22, 64, 64), {5: 11, 6: 7, 7: 8, 9: 14})                # suit; the hair keeps 5, 6
    p.remap((0, 0, 64, 22), {7: 9, 8: 13})
    for x, y in ((33, 8), (30, 46), (38, 50)):
        p.art(x, y, "..A.. .ACA. AACAA .ACA. ..A..")
    return p.colours({5: (244, 248, 255), 6: (196, 208, 234), 9: (150, 160, 200), 13: (92, 98, 150),
                      11: (70, 112, 190), 7: (42, 74, 150), 8: (20, 30, 80), 10: (255, 206, 84),
                      12: (255, 246, 190)}).done()


def hook_tables():
    """Nova gets an own sheet (she shared Captain Kiana's); Jonah's front picture brings its own palette"""
    ow, ins = "src/data/object_events/", gym_crew.insert
    ins("include/constants/event_objects.h", "    NUM_OBJ_EVENT_GFX,", "    OBJ_EVENT_GFX_HALUNA_NOVA,\n")
    ins("include/constants/event_objects.h", "#define OBJ_EVENT_PAL_TAG_HALUNA_YOUTH_A",
        "#define OBJ_EVENT_PAL_TAG_HALUNA_NOVA             0x11C8\n")
    ins("src/event_object_movement.c", "    {gObjectEventPal_HalunaVendor,",
        "    {gObjectEventPal_HalunaNova, OBJ_EVENT_PAL_TAG_HALUNA_NOVA},\n")
    png = "graphics/object_events/pics/people/haluna_nova.png"
    ins(ow + "object_event_graphics.h", "const u32 gObjectEventPic_HalunaVendor[]",
        f"const u32 gObjectEventPic_HalunaNova[] = INCGFX_U32(\"{png}\", \".4bpp\", \"-mwidth 2 -mheight 4\");\n"
        f"const u16 gObjectEventPal_HalunaNova[] = INCGFX_U16(\"{png}\", \".gbapal\");\n")
    ins(ow + "object_event_pic_tables.h", "static const struct SpriteFrameImage sPicTable_HalunaVendor[]",
        "static const struct SpriteFrameImage sPicTable_HalunaNova[] = {\n"
        "    overworld_ascending_frames(gObjectEventPic_HalunaNova, 2, 4),\n};\n\n")
    ins(ow + "object_event_graphics_info_pointers.h",
        "extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_HalunaVendor;",
        "extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_HalunaNova;\n")
    ins(ow + "object_event_graphics_info_pointers.h", "    [OBJ_EVENT_GFX_HALUNA_VENDOR]",
        "    [OBJ_EVENT_GFX_HALUNA_NOVA] = &gObjectEventGraphicsInfo_HalunaNova,\n")
    path = os.path.join(ROOT, ow, "object_event_graphics_info.h")
    info = open(path, encoding="utf-8").read()
    i = info.index("const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_HalunaVendor")
    block = info[i:info.index("};\n", i) + 3] + "\n"
    ins(ow + "object_event_graphics_info.h", block.split("\n")[0],
        block.replace("HalunaVendor", "HalunaNova").replace("HALUNA_VENDOR", "HALUNA_NOVA"))
    g = "src/data/graphics/trainers.h"
    ins(g, "const u32 gTrainerFrontPic_RubySapphireBrendan[]",
        "const u16 gTrainerPalette_Jonah[] = INCGFX_U16(\"graphics/trainers/front_pics/brendan_rs.png\", \".gbapal\");\n")
    path = os.path.join(ROOT, g)
    t = open(path, encoding="utf-8").read()
    t = t.replace("TRAINER_FRONT_PIC(gTrainerFrontPic_RubySapphireBrendan, gTrainerPalette_RubySapphireBrendan)",
                  "TRAINER_FRONT_PIC(gTrainerFrontPic_RubySapphireBrendan, gTrainerPalette_Jonah)")
    open(path, "w", encoding="utf-8").write(t)


def main():
    hook_tables()
    shown = []
    for key, (name, draw) in CAPTAINS.items():
        im = draw().done()
        im.save(os.path.join(PEOPLE, name + ".png"), bits=4)
        shown.append((key, im))
    for pal in YOUTH:
        write_jasc(os.path.join(PALS, "haluna_" + pal.lower() + ".pal"), youth_palette(pal))
    for name, look in PEOPLE_LOOKS.items():
        im = person(name)
        im.save(os.path.join(PEOPLE, name + ".png"), bits=4)
        set_palette(name, look[0])
        shown.append((name, im))
    sheet = Image.new("RGBA", (9 * 156, (len(shown) + 8) // 9 * 100), (120, 176, 168, 255))
    for k, (_, im) in enumerate(shown):
        q = rgba(im.crop((0, 0, 48, im.height)), 3)
        sheet.alpha_composite(q, (k % 9 * 156 + 6, k // 9 * 100 + 98 - q.height))
    sheet.convert("RGB").save(os.path.join(ROOT, "docs", "haluna_island_people.png"))

    pics = [("brendan_rs", jonah_pic()), ("salon_maiden_anabel", nova_pic())] + [(c, picture(c)) for c in LOOKS]
    sheet = Image.new("RGBA", (8 * 196, (len(pics) + 7) // 8 * 196), (120, 176, 168, 255))
    for k, (name, im) in enumerate(pics):
        im.save(os.path.join(FRONT, name + ".png"), bits=4)
        sheet.alpha_composite(rgba(im, 3), (k % 8 * 196 + 2, k // 8 * 196 + 2))
    sheet.convert("RGB").save(os.path.join(ROOT, "docs", "haluna_trainer_farben.png"))
    print("townsfolk: %d sheets, %d pictures" % (len(shown), len(pics)))


if __name__ == "__main__":
    main()
