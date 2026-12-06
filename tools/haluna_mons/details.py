"""Hand-placed details for the Haluna Pokémon of mons2.py and mons3.py, in the style of the GBA games.

Every entry adds a few flat marking regions and extra primitives on top of the front and back
views: toes and claws, spots and stripes, feather and wing veins, scales, extra shine.
The primitives use the same groups as the parts below them, so they move with the animation.
Icons and overworld sprites (mons.SMALL) stay without them, at 32 pixels they would only be noise.

Imported by draw.py, so `python3 tools/haluna_mons/draw.py` draws everything with details.
"""
from engine import Region, E, P, L, X, mirror
import mons
import mons2
import mons3

ALL = {m.name: m for m in mons2.MONS2 + mons3.MONS3}


def sym(prims, axis=32):
    """The primitives plus their mirror image."""
    return prims + mirror(prims, axis)


def rows(xs, y, reg, g=None, rx=1.2, ry=1.0):
    """Small toes or claws in a row."""
    return [E(x, y, rx, ry, reg, g) for x in xs]


def dots(pts, reg, g=None):
    return [X(x, y, reg, g) for x, y in pts]


D = {}


def detail(name, regions):
    def wrap(fn):
        D[name] = (regions, fn)
        return fn
    return wrap


# =============================================================================================
# mons2
# =============================================================================================
@detail('Leili', {'mark': Region(3, flat=True), 'toe': Region(5, flat=True), 'seg': Region(5, flat=True)})
def _leili(view, f):
    if view == 'front':
        return (dots([(21, 23), (27, 22), (33, 23)], 'mark', 'head')
                + [L([(44, 50), (47, 54)], 1, 'seg', 'tail'), L([(48, 44), (52, 47)], 1, 'seg', 'tail'),
                   L([(51, 38), (56, 40)], 1, 'seg', 'tail')]
                + rows((22, 25, 38, 41), 61, 'toe'))
    return ([L([(18, 30), (24, 27)], 1, 'mark', 'head'), L([(36, 26), (42, 29)], 1, 'mark', 'head')]
            + [L([(5, 45), (12, 45)], 1, 'seg', 'tail'), L([(7, 52), (15, 52)], 1, 'seg', 'tail')])


@detail('Hulala', {'vein': Region(7, flat=True), 'skirtline': Region(12, flat=True), 'wingdot': Region(8, flat=True)})
def _hulala(view, f):
    if view == 'front':
        p = sym([L([(22, 27), (8, 25)], 1, 'vein', 'wings'), L([(20, 13), (14, 6)], 1, 'vein', 'wings'),
                 L([(22, 40), (12, 43)], 1, 'vein', 'wings'), X(5, 18, 'wingdot', 'wings'), X(9, 38, 'wingdot', 'wings')])
        p += [L([(x, 47), (x, 56)], 1, 'skirtline', 'skirt') for x in (27, 31, 35)]
        return p
    p = sym([L([(22, 30), (4, 29)], 1, 'vein', 'wings'), L([(20, 12), (14, 4)], 1, 'vein', 'wings'),
             X(4, 20, 'wingdot', 'wings')])
    return p


@detail('Surfli', {'stripe': Region(12, flat=True), 'feather': Region(7, flat=True), 'breast': Region(3, flat=True), 'caphi': Region(7, flat=True)})
def _surfli(view, f):
    if view == 'front':
        return ([L([(15, 46), (22, 42)], 1, 'feather', 'wings'), L([(19, 47), (25, 44)], 1, 'feather', 'wings'),
                 L([(50, 36), (44, 41)], 1, 'feather', 'wings'), L([(53, 33), (46, 39)], 1, 'feather', 'wings')]
                + [L([(8, 51), (54, 51)], 1, 'stripe', 'board')]
                + dots([(29, 40), (30, 41), (35, 42), (36, 41)], 'breast', 'torso')
                + dots([(22, 20), (23, 19), (24, 19)], 'caphi', 'head'))
    return ([L([(14, 32), (22, 38)], 1, 'feather', 'wings'), L([(12, 36), (20, 41)], 1, 'feather', 'wings'),
             L([(50, 32), (42, 38)], 1, 'feather', 'wings'), L([(52, 36), (44, 41)], 1, 'feather', 'wings')]
            + [L([(10, 56), (54, 56)], 1, 'stripe', 'board')]
            + dots([(28, 17), (29, 16), (30, 16)], 'caphi', 'head'))


def arc(x, y, w, reg, g=None, d=1):
    """A small scale or feather arc (an upside-down V when d is -1)."""
    return [L([(x - w, y), (x, y + d), (x + w, y)], 1, reg, g)]


def strokes(pts, reg, g=None):
    """Short slanted strokes for feathers and fur (do not read as little faces like arcs on round backs)."""
    return [L([(x, y), (x + 1, y + 2)], 1, reg, g) for x, y in pts]


def ring(cx, cy, rx, ry, n, reg, g=None, start=0.0):
    import math
    return [X(round(cx + rx * math.cos(start + k * 2 * math.pi / n)), round(cy + ry * math.sin(start + k * 2 * math.pi / n)), reg, g)
            for k in range(n)]


@detail('Brandor', {'scale': Region(3, flat=True), 'wvein': Region(7, flat=True), 'btoe': Region(11, flat=True)})
def _brandor(view, f):
    wing = sym([L([(6, 20), (11, 17)], 1, 'wvein', 'wings'), L([(10, 26), (15, 23)], 1, 'wvein', 'wings'),
                L([(14, 32), (19, 29)], 1, 'wvein', 'wings')])
    if view == 'front':
        return (wing + arc(27, 40, 2, 'scale', 'torso') + arc(37, 40, 2, 'scale', 'torso') + arc(32, 46, 2, 'scale', 'torso')
                + arc(27, 51, 2, 'scale', 'torso') + arc(37, 51, 2, 'scale', 'torso')
                + [L([(27, 57), (27, 59)], 1, 'btoe'), L([(37, 57), (37, 59)], 1, 'btoe')])
    return (wing + [L([(x, 58), (x, 62)], 1, 'wvein', 'tail') for x in (29, 32, 35)]
            + arc(25, 54, 2, 'scale', 'torso') + arc(39, 54, 2, 'scale', 'torso') + arc(32, 56, 2, 'scale', 'torso'))


@detail('Flunki', {'scale': Region(3, flat=True), 'ray': Region(9, flat=True), 'bellyl': Region(7, flat=True)})
def _flunki(view, f):
    if view == 'front':
        return (arc(43, 39, 1, 'scale', 'torso') + arc(44, 44, 1, 'scale', 'torso') + arc(40, 47, 1, 'scale', 'torso')
                + [L([(47, 40), (56, 34)], 1, 'ray', 'tail'), L([(47, 42), (57, 46)], 1, 'ray', 'tail'),
                   L([(24, 52), (26, 56)], 1, 'ray', 'torso'), L([(21, 47), (36, 47)], 1, 'bellyl', 'torso')])
    return ([L([(32, 52), (27, 60)], 1, 'ray', 'tail'), L([(32, 52), (37, 60)], 1, 'ray', 'tail')]
            + sym([L([(22, 30), (8, 25)], 1, 'ray', 'wings'), L([(22, 35), (8, 37)], 1, 'ray', 'wings')])
            + arc(25, 44, 2, 'scale', 'torso') + arc(39, 44, 2, 'scale', 'torso') + arc(32, 50, 2, 'scale', 'torso'))


