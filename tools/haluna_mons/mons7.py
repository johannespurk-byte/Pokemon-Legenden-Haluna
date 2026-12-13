"""Ten new evolutions for Pokémon that had none (read by draw.py and gen_species.py).

LAPRARCHE (Lapras)      MAESTRARA (Chatot)      VENUSCHLUND (Carnivine)  KARNEVALERO (Maractus)
VULKATUNATOR (Turtonator) KOALOMPUS (Komala)    TIKIUTAN (Oranguru)      KURELANI (Comfey)
MAMORIFF (Alomomola)    MORUDALAS (Dhelmise)
Pokémon with a Mega Evolution are left out on purpose: they keep their Mega as the last stage.
Each one keeps the colours and the idea of its first stage. Same rules as mons.py ... mons6.py.
"""
import math
from engine import Region, E, P, L, X, mirror
from mons3 import mk as _mk


class Shift(dict):
    """Feathers and leaves have the group (name, number), so each one gets its own outline; they move with name."""
    def get(self, g, default=None):
        return dict.get(self, g[0] if isinstance(g, tuple) else g, default)


def extent(prims):
    xs, ys = [], []
    for kind, d, _, _ in prims:
        if kind == 'ell':
            xs += [d[0] - d[2], d[0] + d[2]]
            ys += [d[1] - d[3], d[1] + d[3]]
        elif kind == 'px':
            xs.append(d[0])
            ys.append(d[1])
        else:
            pts, w = (d, 0) if kind == 'poly' else (d[0], d[1] / 2)
            xs += [x + s for x, _ in pts for s in (-w, w)]
            ys += [y + s for _, y in pts for s in (-w, w)]
    return min(xs), min(ys), max(xs), max(ys)


def fitted(view, shift, cut):
    """Scales a view so that nothing is cut off at the edges (cut: the back pictures may go on below the bottom)."""
    boxes = [extent(view(f)) for f in (0, 1)]
    x0, y0, x1, y1 = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    y1 = 63 if cut else y1
    k = min(1.0, 61.5 / (x1 - x0), 61.5 / (y1 - y0))
    cx = (x0 + x1) / 2

    def f2(f):
        out = []
        for kind, d, reg, g in view(f):
            def q(x, y): return 31.8 + (x - cx) * k, (64 if cut else 62.6) + (y - y1) * k
            if kind == 'ell':
                d = (*q(d[0], d[1]), d[2] * k, d[3] * k)
            elif kind == 'poly':
                d = tuple(q(x, y) for x, y in d)
            elif kind == 'line':
                d = (tuple(q(x, y) for x, y in d[0]), d[1])
            else:
                d = q(*d)
            out.append((kind, d, reg, g))
        return out
    return f2


def mk(name, pal, shiny, regions, front, back, shift):
    m = _mk(name, pal, shiny, {'line': Region(5, flat=True), **regions}, fitted(front, shift, False), fitted(back, shift, True), Shift(shift))
    return m


_count = [0]


def sym(prims, axis=31.5):
    return prims + mirror(prims, axis)


def spline(pts, closed, n=6):
    out = []
    k = len(pts)
    for i in range(k if closed else k - 1):
        p = [pts[(i + j) % k] if closed else pts[max(0, min(k - 1, i + j))] for j in (-1, 0, 1, 2)]
        for s in range(n):
            t = s / n
            out.append(tuple(0.5 * (2 * p[1][c] + (p[2][c] - p[0][c]) * t + (2 * p[0][c] - 5 * p[1][c] + 4 * p[2][c] - p[3][c]) * t * t
                                    + (3 * p[1][c] - p[0][c] - 3 * p[2][c] + p[3][c]) * t ** 3) for c in range(len(pts[0]))))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def O(pts, reg, g=None):
    """smooth closed shape"""
    return P(spline(pts, True), reg, g)


def T(pts, reg, g=None):
    """tapered tube through points (x, y, half width)"""
    s = spline(pts, False)
    a, b = [], []
    for i, (x, y, w) in enumerate(s):
        x0, y0, _ = s[max(0, i - 1)]
        x1, y1, _ = s[min(len(s) - 1, i + 1)]
        ln = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / ln * w, (x1 - x0) / ln * w
        a.append((x + nx, y + ny))
        b.append((x - nx, y - ny))
    return P(a + b[::-1], reg, g)


def D(x0, y0, x1, y1, w, reg, g=None, bend=0.0):
    """feather / leaf: pointed, widest behind the middle, may be bent"""
    _count[0] += 1
    g = (g, _count[0])
    mx, my = (x0 + x1) / 2 - (y1 - y0) * bend, (y0 + y1) / 2 + (x1 - x0) * bend
    return T([(x0, y0, w * 0.45), (mx, my, w), ((mx + x1) / 2 + (x1 - mx) * 0.1, (my + y1) / 2 + (y1 - my) * 0.1, w * 0.8), (x1, y1, 0.2)], reg, g)


def flower(x, y, r, reg, core, g, n=5, a0=-90):
    p = []
    for k in range(n):
        a = math.radians(a0 + k * 360 / n)
        p.append(E(x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62, r * 0.5, r * 0.5, reg, g))
    return p + [E(x, y, max(1.0, r * 0.3), max(1.0, r * 0.3), core, g)]


def around(cx, cy, rx, ry, deg):
    a = math.radians(deg)
    return cx + math.cos(a) * rx, cy + math.sin(a) * ry


def palm(x0, y0, x1, y1, r, trunk, green, g, w=1.5):
    p = [T([(x0, y0, w * 1.2), ((x0 + x1) / 2 + (x1 - x0) * 0.2, (y0 + y1) / 2, w), (x1, y1, w * 0.8)], trunk, g)]
    for dx, dy, b in ((-1, 0.45, -0.25), (1, 0.45, 0.25), (-0.95, -0.25, -0.2), (0.95, -0.25, 0.2), (0.1, -0.8, 0.1)):
        p.append(D(x1, y1, x1 + dx * r, y1 + dy * r, r * 0.22, green, g, b))
    return p


# ------------------------------------------------------------------ LAPRARCHE  water/ice
ARK_REG = {'body': Region(2, 3, 4, 5), 'belly': Region(6, 7, None, 7), 'rock': Region(8, 9, 15, 9), 'green': Region(10, 11, None, 11),
           'ice': Region(12, 4, 13, 2), 'wood': Region(9, 5, 8, 5), 'sand': Region(15, 8, None, 8), 'spot': Region(3, flat=True, detail=True)}


def ark_isle(cx, y, t, s=1.0, g='isle'):
    def q(dx, dy): return cx + dx * s, y + dy * s
    p = [P([q(-9, 0), q(-5, -13), q(-1, -10), q(3, -25), q(8, -12), q(11, -14), q(15, 0)], 'ice', g),
         P([q(3, -25), q(5, -16), q(2, -9), q(8, 0), q(15, 0), q(11, -14), q(8, -12)], 'ice', 'isle2')]
    p += palm(*q(-9, 0), *q(-15 - t, -15), 9 * s, 'wood', 'green', g)
    p += [O([q(-19, 2), q(-14, -4), q(-4, -5), q(8, -4), q(17, -3), q(20, 3), q(10, 7), q(-10, 7)], 'rock', g)]
    for dx, r in ((-13, 3.5), (-6, 4), (10, 4), (16, 3)):
        p += [E(*q(dx, -4), r * s, r * 0.8 * s, 'green', g)]
    return p


def laprarche_front(f):
    t = 1 if f else 0
    p = [O([(50, 48), (58, 44), (63, 38 - t), (62, 47), (56, 54), (48, 55)], 'body', 'tail')]
    p += [O([(36, 54), (46, 54), (60, 59 - t), (62, 63), (50, 62), (38, 60)], 'body', 'finb')]
    p += ark_isle(41, 43, t)
    p += [O([(11, 51), (17, 45), (28, 44), (40, 46), (52, 45), (58, 50), (52, 58), (36, 62), (20, 61), (12, 57)], 'body', 'torso')]
    p += [O([(11, 52), (16, 50), (22, 55), (34, 59), (26, 62), (15, 60)], 'belly', 'torso')]
    # neck and head
    p += [T([(21, 54, 8.5), (16, 42, 7), (15, 31, 5.5), (19, 19, 5.5), (19, 14, 5)], 'body', 'neck')]
    p += [T([(16, 55, 5), (11.5, 43, 4), (11.5, 32, 2.6), (14, 23, 1.5)], 'belly', 'neck')]
    p += [D(23, 13, 32, 8, 2.6, 'body', 'head', -.2), D(24, 17, 32, 17, 2.4, 'body', 'head', -.15)]
    p += [D(17, 8, 20, -3, 2.6, 'ice', 'head', .1), D(21, 9, 28, 0, 2.2, 'ice', 'head', .1)]
    p += [O([(5, 16), (9, 11), (15, 6), (22, 7), (26, 13), (23, 19), (16, 21), (8, 21), (4, 19)], 'body', 'head')]
    p += [E(15, 13, 2, 2.8, 'eyew', 'head'), E(14.5, 13.5, 1.6, 2.4, 'iris', 'head'), X(14, 12, 'shine', 'head')]
    p += [L([(5, 18), (11, 18.5), (15, 17)], 1, 'line', 'head'), X(7, 14, 'line', 'head')]
    p += [E(24, 34, 1.6, 2, 'spot', 'neck'), E(19, 29, 1.3, 1.8, 'spot', 'neck'), E(40, 52, 2.5, 1.6, 'spot', 'torso'), E(48, 51, 2, 1.4, 'spot', 'torso')]
    # great flipper in front
    p += [O([(20, 53), (28, 53), (27, 59), (16, 63 - t), (4, 63 - 2 * t), (2, 61 - 2 * t), (12, 58)], 'body', 'fin')]
    return p


