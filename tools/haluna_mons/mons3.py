"""The third wave of Haluna Pokémon: thirteen dual-type families, so every type has at least five
Haluna Pokémon. Same rules as mons.py / mons2.py.
"""
import math
from engine import Region, E, P, L, X
from mons import Mon, eye, leaf, half_ell, zigzag
from mons2 import BG, std_regions, flower, crystal, bolt, bat_wing


def mk(name, pal, shiny, regions, front, back, shift, scale=None):
    m = Mon()
    m.name = name
    m.palette = [BG] + pal
    m.shiny = [BG] + shiny
    m.regions = std_regions(regions)
    m.views = {'front': front, 'back': back, 'side': front}
    m.shift = {1: shift}
    if scale:
        m.battle_scale = scale
    return m


def flame(x0, y0, x1, y1, w, g=None, reg='flame'):
    return [P(leaf(x0, y0, x1, y1, w), reg, g)]


FIRE_REG = {'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'flame': Region(8, 9, 10, 9),
            'glow': Region(10, flat=True), 'horn': Region(11, 12, None, 12), 'line': Region(5, flat=True),
            'cheek': Region(15, flat=True)}


# ------------------------------------------------------------------ LAVADI / VULKADRAK  fire/dragon
def lavadi_front(f):
    t = 2 if f else 0
    p = [L([(38, 52), (50, 52), (56, 44), (56, 36 - t)], 5, 'body', 'tail')] + flame(56, 38 - t, 56, 26 - t, 3, 'tail')
    p += [E(31, 48, 11, 9, 'body', 'torso'), E(30, 51, 6, 5, 'belly', 'torso')]
    p += [E(23, 58, 5, 3, 'body'), E(39, 58, 5, 3, 'body')]
    p += [P([(36, 42), (48, 32), (44, 44)], 'flame', 'wings')]
    p += [E(28, 32, 13, 10, 'body', 'head'), E(24, 36, 7, 4, 'belly', 'head')]
    p += [P(leaf(22, 24, 18, 14, 2), 'horn', 'head'), P(leaf(34, 24, 38, 14, 2), 'horn', 'head')]
    p += flame(28, 24, 28, 14, 2.5, 'head')
    p += eye(23, 31, 3, 3.5, -1) + eye(33, 31, 3, 3.5, -1)
    p += [L([(18, 38), (26, 38)], 1, 'line', 'head'), E(16, 36, 1, 1, 'dark', 'head')]
    return p


def lavadi_back(f):
    p = [L([(30, 58), (14, 58), (6, 48), (6, 38)], 6, 'body', 'tail')] + flame(6, 40, 5, 26, 3.5, 'tail')
    p += [E(33, 52, 14, 10, 'body', 'torso'), P([(22, 44), (8, 30), (14, 46)], 'flame', 'wings'), P([(44, 44), (58, 30), (52, 46)], 'flame', 'wings')]
    p += [E(33, 34, 15, 12, 'body', 'head'), P(leaf(26, 24, 20, 12, 2.5), 'horn', 'head'), P(leaf(40, 24, 46, 12, 2.5), 'horn', 'head')]
    p += flame(33, 24, 33, 10, 3, 'head')
    return p


def vulkadrak_front(f):
    w = -3 if f else 0
    p = [L([(40, 56), (54, 56), (62, 46), (62, 34)], 6, 'body', 'tail')] + flame(62, 36, 60, 22, 4, 'tail')
    for s in (-1, 1):
        p += [P([(32 + s * 8, 34), (32 + s * 22, 16 + w), (32 + s * 31, 14 + w), (32 + s * 26, 28 + w), (32 + s * 30, 36 + w), (32 + s * 14, 42)], 'horn', 'wings')]
        p += [L([(32 + s * 10, 34), (32 + s * 24, 18 + w)], 1, 'flame', 'wings')]
    p += [E(24, 58, 6, 5, 'body'), E(40, 58, 6, 5, 'body')]
    p += [E(32, 44, 13, 14, 'body', 'torso'), E(31, 47, 8, 10, 'belly', 'torso')]
    for y in (40, 46, 52):
        p += [L([(27, y), (35, y)], 1, 'flame', 'torso')]
    p += [L([(20, 38), (14, 46)], 4, 'body', 'arms'), L([(44, 38), (50, 46)], 4, 'body', 'arms')]
    p += [E(32, 24, 11, 9, 'body', 'head'), E(24, 28, 7, 4, 'body', 'head')]
    p += [P(leaf(28, 16, 20, 2, 2.5), 'horn', 'head'), P(leaf(38, 16, 46, 2, 2.5), 'horn', 'head')]
    p += flame(33, 16, 34, 4, 3, 'head')
    p += eye(28, 22, 2.5, 3, -1) + eye(37, 22, 2.5, 3, -1)
    p += [L([(18, 30), (28, 30)], 1, 'line', 'head'), L([(24, 18), (30, 20)], 1, 'line', 'head')]
    return p


def vulkadrak_back(f):
    w = -3 if f else 0
    p = [L([(32, 60), (14, 60), (4, 50), (4, 36)], 7, 'body', 'tail')] + flame(4, 38, 2, 22, 4.5, 'tail')
    for s in (-1, 1):
        p += [P([(32 + s * 8, 34), (32 + s * 22, 12 + w), (32 + s * 32, 10 + w), (32 + s * 28, 26 + w), (32 + s * 32, 36 + w), (32 + s * 14, 44)], 'horn', 'wings')]
    p += [E(33, 48, 16, 15, 'body', 'torso'), E(33, 26, 12, 10, 'body', 'head')]
    for y in (36, 44, 52):
        p += flame(33, y + 4, 33, y - 3, 2.5, 'torso')
    p += [P(leaf(28, 18, 20, 4, 3), 'horn', 'head'), P(leaf(38, 18, 46, 4, 3), 'horn', 'head')]
    return p


LAVA_PAL = [(32, 16, 24), (200, 64, 48), (144, 40, 32), (240, 112, 80), (96, 24, 24), (248, 200, 112), (216, 152, 72),
            (248, 168, 40), (232, 96, 24), (255, 240, 160), (80, 64, 80), (48, 40, 56), (255, 255, 255), (248, 208, 64), (248, 152, 152)]
LAVA_SHINY = [(32, 16, 24), (64, 72, 88), (40, 48, 64), (104, 112, 128), (24, 32, 40), (232, 232, 240), (184, 184, 200),
              (120, 216, 248), (56, 152, 232), (224, 255, 255), (200, 64, 48), (144, 40, 32), (255, 255, 255), (120, 216, 248), (248, 152, 152)]
lavadi = mk('Lavadi', LAVA_PAL, LAVA_SHINY, FIRE_REG, lavadi_front, lavadi_back, {'head': (0, 1), 'tail': (0, -1)}, 0.8)
vulkadrak = mk('Vulkadrak', LAVA_PAL, LAVA_SHINY, FIRE_REG, vulkadrak_front, vulkadrak_back, {'head': (0, 1), 'torso': (0, 1)})


# ------------------------------------------------------------------ FACKLI / FACKELHUND  fire/normal
def fackli_front(f):
    t = 2 if f else 0
    p = [L([(40, 52), (52, 48), (54, 38)], 4, 'body', 'tail')] + flame(54, 40, 54 + t, 28, 3.5, 'tail') + [E(54, 37, 2, 2, 'glow', 'tail')]
    p += [E(31, 48, 11, 9, 'body', 'torso'), E(30, 50, 6, 6, 'belly', 'torso')]
    p += [E(23, 58, 4, 3, 'body'), E(38, 58, 4, 3, 'body'), E(25, 52, 3, 4, 'body'), E(36, 52, 3, 4, 'body')]
    p += [E(30, 31, 12, 10, 'body', 'head'), E(30, 36, 7, 5, 'belly', 'head')]
    p += [P([(19, 28), (14, 16), (24, 22)], 'body', 'head'), P([(41, 28), (46, 16), (36, 22)], 'body', 'head')]
    p += flame(30, 22, 30, 12, 3, 'head') + [E(30, 20, 2, 2, 'glow', 'head')]
    p += [E(30, 34, 2.5, 2, 'dark', 'head'), L([(28, 38), (30, 39), (32, 38)], 1, 'line', 'head')]
    p += eye(25, 30, 3, 3.5) + eye(35, 30, 3, 3.5)
    p += [L([(20, 41), (40, 41)], 2, 'horn', 'head')]
    return p