@detail('Rochvolt', {'edge': Region(4, flat=True), 'gill': Region(5, flat=True)})
def _rochvolt(view, f):
    if view == 'front':
        return sym([L([(4, 33), (19, 25)], 1, 'edge', 'wings'), L([(21, 42), (23, 44)], 1, 'gill', 'wings'),
                    L([(24, 43), (26, 45)], 1, 'gill', 'wings')])
    return sym([L([(5, 33), (20, 23)], 1, 'edge', 'wings')]) + [L([(32, 20), (32, 30)], 1, 'gill', 'wings')]


@detail('Sandoli', {'pore': Region(5, flat=True), 'joint': Region(7, flat=True)})
def _sandoli(view, f):
    if view == 'front':
        return (ring(36, 31, 16, 14, 12, 'pore', 'shell', 0.25)
                + dots([(20, 56), (23, 56), (42, 56), (45, 56)], 'joint', 'legs')
                + [L([(12, 45), (17, 48)], 1, 'joint', 'arms'), L([(44, 46), (49, 48)], 1, 'joint', 'arms')])
    return (ring(32, 35, 20, 17, 14, 'pore', 'shell', 0.2)
            + dots([(16, 58), (21, 58), (43, 58), (48, 58)], 'joint', 'legs')
            + [L([(9, 51), (14, 54)], 1, 'joint', 'arms'), L([(50, 54), (55, 51)], 1, 'joint', 'arms')])


@detail('Duenkrab', {'mossd': Region(10, flat=True), 'crack': Region(5, flat=True), 'joint': Region(7, flat=True)})
def _duenkrab(view, f):
    if view == 'front':
        return (dots([(26, 6), (32, 5), (44, 5), (17, 3), (35, 7)], 'mossd', 'shell')
                + [L([(48, 10), (51, 15), (49, 20)], 1, 'crack', 'shell'), L([(19, 25), (22, 29)], 1, 'crack', 'shell'),
                   L([(8, 41), (12, 46)], 1, 'joint', 'arms'), L([(56, 42), (58, 47)], 1, 'joint', 'arms')]
                + dots([(15, 55), (19, 55), (46, 55), (50, 55)], 'joint', 'legs'))
    return (dots([(22, 6), (30, 5), (42, 6), (12, 20), (47, 5)], 'mossd', 'shell')
            + [L([(44, 14), (48, 20), (46, 24)], 1, 'crack', 'shell'), L([(18, 48), (22, 52)], 1, 'crack', 'shell'),
               L([(6, 48), (10, 53)], 1, 'joint', 'arms'), L([(58, 48), (54, 53)], 1, 'joint', 'arms')]
            + dots([(12, 58), (16, 58), (48, 58), (52, 58)], 'joint', 'legs'))


@detail('Tikiwi', {'grain': Region(3, flat=True), 'vein': Region(7, flat=True), 'paint2': Region(12, flat=True)})
def _tikiwi(view, f):
    if view == 'front':
        return ([L([(20, 31), (21, 37)], 1, 'grain', 'head'), L([(44, 31), (43, 37)], 1, 'grain', 'head'),
                 L([(24, 18), (28, 20)], 1, 'grain', 'head'), L([(37, 20), (41, 18)], 1, 'grain', 'head'),
                 P([(32, 16), (34, 18), (32, 20), (30, 18)], 'paint2', 'head')]
                + [L([(x, 43), (x, 55)], 1, 'vein', 'skirt') for x in (28, 32, 36)]
                + [L([(30, 7), (30, 16)], 1, 'vein', 'head'), L([(34, 7), (34, 16)], 1, 'vein', 'head')])
    return ([L([(20, 28), (21, 37)], 1, 'grain', 'head'), L([(44, 28), (43, 37)], 1, 'grain', 'head'),
             L([(28, 34), (36, 35)], 1, 'grain', 'head'), L([(24, 42), (30, 43)], 1, 'grain', 'head')]
            + [L([(x, 47), (x, 59)], 1, 'vein', 'skirt') for x in (22, 28, 32, 36, 42)]
            + [L([(29, 9), (29, 18)], 1, 'vein', 'head'), L([(35, 9), (35, 18)], 1, 'vein', 'head')])


@detail('Totemoa', {'crack': Region(5, flat=True), 'vein': Region(7, flat=True), 'gem': Region(9, flat=True)})
def _totemoa(view, f):
    if view == 'front':
        return ([L([(42, 12), (44, 16)], 1, 'crack', 'head'), L([(21, 26), (23, 30)], 1, 'crack', 'head'),
                 L([(19, 49), (23, 52)], 1, 'crack', 'torso'), L([(43, 48), (45, 52)], 1, 'crack', 'torso')]
                + sym([L([(19, 35), (7, 35)], 1, 'vein', 'arms'), L([(19, 45), (9, 45)], 1, 'vein', 'arms')])
                + dots([(24, 33), (32, 33), (40, 33)], 'gem', 'torso') + [L([(32, 0), (32, 10)], 1, 'vein', 'head')])
    return ([L([(22, 28), (26, 30)], 1, 'crack', 'head'), L([(40, 44), (44, 47)], 1, 'crack', 'torso'),
             L([(24, 52), (27, 56)], 1, 'crack', 'torso'), L([(40, 12), (43, 15)], 1, 'crack', 'head')]
            + sym([L([(17, 35), (3, 35)], 1, 'vein', 'arms')])
            + dots([(24, 33), (32, 33), (40, 33)], 'gem', 'torso'))


@detail('Gewitti', {'feather': Region(5, flat=True), 'mark': Region(3, flat=True)})
def _gewitti(view, f):
    if view == 'front':
        return (sym([L([(8, 44), (14, 40)], 1, 'feather', 'wings'), L([(12, 47), (17, 43)], 1, 'feather', 'wings')])
                + [E(26, 60, 2, 1, 'beak', 'legs'), E(37, 60, 2, 1, 'beak', 'legs')])
    return (sym([L([(4, 44), (12, 40)], 1, 'feather', 'wings'), L([(8, 48), (15, 44)], 1, 'feather', 'wings')])
            + [L([(26, 40), (32, 44), (38, 40)], 1, 'mark', 'torso')])


