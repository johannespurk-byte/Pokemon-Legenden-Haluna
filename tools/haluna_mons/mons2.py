"""The second wave of Haluna Pokémon: seven families that live all over the islands.

Same rules as mons.py: 64x64 views 'front', 'back' and 'side' (overworld, facing left),
frame 0/1 for the two animation frames, index 0 transparent, index 1 the outline.
"""
import math
from engine import Region, E, P, L, X, mirror
from mons import Mon, eye, leaf, half_ell, zigzag

BG = (152, 208, 160)


def std_regions(extra):
    r = {'eyew': Region(13, None, None, 1, flat=True), 'iris': Region(14, flat=True),
         'pupil': Region(1, flat=True), 'shine': Region(13, flat=True), 'dark': Region(1, flat=True)}
    r.update(extra)
    return r


def flower(cx, cy, r, reg, mid, g=None):
    """A small five-petal flower."""
    p = []
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        p.append(E(cx + math.cos(a) * r, cy + math.sin(a) * r, r * 0.75, r * 0.75, reg, g))
    p.append(E(cx, cy, r * 0.5, r * 0.5, mid, g))
    return p


def crystal(x, y, w, h, g='body'):
    """A salt crystal: a pointed hexagonal prism standing at (x, y) (bottom middle)."""
    return [P([(x - w, y), (x - w, y - h * 0.7), (x, y - h), (x + w, y - h * 0.7), (x + w, y)], 'salt', g),
            L([(x, y - h + 1), (x, y - 1)], 1, 'saltline', g)]


def bolt(x, y, s, reg='bolt', g=None):
    """A lightning bolt pointing down from (x, y), size s."""
    return [P([(x, y), (x + s * 0.9, y), (x + s * 0.3, y + s * 0.9), (x + s, y + s * 0.9),
               (x - s * 0.1, y + s * 2.2), (x + s * 0.25, y + s * 1.2), (x - s * 0.3, y + s * 1.2)], reg, g)]


# =============================================================================================
# LEILI: bug/fairy, a caterpillar curled up in a lei garland
# =============================================================================================
leili = Mon()
leili.name = 'Leili'
leili.palette = [BG, (32, 48, 24),
                 (168, 216, 96), (112, 168, 56), (216, 240, 152), (72, 120, 40),     # 2-5 body
                 (248, 240, 200), (216, 200, 144),                                    # 6-7 belly
                 (248, 128, 168), (208, 72, 120), (255, 200, 216),                    # 8-10 pink flowers
                 (248, 216, 72), (216, 160, 32),                                      # 11-12 yellow
                 (255, 255, 255), (64, 40, 96), (248, 160, 160)]                      # 13, 14 iris, 15 cheek
leili.shiny = [BG, (40, 32, 48),
               (240, 200, 104), (200, 152, 56), (255, 232, 168), (152, 104, 40),
               (248, 240, 200), (216, 200, 144),
               (136, 160, 248), (88, 104, 208), (200, 216, 255),
               (255, 255, 255), (208, 208, 224),
               (255, 255, 255), (64, 40, 96), (248, 160, 160)]
leili.regions = std_regions({'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7),
                             'pink': Region(8, 9, 10, 9), 'yel': Region(11, 12, None, 12),
                             'line': Region(5, flat=True), 'cheek': Region(15, flat=True)})


def lei(cx, cy, rx, ry, n, g, start=0.0, end=math.pi):
    p = []
    for i in range(n):
        a = start + (end - start) * i / (n - 1)
        p += flower(cx + math.cos(a) * rx, cy + math.sin(a) * ry, 2.6, 'pink' if i % 2 == 0 else 'yel', 'yel' if i % 2 == 0 else 'pink', g)
    return p


def leili_front(f):
    p = []
    # tail segments curling behind
    p += [E(46, 55, 6, 5, 'body', 'tail'), E(52, 49, 5, 4.5, 'body', 'tail'), E(55, 43, 4, 4, 'body', 'tail')]
    p += [E(36, 56, 8, 6, 'body', 'torso'), E(34, 58, 5, 3, 'belly', 'torso')]
    p += [E(28, 50, 8, 7, 'body', 'torso')]
    for x in (24, 31, 38, 44):
        p += [E(x, 61, 2, 1.5, 'line', 'torso')]
    # head
    p += [E(26, 34, 14, 12, 'body', 'head'), E(25, 38, 9, 6, 'belly', 'head')]
    p += [L([(20, 24), (16, 15)], 1, 'line', 'head'), L([(31, 23), (35, 14)], 1, 'line', 'head')]
    p += flower(16, 13, 2.4, 'pink', 'yel', 'head') + flower(35, 12, 2.4, 'yel', 'pink', 'head')
    p += eye(20, 33, 3.5, 4) + eye(31, 33, 3.5, 4)
    p += [E(15, 38, 2, 1.5, 'cheek', 'head'), E(36, 38, 2, 1.5, 'cheek', 'head')]
    p += [L([(24, 39), (26, 40), (28, 39)], 1, 'line', 'head')]
    # lei garland around the neck
    p += lei(26, 43, 13, 4, 7, 'head')
    return p


def leili_back(f):
    p = []
    p += [E(14, 56, 6, 5, 'body', 'tail'), E(9, 49, 5, 4.5, 'body', 'tail'), E(8, 42, 4, 4, 'body', 'tail')]
    p += [E(28, 56, 10, 7, 'body', 'torso'), E(36, 50, 10, 8, 'body', 'torso')]
    p += [E(36, 34, 16, 14, 'body', 'head')]
    for x, y in ((30, 28), (40, 26), (36, 38)):
        p += [E(x, y, 2, 1.5, 'line', 'head')]
    p += [L([(30, 22), (26, 12)], 1, 'line', 'head'), L([(42, 22), (46, 12)], 1, 'line', 'head')]
    p += flower(26, 10, 2.6, 'pink', 'yel', 'head') + flower(46, 10, 2.6, 'yel', 'pink', 'head')
    p += lei(36, 45, 15, 5, 8, 'head')
    return p


leili.views = {'front': leili_front, 'back': leili_back, 'side': leili_front}
leili.shift = {1: {'head': (0, 1), 'tail': (1, -1)}}
leili.battle_scale = 0.75


# =============================================================================================
# HULALA: bug/fairy, a hula-dancing moth with hibiscus wings and a grass skirt
# =============================================================================================
hulala = Mon()
hulala.name = 'Hulala'
hulala.palette = [BG, (40, 24, 40),
                  (248, 232, 208), (208, 184, 160), (255, 248, 236), (152, 120, 104),   # 2-5 fluffy body
                  (248, 136, 88), (216, 80, 64), (255, 192, 136),                        # 6-8 wings
                  (248, 96, 136), (184, 40, 88),                                         # 9-10 wing spots
                  (216, 192, 96), (160, 136, 56),                                        # 11-12 grass skirt
                  (255, 255, 255), (48, 24, 64), (104, 168, 72)]                         # 13 14 iris 15 leaf
hulala.shiny = [BG, (32, 32, 48),
                (232, 240, 255), (184, 196, 224), (255, 255, 255), (120, 128, 168),
                (120, 208, 240), (56, 144, 208), (184, 240, 255),
                (168, 120, 240), (112, 64, 192),
                (216, 192, 96), (160, 136, 56),
                (255, 255, 255), (48, 24, 64), (104, 168, 72)]
hulala.regions = std_regions({'body': Region(2, 3, 4, 5), 'wing': Region(6, 7, 8, 7),
                              'spot': Region(9, 10, None, 10), 'skirt': Region(11, 12, None, 12),
                              'line': Region(5, flat=True), 'leaf': Region(15, flat=True),
                              'pink': Region(9, 10, None, 10), 'yel': Region(11, 12, None, 12)})


def hula_wing(side, f, g='wings'):
    s = side
    flap = 2 if f else 0
    cx = 32
    up = [(cx + s * 6, 26), (cx + s * 18, 8 + flap), (cx + s * 30, 6 + flap), (cx + s * 31, 18), (cx + s * 22, 30), (cx + s * 8, 32)]
    lo = [(cx + s * 7, 33), (cx + s * 22, 34), (cx + s * 26, 44), (cx + s * 18, 50), (cx + s * 9, 42)]
    p = [P(up, 'wing', g), P(lo, 'wing', g)]
    p += flower(cx + s * 21, 17 + flap * 0.5, 3.5, 'spot', 'yel', g)
    p += [E(cx + s * 17, 41, 3, 3, 'spot', g)]
    return p


def hulala_front(f):
    p = []
    p += hula_wing(-1, f) + hula_wing(1, f)
    # grass skirt
    for i in range(9):
        x = 23 + i * 2.3
        sway = (1 if f else -1) * (i - 4) * 0.25
        p += [L([(x, 44), (x + sway * 3 - 1 + i * 0.1, 59)], 2, 'skirt', 'skirt')]
    p += [E(28, 60, 3, 2, 'line', 'legs'), E(36, 60, 3, 2, 'line', 'legs')]
    # fluffy body and head
    p += [E(32, 38, 8, 9, 'body', 'torso')]
    p += [L([(24, 35), (17, 40), (14, 36)], 3, 'body', 'arms'), L([(40, 35), (47, 40), (50, 36)], 3, 'body', 'arms')]
    p += [E(32, 24, 10, 9, 'body', 'head')]
    # feathery antennae
    p += [P(leaf(28, 17, 18, 4, 3), 'body', 'head'), P(leaf(36, 17, 46, 4, 3), 'body', 'head')]
    p += [L([(27, 16), (19, 6)], 1, 'line', 'head'), L([(37, 16), (45, 6)], 1, 'line', 'head')]
    p += eye(28, 24, 3, 3.5, 1) + eye(37, 24, 3, 3.5, -1)
    p += [L([(31, 29), (32, 30), (33, 29)], 1, 'line', 'head')]
    # lei and a hibiscus behind the ear
    p += lei(32, 31, 9, 3, 6, 'head')
    p += flower(23, 17, 2.6, 'spot', 'yel', 'head')
    return p


def hulala_back(f):
    p = []
    flap = 2 if f else 0
    for s in (-1, 1):
        p += [P([(32 + s * 5, 30), (32 + s * 20, 6 + flap), (32 + s * 32, 4 + flap), (32 + s * 32, 20), (32 + s * 22, 34)], 'wing', 'wings')]
        p += [P([(32 + s * 6, 36), (32 + s * 24, 38), (32 + s * 26, 50), (32 + s * 14, 52)], 'wing', 'wings')]
        p += flower(32 + s * 22, 17, 4, 'spot', 'yel', 'wings')
    for i in range(10):
        x = 21 + i * 2.6
        p += [L([(x, 46), (x - 1 + i * 0.2, 62)], 2, 'skirt', 'skirt')]
    p += [E(32, 40, 10, 10, 'body', 'torso'), E(32, 25, 12, 10, 'body', 'head')]
    p += [P(leaf(27, 18, 15, 3, 3.5), 'body', 'head'), P(leaf(37, 18, 49, 3, 3.5), 'body', 'head')]
    p += flower(40, 20, 3, 'spot', 'yel', 'head')
    return p


hulala.views = {'front': hulala_front, 'back': hulala_back, 'side': hulala_front}
hulala.shift = {1: {'head': (0, 1), 'arms': (0, -2), 'torso': (0, 1)}}


# =============================================================================================
# SURFLI: water/flying, a little tern riding a leaf surfboard
# =============================================================================================
surfli = Mon()
surfli.name = 'Surfli'
surfli.palette = [BG, (24, 32, 48),
                  (248, 248, 255), (200, 208, 224), (255, 255, 255), (136, 144, 168),     # 2-5 white
                  (152, 168, 192), (104, 120, 152),                                        # 6-7 grey wings
                  (40, 40, 56),                                                            # 8 black cap
                  (248, 152, 40), (200, 96, 24),                                           # 9-10 beak/feet
                  (120, 200, 88), (64, 144, 56), (176, 232, 128),                           # 11-13 board... (13 reused)
                  (32, 32, 48), (96, 176, 232)]                                            # 14 iris, 15 water
