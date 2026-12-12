#!/usr/bin/env python3
"""
The island kings and queens, the Elite Four and the champion in the shaded Gen 3 style.

Every one of them is dressed for the island and the type:
  Koralia (water)  lagoon pareo, long coral waves, shell crown      Nox (dark)      night coat, black mane, white streak
  Sandro (ground)  desert king with turban and sand-coloured shirt  Mara (ghost)    pale long hair, ghost fires
  Helios (fire)    flame hair, jacket with a fire hem               Borea (ice)     fur hood, ice suit
  Falko (flying)   wing cape, wind-blown white hair, feathers       Draco (dragon)  horned headband, gold tunic, cape
  Flora (grass)    leaf robe, flower crown                          Aurelia (champion) sun crown, white and gold, cape
  Rocco (rock)     stone poncho, big beard, red headwrap
  Selene (psychic) midnight hair full of stars, moon tiara
  Perla (fairy)    pearl gown, hair bun with pearls

Poses come from figures of the base game (royals_base/); hair, crowns and clothes are drawn here.
Run from the repository root:  python3 tools/haluna_characters/royals.py
"""
import math
import os

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "royals_base")
FRONT = os.path.join(ROOT, "graphics", "trainers", "front_pics")
PEOPLE = os.path.join(ROOT, "graphics", "object_events", "pics", "people")
TAN = {1: (250, 208, 166), 2: (230, 170, 122), 3: (188, 122, 86), 4: (106, 62, 50)}
BLACK = (8, 8, 16)