def laprarche_back(f):
    t = 1 if f else 0
    p = [T([(30, 62, 11), (37, 46, 8.5), (40, 32, 7), (38, 20, 6.5)], 'body', 'neck')]
    p += [D(40, 10, 37, -2, 3, 'ice', 'head', .1), D(35, 12, 27, 2, 2.8, 'ice', 'head', .1)]
    p += [D(34, 16, 23, 13, 3, 'body', 'head', .15), D(33, 20, 24, 22, 2.8, 'body', 'head', .1)]
    p += [O([(54, 18), (49, 12), (42, 7), (34, 9), (30, 16), (33, 24), (41, 26), (51, 25), (55, 22)], 'body', 'head')]
    p += [E(46, 16, 1.8, 2.6, 'iris', 'head'), X(47, 15, 'shine', 'head')]
    p += [E(38, 38, 2, 2.6, 'spot', 'neck'), E(43, 33, 1.6, 2.2, 'spot', 'neck')]
    p += ark_isle(24, 52, t, 1.15)
    p += [O([(0, 60), (8, 54), (24, 56), (42, 55), (52, 59), (58, 66), (0, 66)], 'body', 'torso')]
    return p


ARK_PAL = [(16, 32, 56), (64, 152, 208), (40, 104, 168), (136, 208, 240), (24, 64, 112), (248, 232, 184), (216, 184, 128), (152, 144, 136),
           (104, 88, 88), (88, 176, 72), (40, 120, 64), (192, 240, 248), (255, 255, 255), (72, 40, 32), (200, 192, 176)]
ARK_SHINY = [(40, 16, 56), (152, 96, 200), (104, 56, 152), (208, 160, 240), (64, 32, 104), (255, 240, 216), (224, 184, 176), (104, 112, 136),
             (64, 64, 96), (240, 152, 176), (184, 88, 128), (255, 224, 240), (255, 255, 255), (72, 24, 56), (160, 168, 192)]
laprarche = mk('Laprarche', ARK_PAL, ARK_SHINY, ARK_REG, laprarche_front, laprarche_back,
               {'head': (0, 1), 'neck': (0, 1), 'fin': (0, 0)})


# ------------------------------------------------------------------ MAESTRARA  normal/flying
ARA_REG = {'body': Region(2, 3, 4, 5), 'white': Region(13, 6, None, 6), 'blue': Region(7, 8, 12, 8), 'green': Region(9, 10, None, 10),
           'gold': Region(11, 15, None, 15), 'beak': Region(14, 15, None, 15), 'coat': Region(3, 5, 2, 5)}


def note(x, y, g='head', s=1.0):
    """a pair of notes, the feather crest"""
    return [T([(x, y, 1.6 * s), (x - 1, y - 8 * s, 1.4 * s), (x + 1, y - 15 * s, 1.4 * s)], 'body', g),
            T([(x + 9 * s, y + 1, 1.6 * s), (x + 10 * s, y - 6 * s, 1.4 * s), (x + 12 * s, y - 12 * s, 1.4 * s)], 'body', g),
            P([(x, y - 17 * s), (x + 14 * s, y - 14 * s), (x + 14 * s, y - 9 * s), (x, y - 12 * s)], 'body', g)]


def maestrara_front(f):
    t = 3 if f else 0
    p = []
    # long tail feathers
    p += [D(38, 48, 56, 63, 3, 'blue', 'tail', .08), D(37, 50, 49, 64, 3, 'green', 'tail'), D(36, 50, 43, 65, 3, 'gold', 'tail')]
    # the open wing on the right: green, blue and gold fingers under a black coat sleeve
    for x1, y1, r in ((61, 44, 'gold'), (64, 37, 'green'), (64, 29, 'blue'), (61, 21, 'blue')):
        p += [D(44, 34, x1, y1 - t, 3.6, r, 'wing')]
    p += [O([(37, 30), (46, 26), (55, 24 - t), (56, 30 - t), (50, 36), (40, 38)], 'body', 'wing')]
    # feet
    for x in (27, 36):
        p += [L([(x, 56), (x - 1, 61)], 2, 'gold', 'legs'), L([(x - 5, 63), (x + 3, 63)], 2, 'gold', 'legs')]
    # body in a tailcoat
    p += [P([(40, 40), (45, 52), (43, 62), (38, 55), (34, 50)], 'coat', 'torso')]
    p += [O([(22, 32), (31, 28), (41, 32), (43, 44), (38, 55), (30, 58), (23, 54), (20, 44)], 'blue', 'torso')]
    p += [O([(22, 42), (29, 40), (35, 45), (35, 54), (30, 58), (24, 55)], 'gold', 'torso')]
    p += [P([(35, 29), (42, 31), (44, 43), (41, 54), (37, 47), (34, 38)], 'body', 'coat')]
    p += [P([(24, 30), (19, 34), (18, 45), (22, 52), (25, 43)], 'body', 'coat')]
    p += [X(36, 43, 'gold', 'coat'), X(37, 47, 'gold', 'coat')]
    # raised wing with the baton
    p += [L([(11, 24 - t), (2, 9 - 2 * t)], 1.4, 'white', 'baton')]
    for x1, y1, r in ((4, 33, 'gold'), (3, 27, 'green'), (7, 21, 'blue')):
        p += [D(17, 33, x1, y1 - t, 3, r, 'arm')]
    p += [O([(26, 30), (19, 29), (12, 26 - t), (11, 31 - t), (17, 37), (24, 38)], 'body', 'arm')]
    # ruff
    for a in (20, 160, 45, 135, 70, 110, 90):
        x, y = around(30, 25, 11, 5, a)
        p += [E(x, y, 4, 3.6, 'white', 'ruff')]
    # head with the note crest
    p += note(31, 11)
    p += [E(29, 16, 10, 9.5, 'body', 'head')]
    p += [E(25, 18, 5.5, 4.5, 'white', 'head')]
    p += [O([(22, 13), (16, 12), (11, 17), (12, 23), (15, 20), (20, 22)], 'beak', 'head'), L([(14, 19), (21, 18)], 1, 'line', 'head')]
    p += [E(26.5, 13.5, 2.6, 2.6, 'eyew', 'head'), E(26, 13.5, 1.4, 1.8, 'dark', 'head'), L([(23, 10), (29, 10)], 1, 'line', 'head')]
    return p


def maestrara_back(f):
    t = 2 if f else 0
    p = []
    for x1, y1, r in ((2, 56, 'gold'), (0, 47, 'green'), (0, 38, 'blue'), (4, 29, 'blue')):
        p += [D(20, 46, x1, y1 - t, 4.2, r, 'wing')]
    p += [O([(30, 38), (18, 33), (8, 31 - t), (7, 38 - t), (14, 48), (26, 52)], 'body', 'wing')]
    p += [L([(54, 32 - t), (63, 14 - 2 * t)], 1.6, 'white', 'baton')]
    for x1, y1, r in ((62, 44, 'gold'), (63, 36, 'green'), (58, 28, 'blue')):
        p += [D(45, 44, x1, y1 - t, 3.6, r, 'arm')]
    p += [O([(34, 38), (44, 37), (53, 33 - t), (54, 40 - t), (48, 48), (38, 52)], 'body', 'arm')]
    p += [O([(20, 42), (32, 37), (44, 42), (48, 56), (48, 66), (16, 66), (16, 56)], 'body', 'torso')]
    p += [L([(32, 44), (32, 64)], 1, 'line', 'torso'), P([(32, 54), (39, 66), (25, 66)], 'blue', 'torso')]
    for a in (160, 20, 135, 45, 110, 70, 90):
        x, y = around(32, 35, 14, 6, a)
        p += [E(x, y, 5, 4.4, 'white', 'ruff')]
    p += [O([(45, 21), (52, 21), (56, 27), (53, 32), (50, 28), (45, 29)], 'beak', 'head')]
    p += note(24, 14, s=1.0)
    p += [E(34, 23, 13, 12, 'body', 'head'), E(44, 26, 3.5, 4.5, 'white', 'head'), E(43.5, 20, 2, 2.4, 'eyew', 'head'), X(44, 20, 'dark', 'head')]
    return p