def fackli_back(f):
    p = [L([(32, 58), (16, 54), (12, 42)], 5, 'body', 'tail')] + flame(12, 44, 10, 28, 4, 'tail')
    p += [E(33, 50, 14, 11, 'body', 'torso'), E(33, 32, 14, 12, 'body', 'head')]
    p += [P([(22, 28), (16, 14), (28, 22)], 'body', 'head'), P([(44, 28), (50, 14), (38, 22)], 'body', 'head')]
    p += flame(33, 22, 33, 8, 3.5, 'head') + [L([(20, 44), (46, 44)], 2, 'horn', 'head')]
    return p


def fackelhund_front(f):
    t = 2 if f else 0
    p = [L([(44, 50), (56, 44), (58, 32)], 6, 'body', 'tail')] + flame(58, 34, 58 + t, 16, 5, 'tail') + [E(58, 30, 2.5, 2.5, 'glow', 'tail')]
    p += [L([(22, 46), (20, 60)], 6, 'body', 'legs'), L([(38, 46), (40, 60)], 6, 'body', 'legs'), L([(46, 46), (50, 60)], 5, 'body', 'legs')]
    p += [E(34, 42, 15, 10, 'body', 'torso'), E(26, 44, 7, 7, 'belly', 'torso')]
    # mane of flame around the neck
    for a in range(-3, 4):
        p += flame(24, 28, 24 + a * 5, 16 + abs(a) * 2, 3, 'head')
    p += [E(24, 30, 11, 9, 'body', 'head'), E(16, 34, 7, 5, 'belly', 'head')]
    p += [P([(18, 24), (14, 12), (24, 20)], 'body', 'head'), P([(30, 24), (34, 12), (26, 20)], 'body', 'head')]
    p += [E(10, 33, 2, 1.5, 'dark', 'head'), L([(10, 37), (18, 38)], 1, 'line', 'head')]
    p += eye(20, 29, 2.5, 3, -1) + eye(28, 29, 2.5, 3, -1)
    p += [L([(14, 40), (34, 40)], 2, 'horn', 'head')]
    return p


def fackelhund_back(f):
    p = [L([(32, 56), (16, 50), (10, 36)], 7, 'body', 'tail')] + flame(10, 38, 8, 18, 5.5, 'tail')
    p += [E(22, 60, 6, 4, 'body'), E(44, 60, 6, 4, 'body')]
    p += [E(33, 48, 17, 13, 'body', 'torso')]
    for a in range(-3, 4):
        p += flame(33, 30, 33 + a * 6, 14 + abs(a) * 2, 3.5, 'head')
    p += [E(33, 30, 13, 11, 'body', 'head'), P([(24, 24), (20, 10), (30, 20)], 'body', 'head'), P([(42, 24), (46, 10), (36, 20)], 'body', 'head')]
    return p


TORCH_PAL = [(40, 24, 16), (216, 184, 136), (168, 136, 88), (240, 216, 176), (120, 88, 56), (248, 240, 216), (224, 208, 176),
             (248, 168, 40), (232, 88, 32), (255, 240, 160), (176, 56, 48), (128, 32, 32), (255, 255, 255), (88, 56, 32), (248, 152, 152)]
TORCH_SHINY = [(40, 24, 16), (96, 88, 96), (64, 56, 72), (136, 128, 136), (40, 32, 48), (216, 208, 216), (176, 168, 184),
               (200, 120, 248), (144, 64, 216), (240, 208, 255), (64, 120, 200), (40, 80, 152), (255, 255, 255), (88, 56, 32), (248, 152, 152)]
fackli = mk('Fackli', TORCH_PAL, TORCH_SHINY, FIRE_REG, fackli_front, fackli_back, {'head': (0, 1)}, 0.8)
fackelhund = mk('Fackelhund', TORCH_PAL, TORCH_SHINY, FIRE_REG, fackelhund_front, fackelhund_back, {'head': (0, 1), 'torso': (0, 1)})


# ------------------------------------------------------------------ TAUSI / TAUSENDRA  bug/poison
BUG_REG = {'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'leg': Region(8, 9, None, 9), 'spot': Region(10, flat=True),
           'horn': Region(11, 12, None, 12), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True), 'glow': Region(10, flat=True)}


def tausi_front(f):
    s = 1 if f else 0
    p = []
    segs = [(48, 56), (40, 58), (32, 56), (26, 50)]
    for i, (x, y) in enumerate(segs):
        p += [L([(x - 2, y + 3), (x - 4, y + 7 - s * (i % 2))], 2, 'leg', 'legs'), L([(x + 2, y + 3), (x + 4, y + 7 - s * ((i + 1) % 2))], 2, 'leg', 'legs')]
    p += [E(54, 52, 4, 4, 'body', 'tail'), P([(56, 50), (62, 44), (58, 52)], 'horn', 'tail')]
    for x, y in segs:
        p += [E(x, y, 6, 5, 'body', 'torso'), X(x, y - 2, 'spot', 'torso')]
    p += [E(24, 38, 11, 10, 'body', 'head')]
    p += [P([(17, 44), (13, 50), (19, 47)], 'horn', 'head'), P([(29, 45), (32, 51), (26, 47)], 'horn', 'head')]
    p += [L([(18, 30), (12, 20)], 1, 'line', 'head'), L([(28, 29), (32, 19)], 1, 'line', 'head')]
    p += eye(19, 37, 3, 3.5, -1) + eye(28, 37, 3, 3.5, -1)
    return p


def tausi_back(f):
    p = []
    segs = [(14, 58), (24, 60), (34, 58), (40, 50)]
    for x, y in segs:
        p += [L([(x - 3, y + 2), (x - 6, y + 6)], 2, 'leg', 'legs'), L([(x + 3, y + 2), (x + 6, y + 6)], 2, 'leg', 'legs')]
    for x, y in segs:
        p += [E(x, y, 7, 6, 'body', 'torso'), E(x, y - 2, 2, 1.5, 'spot', 'torso')]
    p += [E(40, 36, 13, 12, 'body', 'head'), L([(34, 26), (28, 14)], 1, 'line', 'head'), L([(46, 26), (52, 14)], 1, 'line', 'head')]
    return p


def tausendra_front(f):
    s = 2 if f else 0
    p = []
    pts = [(52, 60), (42, 60), (32, 58), (24, 52), (22, 44), (26, 36)]
    for i, (x, y) in enumerate(pts):
        p += [L([(x, y), (x - 7, y + 3 + (s if i % 2 else 0))], 2, 'leg', 'legs'), L([(x, y), (x + 7, y + 3 + (0 if i % 2 else s))], 2, 'leg', 'legs')]
    p += [P([(56, 58), (64, 50), (60, 60), (64, 64)], 'horn', 'tail')]
    for x, y in pts:
        p += [E(x, y, 7, 6, 'body', 'torso'), E(x, y - 2, 2, 1.2, 'spot', 'torso')]
    p += [E(32, 22, 12, 10, 'body', 'head')]
    p += [P([(24, 28), (18, 38), (26, 32)], 'horn', 'head'), P([(40, 28), (46, 38), (38, 32)], 'horn', 'head')]
    p += [L([(26, 14), (16, 2)], 2, 'line', 'head'), L([(38, 14), (48, 2)], 2, 'line', 'head')]
    p += eye(27, 21, 3, 3, 1) + eye(37, 21, 3, 3, -1)
    p += [L([(24, 17), (30, 19)], 1, 'line', 'head'), L([(34, 19), (40, 17)], 1, 'line', 'head')]
    return p


def tausendra_back(f):
    p = []
    pts = [(8, 60), (18, 62), (30, 60), (40, 54), (44, 44), (40, 34)]
    for x, y in pts:
        p += [L([(x, y), (x - 8, y + 2)], 2, 'leg', 'legs'), L([(x, y), (x + 8, y + 2)], 2, 'leg', 'legs')]
    for x, y in pts:
        p += [E(x, y, 8, 7, 'body', 'torso'), E(x, y - 2, 2.5, 1.5, 'spot', 'torso')]
    p += [E(38, 22, 13, 11, 'body', 'head'), L([(32, 14), (22, 0)], 2, 'line', 'head'), L([(44, 14), (54, 0)], 2, 'line', 'head')]
    return p


CENT_PAL = [(24, 16, 32), (152, 72, 176), (104, 40, 128), (200, 128, 216), (64, 24, 88), (232, 208, 240), (200, 168, 216),
            (248, 168, 48), (200, 112, 24), (176, 248, 96), (232, 72, 72), (168, 32, 48), (255, 255, 255), (64, 200, 96), (248, 152, 152)]
