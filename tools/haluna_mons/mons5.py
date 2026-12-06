"""The three legendary guardians of Haluna (read by draw.py and gen_species.py).

GEZEITORA  water/dragon  the tide: a sea serpent with the Tide Stone on its brow
SELENARA   fairy/ghost   the moon: a moth spirit with crescent-moon wings
SOLKOA     fire/steel    the sun:  a bronze ram with a burning sun disc between its horns
Same rules as mons.py / mons2.py / mons3.py.
"""
import math
from engine import Region, E, P, L, X, mirror
from mons import eye, leaf
from mons3 import mk, flame


def sym(prims, axis=32):
    return prims + mirror(prims, axis)


def arc_pts(cx, cy, r, a0, a1, n=10):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * r, cy + math.sin(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]


def crescent(cx, cy, r, a0, a1, thick):
    """A thin crescent band (antennae, brow mark): outer arc r, inner arc pulled in, pointed ends."""
    outer = arc_pts(cx, cy, r, a0, a1, 12)
    mid = (a0 + a1) / 2
    icx, icy = cx + math.cos(mid) * -thick * 0.6, cy + math.sin(mid) * -thick * 0.6
    inner = arc_pts(icx, icy, r - thick * 0.4, a1, a0, 12)
    return outer + inner


def moon(cx, cy, r, toward, d, r2, n=14):
    """A filled crescent moon: disc (cx, cy, r) minus the disc of radius r2 whose centre lies d away
    in the direction 'toward' (radians). The bite faces 'toward'."""
    ix, iy = cx + math.cos(toward) * d, cy + math.sin(toward) * d
    ti = math.acos(max(-1, min(1, (r * r + d * d - r2 * r2) / (2 * r * d))))
    pi_ = math.acos(max(-1, min(1, (r * r - d * d - r2 * r2) / (2 * d * r2))))
    pts = []
    for i in range(n + 1):
        a = toward + ti + (2 * math.pi - 2 * ti) * i / n
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    for i in range(n + 1):
        a = toward + (2 * math.pi - pi_) - (2 * math.pi - 2 * pi_) * i / n
        pts.append((ix + math.cos(a) * r2, iy + math.sin(a) * r2))
    return pts


# ------------------------------------------------------------------ GEZEITORA  water/dragon
TIDE_REG = {'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7, tex='plates'), 'fin': Region(8, 9, 10, 9),
            'foam': Region(10, flat=True), 'gem': Region(11, 12, 13, 12), 'line': Region(5, flat=True),
            'glow': Region(15, flat=True)}


def gezeitora_front(f):
    t = 1 if f else 0
    p = []
    # coils resting in the surf
    p += [L([(6, 58), (14, 61), (26, 61), (36, 58)], 6, 'body', 'coil')]
    p += [P([(56, 50), (63, 40 - t), (60, 54)], 'fin', 'coil'), L([(36, 58), (48, 57), (56, 51)], 5, 'body', 'coil')]
    p += [L([(14, 60), (26, 60)], 1, 'belly', 'coil')]
    # foam around the coils
    for x0 in (4, 18, 32, 46):
        p += [E(x0 + 4, 62, 5, 2, 'foam', 'coil')]
    # rising neck in an S
    p += [L([(36, 56), (44, 46), (42, 36), (34, 28)], 9, 'body', 'neck')]
    p += [L([(37, 54), (43, 46), (41, 37), (34, 30)], 4, 'belly', 'neck')]
    # back fins along the neck
    for (x0, y0, x1, y1) in ((48, 48, 56, 42), (48, 40, 56, 32), (44, 32, 50, 22)):
        p += [P(leaf(x0, y0, x1, y1 - t, 3), 'fin', 'neck')]
    # head
    p += [E(30, 20, 13, 10, 'body', 'head'), E(22, 25, 9, 5, 'body', 'head'), E(24, 27, 7, 3, 'belly', 'head')]
    # ear fins
    p += [P([(18, 16), (4, 6 - t), (8, 14), (2, 18 - t), (16, 20)], 'fin', 'head')]
    p += [P([(42, 16), (58, 6 - t), (54, 14), (60, 18 - t), (44, 20)], 'fin', 'head')]
    p += [L([(16, 17), (6, 9 - t)], 1, 'foam', 'head'), L([(44, 17), (56, 9 - t)], 1, 'foam', 'head')]
    # the Tide Stone on the brow
    p += [P([(30, 6), (35, 11), (30, 16), (25, 11)], 'gem', 'head'), X(29, 9, 'glow', 'head'), X(28, 10, 'glow', 'head')]
    p += eye(24, 19, 3, 3.5, -1) + eye(36, 19, 3, 3.5, -1)
    p += [L([(16, 27), (26, 28)], 1, 'line', 'head'), E(15, 25, 1, 1, 'dark', 'head')]
    # whiskers of foam
    p += [L([(14, 27), (6, 32 + t), (2, 30 + t)], 1, 'foam', 'head')]
    return p