def radial(cx, cy, rx, ry, n, r0, r1, reg, g=None, start=0.0, a0=0.0, a1=None):
    """Short lines pointing out from the middle (shell rims, scutes)."""
    import math
    a1 = 2 * math.pi if a1 is None else a1
    out = []
    for k in range(n):
        a = a0 + start + (a1 - a0) * k / n
        c, s_ = math.cos(a), math.sin(a)
        out.append(L([(cx + rx * r0 * c, cy + ry * r0 * s_), (cx + rx * r1 * c, cy + ry * r1 * s_)], 1, reg, g))
    return out


@detail('Donnerfalk', {'vein': Region(4, flat=True)})
def _donnerfalk(view, f):
    tail = [L([(28, 54), (26, 60)], 1, 'vein', 'tail'), L([(36, 54), (38, 60)], 1, 'vein', 'tail')]
    if view == 'front':
        return sym([L([(22, 28), (13, 10)], 1, 'vein', 'wings'), L([(22, 32), (4, 30)], 1, 'vein', 'wings')]) + tail
    return (sym([L([(22, 28), (13, 8)], 1, 'vein', 'wings'), L([(22, 32), (4, 33)], 1, 'vein', 'wings')])
            + [L([(28, 58), (26, 62)], 1, 'vein', 'tail'), L([(36, 58), (38, 62)], 1, 'vein', 'tail')]
            + arc(26, 47, 2, 'vein', 'torso') + arc(38, 47, 2, 'vein', 'torso') + arc(32, 51, 2, 'vein', 'torso'))


@detail('Salzi', {'whisk': Region(5, flat=True), 'toe': Region(5, flat=True), 'ring': Region(3, flat=True), 'tuft': Region(7, flat=True)})
def _salzi(view, f):
    if view == 'front':
        return (dots([(10, 41), (12, 42), (10, 43)], 'whisk', 'head')
                + [L([(24, 60), (24, 62)], 1, 'toe'), L([(27, 60), (27, 62)], 1, 'toe'),
                   L([(39, 60), (39, 62)], 1, 'toe'), L([(42, 60), (42, 62)], 1, 'toe'),
                   L([(50, 47), (49, 52)], 1, 'ring', 'tail'), L([(55, 47), (54, 51)], 1, 'ring', 'tail')]
                + arc(31, 50, 2, 'tuft', 'torso') + arc(31, 54, 2, 'tuft', 'torso'))
    return ([L([(14, 51), (14, 56)], 1, 'ring', 'tail'), L([(20, 51), (20, 56)], 1, 'ring', 'tail')]
            + arc(22, 56, 2, 'ring', 'torso') + arc(42, 57, 2, 'ring', 'torso'))


@detail('Kristoll', {'tuft': Region(7, flat=True), 'toe': Region(5, flat=True), 'fur3': Region(3, flat=True)})
def _kristoll(view, f):
    if view == 'front':
        return (arc(28, 44, 2, 'tuft', 'torso') + arc(36, 44, 2, 'tuft', 'torso') + arc(32, 50, 2, 'tuft', 'torso')
                + sym([L([(x, 59), (x, 63)], 1, 'toe') for x in (18, 22, 26)])
                + sym([L([(7, 42), (12, 45)], 1, 'fur3', 'arms'), L([(7, 46), (11, 48)], 1, 'fur3', 'arms')]))
    return (sym([L([(x, 60), (x, 64)], 1, 'toe') for x in (14, 18, 22)])
            + sym([L([(5, 44), (10, 47)], 1, 'fur3', 'arms'), L([(5, 48), (9, 50)], 1, 'fur3', 'arms')])
            + arc(16, 53, 2, 'fur3', 'torso') + arc(48, 53, 2, 'fur3', 'torso'))


@detail('Mungino', {'inear': Region(15, flat=True), 'toe': Region(5, flat=True), 'tuft': Region(7, flat=True), 'strp': Region(8, flat=True)})
def _mungino(view, f):
    if view == 'front':
        return ([E(19, 21, 1.5, 1.5, 'inear', 'head'), E(41, 21, 1.5, 1.5, 'inear', 'head')]
                + [L([(x, 59), (x, 62)], 1, 'toe') for x in (22, 25, 37, 40)]
                + dots([(21, 49), (23, 49), (39, 49), (41, 49)], 'toe', 'arms')
                + arc(30, 48, 2, 'tuft', 'torso') + arc(30, 52, 2, 'tuft', 'torso'))
    return ([L([(22, 56), (28, 56)], 1, 'strp', 'torso'), L([(38, 56), (44, 56)], 1, 'strp', 'torso'),
             L([(23, 52), (27, 52)], 1, 'strp', 'torso'), L([(39, 52), (43, 52)], 1, 'strp', 'torso')])


@detail('Mungard', {'inear': Region(15, flat=True), 'toe': Region(5, flat=True), 'tuft': Region(7, flat=True),
                    'wrapl': Region(7, flat=True), 'fur3': Region(3, flat=True)})
def _mungard(view, f):
    if view == 'front':
        return ([E(22, 14, 1.5, 1.5, 'inear', 'head'), E(42, 14, 1.5, 1.5, 'inear', 'head')]
                + [L([(5, 30), (13, 30)], 1, 'wrapl', 'arms'), L([(5, 33), (13, 33)], 1, 'wrapl', 'arms'),
                   L([(49, 32), (57, 32)], 1, 'wrapl', 'arms'), L([(49, 35), (57, 35)], 1, 'wrapl', 'arms')]
                + sym([L([(x, 60), (x, 63)], 1, 'toe', 'legs') for x in (21, 24, 27)])
                + [L([(31, 39), (31, 52)], 1, 'tuft', 'torso'), L([(26, 44), (36, 44)], 1, 'tuft', 'torso'),
                   L([(27, 49), (35, 49)], 1, 'tuft', 'torso')])
    return ([L([(9, 38), (19, 38)], 1, 'wrapl', 'arms'), L([(9, 42), (19, 42)], 1, 'wrapl', 'arms'),
             L([(47, 38), (57, 38)], 1, 'wrapl', 'arms'), L([(47, 42), (57, 42)], 1, 'wrapl', 'arms'),
             L([(33, 40), (33, 55)], 1, 'fur3', 'torso')])


@detail('Skraiti', {'ring': Region(5, flat=True), 'shine2': Region(4, flat=True)})
def _skraiti(view, f):
    if view == 'front':
        return ([L([(6, 52), (6, 60)], 1, 'ring', 'tail'), L([(9, 52), (9, 60)], 1, 'ring', 'tail')]
                + dots([(19, 54), (31, 56), (45, 51), (47, 45), (39, 43)], 'shine2', 'torso')
                + dots([(21, 22), (22, 21)], 'shine2', 'head'))
    return dots([(18, 50), (24, 58), (33, 59), (44, 56), (20, 41), (32, 39)], 'shine2', 'torso') + dots([(29, 27), (30, 26), (40, 27)], 'shine2', 'head')