surfli.palette[13] = (255, 255, 255)
surfli.shiny = [BG, (40, 24, 32),
                (255, 240, 224), (232, 200, 176), (255, 255, 255), (168, 128, 112),
                (224, 144, 120), (176, 96, 80),
                (96, 48, 40),
                (248, 216, 64), (208, 160, 32),
                (232, 128, 176), (184, 72, 128), (255, 255, 255),
                (32, 32, 48), (96, 176, 232)]
surfli.regions = std_regions({'body': Region(2, 3, 4, 5), 'wing': Region(6, 7, 2, 7), 'cap': Region(8, flat=True),
                              'beak': Region(9, 10, None, 10), 'board': Region(11, 12, None, 12),
                              'rib': Region(12, flat=True), 'water': Region(15, flat=True),
                              'line': Region(5, flat=True)})


def surfli_front(f):
    p = []
    # leaf surfboard and a splash
    p += [P(leaf(6, 56, 58, 54, 5), 'board', 'board'), L([(8, 56), (56, 54)], 1, 'rib', 'board')]
    p += [E(8, 60, 4, 2, 'water', 'board'), E(55, 59, 5, 2, 'water', 'board')]
    p += [L([(28, 52), (27, 55)], 2, 'beak', 'legs'), L([(35, 52), (36, 55)], 2, 'beak', 'legs')]
    # tail streamers
    p += [P([(38, 44), (54, 38), (58, 32), (50, 42), (42, 48)], 'wing', 'tail')]
    # body
    p += [E(31, 41, 12, 11, 'body', 'torso')]
    p += [P([(20, 36), (12, 46), (18, 48), (26, 42)], 'wing', 'wings'), P([(42, 36), (52, 44), (46, 48), (38, 42)], 'wing', 'wings')]
    p += [E(31, 24, 11, 10, 'body', 'head')]
    p += [P(half_ell(31, 22, 11, 8) + [(42, 22), (20, 22)], 'cap', 'head')]
    p += [P([(36, 26), (50, 28), (36, 31)], 'beak', 'head')]
    p += eye(27, 25, 3, 3.5, 1)
    return p


def surfli_back(f):
    p = []
    p += [P(leaf(2, 60, 62, 58, 5), 'board', 'board'), L([(4, 60), (60, 58)], 1, 'rib', 'board')]
    p += [P([(26, 48), (12, 56), (20, 46)], 'wing', 'tail'), P([(38, 48), (52, 56), (44, 46)], 'wing', 'tail')]
    p += [E(32, 42, 14, 12, 'body', 'torso')]
    p += [P([(20, 34), (6, 26), (10, 40), (22, 46)], 'wing', 'wings'), P([(44, 34), (58, 26), (54, 40), (42, 46)], 'wing', 'wings')]
    p += [E(32, 24, 12, 11, 'body', 'head'), P(half_ell(32, 25, 12, 11) + [(44, 25), (20, 25)], 'cap', 'head')]
    return p


surfli.views = {'front': surfli_front, 'back': surfli_back, 'side': surfli_front}
surfli.shift = {1: {'head': (0, 1), 'wings': (0, -2), 'torso': (0, 1)}}
surfli.battle_scale = 0.8


# =============================================================================================
# BRANDOR: water/flying, an albatross whose wing tips break like waves
# =============================================================================================
brandor = Mon()
brandor.name = 'Brandor'
brandor.palette = [BG, (16, 32, 56),
                   (248, 248, 255), (200, 212, 232), (255, 255, 255), (128, 144, 176),    # 2-5 white
                   (48, 104, 184), (32, 64, 136), (96, 160, 224),                          # 6-8 sea blue
                   (176, 232, 248),                                                       # 9 foam
                   (248, 200, 72), (200, 136, 40),                                        # 10-11 beak
                   (24, 48, 104), (255, 255, 255), (32, 32, 48), (232, 112, 72)]           # 12 dark blue, 13, 14, 15 feet
brandor.shiny = [BG, (40, 24, 24),
                 (255, 248, 240), (232, 216, 200), (255, 255, 255), (168, 144, 128),
                 (216, 104, 56), (160, 64, 32), (248, 160, 104),
                 (255, 224, 176),
                 (120, 200, 248), (64, 144, 208),
                 (104, 48, 24), (255, 255, 255), (32, 32, 48), (232, 112, 72)]
brandor.regions = std_regions({'body': Region(2, 3, 4, 5), 'wing': Region(6, 7, 8, 12), 'foam': Region(9, 3, None, 3),
                               'beak': Region(10, 11, None, 11), 'feet': Region(15, flat=True),
                               'line': Region(12, flat=True)})


def wave_wing(side, f, back=False):
    s, c = side, 32
    lift = -3 if f else 0
    y0 = 30 if not back else 32
    pts = [(c + s * 8, y0), (c + s * 20, 18 + lift), (c + s * 31, 10 + lift), (c + s * 32, 18 + lift),
           (c + s * 26, 26 + lift), (c + s * 18, 34), (c + s * 9, 40)]
    p = [P(pts, 'wing', 'wings')]
    # foamy crest curling at the tip
    p += [E(c + s * 28, 12 + lift, 4, 3, 'foam', 'wings'), E(c + s * 23, 18 + lift, 3.5, 2.5, 'foam', 'wings'),
          E(c + s * 18, 24 + lift * 0.5, 3, 2, 'foam', 'wings')]
    return p


def brandor_front(f):
    p = []
    p += wave_wing(-1, f) + wave_wing(1, f)
    p += [P([(26, 52), (32, 62), (38, 52)], 'wing', 'tail')]
    p += [E(27, 58, 3, 2, 'feet'), E(37, 58, 3, 2, 'feet')]
    p += [E(32, 42, 12, 13, 'body', 'torso')]
    p += [E(32, 24, 10, 9, 'body', 'head')]
    # wave crest on the head
    p += [P([(28, 16), (30, 6), (38, 4), (42, 8), (36, 8), (36, 14)], 'wing', 'head'), E(40, 7, 2.5, 2, 'foam', 'head')]
    p += [P([(26, 26), (12, 30), (14, 32), (26, 30)], 'beak', 'head'), X(13, 31, 'dark', 'head')]
    p += eye(28, 22, 2.5, 3, -1) + eye(37, 22, 2.5, 3, -1)
    p += [L([(25, 19), (30, 20)], 1, 'line', 'head'), L([(35, 20), (40, 19)], 1, 'line', 'head')]
    return p


def brandor_back(f):
    p = []
    p += wave_wing(-1, f, True) + wave_wing(1, f, True)
    p += [P([(26, 56), (32, 64), (38, 56)], 'wing', 'tail')]
    p += [E(32, 46, 14, 14, 'body', 'torso'), P([(22, 40), (32, 34), (42, 40), (32, 50)], 'wing', 'torso')]
    p += [E(32, 26, 11, 10, 'body', 'head')]
    p += [P([(28, 18), (30, 8), (38, 6), (42, 10), (36, 10), (36, 16)], 'wing', 'head'), E(40, 9, 2.5, 2, 'foam', 'head')]
    return p


brandor.views = {'front': brandor_front, 'back': brandor_back, 'side': brandor_front}
brandor.shift = {1: {'head': (0, 1), 'torso': (0, 1)}}


# =============================================================================================
# FLUNKI: water/electric, a flying fish with yellow wing fins and a glowing lure
# =============================================================================================
flunki = Mon()
flunki.name = 'Flunki'
flunki.palette = [BG, (16, 32, 56),
                  (72, 144, 224), (40, 96, 176), (128, 192, 248), (24, 64, 128),       # 2-5 body
                  (232, 240, 248), (184, 200, 216),                                     # 6-7 belly
                  (248, 224, 72), (216, 168, 32), (255, 248, 168),                      # 8-10 fins
                  (255, 255, 216),                                                      # 11 glow
                  (40, 56, 104),                                                        # 12 stripe
                  (255, 255, 255), (32, 32, 48), (248, 120, 120)]                       # 13 14 15
flunki.shiny = [BG, (40, 16, 40),
                (232, 104, 168), (184, 56, 120), (248, 168, 208), (128, 32, 80),
                (248, 232, 240), (216, 184, 200),
                (120, 232, 248), (56, 176, 216), (208, 255, 255),
                (255, 255, 255),
                (96, 24, 64),
                (255, 255, 255), (32, 32, 48), (248, 120, 120)]
flunki.regions = std_regions({'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'fin': Region(8, 9, 10, 9),
                              'glow': Region(11, 8, None, 8), 'stripe': Region(12, flat=True), 'bolt': Region(8, 9, None, 9),
                              'line': Region(5, flat=True), 'cheek': Region(15, flat=True)})


def flunki_front(f):
    p = []
    wing = -3 if f else 0
    # tail fork
    p += [P([(44, 40), (58, 30), (54, 40), (60, 50), (44, 46)], 'fin', 'tail')]
    # big wing fins
    p += [P([(28, 36), (34, 14 + wing), (50, 10 + wing), (42, 24 + wing * 0.5), (38, 36)], 'fin', 'wings')]
    p += [L([(30, 34), (38, 17 + wing)], 1, 'line', 'wings'), L([(34, 34), (45, 15 + wing)], 1, 'line', 'wings')]
    # body
    p += [E(30, 42, 17, 10, 'body', 'torso'), E(28, 46, 13, 5, 'belly', 'torso')]
    p += bolt(31, 33, 3.5, 'stripe', 'torso') + bolt(39, 34, 3, 'stripe', 'torso')
    p += [P([(26, 50), (20, 58), (32, 52)], 'fin', 'torso')]
    # lure
    p += [L([(16, 34), (14, 24), (20, 18)], 1, 'line', 'head'), E(21, 17, 3, 3, 'glow', 'head')]
    p += eye(19, 39, 4, 4.5, -1)
    p += [L([(13, 45), (17, 46)], 1, 'line', 'head'), E(22, 46, 1.5, 1, 'cheek', 'head')]
    return p


def flunki_back(f):
    p = []
    wing = -3 if f else 0
    p += [P([(32, 50), (22, 62), (32, 58), (42, 62)], 'fin', 'tail')]
    p += [P([(26, 36), (8, 18 + wing), (4, 30), (22, 44)], 'fin', 'wings'), P([(38, 36), (56, 18 + wing), (60, 30), (42, 44)], 'fin', 'wings')]
    p += [E(32, 40, 13, 16, 'body', 'torso')]
    p += bolt(30, 30, 4, 'stripe', 'torso')
    p += [L([(32, 26), (32, 14), (36, 8)], 1, 'line', 'head'), E(37, 7, 3.5, 3.5, 'glow', 'head')]
    return p


flunki.views = {'front': flunki_front, 'back': flunki_back, 'side': flunki_front}
flunki.shift = {1: {'torso': (0, -1), 'head': (0, -1), 'tail': (1, 0)}}
flunki.battle_scale = 0.8


# =============================================================================================
# ROCHVOLT: water/electric, a manta ray with lightning patterns
# =============================================================================================
rochvolt = Mon()
rochvolt.name = 'Rochvolt'
rochvolt.palette = [BG, (8, 16, 40),
                    (40, 72, 136), (24, 48, 96), (80, 120, 184), (16, 32, 72),          # 2-5 top
                    (232, 240, 248), (184, 196, 216),                                   # 6-7 belly
                    (248, 224, 64), (216, 160, 24), (255, 248, 160),                    # 8-10 bolts
                    (120, 232, 248),                                                    # 11 spark
                    (16, 24, 56), (255, 255, 255), (232, 184, 32), (96, 200, 240)]      # 12, 13, 14 iris, 15
rochvolt.shiny = [BG, (24, 16, 16),
                  (64, 64, 64), (40, 40, 40), (104, 104, 104), (24, 24, 24),
                  (240, 232, 224), (200, 192, 184),
                  (248, 104, 64), (200, 56, 32), (255, 176, 136),
                  (255, 208, 120),
                  (16, 16, 16), (255, 255, 255), (248, 104, 64), (255, 176, 120)]