class Pic:
    def __init__(self, name):
        src = Image.open(os.path.join(BASE, name + ".png"))
        self.im = Image.new("P", src.size, 0)
        self.im.putdata(list(src.getdata()))
        self.pal = (src.getpalette() + [0] * 48)[:48]
        self.px = self.im.load()
        self.w, self.h = src.size

    def colours(self, table):
        for i, c in table.items():
            self.pal[3 * i:3 * i + 3] = c
        return self

    def done(self):
        self.im.putpalette(self.pal + [0] * (768 - 48))
        return self.im

    def remap(self, box, table, keep=None):
        """colour numbers inside a box; keep = box that is left alone (the face)"""
        for y in range(max(0, box[1]), min(self.h, box[3])):
            for x in range(max(0, box[0]), min(self.w, box[2])):
                if keep and keep[0] <= x < keep[2] and keep[1] <= y < keep[3]:
                    continue
                self.px[x, y] = table.get(self.px[x, y], self.px[x, y])

    def clear(self, box, idx, keep=None):
        self.remap(box, {i: 0 for i in idx}, keep)

    def inner(self, box, idx, new):
        """recolours idx only where it is no outline (no empty pixel next to it)"""
        hits = []
        for y in range(box[1], box[3]):
            for x in range(box[0], box[2]):
                if self.px[x, y] == idx and all(
                        0 <= x + dx < self.w and 0 <= y + dy < self.h and self.px[x + dx, y + dy]
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    hits.append((x, y))
        for p in hits:
            self.px[p] = new

    def mass(self, poly, light, mid, dark, line, behind=False, strand=4, wave=2.0):
        """a lock of hair or a piece of cloth: outline, light from the left, strands"""
        mask = Image.new("1", (self.w, self.h), 0)
        ImageDraw.Draw(mask).polygon([tuple(p) for p in poly], fill=1, outline=1)
        m = mask.load()
        inside = lambda x, y: 0 <= x < self.w and 0 <= y < self.h and m[x, y]
        free = {(x, y) for y in range(self.h) for x in range(self.w)
                if m[x, y] and not (behind and self.px[x, y])}
        for x, y in free:
            edge = not all(inside(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                c = line
            else:
                row = [q for q in range(self.w) if m[q, y]]
                t = (x - row[0]) / max(1, row[-1] - row[0])
                s = 0 if t < 0.34 else 1 if t < 0.74 else 2
                if strand and (x + int(round(wave * math.sin(y / 3.0)))) % strand == 0:
                    s = min(2, s + 1)
                c = (light, mid, dark)[s]
            self.px[x, y] = c

    def art(self, x0, y0, text, behind=False):
        for y, row in enumerate(text.split()):
            for x, c in enumerate(row):
                if c != "." and 0 <= x0 + x < self.w and 0 <= y0 + y < self.h:
                    if not (behind and self.px[x0 + x, y0 + y]):
                        self.px[x0 + x, y0 + y] = 0 if c == "_" else int(c, 16)


# ================================================================ battle pictures
def koralia():
    p = Pic("phoebe")
    p.clear((18, 5, 45, 24), (12, 13), keep=(31, 20, 35, 24))
    p.remap((24, 8, 42, 20), {10: 13, 11: 10})
    p.mass([(27, 8), (31, 5), (36, 5), (40, 8), (43, 16), (46, 25), (44, 35), (41, 31), (39, 22), (28, 22),
            (27, 30), (23, 38), (18, 33), (21, 24), (22, 14)], 12, 13, 10, 10, behind=True)
    p.mass([(27, 13), (28, 8), (32, 5), (37, 6), (40, 12), (36, 12), (33, 11), (30, 13), (28, 17)], 12, 13, 10, 10)
    p.art(28, 3, "..B...B...B .BBB.BEB.BBB .BEBBBEBBBEB ..BBBBBBBBB")
    p.remap((26, 32, 34, 38), {1: 5, 2: 6, 3: 7})                     # pareo up to the chest
    p.art(29, 39, "..B.. BBEBB .BBB. .B.B.")                            # starfish clasp
    return p.colours({1: (240, 190, 146), 2: (212, 150, 106), 3: (166, 106, 74), 4: (96, 56, 46),
                      5: (84, 214, 220), 6: (44, 176, 196), 7: (26, 132, 166), 8: (20, 70, 110), 9: (190, 246, 240),
                      12: (255, 148, 124), 13: (224, 88, 88), 10: (136, 38, 58), 11: (255, 214, 104)}).done()


def sandro():
    p = Pic("brawly")
    face = (27, 11, 39, 21)
    p.clear((22, 2, 45, 22), (5, 6, 7, 8), keep=face)
    p.remap(face, {5: 8, 6: 8, 7: 8})
    p.mass([(39, 8), (43, 11), (45, 18), (46, 27), (42, 24), (39, 15)], 14, 9, 11, 4, behind=True, strand=3)
    p.mass([(26, 13), (24, 8), (27, 3), (33, 1), (39, 3), (42, 8), (40, 14), (37, 11), (32, 10), (28, 11)],
           14, 9, 11, 4, strand=0)
    p.art(26, 4, "...9.......9 ..9...9..99. .9..99.99... 9.99.......9")
    p.art(31, 5, ".A. AEA AAA .A.")
    p.art(29, 18, "8.....8 8888888 .88888.")                          # short beard
    p.art(30, 19, ".111.")
    p.art(29, 30, "A.A.A.A.A .A.A.A.A.")                               # woven belt of the shirt
    return p.colours({1: (214, 152, 106), 2: (182, 120, 80), 3: (142, 88, 60), 4: (82, 48, 38),
                      5: (190, 134, 92), 6: (156, 102, 70), 7: (116, 72, 54), 8: (58, 36, 34),
                      9: (224, 206, 170), 14: (252, 242, 216), 11: (168, 136, 100), 10: (255, 206, 72),
                      12: (236, 180, 92), 13: (196, 130, 58)}).done()


def helios():
    p = Pic("norman")
    p.clear((24, 0, 43, 17), (5, 6, 7, 8, 9), keep=(28, 9, 38, 17))
    p.remap((28, 9, 38, 17), {6: 10, 7: 10})
    p.mass([(27, 15), (24, 10), (26, 10), (23, 4), (28, 6), (28, 0), (32, 4), (35, 0), (36, 4), (41, 1), (40, 6),
            (44, 5), (41, 11), (42, 15), (39, 17), (38, 10), (34, 8), (29, 9)], 5, 12, 13, 10, strand=3)
    p.remap((29, 0, 37, 5), {12: 5})
    p.art(30, 15, "A..A .AA.")
    # fire along the hem of the jacket
    p.art(26, 32, "..5...C.....C... .55..CC5..C55C. .555C5555C5555. 5555555555555.")
    p.remap((16, 30, 24, 36), {12: 5, 13: 12})
    return p.colours({**TAN, 5: (255, 216, 92), 6: (104, 84, 88), 7: (70, 52, 60), 8: (42, 30, 38),
                      9: (230, 120, 60), 12: (244, 122, 52), 13: (210, 62, 40), 10: (118, 26, 34),
                      11: (120, 96, 92)}).done()


def falko():
    p = Pic("wallace")
    face = (29, 13, 38, 24)
    p.clear((26, 7, 50, 25), (7, 8, 9, 10, 11, 14), keep=face)
    p.remap(face, {7: 8, 9: 1})
    p.mass([(28, 22), (26, 16), (27, 10), (31, 6), (37, 5), (43, 8), (51, 6), (46, 11), (53, 13), (45, 15),
            (48, 20), (41, 18), (39, 23), (37, 14), (30, 14)], 14, 14, 9, 11, behind=True, strand=3)
    p.mass([(27, 15), (28, 9), (33, 6), (38, 8), (41, 14), (38, 14), (35, 12), (32, 15), (30, 12), (28, 18)],
           14, 14, 9, 11, strand=4)
    p.art(27, 11, "555555555555 666666666666")                          # headband with feathers
    p.art(37, 1, "....7.. ...77.5 ..778.5 .778.55 .78.556 .8.556. ..56...")
    return p.colours({**TAN, 5: (255, 218, 116), 6: (214, 156, 66), 13: (150, 98, 48), 12: (88, 54, 38),
                      7: (126, 208, 244), 8: (64, 148, 212), 10: (26, 74, 130), 9: (214, 226, 240),
                      11: (136, 152, 182)}).done()


def flora():
    p = Pic("erika")
    p.mass([(28, 7), (39, 7), (44, 14), (46, 26), (51, 38), (49, 50), (44, 40), (41, 24), (27, 24), (21, 34),
            (17, 30), (23, 22), (24, 12)], 8, 8, 9, 15, behind=True)
    p.remap((29, 8, 37, 13), {11: 8, 12: 8, 13: 8})
    # flower crown: hibiscus in the middle, plumerias and leaves beside it
    p.art(24, 3, "......6..CC..6... .6.EE.6CCCC6.EE.6 6AEE7E.C7CCAE7EEA .AEEEEACCCCAEEEEA ..AEEA.6CC6.AEEA. "
                  "..6A66A6AA6A66A6.")
    for x, y in ((24, 30), (22, 44), (24, 50), (43, 33), (45, 46), (21, 37)):
        p.art(x, y, ".D. D7D .D.")                                       # blossoms on the sleeves
    return p.colours({1: (250, 214, 176), 2: (232, 176, 130), 3: (192, 128, 90), 4: (98, 58, 44),
                      5: (214, 240, 150), 6: (146, 206, 98), 10: (66, 130, 58), 7: (255, 220, 100),
                      8: (164, 100, 60), 9: (110, 64, 46), 11: (44, 112, 70), 12: (240, 112, 160),
                      13: (78, 158, 92), 14: (255, 246, 240), 15: (36, 24, 28)}).done()


def rocco():
    p = Pic("wattson")
    p.clear((30, 3, 42, 11), (5, 9, 14, 15))
    p.mass([(25, 13), (25, 8), (29, 4), (35, 3), (40, 7), (41, 12), (37, 11), (31, 10)], 13, 13, 4, 4, strand=5)
    p.art(38, 9, "DD.. 4DDD .4D4 ..4.")
    p.mass([(25, 21), (39, 21), (41, 25), (38, 27), (38, 30), (35, 30), (33, 34), (31, 31), (28, 32), (27, 28), (24, 26)],
           14, 9, 9, 8, strand=0)
    for x, y in ((28, 24), (28, 25), (31, 26), (31, 27), (31, 28), (34, 24), (34, 25), (36, 27), (36, 28), (33, 30), (38, 24)):
        p.px[x, y] = 7 if x > 30 else 9
    for x in range(20, 40):                                              # woven band on the poncho
        for y, c in ((35, 10), (36, 13 if x % 4 < 2 else 10), (37, 10 if x % 4 < 2 else 13), (38, 10)):
            if p.px[x, y] in (5, 6):
                p.px[x, y] = c
    p.art(41, 26, ".E. E9E 969")                                         # crystal on the shoulder
    return p.colours({1: (226, 168, 122), 2: (196, 136, 96), 3: (152, 98, 70), 4: (110, 38, 34),
                      5: (150, 134, 126), 6: (116, 100, 96), 7: (84, 70, 72), 8: (52, 42, 48),
                      10: (226, 168, 94), 11: (174, 118, 66), 12: (78, 50, 44), 13: (206, 78, 56),
                      9: (208, 202, 198), 14: (246, 242, 236)}).done()


def selene():
    p = Pic("sabrina")
    p.clear((42, 10, 53, 22), (2, 9))
    p.mass([(39, 8), (44, 8), (50, 13), (55, 24), (56, 38), (51, 52), (46, 47), (47, 34), (45, 24), (41, 16)],
           6, 7, 8, 1, strand=3)
    p.mass([(27, 13), (30, 13), (30, 24), (28, 34), (24, 38), (25, 24)], 6, 7, 8, 1, behind=True)
    p.art(31, 5, "F......F FF....FF .FF..FF. ..FFFF.. ...FF...")          # moon tiara
    for x, y in ((47, 17), (51, 24), (49, 31), (53, 36), (50, 43), (29, 11), (27, 22), (41, 11)):
        p.px[x, y] = 15
    p.art(49, 26, ".F. F2F .F.")
    p.remap((28, 20, 48, 40), {3: 3})
    return p.colours({1: (16, 12, 36), 3: (214, 168, 248), 4: (162, 108, 220), 5: (104, 62, 164),
                      6: (94, 104, 200), 7: (60, 66, 154), 8: (36, 38, 104), 9: (206, 206, 224),
                      15: (255, 228, 120), 13: (226, 176, 70), 10: (255, 222, 192), 14: (246, 192, 150),
                      12: (214, 142, 108), 11: (96, 60, 74)}).done()


def perla():
    p = Pic("glacia")
    p.mass([(29, 8), (34, 10), (37, 17), (37, 25), (34, 29), (33, 21), (30, 18)], 9, 10, 11, 11, behind=True, strand=3)
    p.mass([(17, 12), (19, 15), (17, 22), (13, 26), (11, 20), (13, 14)], 9, 10, 11, 11, behind=True, strand=3)
    p.mass([(26, 5), (25, 1), (29, 0), (34, 0), (36, 4), (34, 8), (29, 8)], 9, 10, 11, 11, strand=3)
    p.art(19, 2, ".E...E...E .9E.EEE.E9 ..EEE6EEE. ...E666E..")            # shell tiara
    for x, y in ((18, 8), (20, 7), (30, 7), (32, 9), (13, 22), (36, 23), (28, 2), (32, 3)):
        p.px[x, y] = 14
    for x, y in ((24, 44), (29, 47), (34, 43), (38, 49), (31, 53), (25, 51), (41, 46)):
        p.art(x, y, "CE DC")                                                # pearls on the gown
    return p.colours({1: (255, 224, 200), 2: (248, 194, 158), 3: (216, 146, 118), 4: (116, 64, 70),
                      5: (170, 158, 190), 6: (252, 178, 210), 7: (230, 126, 176), 8: (160, 70, 128),
                      9: (255, 240, 248), 10: (236, 196, 236), 11: (172, 120, 180), 12: (236, 240, 252),
                      13: (206, 206, 230)}).done()


def nox():
    p = Pic("juan")
    face = (28, 6, 37, 17)
    p.clear((25, 0, 43, 15), (9, 10, 11, 12, 13, 14, 15), keep=face)
    p.remap((27, 12, 37, 17), {9: 3, 11: 3, 10: 3})
    p.mass([(27, 14), (24, 22), (22, 18), (24, 8), (28, 2), (34, 0), (40, 2), (44, 9), (45, 20), (43, 30), (40, 26),
            (39, 14), (36, 8), (29, 8)], 8, 9, 15, 15, behind=True, strand=3)
    p.mass([(25, 11), (28, 3), (34, 1), (40, 4), (42, 12), (42, 22), (39, 18), (38, 12), (37, 16), (35, 11), (34, 6),
            (30, 6), (27, 8)], 8, 9, 15, 15, strand=3)
    for x, y in ((35, 3), (36, 4), (37, 5), (38, 7), (39, 9), (39, 10), (40, 12), (40, 13), (41, 15), (41, 16), (41, 18),
                 (36, 3), (37, 4), (38, 6), (39, 8), (40, 11), (41, 14), (42, 17)):
        p.px[x, y] = 14
    p.art(32, 17, "555 .5.")
    return p.colours({1: (236, 206, 190), 2: (206, 166, 150), 3: (160, 118, 112), 4: (84, 54, 62),
                      7: (112, 100, 144), 8: (72, 62, 100), 9: (38, 32, 58), 5: (240, 70, 84), 6: (164, 36, 58),
                      12: (90, 20, 42), 10: (150, 146, 170), 11: (96, 90, 116), 13: (200, 196, 214)}).done()


def mara():
    p = Pic("anabel")
    face = (29, 14, 39, 22)
    p.clear((24, 2, 45, 22), (5, 6, 7, 8, 15), keep=face)
    p.remap(face, {5: 4, 6: 4, 7: 4, 8: 4})
    p.mass([(27, 10), (30, 4), (35, 2), (40, 5), (43, 12), (46, 24), (49, 36), (46, 47), (42, 40), (41, 24), (28, 23),
            (27, 36), (22, 46), (19, 38), (23, 26), (25, 16)], 14, 9, 11, 8, behind=True)
    p.mass([(27, 18), (26, 10), (30, 4), (35, 2), (40, 5), (42, 12), (41, 18), (39, 13), (36, 12), (34, 15), (32, 11),
            (29, 13)], 14, 9, 11, 8)
    p.art(27, 4, "...D.... ..DAD... .DACAD.. ..DAD... ...D....")                # ghost orchid
    flame = "...A... ..AA... ..ACA.. .ACCA.. .ACEA.. ACEECA. ACEECA. .ACCA.. ..AA..."
    p.art(9, 17, flame)
    p.art(52, 24, flame)
    p.art(14, 5, "..A. .AC. ACEA .AA.")
    return p.colours({1: (244, 226, 226), 2: (222, 192, 200), 3: (174, 140, 158), 4: (84, 60, 88),
                      5: (124, 98, 170), 6: (92, 68, 136), 7: (64, 46, 102), 8: (38, 26, 66),
                      9: (206, 200, 232), 11: (148, 138, 190), 10: (84, 220, 196), 12: (176, 250, 226),
                      13: (44, 150, 150)}).done()


def borea():
    p = Pic("winona")
    p.clear((15, 2, 25, 13), (10, 12, 13, 8))
    p.clear((37, 2, 46, 13), (10, 12, 13, 8))
    p.remap((24, 3, 40, 10), {10: 6, 12: 5, 13: 6})
    p.mass([(21, 14), (21, 7), (26, 2), (32, 0), (38, 3), (42, 9), (42, 18), (38, 24), (24, 24), (21, 20)],
           14, 14, 9, 7, behind=True, strand=3, wave=1)
    for y in range(0, 25):                                                  # fluffy rim of the hood
        for x in range(19, 44):
            if p.px[x, y] == 7 and (x + y) % 3 == 0 and (x < 24 or x > 38 or y < 3):
                p.px[x, y] = 9
    p.remap((36, 14, 60, 28), {10: 7, 12: 14, 13: 9})                        # white scarf
    p.art(28, 4, "..B.. B.B.B .BEB. B.B.B ..B..")                            # snow crystal
    p.remap((24, 36, 40, 42), {11: 11})
    return p.colours({1: (255, 232, 220), 2: (246, 204, 188), 3: (212, 156, 148), 4: (92, 76, 110),
                      5: (204, 236, 252), 6: (146, 200, 240), 7: (84, 142, 204), 8: (36, 66, 120),
                      9: (204, 224, 242), 10: (84, 142, 204), 12: (236, 246, 255), 13: (186, 212, 238),
                      11: (74, 214, 244)}).done()


def draco():
    p = Pic("lance")
    face = (25, 13, 37, 22)
    p.clear((20, 1, 41, 16), (8, 9, 10, 11, 12), keep=face)
    p.remap(face, {8: 5, 9: 5, 10: 5, 12: 1})
    p.clear((20, 1, 41, 8), (1, 2, 15))
    p.mass([(23, 17), (21, 14), (18, 12), (22, 9), (20, 4), (26, 6), (28, 1), (32, 5), (36, 1), (38, 6), (43, 5),
            (41, 11), (44, 14), (39, 18), (37, 13), (33, 12), (30, 13), (26, 12)], 7, 6, 5, 15, strand=3)
    p.art(22, 9, "AAAAAAAAAAAAAAAAAA 999999999999999999")                     # headband
    p.art(30, 8, ".C. CEC .C.")
    p.art(15, 0, ".F...... FEF..... FEDF.... FEEDF... .FEEDF.. ..FEEDF. ...FEEDF ....FFFF")
    p.art(40, 0, "......F. .....FEF ....FDEF ...FDEEF ..FDEEF. .FDEEF.. FDEEF... FFFF....")
    return p.colours({1: (246, 204, 160), 2: (222, 162, 114), 3: (176, 112, 78), 4: (112, 34, 44),
                      5: (22, 54, 66), 6: (38, 96, 104), 7: (92, 168, 158), 8: (154, 96, 30), 9: (212, 150, 46),
                      10: (244, 194, 74), 12: (255, 230, 140), 13: (198, 190, 170), 14: (250, 246, 230),
                      11: (150, 54, 58)}).done()


def aurelia():
    p = Pic("lucy")
    hair = (25, 0, 59, 40)
    # flowing honey-coloured hair
    for y in range(0, 40):
        for x in range(24, 59):
            is_hair = y < 13 or x > 41 or (x > 37 and y < 21)
            if is_hair and p.px[x, y] in (8, 12, 9, 15) and not (29 <= x <= 37 and 7 <= y <= 16):
                p.px[x, y] = {8: 8, 12: 12, 9: 11, 15: 10}[p.px[x, y]]
    p.inner((38, 5, 58, 32), 10, 8)
    for y in range(5, 32):
        for x in range(40, 57):
            if p.px[x, y] == 8 and (x - y // 2) % 5 == 0:
                p.px[x, y] = 12
    # white and gold suit
    p.remap((20, 33, 48, 64), {8: 14})
    p.inner((20, 33, 48, 64), 15, 9)
    for y in range(23, 33):
        for x in range(29, 38):
            if p.px[x, y] in (1, 2, 3, 11, 8):
                p.px[x, y] = 14 if x < 34 else 9
    p.art(29, 31, "BBBBBBBB 66666666")
    p.remap((28, 12, 42, 24), {10: 13, 5: 14, 6: 9, 7: 13})
    # cape
    p.mass([(38, 22), (44, 25), (50, 36), (54, 50), (53, 61), (47, 59), (44, 61), (41, 50), (39, 36)],
           13, 13, 4, 4, behind=True, strand=4, wave=1)
    p.mass([(27, 22), (29, 30), (27, 44), (22, 56), (17, 58), (21, 42), (24, 32)], 13, 13, 4, 4, behind=True, strand=4,
           wave=1)
    p.art(29, 0, "..B..B..B.. .BB.BBB.BB. .BBBB5BBBB. .6BB555BB6. ..666566666.")   # sun crown
    return p.colours({1: (250, 212, 172), 2: (230, 174, 126), 3: (188, 124, 88), 4: (22, 92, 112),
                      5: (255, 238, 150), 6: (220, 154, 52), 7: (148, 92, 36), 11: (255, 206, 84),
                      12: (232, 170, 96), 8: (184, 112, 60), 10: (104, 56, 38), 13: (52, 180, 184),
                      9: (214, 218, 232), 14: (255, 252, 244)}).done()


PICS = {
    "koralia": ("leader_roxanne", koralia), "sandro": ("leader_brawly", sandro), "helios": ("leader_flannery", helios),
    "falko": ("leader_winona", falko), "flora": ("leader_wattson", flora), "rocco": ("leader_norman", rocco),
    "selene": ("leader_tate_and_liza", selene), "perla": ("leader_juan", perla), "nox": ("elite_four_sidney", nox),
    "mara": ("elite_four_phoebe", mara), "borea": ("elite_four_glacia", borea), "draco": ("elite_four_drake", draco),
    "aurelia": ("champion_wallace", aurelia),
}


# ================================================================ overworld sheets
# colour roles: 1-4 skin | 5-7 hair or headgear | 8-A clothes | B-D accents | E white | F black
VIEWS = "duldduull"
SAB = {9: 5, 10: 6, 8: 5}                      # long straight hair (Sabrina template)


class Ow(Pic):
    """head of one template on the body of another one; both re-indexed to the roles above"""

    def __init__(self, head, hmap, body, bmap, neck=(22, 22, 22), hair_black=False, over=()):
        h, b = Pic("ow_" + head), Pic("ow_" + body)
        self.im = Image.new("P", b.im.size, 0)
        self.px, self.w, self.h, self.pal = self.im.load(), b.w, b.h, [115, 197, 164] + [0] * 45
        self.n = b.w // 16
        for f in range(self.n):
            v, w = "dul".index(VIEWS[f]), int(f > 2)
            for y in range(32):
                for x in range(f * 16, f * 16 + 16):
                    hv = h.px[x, y] if x < h.w else 0
                    if y < neck[v] + w or any(v == o[0] and x % 16 >= o[1] and y < o[2] + w and hv for o in over):
                        c = hmap.get(hv, hv)
                        if hv == 15 and hair_black and not self.eye(h, x, y):
                            c = 7
                    else:
                        c = bmap.get(b.px[x, y], b.px[x, y])
                    self.px[x, y] = c

    @staticmethod
    def eye(h, x, y):
        return 0 < x < h.w - 1 and h.px[x - 1, y] in (1, 2, 3) and h.px[x + 1, y] in (1, 2, 3)

    def put(self, view, x, y, text):
        """draws into every frame with this view; the head is one pixel lower while walking"""
        for f in range(self.n):
            if VIEWS[f] in view:
                for j, row in enumerate(text.split()):
                    for i, c in enumerate(row):
                        if c != "." and 0 <= x + i < 16 and 0 <= y + j + (f > 2) < 32:
                            self.px[f * 16 + x + i, y + j + (f > 2)] = 0 if c == "_" else int(c, 16)
        return self

    def swap(self, view, box, table):
        for f in range(self.n):
            if VIEWS[f] in view:
                w = int(f > 2)
                self.remap((f * 16 + box[0], box[1] + w, f * 16 + box[2], box[3] + w), table)
        return self


OW_TAN = {1: (255, 218, 178), 2: (240, 186, 140), 3: (206, 142, 104), 4: (116, 68, 56)}
OW_DARK = {1: (222, 162, 116), 2: (194, 132, 90), 3: (152, 96, 66), 4: (86, 50, 40)}


def ow_koralia():
    p = Ow("beauty", {8: 5, 9: 6, 10: 7, 15: 7}, "phoebe", {5: 6, 6: 7, 11: 5, 12: 6, 13: 7})
    p.swap("d", (6, 18, 10, 20), {7: 15}).swap("l", (4, 18, 7, 20), {7: 15})
    p.put("dul", 5, 9, "B.BB.B BBEEBB")
    p.put("d", 10, 27, "B")
    return p.colours({1: (246, 196, 150), 2: (222, 160, 114), 3: (180, 118, 84), 4: (104, 60, 50),
                      5: (255, 160, 136), 6: (232, 98, 94), 7: (146, 44, 62), 8: (96, 222, 226), 9: (44, 168, 192),
                      10: (20, 74, 114), 11: (255, 214, 104)})


def ow_sandro():
    p = Ow("norman", {5: 13, 6: 13, 7: 13, 10: 13, 15: 15}, "brawly", {11: 8, 12: 9, 13: 10, 5: 14, 6: 14, 7: 10})
    p.swap("dul", (0, 25, 16, 29), {14: 12, 10: 13})
    cap = ".....777777..... ...7755555577... ..755566555567.. ..756655665567.. .7565%s556667. .7656%s665667. ..777777777777.."
    p.put("d", 0, 9, cap % ("5BB", "6BB")).put("u", 0, 9, cap % ("566", "655"))
    p.put("u", 8, 16, "7667 7567 7567 .767 .77.")
    p.put("l", 0, 9, "......77777..... ....7755555677.. ...755566555667. ...756655665567. ...75BB56665667. "
                     "...7BB665556667. ...777777777777.")
    p.put("l", 11, 16, "7667 7567 .767 .767 ..7.")
    p.put("l", 13, 21, "___ ___ ___")
    p.put("d", 5, 20, "D2332D DDDDDD").put("l", 4, 20, "D2.DD DDDDD")
    return p.colours({**OW_DARK, 5: (252, 242, 216), 6: (222, 202, 166), 7: (134, 98, 70), 8: (244, 194, 106),
                      9: (206, 142, 64), 10: (136, 86, 44), 11: (255, 196, 48), 12: (160, 106, 72), 13: (60, 36, 34)})


def ow_helios():
    p = Ow("brawly", {}, "norman", {11: 8, 12: 9, 13: 10, 7: 13, 6: 12, 5: 12, 14: 11})
    p.im = p.im.crop((0, 0, 48, 32))
    p.px, p.w, p.n = p.im.load(), 48, 3
    p.put("du", 4, 25, "8.B..B.8 BBBBBBBB").put("l", 5, 26, "BB..BB")
    return p.colours({**OW_TAN, 5: (255, 220, 96), 6: (246, 130, 50), 7: (190, 44, 36), 8: (244, 122, 52),
                      9: (210, 62, 40), 10: (118, 26, 34), 11: (255, 216, 92), 12: (96, 78, 84), 13: (50, 36, 44)})


def ow_falko():
    p = Ow("steven", {11: 14, 12: 5, 13: 6}, "wallace", {5: 8, 6: 9, 7: 10, 8: 11, 9: 12, 10: 13, 11: 5, 12: 6, 13: 6},
           neck=(21, 21, 21))
    p.im = p.im.crop((0, 0, 48, 32))
    p.px, p.w, p.n = p.im.load(), 48, 3
    p.put("du", 2, 14, "BBBBBBBBBBBB").put("l", 2, 14, "BBBBBBBBBBBB")
    p.put("l", 12, 20, "____ ____ ____")
    p.put("d", 11, 7, "...8 ..89 .898 .89. 89..").put("u", 1, 7, "8... 98.. 898. .98. ..98")
    p.put("l", 10, 7, "...8. ..898 .898. .89.. 89...")
    return p.colours({**OW_TAN, 5: (222, 232, 246), 6: (126, 144, 180), 8: (134, 212, 246), 9: (64, 148, 212),
                      10: (26, 74, 130), 11: (255, 214, 110), 12: (214, 156, 66), 13: (120, 76, 42)})


def ow_flora():
    p = Ow("erika", {9: 5, 10: 6, 13: 7, 11: 5, 12: 6}, "erika",
           {5: 8, 6: 9, 7: 10, 11: 12, 12: 10, 13: 13}, neck=(24, 24, 24), hair_black=True)
    crown = "...E...CC...E... ..EBE.CBBC.EBE.. ..9E9A9CC9A9E9.. ...9.9A99A9.9..."
    p.put("du", 0, 11, crown).put("l", 0, 11, "...E..CC..E..... ..EBECBBCEBE.... ..9E9ACC9AE9A... ...9.9A99A9.9...")
    return p.colours({**OW_TAN, 5: (186, 118, 70), 6: (136, 80, 52), 7: (66, 38, 36), 8: (206, 238, 144),
                      9: (134, 198, 92), 10: (52, 118, 60), 11: (255, 220, 100), 12: (240, 112, 160),
                      13: (34, 82, 54)})


def ow_rocco():
    p = Ow("hiker", {5: 6, 6: 6, 11: 12}, "hiker", {12: 5}, neck=(26, 26, 26))
    p.put("dul", 0, 10, "________________ ________________ ________________ ________________ ________________ "
                        "________________ ________________ ________________".replace("________________ " * 7, ""))
    for v in "dul":
        for k in range(10, 17):
            p.put(v, 0, k, "_" * 16)
    wrap = "......7777...... ....77666677.... ...7666666667... ..766666666667.. ..767766667767.. ..777777777777.."
    p.put("du", 0, 10, wrap).put("l", 0, 10, wrap).put("l", 13, 14, "77 .7")
    p.put("d", 0, 16, "..D111111111D... .42D31111113D24.").put("d", 11, 16, "1D")
    p.put("u", 0, 16, "..DCCCCCCCCCCD.. .4DCCCCCCCCCCD4.")
    p.put("l", 0, 16, "..411111CCCCCD.. ..411111DCCCCD..")
    p.put("d", 4, 19, "B222222B BEBEEBEB CBBEEBBC .CBBBBC. ..CBBC..")
    p.put("l", 3, 20, "BEBB BEBBC .BBBC .CBC")
    p.put("du", 4, 25, "65655656").put("l", 5, 25, "656")
    return p.colours({1: (238, 184, 138), 2: (212, 152, 110), 3: (168, 112, 80), 4: (94, 56, 48),
                      5: (228, 172, 98), 6: (214, 84, 60), 7: (122, 40, 36), 8: (178, 168, 160), 9: (136, 126, 122),
                      10: (66, 56, 62), 11: (210, 204, 200), 12: (150, 142, 144), 13: (62, 52, 58),
                      14: (250, 248, 242)})


def ow_selene():
    b = {9: 5, 10: 6, 5: 11, 6: 11, 7: 10, 11: 8, 12: 9, 13: 10}
    p = Ow("sabrina", SAB, "sabrina", b, neck=(24, 24, 24), hair_black=True)
    p.swap("u", (3, 24, 13, 28), {15: 7}).swap("l", (9, 24, 14, 28), {15: 7})
    p.put("d", 5, 13, "B....B BB..BB .BBBB. ..BB..")
    p.put("u", 5, 15, "B....... .....B.. ........ ..B..... .......B ........ .B...B..")
    p.put("l", 4, 13, "B.... BB... ......B .... ........B ..... .......B ..... .........B")
    return p.colours({**OW_TAN, 5: (106, 116, 214), 6: (62, 66, 156), 7: (26, 26, 76), 8: (206, 156, 246),
                      9: (148, 94, 208), 10: (72, 44, 122), 11: (255, 228, 120)})


def ow_perla():
    p = Ow("woman_4", {11: 5, 12: 6, 13: 7, 8: 14, 9: 12, 10: 13, 5: 8, 6: 9, 7: 10}, "woman_4",
           {5: 8, 6: 9, 7: 10, 8: 14, 9: 12, 10: 13, 11: 9, 12: 10, 13: 10}, neck=(25, 25, 24))
    p.put("du", 5, 7, ".7777. 755667 755667 766667").put("l", 8, 7, "..77. .7557 75567 .7667")
    p.put("d", 5, 13, "BEBBEB").put("l", 3, 13, "BEBB")
    p.put("d", 1, 21, "E............E").put("du", 5, 27, "E..E.E").put("l", 6, 27, "E.E")
    return p.colours({1: (255, 226, 204), 2: (250, 200, 166), 3: (220, 152, 124), 4: (122, 68, 74),
                      5: (255, 232, 246), 6: (234, 188, 230), 7: (150, 96, 158), 8: (255, 190, 216),
                      9: (236, 132, 180), 10: (158, 66, 124), 11: (255, 220, 110), 12: (214, 212, 238),
                      13: (146, 134, 176)})


def ow_nox():
    p = Ow("lucy", {12: 5, 13: 6, 9: 6, 8: 6}, "juan", {8: 12, 9: 12, 10: 13, 11: 14, 12: 8, 13: 9, 15: 10},
           neck=(22, 26, 22), over=((2, 9, 26),))
    p.im = p.im.crop((0, 0, 48, 32))
    p.px, p.w, p.n = p.im.load(), 48, 3
    for x, y in ((9, 12), (10, 12), (10, 13), (11, 13), (11, 14), (12, 15), (12, 16)):
        p.put("d", x, y, "E")
    for x, y in ((5, 12), (4, 13), (4, 14), (3, 15), (3, 16), (3, 17), (3, 18), (4, 19), (4, 20), (4, 21)):
        p.put("u", x, y, "E")
    for x, y in ((9, 12), (10, 13), (11, 14), (12, 15), (12, 16), (13, 17), (13, 18), (13, 19), (13, 20)):
        p.put("l", x, y, "E")
    return p.colours({1: (244, 218, 202), 2: (222, 184, 168), 3: (176, 132, 124), 4: (92, 60, 68),
                      5: (84, 74, 112), 6: (46, 40, 68), 8: (126, 114, 160), 9: (82, 72, 112), 10: (34, 28, 50),
                      12: (236, 66, 82), 13: (140, 28, 50)})


def ow_mara():
    p = Ow("sabrina", SAB, "anabel", {5: 9, 6: 9, 7: 10, 11: 11, 12: 12, 15: 10}, neck=(24, 27, 24), hair_black=True,
           over=((2, 9, 27),))
    p.im = p.im.crop((0, 0, 48, 32))
    p.px, p.w, p.n = p.im.load(), 48, 3
    p.put("d", 3, 13, ".C.. CBC. .CBC ..C.").put("l", 5, 13, ".C.. CBC. .C..")
    for v, x in (("d", 13), ("u", 0), ("l", 0)):
        p.put(v, x, 8, ".C. .CC CBC CEC .C.")
    return p.colours({1: (250, 236, 236), 2: (228, 202, 210), 3: (184, 150, 168), 4: (96, 70, 100),
                      5: (238, 234, 252), 6: (196, 188, 226), 7: (84, 66, 124), 8: (146, 118, 196),
                      9: (104, 76, 152), 10: (44, 30, 74), 11: (176, 250, 226), 12: (70, 204, 182)})


def ow_borea():
    m = {8: 14, 9: 9, 10: 9, 13: 6, 11: 14, 12: 9}
    p = Ow("winona", m, "winona", m)
    for v in "du":
        p.put(v, 0, 10, "________________ ___..........___ ___..........___ ___..........___ __............__ __............__")
        p.put(v, 0, 9, ".....9EEE9...... ...9EEEEEEE9.... ..9EE966669EE9.. .9EE.......9EE9. .EE9........9EE.")
        for y in range(14, 22):
            p.put(v, 1, y, "9E" if y % 2 else "EE").put(v, 13, y, "E9" if y % 2 else "EE")
        p.put(v, 2, 22, "9E........E9")
    p.put("l", 12, 11, "____ ____ ____ ____ ____ ____")
    p.put("l", 0, 9, "....9EEEE9...... ...9EEEE55669... ...EE9555555669. ..9EE5555556669. ..EE955555666679 ..9EE55555666679 "
                     "...9EE5556666679")
    for y in range(16, 22):
        p.put("l", 6, y, ("9EE" if y % 2 else "EE9") + "556667"[: 6])
    p.put("l", 6, 22, "9EE9667")
    p.put("d", 6, 12, ".C..C. CECCEC .CEEC. ..CC..")
    return p.colours({1: (255, 236, 226), 2: (250, 212, 198), 3: (218, 166, 158), 4: (98, 82, 116),
                      5: (192, 230, 252), 6: (122, 184, 234), 7: (44, 84, 150), 9: (188, 212, 238),
                      12: (70, 196, 238)})


def ow_draco():
    p = Ow("lance", {8: 5, 9: 6, 10: 7, 11: 8, 12: 9, 13: 10}, "lance",
           {8: 11, 9: 12, 10: 13, 11: 8, 12: 9, 13: 10}, neck=(24, 24, 24))
    p.put("du", 3, 16, "BBBBBBBBBB CCCCCCCCCC").put("l", 3, 16, "BBBBBBBBBBB CCCCCCCCCCC").put("d", 7, 16, "EE")
    p.put("du", 0, 8, "FE............EF FEE..........EEF .FEE........EEF. ..FEEF....FEEF..")
    p.put("l", 7, 7, "......FE ....FEEF ...FEEF. ..FEEF.. ..FFF...")
    return p.colours({**OW_TAN, 5: (96, 176, 164), 6: (40, 108, 112), 7: (16, 48, 60), 8: (206, 84, 80),
                      9: (156, 48, 56), 10: (88, 26, 38), 11: (250, 204, 84), 12: (206, 144, 46), 13: (112, 66, 30)})


def ow_aurelia():
    p = Ow("daisy", {8: 11, 9: 12, 13: 7, 10: 7}, "daisy", {8: 14, 9: 13, 10: 10, 7: 10, 13: 10}, neck=(24, 25, 24),
           hair_black=True)
    p.swap("dul", (0, 14, 16, 20), {11: 5, 12: 6})
    p.swap("u", (2, 25, 14, 31), {14: 8, 13: 9})                          # cape
    p.swap("d", (3, 27, 5, 31), {14: 8, 13: 9}).swap("d", (11, 27, 13, 31), {14: 8, 13: 9})
    p.swap("l", (9, 24, 14, 31), {14: 8, 13: 9, 15: 9})
    p.put("d", 6, 26, "BBBB").put("d", 7, 24, "BB")
    p.put("dul", 4, 9, "B..BB..B BB.BB.BB CBBEEBBC .CCCCCC.")
    return p.colours({**OW_TAN, 5: (246, 190, 112), 6: (206, 134, 72), 7: (114, 62, 40), 8: (84, 206, 206),
                      9: (40, 154, 164), 10: (18, 78, 98), 11: (255, 214, 88), 12: (214, 146, 46),
                      13: (214, 218, 234)})


SHEETS = {
    "koralia": ("gym_leaders/roxanne", ow_koralia), "sandro": ("gym_leaders/brawly", ow_sandro),
    "helios": ("gym_leaders/flannery", ow_helios), "falko": ("gym_leaders/winona", ow_falko),
    "flora": ("gym_leaders/wattson", ow_flora), "rocco": ("gym_leaders/norman", ow_rocco),
    "selene": ("gym_leaders/tate", ow_selene), "perla": ("gym_leaders/juan", ow_perla),
    "nox": ("elite_four/sidney", ow_nox), "mara": ("elite_four/phoebe", ow_mara),
    "borea": ("elite_four/glacia", ow_borea), "draco": ("elite_four/drake", ow_draco),
    "aurelia": ("wallace", ow_aurelia),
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
    prev = Image.new("RGBA", (5 * 330, 3 * 450), (120, 176, 168, 255))
    for k, (key, (name, draw)) in enumerate(PICS.items()):
        pic = draw()
        pic.save(os.path.join(FRONT, name + ".png"), bits=4)
        x, y = k % 5 * 330, k // 5 * 450
        prev.alpha_composite(rgba(pic, 5), (x + 5, y + 5))
        ow = SHEETS[key][1]()
        ow.colours({14: (255, 255, 255)} if ow.pal[42:45] == [0, 0, 0] else {}).colours({15: (16, 12, 24)})
        sheet = ow.done()
        sheet.save(os.path.join(PEOPLE, SHEETS[key][0] + ".png"), bits=4)
        prev.alpha_composite(rgba(sheet.crop((0, 5, 48, 32)), 4), (x + 70, y + 330))
    prev.convert("RGB").save(os.path.join(ROOT, "docs", "haluna_royals.png"))
    print("royals: %d pictures, %d sheets" % (len(PICS), len(SHEETS)))


if __name__ == "__main__":
    main()