@detail('Skraitor', {'hvein': Region(8, flat=True), 'scale': Region(4, flat=True)})
def _skraitor(view, f):
    if view == 'front':
        return (sym([L([(22, 18), (16, 15)], 1, 'hvein', 'head'), L([(22, 35), (16, 38)], 1, 'hvein', 'head'),
                     L([(21, 24), (14, 22)], 1, 'hvein', 'head')])
                + arc(20, 50, 2, 'scale', 'torso') + arc(34, 56, 2, 'scale', 'torso') + arc(48, 50, 2, 'scale', 'torso'))
    return (sym([L([(21, 18), (12, 13)], 1, 'hvein', 'head'), L([(21, 38), (12, 40)], 1, 'hvein', 'head'),
                 L([(16, 31), (10, 31)], 1, 'hvein', 'head')])
            + arc(20, 52, 2, 'scale', 'torso') + arc(36, 56, 2, 'scale', 'torso') + arc(50, 54, 2, 'scale', 'torso'))


@detail('Honumi', {'spot': Region(3, flat=True), 'finl': Region(3, flat=True), 'plastl': Region(5, flat=True), 'seg': Region(7, flat=True)})
def _honumi(view, f):
    if view == 'front':
        return (dots([(24, 23), (40, 23), (23, 26), (41, 26)], 'spot', 'head')
                + sym([L([(10, 51), (12, 55)], 1, 'finl', 'fins'), L([(14, 51), (16, 55)], 1, 'finl', 'fins')])
                + [L([(x, 53), (x, 57)], 1, 'plastl', 'torso') for x in (26, 32, 38)])
    return (dots([(28, 24), (36, 24), (32, 28), (26, 30), (38, 30)], 'spot', 'head')
            + sym([L([(4, 52), (6, 57)], 1, 'finl', 'fins'), L([(9, 52), (11, 57)], 1, 'finl', 'fins')])
            + radial(32, 46, 22, 16, 16, 0.82, 1.0, 'seg', 'torso', 0.2))


@detail('Honustar', {'rivet': Region(8, flat=True), 'tiny': Region(10, flat=True), 'spot': Region(3, flat=True), 'finl': Region(3, flat=True)})
def _honustar(view, f):
    if view == 'front':
        return (ring(32, 42, 20.5, 13.5, 14, 'rivet', 'torso', 0.1)
                + dots([(20, 38), (44, 46), (22, 48), (42, 36)], 'tiny', 'torso')
                + dots([(25, 20), (39, 20), (24, 23), (40, 23)], 'spot', 'head')
                + sym([L([(4, 47), (6, 53)], 1, 'finl', 'fins'), L([(9, 47), (11, 53)], 1, 'finl', 'fins')]))
    return (ring(32, 42, 24, 15.5, 16, 'rivet', 'torso', 0.1)
            + dots([(18, 36), (46, 48), (20, 50), (44, 34)], 'tiny', 'torso')
            + dots([(28, 16), (36, 16), (32, 20)], 'spot', 'head')
            + sym([L([(4, 49), (6, 56)], 1, 'finl', 'fins'), L([(9, 49), (11, 56)], 1, 'finl', 'fins')]))


@detail('Fruchti', {'vein': Region(4, flat=True), 'inear': Region(7, flat=True), 'toe': Region(5, flat=True), 'tuft': Region(4, flat=True)})
def _fruchti(view, f):
    if view == 'front':
        return (sym([L([(22, 27), (10, 40)], 1, 'vein', 'wings'), L([(22, 30), (16, 43)], 1, 'vein', 'wings'),
                     E(24, 17, 1.2, 2.5, 'inear', 'head')])
                + dots([(27, 56), (29, 56), (35, 56), (37, 56)], 'toe') + arc(27, 37, 2, 'tuft', 'torso'))
    return (sym([L([(22, 28), (6, 42)], 1, 'vein', 'wings'), L([(22, 32), (14, 45)], 1, 'vein', 'wings')])
            + strokes([(27, 40), (36, 40), (31, 46)], 'tuft', 'torso'))


@detail('Drakfru', {'vein': Region(4, flat=True), 'mstr': Region(7, flat=True), 'tuft': Region(4, flat=True), 'claw': Region(12, flat=True)})
def _drakfru(view, f):
    if view == 'front':
        return (sym([L([(22, 24), (10, 34)], 1, 'vein', 'wings'), L([(22, 22), (3, 27)], 1, 'vein', 'wings')])
                + [L([(22, 34), (24, 37)], 1, 'mstr', 'head'), L([(28, 36), (29, 38)], 1, 'mstr', 'head'),
                   L([(36, 36), (35, 38)], 1, 'mstr', 'head'), L([(42, 34), (40, 37)], 1, 'mstr', 'head')]
                + arc(32, 46, 2, 'tuft', 'torso') + arc(28, 50, 2, 'tuft', 'torso') + arc(36, 50, 2, 'tuft', 'torso')
                + dots([(22, 60), (25, 60), (39, 60), (42, 60)], 'claw'))
    return (sym([L([(22, 26), (8, 36)], 1, 'vein', 'wings'), L([(22, 24), (3, 29)], 1, 'vein', 'wings')])
            + [L([(22, 36), (23, 39)], 1, 'mstr', 'head'), L([(30, 38), (30, 40)], 1, 'mstr', 'head'),
               L([(38, 37), (38, 40)], 1, 'mstr', 'head'), L([(43, 35), (41, 38)], 1, 'mstr', 'head')]
            + [E(32, y, 1, 1, 'tuft', 'torso') for y in (45, 50, 55)])


@detail('Schrimpo', {'ray': Region(9, flat=True), 'chi': Region(15, flat=True), 'seg': Region(3, flat=True), 'spot2': Region(10, flat=True)})
def _schrimpo(view, f):
    if view == 'front':
        return ([L([(44, 52), (60, 48)], 1, 'ray', 'tail'), L([(44, 54), (60, 56)], 1, 'ray', 'tail')]
                + dots([(7, 35), (8, 35), (34, 36), (35, 36)], 'chi', 'arms') + arc(24, 30, 3, 'seg', 'head'))
    return ([L([(32, 54), (24, 61)], 1, 'ray', 'tail'), L([(32, 54), (32, 62)], 1, 'ray', 'tail'), L([(32, 54), (40, 61)], 1, 'ray', 'tail')]
            + dots([(10, 34), (11, 34), (50, 34), (51, 34)], 'chi', 'arms')
            + dots([(26, 41), (38, 41), (26, 47), (38, 47), (32, 53)], 'spot2', 'torso'))