CENT_SHINY = [(24, 16, 32), (56, 64, 72), (32, 40, 48), (96, 104, 112), (16, 24, 32), (216, 216, 224), (176, 176, 192),
              (248, 216, 72), (200, 160, 32), (248, 96, 160), (120, 200, 248), (64, 136, 200), (255, 255, 255), (248, 96, 160), (248, 152, 152)]
tausi = mk('Tausi', CENT_PAL, CENT_SHINY, BUG_REG, tausi_front, tausi_back, {'head': (0, 1)}, 0.8)
tausendra = mk('Tausendra', CENT_PAL, CENT_SHINY, BUG_REG, tausendra_front, tausendra_back, {'head': (0, 1)})


# ------------------------------------------------------------------ HORNI / HORNKAEFER  bug/steel
def horni_front(f):
    s = 1 if f else 0
    p = []
    for x in (18, 26, 38, 46):
        p += [L([(32 + (x - 32) * 0.6, 52), (x, 60 - (s if x < 32 else 0))], 2, 'leg', 'legs')]
    p += [E(32, 46, 15, 11, 'body', 'torso'), L([(32, 36), (32, 56)], 1, 'line', 'torso')]
    p += [E(26, 42, 3, 2, 'spot', 'torso'), E(38, 42, 3, 2, 'spot', 'torso')]
    p += [E(32, 32, 10, 7, 'horn', 'head')]
    p += [P([(28, 28), (30, 12), (34, 8), (36, 12), (34, 28)], 'horn', 'head'), P([(33, 14), (40, 12), (34, 18)], 'horn', 'head')]
    p += eye(26, 32, 2.5, 3, 1) + eye(38, 32, 2.5, 3, -1)
    p += [L([(24, 37), (16, 30)], 1, 'line', 'head'), L([(40, 37), (48, 30)], 1, 'line', 'head')]
    return p


def horni_back(f):
    p = []
    for x in (14, 22, 42, 50):
        p += [L([(32 + (x - 32) * 0.6, 54), (x, 62)], 2, 'leg', 'legs')]
    p += [E(32, 44, 18, 14, 'body', 'torso'), L([(32, 30), (32, 58)], 1, 'line', 'torso')]
    p += [E(32, 28, 10, 6, 'horn', 'head'), P([(29, 26), (31, 8), (35, 4), (37, 8), (35, 26)], 'horn', 'head')]
    return p


def hornkaefer_front(f):
    s = 2 if f else 0
    p = []
    for x, y in ((10, 60), (18, 62), (46, 62), (54, 60)):
        p += [L([(32 + (x - 32) * 0.5, 50), (x, y)], 3, 'leg', 'legs')]
    p += [E(32, 44, 20, 14, 'body', 'torso'), L([(32, 30), (32, 58)], 1, 'line', 'torso')]
    p += [P([(14, 36), (6, 28 - s), (10, 42)], 'body', 'wings'), P([(50, 36), (58, 28 - s), (54, 42)], 'body', 'wings')]
    for x in (22, 42):
        p += [E(x, 44, 4, 3, 'spot', 'torso')]
    p += [E(32, 28, 13, 8, 'horn', 'head')]
    p += [P([(27, 24), (28, 6), (34, 0), (38, 6), (37, 24)], 'horn', 'head'), P([(34, 8), (46, 4), (36, 14)], 'horn', 'head'),
          P([(30, 10), (18, 6), (30, 14)], 'horn', 'head')]
    p += eye(25, 28, 2.5, 3, 1) + eye(39, 28, 2.5, 3, -1)
    p += [L([(22, 24), (28, 26)], 1, 'line', 'head'), L([(36, 26), (42, 24)], 1, 'line', 'head')]
    return p


def hornkaefer_back(f):
    p = []
    for x in (8, 16, 48, 56):
        p += [L([(32 + (x - 32) * 0.5, 54), (x, 63)], 3, 'leg', 'legs')]
    p += [E(32, 42, 22, 18, 'body', 'torso'), L([(32, 24), (32, 60)], 2, 'line', 'torso')]
    p += [E(22, 40, 5, 4, 'spot', 'torso'), E(42, 40, 5, 4, 'spot', 'torso')]
    p += [E(32, 22, 12, 7, 'horn', 'head'), P([(28, 20), (29, 2), (35, 0), (37, 4), (36, 20)], 'horn', 'head')]
    return p


BEETLE_PAL = [(16, 16, 24), (64, 80, 120), (40, 52, 88), (104, 120, 168), (24, 32, 56), (200, 200, 216), (160, 160, 184),
              (88, 80, 96), (56, 48, 64), (120, 232, 248), (192, 200, 216), (128, 136, 160), (255, 255, 255), (232, 64, 64), (248, 152, 152)]
BEETLE_SHINY = [(16, 16, 24), (176, 136, 48), (128, 96, 24), (224, 184, 96), (88, 64, 16), (240, 232, 200), (208, 192, 160),
                (88, 80, 96), (56, 48, 64), (248, 96, 160), (232, 216, 160), (176, 160, 104), (255, 255, 255), (64, 160, 232), (248, 152, 152)]
horni = mk('Horni', BEETLE_PAL, BEETLE_SHINY, BUG_REG, horni_front, horni_back, {'head': (0, 1)}, 0.8)
hornkaefer = mk('Hornkaefer', BEETLE_PAL, BEETLE_SHINY, BUG_REG, hornkaefer_front, hornkaefer_back, {'head': (0, 1)})


# ------------------------------------------------------------------ STAUBI / STAUBSPUK  ground/ghost
GHOST_REG = {'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'wisp': Region(8, 9, 10, 9), 'glow': Region(10, flat=True),
             'horn': Region(11, 12, None, 12), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True), 'spot': Region(12, flat=True)}


def staubi_front(f):
    b = 1 if f else 0
    p = [P([(16, 50), (48, 50), (52, 60), (44, 56), (38, 62), (32, 56), (26, 62), (20, 56), (12, 60)], 'wisp', 'tail')]
    p += [E(32, 40, 16, 15, 'body', 'torso')]
    p += [E(22, 42 - b, 3, 3, 'belly', 'arms'), E(42, 42 - b, 3, 3, 'belly', 'arms')]
    for x, y in ((24, 30), (40, 28), (30, 48), (36, 50)):
        p += [X(x, y, 'spot', 'torso')]
    p += [E(26, 37, 3.5, 4, 'dark', 'torso'), E(38, 37, 3.5, 4, 'dark', 'torso'), E(26, 37, 1.5, 1.5, 'glow', 'torso'), E(38, 37, 1.5, 1.5, 'glow', 'torso')]
    p += [P([(28, 44), (36, 44), (32, 47)], 'dark', 'torso')]
    p += [E(44, 22, 4, 3, 'horn', 'fx'), E(18, 20, 3, 2, 'horn', 'fx')]
    return p


def staubi_back(f):
    p = [P([(12, 52), (52, 52), (56, 62), (46, 58), (32, 64), (18, 58), (8, 62)], 'wisp', 'tail')]
    p += [E(32, 40, 19, 17, 'body', 'torso')]
    for x, y in ((24, 30), (40, 28), (30, 46), (42, 44), (20, 42)):
        p += [X(x, y, 'spot', 'torso')]
    return p


def staubspuk_front(f):
    b = 2 if f else 0
    p = [P([(10, 48), (54, 48), (60, 62), (48, 56), (40, 64), (32, 56), (24, 64), (16, 56), (4, 62)], 'wisp', 'tail')]
    p += [L([(14, 34), (4, 24 - b), (2, 14)], 4, 'body', 'arms'), L([(50, 34), (60, 24 - b), (62, 14)], 4, 'body', 'arms')]
    p += [E(2, 12, 3, 3, 'horn', 'arms'), E(62, 12, 3, 3, 'horn', 'arms')]
    p += [E(32, 36, 20, 16, 'body', 'torso')]
    # stone mask with sand crown
    p += [P([(18, 22), (46, 22), (50, 30), (46, 44), (18, 44), (14, 30)], 'horn', 'head')]
    p += [E(25, 31, 4, 4, 'dark', 'head'), E(39, 31, 4, 4, 'dark', 'head'), E(25, 31, 2, 2, 'glow', 'head'), E(39, 31, 2, 2, 'glow', 'head')]
    p += [P([(24, 38), (40, 38), (36, 42), (28, 42)], 'dark', 'head')]
    p += [P(zigzag(16, 48, 20, -6, 8) + [(48, 22), (16, 22)], 'body', 'head')]
    return p