def gezeitora_back(f):
    t = 1 if f else 0
    p = [L([(4, 60), (16, 62), (32, 62), (50, 58), (60, 50)], 7, 'body', 'coil'), P([(58, 52), (63, 38 - t), (62, 56)], 'fin', 'coil')]
    for x0 in (2, 18, 34, 50):
        p += [E(x0 + 5, 63, 6, 2, 'foam', 'coil')]
    p += [L([(30, 60), (22, 48), (26, 36), (32, 28)], 12, 'body', 'neck')]
    for (x0, y0, x1, y1) in ((22, 52, 30, 46), (20, 42, 28, 36), (24, 32, 32, 26)):
        p += [P(leaf(x0 - 6, y0, x1 - 18, y1 - 6 - t, 3.5), 'fin', 'neck')]
    p += [E(33, 20, 15, 12, 'body', 'head')]
    p += [P([(20, 16), (4, 4 - t), (8, 14), (2, 18 - t), (18, 22)], 'fin', 'head')]
    p += [P([(46, 16), (62, 4 - t), (58, 14), (63, 18 - t), (48, 22)], 'fin', 'head')]
    p += [P(leaf(33, 10, 33, 2 - t, 3), 'fin', 'head')]
    return p


TIDE_PAL = [(16, 24, 48), (56, 120, 200), (32, 72, 144), (120, 184, 240), (24, 48, 104), (232, 240, 216), (176, 196, 172),
            (80, 208, 216), (40, 144, 168), (232, 255, 255), (248, 216, 88), (192, 136, 40), (255, 255, 255), (232, 72, 96),
            (255, 248, 200)]
TIDE_SHINY = [(16, 24, 48), (64, 168, 144), (32, 112, 104), (136, 224, 192), (24, 72, 64), (248, 240, 216), (200, 192, 168),
              (152, 120, 224), (96, 72, 168), (240, 232, 255), (248, 144, 168), (200, 80, 112), (255, 255, 255), (248, 200, 56),
              (255, 232, 240)]
gezeitora = mk('Gezeitora', TIDE_PAL, TIDE_SHINY, TIDE_REG, gezeitora_front, gezeitora_back,
               {'head': (0, 1), 'neck': (0, 1), 'xx': (0, 0)})


# ------------------------------------------------------------------ SELENARA  fairy/ghost
MOON_REG = {'body': Region(2, 3, 4, 5), 'wing': Region(6, 7, 8, 7), 'veil': Region(9, 10, 4, 10), 'moon': Region(11, 12, 13, 12),
            'line': Region(5, flat=True), 'glow': Region(15, flat=True), 'vein': Region(7, flat=True, detail=True)}