@detail('Panzrimp', {'rivet': Region(8, flat=True), 'ray': Region(10, flat=True), 'scr': Region(7, flat=True)})
def _panzrimp(view, f):
    if view == 'front':
        return (dots([(x, y) for x in (22, 26, 30, 34, 38, 42) for y in (39, 53)], 'rivet', 'torso')
                + [L([(42, 52), (62, 48)], 1, 'ray', 'tail'), L([(42, 55), (62, 58)], 1, 'ray', 'tail')]
                + dots([(4, 28), (8, 28), (39, 30), (43, 30)], 'rivet', 'arms')
                + [L([(14, 25), (18, 23)], 1, 'scr', 'head'), L([(24, 36), (28, 35)], 1, 'scr', 'head')])
    return (dots([(x, y) for x in (18, 32, 46) for y in (36, 44, 52)], 'rivet', 'torso')
            + [L([(32, 56), (22, 63)], 1, 'ray', 'tail'), L([(32, 56), (32, 64)], 1, 'ray', 'tail'), L([(32, 56), (42, 63)], 1, 'ray', 'tail')]
            + [L([(24, 24), (28, 22)], 1, 'scr', 'head'), L([(36, 30), (40, 29)], 1, 'scr', 'head')])


@detail('Lavadi', {'spot': Region(3, flat=True), 'crack': Region(9, flat=True), 'toe': Region(5, flat=True), 'hr': Region(12, flat=True)})
def _lavadi(view, f):
    if view == 'front':
        return ([E(44, 44, 1, 1, 'spot', 'tail'), E(48, 41, 1, 1, 'spot', 'tail'), E(50, 46, 1, 1, 'spot', 'tail'),
                 E(35, 27, 1, 1, 'spot', 'head'), E(38, 31, 1, 1, 'spot', 'head')]
                + [L([(30, 25), (32, 28)], 1, 'crack', 'head'), L([(42, 39), (45, 41)], 1, 'crack', 'tail')]
                + dots([(20, 60), (23, 60), (26, 60), (36, 60), (39, 60), (42, 60)], 'toe')
                + [L([(19, 18), (21, 18)], 1, 'hr', 'head'), L([(35, 18), (37, 18)], 1, 'hr', 'head')])
    return ([E(33, y, 1, 1, 'crack', 'head') for y in (28, 33, 38)] + [E(33, y, 1, 1, 'crack', 'torso') for y in (48, 53)]
            + [E(12, 46, 1, 1, 'spot', 'tail'), E(18, 52, 1, 1, 'spot', 'tail'), E(24, 48, 1, 1, 'spot', 'tail')]
            + [L([(21, 18), (24, 18)], 1, 'hr', 'head'), L([(42, 18), (45, 18)], 1, 'hr', 'head')])


@detail('Vulkadrak', {'vein': Region(12, flat=True), 'spot': Region(3, flat=True), 'claw': Region(6, flat=True)})
def _vulkadrak(view, f):
    if view == 'front':
        return (sym([L([(20, 36), (6, 40)], 1, 'vein', 'wings'), L([(22, 38), (14, 42)], 1, 'vein', 'wings')])
                + [E(38, 20, 1, 1, 'spot', 'head'), E(40, 24, 1, 1, 'spot', 'head')]
                + sym([E(21, 42, 1, 1, 'spot', 'torso'), E(21, 47, 1, 1, 'spot', 'torso')])
                + dots([(20, 62), (24, 62), (28, 62), (36, 62), (40, 62), (44, 62), (15, 45), (17, 46), (47, 46), (49, 45)], 'claw'))
    return (sym([L([(22, 16), (3, 40)], 1, 'vein', 'wings'), L([(22, 20), (12, 44)], 1, 'vein', 'wings')])
            + sym([E(24, 40, 1, 1, 'spot', 'torso'), E(22, 50, 1, 1, 'spot', 'torso')])
            + [E(8, 44, 1, 1, 'spot', 'tail'), E(14, 50, 1, 1, 'spot', 'tail'), E(22, 54, 1, 1, 'spot', 'tail')])


@detail('Fackli', {'inear': Region(15, flat=True), 'whisk': Region(5, flat=True), 'toe': Region(5, flat=True),
                   'band': Region(3, flat=True), 'stud': Region(10, flat=True)})
def _fackli(view, f):
    if view == 'front':
        return (sym([E(19, 23, 1.2, 2.5, 'inear', 'head')]) + dots([(24, 37), (25, 38), (36, 37), (35, 38)], 'whisk', 'head')
                + [L([(x, 59), (x, 61)], 1, 'toe') for x in (22, 25, 37, 40)] + dots([(24, 55), (26, 55), (35, 55), (37, 55)], 'toe')
                + [L([(46, 41), (48, 45)], 1, 'band', 'tail')] + dots([(24, 41), (28, 41), (32, 41), (36, 41)], 'stud', 'head'))
    return (arc(28, 52, 2, 'band', 'torso') + arc(38, 52, 2, 'band', 'torso') + [L([(16, 46), (20, 49)], 1, 'band', 'tail')]
            + dots([(24, 44), (30, 44), (36, 44), (42, 44)], 'stud', 'head'))


@detail('Fackelhund', {'inear': Region(15, flat=True), 'whisk': Region(5, flat=True), 'patch': Region(3, flat=True),
                        'stud': Region(10, flat=True), 'toe': Region(5, flat=True)})
def _fackelhund(view, f):
    if view == 'front':
        return ([E(19, 18, 1.2, 2.5, 'inear', 'head'), E(30, 18, 1.2, 2.5, 'inear', 'head')]
                + dots([(14, 34), (16, 35), (14, 36)], 'whisk', 'head')
                + [E(40, 38, 2, 1.5, 'patch', 'torso'), E(45, 44, 1.5, 1.2, 'patch', 'torso'), L([(50, 36), (52, 40)], 1, 'patch', 'tail')]
                + dots([(18, 40), (22, 40), (26, 40), (30, 40)], 'stud', 'head'))
    return ([E(30, 44, 3, 2, 'patch', 'torso'), E(38, 49, 2, 1.5, 'patch', 'torso'), L([(14, 40), (18, 43)], 1, 'patch', 'tail')]
            + sym([L([(x, 61), (x, 64)], 1, 'toe') for x in (19, 22, 25)]))


def _segs(boxes, reg, g='torso'):
    return [E(b[0] + 3, b[1] + 3, 1, 1, reg, g) for b in boxes]


@detail('Tausi', {'hspot': Region(10, flat=True), 'sshine': Region(4, flat=True)})
def _tausi(view, f):
    if view == 'front':
        return ([E(19, 33, 1, 1, 'hspot', 'head'), E(29, 31, 1, 1, 'hspot', 'head')]
                + _segs([(20, 45), (26, 51), (34, 53), (42, 51)], 'sshine'))
    return ([E(34, 30, 1, 1, 'hspot', 'head'), E(45, 30, 1, 1, 'hspot', 'head'), E(39, 35, 1, 1, 'hspot', 'head')]
            + _segs([(33, 44), (27, 52), (17, 54), (7, 52)], 'sshine'))