def staubspuk_back(f):
    p = [P([(8, 50), (56, 50), (62, 62), (48, 58), (32, 64), (16, 58), (2, 62)], 'wisp', 'tail')]
    p += [L([(12, 34), (2, 22)], 5, 'body', 'arms'), L([(52, 34), (62, 22)], 5, 'body', 'arms')]
    p += [E(32, 36, 22, 18, 'body', 'torso'), P(zigzag(12, 52, 22, -8, 8) + [(52, 24), (12, 24)], 'body', 'head')]
    for x, y in ((22, 34), (40, 30), (30, 44), (44, 42)):
        p += [X(x, y, 'spot', 'torso')]
    return p


SAND_PAL = [(40, 24, 32), (216, 176, 120), (176, 136, 88), (240, 208, 160), (128, 96, 64), (240, 224, 192), (208, 192, 160),
            (160, 112, 200), (112, 64, 160), (248, 216, 112), (160, 152, 152), (104, 88, 80), (255, 255, 255), (248, 216, 112), (248, 152, 152)]
SAND_SHINY = [(40, 24, 32), (152, 152, 176), (112, 112, 136), (192, 192, 216), (72, 72, 96), (232, 232, 240), (200, 200, 216),
              (96, 200, 160), (48, 144, 112), (248, 120, 120), (176, 128, 104), (120, 80, 64), (255, 255, 255), (248, 120, 120), (248, 152, 152)]
staubi = mk('Staubi', SAND_PAL, SAND_SHINY, GHOST_REG, staubi_front, staubi_back, {'torso': (0, -1), 'arms': (0, -1)}, 0.8)
staubspuk = mk('Staubspuk', SAND_PAL, SAND_SHINY, GHOST_REG, staubspuk_front, staubspuk_back, {'head': (0, -1), 'torso': (0, -1)})


# ------------------------------------------------------------------ QUALLMI / EISQUALLE  ice/psychic
JELLY_REG = {'bell': Region(2, 3, 4, 5), 'inner': Region(6, 7, None, 7), 'tent': Region(8, 9, None, 9), 'gem': Region(10, 11, None, 11),
             'ice': Region(12, 7, 13, 7), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True)}


def quallmi_front(f):
    w = 2 if f else 0
    p = []
    for i, x in enumerate((22, 28, 34, 40)):
        p += [L([(x, 40), (x + (w if i % 2 else -w), 50), (x, 60)], 2, 'tent', 'tent')]
    p += [P(half_ell(31, 38, 15, 16) + zigzag(46, 16, 38, 3, 6)[1:], 'bell', 'head')]
    p += [E(31, 28, 8, 7, 'inner', 'head'), E(31, 26, 3, 3, 'gem', 'head')]
    p += [P([(18, 24), (14, 18), (22, 22)], 'ice', 'head'), P([(44, 24), (48, 18), (40, 22)], 'ice', 'head')]
    p += eye(26, 34, 2.5, 3) + eye(36, 34, 2.5, 3)
    p += [E(21, 37, 1.5, 1, 'cheek', 'head'), E(41, 37, 1.5, 1, 'cheek', 'head')]
    return p


def quallmi_back(f):
    p = []
    for x in (20, 28, 36, 44):
        p += [L([(x, 42), (x - 2, 52), (x, 62)], 2, 'tent', 'tent')]
    p += [P(half_ell(32, 40, 18, 20) + zigzag(50, 14, 40, 3, 6)[1:], 'bell', 'head'), E(32, 28, 10, 9, 'inner', 'head')]
    return p


def eisqualle_front(f):
    w = 3 if f else 0
    p = []
    for i, x in enumerate((14, 22, 30, 38, 46)):
        p += [L([(x + 2, 40), (x + (w if i % 2 else -w), 52), (x + 2, 63)], 2, 'tent', 'tent')]
    p += [P(half_ell(32, 40, 22, 24) + zigzag(54, 10, 40, 4, 8)[1:], 'bell', 'head')]
    p += [E(32, 26, 12, 11, 'inner', 'head'), E(32, 24, 5, 5, 'gem', 'head')]
    # ice crown spikes
    for x, h in ((16, 10), (24, 14), (32, 18), (40, 14), (48, 10)):
        p += [P([(x - 3, 22 - h * 0.2), (x, 20 - h), (x + 3, 22 - h * 0.2)], 'ice', 'crown')]
    p += eye(25, 34, 3, 3, 1) + eye(39, 34, 3, 3, -1)
    p += [L([(29, 40), (35, 40)], 1, 'line', 'head')]
    return p


def eisqualle_back(f):
    p = []
    for x in (12, 20, 28, 36, 44, 52):
        p += [L([(x, 42), (x - 2, 54), (x, 64)], 2, 'tent', 'tent')]
    p += [P(half_ell(32, 42, 24, 26) + zigzag(56, 8, 42, 4, 8)[1:], 'bell', 'head'), E(32, 28, 14, 12, 'inner', 'head')]
    for x, h in ((14, 10), (24, 14), (32, 18), (40, 14), (50, 10)):
        p += [P([(x - 3, 22 - h * 0.2), (x, 20 - h), (x + 3, 22 - h * 0.2)], 'ice', 'crown')]
    return p


JELLY_PAL = [(24, 24, 56), (176, 208, 248), (128, 160, 224), (216, 236, 255), (88, 112, 184), (232, 200, 248), (192, 152, 224),
             (152, 176, 232), (104, 128, 200), (240, 120, 216), (184, 64, 168), (224, 248, 255), (255, 255, 255), (96, 72, 160), (248, 168, 200)]
JELLY_SHINY = [(24, 24, 56), (248, 200, 216), (224, 152, 176), (255, 232, 240), (176, 104, 136), (200, 232, 248), (152, 200, 232),
               (232, 168, 192), (192, 120, 152), (120, 216, 248), (64, 160, 216), (255, 240, 248), (255, 255, 255), (96, 72, 160), (248, 168, 200)]
quallmi = mk('Quallmi', JELLY_PAL, JELLY_SHINY, JELLY_REG, quallmi_front, quallmi_back, {'head': (0, -1), 'tent': (0, 0)}, 0.8)
eisqualle = mk('Eisqualle', JELLY_PAL, JELLY_SHINY, JELLY_REG, eisqualle_front, eisqualle_back, {'head': (0, -1), 'crown': (0, -1)})


# ------------------------------------------------------------------ SIRUPI / SIRUPFEE  ice/fairy (shave ice)
SHAVE_REG = {'ice': Region(2, 3, 4, 5), 'syr1': Region(6, 7, None, 7), 'syr2': Region(8, 9, None, 9), 'cup': Region(10, 11, None, 11),
             'wing': Region(12, 3, 13, 3), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True)}


def sirupi_front(f):
    p = [P([(20, 46), (44, 46), (40, 60), (24, 60)], 'cup', 'torso'), L([(22, 52), (42, 52)], 1, 'line', 'torso')]
    p += [P(half_ell(32, 46, 16, 18) + [(48, 46), (16, 46)], 'ice', 'head')]
    p += [P(half_ell(26, 40, 9, 12), 'syr1', 'head'), P(half_ell(39, 42, 8, 9), 'syr2', 'head')]
    p += [E(32, 27, 3, 3, 'syr1', 'head')]
    p += eye(26, 40, 2.5, 3) + eye(38, 40, 2.5, 3)
    p += [L([(30, 44), (32, 45), (34, 44)], 1, 'line', 'head'), E(21, 44, 2, 1.2, 'cheek', 'head'), E(43, 44, 2, 1.2, 'cheek', 'head')]
    return p


def sirupi_back(f):
    p = [P([(18, 48), (46, 48), (42, 62), (22, 62)], 'cup', 'torso')]
    p += [P(half_ell(32, 48, 18, 22) + [(50, 48), (14, 48)], 'ice', 'head'), P(half_ell(28, 42, 10, 14), 'syr1', 'head'), P(half_ell(40, 44, 8, 10), 'syr2', 'head')]
    return p


def sirupfee_front(f):
    w = -3 if f else 0
    p = []
    for s in (-1, 1):
        p += [P([(32 + s * 8, 30), (32 + s * 26, 14 + w), (32 + s * 30, 30 + w), (32 + s * 12, 40)], 'wing', 'wings')]
    p += [P([(22, 44), (42, 44), (40, 52), (24, 52)], 'cup', 'torso')]
    for i in range(6):
        p += [L([(23 + i * 3.5, 52), (22 + i * 4, 62)], 2, 'syr2' if i % 2 else 'syr1', 'torso')]
    p += [E(32, 30, 12, 13, 'ice', 'head')]
    p += [P(half_ell(32, 24, 13, 9) + [(45, 24), (19, 24)], 'syr1', 'head'), P(half_ell(40, 22, 6, 6), 'syr2', 'head')]
    p += flower(22, 18, 2.5, 'syr2', 'cup', 'head')
    p += eye(27, 31, 2.5, 3) + eye(37, 31, 2.5, 3)
    p += [L([(30, 36), (32, 37), (34, 36)], 1, 'line', 'head'), E(22, 35, 2, 1.2, 'cheek', 'head'), E(42, 35, 2, 1.2, 'cheek', 'head')]
    return p