def selenara_front(f):
    w = 2 if f else 0
    p = []
    # ghostly veil trailing below the body
    p += [P([(24, 40), (40, 40), (42, 50), (38, 60 - w), (35, 54), (32, 62 - w), (29, 54), (26, 60 - w), (22, 50)], 'veil', 'veil')]
    # crescent wings: big upper pair, small lower pair
    for s in (-1, 1):
        to = 0.0 if s < 0 else math.pi
        p += [P(moon(32 + s * 18, 22 - w, 15, to - s * 0.35, 8, 9), 'wing', 'wings')]
        p += [P(moon(32 + s * 15, 44 - w, 9, to + s * 0.5, 5, 6), 'wing', 'wings')]
        p += [E(32 + s * 27, 18 - w, 2.5, 2.5, 'moon', 'wings'), X(32 + s * 27 - 1, 17 - w, 'glow', 'wings')]
        p += [L([(32 + s * 24, 9 - w), (32 + s * 30, 22 - w), (32 + s * 26, 32 - w)], 1, 'vein', 'wings')]
    # small body and fluffy collar
    p += [E(32, 36, 7, 9, 'body', 'torso')]
    p += [E(26 + k * 4, 30, 3, 3, 'veil', 'torso') for k in range(4)]
    # head with crescent antennae
    p += [E(32, 22, 9, 8, 'body', 'head')]
    p += [P(crescent(24, 10, 6, math.pi * 0.9, math.pi * 1.9, 3), 'moon', 'head'),
          P(crescent(40, 10, 6, -math.pi * 0.9, math.pi * 0.1, 3), 'moon', 'head')]
    p += [L([(29, 15), (25, 8)], 1, 'line', 'head'), L([(35, 15), (39, 8)], 1, 'line', 'head')]
    # moon mark on the brow
    p += [P(crescent(32, 17, 3, math.pi * 0.15, math.pi * 0.85, 2), 'moon', 'head')]
    p += eye(28, 23, 2.5, 3.5, 0) + eye(36, 23, 2.5, 3.5, 0)
    return p


def selenara_back(f):
    w = 2 if f else 0
    p = [P([(22, 44), (42, 44), (44, 54), (40, 63 - w), (36, 57), (32, 63 - w), (28, 57), (24, 63 - w), (20, 54)], 'veil', 'veil')]
    for s in (-1, 1):
        to = 0.0 if s < 0 else math.pi
        p += [P(moon(32 + s * 18, 24 - w, 16, to - s * 0.35, 8, 10), 'wing', 'wings')]
        p += [P(moon(32 + s * 16, 46 - w, 10, to + s * 0.5, 5, 6.5), 'wing', 'wings')]
        p += [E(32 + s * 28, 20 - w, 3, 3, 'moon', 'wings')]
    p += [E(32, 40, 9, 11, 'body', 'torso'), E(32, 24, 11, 10, 'body', 'head')]
    p += [P(crescent(22, 10, 7, math.pi * 0.9, math.pi * 1.9, 3.5), 'moon', 'head'),
          P(crescent(42, 10, 7, -math.pi * 0.9, math.pi * 0.1, 3.5), 'moon', 'head')]
    return p


MOON_PAL = [(32, 24, 56), (240, 236, 255), (184, 176, 224), (255, 255, 255), (96, 80, 160), (200, 192, 240), (128, 112, 200),
            (232, 228, 255), (152, 216, 240), (88, 144, 200), (248, 232, 144), (208, 168, 72), (255, 252, 224), (96, 64, 176),
            (176, 248, 255)]
MOON_SHINY = [(32, 24, 56), (255, 232, 240), (232, 176, 200), (255, 255, 255), (168, 72, 120), (248, 200, 200), (208, 120, 152),
              (255, 236, 236), (248, 200, 120), (200, 128, 72), (200, 232, 255), (120, 168, 232), (240, 252, 255), (200, 48, 104),
              (255, 240, 176)]
selenara = mk('Selenara', MOON_PAL, MOON_SHINY, MOON_REG, selenara_front, selenara_back,
              {'head': (0, -1), 'torso': (0, -1), 'veil': (0, -1)})


# ------------------------------------------------------------------ SOLKOA  fire/steel
SUN_REG = {'body': Region(2, 3, 4, 5), 'wool': Region(6, 7, 13, 7), 'horn': Region(8, 9, 10, 9), 'flame': Region(11, 12, 15, 12),
           'line': Region(5, flat=True), 'glow': Region(15, flat=True), 'hoof': Region(9, flat=True)}