ARA_PAL = [(16, 16, 32), (72, 72, 104), (48, 48, 72), (112, 116, 152), (28, 28, 48), (184, 196, 216), (48, 128, 216), (24, 80, 160),
           (64, 176, 80), (32, 120, 64), (248, 208, 56), (104, 184, 248), (255, 255, 255), (240, 80, 88), (184, 104, 24)]
ARA_SHINY = [(24, 16, 32), (136, 48, 88), (96, 28, 64), (200, 96, 136), (56, 16, 40), (216, 200, 216), (240, 144, 64), (192, 88, 32),
             (72, 192, 200), (32, 128, 152), (255, 232, 128), (255, 200, 120), (255, 255, 255), (88, 88, 120), (168, 112, 56)]
maestrara = mk('Maestrara', ARA_PAL, ARA_SHINY, ARA_REG, maestrara_front, maestrara_back, {'head': (0, 1), 'ruff': (0, 1)})


# ------------------------------------------------------------------ VENUSCHLUND  grass/poison
TRAP_REG = {'body': Region(2, 3, 4, 5), 'mouth': Region(6, 7, 8, 7), 'petal': Region(9, 10, 11, 10), 'tooth': Region(13, 4, None, 5),
            'vine': Region(3, 5, 2, 5), 'gold': Region(12, 15, None, 15), 'gum': Region(8, flat=True), 'spot': Region(9, flat=True, detail=True)}


def trap(x, y, s, g, open_=1.0, back=False):
    """a small trap on the end of an arm; s = 1 opens to the right, -1 to the left"""
    def q(dx, dy): return x + s * dx, y + dy
    p = [O([q(-2, -3), q(8, -8 * open_), q(13, -4 * open_), q(5, 1)], 'mouth', g), O([q(-2, 3), q(7, 8 * open_), q(12, 5 * open_), q(5, -1)], 'mouth', g)]
    for k in range(3):
        p += [P([q(5 + 3 * k, -6 * open_ + k * .6), q(8 + 3 * k, -5 * open_ + k * .6), q(8.5 + 2 * k, -1 * open_)], 'tooth', g)]
    p += [O([q(-4, 0), q(-1, -6), q(8, -11 * open_), q(14, -5 * open_), q(6, -6 * open_), q(1, 0)], 'body', g),
          O([q(-4, 0), q(-1, 6), q(7, 10 * open_), q(13, 6 * open_), q(6, 5 * open_), q(1, 0)], 'body', g)]
    return p


def venuschlund_front(f):
    t = 2 if f else 0
    p = []
    # purple petals behind the head
    for a in (-160, -20, -135, -45, -110, -70, -90):
        x, y = around(31.5, 22, 31, 23, a)
        x0, y0 = around(31.5, 22, 12, 8, a)
        p += [D(x0, y0, x, y, 6, 'petal', 'petal')]
    # root legs
    p += sym([T([(34, 54, 4), (43, 57, 3), (50, 63, 1)], 'vine', 'legs'), T([(33, 54, 4), (37, 60, 3), (40, 64, 1)], 'vine', 'legs')])
    # arms: vines with traps
    p += sym([T([(37, 46, 3), (45, 50, 2.5), (51, 46 - t, 2.2)], 'vine', 'arms')])
    p += trap(51, 43 - t, 1, 'trapr') + trap(12, 43 - t, -1, 'trapl')
    p += [O([(25, 38), (38, 38), (42, 50), (38, 58), (25, 58), (21, 50)], 'body', 'torso')]
    p += sym([D(37, 40, 46, 52, 3.4, 'body', 'skirt', -.1)]) + [D(31.5, 40, 31.5, 56, 4, 'petal', 'skirt')]
    # the great mouth
    p += [O([(9, 23), (31.5, 17), (54, 23), (50, 36), (40, 44 + t), (23, 44 + t), (13, 36)], 'mouth', 'head')]
    p += [O([(22, 33), (31.5, 30), (41, 33), (38, 42), (31.5, 44), (25, 42)], 'gum', 'head')]
    # lower jaw with teeth
    for x, h in ((14, 8), (21, 9), (28, 8), (35, 8), (42, 9), (49, 8)):
        y = 37 + 8 * (1 - ((x - 31.5) / 20) ** 2) + t
        p += [P([(x - 2.2, y + 2), (x + 2.2, y + 2), (x + (31.5 - x) * .06, y - h)], 'tooth', 'jaw')]
    p += [O([(8, 28 + t), (13, 37 + t), (24, 43 + t), (31.5, 44 + t), (39, 43 + t), (50, 37 + t), (55, 28 + t), (56, 36 + t), (47, 47 + t), (31.5, 51 + t), (16, 47 + t), (7, 36 + t)], 'body', 'jaw')]
    # upper jaw
    for x, h in ((12, 8), (19, 10), (26, 9), (37, 9), (44, 10), (51, 8)):
        y = 24 - 2 * (1 - ((x - 31.5) / 20) ** 2)
        p += [P([(x - 2.4, y - 3), (x + 2.4, y - 3), (x + (31.5 - x) * .05, y + h)], 'tooth', 'head')]
    p += [O([(6, 25), (8, 14), (18, 6), (31.5, 3), (45, 6), (55, 14), (57, 25), (46, 23), (31.5, 21), (17, 23)], 'body', 'head')]
    p += [E(31.5, 8, 4, 2.5, 'spot', 'head'), E(21, 17, 2.5, 1.8, 'spot', 'head'), E(42, 17, 2.5, 1.8, 'spot', 'head'), E(51, 19, 2, 1.6, 'spot', 'head'), E(12, 19, 2, 1.6, 'spot', 'head')]
    p += sym([E(39, 11, 4.6, 4.4, 'gold', 'head'), E(38, 12, 1.5, 2.8, 'dark', 'head'), P([(33, 9), (45, 5), (44, 9), (36, 11)], 'body', 'head')])
    return p


def venuschlund_back(f):
    t = 2 if f else 0
    p = sym([T([(40, 58, 3.5), (50, 56, 3), (54, 50 - t, 2.4)], 'vine', 'arms')]) + trap(53, 46 - t, 1, 'trapr') + trap(10, 46 - t, -1, 'trapl')
    p += [O([(20, 50), (43, 50), (48, 66), (15, 66)], 'body', 'torso')]
    p += [O([(5, 34), (8, 18), (20, 8), (31.5, 5), (43, 8), (55, 18), (58, 34), (48, 46), (31.5, 50), (15, 46)], 'body', 'head')]
    for x, y, r in ((31.5, 12, 4), (19, 20, 3), (44, 20, 3), (12, 32, 2.5), (51, 32, 2.5)):
        p += [E(x, y, r, r * .7, 'spot', 'head')]
    for a in (-150, -30, -120, -60, -90, 180, 0, 150, 30, 120, 60, 90):
        x, y = around(31.5, 40, 25, 22, a)
        x0, y0 = around(31.5, 40, 5, 4, a)
        p += [D(x0, y0, x, y, 6, 'petal', 'petal')]
    p += [E(31.5, 40, 7, 6, 'body', 'stem')]
    return p


TRAP_PAL = [(24, 32, 24), (120, 184, 72), (72, 136, 56), (184, 224, 112), (40, 88, 48), (200, 40, 72), (136, 16, 56), (248, 112, 128),
            (160, 72, 184), (104, 40, 136), (208, 128, 224), (248, 224, 80), (255, 255, 240), (240, 64, 48), (192, 136, 32)]
TRAP_SHINY = [(32, 24, 40), (232, 208, 88), (184, 144, 48), (255, 240, 160), (120, 80, 32), (64, 144, 200), (32, 88, 152), (136, 208, 248),
              (224, 88, 72), (168, 40, 56), (255, 152, 120), (248, 248, 248), (255, 255, 240), (240, 64, 48), (168, 176, 200)]
venuschlund = mk('Venuschlund', TRAP_PAL, TRAP_SHINY, TRAP_REG, venuschlund_front, venuschlund_back,
                 {'head': (0, -1), 'petal': (0, -1)})


# ------------------------------------------------------------------ KARNEVALERO  grass/fire
CARN_REG = {'body': Region(2, 3, 4, 5), 'pink': Region(6, 7, None, 7), 'orange': Region(8, 9, None, 9), 'gold': Region(10, 8, 13, 9),
            'teal': Region(11, 12, None, 12), 'white': Region(13, 10, None, 9), 'red': Region(15, 7, None, 7), 'rib': Region(3, flat=True, detail=True)}


def maraca(x, y, t, g, s=1.0):
    """a rattle with a burning head"""
    p = [D(x - 4 * s, y - 2, x - 6 * s, y - 13 * s - t, 3 * s, 'orange', g), D(x + 4 * s, y - 2, x + 6 * s, y - 12 * s + t, 3 * s, 'orange', g),
         D(x, y - 2, x + (1 if t else -1), y - 18 * s, 4 * s, 'orange', g), D(x, y, x, y - 12 * s, 2.4 * s, 'gold', g)]
    return p + [E(x, y, 5.5 * s, 5.5 * s, 'red', g), L([(x - 4 * s, y + 1), (x + 4 * s, y + 1)], 1.5, 'gold', g)]