def sirupfee_back(f):
    w = -3 if f else 0
    p = []
    for s in (-1, 1):
        p += [P([(32 + s * 8, 30), (32 + s * 28, 10 + w), (32 + s * 32, 30 + w), (32 + s * 12, 42)], 'wing', 'wings')]
    p += [P([(20, 46), (44, 46), (42, 54), (22, 54)], 'cup', 'torso')]
    for i in range(7):
        p += [L([(21 + i * 3.6, 54), (20 + i * 4, 64)], 2, 'syr2' if i % 2 else 'syr1', 'torso')]
    p += [E(32, 30, 14, 15, 'ice', 'head'), P(half_ell(32, 26, 15, 11) + [(47, 26), (17, 26)], 'syr1', 'head')]
    return p


SHAVE_PAL = [(48, 32, 56), (240, 248, 255), (200, 216, 240), (255, 255, 255), (144, 160, 200), (248, 104, 136), (208, 56, 96),
             (96, 184, 248), (48, 128, 208), (248, 216, 120), (216, 168, 72), (224, 240, 255), (255, 255, 255), (64, 48, 96), (248, 168, 200)]
SHAVE_SHINY = [(48, 32, 56), (240, 248, 255), (200, 216, 240), (255, 255, 255), (144, 160, 200), (120, 216, 120), (64, 160, 72),
               (248, 216, 72), (208, 160, 32), (200, 160, 248), (152, 104, 216), (224, 240, 255), (255, 255, 255), (64, 48, 96), (248, 168, 200)]
sirupi = mk('Sirupi', SHAVE_PAL, SHAVE_SHINY, SHAVE_REG, sirupi_front, sirupi_back, {'head': (0, 1)}, 0.75)
sirupfee = mk('Sirupfee', SHAVE_PAL, SHAVE_SHINY, SHAVE_REG, sirupfee_front, sirupfee_back, {'head': (0, -1), 'torso': (0, -1)})


# ------------------------------------------------------------------ WURMI / DUENDRACHE  ground/dragon
WORM_REG = {'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'fin': Region(8, 9, None, 9), 'sand': Region(10, 11, None, 11),
            'horn': Region(12, 7, None, 7), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True)}


def wurmi_front(f):
    s = 1 if f else 0
    p = [E(32, 58, 22, 5, 'sand', 'ground')]
    p += [L([(32, 58), (30, 44), (32, 34)], 12, 'body', 'torso')]
    for y in (52, 46):
        p += [L([(26, y), (36, y)], 1, 'line', 'torso')]
    p += [E(32, 30, 11, 10, 'body', 'head'), E(32, 35, 6, 4, 'belly', 'head')]
    p += [P([(22, 26), (14, 18 - s), (22, 22)], 'fin', 'head'), P([(42, 26), (50, 18 - s), (42, 22)], 'fin', 'head')]
    p += [P(leaf(30, 22, 26, 12, 2), 'horn', 'head'), P(leaf(34, 22, 38, 12, 2), 'horn', 'head')]
    p += eye(27, 29, 2.5, 3) + eye(37, 29, 2.5, 3)
    p += [L([(29, 36), (35, 36)], 1, 'line', 'head')]
    p += [E(12, 56, 3, 2, 'sand', 'ground'), E(52, 55, 3, 2, 'sand', 'ground')]
    return p


def wurmi_back(f):
    p = [E(32, 60, 26, 5, 'sand', 'ground'), L([(32, 60), (32, 44), (32, 34)], 14, 'body', 'torso')]
    p += [E(32, 30, 13, 11, 'body', 'head'), P([(20, 26), (10, 16), (20, 22)], 'fin', 'head'), P([(44, 26), (54, 16), (44, 22)], 'fin', 'head')]
    for y in (48, 40):
        p += [L([(26, y), (38, y)], 1, 'line', 'torso')]
    return p


def duendrache_front(f):
    s = 2 if f else 0
    p = [E(32, 60, 28, 4, 'sand', 'ground')]
    p += [L([(8, 60), (14, 50), (24, 48), (34, 52), (44, 46), (50, 34), (44, 24)], 11, 'body', 'torso')]
    for x, y in ((14, 50), (24, 48), (34, 52), (44, 46), (50, 34)):
        p += [P([(x - 2, y - 4), (x, y - 10), (x + 3, y - 4)], 'fin', 'torso')]
    p += [E(38, 20, 12, 10, 'body', 'head'), E(30, 24, 8, 5, 'belly', 'head')]
    p += [P([(28, 22), (18, 30 + s), (30, 28)], 'horn', 'head')]
    p += [P(leaf(40, 12, 36, -2, 3), 'horn', 'head'), P(leaf(46, 12, 54, 0, 3), 'horn', 'head')]
    p += [P([(48, 18), (60, 14), (52, 24)], 'fin', 'head')]
    p += eye(35, 18, 2.5, 3, -1) + eye(44, 18, 2.5, 3, -1)
    p += [L([(32, 14), (38, 16)], 1, 'line', 'head')]
    return p


def duendrache_back(f):
    p = [E(32, 62, 30, 4, 'sand', 'ground')]
    p += [L([(58, 62), (52, 52), (40, 50), (28, 54), (18, 46), (16, 34), (24, 24)], 13, 'body', 'torso')]
    for x, y in ((52, 52), (40, 50), (28, 54), (18, 46), (16, 34)):
        p += [P([(x - 3, y - 5), (x, y - 12), (x + 3, y - 5)], 'fin', 'torso')]
    p += [E(28, 20, 13, 11, 'body', 'head'), P(leaf(22, 12, 16, -2, 3.5), 'horn', 'head'), P(leaf(32, 12, 38, -2, 3.5), 'horn', 'head')]
    return p


WORM_PAL = [(40, 24, 16), (200, 144, 80), (152, 104, 48), (232, 184, 120), (104, 64, 32), (248, 224, 176), (216, 184, 128),
            (88, 160, 168), (48, 112, 128), (240, 208, 144), (208, 168, 96), (248, 240, 216), (255, 255, 255), (64, 40, 24), (248, 152, 152)]
WORM_SHINY = [(40, 24, 16), (120, 136, 88), (80, 96, 56), (168, 184, 128), (48, 64, 32), (232, 240, 200), (192, 208, 160),
              (216, 96, 72), (168, 56, 40), (240, 208, 144), (208, 168, 96), (248, 240, 216), (255, 255, 255), (64, 40, 24), (248, 152, 152)]
wurmi = mk('Wurmi', WORM_PAL, WORM_SHINY, WORM_REG, wurmi_front, wurmi_back, {'head': (0, 1), 'torso': (0, 1)}, 0.8)
duendrache = mk('Duendrache', WORM_PAL, WORM_SHINY, WORM_REG, duendrache_front, duendrache_back, {'head': (0, 1)})


# ------------------------------------------------------------------ SPUKPILZ / MODERPILZ  ghost/poison
SHROOM_REG = {'cap': Region(2, 3, 4, 5), 'stem': Region(6, 7, None, 7), 'spot': Region(8, flat=True), 'glow': Region(9, 10, None, 10),
              'wisp': Region(11, 12, None, 12), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True)}


def spukpilz_front(f):
    b = 1 if f else 0
    p = [P([(22, 54), (42, 54), (44, 62), (36, 58), (32, 63), (28, 58), (20, 62)], 'wisp', 'tail')]
    p += [E(32, 46, 9, 10, 'stem', 'torso')]
    p += eye(28, 46, 2.5, 3) + eye(36, 46, 2.5, 3)
    p += [L([(30, 51), (32, 52), (34, 51)], 1, 'line', 'torso')]
    p += [P(half_ell(32, 36, 18, 14) + [(50, 36), (14, 36)], 'cap', 'head')]
    for x, y in ((24, 30), (34, 26), (42, 32), (30, 34)):
        p += [E(x, y, 2.5, 2, 'spot', 'head')]
    p += [E(14, 26 - b, 2.5, 2.5, 'glow', 'fx'), E(50, 22 + b, 2, 2, 'glow', 'fx')]
    return p


