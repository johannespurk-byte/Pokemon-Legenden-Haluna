"""The six Haluna Pokémon: palettes, regions and the shapes of every view.

Views are drawn on a 64x64 grid: 'front' and 'back' for battle, 'side' (facing left) for the
overworld; the overworld 'down' and 'up' frames and the icon reuse front/back at a small scale.
A view is a function f(frame) -> list of primitives, frame 0/1 for the two animation frames.
"""
import math
from engine import Region, E, P, L, X, mirror


def half_ell(cx, cy, rx, ry, top=True, n=16):
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((cx - rx * math.cos(a), cy - (ry if top else -ry) * math.sin(a)))
    return pts


def zigzag(x0, x1, y, amp, n):
    pts = []
    for i in range(n + 1):
        pts.append((x0 + (x1 - x0) * i / n, y + (amp if i % 2 else 0)))
    return pts


def leaf(x0, y0, x1, y1, w):
    """A pointed leaf from (x0,y0) to (x1,y1), w = half width."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln * w, dx / ln * w
    mx, my = x0 + dx * 0.45, y0 + dy * 0.45
    return [(x0, y0), (mx + nx, my + ny), (x1, y1), (mx - nx, my - ny)]


SMALL = False   # set while rendering icons and overworld sprites: simpler, bolder eyes


def eye(cx, cy, rx, ry, look=-1, iris='iris'):
    if SMALL:
        return [
            E(cx, cy, max(rx, 3), max(ry, 3.5), 'pupil', 'head'),
            X(cx + look * rx * 0.3 - 1, cy - ry * 0.4, 'shine', 'head'),
        ]
    return [
        E(cx, cy, rx, ry, 'eyew', 'head'),
        E(cx + look * rx * 0.25, cy + ry * 0.15, rx * 0.75, ry * 0.8, iris, 'head'),
        E(cx + look * rx * 0.3, cy + ry * 0.2, rx * 0.38, ry * 0.5, 'pupil', 'head'),
        X(cx + look * rx * 0.3 - 1, cy - ry * 0.35, 'shine', 'head'),
    ]


class Mon:
    pass


# ---------------------------------------------------------------------------------------------
# KOKOLU: grass gecko with a cracked coconut on its head and a sprout growing out of it
# ---------------------------------------------------------------------------------------------
kokolu = Mon()
kokolu.name = 'Kokolu'
kokolu.palette = [
    (152, 208, 160),                                    # 0 transparent
    (24, 40, 24),                                       # 1 outline
    (104, 184, 72), (56, 128, 48), (160, 224, 104),     # 2-4 body
    (36, 88, 36),                                       # 5 body line
    (248, 236, 176), (216, 192, 120),                   # 6-7 belly
    (168, 112, 64), (112, 68, 36), (208, 156, 96),      # 8-10 coconut
    (176, 224, 64), (104, 160, 32),                     # 11-12 sprout
    (255, 255, 255),                                    # 13 eye white
    (232, 168, 48),                                     # 14 iris
    (240, 120, 120),                                    # 15 cheeks
]
kokolu.shiny = [
    (152, 208, 160), (24, 32, 48),
    (88, 176, 184), (48, 112, 136), (152, 224, 216), (32, 72, 96),
    (248, 236, 176), (216, 192, 120),
    (224, 176, 72), (168, 112, 40), (248, 216, 128),
    (240, 160, 200), (192, 96, 152),
    (255, 255, 255), (200, 72, 72), (240, 120, 120),
]
kokolu.regions = {
    'mark': Region(3, flat=True), 'toe': Region(4, flat=True), 'nutline': Region(9, flat=True), 'vein': Region(12, flat=True),
    'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7),
    'nut': Region(8, 9, 10, 9), 'nutin': Region(6, 7, None, 9), 'leaf': Region(11, 12, None, 12),
    'eyew': Region(13, None, None, 1, flat=True), 'iris': Region(14, flat=True),
    'pupil': Region(1, flat=True), 'shine': Region(13, flat=True), 'line': Region(5, flat=True),
    'cheek': Region(15, flat=True), 'dark': Region(1, flat=True),
}


def kokolu_front(f):
    b = 1 if f else 0      # frame 1: head bobs down, tail up
    p = []
    p += [L([(36, 50), (48, 50), (54, 44), (54, 37), (50, 34)], 5, 'body', 'tail'),
          E(49, 34, 3, 3, 'body', 'tail')]
    p += [E(31, 46, 11, 10, 'body', 'torso'), E(29, 48, 7, 7, 'belly', 'torso')]
    p += [E(23, 56, 6, 3, 'body'), E(38, 56, 6, 3, 'body')]
    p += [E(21, 47, 3, 4, 'body', 'arms'), E(39, 47, 3, 4, 'body', 'arms')]
    p += [E(30, 31, 16, 12, 'body', 'head')]
    # cracked coconut cap with a white rim
    p += [P(half_ell(30, 24, 13, 9) + zigzag(43, 17, 24, 2, 8)[1:], 'nut', 'head')]
    p += [P(zigzag(17, 43, 24, 2, 8) + [(43, 25), (17, 25)], 'nutin', 'head')]
    p += [X(27, 18, 'dark', 'head'), X(33, 19, 'dark', 'head')]
    # sprout
    p += [L([(30, 15), (30, 10)], 2, 'leaf', 'head'),
          P(leaf(30, 11, 20, 6, 3), 'leaf', 'head'), P(leaf(30, 11, 40, 5, 3), 'leaf', 'head')]
    p += eye(23, 32, 4.5, 5) + eye(37, 32, 4.5, 5)
    p += [E(18, 38, 2, 1.5, 'cheek', 'head'), E(42, 38, 2, 1.5, 'cheek', 'head')]
    p += [L([(27, 39), (30, 40), (33, 39)], 1, 'line', 'head')]
    # details: toes, gecko spots, belly scales, coconut fibres, leaf veins, tail band
    for x in (19, 23, 27, 34, 38, 42):
        p += [E(x, 57, 1.2, 1, 'toe')]
    for x, y in ((16, 29), (16, 34), (44, 29), (44, 34)):
        p += [E(x, y, 1.3, 1.3, 'mark', 'head')]
    for y, w in ((45, 4), (48, 5), (51, 4)):
        p += [L([(29 - w, y), (29 + w, y)], 1, 'line', 'torso')]
    for pts in (((21, 21), (23, 20)), ((26, 18), (28, 17)), ((33, 18), (35, 19)), ((38, 21), (40, 22)), ((30, 20), (31, 21))):
        p += [L(pts, 1, 'nutline', 'head')]
    p += [L([(29, 11), (23, 7)], 1, 'vein', 'head'), L([(31, 11), (37, 6)], 1, 'vein', 'head')]
    p += [L([(51, 39), (56, 39)], 1, 'mark', 'tail'), L([(52, 44), (56, 45)], 1, 'mark', 'tail')]
    return p


def kokolu_back(f):
    p = []
    p += [L([(30, 54), (16, 54), (8, 46), (8, 38), (13, 34)], 6, 'body', 'tail'),
          E(14, 34, 3.5, 3.5, 'body', 'tail')]
    p += [E(32, 50, 13, 11, 'body', 'torso')]
    p += [E(23, 60, 6, 3, 'body'), E(42, 60, 6, 3, 'body')]
    p += [E(32, 32, 18, 14, 'body', 'head')]
    p += [P(half_ell(32, 30, 17, 13) + zigzag(49, 15, 30, 2, 10)[1:], 'nut', 'head')]
    p += [X(26, 22, 'dark', 'head'), X(36, 21, 'dark', 'head'), X(40, 25, 'dark', 'head')]
    p += [L([(32, 18), (32, 12)], 2, 'leaf', 'head'),
          P(leaf(32, 13, 20, 7, 3.5), 'leaf', 'head'), P(leaf(32, 13, 44, 6, 3.5), 'leaf', 'head')]
    for x, y in ((24, 44), (40, 44), (32, 48), (27, 54), (38, 55), (20, 50), (45, 50)):
        p += [E(x, y, 1, 1, 'mark', 'torso')]
    for pts in (((20, 26), (22, 25)), ((28, 22), (30, 21)), ((36, 23), (38, 22)), ((44, 27), (46, 28)), ((24, 29), (26, 30))):
        p += [L(pts, 1, 'nutline', 'head')]
    p += [L([(31, 13), (23, 9)], 1, 'vein', 'head'), L([(33, 13), (41, 8)], 1, 'vein', 'head')]
    p += [L([(9, 42), (13, 43)], 1, 'mark', 'tail'), L([(10, 48), (15, 48)], 1, 'mark', 'tail')]
    return p


kokolu.views = {'front': kokolu_front, 'back': kokolu_back}

kokolu.shift = {1: {'head': (0, 1), 'tail': (0, -2), 'arms': (0, 1)}}


# ---------------------------------------------------------------------------------------------
# PALMAGON: grass/dragon, a palm dragon with a crown of palm fronds and coconuts at its throat
# ---------------------------------------------------------------------------------------------
palmagon = Mon()
palmagon.name = 'Palmagon'
palmagon.palette = [
    (152, 208, 160), (24, 36, 28),
    (72, 160, 104), (40, 108, 68), (120, 204, 136), (24, 72, 48),     # 2-5 body
    (224, 184, 120), (168, 124, 72),                                  # 6-7 bark belly
    (152, 96, 48), (100, 60, 28),                                     # 8-9 coconuts
    (144, 212, 56), (84, 152, 32),                                    # 10-11 fronds
    (255, 255, 255), (248, 200, 48),                                  # 12-13 eye
    (240, 236, 208), (208, 64, 72),                                   # 14 claws, 15 mouth
]
palmagon.shiny = [
    (152, 208, 160), (36, 28, 24),
    (216, 152, 72), (160, 100, 40), (240, 196, 120), (104, 60, 24),
    (240, 220, 176), (184, 148, 96),
    (88, 120, 64), (56, 80, 40),
    (232, 104, 64), (176, 56, 40),
    (255, 255, 255), (120, 200, 248),
    (240, 236, 208), (208, 64, 72),
]
palmagon.regions = {
    'mark': Region(3, flat=True), 'hi': Region(4, flat=True), 'tooth': Region(14, flat=True),
    'body': Region(2, 3, 4, 5), 'bark': Region(6, 7, None, 7), 'barkline': Region(7, flat=True),
    'nut': Region(8, 9, None, 9), 'frond': Region(10, 11, None, 11), 'rib': Region(11, flat=True),
    'eyew': Region(12, None, None, 1, flat=True), 'iris': Region(13, flat=True),
    'pupil': Region(1, flat=True), 'shine': Region(12, flat=True), 'claw': Region(14, flat=True),
    'line': Region(5, flat=True), 'mouth': Region(15, flat=True), 'dark': Region(1, flat=True),
}


def frond(x0, y0, x1, y1, w, g='head'):
    return [P(leaf(x0, y0, x1, y1, w), 'frond', g), L([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2)], 1, 'rib', g)]


def palmagon_front(f):
    p = []
    # tail with a frond at its end
    p += [L([(40, 54), (52, 52), (58, 44), (58, 34)], 6, 'body', 'tail')]
    p += frond(58, 36, 52, 22, 4, 'tail') + frond(58, 36, 63, 24, 3, 'tail')
    # legs
    p += [E(24, 54, 6, 7, 'body', 'legs'), E(40, 54, 6, 7, 'body', 'legs')]
    p += [E(22, 61, 6, 2.5, 'body', 'legs'), E(41, 61, 6, 2.5, 'body', 'legs')]
    p += [X(18, 61, 'claw', 'legs'), X(21, 62, 'claw', 'legs'), X(37, 62, 'claw', 'legs'), X(40, 62, 'claw', 'legs')]
    # body with a ringed palm-trunk belly
    p += [E(32, 42, 13, 14, 'body', 'torso'), E(30, 43, 8, 11, 'bark', 'torso')]
    for y, w in ((37, 6), (42, 7), (47, 7), (51, 5)):
        p += [L([(30 - w, y), (30 + w, y)], 1, 'barkline', 'torso')]
    # arms
    p += [L([(20, 36), (15, 42), (17, 46)], 4, 'body', 'arms'), L([(43, 36), (47, 42), (45, 46)], 4, 'body', 'arms')]
    p += [X(15, 47, 'claw', 'arms'), X(17, 48, 'claw', 'arms'), X(45, 48, 'claw', 'arms'), X(47, 47, 'claw', 'arms')]
    # neck, head and snout
    p += [E(31, 27, 7, 8, 'body', 'head')]
    p += [E(30, 18, 11, 8, 'body', 'head'), E(21, 22, 8, 5, 'body', 'head')]
    p += [L([(15, 24), (22, 25), (27, 23)], 1, 'line', 'head'), X(15, 20, 'dark', 'head'), X(18, 20, 'dark', 'head')]
    p += [P([(19, 24), (24, 25), (21, 27)], 'mouth', 'head')]
    # coconuts at the throat
    p += [E(26, 31, 3, 3, 'nut', 'head'), E(33, 32, 3, 3, 'nut', 'head')]
    # crown of fronds
    p += frond(34, 12, 20, 2, 4) + frond(35, 11, 34, -1, 4) + frond(36, 12, 50, 3, 4)
    p += frond(37, 14, 54, 16, 3.5) + frond(33, 13, 16, 10, 3)
    p += eye(27, 17, 3.5, 3, -1) + eye(36, 17, 3, 3, -1)
    p += [L([(24, 13), (30, 15)], 1, 'line', 'head'), L([(34, 15), (39, 13)], 1, 'line', 'head')]
    # details: scales on neck, arms, legs and tail, bark grain, teeth, knee lines, belly shine
    for x, y in ((28, 26), (34, 27), (31, 30), (21, 40), (23, 45), (42, 40), (41, 45), (52, 50), (56, 46), (57, 41), (22, 52), (42, 52)):
        p += [X(x, y, 'mark', 'torso')]
    for x, y in ((27, 39), (33, 44), (28, 49), (32, 40), (26, 45)):
        p += [X(x, y, 'barkline', 'torso')]
    p += [X(20, 25, 'tooth', 'head'), X(23, 25, 'tooth', 'head')]
    p += [L([(20, 55), (24, 53), (28, 55)], 1, 'line', 'legs'), L([(36, 55), (40, 53), (44, 55)], 1, 'line', 'legs')]
    p += [X(17, 19, 'hi', 'head'), X(26, 12, 'hi', 'head')]
    return p


def palmagon_back(f):
    p = []
    p += [L([(32, 58), (16, 58), (6, 50), (5, 38)], 7, 'body', 'tail')]
    p += frond(5, 40, 0, 25, 4.5, 'tail') + frond(5, 40, 13, 26, 4, 'tail')
    p += [E(22, 60, 7, 5, 'body', 'legs'), E(44, 60, 7, 5, 'body', 'legs')]
    p += [E(33, 46, 16, 16, 'body', 'torso')]
    for y in (38, 46, 54):
        p += [L([(26, y), (40, y)], 1, 'line', 'torso')]
    p += [L([(18, 38), (13, 46)], 5, 'body', 'arms'), L([(48, 38), (53, 46)], 5, 'body', 'arms')]
    p += [E(33, 26, 9, 9, 'body', 'head'), E(33, 16, 12, 10, 'body', 'head')]
    p += frond(33, 12, 14, 2, 5) + frond(33, 11, 33, -2, 5) + frond(33, 12, 52, 2, 5)
    p += frond(33, 14, 56, 20, 4) + frond(33, 14, 10, 20, 4)
    # a ridge of small fronds down the spine, scales
    for y in (30, 38, 46, 53):
        p += [P(leaf(33, y + 3, 33, y - 4, 2.2), 'frond', 'torso')]
    for x, y in ((24, 40), (42, 40), (22, 50), (44, 50), (28, 56), (38, 56), (12, 54), (8, 46)):
        p += [X(x, y, 'mark', 'torso')]
    return p


palmagon.views = {'front': palmagon_front, 'back': palmagon_back}
palmagon.shift = {1: {'head': (0, 1), 'arms': (0, 1), 'tail': (1, -1)}}


# ---------------------------------------------------------------------------------------------
# FUNKINI: fire, a lava salamander with ember frills and a glowing tail tip
# ---------------------------------------------------------------------------------------------
funkini = Mon()
funkini.name = 'Funkini'
funkini.palette = [
    (152, 208, 160), (56, 24, 24),
    (232, 104, 56), (184, 64, 40), (248, 160, 104), (128, 40, 32),    # 2-5 body
    (248, 216, 120), (224, 168, 72),                                  # 6-7 belly
    (96, 56, 64),                                                     # 8 basalt spots
    (248, 192, 48), (240, 120, 32),                                   # 9-10 flame
    (255, 248, 208),                                                  # 11 glow
    (255, 255, 255), (72, 40, 32),                                    # 12-13 eye
    (176, 48, 72), (248, 152, 152),                                   # 14 mouth, 15 cheeks
]
funkini.shiny = [
    (152, 208, 160), (32, 24, 48),
    (104, 104, 200), (64, 64, 152), (160, 160, 232), (40, 40, 104),
    (232, 232, 248), (184, 184, 216),
    (48, 40, 72),
    (120, 232, 248), (56, 168, 232),
    (240, 255, 255),
    (255, 255, 255), (40, 32, 72),
    (176, 48, 72), (248, 152, 200),
]
funkini.regions = {
    'toe': Region(4, flat=True), 'band': Region(3, flat=True),
    'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'spot': Region(8, flat=True),
    'flame': Region(9, 10, 11, 10), 'glow': Region(11, 9, None, 9),
    'eyew': Region(12, None, None, 1, flat=True), 'iris': Region(13, flat=True),
    'pupil': Region(1, flat=True), 'shine': Region(12, flat=True), 'mouth': Region(14, flat=True),
    'cheek': Region(15, flat=True), 'line': Region(5, flat=True),
}


def ember(x0, y0, x1, y1, w, g='head'):
    """A flame frill with a bright core."""
    mx, my = x0 + (x1 - x0) * 0.15, y0 + (y1 - y0) * 0.15
    return [P(leaf(x0, y0, x1, y1, w), 'flame', g), P(leaf(mx, my, x0 + (x1 - x0) * 0.7, y0 + (y1 - y0) * 0.7, w * 0.45), 'glow', g)]


def funkini_front(f):
    p = []
    # tail with the glowing tip
    p += [L([(38, 52), (50, 52), (56, 46), (56, 38)], 5, 'body', 'tail')]
    p += [E(56, 33, 4, 5, 'flame', 'tail'), E(56, 34, 2, 3, 'glow', 'tail')]
    p += ember(56, 30, 55, 24, 2, 'tail')
    # body and legs
    p += [E(31, 50, 12, 8, 'body', 'torso'), E(30, 52, 7, 5, 'belly', 'torso')]
    p += [E(23, 59, 5, 3, 'body'), E(39, 59, 5, 3, 'body')]
    p += [E(20, 54, 3, 4, 'body', 'arms'), E(42, 54, 3, 4, 'body', 'arms')]
    p += [X(30, 45, 'spot', 'torso'), X(37, 47, 'spot', 'torso')]
    # ember frills on both sides of the head (axolotl-like)
    for dy, ln in ((-5, 9), (0, 10), (5, 8)):
        p += ember(16, 34 + dy, 16 - ln, 30 + dy * 1.6, 2.2)
        p += ember(44, 34 + dy, 44 + ln, 30 + dy * 1.6, 2.2)
    # big round head
    p += [E(30, 35, 15, 11, 'body', 'head')]
    p += [X(26, 26, 'spot', 'head'), X(27, 26, 'spot', 'head'), X(35, 27, 'spot', 'head'), X(36, 28, 'spot', 'head')]
    p += eye(23, 34, 4, 4.5, 1) + eye(37, 34, 4, 4.5, -1)
    p += [P([(24, 40), (36, 40), (30, 44)], 'mouth', 'head'), L([(22, 40), (38, 40)], 1, 'line', 'head')]
    p += [E(18, 40, 2, 1.5, 'cheek', 'head'), E(42, 40, 2, 1.5, 'cheek', 'head')]
    # details: toes, belly lines, more basalt spots, tail bands
    for x in (19, 23, 27, 35, 39, 43):
        p += [E(x, 60, 1.2, 1, 'toe')]
    for y, w in ((50, 4), (53, 5)):
        p += [L([(30 - w, y), (30 + w, y)], 1, 'line', 'torso')]
    for x, y in ((22, 46), (40, 45), (33, 25), (24, 28), (39, 31)):
        p += [X(x, y, 'spot', 'head' if y < 40 else 'torso')]
    p += [L([(48, 50), (49, 54)], 1, 'band', 'tail'), L([(54, 44), (58, 45)], 1, 'band', 'tail')]
    return p


def funkini_back(f):
    p = []
    p += [L([(30, 58), (14, 58), (7, 50), (7, 40)], 6, 'body', 'tail')]
    p += [E(7, 34, 5, 6, 'flame', 'tail'), E(7, 35, 2.5, 3.5, 'glow', 'tail'), *ember(7, 30, 6, 22, 2.5, 'tail')]
    p += [E(33, 54, 15, 9, 'body', 'torso')]
    p += [E(22, 61, 6, 3, 'body'), E(44, 61, 6, 3, 'body')]
    for dy, ln in ((-6, 11), (0, 12), (6, 10)):
        p += ember(16, 36 + dy, 16 - ln, 31 + dy * 1.6, 2.6)
        p += ember(50, 36 + dy, 50 + ln, 31 + dy * 1.6, 2.6)
    p += [E(33, 37, 18, 13, 'body', 'head')]
    for x, y in ((27, 30), (28, 30), (38, 28), (39, 29), (33, 40), (24, 42), (43, 39), (34, 51), (25, 53), (42, 55)):
        p += [X(x, y, 'spot', 'head' if y < 48 else 'torso')]
    for x in (18, 22, 26, 40, 44, 48):
        p += [E(x, 62, 1.2, 1, 'toe')]
    p += [L([(12, 55), (12, 60)], 1, 'band', 'tail'), L([(5, 46), (9, 47)], 1, 'band', 'tail')]
    return p


funkini.views = {'front': funkini_front, 'back': funkini_back}
funkini.shift = {1: {'head': (0, 1), 'tail': (0, -1), 'arms': (0, 1)}}


# ---------------------------------------------------------------------------------------------
# MAGMAROK: fire/rock, a volcano salamander carrying a basalt shell with a glowing crater
# ---------------------------------------------------------------------------------------------
magmarok = Mon()
magmarok.name = 'Magmarok'
magmarok.palette = [
    (152, 208, 160), (32, 24, 32),
    (208, 80, 48), (152, 48, 32), (240, 136, 88), (104, 32, 24),      # 2-5 body
    (240, 200, 104), (208, 152, 64),                                  # 6-7 belly
    (96, 92, 112), (60, 56, 76), (140, 136, 156),                     # 8-10 basalt
    (248, 152, 32), (255, 232, 112),                                  # 11-12 lava
    (255, 255, 255), (248, 208, 64),                                  # 13-14 eye
    (40, 36, 52),                                                     # 15 basalt line
]
magmarok.shiny = [
    (152, 208, 160), (24, 24, 32),
    (56, 120, 168), (32, 80, 120), (104, 168, 208), (24, 48, 80),
    (232, 232, 216), (192, 192, 168),
    (232, 228, 236), (176, 172, 188), (255, 255, 255),
    (64, 200, 232), (200, 248, 255),
    (255, 255, 255), (248, 120, 64),
    (120, 116, 136),
]
magmarok.regions = {
    'speck': Region(10, flat=True), 'smoke': Region(10, 8, 13, 8), 'bellyline': Region(7, flat=True),
    'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7),
    'rock': Region(8, 9, 10, 15), 'rockline': Region(15, flat=True),
    'lava': Region(11, None, None, 11, flat=True), 'glow': Region(12, flat=True),
    'eyew': Region(13, None, None, 1, flat=True), 'iris': Region(14, flat=True),
    'pupil': Region(1, flat=True), 'shine': Region(13, flat=True), 'line': Region(5, flat=True),
    'dark': Region(1, flat=True), 'claw': Region(6, flat=True),
}


def magmarok_front(f):
    p = []
    # tail behind on the right
    p += [L([(46, 56), (56, 56), (62, 50)], 6, 'body', 'tail'), P([(58, 47), (63, 44), (63, 52)], 'rock', 'tail')]
    # back legs
    p += [E(48, 57, 7, 6, 'body', 'legs')]
    # the volcano shell
    p += [P([(18, 52), (24, 28), (30, 18), (44, 16), (52, 26), (60, 50)], 'rock', 'shell')]
    p += [P([(28, 21), (32, 15), (42, 14), (46, 20), (40, 23), (32, 23)], 'lava', 'shell'),
          E(37, 18, 5, 2.5, 'glow', 'shell')]
    for pts in (((30, 24), (33, 31), (29, 37)), ((46, 22), (44, 30), (50, 38), (48, 44)),
                ((38, 25), (38, 34))):
        p += [L(pts, 1, 'lava', 'shell')]
    for pts in (((22, 40), (32, 42), (44, 40), (56, 44)), ((26, 32), (36, 33), (52, 32))):
        p += [L(pts, 1, 'rockline', 'shell')]
    # body under the shell, front legs
    p += [E(36, 52, 18, 7, 'body', 'torso')]
    p += [E(30, 58, 6, 5, 'body', 'legs'), E(44, 58, 5, 5, 'body', 'legs')]
    p += [X(26, 62, 'claw', 'legs'), X(29, 62, 'claw', 'legs'), X(32, 62, 'claw', 'legs'),
          X(41, 62, 'claw', 'legs'), X(44, 62, 'claw', 'legs')]
    # head with rocky brow
    p += [E(19, 46, 13, 10, 'body', 'head'), E(17, 52, 9, 4, 'belly', 'head')]
    p += [P([(8, 39), (14, 34), (24, 34), (30, 38), (20, 40)], 'rock', 'head')]
    p += [L([(6, 50), (14, 52), (22, 51)], 1, 'line', 'head'), X(7, 46, 'dark', 'head'), X(10, 46, 'dark', 'head')]
    p += eye(15, 43, 3, 2.5, -1) + eye(24, 43, 3, 2.5, -1)
    # details: rock speckles, glowing drips at the cracks, bubbling lava in the crater, belly plates, brow cracks
    for x, y in ((26, 30), (34, 28), (42, 27), (48, 33), (24, 44), (30, 47), (40, 45), (50, 46), (55, 47), (36, 38), (44, 36), (28, 39)):
        p += [X(x, y, 'speck', 'shell')]
    p += [E(29, 38, 1.2, 1.5, 'lava', 'shell'), E(48, 45, 1.2, 1.5, 'lava', 'shell'), E(38, 35, 1, 1.4, 'lava', 'shell')]
    p += [X(33, 17, 'glow', 'shell'), X(41, 18, 'glow', 'shell'), L([(31, 20), (35, 21)], 1, 'glow', 'shell')]   # bubbling lava
    for x in (12, 17, 22):
        p += [L([(x, 50), (x + 1, 54)], 1, 'bellyline', 'head')]
    p += [L([(14, 36), (16, 38)], 1, 'rockline', 'head'), L([(22, 35), (21, 38)], 1, 'rockline', 'head')]
    p += [X(12, 40, 'speck', 'head'), X(26, 37, 'speck', 'head')]
    return p


def magmarok_back(f):
    p = []
    p += [L([(20, 58), (8, 58), (2, 50)], 7, 'body', 'tail'), P([(5, 46), (0, 42), (0, 52)], 'rock', 'tail')]
    p += [E(32, 56, 24, 8, 'body', 'torso')]
    p += [E(14, 60, 7, 4, 'body', 'legs'), E(50, 60, 7, 4, 'body', 'legs')]
    p += [P([(6, 56), (14, 26), (24, 10), (42, 8), (52, 22), (60, 56)], 'rock', 'shell')]
    p += [P([(22, 13), (26, 6), (40, 5), (46, 12), (38, 16), (28, 16)], 'lava', 'shell'),
          E(34, 10, 7, 3, 'glow', 'shell')]
    for pts in (((24, 18), (28, 28), (22, 38), (26, 48)), ((44, 16), (40, 26), (48, 36), (44, 50)),
                ((34, 18), (35, 30), (32, 40))):
        p += [L(pts, 1, 'lava', 'shell')]
    for pts in (((10, 42), (24, 44), (40, 42), (56, 46)), ((14, 30), (30, 31), (50, 29))):
        p += [L(pts, 1, 'rockline', 'shell')]
    for x, y in ((18, 30), (28, 24), (40, 22), (50, 30), (14, 46), (24, 50), (36, 48), (48, 52), (30, 36), (42, 38), (54, 44), (20, 38)):
        p += [X(x, y, 'speck', 'shell')]
    p += [E(26, 48, 1.4, 1.8, 'lava', 'shell'), E(44, 50, 1.4, 1.8, 'lava', 'shell'), E(32, 40, 1.2, 1.6, 'lava', 'shell')]
    p += [X(28, 10, 'glow', 'shell'), X(40, 11, 'glow', 'shell'), L([(26, 13), (31, 14)], 1, 'glow', 'shell')]
    return p


magmarok.views = {'front': magmarok_front, 'back': magmarok_back}
magmarok.shift = {1: {'head': (0, 1), 'shell': (0, 1), 'tail': (0, -1)}}


# ---------------------------------------------------------------------------------------------
# MUSCHLI: water, an otter pup wearing a scallop shell as a helmet
# ---------------------------------------------------------------------------------------------
muschli = Mon()
muschli.name = 'Muschli'
muschli.palette = [
    (152, 208, 160), (40, 32, 40),
    (176, 120, 80), (128, 80, 48), (216, 168, 120), (88, 52, 32),     # 2-5 fur
    (248, 236, 208), (216, 192, 152),                                 # 6-7 cream
    (200, 224, 248), (128, 168, 224), (248, 252, 255), (72, 104, 168),  # 8-11 shell
    (255, 255, 255), (40, 56, 104),                                   # 12-13 eye
    (232, 128, 144), (96, 160, 232),                                  # 14 nose/cheek, 15 water
]
muschli.shiny = [
    (152, 208, 160), (40, 32, 40),
    (232, 200, 120), (184, 144, 72), (248, 232, 176), (128, 92, 40),
    (248, 236, 208), (216, 192, 152),
    (248, 192, 208), (224, 128, 160), (255, 236, 240), (160, 64, 104),
    (255, 255, 255), (40, 56, 104),
    (232, 128, 144), (96, 160, 232),
]
muschli.regions = {
    'rimhi': Region(10, flat=True), 'pad': Region(14, flat=True), 'stripe': Region(3, flat=True), 'tuft': Region(4, flat=True),
    'fur': Region(2, 3, 4, 5), 'cream': Region(6, 7, None, 7), 'shell': Region(8, 9, 10, 11),
    'ridge': Region(9, flat=True), 'eyew': Region(12, None, None, 1, flat=True),
    'iris': Region(13, flat=True), 'pupil': Region(1, flat=True), 'shine': Region(12, flat=True),
    'nose': Region(1, flat=True), 'cheek': Region(14, flat=True), 'line': Region(5, flat=True),
    'water': Region(15, flat=True),
}


def scallop(cx, top, rx, ry, g='head', ridges=5):
    p = [P(half_ell(cx, top + ry, rx, ry) + [(cx + rx, top + ry + 2), (cx - rx, top + ry + 2)], 'shell', g)]
    for i in range(1, ridges):
        a = math.pi * i / ridges
        p += [L([(cx, top + ry + 1), (cx - rx * 0.85 * math.cos(a), top + ry - ry * 0.85 * math.sin(a))], 1, 'ridge', g)]
    p += [E(cx, top + ry + 2, 4, 2.5, 'shell', g)]      # the hinge
    return p


def muschli_front(f):
    p = []
    # flat tail behind on the right
    p += [P([(38, 54), (52, 48), (58, 40), (56, 50), (44, 58)], 'fur', 'tail')]
    # body
    p += [E(30, 48, 12, 11, 'fur', 'torso'), E(30, 50, 8, 8, 'cream', 'torso')]
    p += [E(22, 58, 6, 3, 'fur'), E(38, 58, 6, 3, 'fur')]
    p += [E(19, 46, 3, 5, 'fur', 'arms'), E(41, 46, 3, 5, 'fur', 'arms')]
    # head
    p += [E(30, 31, 14, 11, 'fur', 'head'), E(30, 36, 8, 5, 'cream', 'head')]
    p += [E(18, 26, 3, 3, 'fur', 'head'), E(42, 26, 3, 3, 'fur', 'head')]
    p += scallop(30, 13, 15, 9)
    p += eye(24, 31, 3, 3.5, 0) + eye(36, 31, 3, 3.5, 0)
    p += [E(30, 35, 2, 1.5, 'nose', 'head'), L([(28, 38), (30, 39), (32, 38)], 1, 'line', 'head')]
    p += [X(23, 37, 'line', 'head'), X(21, 36, 'line', 'head'), X(37, 37, 'line', 'head'), X(39, 36, 'line', 'head')]
    p += [E(19, 35, 2, 1.5, 'cheek', 'head'), E(41, 35, 2, 1.5, 'cheek', 'head')]
    # details: whiskers, paw pads, scalloped shell rim, tail stripes, chest fluff, ear insides
    p += [L([(20, 37), (14, 36)], 1, 'line', 'head'), L([(20, 39), (14, 40)], 1, 'line', 'head'),
          L([(40, 37), (46, 36)], 1, 'line', 'head'), L([(40, 39), (46, 40)], 1, 'line', 'head')]
    for x in (20, 24, 36, 40):
        p += [X(x, 59, 'pad')]
    p += [L(zigzag(16, 44, 21, 1.5, 14), 1, 'rimhi', 'head')]
    p += [L([(46, 52), (49, 55)], 1, 'stripe', 'tail'), L([(51, 47), (54, 50)], 1, 'stripe', 'tail')]
    p += [L([(26, 43), (28, 45), (30, 43), (32, 45), (34, 43)], 1, 'cream', 'torso')]
    p += [X(18, 26, 'pad', 'head'), X(42, 26, 'pad', 'head')]
    p += [X(22, 50, 'tuft', 'torso'), X(39, 49, 'tuft', 'torso')]
    return p


def muschli_back(f):
    p = []
    p += [P([(28, 58), (12, 52), (4, 42), (8, 54), (20, 62)], 'fur', 'tail')]
    p += [E(33, 52, 15, 12, 'fur', 'torso')]
    p += [E(22, 62, 6, 3, 'fur'), E(44, 62, 6, 3, 'fur')]
    p += [E(33, 33, 17, 13, 'fur', 'head')]
    p += [E(17, 28, 4, 4, 'fur', 'head'), E(49, 28, 4, 4, 'fur', 'head')]
    p += scallop(33, 12, 19, 13, ridges=6)
    p += [L(zigzag(15, 51, 25, 1.5, 18), 1, 'rimhi', 'head')]
    p += [L([(12, 54), (9, 51)], 1, 'stripe', 'tail'), L([(18, 58), (14, 56)], 1, 'stripe', 'tail')]
    p += [X(17, 28, 'pad', 'head'), X(49, 28, 'pad', 'head')]
    for x, y in ((24, 46), (40, 46), (30, 56), (36, 50)):
        p += [X(x, y, 'tuft', 'torso')]
    return p


muschli.views = {'front': muschli_front, 'back': muschli_back}
muschli.shift = {1: {'head': (0, 1), 'arms': (0, -1), 'tail': (1, 0)}}


# ---------------------------------------------------------------------------------------------
# KORALLON: water/fairy, a seal with coral growing like a crown and on its back
# ---------------------------------------------------------------------------------------------
korallon = Mon()
korallon.name = 'Korallon'
korallon.palette = [
    (152, 208, 160), (40, 40, 72),
    (176, 216, 240), (120, 164, 208), (232, 244, 255), (72, 104, 160),  # 2-5 body
    (255, 255, 255), (208, 224, 240),                                 # 6-7 belly
    (248, 128, 160), (200, 72, 120), (255, 192, 208), (144, 40, 88),  # 8-11 coral
    (64, 56, 120),                                                    # 12 iris
    (136, 224, 216), (248, 232, 176),                                 # 13 foam, 14 pearl
    (240, 160, 184),                                                  # 15 cheeks
]
korallon.shiny = [
    (152, 208, 160), (40, 40, 56),
    (200, 200, 216), (144, 144, 168), (240, 240, 248), (88, 88, 112),
    (255, 255, 255), (216, 216, 232),
    (120, 216, 248), (64, 152, 216), (200, 240, 255), (32, 88, 152),
    (112, 48, 104),
    (248, 200, 232), (248, 232, 176),
    (240, 160, 184),
]
korallon.regions = {
    'spot': Region(3, flat=True), 'tip': Region(10, flat=True), 'flipline': Region(5, flat=True),
    'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'coral': Region(8, 9, 10, 11),
    'eyew': Region(6, None, None, 1, flat=True), 'iris': Region(12, flat=True),
    'pupil': Region(1, flat=True), 'shine': Region(6, flat=True), 'line': Region(5, flat=True),
    'nose': Region(1, flat=True), 'pearl': Region(14, 7, None, 7), 'cheek': Region(15, flat=True),
    'foam': Region(13, flat=True),
}


def coral(x, y, pts, w, g='head'):
    """A coral branch: pts are offsets from (x, y)."""
    return [L([(x + a, y + b) for a, b in pts], w, 'coral', g)]


def korallon_front(f):
    p = []
    # tail flippers behind
    p += [P([(40, 58), (56, 54), (62, 48), (60, 58), (50, 62)], 'body', 'tail')]
    # coral growing on the back, peeking out behind the shoulder
    p += coral(42, 42, [(0, 0), (6, -8), (12, -10)], 3, 'torso') + coral(42, 42, [(6, -8), (7, -15)], 2, 'torso')
    # body (seal, upright)
    p += [E(32, 48, 16, 13, 'body', 'torso'), E(30, 51, 10, 10, 'belly', 'torso')]
    p += [E(30, 46, 3, 3, 'pearl', 'torso')]
    # flippers
    p += [P([(18, 44), (8, 54), (12, 56), (22, 50)], 'body', 'arms'), P([(44, 46), (54, 56), (50, 58), (40, 52)], 'body', 'arms')]
    # head
    p += [E(30, 30, 13, 11, 'body', 'head'), E(30, 35, 7, 4, 'belly', 'head')]
    # coral crown
    p += coral(23, 21, [(0, 0), (-4, -7), (-9, -10)], 3) + coral(23, 21, [(-4, -7), (-3, -14)], 2)
    p += coral(23, 21, [(-9, -10), (-13, -9)], 2)
    p += coral(37, 21, [(0, 0), (4, -7), (9, -10)], 3) + coral(37, 21, [(4, -7), (3, -14)], 2)
    p += coral(37, 21, [(9, -10), (13, -9)], 2)
    p += eye(24, 29, 3.5, 4, 0) + eye(36, 29, 3.5, 4, 0)
    p += [E(30, 34, 2, 1.5, 'nose', 'head'), L([(28, 37), (30, 38), (32, 37)], 1, 'line', 'head')]
    p += [E(20, 34, 2, 1.5, 'cheek', 'head'), E(40, 34, 2, 1.5, 'cheek', 'head')]
    # details: seal spots, light coral tips, whiskers, flipper lines
    for x, y in ((27, 23), (33, 23), (21, 37), (39, 37), (43, 45), (45, 52), (40, 58)):
        p += [E(x, y, 1.6, 1.4, 'spot', 'torso' if y > 38 else 'head')]
    for x, y in ((14, 11), (20, 7), (10, 12), (46, 11), (40, 7), (50, 12), (54, 32), (49, 27)):
        p += [E(x, y, 1.5, 1.5, 'tip', 'head' if y < 20 else 'torso')]
    p += [L([(24, 35), (18, 36)], 1, 'line', 'head'), L([(36, 35), (42, 36)], 1, 'line', 'head')]
    p += [L([(13, 52), (17, 49)], 1, 'flipline', 'arms'), L([(49, 54), (46, 51)], 1, 'flipline', 'arms')]
    return p


def korallon_back(f):
    p = []
    p += [P([(24, 58), (8, 54), (2, 46), (4, 58), (14, 63)], 'body', 'tail')]
    p += [E(34, 50, 19, 13, 'body', 'torso')]
    p += [P([(18, 46), (6, 56), (10, 58), (22, 52)], 'body', 'arms'), P([(50, 46), (62, 56), (58, 58), (46, 52)], 'body', 'arms')]
    p += coral(26, 48, [(0, 0), (-3, -7), (-7, -9)], 3, 'torso') + coral(26, 48, [(-3, -7), (-2, -12)], 2, 'torso')
    p += coral(42, 50, [(0, 0), (4, -7), (8, -8)], 3, 'torso') + coral(42, 50, [(4, -7), (4, -12)], 2, 'torso')
    p += [E(34, 30, 15, 12, 'body', 'head')]
    p += coral(26, 21, [(0, 0), (-5, -8), (-11, -11)], 3.5) + coral(26, 21, [(-5, -8), (-4, -16)], 2.5)
    p += coral(42, 21, [(0, 0), (5, -8), (11, -11)], 3.5) + coral(42, 21, [(5, -8), (4, -16)], 2.5)
    for x, y in ((22, 26), (44, 25), (30, 34), (40, 36), (22, 44), (46, 44), (34, 56), (26, 58), (42, 58), (16, 52), (52, 52)):
        p += [E(x, y, 1.6, 1.4, 'spot', 'torso' if y > 40 else 'head')]
    for x, y in ((15, 10), (22, 5), (53, 10), (46, 5), (19, 39), (24, 36), (50, 42), (46, 38)):
        p += [E(x, y, 1.5, 1.5, 'tip', 'head' if y < 20 else 'torso')]
    return p


korallon.views = {'front': korallon_front, 'back': korallon_back}
korallon.shift = {1: {'head': (0, 1), 'arms': (0, -1), 'tail': (1, 0)}}



# ---------------------------------------------------------------------------------------------
# side views (facing left) for the overworld walking frames; 'legf'/'legb' swap on frame 1
# ---------------------------------------------------------------------------------------------
WALK = {1: {'legf': (3, -1), 'legb': (-3, -1), 'head': (0, 1)}}


def kokolu_side(f):
    p = [L([(40, 50), (52, 50), (58, 42), (56, 34), (51, 34)], 5, 'body', 'tail')]
    p += [E(28, 57, 6, 4, 'body', 'legb'), E(42, 57, 6, 4, 'body', 'legb')]
    p += [E(36, 47, 13, 10, 'body', 'torso'), E(33, 50, 6, 6, 'belly', 'torso')]
    p += [E(23, 57, 6, 4, 'body', 'legf'), E(38, 57, 6, 4, 'body', 'legf')]
    p += [E(26, 31, 16, 12, 'body', 'head')]
    p += [P(half_ell(28, 24, 13, 9) + zigzag(41, 15, 24, 2, 8)[1:], 'nut', 'head')]
    p += [L([(28, 15), (28, 10)], 3, 'leaf', 'head'),
          P(leaf(28, 11, 17, 5, 4), 'leaf', 'head'), P(leaf(28, 11, 39, 5, 4), 'leaf', 'head')]
    p += eye(18, 32, 4.5, 5, -1)
    p += [E(14, 38, 2, 1.5, 'cheek', 'head'), L([(11, 38), (17, 39)], 1, 'line', 'head')]
    return p


def palmagon_side(f):
    p = [L([(40, 54), (54, 52), (60, 42), (60, 34)], 6, 'body', 'tail')]
    p += frond(60, 36, 54, 22, 4, 'tail') + frond(60, 36, 64, 24, 3, 'tail')
    p += [E(38, 56, 7, 7, 'body', 'legb'), E(26, 56, 7, 7, 'body', 'legf')]
    p += [E(34, 42, 12, 14, 'body', 'torso'), E(28, 44, 6, 10, 'bark', 'torso')]
    p += [L([(24, 36), (18, 44)], 5, 'body', 'legf')]
    p += [E(28, 18, 11, 8, 'body', 'head'), E(17, 22, 9, 5, 'body', 'head')]
    p += [E(23, 31, 4, 4, 'nut', 'head')]
    p += frond(32, 12, 18, 2, 4) + frond(33, 11, 32, -1, 4) + frond(34, 12, 48, 3, 4) + frond(35, 14, 52, 17, 3.5)
    p += eye(24, 16, 3.5, 3.5, -1) + [L([(9, 24), (20, 25)], 1, 'line', 'head')]
    return p


def funkini_side(f):
    p = [L([(42, 52), (52, 50), (58, 42), (58, 36)], 5, 'body', 'tail')]
    p += [E(58, 32, 4, 5, 'flame', 'tail'), E(58, 33, 2, 3, 'glow', 'tail')]
    p += [E(38, 58, 5, 4, 'body', 'legb'), E(24, 58, 5, 4, 'body', 'legb')]
    p += [E(34, 51, 13, 8, 'body', 'torso'), E(30, 54, 7, 4, 'belly', 'torso')]
    p += [E(42, 59, 5, 4, 'body', 'legf'), E(28, 59, 5, 4, 'body', 'legf')]
    for dy, ln in ((-5, 9), (0, 11), (5, 8)):
        p += ember(34, 34 + dy, 34 + ln, 30 + dy * 1.6, 2.4)
    p += [E(24, 37, 15, 11, 'body', 'head')]
    p += eye(17, 35, 4, 4.5, -1)
    p += [L([(10, 42), (20, 42)], 1, 'line', 'head'), E(22, 42, 2, 1.5, 'cheek', 'head')]
    return p


def magmarok_side(f):
    p = magmarok_front(f)
    return [q for q in p if not (q[0] == 'ell' and q[1][:2] == (24, 43))]


def muschli_side(f):
    p = [P([(40, 54), (54, 50), (62, 44), (60, 52), (46, 60)], 'fur', 'tail')]
    p += [E(38, 59, 5, 3, 'fur', 'legb'), E(26, 59, 5, 3, 'fur', 'legb')]
    p += [E(34, 49, 12, 11, 'fur', 'torso'), E(29, 51, 6, 8, 'cream', 'torso')]
    p += [E(30, 59, 5, 3, 'fur', 'legf'), E(22, 46, 3, 5, 'fur', 'legf')]
    p += [E(28, 31, 14, 11, 'fur', 'head'), E(20, 36, 7, 5, 'cream', 'head')]
    p += [E(38, 26, 3, 3, 'fur', 'head')]
    p += scallop(29, 13, 15, 9)
    p += eye(21, 31, 3, 3.5, -1)
    p += [E(14, 35, 2, 1.5, 'nose', 'head'), L([(15, 38), (19, 39)], 1, 'line', 'head')]
    return p


def korallon_side(f):
    p = [P([(42, 56), (56, 54), (62, 46), (62, 58), (50, 62)], 'body', 'tail')]
    p += coral(40, 42, [(0, 0), (6, -8), (12, -10)], 3, 'torso')
    p += [E(36, 49, 16, 13, 'body', 'torso'), E(28, 53, 9, 9, 'belly', 'torso')]
    p += [P([(26, 46), (16, 58), (22, 60), (32, 52)], 'body', 'legf')]
    p += [E(24, 30, 13, 11, 'body', 'head'), E(16, 35, 6, 4, 'belly', 'head')]
    p += coral(26, 21, [(0, 0), (2, -8), (8, -11)], 3) + coral(26, 21, [(2, -8), (-1, -14)], 2)
    p += eye(17, 28, 3.5, 4, -1)
    p += [E(11, 33, 2, 1.5, 'nose', 'head'), E(20, 34, 2, 1.5, 'cheek', 'head')]
    return p


for _m, _f in ((kokolu, kokolu_side), (palmagon, palmagon_side), (funkini, funkini_side),
               (magmarok, magmarok_side), (muschli, muschli_side), (korallon, korallon_side)):
    _m.views['side'] = _f

kokolu.battle_scale = funkini.battle_scale = muschli.battle_scale = 0.8

MONS = [kokolu, palmagon, funkini, magmarok, muschli, korallon]