rochvolt.regions = std_regions({'body': Region(2, 3, 4, 12), 'belly': Region(6, 7, None, 7), 'bolt': Region(8, 9, 10, 9),
                                'spark': Region(11, flat=True), 'line': Region(12, flat=True)})


def rochvolt_front(f):
    p = []
    up = -4 if f else 0
    # tail with a bolt tip
    p += [L([(32, 46), (34, 56), (40, 62)], 2, 'line', 'tail')] + bolt(40, 56, 3, 'bolt', 'tail')
    # wide wings
    p += [P([(32, 22), (12, 26 + up), (0, 34 + up), (14, 40), (32, 48), (50, 40), (64, 34 + up), (52, 26 + up)], 'body', 'wings')]
    p += bolt(14, 29 + up, 3) + bolt(47, 29 + up, 3)
    p += [L([(4, 34 + up), (12, 34 + up)], 1, 'spark', 'wings'), L([(52, 34 + up), (60, 34 + up)], 1, 'spark', 'wings')]
    # head with two glowing horn fins
    p += [E(32, 30, 11, 9, 'body', 'head'), E(32, 36, 8, 4, 'belly', 'head')]
    p += [P(leaf(25, 25, 20, 12, 2.5), 'bolt', 'head'), P(leaf(39, 25, 44, 12, 2.5), 'bolt', 'head')]
    p += eye(26, 29, 3, 3.5, 1) + eye(38, 29, 3, 3.5, -1)
    p += [L([(28, 37), (36, 37)], 1, 'line', 'head')]
    return p


def rochvolt_back(f):
    p = []
    up = -4 if f else 0
    p += [L([(32, 50), (32, 62)], 2, 'line', 'tail')]
    p += [P([(32, 18), (10, 26 + up), (0, 36 + up), (16, 44), (32, 52), (48, 44), (64, 36 + up), (54, 26 + up)], 'body', 'wings')]
    p += bolt(20, 28 + up, 4) + bolt(41, 28 + up, 4) + bolt(30, 34, 3)
    p += [P(leaf(26, 22, 20, 8, 3), 'bolt', 'head'), P(leaf(38, 22, 44, 8, 3), 'bolt', 'head')]
    return p


rochvolt.views = {'front': rochvolt_front, 'back': rochvolt_back, 'side': rochvolt_front}
rochvolt.shift = {1: {'head': (0, -1), 'tail': (1, 0)}}


# =============================================================================================
# SANDOLI: ground, a hermit crab living in a sand dollar
# =============================================================================================
sandoli = Mon()
sandoli.name = 'Sandoli'
sandoli.palette = [BG, (48, 32, 24),
                   (240, 216, 168), (208, 176, 120), (255, 240, 200), (160, 128, 80),   # 2-5 sand dollar
                   (232, 120, 72), (184, 72, 48), (248, 168, 120),                      # 6-8 crab
                   (176, 136, 88),                                                      # 9 star pattern
                   (248, 232, 200),                                                     # 10 claw tip
                   (120, 88, 56), (96, 64, 40),
                   (255, 255, 255), (40, 32, 32), (248, 152, 152)]
sandoli.shiny = [BG, (24, 32, 48),
                 (208, 224, 240), (160, 184, 208), (240, 248, 255), (112, 136, 168),
                 (96, 168, 120), (56, 120, 80), (152, 216, 168),
                 (128, 152, 184),
                 (240, 248, 232),
                 (120, 88, 56), (96, 64, 40),
                 (255, 255, 255), (40, 32, 32), (248, 152, 152)]
sandoli.regions = std_regions({'shell': Region(2, 3, 4, 5), 'crab': Region(6, 7, 8, 7), 'star': Region(9, flat=True),
                               'tip': Region(10, flat=True), 'line': Region(5, flat=True), 'cheek': Region(15, flat=True)})


def sand_dollar(cx, cy, rx, ry, g='shell'):
    p = [E(cx, cy, rx, ry, 'shell', g)]
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        p.append(P(leaf(cx, cy, cx + math.cos(a) * rx * 0.7, cy + math.sin(a) * ry * 0.7, 1.4), 'star', g))
    return p


def sandoli_front(f):
    p = []
    claw = 1 if f else 0
    # legs
    for x in (16, 21, 43, 48):
        p += [L([(32 + (x - 32) * 0.5, 52), (x, 60)], 2, 'crab', 'legs')]
    # shell standing up behind the crab
    p += sand_dollar(36, 32, 22, 21)
    # crab body peeking out below
    p += [E(30, 50, 12, 7, 'crab', 'torso')]
    # claws
    p += [E(15, 46 - claw, 6, 5, 'crab', 'arms'), E(46, 47 + claw, 5, 4, 'crab', 'arms')]
    p += [P([(10, 43 - claw), (14, 40 - claw), (16, 44 - claw)], 'tip', 'arms')]
    # eye stalks
    p += [L([(25, 46), (23, 38)], 2, 'crab', 'head'), L([(33, 46), (35, 38)], 2, 'crab', 'head')]
    p += [E(23, 37, 3.5, 3.5, 'eyew', 'head'), E(23, 37, 2, 2.5, 'pupil', 'head'), X(22, 36, 'shine', 'head')]
    p += [E(35, 37, 3.5, 3.5, 'eyew', 'head'), E(35, 37, 2, 2.5, 'pupil', 'head'), X(34, 36, 'shine', 'head')]
    p += [L([(27, 53), (33, 53)], 1, 'line', 'torso'), E(22, 52, 2, 1.5, 'cheek', 'torso'), E(38, 52, 2, 1.5, 'cheek', 'torso')]
    return p


def sandoli_back(f):
    p = []
    for x in (12, 18, 46, 52):
        p += [L([(32 + (x - 32) * 0.5, 54), (x, 62)], 2, 'crab', 'legs')]
    p += [E(12, 52, 6, 5, 'crab', 'arms'), E(52, 52, 6, 5, 'crab', 'arms')]
    p += sand_dollar(32, 36, 26, 24)
    return p


sandoli.views = {'front': sandoli_front, 'back': sandoli_back, 'side': sandoli_front}
sandoli.shift = {1: {'head': (0, 1), 'shell': (0, 1)}}
sandoli.battle_scale = 0.8


# =============================================================================================
# DUENKRAB: ground/rock, a big hermit crab carrying a carved ruin stone with moss
# =============================================================================================
duenkrab = Mon()
duenkrab.name = 'Duenkrab'
duenkrab.palette = [BG, (40, 24, 24),
                    (176, 168, 152), (128, 120, 112), (216, 208, 192), (88, 80, 72),     # 2-5 stone
                    (216, 104, 64), (160, 64, 40), (240, 152, 104),                      # 6-8 crab
                    (104, 160, 72), (64, 112, 48),                                       # 9-10 moss
                    (248, 224, 176),                                                     # 11 claw tip
                    (64, 56, 56),                                                        # 12 carving
                    (255, 255, 255), (40, 24, 24), (232, 192, 96)]                       # 13 14 15 sand
duenkrab.shiny = [BG, (24, 24, 40),
                  (200, 176, 136), (152, 128, 96), (232, 216, 176), (104, 88, 64),
                  (120, 104, 200), (80, 64, 152), (176, 160, 240),
                  (232, 160, 192), (184, 104, 144),
                  (248, 240, 224),
                  (80, 64, 48),
                  (255, 255, 255), (40, 24, 24), (232, 192, 96)]
duenkrab.regions = std_regions({'stone': Region(2, 3, 4, 5), 'crab': Region(6, 7, 8, 7), 'moss': Region(9, 10, None, 10),
                                'tip': Region(11, flat=True), 'carve': Region(12, flat=True), 'line': Region(5, flat=True)})


def duenkrab_front(f):
    p = []
    claw = 1 if f else 0
    for x in (8, 14, 50, 56):
        p += [L([(32 + (x - 32) * 0.4, 50), (x, 61)], 3, 'crab', 'legs')]
    # carved ruin block
    p += [P([(18, 44), (16, 14), (22, 6), (48, 4), (54, 12), (54, 44)], 'stone', 'shell')]
    p += [L([(24, 14), (30, 12)], 1, 'carve', 'shell'), L([(38, 12), (46, 14)], 1, 'carve', 'shell'),
          E(27, 20, 3, 2, 'carve', 'shell'), E(43, 20, 3, 2, 'carve', 'shell'),
          P([(28, 28), (44, 28), (40, 34), (32, 34)], 'carve', 'shell'), L([(20, 38), (52, 38)], 1, 'carve', 'shell')]
    p += [E(30, 6, 8, 3, 'moss', 'shell'), E(44, 5, 6, 2.5, 'moss', 'shell'), P(leaf(22, 6, 14, 0, 2), 'moss', 'shell')]
    # crab
    p += [E(34, 48, 15, 8, 'crab', 'torso')]
    p += [E(10, 42 - claw, 9, 7, 'crab', 'arms'), E(58, 44 + claw, 7, 6, 'crab', 'arms')]
    p += [P([(2, 38 - claw), (8, 34 - claw), (10, 40 - claw)], 'tip', 'arms'), P([(60, 40 + claw), (64, 38 + claw), (62, 44 + claw)], 'tip', 'arms')]
    p += [L([(28, 45), (26, 38)], 2, 'crab', 'head'), L([(38, 45), (40, 38)], 2, 'crab', 'head')]
    p += [E(26, 37, 3.5, 3.5, 'eyew', 'head'), E(26, 37, 2, 2.5, 'pupil', 'head'), X(25, 36, 'shine', 'head')]
    p += [E(40, 37, 3.5, 3.5, 'eyew', 'head'), E(40, 37, 2, 2.5, 'pupil', 'head'), X(39, 36, 'shine', 'head')]
    p += [L([(28, 52), (40, 52)], 1, 'line', 'torso')]
    return p


def duenkrab_back(f):
    p = []
    for x in (4, 10, 54, 60):
        p += [L([(32 + (x - 32) * 0.4, 54), (x, 63)], 3, 'crab', 'legs')]
    p += [E(8, 50, 8, 7, 'crab', 'arms'), E(56, 50, 8, 7, 'crab', 'arms')]
    p += [P([(12, 56), (10, 16), (18, 6), (46, 4), (54, 14), (54, 56)], 'stone', 'shell')]
    p += [L([(14, 30), (52, 30)], 1, 'carve', 'shell'), L([(14, 44), (52, 44)], 1, 'carve', 'shell'),
          L([(32, 8), (32, 54)], 1, 'carve', 'shell')]
    p += [E(26, 6, 10, 4, 'moss', 'shell'), E(44, 6, 8, 3, 'moss', 'shell'), E(12, 20, 3, 5, 'moss', 'shell')]
    return p


duenkrab.views = {'front': duenkrab_front, 'back': duenkrab_back, 'side': duenkrab_front}
duenkrab.shift = {1: {'head': (0, 1), 'shell': (0, 1), 'torso': (0, 1)}}


# =============================================================================================
# TIKIWI: ghost/grass, a little floating tiki mask with a leaf skirt
# =============================================================================================
tikiwi = Mon()
tikiwi.name = 'Tikiwi'
tikiwi.palette = [BG, (32, 16, 24),
                  (184, 120, 72), (136, 80, 48), (224, 168, 112), (96, 56, 32),        # 2-5 wood
                  (120, 184, 72), (72, 128, 48), (168, 224, 112),                      # 6-8 leaves
                  (200, 120, 248), (240, 200, 255),                                    # 9-10 ghost glow
                  (152, 96, 216),                                                      # 11 wisp
                  (232, 64, 64),                                                       # 12 paint
                  (255, 255, 255), (64, 24, 96), (248, 216, 96)]                       # 13 14 15
tikiwi.shiny = [BG, (24, 24, 32),
                (200, 200, 208), (152, 152, 168), (232, 232, 240), (104, 104, 120),
                (232, 136, 72), (184, 88, 40), (248, 184, 120),
                (120, 248, 184), (208, 255, 232),
                (72, 200, 144),
                (64, 104, 232),
                (255, 255, 255), (24, 64, 48), (248, 216, 96)]