@detail('Tausendra', {'hspot': Region(10, flat=True), 'sshine': Region(4, flat=True)})
def _tausendra(view, f):
    if view == 'front':
        return ([E(25, 15, 1, 1, 'hspot', 'head'), E(39, 15, 1, 1, 'hspot', 'head'), E(32, 14, 1, 1, 'hspot', 'head')]
                + _segs([(19, 30), (15, 38), (17, 46), (25, 52), (35, 54), (45, 54)], 'sshine'))
    return ([E(32, 16, 1, 1, 'hspot', 'head'), E(44, 16, 1, 1, 'hspot', 'head'), E(38, 20, 1, 1, 'hspot', 'head')]
            + _segs([(32, 27), (36, 37), (32, 47), (22, 53), (10, 55), (0, 53)], 'sshine'))


@detail('Horni', {'pit': Region(3, flat=True), 'hr': Region(12, flat=True), 'cyan': Region(10, flat=True)})
def _horni(view, f):
    if view == 'front':
        return (dots([(22, 49), (26, 52), (38, 52), (42, 49), (20, 44), (44, 44)], 'pit', 'torso')
                + [L([(30, 14), (34, 14)], 1, 'hr', 'head'), L([(30, 19), (34, 19)], 1, 'hr', 'head')])
    return (dots([(20, 40), (24, 47), (20, 51), (44, 40), (40, 47), (44, 51)], 'pit', 'torso')
            + [L([(31, 10), (35, 10)], 1, 'hr', 'head'), L([(31, 16), (35, 16)], 1, 'hr', 'head')]
            + [E(25, 41, 3, 2, 'cyan', 'torso'), E(39, 41, 3, 2, 'cyan', 'torso')])


@detail('Hornkaefer', {'pit': Region(3, flat=True), 'hr': Region(12, flat=True)})
def _hornkaefer(view, f):
    if view == 'front':
        return (dots([(18, 50), (24, 53), (40, 53), (46, 50), (16, 37), (48, 37), (21, 41), (43, 41)], 'pit', 'torso')
                + [L([(29, 8), (35, 8)], 1, 'hr', 'head'), L([(29, 14), (36, 14)], 1, 'hr', 'head')])
    return (dots([(16, 48), (22, 52), (42, 52), (48, 48), (20, 30), (44, 30), (26, 48), (38, 48)], 'pit', 'torso')
            + [L([(30, 6), (35, 6)], 1, 'hr', 'head'), L([(30, 12), (35, 12)], 1, 'hr', 'head')])


@detail('Staubi', {'speck': Region(3, flat=True), 'fold': Region(9, flat=True)})
def _staubi(view, f):
    if view == 'front':
        return (dots([(20, 33), (44, 40), (22, 47), (42, 31), (30, 27), (35, 45)], 'speck', 'torso')
                + [L([(24, 53), (26, 60)], 1, 'fold', 'tail'), L([(32, 55), (32, 61)], 1, 'fold', 'tail'), L([(40, 53), (38, 60)], 1, 'fold', 'tail')])
    return (dots([(28, 36), (36, 38), (22, 50), (44, 50), (34, 52), (46, 34), (18, 34)], 'speck', 'torso')
            + [L([(20, 56), (22, 62)], 1, 'fold', 'tail'), L([(32, 57), (32, 63)], 1, 'fold', 'tail'), L([(44, 56), (42, 62)], 1, 'fold', 'tail')])


@detail('Staubspuk', {'gem': Region(10, flat=True), 'crack': Region(12, flat=True), 'speck': Region(3, flat=True), 'fold': Region(9, flat=True)})
def _staubspuk(view, f):
    if view == 'front':
        return (dots([(20, 18), (28, 18), (36, 18), (44, 18)], 'gem', 'head')
                + [L([(16, 26), (19, 29)], 1, 'crack', 'head'), L([(47, 38), (44, 41)], 1, 'crack', 'head')]
                + dots([(20, 48), (44, 48)], 'speck', 'torso')
                + [L([(14, 53), (16, 60)], 1, 'fold', 'tail'), L([(32, 55), (32, 62)], 1, 'fold', 'tail'), L([(50, 53), (48, 60)], 1, 'fold', 'tail')])
    return (dots([(18, 19), (26, 19), (34, 19), (42, 19), (48, 19)], 'gem', 'head')
            + dots([(18, 40), (48, 36), (36, 48), (26, 28)], 'speck', 'torso')
            + [L([(12, 55), (14, 62)], 1, 'fold', 'tail'), L([(32, 56), (32, 63)], 1, 'fold', 'tail'), L([(52, 55), (50, 62)], 1, 'fold', 'tail')])


@detail('Quallmi', {'rimd': Region(5, flat=True), 'tband': Region(9, flat=True)})
def _quallmi(view, f):
    if view == 'front':
        return (dots([(x, 39) for x in range(19, 45, 4)], 'rimd', 'head')
                + [L([(x - 1, y), (x + 1, y)], 1, 'tband', 'tent') for x in (22, 28, 34, 40) for y in (46, 52, 58)])
    return dots([(x, 41) for x in range(17, 49, 4)], 'rimd', 'head')


def plus(x, y, reg, g=None):
    return dots([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], reg, g)


@detail('Eisqualle', {'rimd': Region(5, flat=True), 'tband': Region(9, flat=True), 'frost': Region(13, flat=True)})
def _eisqualle(view, f):
    if view == 'front':
        return (dots([(x, 42) for x in range(13, 53, 4)], 'rimd', 'head')
                + [L([(x, y), (x + 2, y)], 1, 'tband', 'tent') for x in (14, 22, 30, 38, 46) for y in (48, 54, 60)]
                + plus(16, 31, 'frost', 'head') + plus(48, 31, 'frost', 'head'))
    return (dots([(x, 44) for x in range(11, 55, 4)], 'rimd', 'head')
            + plus(14, 31, 'frost', 'head') + plus(50, 31, 'frost', 'head') + plus(32, 43, 'frost', 'head'))


@detail('Sirupi', {'waffle': Region(11, flat=True), 'dripr': Region(6, flat=True), 'dripb': Region(8, flat=True)})
def _sirupi(view, f):
    if view == 'front':
        return ([L([(26, 47), (25, 59)], 1, 'waffle', 'torso'), L([(32, 47), (32, 59)], 1, 'waffle', 'torso'),
                 L([(38, 47), (39, 59)], 1, 'waffle', 'torso')]
                + [L([(20, 40), (20, 43)], 1, 'dripr', 'head'), L([(27, 41), (27, 44)], 1, 'dripr', 'head'),
                   L([(40, 42), (40, 45)], 1, 'dripb', 'head')])
    return ([L([(25, 49), (24, 61)], 1, 'waffle', 'torso'), L([(32, 49), (32, 61)], 1, 'waffle', 'torso'),
             L([(39, 49), (40, 61)], 1, 'waffle', 'torso')]
            + [L([(22, 42), (22, 46)], 1, 'dripr', 'head'), L([(30, 42), (30, 45)], 1, 'dripr', 'head'),
               L([(42, 44), (42, 47)], 1, 'dripb', 'head')])