def solkoa_front(f):
    t = 2 if f else 0
    p = []
    # sun disc with flame rays behind the head
    for k in range(10):
        a = -math.pi / 2 + k * 2 * math.pi / 10
        p += flame(26 + math.cos(a) * 12, 20 + math.sin(a) * 12, 26 + math.cos(a) * (21 + t), 20 + math.sin(a) * (21 + t), 3, 'sun')
    p += [E(26, 20, 14, 14, 'flame', 'sun'), E(26, 20, 10, 10, 'glow', 'sun')]
    # legs and body (bronze armour)
    p += [L([(20, 46), (19, 59)], 6, 'body', 'legs'), L([(34, 46), (35, 59)], 6, 'body', 'legs'), L([(46, 44), (50, 58)], 5, 'body', 'legs')]
    p += [E(19, 60, 3.5, 2, 'hoof', 'legs'), E(35, 60, 3.5, 2, 'hoof', 'legs'), E(50, 59, 3, 2, 'hoof', 'legs')]
    p += [E(38, 40, 17, 10, 'body', 'torso'), E(30, 40, 9, 9, 'wool', 'torso')]
    p += [L([(44, 34), (52, 38)], 1, 'line', 'torso'), L([(40, 33), (48, 44)], 1, 'line', 'torso')]
    p += flame(55, 38, 62, 30 - t, 3, 'torso')
    # head with curled horns
    p += [E(24, 28, 9, 9, 'body', 'head'), E(20, 34, 6, 5, 'body', 'head'), E(26, 22, 8, 4, 'wool', 'head')]
    for s in (-1, 1):
        p += [L([(24 + s * 5, 21), (24 + s * 11, 17), (24 + s * 15, 22), (24 + s * 14, 29), (24 + s * 10, 30)], 3, 'horn', 'head')]
    p += eye(20, 28, 2.5, 3, -1) + eye(28, 28, 2.5, 3, -1)
    p += [E(17, 36, 1, 1, 'dark', 'head'), E(22, 36, 1, 1, 'dark', 'head'), L([(17, 38), (23, 38)], 1, 'line', 'head')]
    return p


def solkoa_back(f):
    t = 2 if f else 0
    p = []
    for k in range(10):
        a = -math.pi / 2 + k * 2 * math.pi / 10
        p += flame(32 + math.cos(a) * 13, 20 + math.sin(a) * 13, 32 + math.cos(a) * (23 + t), 20 + math.sin(a) * (23 + t), 3.5, 'sun')
    p += [E(32, 20, 15, 15, 'flame', 'sun'), E(32, 20, 11, 11, 'glow', 'sun')]
    p += [E(20, 61, 6, 3, 'body', 'legs'), E(44, 61, 6, 3, 'body', 'legs')]
    p += [E(32, 50, 18, 12, 'body', 'torso'), E(32, 40, 11, 5, 'wool', 'torso')]
    p += [L([(22, 46), (42, 46)], 1, 'line', 'torso'), L([(24, 54), (40, 54)], 1, 'line', 'torso')]
    p += [E(32, 30, 11, 10, 'body', 'head'), E(32, 24, 10, 5, 'wool', 'head')]
    for s in (-1, 1):
        cx = 32 + s * 12
        p += [L([(32 + s * 6, 24), (cx + s * 4, 18), (cx + s * 8, 25), (cx + s * 5, 33), (cx, 31)], 4, 'horn', 'head')]
    return p


SUN_PAL = [(40, 24, 16), (200, 136, 56), (144, 88, 40), (240, 192, 104), (96, 56, 24), (255, 244, 216), (224, 200, 160),
           (176, 184, 200), (104, 112, 136), (232, 240, 248), (240, 104, 32), (192, 56, 24), (255, 255, 255), (232, 72, 48),
           (255, 224, 96)]
SUN_SHINY = [(24, 24, 40), (120, 128, 160), (80, 84, 112), (176, 184, 216), (48, 48, 72), (240, 248, 255), (192, 200, 224),
             (232, 192, 96), (176, 128, 48), (255, 236, 176), (96, 168, 248), (48, 96, 200), (255, 255, 255), (72, 200, 232),
             (200, 240, 255)]
solkoa = mk('Solkoa', SUN_PAL, SUN_SHINY, SUN_REG, solkoa_front, solkoa_back,
            {'head': (0, 1), 'sun': (0, 0), 'torso': (0, 1)})

MONS5 = [gezeitora, selenara, solkoa]