def spukpilz_back(f):
    p = [P([(20, 56), (44, 56), (46, 64), (18, 64)], 'wisp', 'tail'), E(32, 48, 11, 11, 'stem', 'torso')]
    p += [P(half_ell(32, 40, 22, 18) + [(54, 40), (10, 40)], 'cap', 'head')]
    for x, y in ((22, 32), (34, 26), (44, 34), (30, 36)):
        p += [E(x, y, 3, 2.5, 'spot', 'head')]
    return p


def moderpilz_front(f):
    b = 2 if f else 0
    p = [P([(16, 54), (48, 54), (52, 63), (42, 58), (32, 64), (22, 58), (12, 63)], 'wisp', 'tail')]
    p += [L([(22, 44), (10, 40), (6, 32 - b)], 4, 'stem', 'arms'), L([(42, 44), (54, 40), (58, 32 - b)], 4, 'stem', 'arms')]
    p += [E(6, 30 - b, 3.5, 3, 'glow', 'arms'), E(58, 30 - b, 3.5, 3, 'glow', 'arms')]
    p += [E(32, 46, 12, 12, 'stem', 'torso')]
    p += [E(27, 44, 3, 3.5, 'dark', 'torso'), E(37, 44, 3, 3.5, 'dark', 'torso'), E(27, 44, 1.5, 1.5, 'glow', 'torso'), E(37, 44, 1.5, 1.5, 'glow', 'torso')]
    p += [P([(26, 50), (38, 50), (34, 54), (30, 54)], 'dark', 'torso')]
    p += [P(half_ell(32, 34, 26, 20) + zigzag(58, 6, 34, 3, 10)[1:], 'cap', 'head')]
    for x, y in ((18, 28), (30, 20), (42, 24), (48, 32), (26, 32)):
        p += [E(x, y, 3, 2.5, 'spot', 'head')]
    return p


def moderpilz_back(f):
    p = [P([(14, 56), (50, 56), (54, 64), (10, 64)], 'wisp', 'tail'), E(32, 48, 13, 12, 'stem', 'torso')]
    p += [E(6, 36, 4, 4, 'glow', 'arms'), E(58, 36, 4, 4, 'glow', 'arms')]
    p += [P(half_ell(32, 38, 28, 24) + zigzag(60, 4, 38, 3, 10)[1:], 'cap', 'head')]
    for x, y in ((16, 30), (30, 20), (44, 24), (50, 34), (28, 32)):
        p += [E(x, y, 3.5, 3, 'spot', 'head')]
    return p


SHROOM_PAL = [(24, 16, 40), (136, 72, 184), (96, 40, 144), (184, 128, 224), (64, 24, 104), (232, 224, 200), (192, 184, 160),
              (200, 248, 120), (176, 248, 96), (232, 255, 184), (120, 96, 168), (80, 64, 128), (255, 255, 255), (232, 200, 48), (248, 152, 200)]
SHROOM_SHINY = [(24, 16, 40), (216, 88, 72), (168, 48, 40), (240, 144, 120), (120, 24, 24), (240, 232, 208), (200, 192, 168),
                (248, 248, 200), (120, 216, 248), (224, 248, 255), (96, 120, 168), (64, 80, 128), (255, 255, 255), (232, 200, 48), (248, 152, 200)]
spukpilz = mk('Spukpilz', SHROOM_PAL, SHROOM_SHINY, SHROOM_REG, spukpilz_front, spukpilz_back, {'head': (0, -1), 'torso': (0, -1)}, 0.8)
moderpilz = mk('Moderpilz', SHROOM_PAL, SHROOM_SHINY, SHROOM_REG, moderpilz_front, moderpilz_back, {'head': (0, -1), 'torso': (0, -1)})


# ------------------------------------------------------------------ NAUTI / NAUTILOR  psychic/steel
NAUT_REG = {'shell': Region(2, 3, 4, 5), 'stripe': Region(6, flat=True), 'body': Region(7, 8, 9, 8), 'tent': Region(7, 8, None, 8),
            'gem': Region(10, 11, None, 11), 'steel': Region(12, 3, 4, 3), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True)}


def spiral_shell(cx, cy, r, g='shell', stripes=5):
    p = [E(cx, cy, r, r, 'shell', g)]
    for k in range(stripes):
        a = -math.pi * 0.2 + k * math.pi * 0.28
        p.append(L([(cx + math.cos(a) * r * 0.35, cy + math.sin(a) * r * 0.35), (cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95)], 2, 'stripe', g))
    p += [E(cx + r * 0.1, cy - r * 0.05, r * 0.35, r * 0.35, 'steel', g)]
    return p


def nauti_front(f):
    w = 2 if f else 0
    p = spiral_shell(36, 34, 18)
    for i, y in enumerate((44, 48, 52)):
        p += [L([(22, y - 4), (14, y + (w if i % 2 else -w)), (10, y + 2)], 2, 'tent', 'tent')]
    p += [E(22, 40, 9, 9, 'body', 'head'), E(18, 34, 2.5, 2.5, 'gem', 'head')]
    p += eye(20, 41, 3, 3.5, -1)
    return p


def nauti_back(f):
    p = []
    for x in (14, 22, 30):
        p += [L([(x + 6, 50), (x, 60)], 2, 'tent', 'tent')]
    p += spiral_shell(34, 36, 22)
    return p


def nautilor_front(f):
    w = 3 if f else 0
    p = []
    for i, y in enumerate((44, 48, 52, 56)):
        p += [L([(22, y - 6), (10, y + (w if i % 2 else -w)), (4, y + 2)], 3, 'tent', 'tent')]
    p += spiral_shell(38, 32, 22, stripes=6)
    for a in range(5):
        ang = -math.pi * 0.9 + a * 0.4
        p += [P([(38 + math.cos(ang) * 20, 32 + math.sin(ang) * 20), (38 + math.cos(ang + 0.1) * 28, 32 + math.sin(ang + 0.1) * 28),
                 (38 + math.cos(ang + 0.25) * 20, 32 + math.sin(ang + 0.25) * 20)], 'steel', 'shell')]
    p += [E(20, 40, 11, 10, 'body', 'head'), E(14, 32, 3, 3, 'gem', 'head'), E(26, 32, 2.5, 2.5, 'gem', 'head')]
    p += eye(15, 40, 2.5, 3, -1) + eye(25, 40, 2.5, 3, -1)
    p += [L([(12, 36), (17, 37)], 1, 'line', 'head')]
    return p


def nautilor_back(f):
    p = []
    for x in (8, 16, 24, 32):
        p += [L([(x + 8, 50), (x, 62)], 3, 'tent', 'tent')]
    p += spiral_shell(34, 34, 26, stripes=6)
    for a in range(6):
        ang = -math.pi * 0.95 + a * 0.38
        p += [P([(34 + math.cos(ang) * 24, 34 + math.sin(ang) * 24), (34 + math.cos(ang + 0.1) * 31, 34 + math.sin(ang + 0.1) * 31),
                 (34 + math.cos(ang + 0.25) * 24, 34 + math.sin(ang + 0.25) * 24)], 'steel', 'shell')]
    return p


NAUT_PAL = [(32, 24, 32), (240, 224, 200), (208, 184, 152), (255, 248, 232), (152, 128, 104), (184, 88, 64), (232, 160, 200),
            (192, 112, 160), (248, 200, 224), (120, 200, 248), (64, 144, 216), (176, 184, 208), (255, 255, 255), (112, 48, 136), (248, 152, 152)]
NAUT_SHINY = [(32, 24, 32), (232, 232, 248), (192, 192, 216), (255, 255, 255), (136, 136, 168), (64, 96, 184), (152, 224, 168),
              (96, 176, 120), (200, 248, 208), (248, 120, 160), (200, 64, 112), (216, 192, 120), (255, 255, 255), (112, 48, 136), (248, 152, 152)]
nauti = mk('Nauti', NAUT_PAL, NAUT_SHINY, NAUT_REG, nauti_front, nauti_back, {'head': (0, 1), 'shell': (0, 1)}, 0.8)
nautilor = mk('Nautilor', NAUT_PAL, NAUT_SHINY, NAUT_REG, nautilor_front, nautilor_back, {'head': (0, 1), 'shell': (0, 1)})


# ------------------------------------------------------------------ KUEKI / HAHNOA  normal/flying (island chickens)
HEN_REG = {'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'comb': Region(8, 9, None, 9), 'tail': Region(10, 11, 12, 11),
           'beak': Region(13, 7, None, 7), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True)}


