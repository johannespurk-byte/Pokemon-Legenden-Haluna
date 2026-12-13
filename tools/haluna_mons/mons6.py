"""The four shrine guardians of Haluna (read by draw.py and gen_species.py). They wait in the Guardian Shrine.

TIKIVOLT   electric/flying  the storm:  a thunderbird with wings of lightning and a tiki mask on its chest
TRAUMOAI   psychic/rock     the dreams: a floating stone head with a third eye, two stone hands and a rune halo
URWALEON   grass/fighting   the jungle: a lion with a mane of giant leaves and bark armour
ATOLLORA   water/ground     the islands: a giant turtle that carries an island with a volcano on its shell
Same rules as mons.py ... mons5.py.
"""
import math
import mons
from engine import Region, E, P, L, X, mirror
from mons import leaf
from mons3 import mk


def sym(prims, axis=32):
    return prims + mirror(prims, axis - 0.5)


def local(x0, y0, x1, y1, w, shape):
    """shape: points (t along the axis, n across in half widths)."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln * w, dx / ln * w
    return [(x0 + dx * t + nx * n, y0 + dy * t + ny * n) for t, n in shape]


BLADE = [(0, -0.6), (0.55, -1), (1, 0), (0.6, 0.75), (0, 0.6)]
TIP = [(0.5, -0.95), (0.55, -1), (1, 0), (0.6, 0.75), (0.62, 0.1), (0.5, 0.2)]
BOLT = [(0, -0.5), (0.5, -1.1), (0.44, -0.2), (1, 0), (0.46, 1.1), (0.54, 0.2), (0, 0.6)]


def blade(x0, y0, x1, y1, w, reg, g):
    return [P(local(x0, y0, x1, y1, w, BLADE), reg, g)]


def tipped(x0, y0, x1, y1, w, reg, tip, g):
    return blade(x0, y0, x1, y1, w, reg, g) + [P(local(x0, y0, x1, y1, w, TIP), tip, g)]


def bolt(x0, y0, x1, y1, w, reg, g):
    return [P(local(x0, y0, x1, y1, w, BOLT), reg, g)]


def arc(cx, cy, rx, ry, a0, a1, n=14):
    return [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * rx,
             cy + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * ry) for i in range(n + 1)]


def glare(cx, cy, w, h, g='head', glow='glow', s=1):
    """One narrow glowing eye in a dark socket, slanted towards the middle (s = 1: left eye, -1: right eye)."""
    return [P([(cx - s * w, cy - h), (cx + s * w, cy + h * 0.4), (cx + s * w * 0.5, cy + h), (cx - s * w * 0.7, cy + h * 0.6)], 'dark', g),
            L([(cx - s * w * 0.55, cy - h * 0.15), (cx + s * w * 0.45, cy + h * 0.45)], 1, glow, g)]


# ------------------------------------------------------------------ TIKIVOLT  electric/flying
VOLT_REG = {'body': Region(2, 3, 4, 5), 'gold': Region(6, 7, 8, 7), 'bolt': Region(9, 10, 13, 10), 'mask': Region(11, 12, 15, 12),
            'line': Region(5, flat=True), 'glow': Region(9, flat=True), 'lit': Region(8, flat=True), 'deep': Region(12, flat=True)}


def volt_wings(w, g='wings', k=1.0):
    p = []
    sh = (40, 30)
    tips = [(49, 49 + w, 4), (57, 44 + w, 4.5), (62, 35 + w, 4.5), (64, 24 + w, 4.5), (64, 12 + w, 4.5), (60, 0 + w, 4.5)]
    roots = [(41, 33), (44, 31), (46, 28), (48, 24), (50, 20), (51, 16)]
    for i, ((tx, ty, tw), (rx, ry)) in enumerate(zip(tips, roots)):
        p += tipped(rx, ry, tx, ty, tw * k, 'body', 'gold', '%s%d' % (g, i))
    # the arm of the wing, with a band of lightning
    p += [L([sh, (46, 24), (51, 13 + w)], 6, 'body', g), L([(41, 29), (46, 23), (50, 14 + w)], 1, 'glow', g)]
    p += blade(50, 16 + w, 52, 3 + w, 3, 'gold', g)
    return sym(p)


def tikivolt_front(f):
    w = 4 if f else 0
    p = []
    # tail: three bolts of lightning
    p += sym(blade(36, 46, 47, 60, 3, 'body', 'tail2') + bolt(35, 46, 41, 63, 2.6, 'bolt', 'tail')) + blade(31.5, 44, 31.5, 65, 4.5, 'gold', 'tail')
    p += volt_wings(w)
    # talons
    p += sym([L([(37, 48), (38, 55)], 3, 'gold', 'torso'), L([(38, 55), (35, 58)], 2, 'gold', 'torso'), L([(38, 55), (41, 58)], 2, 'gold', 'torso')])
    # body with a collar of feathers
    p += [E(31.5, 39, 10, 13, 'body', 'torso')]
    p += sym(blade(38, 26, 45, 34, 3, 'gold', 'torso') + blade(36, 27, 40, 37, 3, 'gold', 'torso'))
    # tiki mask on the chest
    p += [P([(25, 34), (38, 34), (39, 41), (35, 49), (28, 49), (24, 41)], 'mask', 'torso')]
    p += sym([L([(34, 38), (37, 37)], 2, 'glow', 'torso')]) + [L([(31.5, 38), (31.5, 42)], 1, 'deep', 'torso')]
    p += [L([(28, 45), (35, 45)], 2, 'dark', 'torso'), X(29, 45, 'lit', 'torso'), X(31, 45, 'lit', 'torso'), X(33, 45, 'lit', 'torso')]
    # head: crest of bolts, hooked beak, glowing eyes
    p += bolt(31.5, 14, 31.5, 0, 3, 'gold', 'head') + sym(bolt(35, 15, 41, 3, 3, 'gold', 'head'))
    p += [E(31.5, 19, 8, 8, 'body', 'head')]
    p += sym(blade(35, 17, 43, 12, 2.5, 'body', 'head'))
    p += sym(glare(35.5, 18.5, 3, 2.5, s=-1))
    p += [P([(28, 20), (31.5, 17), (35, 20), (34, 25), (31.5, 30), (29, 25)], 'gold', 'head'), L([(31.5, 20), (31.5, 24)], 1, 'lit', 'head')]
    return p


def tikivolt_back(f):
    w = 4 if f else 0
    p = volt_wings(w)
    p += sym(blade(40, 50, 54, 63, 4, 'body', 'tail2') + bolt(40, 48, 47, 65, 4, 'bolt', 'tail'))
    p += [E(31.5, 42, 13, 17, 'body', 'torso')]
    p += sym(blade(38, 30, 48, 40, 4, 'gold', 'torso') + blade(34, 31, 40, 44, 4, 'gold', 'torso'))
    p += bolt(31.5, 36, 31.5, 56, 3, 'bolt', 'torso')
    p += bolt(31.5, 15, 31.5, 0, 4, 'gold', 'head') + sym(bolt(36, 16, 44, 3, 4, 'gold', 'head'))
    p += [E(31.5, 23, 11, 11, 'body', 'head')] + sym(blade(38, 22, 48, 17, 3, 'body', 'head'))
    return p


VOLT_PAL = [(14, 14, 36), (64, 72, 152), (40, 44, 104), (112, 128, 216), (28, 28, 72), (248, 200, 40), (208, 128, 16), (255, 244, 152),
            (112, 240, 255), (32, 152, 224), (192, 88, 48), (120, 40, 40), (255, 255, 255), (240, 64, 48), (240, 144, 88)]
VOLT_SHINY = [(28, 12, 24), (176, 48, 72), (112, 24, 56), (232, 104, 112), (72, 16, 40), (232, 240, 255), (136, 160, 208), (255, 255, 255),
              (255, 240, 112), (240, 152, 24), (72, 72, 104), (36, 36, 64), (255, 255, 255), (240, 64, 48), (120, 124, 160)]
tikivolt = mk('Tikivolt', VOLT_PAL, VOLT_SHINY, VOLT_REG, tikivolt_front, tikivolt_back,
              {'head': (0, 1), 'torso': (0, 1), 'tail': (0, 1)})


# ------------------------------------------------------------------ TRAUMOAI  psychic/rock
MOAI_REG = {'body': Region(2, 3, 4, 5), 'moss': Region(6, 7, 8, 7), 'aura': Region(9, 10, 13, 10), 'gold': Region(11, 12, 15, 12),
            'line': Region(5, flat=True), 'glow': Region(9, flat=True), 'hot': Region(13, flat=True), 'deep': Region(10, flat=True),
            'edge': Region(4, flat=True)}


def moai_halo(t, g='halo'):
    p = [L(arc(31.5, 27, 27, 25, 130, 232, 14), 3, 'gold', g), L(arc(31.5, 27, 27, 25, 308, 410, 14), 3, 'gold', g)]
    for k, deg in enumerate((158, 195, 232, 308, 345, 22)):
        a = math.radians(deg)
        x, y = 31.5 + math.cos(a) * 27, 27 + math.sin(a) * 25
        r = 3.5 if (k + t) % 2 else 2.8
        p += [P([(x, y - r - 1), (x + r, y), (x, y + r + 1), (x - r, y)], 'aura', g)]
    return p


def moai_hand(s, dy):
    x = 31.5 + s * 23
    def q(dx): return x + s * dx
    g = 'hands'
    return ([P([(q(-6), 42 + dy), (q(4), 40 + dy), (q(8), 46 + dy), (q(6), 55 + dy), (q(-3), 57 + dy), (q(-7), 50 + dy)], 'body', g)]
            + [P([(q(-7 + k * 4), 48 + dy + k), (q(-4 + k * 4), 48 + dy + k), (q(-4 + k * 4), 58 + dy - k), (q(-7 + k * 4), 58 + dy - k)], 'body', 'finger%d' % k) for k in range(3)]
            + [E(x + s * 1, 45 + dy, 2, 2, 'glow', g)])


def traumoai_front(f):
    t = 1 if f else 0
    p = moai_halo(t)
    # floating rubble and dream mist under the head
    p += [P([(22, 54), (41, 54), (36, 64), (31, 60), (27, 64)], 'aura', 'mist')]
    for x, y, r in ((24, 59, 2.5), (38, 60, 2.5), (31.5, 62, 2)):
        p += [E(x, y + t, r, r - 0.5, 'body', 'mist')]
    # long ears
    p += sym([P([(43, 22), (48, 24), (48, 41), (44, 44)], 'body', 'head'), E(46.5, 42, 2.5, 2.5, 'gold', 'head')])
    # head
    p += [P([(20, 10), (43, 10), (45, 24), (44, 42), (40, 54), (35, 57), (28, 57), (23, 54), (19, 42), (18, 24)], 'body', 'head')]
    # crown of stone, gold and moss
    p += sym(blade(42, 10, 46, 4, 2.2, 'aura', 'crown')) + sym(blade(37, 10, 39, 2, 2.4, 'aura', 'crown1')) + blade(31.5, 10, 31.5, -2, 3.2, 'aura', 'crown2')
    p += [P([(18, 8), (45, 8), (45, 12), (18, 12)], 'gold', 'head')] + [X(x, 10, 'hot', 'head') for x in (22, 27, 36, 41)]
    p += [P([(18, 11), (45, 10), (44, 14), (40, 13), (38, 17), (34, 13), (27, 13), (23, 16), (21, 13), (18, 14)], 'moss', 'head')]
    # heavy brow
    p += [P([(18, 25), (27, 24), (31.5, 27), (36, 24), (45, 25), (44, 30), (36, 29), (31.5, 31), (27, 29), (19, 30)], 'body', 'brow')]
    # eyes in deep sockets
    p += sym([P([(34, 30), (43, 30), (41, 35), (35, 34)], 'dark', 'brow'), L([(36, 32), (41, 32)], 2, 'glow', 'brow'), X(38, 32, 'hot', 'brow')])
    # the third eye
    p += [P([(24, 20), (31.5, 15), (39, 20), (31.5, 25)], 'dark', 'brow'), P([(26, 20), (31.5, 16.5), (37, 20), (31.5, 23.5)], 'aura', 'brow'),
          E(32, 20.5, 1.5, 3, 'dark', 'brow'), X(30, 18, 'hot', 'brow')]
    # long nose and mouth
    p += [P([(29, 29), (34, 29), (37, 43), (34, 45), (29, 45), (26, 43)], 'body', 'nose')]
    p += [L([(25, 50), (38, 50)], 2, 'dark', 'head'), L([(26, 48), (37, 48)], 1, 'edge', 'head')]
    # glowing cracks
    p += [L([(22, 36), (24, 40), (22, 44), (25, 48)], 1, 'glow', 'head'), L([(42, 37), (40, 41), (42, 45)], 1, 'glow', 'head')]
    p += moai_hand(-1, -4 * t) + moai_hand(1, -4 * t)
    return p


def traumoai_back(f):
    t = 1 if f else 0
    p = moai_halo(t)
    p += sym([P([(45, 24), (51, 26), (51, 45), (46, 48)], 'body', 'head'), E(49, 46, 3, 3, 'gold', 'head')])
    p += [P([(18, 12), (45, 12), (48, 28), (47, 50), (44, 64), (19, 64), (16, 50), (15, 28)], 'body', 'head')]
    p += sym(blade(43, 12, 49, 5, 2.5, 'aura', 'crown')) + sym(blade(37.5, 12, 40, 2, 2.6, 'aura', 'crown1')) + blade(31.5, 12, 31.5, -2, 3.5, 'aura', 'crown2')
    p += [P([(16, 9), (47, 9), (47, 14), (16, 14)], 'gold', 'head')] + [X(x, 11, 'hot', 'head') for x in (20, 26, 37, 43)]
    p += [P([(16, 12), (47, 12), (47, 19), (43, 16), (40, 25), (36, 17), (31, 21), (27, 16), (23, 27), (20, 17), (16, 20)], 'moss', 'head')]
    # rune on the back of the head
    p += [P([(31.5, 28), (38, 37), (31.5, 46), (25, 37)], 'aura', 'head'), P([(31.5, 32), (35, 37), (31.5, 42), (28, 37)], 'body', 'head')]
    p += [L([(31.5, 47), (31.5, 58)], 1, 'glow', 'head'), L([(26, 50), (31.5, 55), (37, 50)], 1, 'glow', 'head')]
    p += moai_hand(-1, -2 * t + 4) + moai_hand(1, -2 * t + 4)
    return p


MOAI_PAL = [(24, 16, 40), (136, 128, 160), (88, 80, 120), (192, 188, 208), (56, 48, 88), (96, 176, 88), (48, 120, 72), (168, 224, 112),
            (248, 120, 232), (168, 48, 184), (240, 184, 72), (168, 104, 40), (255, 240, 255), (240, 64, 160), (255, 232, 144)]
MOAI_SHINY = [(16, 20, 36), (72, 80, 104), (44, 48, 72), (128, 140, 168), (28, 32, 52), (240, 144, 168), (184, 80, 120), (255, 200, 208),
              (104, 248, 216), (24, 152, 160), (216, 224, 240), (128, 144, 176), (240, 255, 255), (64, 224, 200), (255, 255, 255)]
traumoai = mk('Traumoai', MOAI_PAL, MOAI_SHINY, MOAI_REG, traumoai_front, traumoai_back,
              {'head': (0, 1), 'brow': (0, 1), 'nose': (0, 1), 'crown': (0, 1), 'crown1': (0, 1), 'crown2': (0, 1)})


# ------------------------------------------------------------------ URWALEON  grass/fighting
LION_REG = {'body': Region(2, 3, 4, 5), 'mane': Region(6, 7, 8, 9), 'bright': Region(8, 6, 15, 7), 'bark': Region(10, 11, 4, 11),
            'bloom': Region(12, 14, 13, 14), 'line': Region(5, flat=True), 'glow': Region(15, flat=True), 'cream': Region(13, 4, None, 5),
            'vein': Region(7, flat=True, detail=True)}


def lion_mane(cx, cy, rx, ry, t, g='mane', back=False):
    p = []
    n = 13
    for layer, (r0, r1, w, reg) in enumerate(((0.35, 1.0, 6, 'mane'), (0.3, 0.76, 5, 'bright'))):
        # painted from the top to the bottom, so the lower leaves lie on the upper ones
        order = sorted(range(n), key=lambda k: math.sin(math.radians(-90 + (k + 0.5 * layer) * 360 / n)))
        for k in order:
            a = math.radians(-90 + (k + 0.5 * layer) * 360 / n)
            r = r1 + (0.05 if (k + t) % 2 else -0.03)
            x1, y1 = cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r
            p += blade(cx + math.cos(a) * rx * r0, cy + math.sin(a) * ry * r0, x1, y1, w, reg, g)
            if layer == 0:
                p += [L([(cx + math.cos(a) * rx * .6, cy + math.sin(a) * ry * .6), (cx + math.cos(a) * rx * .9, cy + math.sin(a) * ry * .9)], 1, 'vein', g)]
    return p


def urwaleon_front(f):
    t = 1 if f else 0
    p = []
    # tail with a tuft of leaves
    p += [L([(46, 50), (56, 48), (59, 38)], 3, 'body', 'tail')]
    for dx, dy in ((-5, -8), (3, -10), (5, -3)):
        p += blade(59, 38, 59 + dx - t, 38 + dy, 3, 'bright', 'tail')
    # hind legs and body
    p += sym([E(45, 54, 7, 8, 'body', 'legs'), E(49, 61, 5, 2.5, 'body', 'legs')])
    p += [E(31.5, 46, 16, 14, 'body', 'legs')]
    # front legs with huge paws, vines around them
    p += sym([L([(40, 44), (41, 58)], 9, 'body', 'front'), E(41, 60, 7, 3.5, 'body', 'front'), L([(38, 52), (45, 50)], 2, 'bright', 'legs'),
              L([(38, 56), (45, 54)], 1, 'bright', 'legs'), X(40, 62, 'line', 'legs'), X(43, 62, 'line', 'legs'), X(40, 61, 'line', 'legs'), X(43, 61, 'line', 'legs')])
    # bark armour on the shoulders
    p += sym([P([(40, 40), (51, 37), (54, 45), (46, 50), (41, 48)], 'bark', 'legs'), L([(44, 42), (51, 41)], 1, 'line', 'legs')])
    p += lion_mane(31.5, 25, 27, 25, t)
    # face
    p += sym([P([(37, 14), (44, 9), (43, 19)], 'body', 'head')])
    p += [P([(22, 18), (27, 14), (36, 14), (41, 18), (42, 27), (38, 35), (34, 39), (29, 39), (25, 35), (21, 27)], 'body', 'head')]
    # wooden crown with a hibiscus
    p += sym([P([(33, 15), (38, 14), (43, 3), (40, 5), (39, 1), (36, 8)], 'bark', 'head')])
    p += [P([(26, 16), (31.5, 13), (37, 16), (31.5, 20)], 'bark', 'head')]
    for k in range(5):
        a = math.radians(-90 + k * 72)
        p += [E(31.5 + math.cos(a) * 3, 11 + math.sin(a) * 3, 2.4, 2.4, 'bloom', 'head')]
    p += [E(31.5, 11, 1.5, 1.5, 'glow', 'head')]
    # war paint, glowing eyes, muzzle
    p += sym(glare(36.5, 24, 3.5, 2.6, s=-1)) + sym([L([(38, 29), (41, 30)], 1, 'bright', 'head'), L([(37, 31), (39, 33)], 1, 'bright', 'head')])
    p += [P([(29, 22), (34, 22), (36, 30), (27, 30)], 'cream', 'head'), E(29, 33, 4, 3.5, 'cream', 'head'), E(34, 33, 4, 3.5, 'cream', 'head')]
    p += [P([(28, 28), (35, 28), (31.5, 32)], 'dark', 'head'), L([(31.5, 32), (31.5, 34)], 1, 'dark', 'head')]
    p += [L([(27, 36), (31.5, 34), (36, 36)], 1, 'dark', 'head'), L([(28, 36), (28, 38)], 1, 'eyew', 'head'), L([(35, 36), (35, 38)], 1, 'eyew', 'head')]
    return p


def urwaleon_back(f):
    t = 1 if f else 0
    p = [E(31.5, 54, 21, 12, 'body', 'legs')]
    p += sym([P([(43, 44), (57, 43), (61, 53), (51, 59), (44, 55)], 'bark', 'legs'), L([(47, 48), (57, 49)], 1, 'line', 'legs')])
    p += lion_mane(31.5, 29, 30, 27, t)
    p += sym([P([(37, 17), (46, 10), (44, 23)], 'body', 'head')])
    p += sym([P([(33, 18), (39, 17), (46, 4), (42, 6), (41, 1), (37, 9)], 'bark', 'head')])
    p += [E(31.5, 30, 12, 10, 'bright', 'mane')]
    p += lion_mane(31.5, 30, 18, 16, t, 'head') + [E(31.5, 30, 6, 5, 'bright', 'head')]
    p += [L([(40, 62), (54, 58), (58, 46)], 4, 'body', 'tail')]
    for dx, dy in ((-6, -9), (2, -12), (5, -4)):
        p += blade(58, 46, 58 + dx - t, 46 + dy, 3.5, 'bright', 'tail')
    return p


LION_PAL = [(20, 28, 20), (216, 152, 72), (160, 96, 48), (248, 208, 128), (104, 56, 32), (56, 152, 64), (24, 96, 56), (128, 208, 72),
            (16, 64, 48), (136, 88, 56), (80, 48, 40), (248, 80, 104), (255, 248, 224), (184, 32, 72), (224, 255, 120)]
LION_SHINY = [(32, 20, 24), (232, 232, 240), (168, 168, 200), (255, 255, 255), (96, 96, 136), (224, 88, 40), (160, 40, 40), (248, 168, 56),
              (104, 24, 40), (96, 88, 120), (56, 48, 80), (80, 176, 248), (248, 248, 255), (32, 104, 200), (255, 240, 136)]
urwaleon = mk('Urwaleon', LION_PAL, LION_SHINY, LION_REG, urwaleon_front, urwaleon_back,
              {'head': (0, 1), 'mane': (0, 1), 'tail': (0, 0)})


# ------------------------------------------------------------------ ATOLLORA  water/ground
ISLE_REG = {'body': Region(2, 3, 4, 5), 'shell': Region(6, 7, 8, 7), 'green': Region(9, 10, 8, 10), 'rock': Region(7, 5, 6, 5),
            'coral': Region(11, 12, 15, 12), 'foam': Region(13, 4, None, 4), 'line': Region(5, flat=True), 'glow': Region(15, flat=True),
            'lava': Region(11, flat=True), 'fall': Region(13, flat=True), 'fall2': Region(4, flat=True), 'scale': Region(4, flat=True, detail=True)}


def palm(x0, y0, x1, y1, g):
    p = [L([(x0, y0), (x1, y1)], 1.5, 'shell', g)]
    for dx, dy in ((-6, 2), (-5, -3), (0, -5), (5, -3), (6, 2)):
        p += [P(leaf(x1, y1, x1 + dx, y1 + dy, 1.6), 'green', g)]
    return p


def island(cx, y, t, g='isle'):
    """volcano, jungle and palms on top of the shell; y = water line of the island"""
    p = [P([(cx - 14, y), (cx - 4, y - 19), (cx + 4, y - 19), (cx + 14, y)], 'rock', g)]
    p += [P([(cx - 4, y - 19), (cx + 4, y - 19), (cx + 2, y - 15), (cx + 1, y - 10), (cx - 1, y - 13), (cx - 2, y - 16)], 'lava', g)]
    p += [E(cx - 1 + t, y - 22, 3, 2, 'foam', g), E(cx + 3 + t, y - 25, 2.5, 2, 'foam', g)]
    p += palm(cx - 15, y, cx - 18, y - 9, g) + palm(cx + 16, y, cx + 18, y - 11, g)
    for dx, r in ((-19, 4), (-12, 5), (-5, 4), (5, 4), (12, 5), (19, 4)):
        p += [E(cx + dx, y, r, r, 'green', g)]
    return p


def atollora_front(f):
    t = 1 if f else 0
    p = []
    # hind flippers
    p += sym([P([(48, 44), (62, 40 + t), (63, 46 + t), (50, 50)], 'body', 'fins')])
    p += island(31.5, 27, t)
    # shell with a rim of plates
    p += [E(31.5, 36, 27, 12, 'shell', 'shell')]
    p += [L(arc(31.5, 36, 26, 11, 20, 160, 16), 3, 'rock', 'shell')]
    for cx, cy, q in ((31.5, 32, 6), (19, 33, 5), (44, 33, 5)):
        p += [P([(cx - q, cy), (cx - q / 2, cy - q * .7), (cx + q / 2, cy - q * .7), (cx + q, cy), (cx + q / 2, cy + q * .7), (cx - q / 2, cy + q * .7)], 'shell', 'plate')]
    for a in (25, 50, 130, 155):
        x, y = 31.5 + math.cos(math.radians(a)) * 26, 36 + math.sin(math.radians(a)) * 11
        p += [P([(x - 3, y - 3), (x + 3, y - 3), (x, y + 5)], 'shell', 'shell')]
    # waterfalls from the island
    p += sym([P([(50, 27), (53, 28), (57, 46), (51, 47)], 'foam', 'fall'), L([(52, 30), (54, 45)], 1, 'fall2', 'fall'), E(54, 47 - t, 5, 2, 'foam', 'fall')])
    # great front flippers like breaking waves
    p += sym([P([(40, 46), (50, 45), (60, 50 - 3 * t), (64, 60 - 3 * t), (56, 58), (50, 62), (42, 56)], 'body', 'fins'),
              L([(50, 46), (60, 51 - 3 * t), (63, 59 - 3 * t)], 2, 'foam', 'fins'), P([(47, 52), (50, 50), (53, 52), (50, 55)], 'scale', 'fins'), P([(54, 54), (57, 53), (58, 55), (56, 56)], 'scale', 'fins')])
    # neck and head with a crown of coral
    p += [E(31.5, 49, 11, 10, 'body', 'head')]
    p += sym([L([(38, 40), (43, 34), (42, 29)], 3, 'coral', 'head'), L([(43, 35), (48, 32)], 2, 'coral', 'head'), L([(39, 39), (38, 33)], 2, 'coral', 'head')])
    p += [P([(22, 41), (27, 37), (36, 37), (41, 41), (43, 49), (38, 56), (34, 60), (29, 60), (25, 56), (20, 49)], 'body', 'head')]
    p += [P([(31.5, 36), (36, 40), (33, 47), (31.5, 49), (30, 47), (27, 40)], 'shell', 'head'), P([(31.5, 38), (34, 41), (31.5, 45), (29, 41)], 'coral', 'head')]
    p += sym(glare(37, 47, 3.5, 2.6, s=-1))
    p += [P([(27, 52), (31.5, 49), (36, 52), (35, 57), (31.5, 62), (28, 57)], 'shell', 'head'), L([(25, 55), (31.5, 57), (38, 55)], 1, 'dark', 'head')]
    return p


def atollora_back(f):
    t = 1 if f else 0
    p = sym([P([(48, 50), (62, 44 + t), (64, 54 + t), (52, 60)], 'body', 'fins')])
    p += [E(31.5, 26, 9, 8, 'body', 'head')]
    p += island(31.5, 32, t)
    p += [E(31.5, 48, 30, 17, 'shell', 'shell')]
    for cx, cy, r in ((31.5, 45, 7), (17, 48, 6), (46, 48, 6), (24, 58, 5), (39, 58, 5)):
        p += [P([(cx - r, cy), (cx - r / 2, cy - r * .8), (cx + r / 2, cy - r * .8), (cx + r, cy), (cx + r / 2, cy + r * .8), (cx - r / 2, cy + r * .8)], 'shell', 'plate')]
    p += sym([P([(50, 33), (54, 35), (59, 56), (53, 58)], 'foam', 'fall'), L([(53, 37), (56, 55)], 1, 'fall2', 'fall'), E(56, 58 - t, 6, 2.5, 'foam', 'fall')])
    return p


ISLE_PAL = [(12, 28, 44), (40, 144, 168), (24, 96, 128), (120, 216, 216), (16, 56, 88), (208, 168, 104), (136, 96, 64), (240, 216, 152),
            (72, 176, 72), (32, 112, 64), (248, 104, 72), (192, 48, 56), (240, 255, 255), (240, 72, 64), (255, 216, 96)]
ISLE_SHINY = [(32, 16, 48), (152, 104, 200), (104, 64, 152), (216, 176, 248), (64, 32, 104), (232, 232, 240), (144, 144, 176), (255, 255, 255),
              (240, 136, 176), (184, 72, 128), (80, 216, 232), (24, 136, 184), (255, 248, 232), (64, 200, 224), (200, 255, 248)]
atollora = mk('Atollora', ISLE_PAL, ISLE_SHINY, ISLE_REG, atollora_front, atollora_back,
              {'head': (0, 1), 'fins': (0, 0), 'shell': (0, 0)})

MONS6 = [tikivolt, traumoai, urwaleon, atollora]