@detail('Sirupfee', {'vein': Region(3, flat=True), 'waffle': Region(11, flat=True)})
def _sirupfee(view, f):
    if view == 'front':
        return (sym([L([(22, 24), (6, 18)], 1, 'vein', 'wings'), L([(22, 28), (8, 36)], 1, 'vein', 'wings')])
                + [L([(x, 45), (x, 51)], 1, 'waffle', 'torso') for x in (27, 32, 37)])
    return (sym([L([(22, 22), (4, 14)], 1, 'vein', 'wings'), L([(22, 28), (6, 38)], 1, 'vein', 'wings')])
            + [L([(x, 47), (x, 53)], 1, 'waffle', 'torso') for x in (26, 32, 38)])


@detail('Wurmi', {'grain': Region(11, flat=True), 'speck': Region(3, flat=True), 'ray': Region(9, flat=True)})
def _wurmi(view, f):
    if view == 'front':
        return (dots([(14, 58), (20, 60), (42, 60), (50, 58), (24, 57), (46, 61)], 'grain', 'ground')
                + dots([(23, 23), (41, 23), (22, 30), (42, 30)], 'speck', 'head')
                + [L([(15, 20), (21, 24)], 1, 'ray', 'head'), L([(49, 20), (43, 24)], 1, 'ray', 'head')])
    return (dots([(12, 60), (20, 62), (44, 62), (52, 60), (26, 59)], 'grain', 'ground')
            + dots([(26, 24), (38, 24), (32, 30), (24, 34), (40, 34)], 'speck', 'head')
            + [L([(11, 18), (19, 24)], 1, 'ray', 'head'), L([(53, 18), (45, 24)], 1, 'ray', 'head')])


@detail('Duendrache', {'grain': Region(11, flat=True), 'speck': Region(3, flat=True), 'ray': Region(9, flat=True)})
def _duendrache(view, f):
    if view == 'front':
        return (dots([(10, 60), (18, 62), (44, 62), (54, 60), (36, 63)], 'grain', 'ground')
                + dots([(14, 54), (26, 56), (38, 54), (46, 48), (44, 36), (47, 30)], 'speck', 'torso')
                + dots([(44, 20), (46, 25), (41, 26)], 'speck', 'head') + [L([(50, 17), (58, 20)], 1, 'ray', 'head')])
    return (dots([(8, 62), (20, 63), (46, 63), (56, 62)], 'grain', 'ground')
            + dots([(20, 16), (26, 22), (34, 18), (22, 26)], 'speck', 'head')
            + dots([(24, 54), (36, 56), (48, 54), (52, 44), (20, 36)], 'speck', 'torso'))


def _gills(x0, x1, y, reg='gill', g='head'):
    return [L([(x, y), (x, y + 1)], 1, reg, g) for x in range(x0, x1 + 1, 3)]


@detail('Spukpilz', {'gill': Region(5, flat=True), 'fiber': Region(7, flat=True), 'wfold': Region(12, flat=True)})
def _spukpilz(view, f):
    folds = [L([(26, 56), (27, 62)], 1, 'wfold', 'tail'), L([(32, 57), (32, 63)], 1, 'wfold', 'tail'), L([(38, 56), (37, 62)], 1, 'wfold', 'tail')]
    if view == 'front':
        return _gills(17, 47, 34) + [L([(25, 39), (25, 53)], 1, 'fiber', 'torso'), L([(39, 39), (39, 53)], 1, 'fiber', 'torso')] + folds
    return _gills(13, 51, 38) + [L([(x, 41), (x, 57)], 1, 'fiber', 'torso') for x in (26, 32, 38)] + folds


@detail('Moderpilz', {'gill': Region(5, flat=True), 'fiber': Region(7, flat=True), 'wfold': Region(12, flat=True)})
def _moderpilz(view, f):
    folds = [L([(18, 56), (20, 63)], 1, 'wfold', 'tail'), L([(32, 57), (32, 64)], 1, 'wfold', 'tail'), L([(46, 56), (44, 63)], 1, 'wfold', 'tail')]
    if view == 'front':
        return (_gills(9, 55, 35) + [L([(22, 38), (22, 54)], 1, 'fiber', 'torso'), L([(42, 38), (42, 54)], 1, 'fiber', 'torso'),
                                     L([(10, 38), (18, 38)], 1, 'fiber', 'arms'), L([(46, 38), (54, 38)], 1, 'fiber', 'arms')] + folds)
    return _gills(7, 57, 39) + [L([(x, 42), (x, 58)], 1, 'fiber', 'torso') for x in (24, 32, 40)] + folds


@detail('Nauti', {'growth': Region(3, flat=True), 'suck': Region(9, flat=True)})
def _nauti(view, f):
    if view == 'front':
        return (ring(37, 33, 12, 12, 22, 'growth', 'shell')
                + dots([(13, 43), (17, 43), (13, 47), (17, 47), (13, 51), (17, 51)], 'suck', 'tent')
                + dots([(25, 36), (27, 40), (24, 45)], 'suck', 'head'))
    return (ring(36, 35, 15, 16, 26, 'growth', 'shell')
            + dots([(17, 54), (25, 54), (33, 54), (17, 57), (25, 57), (33, 57)], 'suck', 'tent'))


@detail('Nautilor', {'growth': Region(3, flat=True), 'suck': Region(9, flat=True)})
def _nautilor(view, f):
    if view == 'front':
        return (ring(40, 31, 14, 14, 26, 'growth', 'shell')
                + dots([(x, y) for x in (8, 13) for y in (42, 46, 50, 54)], 'suck', 'tent')
                + dots([(20, 40), (24, 44), (18, 46)], 'suck', 'head'))
    return (ring(37, 33, 17, 18, 30, 'growth', 'shell')
            + dots([(x, y) for x in (12, 20, 28, 36) for y in (55, 58)], 'suck', 'tent'))


@detail('Kueki', {'feather': Region(3, flat=True), 'tvein': Region(11, flat=True), 'tuft': Region(7, flat=True)})
def _kueki(view, f):
    if view == 'front':
        return (sym([L([(15, 46), (20, 43)], 1, 'feather', 'wings'), L([(16, 49), (21, 46)], 1, 'feather', 'wings')])
                + [L([(44, 46), (52, 34)], 1, 'tvein', 'tail'), L([(46, 48), (55, 42)], 1, 'tvein', 'tail')]
                + arc(28, 44, 2, 'tuft', 'torso') + arc(33, 47, 2, 'tuft', 'torso') + arc(29, 50, 2, 'tuft', 'torso')
                + [E(26, 60, 2, 1, 'beak', 'legs'), E(37, 60, 2, 1, 'beak', 'legs')])
    return ([L([(22, 46), (14, 32)], 1, 'tvein', 'tail'), L([(20, 48), (11, 42)], 1, 'tvein', 'tail')]
            + strokes([(26, 42), (36, 42), (31, 47), (25, 51), (38, 51)], 'feather', 'torso'))