tikiwi.regions = std_regions({'wood': Region(2, 3, 4, 5), 'leaf': Region(6, 7, 8, 7), 'glow': Region(9, flat=True),
                              'glowc': Region(10, flat=True), 'wisp': Region(11, 9, None, 9), 'paint': Region(12, flat=True),
                              'line': Region(5, flat=True), 'teeth': Region(13, flat=True), 'gold': Region(15, flat=True)})


def tiki_face(cx, cy, w, h, g='head', big=True):
    p = [P([(cx - w, cy - h), (cx + w, cy - h), (cx + w + 2, cy - h * 0.2), (cx + w, cy + h), (cx - w, cy + h),
            (cx - w - 2, cy - h * 0.2)], 'wood', g)]
    # brow, glowing eyes, wide mouth with teeth
    p += [L([(cx - w + 2, cy - h * 0.5), (cx + w - 2, cy - h * 0.5)], 1, 'line', g)]
    ex = w * 0.5
    p += [E(cx - ex, cy - h * 0.2, w * 0.28, h * 0.2, 'glow', g), E(cx + ex, cy - h * 0.2, w * 0.28, h * 0.2, 'glow', g)]
    p += [E(cx - ex, cy - h * 0.2, w * 0.12, h * 0.1, 'glowc', g), E(cx + ex, cy - h * 0.2, w * 0.12, h * 0.1, 'glowc', g)]
    p += [P([(cx - w * 0.7, cy + h * 0.25), (cx + w * 0.7, cy + h * 0.25), (cx + w * 0.5, cy + h * 0.7),
             (cx - w * 0.5, cy + h * 0.7)], 'dark', g)]
    for i in range(4):
        x = cx - w * 0.45 + i * w * 0.3
        p += [L([(x, cy + h * 0.3), (x, cy + h * 0.45)], 1, 'teeth', g)]
    p += [L([(cx - w - 1, cy + h * 0.05), (cx - w + 3, cy + h * 0.05)], 1, 'paint', g),
          L([(cx + w - 3, cy + h * 0.05), (cx + w + 1, cy + h * 0.05)], 1, 'paint', g)]
    return p


def tikiwi_front(f):
    p = []
    bob = 1 if f else 0
    # ghostly wisp tail
    p += [P([(26, 46), (38, 46), (40, 54), (34, 62), (36, 54), (30, 56)], 'wisp', 'tail')]
    # leaf skirt
    for i, (dx, dy) in enumerate(((-12, 8), (-6, 12), (0, 13), (6, 12), (12, 8))):
        p += [P(leaf(32 + dx * 0.4, 40, 32 + dx, 46 + dy, 3), 'leaf', 'skirt')]
    # leaf crown
    for dx, dy in ((-10, -10), (-4, -14), (4, -14), (10, -10)):
        p += [P(leaf(32 + dx * 0.4, 18, 32 + dx, 18 + dy, 2.5), 'leaf', 'head')]
    p += tiki_face(32, 28 + bob * 0, 12, 12)
    return p


def tikiwi_back(f):
    p = []
    p += [P([(24, 50), (40, 50), (42, 58), (34, 64), (36, 58), (28, 60)], 'wisp', 'tail')]
    for dx, dy in ((-14, 8), (-7, 12), (0, 13), (7, 12), (14, 8)):
        p += [P(leaf(32 + dx * 0.4, 44, 32 + dx, 50 + dy, 3.5), 'leaf', 'skirt')]
    for dx, dy in ((-12, -10), (-5, -15), (5, -15), (12, -10)):
        p += [P(leaf(32 + dx * 0.4, 20, 32 + dx, 20 + dy, 3), 'leaf', 'head')]
    p += [P([(18, 18), (46, 18), (48, 30), (46, 46), (18, 46), (16, 30)], 'wood', 'head')]
    p += [L([(20, 24), (44, 24)], 1, 'line', 'head'), L([(20, 40), (44, 40)], 1, 'line', 'head'),
          L([(24, 30), (40, 30)], 1, 'paint', 'head')]
    return p


tikiwi.views = {'front': tikiwi_front, 'back': tikiwi_back, 'side': tikiwi_front}
tikiwi.shift = {1: {'head': (0, -2), 'skirt': (0, -2), 'tail': (1, -1)}}
tikiwi.battle_scale = 0.8


# =============================================================================================
# TOTEMOA: ghost/rock, a tiki totem of two stacked stone faces with leaf arms
# =============================================================================================
totemoa = Mon()
totemoa.name = 'Totemoa'
totemoa.palette = [BG, (24, 16, 32),
                   (152, 144, 136), (104, 96, 96), (192, 184, 176), (72, 64, 72),       # 2-5 stone
                   (104, 168, 72), (64, 120, 48), (152, 208, 104),                      # 6-8 leaves
                   (200, 120, 248), (240, 200, 255),                                    # 9-10 glow
                   (152, 96, 216),                                                      # 11 wisp
                   (232, 72, 64),                                                       # 12 paint
                   (255, 255, 255), (64, 24, 96), (248, 208, 88)]                       # 13 14 15 gold
totemoa.shiny = [BG, (24, 24, 24),
                 (120, 88, 64), (88, 64, 48), (160, 120, 88), (64, 48, 32),
                 (232, 176, 64), (184, 128, 40), (248, 216, 120),
                 (120, 248, 184), (208, 255, 232),
                 (72, 200, 144),
                 (64, 104, 232),
                 (255, 255, 255), (24, 64, 48), (248, 208, 88)]
totemoa.regions = dict(tikiwi.regions)


def totemoa_front(f):
    p = []
    sway = 1 if f else 0
    p += [P([(22, 54), (42, 54), (46, 60), (38, 64), (34, 58), (26, 63), (18, 60)], 'wisp', 'tail')]
    # leaf arms
    p += [P(leaf(20, 40, 4, 30 - sway * 2, 4), 'leaf', 'arms'), P(leaf(20, 44, 6, 48 + sway, 3.5), 'leaf', 'arms')]
    p += [P(leaf(44, 40, 60, 30 - sway * 2, 4), 'leaf', 'arms'), P(leaf(44, 44, 58, 48 + sway, 3.5), 'leaf', 'arms')]
    # lower face, upper face
    p += tiki_face(32, 44, 13, 10, 'torso')
    p += tiki_face(32, 22, 11, 10, 'head')
    # feather crown and gold band
    for dx, dy in ((-10, -9), (-5, -13), (0, -14), (5, -13), (10, -9)):
        p += [P(leaf(32 + dx * 0.3, 12, 32 + dx, 12 + dy, 2.5), 'leaf', 'head')]
    p += [L([(21, 33), (43, 33)], 2, 'gold', 'torso')]
    # floating stones
    p += [E(8, 16, 3, 2.5, 'wood', 'stones'), E(57, 14, 2.5, 2, 'wood', 'stones')]
    return p


def totemoa_back(f):
    p = []
    p += [P([(20, 58), (44, 58), (48, 63), (16, 63)], 'wisp', 'tail')]
    p += [P(leaf(18, 40, 0, 30, 5), 'leaf', 'arms'), P(leaf(46, 40, 64, 30, 5), 'leaf', 'arms')]
    p += [P([(18, 32), (46, 32), (48, 58), (16, 58)], 'wood', 'torso')]
    p += [P([(20, 10), (44, 10), (46, 32), (18, 32)], 'wood', 'head')]
    for y in (18, 26, 40, 50):
        p += [L([(20, y), (44, y)], 1, 'line', 'torso' if y > 32 else 'head')]
    p += [L([(18, 33), (46, 33)], 2, 'gold', 'torso')]
    for dx, dy in ((-12, -8), (-6, -12), (0, -13), (6, -12), (12, -8)):
        p += [P(leaf(32 + dx * 0.3, 10, 32 + dx, 10 + dy, 3), 'leaf', 'head')]
    return p


totemoa.views = {'front': totemoa_front, 'back': totemoa_back, 'side': totemoa_front}
totemoa.shift = {1: {'head': (0, -1), 'torso': (0, -1), 'stones': (0, -2)}}


# =============================================================================================
# GEWITTI: electric/flying, a storm petrel with a cloud tuft and a lightning tail
# =============================================================================================
gewitti = Mon()
gewitti.name = 'Gewitti'
gewitti.palette = [BG, (24, 24, 40),
                   (96, 104, 136), (64, 72, 104), (144, 152, 184), (40, 48, 72),       # 2-5 storm grey
                   (232, 236, 248), (184, 192, 216),                                    # 6-7 belly / cloud
                   (248, 224, 64), (216, 160, 24), (255, 248, 168),                     # 8-10 bolt
                   (208, 216, 240),                                                     # 11 cloud
                   (232, 152, 40),                                                      # 12 beak
                   (255, 255, 255), (40, 40, 72), (248, 152, 152)]                      # 13 14 15
gewitti.shiny = [BG, (24, 24, 40),
                 (88, 168, 200), (48, 120, 160), (144, 208, 232), (32, 80, 120),
                 (240, 248, 255), (192, 208, 224),
                 (248, 128, 200), (208, 72, 152), (255, 192, 232),
                 (232, 240, 255),
                 (232, 152, 40),
                 (255, 255, 255), (40, 40, 72), (248, 152, 152)]
gewitti.regions = std_regions({'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'bolt': Region(8, 9, 10, 9),
                               'cloud': Region(11, 7, 6, 7), 'beak': Region(12, flat=True), 'line': Region(5, flat=True),
                               'cheek': Region(15, flat=True)})


def gewitti_front(f):
    p = []
    w = -3 if f else 0
    p += bolt(40, 40, 6, 'bolt', 'tail')
    p += [L([(28, 54), (27, 59)], 2, 'beak', 'legs'), L([(35, 54), (36, 59)], 2, 'beak', 'legs')]
    p += [P([(22, 40), (6, 30 + w), (10, 40 + w), (20, 48)], 'body', 'wings'), P([(42, 40), (58, 30 + w), (54, 40 + w), (44, 48)], 'body', 'wings')]
    p += [E(32, 44, 12, 11, 'body', 'torso'), E(32, 47, 8, 7, 'belly', 'torso')]
    p += [E(32, 27, 11, 10, 'body', 'head')]
    # cloud tuft
    p += [E(26, 17, 5, 4, 'cloud', 'head'), E(33, 15, 6, 5, 'cloud', 'head'), E(39, 18, 4.5, 3.5, 'cloud', 'head')]
    p += [P([(29, 31), (35, 31), (32, 36)], 'beak', 'head')]
    p += eye(27, 27, 3.5, 4, 1) + eye(37, 27, 3.5, 4, -1)
    p += [E(22, 32, 2, 1.5, 'cheek', 'head'), E(42, 32, 2, 1.5, 'cheek', 'head')]
    return p


def gewitti_back(f):
    p = []
    w = -3 if f else 0
    p += bolt(30, 48, 7, 'bolt', 'tail')
    p += [P([(22, 40), (2, 28 + w), (6, 42 + w), (20, 50)], 'body', 'wings'), P([(42, 40), (62, 28 + w), (58, 42 + w), (44, 50)], 'body', 'wings')]
    p += [E(32, 44, 14, 12, 'body', 'torso'), E(32, 27, 12, 11, 'body', 'head')]
    p += [E(25, 17, 6, 4.5, 'cloud', 'head'), E(33, 14, 7, 5.5, 'cloud', 'head'), E(40, 18, 5, 4, 'cloud', 'head')]
    return p


gewitti.views = {'front': gewitti_front, 'back': gewitti_back, 'side': gewitti_front}
gewitti.shift = {1: {'head': (0, 1), 'torso': (0, 1)}}
gewitti.battle_scale = 0.8


# =============================================================================================
# DONNERFALK: electric/flying, a frigatebird with a glowing thunder pouch
# =============================================================================================
donnerfalk = Mon()
donnerfalk.name = 'Donnerfalk'
donnerfalk.palette = [BG, (16, 16, 32),
                      (64, 64, 96), (40, 40, 64), (104, 104, 144), (24, 24, 48),       # 2-5 black-blue
                      (232, 236, 248), (184, 192, 216),                                 # 6-7 white
                      (248, 224, 64), (216, 160, 24), (255, 248, 168),                  # 8-10 pouch / bolt
                      (160, 224, 255),                                                  # 11 spark
                      (200, 200, 216),                                                  # 12 beak
                      (255, 255, 255), (248, 64, 64), (248, 152, 152)]                  # 13 14 red iris 15