def kueki_front(f):
    s = 1 if f else 0
    p = [P([(40, 44), (52, 30), (56, 36), (54, 46), (44, 52)], 'tail', 'tail')]
    p += [L([(28, 54), (27, 60)], 2, 'beak', 'legs'), L([(36, 54), (37, 60)], 2, 'beak', 'legs')]
    p += [E(32, 44, 13, 11, 'body', 'torso'), E(30, 47, 7, 7, 'belly', 'torso')]
    p += [P([(22, 40), (14, 48 - s), (22, 50)], 'body', 'wings'), P([(42, 40), (50, 48 - s), (42, 50)], 'body', 'wings')]
    p += [E(30, 28, 10, 9, 'body', 'head')]
    p += [E(27, 18, 3, 3, 'comb', 'head'), E(32, 17, 3, 3.5, 'comb', 'head')]
    p += [P([(22, 28), (14, 30), (22, 32)], 'beak', 'head'), E(22, 35, 2, 2.5, 'comb', 'head')]
    p += eye(27, 27, 3, 3.5, -1) + eye(36, 27, 2.5, 3, -1)
    return p


def kueki_back(f):
    p = [P([(26, 42), (14, 26), (10, 34), (14, 46), (22, 52)], 'tail', 'tail')]
    p += [E(32, 46, 15, 12, 'body', 'torso'), E(32, 28, 11, 10, 'body', 'head')]
    p += [E(29, 17, 3.5, 3.5, 'comb', 'head'), E(35, 16, 3.5, 4, 'comb', 'head')]
    return p


def hahnoa_front(f):
    s = 3 if f else 0
    p = []
    for i, (x, y) in enumerate(((44, 20), (52, 14), (58, 24), (60, 34))):
        p += [P(leaf(42, 42, x, y - (s if i % 2 else 0), 4), 'tail', 'tail')]
    p += [L([(26, 52), (24, 62)], 3, 'beak', 'legs'), L([(38, 52), (40, 62)], 3, 'beak', 'legs')]
    p += [E(32, 42, 15, 13, 'body', 'torso'), E(29, 46, 8, 9, 'belly', 'torso')]
    p += [P([(20, 36), (4, 34 - s), (8, 44), (20, 50)], 'body', 'wings'), P([(44, 36), (58, 44 - s), (52, 50), (44, 50)], 'body', 'wings')]
    p += [E(28, 22, 10, 9, 'body', 'head')]
    p += [P(zigzag(22, 36, 13, -5, 4) + [(36, 15), (22, 15)], 'comb', 'head')]
    p += [P([(19, 22), (8, 25), (19, 27)], 'beak', 'head'), E(19, 31, 2.5, 3.5, 'comb', 'head')]
    p += eye(25, 21, 2.5, 3, -1) + eye(33, 21, 2.5, 3, -1)
    p += [L([(22, 17), (28, 19)], 1, 'line', 'head')]
    return p


def hahnoa_back(f):
    p = []
    for x, y in ((20, 18), (12, 12), (6, 24), (4, 34)):
        p += [P(leaf(22, 42, x, y, 4.5), 'tail', 'tail')]
    p += [E(34, 46, 17, 14, 'body', 'torso'), P([(20, 40), (2, 36), (8, 50)], 'body', 'wings'), P([(48, 40), (62, 36), (58, 50)], 'body', 'wings')]
    p += [E(34, 26, 11, 10, 'body', 'head'), P(zigzag(26, 42, 16, -6, 4) + [(42, 18), (26, 18)], 'comb', 'head')]
    return p


HEN_PAL = [(32, 24, 16), (200, 120, 56), (152, 80, 32), (232, 168, 96), (104, 48, 24), (248, 224, 176), (216, 184, 128),
           (232, 48, 48), (176, 24, 32), (48, 120, 96), (24, 80, 64), (88, 168, 136), (248, 200, 72), (40, 32, 24), (248, 152, 152)]
HEN_PAL[12] = (248, 200, 72)
HEN_SHINY = [(32, 24, 16), (232, 232, 224), (192, 192, 184), (255, 255, 248), (136, 136, 128), (248, 240, 224), (216, 208, 192),
             (232, 48, 48), (176, 24, 32), (120, 72, 160), (80, 40, 120), (168, 120, 208), (248, 200, 72), (40, 32, 24), (248, 152, 152)]
HEN_REG2 = dict(HEN_REG)
HEN_REG2['beak'] = Region(13, 7, None, 7)
kueki = mk('Kueki', HEN_PAL, HEN_SHINY, HEN_REG2, kueki_front, kueki_back, {'head': (0, 1)}, 0.75)
hahnoa = mk('Hahnoa', HEN_PAL, HEN_SHINY, HEN_REG2, hahnoa_front, hahnoa_back, {'head': (0, 1), 'torso': (0, 1)})
for _m in (kueki, hahnoa):       # beak / feet colour is the yellow of index 13, eyes need their own
    _m.palette[13] = (248, 200, 72)
    _m.shiny[13] = (248, 200, 72)
    _m.regions['eyew'] = Region(6, None, None, 1, flat=True)
    _m.regions['shine'] = Region(6, flat=True)
    _m.regions['iris'] = Region(14, flat=True)


# ------------------------------------------------------------------ BANANI / BANAFFE  grass/fighting
APE_REG = {'fur': Region(2, 3, 4, 5), 'face': Region(6, 7, None, 7), 'leaf': Region(8, 9, None, 9), 'banana': Region(10, 11, None, 11),
           'band': Region(12, 9, None, 9), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True)}


def banani_front(f):
    s = 1 if f else 0
    p = [L([(40, 54), (52, 52), (56, 42), (52, 36)], 3, 'fur', 'tail')]
    p += [E(31, 48, 11, 10, 'fur', 'torso'), E(30, 50, 6, 7, 'face', 'torso')]
    p += [E(24, 58, 5, 3, 'fur'), E(38, 58, 5, 3, 'fur')]
    p += [L([(21, 44), (14, 50 - s)], 3, 'fur', 'arms'), L([(41, 44), (46, 38)], 3, 'fur', 'arms')]
    p += [P([(44, 38), (50, 26), (54, 28), (48, 40)], 'banana', 'arms')]
    p += [E(30, 30, 12, 10, 'fur', 'head'), E(30, 33, 8, 6, 'face', 'head')]
    p += [E(17, 30, 3.5, 4, 'face', 'head'), E(43, 30, 3.5, 4, 'face', 'head')]
    p += [P(leaf(30, 21, 22, 10, 3), 'leaf', 'head'), P(leaf(30, 21, 38, 10, 3), 'leaf', 'head')]
    p += eye(26, 30, 2.5, 3) + eye(34, 30, 2.5, 3)
    p += [L([(28, 36), (30, 37), (32, 36)], 1, 'line', 'head')]
    return p


def banani_back(f):
    p = [L([(32, 58), (18, 56), (10, 46), (14, 38)], 4, 'fur', 'tail')]
    p += [E(33, 50, 13, 11, 'fur', 'torso'), E(33, 32, 14, 12, 'fur', 'head'), E(19, 32, 4, 4.5, 'face', 'head'), E(47, 32, 4, 4.5, 'face', 'head')]
    p += [P(leaf(33, 22, 22, 10, 3.5), 'leaf', 'head'), P(leaf(33, 22, 44, 10, 3.5), 'leaf', 'head')]
    return p


def banaffe_front(f):
    s = 2 if f else 0
    p = []
    p += [E(22, 58, 7, 5, 'fur'), E(42, 58, 7, 5, 'fur')]
    p += [E(32, 42, 17, 15, 'fur', 'torso'), E(32, 46, 10, 10, 'face', 'torso')]
    # banana-leaf belt and wraps
    p += [L([(15, 50), (49, 50)], 3, 'band', 'torso'), P(leaf(46, 50, 56, 60, 3), 'leaf', 'torso')]
    p += [L([(16, 34), (6, 44), (6, 52 - s)], 6, 'fur', 'arms'), L([(48, 34), (58, 44), (58, 52 - s)], 6, 'fur', 'arms')]
    p += [E(6, 54 - s, 5, 5, 'banana', 'arms'), E(58, 54 - s, 5, 5, 'banana', 'arms')]
    p += [E(32, 22, 11, 9, 'fur', 'head'), E(32, 25, 7, 5, 'face', 'head')]
    p += [P(leaf(32, 14, 20, 2, 3.5), 'leaf', 'head'), P(leaf(32, 14, 44, 2, 3.5), 'leaf', 'head'), P(leaf(32, 14, 32, 0, 3), 'leaf', 'head')]
    p += eye(28, 22, 2.5, 3) + eye(36, 22, 2.5, 3)
    p += [L([(25, 18), (30, 20)], 1, 'line', 'head'), L([(34, 20), (39, 18)], 1, 'line', 'head'), L([(29, 28), (35, 28)], 1, 'line', 'head')]
    return p