@detail('Hahnoa', {'feather': Region(3, flat=True), 'tvein': Region(11, flat=True), 'tuft': Region(7, flat=True)})
def _hahnoa(view, f):
    if view == 'front':
        return ([L([(6, 42), (14, 38)], 1, 'feather', 'wings'), L([(7, 46), (16, 42)], 1, 'feather', 'wings'),
                 L([(10, 49), (18, 46)], 1, 'feather', 'wings'), L([(56, 42), (48, 39)], 1, 'feather', 'wings'),
                 L([(56, 46), (47, 43)], 1, 'feather', 'wings')]
                + [L([(46, 38), (50, 20)], 1, 'tvein', 'tail'), L([(46, 40), (56, 28)], 1, 'tvein', 'tail'),
                   L([(46, 41), (58, 36)], 1, 'tvein', 'tail')]
                + arc(26, 42, 2, 'tuft', 'torso') + arc(32, 45, 2, 'tuft', 'torso') + arc(27, 49, 2, 'tuft', 'torso')
                + arc(33, 52, 2, 'tuft', 'torso')
                + [E(24, 62, 2.5, 1, 'beak', 'legs'), E(40, 62, 2.5, 1, 'beak', 'legs')])
    return (sym([L([(4, 44), (12, 40)], 1, 'feather', 'wings'), L([(6, 48), (15, 44)], 1, 'feather', 'wings')], 33)
            + [L([(20, 38), (16, 18)], 1, 'tvein', 'tail'), L([(20, 40), (10, 28)], 1, 'tvein', 'tail'),
               L([(20, 41), (6, 36)], 1, 'tvein', 'tail')]
            + strokes([(26, 42), (40, 42), (33, 47), (24, 52), (42, 52), (33, 55)], 'feather', 'torso'))


@detail('Banani', {'inear': Region(7, flat=True), 'vein': Region(9, flat=True), 'bline': Region(11, flat=True),
                   'toe': Region(5, flat=True), 'tuft': Region(3, flat=True)})
def _banani(view, f):
    if view == 'front':
        return ([E(17, 30, 1.2, 2, 'inear', 'head'), E(43, 30, 1.2, 2, 'inear', 'head'),
                 L([(29, 19), (24, 13)], 1, 'vein', 'head'), L([(31, 19), (36, 13)], 1, 'vein', 'head'),
                 L([(46, 38), (52, 28)], 1, 'bline', 'arms'),
                 L([(20, 24), (22, 26)], 1, 'tuft', 'head'), L([(40, 24), (38, 26)], 1, 'tuft', 'head')]
                + [L([(x, 58), (x, 61)], 1, 'toe') for x in (22, 25, 37, 40)])
    return ([L([(32, 20), (26, 13)], 1, 'vein', 'head'), L([(34, 20), (40, 13)], 1, 'vein', 'head')]
            + strokes([(26, 28), (39, 28), (32, 34)], 'tuft', 'head') + strokes([(27, 48), (37, 48)], 'tuft', 'torso'))


@detail('Banaffe', {'vein': Region(9, flat=True), 'tuft': Region(7, flat=True), 'bdot': Region(8, flat=True),
                    'toe': Region(5, flat=True), 'bline': Region(11, flat=True), 'back': Region(3, flat=True)})
def _banaffe(view, f):
    if view == 'front':
        return ([L([(30, 12), (23, 5)], 1, 'vein', 'head'), L([(34, 12), (41, 5)], 1, 'vein', 'head')]
                + arc(32, 42, 3, 'tuft', 'torso') + arc(32, 46, 3, 'tuft', 'torso')
                + dots([(20, 50), (28, 50), (36, 50), (44, 50)], 'bdot', 'torso')
                + sym([L([(x, 59), (x, 63)], 1, 'toe') for x in (18, 22, 26)])
                + [L([(3, 57), (9, 51)], 1, 'bline', 'arms'), L([(55, 51), (61, 57)], 1, 'bline', 'arms')])
    return ([L([(30, 12), (22, 5)], 1, 'vein', 'head'), L([(34, 12), (42, 5)], 1, 'vein', 'head')]
            + strokes([(20, 34), (43, 34), (26, 42), (37, 42)], 'back', 'torso')
            + dots([(18, 52), (26, 52), (38, 52), (46, 52)], 'bdot', 'torso')
            + sym([L([(x, 60), (x, 64)], 1, 'toe') for x in (16, 20, 24)]))


@detail('Aali', {'lspot': Region(4, flat=True), 'ray': Region(12, flat=True)})
def _aali(view, f):
    if view == 'front':
        return (dots([(22, 47), (36, 46), (42, 56), (12, 57), (26, 58)], 'lspot', 'torso')
                + [L([(36, 24), (39, 17)], 1, 'ray', 'head'), L([(38, 25), (41, 19)], 1, 'ray', 'head'), L([(1, 56), (5, 56)], 1, 'ray', 'tail')]
                + dots([(20, 24), (36, 32)], 'lspot', 'head'))
    return (dots([(20, 52), (36, 58), (44, 48), (52, 58), (24, 44)], 'lspot', 'torso')
            + [L([(42, 22), (45, 13)], 1, 'ray', 'head'), L([(45, 23), (48, 15)], 1, 'ray', 'head')]
            + dots([(30, 22), (40, 26), (34, 32)], 'lspot', 'head'))


@detail('Nachtaal', {'lspot': Region(4, flat=True)})
def _nachtaal(view, f):
    if view == 'front':
        return (dots([(8, 60), (18, 61), (32, 58), (46, 52), (52, 42), (44, 32)], 'lspot', 'torso')
                + dots([(37, 26), (38, 17)], 'lspot', 'head'))
    return (dots([(20, 52), (30, 58), (44, 62), (56, 60), (14, 40), (18, 30)], 'lspot', 'torso')
            + dots([(30, 14), (42, 14), (36, 20), (28, 24), (44, 24)], 'lspot', 'head'))


# =============================================================================================
# apply
# =============================================================================================
def _wrap(base, name, view):
    regions, fn = D[name]

    def v(f):
        p = base(f)
        if mons.SMALL:
            return p
        return p + fn(view, f)
    return v


for _name in D:
    _m = ALL[_name]
    for _k, _r in D[_name][0].items():
        assert _k not in _m.regions, (_name, _k)
        _r.detail = True
    _base_regions = _m.regions
    _m.regions = dict(_m.regions)
    _m.regions.update(D[_name][0])
    _views = dict(_m.views)
    _m.plain_views = dict(_m.views)
    _m.plain_regions = _base_regions
    _front, _back = _views['front'], _views['back']
    _views['front'] = _wrap(_front, _name, 'front')
    _views['back'] = _wrap(_back, _name, 'back')
    if _views.get('side') is _front:
        _views['side'] = _front      # overworld side view stays plain
    _m.views = _views