donnerfalk.shiny = [BG, (24, 16, 16),
                    (168, 64, 64), (120, 40, 40), (216, 104, 96), (80, 24, 24),
                    (248, 236, 224), (216, 192, 176),
                    (120, 232, 248), (64, 176, 216), (208, 255, 255),
                    (255, 248, 168),
                    (200, 200, 216),
                    (255, 255, 255), (64, 200, 248), (248, 152, 152)]
donnerfalk.regions = std_regions({'body': Region(2, 3, 4, 5), 'white': Region(6, 7, None, 7), 'pouch': Region(8, 9, 10, 9),
                                  'bolt': Region(8, 9, 10, 9), 'spark': Region(11, flat=True), 'beak': Region(12, 5, None, 5),
                                  'line': Region(5, flat=True)})


def donnerfalk_front(f):
    p = []
    w = -4 if f else 0
    # angular wings spread wide
    for s in (-1, 1):
        p += [P([(32 + s * 6, 30), (32 + s * 20, 14 + w), (32 + s * 32, 6 + w), (32 + s * 26, 20 + w), (32 + s * 30, 26 + w),
                 (32 + s * 20, 30), (32 + s * 12, 42)], 'body', 'wings')]
        p += bolt(32 + s * 22 - 2, 16 + w, 3, 'bolt', 'wings')
    # forked tail
    p += [P([(28, 50), (22, 62), (32, 54), (42, 62), (36, 50)], 'body', 'tail')]
    p += [E(32, 40, 10, 12, 'body', 'torso')]
    # glowing pouch
    p += [E(32, 42, 7, 8, 'pouch', 'torso')] + bolt(31, 37, 2.5, 'spark', 'torso')
    p += [E(32, 24, 9, 8, 'body', 'head')]
    p += [P([(28, 26), (14, 30), (12, 34), (16, 32), (28, 30)], 'beak', 'head')]
    p += eye(29, 22, 2.5, 3, -1) + eye(37, 22, 2.5, 3, -1)
    p += [L([(25, 18), (31, 20)], 1, 'line', 'head'), L([(34, 20), (40, 18)], 1, 'line', 'head')]
    return p


def donnerfalk_back(f):
    p = []
    w = -4 if f else 0
    for s in (-1, 1):
        p += [P([(32 + s * 6, 32), (32 + s * 20, 14 + w), (32 + s * 32, 4 + w), (32 + s * 28, 22 + w), (32 + s * 32, 30 + w),
                 (32 + s * 20, 34), (32 + s * 12, 46)], 'body', 'wings')]
        p += bolt(32 + s * 20 - 2, 18 + w, 3.5, 'bolt', 'wings')
    p += [P([(28, 54), (20, 64), (32, 58), (44, 64), (36, 54)], 'body', 'tail')]
    p += [E(32, 42, 12, 14, 'body', 'torso'), E(32, 24, 10, 9, 'body', 'head')]
    p += bolt(30, 34, 3.5, 'bolt', 'torso')
    return p


donnerfalk.views = {'front': donnerfalk_front, 'back': donnerfalk_back, 'side': donnerfalk_front}
donnerfalk.shift = {1: {'head': (0, 1), 'torso': (0, 1)}}


# =============================================================================================
# SALZI: rock/ice, a shrew with salt crystals growing on its back
# =============================================================================================
salzi = Mon()
salzi.name = 'Salzi'
salzi.palette = [BG, (32, 32, 48),
                 (168, 152, 160), (120, 104, 120), (208, 196, 204), (80, 72, 88),     # 2-5 fur
                 (240, 232, 232), (208, 196, 200),                                    # 6-7 belly
                 (232, 244, 255), (176, 208, 240), (255, 255, 255),                   # 8-10 salt
                 (136, 176, 224),                                                     # 11 salt line
                 (248, 152, 168),                                                     # 12 nose
                 (255, 255, 255), (48, 40, 80), (248, 176, 176)]                      # 13 14 15
salzi.shiny = [BG, (48, 32, 24),
               (200, 152, 104), (152, 104, 64), (232, 192, 144), (104, 64, 40),
               (248, 236, 216), (224, 204, 176),
               (255, 228, 236), (248, 176, 200), (255, 255, 255),
               (224, 128, 168),
               (248, 152, 168),
               (255, 255, 255), (48, 40, 80), (248, 176, 176)]
salzi.regions = std_regions({'fur': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'salt': Region(8, 9, 10, 11),
                             'saltline': Region(11, flat=True), 'nose': Region(12, flat=True), 'line': Region(5, flat=True),
                             'cheek': Region(15, flat=True)})


def salzi_front(f):
    p = []
    # crystals behind the body
    p += crystal(42, 40, 4, 14) + crystal(48, 44, 3, 10) + crystal(36, 38, 3, 10)
    p += [L([(44, 54), (56, 52), (60, 46)], 3, 'fur', 'tail')]
    p += [E(34, 50, 12, 9, 'fur', 'torso'), E(31, 52, 7, 6, 'belly', 'torso')]
    p += [E(25, 59, 4, 2.5, 'fur'), E(40, 59, 4, 2.5, 'fur')]
    p += [E(24, 38, 11, 9, 'fur', 'head'), P([(14, 38), (6, 42), (14, 44)], 'fur', 'head')]
    p += [E(6, 42, 2, 2, 'nose', 'head'), E(28, 29, 4, 4, 'fur', 'head'), E(28, 29, 2, 2, 'cheek', 'head')]
    p += eye(19, 37, 3, 3.5, -1)
    p += [L([(9, 45), (15, 46)], 1, 'line', 'head'), E(20, 44, 2, 1.5, 'cheek', 'head')]
    p += crystal(24, 30, 2.5, 7, 'head')
    return p


def salzi_back(f):
    p = []
    p += [L([(32, 58), (16, 58), (8, 50)], 4, 'fur', 'tail')]
    p += [E(32, 50, 15, 11, 'fur', 'torso')]
    p += [E(34, 34, 13, 11, 'fur', 'head'), E(23, 26, 4, 4, 'fur', 'head'), E(45, 26, 4, 4, 'fur', 'head')]
    p += crystal(26, 50, 5, 18) + crystal(36, 52, 6, 22) + crystal(46, 52, 4, 14) + crystal(34, 34, 3, 9, 'head')
    return p


salzi.views = {'front': salzi_front, 'back': salzi_back, 'side': salzi_front}
salzi.shift = {1: {'head': (0, 1), 'tail': (0, -1)}}
salzi.battle_scale = 0.8


# =============================================================================================
# KRISTOLL: rock/ice, a hulking mole covered in salt crystal formations
# =============================================================================================
kristoll = Mon()
kristoll.name = 'Kristoll'
kristoll.palette = [BG, (24, 24, 40),
                    (144, 128, 144), (96, 84, 104), (184, 172, 184), (64, 56, 72),    # 2-5 fur
                    (224, 216, 216), (184, 176, 184),                                 # 6-7 belly
                    (232, 244, 255), (168, 200, 240), (255, 255, 255),                # 8-10 salt
                    (120, 160, 216),                                                  # 11 salt line
                    (248, 152, 168),                                                  # 12 nose
                    (255, 255, 255), (64, 48, 112), (240, 240, 248)]                  # 13 14 15 claws
kristoll.shiny = [BG, (40, 24, 24),
                  (184, 128, 88), (136, 88, 56), (224, 168, 128), (96, 56, 32),
                  (240, 224, 200), (208, 192, 168),
                  (255, 228, 236), (240, 168, 192), (255, 255, 255),
                  (208, 112, 152),
                  (248, 152, 168),
                  (255, 255, 255), (64, 48, 112), (240, 240, 248)]
kristoll.regions = std_regions({'fur': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'salt': Region(8, 9, 10, 11),
                                'saltline': Region(11, flat=True), 'nose': Region(12, flat=True), 'line': Region(5, flat=True),
                                'claw': Region(15, 7, None, 7)})


def kristoll_front(f):
    p = []
    arm = 1 if f else 0
    p += crystal(14, 30, 5, 18) + crystal(50, 30, 5, 18) + crystal(22, 24, 4, 16) + crystal(42, 24, 4, 16) + crystal(32, 20, 5, 18)
    p += [E(22, 58, 8, 5, 'fur'), E(42, 58, 8, 5, 'fur')]
    p += [E(32, 42, 20, 16, 'fur', 'torso'), E(32, 46, 12, 10, 'belly', 'torso')]
    # big digging arms with claws
    p += [E(10, 44 + arm, 7, 9, 'fur', 'arms'), E(54, 44 + arm, 7, 9, 'fur', 'arms')]
    for k in range(3):
        p += [P(leaf(6 + k * 4, 50 + arm, 4 + k * 4, 58 + arm, 1.6), 'claw', 'arms'),
              P(leaf(50 + k * 4, 50 + arm, 52 + k * 4, 58 + arm, 1.6), 'claw', 'arms')]
    p += [E(32, 28, 12, 9, 'fur', 'head'), E(32, 34, 6, 4, 'belly', 'head'), E(32, 32, 2.5, 2, 'nose', 'head')]
    p += eye(26, 27, 2.5, 3, 1) + eye(38, 27, 2.5, 3, -1)
    p += [L([(29, 37), (35, 37)], 1, 'line', 'head')]
    p += crystal(26, 22, 2.5, 7, 'head') + crystal(38, 22, 2.5, 7, 'head')
    return p


def kristoll_back(f):
    p = []
    p += [E(18, 60, 9, 4, 'fur'), E(46, 60, 9, 4, 'fur')]
    p += [E(8, 46, 7, 10, 'fur', 'arms'), E(56, 46, 7, 10, 'fur', 'arms')]
    p += [E(32, 44, 22, 18, 'fur', 'torso'), E(32, 26, 13, 10, 'fur', 'head')]
    p += crystal(16, 46, 6, 22) + crystal(26, 42, 6, 26) + crystal(38, 42, 6, 28) + crystal(48, 46, 5, 20)
    p += crystal(32, 56, 5, 14) + crystal(32, 22, 3, 8, 'head')
    return p


kristoll.views = {'front': kristoll_front, 'back': kristoll_back, 'side': kristoll_front}
kristoll.shift = {1: {'head': (0, 1), 'torso': (0, 1)}}


# =============================================================================================
# MUNGINO: normal, an island mongoose with a striped tail
# =============================================================================================
mungino = Mon()
mungino.name = 'Mungino'
mungino.palette = [BG, (40, 28, 24),
                   (184, 144, 96), (136, 100, 64), (224, 192, 144), (96, 64, 40),       # 2-5 fur
                   (240, 224, 192), (208, 184, 144),                                    # 6-7 belly
                   (88, 64, 48),                                                        # 8 stripes
                   (248, 120, 104), (200, 72, 64),                                      # 9-10 bandana
                   (255, 236, 200),                                                     # 11 bandana dots
                   (64, 48, 40),                                                        # 12 nose
                   (255, 255, 255), (64, 40, 24), (248, 168, 152)]                      # 13 14 15
mungino.shiny = [BG, (32, 32, 40),
                 (168, 168, 176), (120, 120, 136), (208, 208, 216), (80, 80, 96),
                 (240, 240, 240), (208, 208, 216),
                 (64, 64, 80),
                 (104, 168, 232), (56, 112, 184),
                 (232, 244, 255),
                 (48, 48, 56),
                 (255, 255, 255), (64, 40, 24), (248, 168, 152)]
mungino.regions = std_regions({'fur': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'stripe': Region(8, flat=True),
                               'band': Region(9, 10, None, 10), 'dot': Region(11, flat=True), 'nose': Region(12, flat=True),
                               'line': Region(5, flat=True), 'cheek': Region(15, flat=True)})