def plumes(cx, cy, rx, ry, t, g='plume'):
    p = []
    regs = ('pink', 'orange', 'teal', 'gold')
    for k, a in enumerate((-172, -8, -154, -26, -136, -44, -118, -62, -100, -80)):
        x, y = around(cx, cy, rx, ry, a)
        x0, y0 = around(cx, cy, 6, 5, a)
        p += [D(x0, y0, x + (t if x > cx else -t), y, 4.6, regs[(k // 2) % 4], g), E(around(cx, cy, rx * .78, ry * .78, a)[0], around(cx, cy, rx * .78, ry * .78, a)[1], 1.8, 1.8, 'white', g)]
    return p


def karnevalero_front(f):
    t = 1 if f else 0
    p = plumes(31.5, 20, 25, 22, t)
    # arms: one up, one down
    p += [T([(40, 36, 3.6), (50, 37, 3.6), (54, 30 - 2 * t, 3.2)], 'body', 'armr'), L([(54, 29 - 2 * t), (55, 22 - 2 * t)], 2, 'gold', 'armr')] + maraca(55, 19 - 2 * t, t, 'armr')
    p += [T([(23, 37, 3.6), (13, 40, 3.6), (9, 47 + 2 * t, 3.2)], 'body', 'arml'), L([(9, 46 + 2 * t), (8, 42 + 2 * t)], 2, 'gold', 'arml')] + maraca(8, 40 + 2 * t, t, 'arml', .9)
    # legs
    p += sym([T([(36, 50, 4), (39, 57, 3.5), (38, 61, 3)], 'body', 'legs'), E(40, 61.5, 5, 2.5, 'body', 'legs')])
    # barrel body with ribs
    p += [O([(22, 34), (31.5, 30), (41, 34), (43, 44), (39, 53), (24, 53), (20, 44)], 'body', 'torso')]
    p += [L([(27, 33), (26, 42), (28, 52)], 1, 'rib', 'torso'), L([(36, 33), (37, 42), (35, 52)], 1, 'rib', 'torso')]
    # skirt of feathers and blossoms
    for x, r in ((18, 'teal'), (45, 'teal'), (23, 'orange'), (40, 'orange'), (28, 'pink'), (35, 'pink'), (31.5, 'gold')):
        p += [D(31.5 + (x - 31.5) * .6, 45, x, 57 - abs(x - 31.5) * .2, 3.4, r, 'skirt')]
    p += flower(24, 46, 3.6, 'pink', 'gold', 'belt') + flower(39, 46, 3.6, 'pink', 'gold', 'belt') + flower(31.5, 47, 4, 'orange', 'white', 'belt')
    # head with a band and a burning jewel
    p += sym([P([(40, 24), (46, 21), (42, 28)], 'gold', 'head')])
    p += [O([(20, 26), (22, 17), (31.5, 13), (41, 17), (43, 26), (39, 33), (31.5, 35), (24, 33)], 'body', 'head')]
    p += [P([(21, 18), (31.5, 13), (42, 18), (42, 22), (31.5, 18), (21, 22)], 'gold', 'head'), P([(31.5, 10), (35, 15), (31.5, 20), (28, 15)], 'red', 'head')]
    p += sym([E(37, 25, 2.8, 3.4, 'gold', 'head'), E(37, 25.5, 1.4, 2.4, 'dark', 'head'), X(36, 24, 'shine', 'head')])
    p += [L([(28, 29), (30, 31), (33, 31), (35, 29)], 1, 'dark', 'head')]
    return p


def karnevalero_back(f):
    t = 1 if f else 0
    p = [T([(44, 52, 4), (55, 50, 4), (57, 40 - 2 * t, 3.5)], 'body', 'armr')] + maraca(57, 30 - 2 * t, t, 'armr', 1.1)
    p += [T([(20, 52, 4), (9, 54, 4), (6, 47 + t, 3.5)], 'body', 'arml')] + maraca(7, 40 + t, t, 'arml')
    p += [O([(18, 48), (31.5, 42), (45, 48), (48, 58), (46, 66), (17, 66), (15, 58)], 'body', 'torso')]
    p += [L([(26, 46), (24, 64)], 1, 'rib', 'torso'), L([(37, 46), (39, 64)], 1, 'rib', 'torso')]
    p += [O([(17, 36), (20, 24), (31.5, 19), (43, 24), (46, 36), (41, 46), (31.5, 49), (22, 46)], 'body', 'head')]
    p += plumes(31.5, 30, 28, 28, t) + [P([(17, 30), (46, 30), (45, 36), (18, 36)], 'gold', 'head')]
    p += flower(31.5, 33, 7, 'pink', 'gold', 'head')
    for x, r in ((17, 'teal'), (46, 'teal'), (24, 'orange'), (39, 'orange'), (31.5, 'pink')):
        p += [D(31.5 + (x - 31.5) * .6, 54, x, 68, 4.4, r, 'skirt')]
    return p


CARN_PAL = [(24, 32, 32), (72, 176, 96), (32, 120, 80), (144, 224, 136), (24, 80, 64), (240, 88, 152), (168, 40, 104), (248, 136, 40),
            (184, 72, 24), (255, 216, 72), (48, 192, 208), (24, 120, 160), (255, 255, 248), (32, 32, 40), (224, 48, 56)]
CARN_SHINY = [(40, 24, 24), (224, 176, 88), (168, 112, 56), (255, 224, 152), (104, 64, 40), (120, 112, 232), (72, 56, 168), (64, 200, 248),
              (24, 120, 200), (200, 248, 255), (240, 112, 160), (176, 48, 112), (255, 255, 248), (32, 32, 40), (88, 64, 200)]
karnevalero = mk('Karnevalero', CARN_PAL, CARN_SHINY, CARN_REG, karnevalero_front, karnevalero_back, {'head': (0, 1), 'plume': (0, 1), 'torso': (0, 0)})


# ------------------------------------------------------------------ VULKATUNATOR  fire/dragon
VULK_REG = {'body': Region(2, 3, 4, 5), 'shell': Region(6, 7, 8, 7), 'gold': Region(9, 10, 13, 10), 'spike': Region(11, 12, 3, 12),
            'lava': Region(8, 6, 9, 6), 'hot': Region(9, flat=True), 'smoke': Region(15, 4, None, 4), 'white': Region(13, 4, None, 5),
            'glowline': Region(9, flat=True, detail=True)}


def volcano(cx, y, s, t, g='crater'):
    """the crater on top of the shell, lava runs over its rim"""
    def q(dx, dy): return cx + dx * s, y + dy * s
    p = [E(*q(-4, -21 - t), 4 * s, 3 * s, 'smoke', 'smoke'), E(*q(3, -23 - t), 3.4 * s, 2.6 * s, 'smoke', 'smoke')]
    p += [D(*q(0, -10), *q(-5, -21), 2.8 * s, 'lava', g), D(*q(0, -10), *q(5, -20), 2.8 * s, 'lava', g), D(*q(0, -10), *q(0, -24 + t), 3 * s, 'hot', g)]
    p += [P([q(-17, 4), q(-9, -11), q(9, -11), q(17, 4)], 'spike', g)]
    p += [P([q(-9, -12), q(9, -12), q(8, -7), q(5, -3), q(3, -7), q(1, 1), q(-2, -5), q(-5, -1), q(-7, -7)], 'lava', g), L([q(-7, -11), q(7, -11)], 2, 'hot', g)]
    return p


def vulkatunator_front(f):
    t = 1 if f else 0
    p = volcano(31.5, 17, .85, t)
    # shell: a star of spikes behind the body
    for a in (-158, -22, 178, 2, 150, 30, -130, -50):
        x, y = around(31.5, 36, 31, 27, a)
        x0, y0 = around(31.5, 36, 14, 12, a)
        p += [D(x0, y0, x, y, 6, 'spike', 'shell')]
    p += [P([around(31.5, 36, 25 if k % 2 else 22, 23 if k % 2 else 20, -90 + k * 30) for k in range(12)], 'shell', 'shell')]
    p += [P([around(31.5, 36, 21, 18, -90 + k * 30) for k in range(12)], 'gold', 'shell')]
    # feet and arms
    p += sym([O([(36, 52), (45, 51), (51, 58), (51, 63), (37, 63), (34, 58)], 'body', 'legs'), P([(48, 60), (54, 63), (47, 63)], 'white', 'legs'), P([(42, 60), (47, 63), (40, 63)], 'white', 'legs')])
    # belly plates
    p += [O([(21, 36), (31.5, 32), (42, 36), (44, 48), (38, 59), (25, 59), (19, 48)], 'shell', 'torso')]
    p += [P([(25, 37), (38, 37), (40, 42), (23, 42)], 'gold', 'plate'), P([(22, 44), (41, 44), (41, 50), (22, 50)], 'gold', 'plate'), P([(24, 52), (39, 52), (36, 57), (27, 57)], 'gold', 'plate')]
    p += sym([T([(42, 36, 4.5), (50, 41, 4.5), (51, 49 - t, 4.5)], 'body', 'arms'), P([(47, 51 - t), (49, 57 - t), (50, 51 - t)], 'white', 'arms'), P([(51, 51 - t), (54, 56 - t), (54, 50 - t)], 'white', 'arms')])
    # head: grey snout under a burning mask
    p += [O([(22, 24), (31.5, 20), (41, 24), (41, 32), (36, 38), (27, 38), (22, 32)], 'body', 'head')]
    p += sym([D(37, 22, 50, 12 - t, 3.6, 'shell', 'head', -.1), D(39, 26, 50, 22, 3, 'shell', 'head', -.1)])
    p += [O([(20, 25), (24, 18), (31.5, 16), (39, 18), (43, 25), (37, 27), (31.5, 33), (26, 27)], 'shell', 'head')]
    p += [P([(31.5, 17), (34, 22), (31.5, 28), (29, 22)], 'gold', 'head')]
    p += sym([P([(34, 25), (40, 22), (40, 26), (36, 28)], 'white', 'head'), L([(37, 24), (37, 27)], 1.5, 'dark', 'head'), L([(34, 24), (41, 21)], 1, 'hot', 'head')])
    p += [X(29, 33, 'line', 'head'), X(33, 33, 'line', 'head'), L([(26, 35), (31.5, 36), (37, 35)], 1, 'dark', 'head'), X(27, 36, 'white', 'head'), X(35, 36, 'white', 'head')]
    return p


def vulkatunator_back(f):
    t = 1 if f else 0
    p = [O([(40, 20), (48, 14), (57, 18), (60, 26), (54, 32), (44, 32)], 'body', 'head'), D(46, 17, 34, 8, 3.2, 'shell', 'head'), O([(42, 20), (48, 11), (58, 15), (60, 22), (52, 21)], 'shell', 'head'),
         L([(55, 23), (58, 22)], 1.5, 'white', 'head')]
    p += sym([O([(48, 42), (58, 44), (62, 54), (56, 60), (48, 56)], 'body', 'arms')])
    p += volcano(29, 25, 1.1, t)
    for a in (-172, -8, -150, -30):
        x, y = around(29.5, 50, 33, 27, a)
        x0, y0 = around(29.5, 50, 16, 14, a)
        p += [D(x0, y0, x, y, 6, 'spike', 'shell')]
    p += [P([around(29.5, 50, 27, 25, -90 + k * 30) for k in range(12)], 'shell', 'shell')]
    for x, y, q in ((29.5, 40, 8), (14, 46, 6.5), (45, 46, 6.5), (22, 57, 7), (37, 57, 7)):
        p += [P([around(x, y, q, q, -90 + k * 60) for k in range(6)], 'gold', 'plate%d' % x)]
        p += [D(x, y + 3, x + (x - 29.5) * .15, y - 12, 3.6, 'spike', 'spike')]
    return p


VULK_PAL = [(32, 20, 24), (168, 160, 144), (120, 108, 104), (208, 204, 184), (80, 64, 64), (208, 48, 40), (136, 24, 32), (248, 112, 40),
            (255, 208, 64), (216, 136, 32), (112, 64, 56), (64, 36, 40), (255, 248, 224), (64, 152, 216), (176, 176, 184)]
VULK_SHINY = [(16, 24, 40), (216, 200, 168), (168, 144, 120), (248, 240, 216), (104, 80, 72), (40, 112, 192), (24, 64, 136), (72, 192, 240),
              (176, 248, 255), (72, 160, 208), (72, 72, 112), (40, 40, 72), (255, 255, 255), (240, 96, 64), (192, 200, 216)]
vulkatunator = mk('Vulkatunator', VULK_PAL, VULK_SHINY, VULK_REG, vulkatunator_front, vulkatunator_back, {'head': (0, 1), 'smoke': (1, -1)})


# ------------------------------------------------------------------ KOALOMPUS  normal/grass
KOA_REG = {'body': Region(2, 3, 4, 5), 'cream': Region(6, 7, 13, 7), 'green': Region(8, 9, 10, 9), 'wood': Region(11, 12, 6, 12),
           'nose': Region(5, 1, 3, 1), 'nut': Region(12, 5, 11, 5), 'pink': Region(15, 7, None, 7), 'ring': Region(12, flat=True, detail=True)}


def crown(cx, cy, r, t, g='crown'):
    p = []
    for dx, dy, b in ((-1, .34, -.25), (1, .34, .25), (-1, -.08, -.2), (1, -.08, .2), (-.72, -.55, -.15), (.72, -.55, .15), (-.25, -.78, -.1), (.3, -.78, .1)):
        x, y = cx + dx * r, cy + dy * r + (t if abs(dx) > .6 else 0)
        p += [D(cx, cy, x, y, r * .19, 'green', g, b)]
    return p


def koalompus_front(f):
    t = 1 if f else 0
    p = crown(31.5, 14, 27, t)
    p += sym([E(34.5, 13, 3.4, 3.4, 'nut', 'crown')])
    # sitting body
    p += [O([(16, 46), (22, 36), (31.5, 33), (41, 36), (47, 46), (46, 58), (36, 63), (27, 63), (17, 58)], 'body', 'torso')]
    p += [O([(22, 44), (31.5, 40), (41, 44), (41, 56), (31.5, 61), (22, 56)], 'cream', 'torso')]
    # the log in its arms
    p += [P([(8, 47), (55, 43), (57, 54), (10, 58)], 'wood', 'log'), E(8.5, 52.5, 4, 6, 'cream', 'log'), E(8.5, 52.5, 1.8, 3, 'wood', 'log')]
    for x in (20, 31, 43, 51):
        p += [L([(x, 47 - (x - 8) * .08), (x + 1, 57 - (x - 8) * .08)], 1, 'ring', 'log')]
    p += [T([(20, 40, 5), (17, 47, 5), (22, 53, 4.5)], 'body', 'arms'), T([(43, 40, 5), (47, 46, 5), (42, 52, 4.5)], 'body', 'arms')]
    for x, y in ((20, 55), (23, 56), (26, 55), (38, 54), (41, 55), (44, 54)):
        p += [E(x, y, 1.2, 1.6, 'nose', 'arms')]
    p += sym([E(41, 60, 7, 4, 'body', 'feet'), E(42, 60.5, 3, 2, 'cream', 'feet')])
    # head with big leafy ears
    p += sym([D(44, 24, 60, 14 + t, 4, 'body', 'ears'), D(45, 28, 62, 25 + t, 4, 'body', 'ears'), D(44, 30, 57, 36, 3.5, 'body', 'ears'),
              E(47, 25, 8, 8.5, 'body', 'ears'), E(47.5, 26, 4.6, 5.4, 'cream', 'ears')])
    p += [O([(16, 28), (20, 19), (31.5, 15), (43, 19), (47, 28), (42, 38), (31.5, 42), (21, 38)], 'body', 'head')]
    p += [D(28, 18, 25, 10, 2.4, 'body', 'head'), D(32, 17, 33, 8, 2.6, 'body', 'head'), D(36, 18, 40, 11, 2.4, 'body', 'head')]
    p += [O([(23, 33), (31.5, 30), (40, 33), (37, 39), (31.5, 41), (26, 39)], 'cream', 'head')]
    p += [O([(28, 24), (31.5, 22), (35, 24), (36, 31), (31.5, 35), (27, 31)], 'nose', 'head')]
    # fast asleep
    p += sym([L([(37, 27), (39, 29), (42, 29), (44, 27)], 1, 'dark', 'head'), E(42, 33, 2.2, 1.6, 'pink', 'head')])
    p += [L([(28, 38), (31.5, 37), (35, 38)], 1, 'dark', 'head')]
    if f:
        p += [E(38, 37, 3, 3, 'cream', 'bubble')]
    return p


def koalompus_back(f):
    t = 1 if f else 0
    p = [P([(2, 52), (61, 48), (63, 60), (4, 64)], 'wood', 'log'), E(60, 54, 3.5, 6, 'cream', 'log')]
    p += [O([(12, 56), (18, 46), (31.5, 42), (45, 46), (51, 56), (51, 67), (12, 67)], 'body', 'torso')]
    p += sym([D(46, 29, 63, 18 + t, 4.6, 'body', 'ears'), D(47, 34, 64, 32 + t, 4.6, 'body', 'ears'), E(49, 31, 9.5, 10, 'body', 'ears')])
    p += [O([(13, 34), (18, 23), (31.5, 18), (45, 23), (50, 34), (44, 47), (31.5, 51), (19, 47)], 'body', 'head')]
    p += crown(31.5, 21, 30, t) + [E(27, 21, 4, 4, 'nut', 'crown'), E(35, 22, 4, 4, 'nut', 'crown')]
    for x0, x1 in ((26, 22), (31.5, 31.5), (37, 41)):
        p += [D(x0, 42, x1, 52, 3, 'body', 'fur')]
    return p


KOA_PAL = [(24, 28, 48), (112, 152, 200), (72, 104, 160), (168, 200, 232), (48, 60, 104), (248, 224, 176), (208, 160, 112), (88, 184, 80),
           (40, 120, 72), (160, 224, 104), (176, 120, 72), (112, 68, 48), (255, 250, 232), (64, 48, 64), (240, 144, 152)]
KOA_SHINY = [(40, 24, 32), (208, 176, 152), (160, 120, 104), (240, 216, 192), (96, 64, 64), (255, 240, 224), (216, 168, 152), (240, 160, 64),
             (184, 88, 40), (255, 216, 112), (136, 136, 152), (80, 80, 104), (255, 255, 248), (64, 48, 64), (240, 144, 152)]
koalompus = mk('Koalompus', KOA_PAL, KOA_SHINY, KOA_REG, koalompus_front, koalompus_back, {'head': (0, 1), 'ears': (0, 1), 'crown': (0, 1)})


# ------------------------------------------------------------------ TIKIUTAN  normal/psychic
TIKI_REG = {'body': Region(13, 6, None, 6), 'cape': Region(2, 3, 4, 5), 'skin': Region(7, 8, 6, 8), 'mask': Region(9, 10, 11, 10),
            'green': Region(12, 15, None, 15), 'gold': Region(11, 9, 13, 10), 'glow': Region(14, flat=True), 'deep': Region(10, flat=True),
            'fur': Region(6, 7, 13, 8)}


def fan(x, y, r, t, g='staff'):
    p = []
    for a in (-200, 20, -172, -8, -145, -35, -118, -62, -90):
        x1, y1 = around(x, y, r, r, a)
        p += [D(x, y, x1 + t, y1, r * .2, 'green', g)]
    return p + [E(x, y, 2.6, 2.6, 'gold', g)]


def tikiutan_front(f):
    t = 1 if f else 0
    p = []
    # staff with a fan of leaves
    p += [L([(55, 62), (54, 22 - t)], 2.4, 'mask', 'staff')] + fan(54, 17 - t, 13, 0)
    # cape
    p += [O([(16, 26), (31.5, 20), (47, 26), (53, 42), (56, 60), (46, 63), (31.5, 60), (17, 63), (7, 60), (10, 42)], 'cape', 'cape')]
    p += [L([(12, 50), (11, 60)], 1, 'line', 'cape'), L([(51, 50), (52, 60)], 1, 'line', 'cape')]
    # sitting body
    p += [O([(20, 36), (31.5, 31), (43, 36), (45, 50), (39, 60), (24, 60), (18, 50)], 'body', 'torso')]
    p += [O([(25, 41), (31.5, 38), (38, 41), (39, 51), (31.5, 56), (24, 51)], 'skin', 'torso')]
    p += sym([O([(35, 53), (45, 51), (51, 57), (49, 63), (38, 63)], 'skin', 'legs')])
    # long arms
    p += [T([(44, 34, 5), (51, 42, 5), (54, 49 - t, 4)], 'body', 'armr'), E(54.5, 50 - t, 4.2, 4, 'skin', 'armr')]
    p += [T([(19, 34, 5), (11, 43, 5), (9, 54, 4.4)], 'body', 'arml'), E(9, 58, 4.8, 4.4, 'skin', 'arml')]
    for x in (7, 10):
        p += [L([(x, 59), (x, 62)], 1, 'line', 'arml')]
    # collar of leaves
    for x, y in ((14, 39), (49, 39), (20, 43), (43, 43), (26, 45), (37, 45), (31.5, 46)):
        p += [D(31.5 + (x - 31.5) * .55, 32, x, y, 3, 'green', 'collar')]
    # beard and head
    p += sym([D(38, 26, 47, 35, 4.4, 'fur', 'head'), D(36, 28, 41, 41, 4, 'fur', 'head')]) + [D(31.5, 28, 31.5, 45, 5, 'fur', 'head')]
    p += [E(31.5, 19, 14, 13, 'body', 'head')]
    # the tiki mask
    p += [D(31.5, 8, 31.5, -5, 3.6, 'cape', 'head')] + sym([D(35, 9, 42, -3, 3.2, 'green', 'head', -.08), D(38, 11, 50, 3, 2.8, 'cape', 'head', -.08)])
    p += [O([(20, 8), (31.5, 5), (43, 8), (45, 19), (41, 30), (31.5, 35), (22, 30), (18, 19)], 'mask', 'mask')]
    p += [P([(21, 8), (31.5, 5), (42, 8), (42, 11), (31.5, 9), (21, 11)], 'gold', 'mask')]
    p += sym([O([(33, 15), (39, 12), (43, 15), (41, 20), (35, 20)], 'dark', 'mask'), L([(36, 17), (40, 16)], 2, 'glow', 'mask'), L([(34, 13), (42, 10)], 1.6, 'gold', 'mask'), L([(38, 23), (42, 21)], 1.4, 'gold', 'mask')])
    p += [P([(30, 12), (33, 12), (35, 22), (28, 22)], 'gold', 'mask')]
    p += [O([(24, 26), (31.5, 24), (39, 26), (36, 31), (31.5, 32), (27, 31)], 'dark', 'mask')]
    for x in (27, 30, 33, 36):
        p += [P([(x - 1, 25), (x + 1.4, 25), (x, 29)], 'shine', 'mask')]
    return p


def tikiutan_back(f):
    t = 1 if f else 0
    p = [L([(9, 66), (9, 26 - t)], 2.6, 'mask', 'staff')] + fan(10, 20 - t, 15, 0)
    p += [T([(14, 48, 6), (8, 52, 5), (9, 44 - t, 4.5)], 'body', 'arml')]
    p += [O([(13, 38), (31.5, 31), (50, 38), (58, 52), (61, 67), (3, 67), (6, 52)], 'cape', 'cape')]
    for x0, x1 in ((20, 13), (27, 24), (36, 39), (43, 50)):
        p += [L([(x0, 46), (x1, 66)], 1, 'line', 'cape')]
    p += [D(31.5, 14, 31.5, -1, 4, 'cape', 'head')] + sym([D(36, 15, 44, 1, 3.6, 'green', 'head', -.08), D(40, 17, 54, 8, 3.2, 'cape', 'head', -.08)])
    p += [E(31.5, 27, 17, 16, 'body', 'head')]
    p += [P([(15, 24), (48, 24), (48, 29), (15, 29)], 'mask', 'head'), E(31.5, 26.5, 4, 4, 'gold', 'head')]
    p += sym([D(33, 28, 40, 44, 3.4, 'mask', 'head')])
    for x in (8, 55, 15, 48, 23, 40, 31.5):
        p += [D(31.5 + (x - 31.5) * .6, 37, x, 52 + (4 if 14 < x < 50 else 0), 4, 'green', 'collar')]
    return p


TIKI_PAL = [(28, 20, 40), (128, 72, 176), (84, 44, 128), (176, 120, 216), (48, 28, 80), (208, 208, 224), (160, 148, 152), (112, 100, 108),
            (184, 96, 48), (112, 48, 32), (248, 184, 72), (64, 184, 96), (255, 255, 255), (96, 240, 255), (24, 112, 72)]
TIKI_SHINY = [(40, 20, 24), (216, 72, 72), (152, 32, 56), (248, 136, 120), (88, 16, 40), (232, 208, 176), (184, 136, 104), (128, 88, 72),
              (72, 88, 136), (40, 48, 88), (184, 208, 240), (240, 184, 72), (255, 248, 232), (255, 224, 96), (184, 104, 32)]
tikiutan = mk('Tikiutan', TIKI_PAL, TIKI_SHINY, TIKI_REG, tikiutan_front, tikiutan_back, {'head': (0, 1), 'mask': (0, 1), 'collar': (0, 1)})


# ------------------------------------------------------------------ KURELANI  fairy/grass
LEI_REG = {'body': Region(2, 3, 4, 5), 'hair': Region(6, 7, 4, 7), 'pink': Region(8, 9, None, 9), 'gold': Region(10, 11, 13, 11),
           'white': Region(13, 12, None, 12), 'red': Region(14, 9, None, 9), 'cheek': Region(8, flat=True), 'glow': Region(10, flat=True)}


def lei(cx, cy, rx, ry, t, a0, a1, g, r=5.0, n=12):
    p = []
    regs = ('pink', 'gold', 'white', 'red')
    for k in range(n):
        a = 360 / n * k + (8 if t else 0)
        if a0 <= a % 360 <= a1:
            x, y = around(cx, cy, rx, ry, a)
            p += [D(x, y, *around(cx, cy, rx + 6, ry + 5, a + 14), 2.6, 'hair', g)] + flower(x, y, r, regs[k % 4], 'glow' if k % 4 != 1 else 'red', g)
    return p


def kurelani_front(f):
    t = 1 if f else 0
    p = lei(31.5, 34, 26, 25, t, 175, 365, 'ring') + lei(31.5, 34, 26, 25, t, 0, 4, 'ring')
    # long leaf hair
    p += sym([D(37, 14, 51, 40, 4.6, 'hair', 'hair', -.18), D(35, 14, 44, 44, 4.4, 'hair', 'hair', -.12)])
    # arms like ribbons
    p += [T([(36, 33, 2.4), (46, 34, 2.2), (53, 26 - 2 * t, 1.6)], 'body', 'armr'), T([(27, 33, 2.4), (17, 37, 2.2), (9, 33 + 2 * t, 1.6)], 'body', 'arml')]
    # skirt of leaves and petals
    for x, r in ((13, 'hair'), (50, 'hair'), (20, 'pink'), (43, 'pink'), (26, 'hair'), (37, 'hair'), (31.5, 'pink')):
        p += [D(31.5 + (x - 31.5) * .3, 41, x + (t if x > 31 else -t), 61 - abs(x - 31.5) * .3, 4.6, r, 'skirt')]
    p += [O([(26, 31), (31.5, 29), (37, 31), (36, 38), (39, 45), (31.5, 48), (24, 45), (27, 38)], 'body', 'torso')]
    for x in (23, 27.5, 31.5, 35.5, 40):
        p += flower(x, 45 - abs(x - 31.5) * .12, 3, 'white' if int(x) % 2 else 'gold', 'red', 'belt')
    # head
    p += [O([(21, 19), (24, 11), (31.5, 8), (39, 11), (42, 19), (38, 28), (31.5, 31), (25, 28)], 'body', 'head')]
    p += sym([D(31.5, 9, 43, 18, 4.4, 'hair', 'head', -.2)]) + [D(30, 10, 27, 1, 2.6, 'hair', 'head', .1), D(33, 10, 38, 2, 2.6, 'hair', 'head', -.1)]
    p += sym([E(36.5, 20.5, 2.6, 3.4, 'dark', 'head'), X(35, 19, 'shine', 'head'), X(36, 19, 'shine', 'head'), E(40, 25, 1.8, 1.2, 'cheek', 'head')])
    p += [L([(29, 26), (31.5, 27), (34, 26)], 1, 'dark', 'head')] + flower(22, 12, 6, 'red', 'glow', 'head')
    p += lei(31.5, 34, 26, 25, t, 5, 174, 'ringf')
    return p


def kurelani_back(f):
    t = 1 if f else 0
    p = lei(31.5, 38, 28, 28, t, 0, 360, 'ring', 5.6)
    for x, r in ((10, 'hair'), (53, 'hair'), (19, 'pink'), (44, 'pink'), (27, 'hair'), (36, 'hair')):
        p += [D(31.5 + (x - 31.5) * .3, 48, x, 68, 5.4, r, 'skirt')]
    p += [T([(38, 42, 3), (49, 41, 2.6), (57, 32 - 2 * t, 1.8)], 'body', 'armr'), T([(25, 42, 3), (14, 45, 2.6), (6, 40 + 2 * t, 1.8)], 'body', 'arml')]
    p += [E(31.5, 24, 13, 13, 'hair', 'head')]
    for x, y in ((14, 42), (49, 42), (20, 52), (43, 52), (27, 57), (36, 57)):
        p += [D(31.5 + (x - 31.5) * .5, 20, x, y, 5, 'hair', 'hair')]
    p += [D(30, 13, 26, 2, 3, 'hair', 'head', .1), D(33, 13, 39, 3, 3, 'hair', 'head', -.1)]
    for x, y, r in ((20, 19, 'gold'), (26, 24, 'white'), (37, 24, 'white'), (43, 19, 'gold')):
        p += flower(x, y, 4, r, 'red', 'head')
    return p + flower(31.5, 26, 7, 'red', 'glow', 'head')


LEI_PAL = [(40, 40, 40), (216, 232, 136), (160, 192, 88), (240, 248, 192), (96, 136, 64), (96, 184, 88), (48, 128, 80), (248, 136, 184),
           (184, 64, 120), (255, 216, 80), (216, 144, 40), (200, 200, 232), (255, 255, 255), (232, 64, 80), (248, 168, 112)]
LEI_SHINY = [(32, 32, 56), (176, 216, 248), (120, 160, 216), (224, 244, 255), (72, 96, 160), (72, 128, 208), (48, 72, 160), (184, 144, 248),
             (112, 72, 192), (255, 240, 160), (224, 176, 88), (208, 208, 240), (255, 255, 255), (240, 128, 64), (248, 168, 112)]
kurelani = mk('Kurelani', LEI_PAL, LEI_SHINY, LEI_REG, kurelani_front, kurelani_back, {'head': (0, 1), 'hair': (0, 1)})


# ------------------------------------------------------------------ MAMORIFF  water/fairy
RIFF_REG = {'body': Region(2, 3, 4, 5), 'belly': Region(13, 6, None, 3), 'coral': Region(7, 8, 9, 8), 'teal': Region(10, 11, 12, 11),
            'gold': Region(15, 8, None, 8), 'bubble': Region(12, 10, 13, 10), 'heart': Region(7, flat=True, detail=True), 'spot': Region(3, flat=True, detail=True)}


def coralfin(x, y, dirs, w, g, reg='coral'):
    """branching coral; dirs: (dx, dy, branches) from the root"""
    p = []
    for dx, dy, br in dirs:
        p += [T([(x, y, w), (x + dx * .5, y + dy * .55, w * .8), (x + dx, y + dy, w * .55)], reg, g), E(x + dx, y + dy, w * .7, w * .7, reg, g)]
        for tt, bx, by in br:
            x0, y0 = x + dx * tt, y + dy * tt
            p += [T([(x0, y0, w * .65), (x0 + bx * .6, y0 + by * .5, w * .55), (x0 + bx, y0 + by, w * .45)], reg, g), E(x0 + bx, y0 + by, w * .55, w * .55, reg, g)]
    return p


def mamoriff_front(f):
    t = 1 if f else 0
    p = []
    # tall coral fins above and below
    p += coralfin(39, 20, [(9 + t, -20, [(.45, 8, -5), (.6, -7, -7)]), (19 + t, -11, [(.5, 5, -8)])], 3.2, 'top')
    p += coralfin(40, 47, [(8 + t, 15, [(.5, 7, 3), (.5, -6, 8)]), (18 + t, 8, [(.5, 1, 7)])], 3, 'bottom')
    # frilled tail
    for a in (-55, 55, -30, 30, 0):
        x, y = around(48, 34, 15, 20, a)
        p += [D(46, 34, x - t, y, 5, 'teal', 'tail')]
    # body: a big soft heart lying on its side
    p += [O([(5, 34), (10, 22), (22, 13), (36, 13), (46, 21), (50, 34), (46, 47), (36, 55), (22, 54), (10, 46)], 'body', 'torso')]
    p += [O([(6, 37), (16, 41), (30, 42), (40, 46), (34, 54), (22, 54), (11, 47)], 'belly', 'torso')]
    p += [E(38, 22, 3, 2, 'spot', 'torso'), E(43, 28, 2.2, 1.8, 'spot', 'torso'), E(31, 18, 2, 1.5, 'spot', 'torso')]
    # heart mark
    p += [E(33.5, 29, 3, 2.8, 'heart', 'torso'), E(38.5, 29, 3, 2.8, 'heart', 'torso'), P([(30.6, 30), (41.4, 30), (36, 36.5)], 'heart', 'torso')]
    # little reef on its forehead
    p += coralfin(23, 15, [(-4, -11, [(.5, -5, -4), (.6, 4, -5)]), (6, -9, [])], 2, 'reef', 'gold') + [D(17, 18, 10, 8 - t, 2, 'teal', 'reef'), D(19, 17, 15, 4 + t, 2, 'teal', 'reef')]
    # side fin waves
    p += [O([(26, 40), (33, 39), (41, 45 + 2 * t), (42, 53 + 2 * t), (34, 51 + t), (27, 47)], 'teal', 'fin'), L([(31, 42), (39, 50 + 2 * t)], 1, 'line', 'fin')]
    # face
    p += [E(17, 29, 4, 4.8, 'eyew', 'head'), E(16.2, 29.5, 3, 4, 'iris', 'head'), E(16, 30, 1.6, 2.6, 'pupil', 'head'), X(15, 27, 'shine', 'head'), X(16, 27, 'shine', 'head'), X(15, 28, 'shine', 'head')]
    p += [L([(20, 24), (23, 22)], 1, 'dark', 'head'), L([(21, 27), (24, 26)], 1, 'dark', 'head'), L([(5, 37), (9, 39), (12, 37)], 1, 'dark', 'head'), E(20, 37, 2.6, 1.8, 'heart', 'torso')]
    # healing bubbles
    for x, y, r in ((6, 14, 3), (2.5, 22, 2), (8, 56, 2.6)):
        p += [E(x, y - 2 * t, r, r, 'bubble', 'bubbles')]
    return p


def mamoriff_back(f):
    t = 1 if f else 0
    p = coralfin(25, 24, [(-11 - t, -20, [(.45, -8, -4), (.6, 7, -7)]), (-20 - t, -9, [(.5, -3, -8)]), (2, -21, [(.5, 6, -5)])], 3.8, 'top')
    p += coralfin(42, 22, [(5, -12, [(.5, 5, -5)])], 2.4, 'reef', 'gold')
    p += [O([(62, 42), (57, 28), (44, 18), (28, 17), (14, 26), (8, 42), (12, 58), (22, 68), (48, 68), (58, 57)], 'body', 'torso')]
    p += [O([(62, 46), (50, 50), (40, 60), (42, 68), (54, 64)], 'belly', 'torso')]
    for x, y, r in ((24, 26, 3.4), (18, 35, 2.6), (34, 23, 2.4), (30, 34, 2)):
        p += [E(x, y, r, r * .7, 'spot', 'torso')]
    p += [E(52, 35, 2.8, 4.4, 'iris', 'head'), X(53, 33, 'shine', 'head'), X(53, 34, 'shine', 'head'), L([(48, 30), (46, 28)], 1, 'dark', 'head')]
    for a in (120, 240, 145, 215, 180):
        x, y = around(18, 50, 18, 18, a)
        p += [D(21, 50, x + t, y, 5.4, 'teal', 'tail')]
    p += [O([(38, 46), (30, 45), (22, 54 + t), (24, 62 + t), (33, 60), (39, 54)], 'teal', 'fin')]
    for x, y, r in ((58, 12, 3.4), (62, 22, 2.2)):
        p += [E(x, y - 2 * t, r, r, 'bubble', 'bubbles')]
    return p


RIFF_PAL = [(48, 24, 48), (248, 152, 176), (208, 96, 136), (255, 200, 208), (136, 48, 88), (248, 216, 224), (240, 88, 72), (176, 40, 64),
            (255, 152, 112), (56, 184, 192), (32, 120, 152), (152, 232, 232), (255, 255, 255), (40, 136, 112), (255, 208, 96)]
RIFF_SHINY = [(40, 24, 64), (176, 144, 232), (128, 96, 192), (216, 192, 255), (80, 48, 136), (232, 220, 248), (80, 200, 160), (32, 136, 120),
              (152, 240, 192), (248, 168, 88), (200, 104, 56), (255, 216, 152), (255, 255, 255), (56, 144, 72), (240, 240, 144)]
mamoriff = mk('Mamoriff', RIFF_PAL, RIFF_SHINY, RIFF_REG, mamoriff_front, mamoriff_back, {'reef': (0, 1), 'fin': (0, 0)})


# ------------------------------------------------------------------ MORUDALAS  ghost/grass
WRECK_REG = {'body': Region(2, 3, 4, 5), 'wood': Region(6, 7, 8, 7), 'iron': Region(9, 10, 12, 10), 'gold': Region(11, 7, 13, 7),
             'sail': Region(12, 9, 13, 10), 'glow': Region(14, flat=True), 'rust': Region(15, flat=True, detail=True), 'rope': Region(8, 7, None, 7)}


def wheel(cx, cy, r, t, g='wheel', w=4.0):
    p = []
    for k in range(8):
        a = k * 45 + (11 if t else 0)
        p += [T([(*around(cx, cy, r * .25, r * .25, a), 1.4), (*around(cx, cy, r, r, a), 1.4), (*around(cx, cy, r * 1.42, r * 1.42, a), 1.7)], 'wood', 'spokes')]
    for k in range(16):
        a, b = k * 22.5, (k + 1) * 22.5 + 2
        p += [P([around(cx, cy, r + w / 2, r + w / 2, a), around(cx, cy, r + w / 2, r + w / 2, b), around(cx, cy, r - w / 2, r - w / 2, b), around(cx, cy, r - w / 2, r - w / 2, a)], 'wood', g)]
    for k in range(4):
        x, y = around(cx, cy, r, r, 45 + k * 90)
        p += [E(x, y, 2, 2, 'gold', g)]
    return p


def morudalas_front(f):
    t = 1 if f else 0
    p = []
    # ragged sails like wings
    p += sym([P([(36, 22), (60, 10 + t), (63, 24 + t), (59, 23 + t), (60, 33 + t), (54, 30), (53, 39), (46, 33), (40, 38)], 'sail', 'sail'), L([(40, 24), (60, 13 + t)], 1, 'line', 'sail'), L([(41, 30), (58, 25 + t)], 1, 'line', 'sail')])
    # long weed behind
    p += sym([T([(36, 44, 4), (43, 54, 3.4), (41, 64, 1)], 'body', 'weed'), T([(33, 46, 4), (36, 58, 3), (33, 65, 1)], 'body', 'weed')])
    # anchor: shank and two great flukes
    p += [P([(28.5, 26), (34.5, 26), (35, 54), (28, 54)], 'iron', 'anchor')]
    p += sym([T([(31.5, 55, 4.4), (44, 54, 4), (54, 46, 3.2), (57, 39, 2)], 'iron', 'anchor'), P([(57, 33), (63, 45), (57, 43), (49, 45)], 'iron', 'anchor')])
    p += [P([(31.5, 63), (26, 54), (37, 54)], 'iron', 'anchor')]
    p += [E(44, 54, 2.4, 1.4, 'rust', 'anchor'), E(17, 52, 2, 1.4, 'rust', 'anchor'), E(31, 48, 1.2, 2.4, 'rust', 'anchor')]
    # rope and mane of seaweed
    p += [T([(20, 44, 1.4), (31.5, 47, 1.4), (43, 43, 1.4)], 'rope', 'rope')]
    for x, y in ((12, 44), (51, 44), (17, 50), (46, 50), (23, 46), (40, 46), (28, 52), (35, 52)):
        p += [D(31.5 + (x - 31.5) * .4, 30, x + (t if x > 31 else -t), y, 3.6, 'body', 'mane', .1 if x < 31 else -.1)]
    # ship's wheel as a head, a compass with a burning needle as its eye
    p += wheel(31.5, 20, 13.5, t)
    p += [E(31.5, 20, 8.5, 8.5, 'gold', 'eye'), E(31.5, 20, 6.4, 6.4, 'dark', 'eye')]
    p += [P([(31.5, 14), (34, 20), (31.5, 26), (29, 20)], 'glow', 'eye'), X(31, 19, 'shine', 'eye'), X(31, 20, 'shine', 'eye')]
    p += [X(26, 20, 'glow', 'eye'), X(36, 20, 'glow', 'eye')]
    for a, ln in ((-150, 8), (-35, 7)):
        x, y = around(31.5, 20, 13.5, 13.5, a)
        p += [D(x, y, x + (2 if a > -90 else -2), y + ln + t, 2, 'body', 'drape')]
    return p


def morudalas_back(f):
    t = 1 if f else 0
    p = sym([P([(38, 32), (62, 16 + t), (64, 32 + t), (60, 31 + t), (61, 42 + t), (54, 39), (53, 48), (42, 46)], 'sail', 'sail'), L([(42, 34), (62, 20 + t)], 1, 'line', 'sail')])
    p += [P([(27, 34), (36, 34), (37, 66), (26, 66)], 'iron', 'anchor')]
    p += sym([T([(32, 66, 5), (48, 63, 4.4), (58, 54, 3.4)], 'iron', 'anchor'), P([(60, 42), (66, 56), (58, 53), (50, 55)], 'iron', 'anchor')])
    p += wheel(31.5, 25, 17, t, w=5) + [E(31.5, 25, 8, 8, 'gold', 'eye'), E(31.5, 25, 5, 5, 'wood', 'eye')]
    for x, y in ((8, 56), (55, 56), (14, 62), (49, 62), (21, 60), (42, 60), (27, 67), (36, 67)):
        p += [D(31.5 + (x - 31.5) * .5, 38, x + (t if x > 31 else -t), y, 4.4, 'body', 'mane', .1 if x < 31 else -.1)]
    for a, ln in ((-160, 12), (-60, 11), (-20, 13)):
        x, y = around(31.5, 25, 17, 17, a)
        p += [D(x, y, x, y + ln + t, 2.4, 'body', 'drape')]
    return p


WRECK_PAL = [(16, 24, 40), (40, 152, 136), (24, 104, 112), (104, 208, 168), (16, 64, 80), (160, 100, 64), (96, 56, 48), (208, 152, 96),
             (112, 128, 152), (64, 76, 104), (240, 192, 72), (176, 196, 208), (248, 252, 255), (255, 96, 88), (176, 88, 48)]
WRECK_SHINY = [(32, 16, 24), (200, 72, 96), (144, 40, 80), (248, 136, 144), (88, 24, 56), (184, 180, 192), (112, 108, 136), (232, 232, 240),
               (96, 88, 72), (56, 48, 48), (136, 224, 208), (232, 216, 176), (255, 255, 248), (120, 255, 208), (200, 144, 64)]
morudalas = mk('Morudalas', WRECK_PAL, WRECK_SHINY, WRECK_REG, morudalas_front, morudalas_back, {'eye': (0, 1), 'wheel': (0, 1), 'spokes': (0, 1), 'drape': (0, 1), 'mane': (0, 1)})

MONS7 = [laprarche, maestrara, venuschlund, karnevalero, vulkatunator, koalompus, tikiutan, kurelani, mamoriff, morudalas]