def banaffe_back(f):
    p = [E(20, 60, 8, 4, 'fur'), E(44, 60, 8, 4, 'fur')]
    p += [E(6, 42, 7, 10, 'fur', 'arms'), E(58, 42, 7, 10, 'fur', 'arms')]
    p += [E(32, 42, 20, 17, 'fur', 'torso'), L([(12, 52), (52, 52)], 3, 'band', 'torso')]
    p += [E(32, 22, 12, 10, 'fur', 'head'), P(leaf(32, 14, 18, 2, 4), 'leaf', 'head'), P(leaf(32, 14, 46, 2, 4), 'leaf', 'head')]
    return p


APE_PAL = [(32, 24, 16), (152, 104, 64), (104, 64, 40), (192, 144, 96), (72, 40, 24), (240, 208, 160), (208, 168, 120),
           (104, 184, 72), (56, 128, 48), (248, 224, 80), (208, 168, 40), (96, 168, 64), (255, 255, 255), (64, 40, 24), (248, 152, 152)]
APE_SHINY = [(32, 24, 16), (232, 192, 96), (184, 144, 56), (248, 224, 144), (136, 96, 32), (248, 232, 200), (224, 200, 160),
             (104, 184, 72), (56, 128, 48), (248, 120, 160), (200, 72, 120), (96, 168, 64), (255, 255, 255), (64, 40, 24), (248, 152, 152)]
banani = mk('Banani', APE_PAL, APE_SHINY, APE_REG, banani_front, banani_back, {'head': (0, 1), 'arms': (0, 1)}, 0.8)
banaffe = mk('Banaffe', APE_PAL, APE_SHINY, APE_REG, banaffe_front, banaffe_back, {'head': (0, 1), 'torso': (0, 1)})


# ------------------------------------------------------------------ AALI / NACHTAAL  dark/electric
EEL_REG = {'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'bolt': Region(8, 9, 10, 9), 'glow': Region(10, flat=True),
           'fin': Region(11, 12, None, 12), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True), 'fang': Region(6, flat=True)}


def aali_front(f):
    s = 2 if f else 0
    p = [L([(10, 58), (24, 60), (40, 58), (48, 50), (42, 42), (32, 40)], 8, 'body', 'torso')]
    p += [P([(6, 56), (0, 50 + s), (2, 62)], 'fin', 'tail')]
    for x, y in ((18, 59), (32, 59), (46, 52)):
        p += [E(x, y - 3, 1.5, 1.5, 'glow', 'torso')]
    p += [E(28, 30, 10, 9, 'body', 'head'), E(26, 34, 6, 3, 'belly', 'head')]
    p += [P([(34, 22), (42, 14), (38, 26)], 'fin', 'head')]
    p += bolt(16, 18 - s, 3) + bolt(42, 26 + s, 2.5)
    p += eye(24, 28, 3, 3, -1) + eye(33, 28, 2.5, 3, -1)
    p += [L([(20, 35), (28, 35)], 1, 'line', 'head')]
    return p


def aali_back(f):
    p = [L([(56, 60), (40, 62), (24, 58), (16, 50), (22, 42), (34, 38)], 10, 'body', 'torso')]
    p += [E(36, 28, 12, 11, 'body', 'head'), P([(40, 18), (50, 10), (46, 24)], 'fin', 'head')]
    for x, y in ((48, 58), (30, 58), (18, 48)):
        p += [E(x, y - 3, 2, 2, 'glow', 'torso')]
    return p


def nachtaal_front(f):
    s = 3 if f else 0
    p = [L([(4, 60), (18, 62), (34, 60), (48, 54), (54, 42), (46, 32), (36, 28)], 10, 'body', 'torso')]
    p += [P([(2, 58), (-2, 48 + s), (0, 62)], 'fin', 'tail')]
    for x, y in ((12, 60), (26, 61), (40, 58), (52, 48), (50, 36)):
        p += [P([(x - 2, y - 5), (x, y - 11), (x + 2, y - 5)], 'fin', 'torso'), E(x, y - 1, 1.5, 1.5, 'glow', 'torso')]
    p += [E(28, 22, 12, 10, 'body', 'head'), E(24, 27, 8, 4, 'belly', 'head')]
    p += [P([(18, 26), (14, 30), (24, 30)], 'fang', 'head')]
    p += [P(leaf(30, 14, 26, 0, 3), 'bolt', 'head'), P(leaf(36, 14, 44, 2, 3), 'bolt', 'head')]
    p += bolt(8, 14 - s, 4) + bolt(52, 12 + s, 3.5)
    p += eye(23, 20, 3, 3, -1) + eye(33, 20, 2.5, 3, -1)
    p += [L([(19, 16), (26, 18)], 1, 'line', 'head'), L([(16, 28), (30, 28)], 1, 'line', 'head')]
    return p


def nachtaal_back(f):
    p = [L([(60, 62), (44, 63), (28, 60), (16, 52), (12, 40), (20, 30), (32, 26)], 12, 'body', 'torso')]
    for x, y in ((52, 62), (36, 61), (22, 56), (14, 46), (16, 34)):
        p += [P([(x - 3, y - 6), (x, y - 13), (x + 3, y - 6)], 'fin', 'torso')]
    p += [E(36, 20, 13, 11, 'body', 'head'), P(leaf(32, 12, 26, -2, 3.5), 'bolt', 'head'), P(leaf(40, 12, 48, -2, 3.5), 'bolt', 'head')]
    return p


EEL_PAL = [(16, 16, 32), (48, 48, 88), (32, 32, 64), (80, 80, 128), (20, 20, 48), (200, 192, 168), (160, 152, 128),
           (248, 224, 64), (216, 160, 24), (255, 248, 168), (104, 64, 144), (72, 40, 104), (255, 255, 255), (248, 216, 64), (248, 152, 152)]
EEL_SHINY = [(16, 16, 32), (40, 88, 64), (24, 56, 40), (72, 136, 104), (16, 40, 24), (216, 216, 184), (176, 176, 144),
             (120, 232, 248), (56, 176, 216), (224, 255, 255), (200, 72, 72), (144, 40, 40), (255, 255, 255), (120, 232, 248), (248, 152, 152)]
aali = mk('Aali', EEL_PAL, EEL_SHINY, EEL_REG, aali_front, aali_back, {'head': (0, 1)}, 0.8)
nachtaal = mk('Nachtaal', EEL_PAL, EEL_SHINY, EEL_REG, nachtaal_front, nachtaal_back, {'head': (0, 1)})


MONS3 = [lavadi, vulkadrak, fackli, fackelhund, tausi, tausendra, horni, hornkaefer, staubi, staubspuk,
         quallmi, eisqualle, sirupi, sirupfee, wurmi, duendrache, spukpilz, moderpilz, nauti, nautilor,
         kueki, hahnoa, banani, banaffe, aali, nachtaal]


# ---------------------------------------------------------------------------------------------
# markings in the style of the GBA games: belly segments and clean round spots (engine.texture)
# ---------------------------------------------------------------------------------------------
import copy  # noqa: E402
import mons2 as _mons2  # noqa: E402

TEXTURES = {
    'Leili': {'belly': 'plates'}, 'Hulala': {}, 'Skraiti': {'belly': 'plates', 'body': 'spots'},
    'Skraitor': {'belly': 'plates', 'body': 'spots'}, 'Lavadi': {'belly': 'plates'},
    'Vulkadrak': {'belly': 'plates'}, 'Tausi': {'belly': 'plates'}, 'Tausendra': {'belly': 'plates'},
    'Horni': {'belly': 'plates'}, 'Hornkaefer': {'belly': 'plates'}, 'Wurmi': {'belly': 'plates'},
    'Duendrache': {'belly': 'plates'}, 'Aali': {'belly': 'plates'}, 'Nachtaal': {'belly': 'plates'},
    'Spukpilz': {'cap': 'spots'}, 'Moderpilz': {'cap': 'spots'}, 'Duenkrab': {'stone': 'spots'},
    'Rochvolt': {'body': 'spots'}, 'Gewitti': {'belly': 'plates'},
}
for _m in _mons2.MONS2 + MONS3:
    for _key, _tex in TEXTURES.get(_m.name, {}).items():
        if _key in _m.regions:
            _m.regions = dict(_m.regions)
            _m.regions[_key] = copy.copy(_m.regions[_key])
            _m.regions[_key].tex = _tex