def mungino_front(f):
    p = []
    t = 2 if f else 0
    p += [L([(40, 54), (52, 52), (58, 42), (56, 30 - t)], 6, 'fur', 'tail')]
    for y in (48, 40, 34):
        p += [L([(53, y + 2), (60, y - 1)], 2, 'stripe', 'tail')]
    p += [E(31, 48, 10, 10, 'fur', 'torso'), E(30, 50, 6, 7, 'belly', 'torso')]
    p += [E(24, 59, 5, 3, 'fur'), E(38, 59, 5, 3, 'fur')]
    p += [E(22, 46, 3, 4, 'fur', 'arms'), E(40, 46, 3, 4, 'fur', 'arms')]
    p += [E(30, 30, 12, 10, 'fur', 'head'), E(30, 35, 7, 5, 'belly', 'head')]
    p += [E(19, 21, 3.5, 3.5, 'fur', 'head'), E(41, 21, 3.5, 3.5, 'fur', 'head')]
    p += [E(30, 33, 2.5, 2, 'nose', 'head'), L([(28, 37), (30, 38), (32, 37)], 1, 'line', 'head')]
    p += [L([(22, 27), (38, 27)], 1, 'stripe', 'head')]
    p += eye(25, 29, 3, 3.5) + eye(35, 29, 3, 3.5)
    # bandana around the neck
    p += [P([(19, 39), (41, 39), (38, 43), (22, 43)], 'band', 'head'), P([(36, 42), (44, 48), (40, 42)], 'band', 'head')]
    p += [X(25, 41, 'dot', 'head'), X(31, 41, 'dot', 'head'), X(36, 40, 'dot', 'head')]
    return p


def mungino_back(f):
    p = []
    p += [L([(32, 58), (16, 56), (8, 44), (10, 30)], 7, 'fur', 'tail')]
    for y in (50, 42, 34):
        p += [L([(5, y), (14, y - 2)], 2, 'stripe', 'tail')]
    p += [E(33, 50, 13, 11, 'fur', 'torso'), E(33, 32, 14, 12, 'fur', 'head')]
    p += [E(21, 22, 4, 4, 'fur', 'head'), E(45, 22, 4, 4, 'fur', 'head')]
    p += [P([(19, 42), (47, 42), (44, 46), (22, 46)], 'band', 'head'), P([(30, 45), (26, 54), (34, 45)], 'band', 'head')]
    return p


mungino.views = {'front': mungino_front, 'back': mungino_back, 'side': mungino_front}
mungino.shift = {1: {'head': (0, 1), 'arms': (0, 1)}}
mungino.battle_scale = 0.8


# =============================================================================================
# MUNGARD: normal/fighting, a mongoose fighter with wrapped paws
# =============================================================================================
mungard = Mon()
mungard.name = 'Mungard'
mungard.palette = list(mungino.palette)
mungard.palette[11] = (248, 244, 232)          # wraps
mungard.shiny = list(mungino.shiny)
mungard.shiny[11] = (248, 244, 232)
mungard.regions = dict(mungino.regions)
mungard.regions['wrap'] = Region(11, 7, None, 7)


def mungard_front(f):
    p = []
    punch = 2 if f else 0
    p += [L([(40, 56), (54, 56), (62, 44), (60, 28)], 7, 'fur', 'tail')]
    for y in (50, 40, 32):
        p += [L([(56, y + 2), (64, y - 1)], 2, 'stripe', 'tail')]
    p += [E(24, 58, 6, 5, 'fur', 'legs'), E(40, 58, 6, 5, 'fur', 'legs')]
    p += [E(32, 42, 12, 14, 'fur', 'torso'), E(31, 45, 7, 10, 'belly', 'torso')]
    # fists
    p += [L([(22, 36), (14, 40), (10 - punch, 34)], 5, 'fur', 'arms'), E(9 - punch, 31, 5, 5, 'wrap', 'arms')]
    p += [L([(42, 36), (50, 42), (52, 36)], 5, 'fur', 'arms'), E(53, 33, 5, 5, 'wrap', 'arms')]
    p += [E(32, 22, 11, 9, 'fur', 'head'), E(32, 27, 6, 4, 'belly', 'head')]
    p += [E(22, 14, 3.5, 4, 'fur', 'head'), E(42, 14, 3.5, 4, 'fur', 'head')]
    p += [E(32, 25, 2.5, 2, 'nose', 'head'), L([(30, 29), (34, 29)], 1, 'line', 'head')]
    p += [L([(22, 18), (42, 18)], 2, 'band', 'head'), P([(42, 17), (50, 12), (48, 20)], 'band', 'head')]
    p += eye(27, 22, 2.5, 3) + eye(37, 22, 2.5, 3)
    p += [L([(24, 19), (29, 20)], 1, 'line', 'head'), L([(35, 20), (40, 19)], 1, 'line', 'head')]
    return p


def mungard_back(f):
    p = []
    p += [L([(32, 60), (14, 58), (4, 44), (6, 26)], 8, 'fur', 'tail')]
    for y in (50, 40, 30):
        p += [L([(1, y), (11, y - 2)], 2, 'stripe', 'tail')]
    p += [E(33, 46, 15, 15, 'fur', 'torso')]
    p += [E(14, 40, 6, 6, 'wrap', 'arms'), E(52, 40, 6, 6, 'wrap', 'arms')]
    p += [E(33, 26, 13, 11, 'fur', 'head'), E(22, 16, 4, 4, 'fur', 'head'), E(44, 16, 4, 4, 'fur', 'head')]
    p += [L([(20, 22), (46, 22)], 2, 'band', 'head'), P([(30, 22), (26, 32), (34, 22)], 'band', 'head')]
    return p


mungard.views = {'front': mungard_front, 'back': mungard_back, 'side': mungard_front}
mungard.shift = {1: {'head': (0, 1), 'torso': (0, 1)}}


# =============================================================================================
# SKRAITI: poison, a banded sea krait
# =============================================================================================
skraiti = Mon()
skraiti.name = 'Skraiti'
skraiti.palette = [BG, (24, 24, 40),
                   (120, 168, 216), (72, 120, 176), (176, 208, 240), (40, 80, 128),      # 2-5 blue body
                   (40, 40, 64),                                                         # 6 black bands
                   (184, 120, 216), (136, 72, 176),                                      # 7-8 poison
                   (232, 200, 248),                                                      # 9 bubble
                   (248, 232, 160), (216, 184, 96),                                      # 10-11 belly
                   (232, 72, 104),                                                       # 12 tongue
                   (255, 255, 255), (232, 200, 48), (248, 152, 168)]                     # 13 14 15
skraiti.shiny = [BG, (24, 24, 40),
                 (240, 208, 96), (200, 160, 48), (255, 240, 168), (144, 104, 24),
                 (64, 40, 32),
                 (120, 216, 120), (64, 160, 72),
                 (200, 248, 200),
                 (248, 232, 160), (216, 184, 96),
                 (232, 72, 104),
                 (255, 255, 255), (184, 64, 216), (248, 152, 168)]
skraiti.regions = std_regions({'body': Region(2, 3, 4, 5), 'band': Region(6, flat=True), 'poison': Region(7, 8, 9, 8),
                               'bubble': Region(9, flat=True), 'belly': Region(10, 11, None, 11), 'tongue': Region(12, flat=True),
                               'line': Region(5, flat=True)})


def coil(pts, w, g):
    p = [L(pts, w, 'body', g)]
    for i in range(1, len(pts) - 1, 1):
        x, y = pts[i]
        p += [E(x, y, w * 0.32, w * 0.5, 'band', g)]
    return p


def skraiti_front(f):
    p = []
    s = 1 if f else 0
    p += coil([(14, 58), (26, 60), (40, 58), (50, 52), (46, 44), (34, 44), (28, 38)], 7, 'torso')
    p += [P([(10, 56), (2, 50 - s), (4, 60), (12, 62)], 'body', 'tail')]
    p += [E(28, 28, 10, 8, 'body', 'head'), E(26, 32, 6, 3, 'belly', 'head')]
    p += [L([(20, 33), (12, 36), (10, 34)], 1, 'tongue', 'head'), L([(12, 36), (10, 38)], 1, 'tongue', 'head')]
    p += eye(24, 26, 3, 3.5, -1) + eye(33, 26, 2.5, 3, -1)
    p += [E(40, 18 - s, 3, 3, 'bubble', 'fx'), E(46, 12 - s, 2, 2, 'bubble', 'fx'), E(18, 16 + s, 2, 2, 'poison', 'fx')]
    return p


def skraiti_back(f):
    p = []
    p += coil([(54, 60), (40, 62), (24, 58), (14, 50), (20, 42), (32, 40), (36, 32)], 9, 'torso')
    p += [E(36, 24, 12, 10, 'body', 'head'), E(30, 20, 3, 4, 'band', 'head'), E(42, 20, 3, 4, 'band', 'head')]
    return p


skraiti.views = {'front': skraiti_front, 'back': skraiti_back, 'side': skraiti_front}
skraiti.shift = {1: {'head': (0, 1)}}
skraiti.battle_scale = 0.8


# =============================================================================================
# SKRAITOR: poison/dark, a big sea serpent with a hood and a toxic glow
# =============================================================================================
skraitor = Mon()
skraitor.name = 'Skraitor'
skraitor.palette = [BG, (16, 16, 32),
                    (56, 64, 104), (32, 40, 72), (96, 104, 152), (24, 24, 48),           # 2-5 dark body
                    (176, 216, 248),                                                     # 6 pale bands
                    (184, 96, 232), (128, 48, 184),                                      # 7-8 hood poison
                    (232, 184, 255),                                                     # 9 glow
                    (224, 208, 152), (176, 160, 104),                                    # 10-11 belly
                    (232, 72, 104),                                                      # 12 tongue
                    (255, 255, 255), (248, 72, 72), (248, 152, 168)]                     # 13 14 15
skraitor.shiny = [BG, (16, 16, 32),
                  (96, 56, 56), (64, 32, 32), (144, 96, 88), (40, 16, 16),
                  (248, 224, 160),
                  (96, 216, 120), (48, 160, 72),
                  (200, 255, 208),
                  (224, 208, 152), (176, 160, 104),
                  (232, 72, 104),
                  (255, 255, 255), (248, 216, 72), (248, 152, 168)]
skraitor.regions = dict(skraiti.regions)


def skraitor_front(f):
    p = []
    s = 1 if f else 0
    p += [L([(6, 58), (22, 62), (42, 60), (56, 52), (52, 42), (38, 40), (32, 32)], 10, 'body', 'torso')]
    for x, y in ((14, 60), (28, 61), (44, 59), (54, 48), (44, 41)):
        p += [E(x, y, 2.5, 4.5, 'band', 'torso')]
    # hood
    p += [P([(32, 12), (16, 20), (12, 34), (20, 40), (32, 36), (44, 40), (52, 34), (48, 20)], 'poison', 'head')]
    p += [P([(32, 16), (22, 24), (22, 32), (32, 30), (42, 32), (42, 24)], 'body', 'head')]
    p += [E(17, 28, 2.5, 3, 'bubble', 'head'), E(47, 28, 2.5, 3, 'bubble', 'head')]
    p += [E(32, 22, 9, 7, 'body', 'head'), E(32, 26, 5, 3, 'belly', 'head')]
    p += [L([(32, 29), (32, 35)], 1, 'tongue', 'head'), L([(32, 35), (30, 38)], 1, 'tongue', 'head'), L([(32, 35), (34, 38)], 1, 'tongue', 'head')]
    p += eye(27, 21, 2.5, 2.5, 1) + eye(37, 21, 2.5, 2.5, -1)
    p += [L([(23, 17), (29, 19)], 1, 'line', 'head'), L([(35, 19), (41, 17)], 1, 'line', 'head')]
    p += [E(56, 18 - s, 2.5, 2.5, 'bubble', 'fx'), E(8, 14 + s, 2, 2, 'bubble', 'fx')]
    return p


def skraitor_back(f):
    p = []
    p += [L([(60, 60), (40, 63), (20, 58), (10, 48), (18, 40), (32, 38)], 12, 'body', 'torso')]
    p += [P([(32, 8), (12, 18), (8, 36), (20, 44), (32, 40), (44, 44), (56, 36), (52, 18)], 'poison', 'head')]
    p += [E(32, 24, 10, 10, 'body', 'head'), E(20, 26, 3, 3, 'bubble', 'head'), E(44, 26, 3, 3, 'bubble', 'head')]
    return p


skraitor.views = {'front': skraitor_front, 'back': skraitor_back, 'side': skraitor_front}
skraitor.shift = {1: {'head': (0, 1)}}


# =============================================================================================
# HONUMI: psychic, a little sea turtle with a star-map shell
# =============================================================================================
honumi = Mon()
honumi.name = 'Honumi'
honumi.palette = [BG, (24, 32, 40),
                  (128, 192, 144), (80, 144, 104), (176, 224, 184), (48, 104, 72),       # 2-5 skin
                  (64, 80, 152), (40, 48, 112), (104, 120, 200),                         # 6-8 shell night sky
                  (255, 240, 160),                                                       # 9 stars
                  (232, 216, 168),                                                       # 10 plastron
                  (224, 120, 216), (168, 72, 176),                                       # 11-12 psychic gem
                  (255, 255, 255), (64, 40, 104), (248, 168, 184)]                       # 13 14 15
honumi.shiny = [BG, (40, 24, 24),
                (232, 176, 120), (184, 128, 80), (248, 216, 168), (136, 88, 48),
                (152, 56, 104), (104, 32, 72), (200, 104, 152),
                (255, 248, 208),
                (240, 224, 200),
                (104, 216, 248), (56, 160, 208),
                (255, 255, 255), (64, 40, 104), (248, 168, 184)]
honumi.regions = std_regions({'skin': Region(2, 3, 4, 5), 'shell': Region(6, 7, 8, 7), 'star': Region(9, flat=True),
                              'plast': Region(10, 3, None, 3), 'gem': Region(11, 12, None, 12), 'line': Region(5, flat=True),
                              'cheek': Region(15, flat=True)})


def star_shell(cx, cy, rx, ry, g='shell', stars=((-6, -4), (2, -7), (8, -2), (-2, 2), (5, 4))):
    p = [E(cx, cy, rx, ry, 'shell', g)]
    pts = [(cx + dx * rx / 14, cy + dy * ry / 10) for dx, dy in stars]
    p += [L(pts, 1, 'star', g)]
    for x, y in pts:
        p += [E(x, y, 1.2, 1.2, 'star', g)]
    return p


def honumi_front(f):
    p = []
    fl = 2 if f else 0
    p += [P(leaf(20, 50, 6, 56 + fl, 4), 'skin', 'fins'), P(leaf(44, 50, 58, 56 + fl, 4), 'skin', 'fins')]
    p += star_shell(32, 46, 16, 11, 'torso')
    p += [P([(18, 52), (46, 52), (40, 58), (24, 58)], 'plast', 'torso')]
    p += [E(32, 29, 11, 10, 'skin', 'head'), E(32, 20, 3, 3, 'gem', 'head')]
    p += eye(27, 29, 3.5, 4) + eye(37, 29, 3.5, 4)
    p += [L([(30, 36), (32, 37), (34, 36)], 1, 'line', 'head'), E(23, 34, 2, 1.5, 'cheek', 'head'), E(41, 34, 2, 1.5, 'cheek', 'head')]
    return p


def honumi_back(f):
    p = []
    p += [P(leaf(16, 50, 0, 58, 5), 'skin', 'fins'), P(leaf(48, 50, 64, 58, 5), 'skin', 'fins')]
    p += [E(32, 28, 9, 8, 'skin', 'head')]
    p += star_shell(32, 46, 22, 16, 'torso')
    return p


honumi.views = {'front': honumi_front, 'back': honumi_back, 'side': honumi_front}
honumi.shift = {1: {'head': (0, -1)}}
honumi.battle_scale = 0.8


# =============================================================================================
# HONUSTAR: psychic/steel, a great sea turtle whose shell is an old brass star compass
# =============================================================================================
honustar = Mon()
honustar.name = 'Honustar'
honustar.palette = [BG, (24, 24, 32),
                    (112, 176, 136), (72, 128, 96), (160, 208, 168), (40, 88, 64),       # 2-5 skin
                    (200, 160, 72), (152, 112, 40), (240, 208, 120),                     # 6-8 brass
                    (64, 72, 136),                                                       # 9 inlay sky
                    (255, 248, 192),                                                     # 10 stars
                    (224, 120, 216), (168, 72, 176),                                     # 11-12 gem
                    (255, 255, 255), (64, 40, 104), (176, 184, 200)]                     # 13 14 15 steel
honustar.shiny = [BG, (24, 24, 32),
                  (200, 168, 216), (152, 120, 176), (232, 208, 240), (104, 72, 128),
                  (184, 192, 208), (128, 136, 160), (232, 236, 248),
                  (136, 56, 88),
                  (255, 248, 192),
                  (104, 216, 248), (56, 160, 208),
                  (255, 255, 255), (64, 40, 104), (176, 184, 200)]
honustar.regions = std_regions({'skin': Region(2, 3, 4, 5), 'brass': Region(6, 7, 8, 7), 'inlay': Region(9, flat=True),
                                'star': Region(10, flat=True), 'gem': Region(11, 12, None, 12), 'steel': Region(15, 7, None, 7),
                                'line': Region(5, flat=True)})


def compass_shell(cx, cy, rx, ry, g='torso'):
    p = [E(cx, cy, rx, ry, 'brass', g), E(cx, cy, rx * 0.72, ry * 0.68, 'inlay', g)]
    for k in range(8):
        a = k * math.pi / 4
        ln = 0.66 if k % 2 == 0 else 0.4
        p.append(P(leaf(cx, cy, cx + math.cos(a) * rx * ln, cy + math.sin(a) * ry * ln, 1.6), 'star', g))
    p += [E(cx, cy, 2.5, 2, 'gem', g)]
    return p


def honustar_front(f):
    p = []
    fl = 2 if f else 0
    p += [P(leaf(16, 46, 0, 54 + fl, 6), 'skin', 'fins'), P(leaf(48, 46, 64, 54 + fl, 6), 'skin', 'fins')]
    p += [E(18, 60, 6, 3, 'skin'), E(46, 60, 6, 3, 'skin')]
    p += compass_shell(32, 42, 24, 16)
    p += [L([(10, 52), (54, 52)], 2, 'steel', 'torso')]
    p += [E(32, 22, 11, 9, 'skin', 'head'), P([(24, 16), (32, 8), (40, 16)], 'steel', 'head'), E(32, 13, 2.5, 2.5, 'gem', 'head')]
    p += eye(27, 22, 3, 3, 1) + eye(37, 22, 3, 3, -1)
    p += [L([(29, 28), (35, 28)], 1, 'line', 'head')]
    return p


def honustar_back(f):
    p = []
    p += [P(leaf(14, 46, 0, 58, 6), 'skin', 'fins'), P(leaf(50, 46, 64, 58, 6), 'skin', 'fins')]
    p += [E(32, 18, 10, 8, 'skin', 'head')]
    p += compass_shell(32, 42, 28, 20)
    return p


honustar.views = {'front': honustar_front, 'back': honustar_back, 'side': honustar_front}
honustar.shift = {1: {'head': (0, -1)}}


# =============================================================================================
# FRUCHTI: dark, a little fruit bat hugging a mango
# =============================================================================================
fruchti = Mon()
fruchti.name = 'Fruchti'
fruchti.palette = [BG, (24, 16, 24),
                   (96, 72, 88), (64, 48, 64), (136, 108, 128), (40, 28, 40),           # 2-5 fur
                   (184, 112, 80), (136, 72, 48),                                       # 6-7 face fur
                   (72, 56, 96), (48, 36, 72),                                          # 8-9 wings
                   (248, 176, 64), (232, 104, 48),                                      # 10-11 mango
                   (104, 168, 64),                                                      # 12 mango leaf
                   (255, 255, 255), (232, 176, 40), (248, 152, 152)]                    # 13 14 15
fruchti.shiny = [BG, (24, 16, 24),
                 (216, 200, 184), (168, 152, 136), (240, 232, 216), (120, 104, 88),
                 (232, 176, 120), (184, 128, 80),
                 (168, 104, 64), (120, 72, 40),
                 (184, 88, 200), (136, 48, 152),
                 (104, 168, 64),
                 (255, 255, 255), (64, 160, 224), (248, 152, 152)]
fruchti.regions = std_regions({'fur': Region(2, 3, 4, 5), 'face': Region(6, 7, None, 7), 'wing': Region(8, 9, None, 5),
                               'mango': Region(10, 11, None, 11), 'leaf': Region(12, flat=True), 'line': Region(5, flat=True),
                               'cheek': Region(15, flat=True)})


def bat_wing(side, f, cx=32, cy=36, span=26, g='wings'):
    s = side
    up = -3 if f else 0
    return [P([(cx + s * 8, cy - 4), (cx + s * span * 0.6, cy - 14 + up), (cx + s * span, cy - 8 + up),
               (cx + s * span * 0.95, cy + 6), (cx + s * span * 0.75, cy + 2), (cx + s * span * 0.6, cy + 8),
               (cx + s * span * 0.42, cy + 4), (cx + s * 10, cy + 8)], 'wing', g)]


def fruchti_front(f):
    p = []
    p += bat_wing(-1, f) + bat_wing(1, f)
    p += [E(32, 42, 10, 10, 'fur', 'torso')]
    p += [E(32, 46, 7, 6, 'mango', 'torso'), P(leaf(34, 40, 40, 36, 2), 'leaf', 'torso')]
    p += [E(26, 47, 3, 2.5, 'fur', 'arms'), E(38, 47, 3, 2.5, 'fur', 'arms')]
    p += [E(28, 55, 3, 2, 'fur'), E(36, 55, 3, 2, 'fur')]
    p += [E(32, 26, 10, 9, 'face', 'head')]
    p += [P([(23, 22), (20, 10), (28, 18)], 'fur', 'head'), P([(41, 22), (44, 10), (36, 18)], 'fur', 'head')]
    p += eye(28, 26, 3, 3.5) + eye(36, 26, 3, 3.5)
    p += [E(32, 31, 1.5, 1, 'line', 'head'), E(25, 31, 1.5, 1, 'cheek', 'head'), E(39, 31, 1.5, 1, 'cheek', 'head')]
    return p


def fruchti_back(f):
    p = []
    p += bat_wing(-1, f, 32, 38, 30) + bat_wing(1, f, 32, 38, 30)
    p += [E(32, 44, 12, 12, 'fur', 'torso'), E(32, 26, 11, 10, 'fur', 'head')]
    p += [P([(22, 22), (18, 8), (28, 16)], 'fur', 'head'), P([(42, 22), (46, 8), (36, 16)], 'fur', 'head')]
    return p


fruchti.views = {'front': fruchti_front, 'back': fruchti_back, 'side': fruchti_front}
fruchti.shift = {1: {'head': (0, 1), 'torso': (0, 1), 'arms': (0, 1)}}
fruchti.battle_scale = 0.8


# =============================================================================================
# DRAKFRU: dark/dragon, a flying fox dragon with horns and a fruit-seed mane
# =============================================================================================
drakfru = Mon()
drakfru.name = 'Drakfru'
drakfru.palette = [BG, (16, 8, 24),
                   (72, 56, 104), (48, 32, 72), (112, 96, 152), (32, 20, 48),           # 2-5 body
                   (200, 104, 64), (152, 64, 40), (232, 152, 104),                      # 6-8 mane
                   (56, 40, 88),                                                        # 9 wing membrane
                   (248, 200, 72), (232, 120, 48),                                      # 10-11 fruit glow
                   (232, 232, 216),                                                     # 12 horns / fangs
                   (255, 255, 255), (232, 64, 64), (248, 152, 152)]                     # 13 14 15
drakfru.shiny = [BG, (16, 8, 24),
                 (64, 104, 88), (40, 72, 56), (104, 152, 128), (24, 48, 32),
                 (232, 216, 120), (184, 160, 72), (248, 240, 176),
                 (40, 80, 64),
                 (200, 120, 232), (152, 72, 192),
                 (232, 232, 216),
                 (255, 255, 255), (248, 200, 64), (248, 152, 152)]
drakfru.regions = std_regions({'body': Region(2, 3, 4, 5), 'mane': Region(6, 7, 8, 7), 'wing': Region(9, 5, 3, 5),
                               'fruit': Region(10, 11, None, 11), 'horn': Region(12, 7, None, 7), 'line': Region(5, flat=True),
                               'fang': Region(12, flat=True)})


def drakfru_front(f):
    p = []
    p += [P(q[1], 'wing', 'wings') for q in bat_wing(-1, f, 32, 30, 32) + bat_wing(1, f, 32, 30, 32)]
    for s in (-1, 1):
        p += [E(32 + s * 26, 22, 2.5, 2.5, 'fruit', 'wings')]
    p += [L([(32, 50), (34, 58), (42, 62)], 3, 'body', 'tail')]
    p += [E(24, 58, 4, 3, 'body'), E(40, 58, 4, 3, 'body')]
    p += [E(32, 44, 11, 12, 'body', 'torso')]
    # mane of fruit-coloured fur
    p += [E(32, 32, 13, 7, 'mane', 'head')]
    p += [E(32, 22, 10, 9, 'body', 'head'), E(32, 28, 6, 4, 'body', 'head')]
    p += [P(leaf(26, 16, 18, 4, 2.5), 'horn', 'head'), P(leaf(38, 16, 46, 4, 2.5), 'horn', 'head')]
    p += [P([(22, 18), (14, 12), (24, 22)], 'body', 'head'), P([(42, 18), (50, 12), (40, 22)], 'body', 'head')]
    p += eye(27, 21, 2.5, 3, 1) + eye(37, 21, 2.5, 3, -1)
    p += [L([(24, 17), (29, 19)], 1, 'line', 'head'), L([(35, 19), (40, 17)], 1, 'line', 'head')]
    p += [L([(28, 30), (36, 30)], 1, 'line', 'head'), X(29, 31, 'fang', 'head'), X(35, 31, 'fang', 'head')]
    return p


def drakfru_back(f):
    p = []
    p += [P(q[1], 'wing', 'wings') for q in bat_wing(-1, f, 32, 32, 32) + bat_wing(1, f, 32, 32, 32)]
    p += [L([(32, 54), (24, 60), (14, 62)], 4, 'body', 'tail')]
    p += [E(32, 46, 13, 14, 'body', 'torso'), E(32, 32, 14, 8, 'mane', 'head'), E(32, 22, 11, 10, 'body', 'head')]
    p += [P(leaf(26, 16, 16, 2, 3), 'horn', 'head'), P(leaf(38, 16, 48, 2, 3), 'horn', 'head')]
    return p


drakfru.views = {'front': drakfru_front, 'back': drakfru_back, 'side': drakfru_front}
drakfru.shift = {1: {'head': (0, 1), 'torso': (0, 1)}}


# =============================================================================================
# SCHRIMPO: fighting, a mantis shrimp with clubbed fists
# =============================================================================================
schrimpo = Mon()
schrimpo.name = 'Schrimpo'
schrimpo.palette = [BG, (24, 24, 32),
                    (88, 184, 120), (48, 136, 88), (144, 224, 160), (32, 96, 64),        # 2-5 green shell
                    (248, 120, 72), (208, 72, 48),                                       # 6-7 orange clubs
                    (96, 152, 232), (56, 104, 192),                                      # 8-9 blue tail fan
                    (248, 216, 72),                                                      # 10 yellow spots
                    (232, 88, 136),                                                      # 11 pink
                    (40, 40, 56),                                                        # 12 stalk
                    (255, 255, 255), (64, 200, 104), (240, 232, 208)]                    # 13 14 15
schrimpo.shiny = [BG, (24, 24, 32),
                  (216, 104, 160), (168, 64, 120), (240, 160, 200), (120, 32, 80),
                  (120, 216, 248), (72, 160, 216),
                  (248, 200, 72), (208, 152, 40),
                  (255, 255, 255),
                  (120, 200, 120),
                  (40, 40, 56),
                  (255, 255, 255), (232, 88, 136), (240, 232, 208)]
schrimpo.regions = std_regions({'shell': Region(2, 3, 4, 5), 'club': Region(6, 7, None, 7), 'fan': Region(8, 9, None, 9),
                                'spot': Region(10, flat=True), 'pink': Region(11, flat=True), 'stalk': Region(12, flat=True),
                                'line': Region(5, flat=True)})


def schrimpo_front(f):
    p = []
    punch = 3 if f else 0
    p += [P([(40, 52), (56, 46), (62, 54), (54, 60), (44, 58)], 'fan', 'tail')]
    for x in (24, 30, 36, 42):
        p += [L([(x, 52), (x - 2, 60)], 2, 'pink', 'legs')]
    p += [E(34, 48, 14, 8, 'shell', 'torso')]
    for x in (26, 33, 40):
        p += [L([(x, 41), (x, 55)], 1, 'line', 'torso'), X(x + 3, 47, 'spot', 'torso')]
    p += [E(24, 34, 10, 9, 'shell', 'head')]
    # boxing clubs
    p += [L([(18, 42), (12, 46), (10 - punch, 40)], 3, 'club', 'arms'), E(9 - punch, 37, 4.5, 4.5, 'club', 'arms')]
    p += [L([(28, 42), (32, 46), (34, 40)], 3, 'club', 'arms'), E(35, 37, 4, 4, 'club', 'arms')]
    # stalk eyes
    p += [L([(20, 28), (16, 18)], 2, 'stalk', 'head'), L([(27, 27), (29, 17)], 2, 'stalk', 'head')]
    p += [E(16, 16, 4, 3.5, 'eyew', 'head'), E(16, 16, 2.5, 3, 'iris', 'head'), L([(14, 16), (18, 16)], 1, 'dark', 'head')]
    p += [E(29, 15, 4, 3.5, 'eyew', 'head'), E(29, 15, 2.5, 3, 'iris', 'head'), L([(27, 15), (31, 15)], 1, 'dark', 'head')]
    p += [L([(22, 26), (12, 22)], 1, 'pink', 'head'), L([(26, 26), (36, 20)], 1, 'pink', 'head')]
    return p


def schrimpo_back(f):
    p = []
    p += [P([(32, 52), (18, 62), (32, 58), (46, 62)], 'fan', 'tail')]
    p += [E(32, 44, 15, 12, 'shell', 'torso')]
    for y in (38, 44, 50):
        p += [L([(20, y), (44, y)], 1, 'line', 'torso')]
    p += [E(12, 36, 5, 5, 'club', 'arms'), E(52, 36, 5, 5, 'club', 'arms')]
    p += [E(32, 28, 11, 8, 'shell', 'head'), L([(26, 24), (22, 12)], 2, 'stalk', 'head'), L([(38, 24), (42, 12)], 2, 'stalk', 'head')]
    p += [E(22, 11, 4, 3.5, 'iris', 'head'), E(42, 11, 4, 3.5, 'iris', 'head')]
    return p


schrimpo.views = {'front': schrimpo_front, 'back': schrimpo_back, 'side': schrimpo_front}
schrimpo.shift = {1: {'head': (0, 1)}}
schrimpo.battle_scale = 0.8


# =============================================================================================
# PANZRIMP: fighting/steel, an armoured mantis shrimp with steel clubs
# =============================================================================================
panzrimp = Mon()
panzrimp.name = 'Panzrimp'
panzrimp.palette = [BG, (16, 16, 24),
                    (72, 168, 112), (40, 120, 80), (128, 208, 152), (24, 80, 56),        # 2-5 green
                    (176, 184, 200), (120, 128, 152), (232, 236, 248),                   # 6-8 steel
                    (96, 152, 232), (56, 104, 192),                                      # 9-10 fan
                    (248, 120, 72),                                                      # 11 orange
                    (40, 40, 56),                                                        # 12 stalk
                    (255, 255, 255), (64, 200, 104), (248, 216, 72)]                     # 13 14 15
panzrimp.shiny = [BG, (16, 16, 24),
                  (200, 88, 144), (152, 56, 104), (232, 144, 184), (104, 32, 72),
                  (216, 184, 112), (168, 136, 64), (248, 232, 168),
                  (248, 200, 72), (208, 152, 40),
                  (120, 216, 248),
                  (40, 40, 56),
                  (255, 255, 255), (232, 88, 136), (120, 216, 248)]
panzrimp.regions = std_regions({'shell': Region(2, 3, 4, 5), 'steel': Region(6, 7, 8, 7), 'fan': Region(9, 10, None, 10),
                                'orange': Region(11, flat=True), 'stalk': Region(12, flat=True), 'spot': Region(15, flat=True),
                                'line': Region(5, flat=True)})


def panzrimp_front(f):
    p = []
    punch = 3 if f else 0
    p += [P([(38, 54), (58, 44), (64, 56), (54, 62), (42, 60)], 'fan', 'tail')]
    for x in (22, 30, 38, 46):
        p += [L([(x, 54), (x - 3, 62)], 3, 'steel', 'legs')]
    p += [E(34, 46, 17, 11, 'shell', 'torso')]
    for x in (24, 32, 40):
        p += [P([(x - 3, 36), (x + 4, 36), (x + 3, 56), (x - 4, 56)], 'steel', 'torso'), X(x + 5, 46, 'spot', 'torso')]
    p += [E(22, 30, 12, 10, 'steel', 'head')]
    p += [L([(14, 40), (6, 46), (6 - punch, 34)], 4, 'shell', 'arms'), E(6 - punch, 30, 6, 6, 'steel', 'arms')]
    p += [L([(30, 40), (36, 46), (40, 36)], 4, 'shell', 'arms'), E(41, 32, 5.5, 5.5, 'steel', 'arms')]
    p += [L([(18, 22), (14, 12)], 2, 'stalk', 'head'), L([(26, 22), (28, 11)], 2, 'stalk', 'head')]
    p += [E(14, 10, 4.5, 4, 'eyew', 'head'), E(14, 10, 3, 3, 'iris', 'head'), L([(11, 10), (17, 10)], 1, 'dark', 'head')]
    p += [E(28, 9, 4.5, 4, 'eyew', 'head'), E(28, 9, 3, 3, 'iris', 'head'), L([(25, 9), (31, 9)], 1, 'dark', 'head')]
    p += [L([(16, 32), (28, 32)], 1, 'line', 'head'), L([(20, 21), (8, 18)], 1, 'orange', 'head')]
    return p


def panzrimp_back(f):
    p = []
    p += [P([(32, 54), (14, 64), (32, 60), (50, 64)], 'fan', 'tail')]
    p += [E(32, 44, 18, 14, 'shell', 'torso')]
    for y in (36, 44, 52):
        p += [P([(16, y - 2), (48, y - 2), (48, y + 2), (16, y + 2)], 'steel', 'torso')]
    p += [E(8, 34, 7, 7, 'steel', 'arms'), E(56, 34, 7, 7, 'steel', 'arms')]
    p += [E(32, 26, 12, 9, 'steel', 'head'), L([(26, 20), (22, 8)], 2, 'stalk', 'head'), L([(38, 20), (42, 8)], 2, 'stalk', 'head')]
    p += [E(22, 7, 4, 3.5, 'iris', 'head'), E(42, 7, 4, 3.5, 'iris', 'head')]
    return p


panzrimp.views = {'front': panzrimp_front, 'back': panzrimp_back, 'side': panzrimp_front}
panzrimp.shift = {1: {'head': (0, 1)}}


MONS2 = [leili, hulala, surfli, brandor, flunki, rochvolt, sandoli, duenkrab, tikiwi, totemoa,
         gewitti, donnerfalk, salzi, kristoll, mungino, mungard, skraiti, skraitor, honumi, honustar,
         fruchti, drakfru, schrimpo, panzrimp]
