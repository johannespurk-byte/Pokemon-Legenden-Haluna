"""Haluna battle backgrounds: paints the island scenes and turns them into GBA tiles.

    python3 tools/haluna_battle/backgrounds.py [preview.png]

Every scene is 256x112 pixels (the part of BG3 above the text box) with the two battle platforms
at the same places as the vanilla ones. Output per scene in graphics/battle_environment/haluna/<scene>/:
tiles.png (4bpp), map.bin (64x32 tilemap, banks 2-4) and palette.pal (3 x 16 colours).
src/haluna_battle_bg.c picks the scene from the battle environment and the island.
"""
import math
import os
import random
import struct
import sys

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'graphics', 'battle_environment', 'haluna')
W, H = 256, 112
ENEMY = (175.5, 63.5, 63, 15.5)
PLAYER = (63.5, 117.5, 63, 16)

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


class Canvas:
    def __init__(self):
        self.im = Image.new('RGB', (W, H), (255, 0, 255))
        self.d = ImageDraw.Draw(self.im)

    # vertical gradient through a list of colours, ordered dithering between neighbours
    def grad(self, y0, y1, cols, x0=0, x1=W):
        px = self.im.load()
        n = len(cols) - 1
        for y in range(y0, y1):
            t = (y - y0) / max(1, (y1 - y0 - 1)) * n
            i = min(int(t), n - 1)
            f = t - i
            for x in range(x0, x1):
                px[x, y] = cols[i + 1] if f * 16 > BAYER[y % 4][x % 4] + 0.5 else cols[i]

    def ell(self, cx, cy, rx, ry, col):
        self.d.ellipse([round(cx - rx), round(cy - ry), round(cx + rx) - 1, round(cy + ry) - 1], fill=col)

    def poly(self, pts, col):
        self.d.polygon([(round(x), round(y)) for x, y in pts], fill=col)

    def line(self, pts, col, w=1):
        self.d.line([(round(x), round(y)) for x, y in pts], fill=col, width=w)

    def px(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            self.im.putpixel((int(x), int(y)), col)

    def layer(self, draw, outline):
        """Draws with draw(Canvas) on a fresh layer and pastes it with a 1px outline."""
        lay = Canvas()
        lay.im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        lay.d = ImageDraw.Draw(lay.im)
        draw(lay)
        a = lay.im.load()
        base = self.im.load()
        for y in range(H):
            for x in range(W):
                if a[x, y][3]:
                    base[x, y] = a[x, y][:3]
                elif outline is not None:
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if 0 <= nx < W and 0 <= ny < H and a[nx, ny][3]:
                            base[x, y] = outline
                            break


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ------------------------------------------------------------------------------------------ parts
def cloud(c, x, y, w, white, shade):
    r = random.Random(x * 31 + y)
    blobs = [(x + i * w / 5, y - r.randint(0, 4), r.randint(5, 8)) for i in range(6)]
    for bx, by, br in blobs:
        c.ell(bx, by + 2, br + 1, br * 0.7, shade)
    for bx, by, br in blobs:
        c.ell(bx, by, br, br * 0.65, white)


def platform(c, spec, rim, fill, light, dots=None, seed=1):
    cx, cy, rx, ry = spec
    c.ell(cx, cy, rx, ry, rim)
    c.ell(cx, cy - 0.5, rx - 2, ry - 2, fill)
    c.ell(cx - 6, cy - 3, rx - 14, ry - 7, light)
    if dots:
        r = random.Random(seed)
        for _ in range(int(rx * 1.1)):
            a = r.random() * 2 * math.pi
            d = math.sqrt(r.random())
            c.px(cx + math.cos(a) * d * (rx - 6), cy + math.sin(a) * d * (ry - 4), dots)


def island(c, x, y, w, h, col, palm_col=None):
    c.ell(x, y, w, h, col)
    if palm_col:
        for dx in (-w * 0.3, w * 0.25):
            bx, by = x + dx, y - h + 1
            c.line([(bx, by), (bx + 1, by - 6)], palm_col, 1)
            c.line([(bx - 3, by - 5), (bx + 1, by - 7), (bx + 5, by - 5)], palm_col, 1)


# ------------------------------------------------------------------------------------------ scenes
SKY = [rgb('4878d0'), rgb('5c90e0'), rgb('78a8e8'), rgb('98c4f0'), rgb('c0e0f8')]
WHITE, CSHADE = rgb('f8f8f8'), rgb('b8d0f0')


# Scenes with depth (src/haluna_battle_scene.c) are drawn M pixels wider on both sides, because the
# camera swings. Lines above GROUND are the backdrop and stay together; the lines below turn around
# the pivot, so everything there has to lie flat on the ground. The first lines ("top" in
# DEPTH_SCENES) move on their own: clouds that drift, or a ceiling that is near the camera. Nothing
# may cross the border between them and the backdrop.
M = 16
GROUND = 52
DW = W + 2 * M


class Wide(Canvas):
    """Canvas with both margins; x = 0 of the scene is at pixel M."""
    def __init__(self):
        self.im = Image.new('RGB', (DW, H), (255, 0, 255))
        self.d = ImageDraw.Draw(self.im)

    def grad(self, y0, y1, cols, x0=0, x1=DW):
        super().grad(y0, y1, cols, x0, x1)

    def px(self, x, y, col):
        if 0 <= x < DW and 0 <= y < H:
            self.im.putpixel((int(x), int(y)), col)


def sky_clouds(c, clouds, shade):
    for x, y, w in clouds:
        cloud(c, x, y, w, WHITE, shade)


def far_sea(c, y0, y1, cols, glitter, seed=21):
    """a band of water up to the horizon: short sparkles that grow towards the front"""
    c.grad(y0, y1, cols)
    r = random.Random(seed)
    for y in range(y0, y1 - 1):
        for _ in range(16):
            x, ln = r.randint(0, DW), r.randint(1, 2 + (y - y0))
            c.line([(x, y), (x + ln, y)], glitter[r.randint(0, 2)])


def ground(c, cols, dark, light, detail, grooves=22, ripples=True):
    """Ground in perspective: grooves that run to the vanishing point, ripples further apart in front."""
    c.grad(GROUND, H, cols)
    if not detail:      # the second half of the map is nearly empty to save tiles
        return
    px = c.im.load()
    vx, vy = M + 120, 30
    for k in range(-26, 27) if grooves else ():
        for y in range(54, H):
            t = (y - vy) / (H - vy)
            x = vx + k * grooves * t + math.sin(y / 5 + k) * 0.7 * t
            if 0 <= x < DW and (y * 7 + k * 5) % 23 > 5:
                px[int(x), y] = dark if k % 2 else light
    y, step = 55.0, 1.6
    while ripples and y < H:
        for x in range(DW):
            yy = int(y + math.sin(x / (10 + step * 3) + y) * step * 0.35)
            if 53 <= yy < H and (x * 3 + int(y) * 11) % 41 < 30:
                px[x, yy] = dark
        step *= 1.42
        y += step


def tufts(c, cols, seed, n=230, big=4.5):
    """Grass. The three colours are cycled, which looks like wind running over the meadow."""
    r = random.Random(seed)
    spots = sorted((54 + 58 * r.random() ** 1.3, r.randint(0, DW)) for _ in range(n))
    for y, x in spots:
        h = 1 + big * (y - 50) / 62
        col = cols[int((x + y * 1.5) // 15) % 3]
        c.line([(x, y), (x + 1, y - h)], col)
        if h > 2.5:
            c.line([(x + 2, y), (x + 3 + h / 4, y - h * 0.7)], col)


def flowers(c, spots):
    for x, y, col in spots:
        f = (y - 40) / 50
        c.ell(x, y, 1.6 * f + 0.6, 1.3 * f + 0.6, col)
        c.px(x, y, rgb('f8e070'))


def platforms_at(c, rim, fill, light, dots):
    for spec, seed in ((ENEMY, 1), (PLAYER, 2)):
        cx, cy, rx, ry = spec
        c.ell(cx + M + 1, cy + 2, rx, ry, rim)
        platform(c, (cx + M, cy, rx, ry), rim, fill, light, dots, seed)


def small_palm(c, x, y, h, lean):
    trunk, trunk_d, leaf, leaf_d = rgb('a07040'), rgb('684828'), rgb('48b048'), rgb('2c7838')
    pts = [(x + lean * (i / 8) ** 1.6, y - h * i / 8) for i in range(9)]
    c.line([(a + 1, b) for a, b in pts], trunk_d, 3)
    c.line(pts, trunk, 2)
    tx, ty = pts[-1]
    for ang, ln in ((-175, 13), (-140, 12), (-45, 12), (-8, 13), (25, 10), (155, 10)):
        a = math.radians(ang)
        ex, ey = tx + math.cos(a) * ln, ty + math.sin(a) * ln * 0.4 + ln * 0.45
        mx, my = (tx + ex) / 2, (ty + ey) / 2 - 3
        c.poly([(tx, ty - 1), (mx, my - 1), (ex, ey), (mx, my + 3)], leaf_d)
        c.line([(tx, ty - 1), (mx, my), (ex, ey)], leaf, 2)


def depth_meadow(c, full, glitter, wind):
    c.grad(0, 42, [rgb('4878d0'), rgb('5c90e0'), rgb('88b0e8'), rgb('c0e0f8')])
    sky_clouds(c, ((6, 13, 40), (100, 10, 54), (196, 14, 44), (268, 11, 30)), CSHADE)
    far_sea(c, 42, 53, [rgb('3890d0'), rgb('2878c0')], glitter)
    island(c, 112, 43, 24, 5, rgb('488868'), rgb('305848'))
    island(c, 262, 43, 16, 4, rgb('488868'))
    for x, rx, ry in ((20, 60, 8), (130, 70, 4), (250, 64, 9)):     # hills at the edge of the meadow
        c.ell(x, 52, rx, ry, rgb('58a850'))
        c.ell(x - 4, 53, rx - 6, ry - 2, rgb('70c060'))
    c.d.rectangle([0, 49, DW, 52], fill=rgb('70c060'))
    small_palm(c, 24, 49, 20, 8)
    small_palm(c, 134, 50, 19, 6)
    small_palm(c, 266, 49, 20, -8)
    ground(c, [rgb('88d070'), rgb('70c060'), rgb('58a850')], 0, 0, False)
    if full:
        tufts(c, wind, 5)
        platforms_at(c, rgb('388040'), rgb('60b058'), rgb('78c868'), rgb('488868'))
        flowers(c, [(x, y, rgb(h)) for x, y, h in (
            (46, 64, 'f85868'), (90, 58, 'f8f8f8'), (112, 78, 'f8d048'), (24, 82, 'f8f8f8'), (262, 88, 'f85868'),
            (160, 94, 'f85868'), (196, 102, 'f8f8f8'), (244, 106, 'f8d048'), (140, 104, 'f8d048'), (8, 60, 'f8d048'))])


def depth_beach(c, full, glitter, surf):
    c.grad(0, 42, [rgb('4080d8'), rgb('5c98e8'), rgb('88b8f0'), rgb('c0e0f8')])
    sky_clouds(c, ((10, 12, 44), (112, 10, 58), (188, 14, 34), (244, 11, 46)), rgb('c0e0f8'))
    far_sea(c, 42, 50, [rgb('3890d0'), rgb('2878c0')], glitter)
    island(c, 246, 43, 24, 6, rgb('58a890'))
    island(c, 262, 43, 12, 9, rgb('58a890'))
    island(c, 110, 42, 12, 2, rgb('58a890'))
    c.d.rectangle([0, 43, DW, 43], fill=glitter[2])
    sand = [rgb('f8e8b0'), rgb('f0d898'), rgb('e8c880')]
    ground(c, sand, rgb('e0c078'), rgb('f8f0c8'), full)
    px = c.im.load()
    for x in range(DW):      # surf: three rows of cycled colours roll onto the sand
        y = 47 + round(math.sin(x / 11) * 0.8 + math.sin(x / 29))
        for k in range(3):
            px[x, y + k] = surf[k]
        for yy in range(y + 3, 53):
            px[x, yy] = rgb('d8b870') if yy < y + 4 else sand[0]
    if full:     # shells, starfish and pebbles: small behind, big in front
        for x, y, kind in ((40, 62, 0), (104, 58, 1), (262, 60, 0), (150, 88, 2), (266, 90, 0), (196, 101, 1),
                           (244, 106, 2), (30, 78, 1), (172, 104, 0)):
            f = (y - 40) / 40
            if kind == 0:
                c.ell(x, y, 2.6 * f + 0.6, 1.5 * f + 0.6, rgb('f8a8b8'))
                c.line([(x, y - f), (x, y + f * 0.6)], WHITE)
            elif kind == 1:
                c.ell(x + 1, y + 1, 2.2 * f + 0.6, 1.2 * f + 0.6, rgb('c8a060'))
                c.ell(x, y, 2 * f + 0.6, 1.2 * f + 0.5, rgb('a07040'))
            else:
                for ang in range(0, 360, 72):
                    a = math.radians(ang - 90)
                    c.line([(x, y), (x + math.cos(a) * 4 * f, y + math.sin(a) * 2.2 * f)], rgb('f8a8b8'), 2)
        platforms_at(c, rgb('c8a060'), rgb('e8d090'), rgb('f8e8b8'), rgb('c8a060'))
    # palms at the edge of the beach, their feet on the last line of the backdrop
    c.ell(24, 52, 26, 4, rgb('2c7838'))
    c.ell(28, 51, 18, 2, rgb('48b048'))
    small_palm(c, 18, 50, 21, 8)
    small_palm(c, 36, 50, 18, 8)
    c.ell(DW - 12, 52, 18, 3, rgb('2c7838'))
    small_palm(c, DW - 14, 50, 20, -9)


def depth_ocean(c, full, glitter, foam):
    c.grad(0, 46, SKY)
    sky_clouds(c, ((20, 12, 50), (120, 10, 44), (200, 14, 56)), CSHADE)
    island(c, 56, 45, 24, 7, rgb('407860'), rgb('305848'))
    island(c, 100, 45, 14, 3, rgb('5888a0'))
    island(c, 268, 45, 18, 5, rgb('407860'), rgb('305848'))
    c.grad(44, H, [rgb('58b0e0'), rgb('3898d0'), rgb('2880c0'), rgb('2068a8'), rgb('185898')])
    c.poly([(130, 45), (142, 45), (140, 48), (132, 48)], rgb('305848'))      # a sailing boat far away
    c.poly([(136, 33), (136, 43), (143, 43)], WHITE)
    c.poly([(134, 35), (134, 43), (130, 43)], CSHADE)
    if not full:
        return
    r = random.Random(9)     # sparkles and swell: short and dense behind, long and loose in front
    y = 46.0
    while y < H:
        f = (y - 40) / 72
        for _ in range(int(13 - 6 * f)):
            x, ln = r.randint(-8, DW), r.randint(2, 4 + int(16 * f))
            yy = y + r.random() * (1 + 3 * f)
            c.line([(x, yy), (x + ln, yy)], glitter[r.randint(0, 2)])
            if f > 0.45:
                c.line([(x + 2, yy + 1), (x + ln - 2, yy + 1)], rgb('185898'))
        y += 1.2 + 4.5 * f
    for spec in (ENEMY, PLAYER):       # rings of foam that spread outwards
        cx, cy, rx, ry = spec
        cx += M
        for k in range(3):
            c.ell(cx, cy, rx - k * 2, ry - k, foam[(3 - k) % 3])
        c.ell(cx, cy, rx - 6, ry - 3, rgb('70c8f0'))
        c.ell(cx, cy + 1, rx - 12, ry - 5, rgb('48a8e0'))
        c.ell(cx - 8, cy - 2, rx - 30, ry - 10, rgb('70c8f0'))


def lava_pool(c, x, y, rx, ry, lava, rim):
    c.ell(x, y, rx + 2, ry + 1, rim)
    for k in range(3):
        c.ell(x, y, rx * (1 - k * 0.3), ry * (1 - k * 0.3), lava[(3 - k) % 3])


def depth_volcano(c, full, embers, lava):
    c.grad(0, 52, [rgb('382848'), rgb('603050'), rgb('a04848'), rgb('e07040'), rgb('f8a050')])
    for i, (x, y, rx) in enumerate(((54, 9, 26), (86, 7, 24), (112, 10, 18), (30, 6, 16), (210, 8, 22), (236, 6, 14))):
        c.ell(x, y, rx, 5, rgb('604858') if i % 2 else rgb('786070'))
    rock, edge = rgb('2c2030'), rgb('5c3c48')
    c.poly([(-20, 54), (14, 36), (40, 44), (62, 39), (110, 54)], rgb('583448'))
    c.poly([(170, 54), (222, 40), (246, 45), (270, 37), (DW + 20, 54)], rgb('583448'))
    c.poly([(52, 54), (120, 19), (142, 19), (214, 54)], rock)
    c.line([(120, 19), (52, 54)], edge)
    c.line([(142, 19), (214, 54)], edge)
    for x, y, x2, y2 in ((110, 30, 92, 44), (154, 31, 176, 46), (140, 32, 146, 46)):
        c.line([(x, y), (x2, y2)], edge)
    px = c.im.load()
    c.poly([(120, 19), (142, 19), (137, 25), (125, 25)], lava[0])
    for y in range(22, 54):      # the stream flows down: rows of cycled colours
        x = 130 + math.sin(y / 5) * 2 - (y - 22) * 0.7
        for dx in range(2 + (y - 18) // 12):
            px[int(x) + dx, y] = lava[(-(y // 2)) % 3]
    r = random.Random(11)
    for _ in range(34):
        c.px(r.randint(0, DW - 1), r.randint(18, 48), embers[r.randint(0, 2)])
    ground(c, [rgb('50404c'), rgb('403440'), rgb('342834')], rgb('241c24'), rgb('5c4c58'), full, 30)
    if full:
        for y in range(52, 62):   # the stream ends in a pool
            for dx in range(4 + (y - 52)):
                px[int(108 - (y - 52) * 1.2) + dx, y] = lava[(-(y // 2)) % 3]
        lava_pool(c, 103, 63, 17, 3.2, lava, rgb('241c24'))
        lava_pool(c, 24, 74, 15, 3.6, lava, rgb('241c24'))
        lava_pool(c, 160, 92, 20, 4.5, lava, rgb('241c24'))
        lava_pool(c, 252, 100, 26, 6, lava, rgb('241c24'))
        for x, y in ((50, 84), (128, 76), (206, 94), (130, 104), (262, 84)):     # cracks
            f = (y - 40) / 40
            c.line([(x - 8 * f, y + f), (x - 3 * f, y - f), (x + 3 * f, y + f), (x + 9 * f, y)], lava[1])
            c.line([(x - 3 * f, y - f), (x - f, y - 3 * f)], lava[2])
        platforms_at(c, rgb('241c24'), rgb('5c4c58'), rgb('706070'), rgb('a04848'))


def depth_jungle(c, full, fireflies, wind):
    dark, mid, leaf, lite = rgb('1c4028'), rgb('2c5c34'), rgb('387040'), rgb('4c8c48')
    c.grad(0, H, [rgb('1c4028'), rgb('245030'), rgb('306838')])
    r = random.Random(13)
    for x in range(-4, DW + 12, 13):     # bushes far behind
        c.ell(x, 50, r.randint(9, 14), r.randint(7, 13), mid)
    for x, w in ((34, 7), (78, 4), (118, 5), (172, 4), (206, 6), (262, 8)):    # trunks
        c.d.rectangle([x, 20, x + w, 52], fill=rgb('4c4830'))
        c.line([(x + 1, 20), (x + 1, 52)], rgb('6c6438'))
        c.ell(x + w / 2, 53, w * 1.3, 3, rgb('4c4830'))
    for x in (56, 140, 226):             # light that falls through the leaves
        c.poly([(x, 20), (x + 8, 20), (x + 24, 53), (x + 8, 53)], rgb('5c9c58'))
    for x in range(-4, DW + 12, 15):
        c.ell(x, 21 + r.randint(0, 2), 12, r.randint(4, 7), mid)
    for x in range(4, DW + 12, 24):
        c.ell(x + r.randint(-4, 4), 52, r.randint(10, 15), r.randint(4, 8), leaf)
    for x in range(2, DW + 8, 18):
        c.ell(x + r.randint(-3, 3), 27, 7, 3, leaf if x % 4 else dark)
    # the ceiling of leaves is near the camera and ends with line 19
    c.d.rectangle([0, 0, DW, 19], fill=mid)
    for x in range(0, DW + 12, 14):
        c.ell(x + r.randint(-3, 3), r.randint(11, 14), 8, 4, dark)
        c.ell(x + 5, r.randint(9, 12), 8, 4, mid)
    for x in range(-4, DW + 12, 11):
        c.ell(x, r.randint(0, 5), 10, r.randint(5, 8), leaf)
    for x in range(0, DW + 12, 21):
        c.ell(x, r.randint(-2, 3), 9, 5, lite)
    for x in range(10, DW, 34):          # vines
        x += r.randint(-6, 6)
        ln = r.randint(12, 18)
        c.line([(x, 0), (x + 1, ln)], rgb('68a848'))
        for yy in range(3, ln, 5):
            c.ell(x + (3 if yy % 2 else -1), yy, 2, 1.5, rgb('80c058'))
    for _ in range(30):
        x, y = r.randint(0, DW - 2), r.randint(26, 50)
        c.line([(x, y), (x + 1, y)], fireflies[r.randint(0, 2)])
    ground(c, [rgb('406c34'), rgb('38602e'), rgb('2e5226')], 0, 0, False)
    if full:
        for x, y, rx, ry in ((76, 62, 14, 3), (158, 92, 22, 5), (246, 94, 26, 6)):     # spots of light
            c.ell(x, y, rx, ry, rgb('5c8c40'))
        tufts(c, wind, 7, 220, 5.5)
        platforms_at(c, rgb('2c4a24'), rgb('6c9a48'), rgb('88b458'), rgb('a0c868'))
        for x, y in ((30, 70), (136, 100), (210, 104)):      # mushrooms
            f = (y - 40) / 50
            c.line([(x, y), (x, y - 3 * f)], rgb('f0e0c0'), 2)
            c.ell(x + 0.5, y - 3 * f, 3 * f + 1, 2 * f + 0.5, rgb('e06848'))


def crystals(c, x, y, s, cyc, dark):
    """A cluster whose facets are cycled, so a gleam runs over it."""
    for k, (dx, h, w) in enumerate(((-9, 13, 3.5), (8, 12, 3.5), (0, 22, 5), (-4, 9, 3), (13, 7, 2.5))):
        dx, h, w = dx * s, h * s, w * s
        top, lean = y - h, dx * 0.35
        c.poly([(x + dx - w, y), (x + dx + lean, top), (x + dx + w, y)], cyc[k % 3])
        c.poly([(x + dx + w * 0.2, y), (x + dx + lean, top), (x + dx + w, y)], dark)
        c.line([(x + dx - w * 0.3, y - 1), (x + dx + lean, top + 2)], cyc[(k + 1) % 3])


def depth_cave(c, full, cyan, pink):
    c.grad(0, 53, [rgb('202030'), rgb('2c2c40'), rgb('383850'), rgb('50506c')])
    r = random.Random(17)
    for x, w in ((30, 26), (92, 18), (150, 30), (222, 22), (280, 26)):     # columns far behind
        c.poly([(x - w / 2, 24), (x - w / 5, 38), (x - w / 2 - 4, 53), (x + w / 2 + 4, 53), (x + w / 5, 38), (x + w / 2, 24)], rgb('302c44'))
        c.line([(x - w / 2, 24), (x - w / 5, 38), (x - w / 2 - 4, 53)], rgb('585470'))
    for _ in range(40):
        c.px(r.randint(0, DW - 1), r.randint(26, 50), rgb('6c6c90'))
    px = c.im.load()
    for y in range(24, 34):      # the wall fades into the dark
        for x in range(DW):
            if BAYER[y % 4][x % 4] >= (y - 23) * 1.6:
                px[x, y] = rgb('202030')
    c.d.rectangle([0, 0, DW, 23], fill=rgb('202030'))     # ceiling near the camera, ends with line 23
    x = -4
    while x < DW:
        w, h = r.randint(9, 18), r.randint(10, 22)
        c.poly([(x, 0), (x + w, 0), (x + w / 2 + 1, h)], rgb('3c3850'))
        c.line([(x + 1, 0), (x + w / 2, h - 1)], rgb('6c6888'))
        x += w + r.randint(0, 5)
    c.d.rectangle([0, 0, DW, 2], fill=rgb('3c3850'))
    for x, s, cyc, dk in ((46, 1.0, cyan, rgb('48a0c0')), (120, 0.7, pink, rgb('b060a8')), (70, 0.5, pink, rgb('b060a8')),
                          (190, 0.5, cyan, rgb('48a0c0')), (264, 1.0, pink, rgb('b060a8')), (238, 0.6, cyan, rgb('48a0c0'))):
        crystals(c, x, 52, s, cyc, dk)
    ground(c, [rgb('484460'), rgb('3c3850'), rgb('2c2840')], rgb('242034'), rgb('585470'), full, 30)
    if full:
        for x, y, rx, ry, col in ((60, 64, 20, 3, 0), (150, 94, 24, 5, 0), (256, 102, 22, 5, 1)):   # puddles that mirror the crystals
            cyc, dk = (cyan, rgb('48a0c0')) if col == 0 else (pink, rgb('b060a8'))
            c.ell(x, y, rx + 2, ry + 1, rgb('242034'))
            c.ell(x, y, rx, ry, rgb('306080') if col == 0 else rgb('604070'))
            for k in range(3):
                c.line([(x - rx * 0.6 + k * rx * 0.3, y - ry * 0.5 + k * ry * 0.5), (x + k * rx * 0.25, y - ry * 0.5 + k * ry * 0.5)], cyc[k])
        platforms_at(c, rgb('1c1a28'), rgb('585470'), rgb('6c6888'), rgb('9090b0'))
        for x, y, cyc, dk in ((18, 76, pink, rgb('b060a8')), (124, 80, cyan, rgb('48a0c0')), (206, 100, pink, rgb('b060a8'))):
            crystals(c, x, y, (y - 30) / 130, cyc, dk)


def coral(c, x, y, s, col, dark):
    for ang, ln in ((-90, 20), (-62, 17), (-118, 17), (-38, 12), (-142, 12)):
        a = math.radians(ang)
        ex, ey = x + math.cos(a) * ln * s, y + math.sin(a) * ln * s
        c.line([(x + 1, y), (ex + 1, ey)], dark, 3)
        c.line([(x, y), (ex, ey)], col, 2)
        for side in (-0.7, 0.7):
            mx, my = x + math.cos(a) * ln * s * 0.6, y + math.sin(a) * ln * s * 0.6
            c.line([(mx, my), (mx + math.cos(a + side) * 6 * s, my + math.sin(a + side) * 6 * s)], col, 2)


def depth_reef(c, full, bubbles, caustic):
    c.grad(0, 53, [rgb('68c8f0'), rgb('48a8e0'), rgb('3088d0'), rgb('2870b8')])
    for x in (30, 92, 160, 236):
        c.poly([(x, 0), (x + 14, 0), (x + 30, 53), (x + 10, 53)], rgb('58b8e8'))
    for x, rx, ry in ((10, 40, 16), (84, 30, 9), (150, 36, 13), (222, 34, 8), (278, 34, 17)):     # reef far behind
        c.ell(x, 54, rx, ry, rgb('2868a8'))
        c.ell(x + rx * 0.4, 54, rx * 0.5, ry * 1.25, rgb('2868a8'))
    for x, y in ((118, 20), (126, 24), (134, 19), (128, 15), (142, 23)):     # a shoal
        c.ell(x, y, 3, 1.6, rgb('f8d860'))
        c.poly([(x + 2, y), (x + 5, y - 2), (x + 5, y + 2)], rgb('f8d860'))
    for x, h in ((62, 26), (69, 18), (184, 14), (214, 20), (221, 28)):       # seaweed, sways with the waves
        pts = [(x + math.sin(k * 1.1 + x) * 2.4, 52 - h * k / 8) for k in range(9)]
        c.line(pts, rgb('2c8050'), 3)
        c.line(pts, rgb('58b868'), 1)
    coral(c, 26, 53, 1.0, rgb('f87898'), rgb('b84870'))
    coral(c, 116, 53, 0.7, rgb('f8a050'), rgb('c06838'))
    coral(c, 150, 53, 0.45, rgb('f87898'), rgb('b84870'))
    coral(c, 262, 53, 1.05, rgb('f8a050'), rgb('c06838'))
    coral(c, 240, 53, 0.6, rgb('f87898'), rgb('b84870'))
    for x, y0, y1 in ((48, 8, 46), (102, 14, 48), (200, 6, 44), (246, 4, 30)):  # bubbles rise: cycled upwards
        for i, y in enumerate(range(y0, y1, 5)):
            bx = x + math.sin(y / 4) * 2
            c.ell(bx, y, 1.5, 1.5, bubbles[i % 3])
    ground(c, [rgb('d8c890'), rgb('c8b478'), rgb('b8a068')], rgb('b09860'), rgb('e0d4a0'), full, 0)
    if full:
        r = random.Random(19)    # light nets on the sand
        for _ in range(54):
            y = 55 + 56 * r.random() ** 1.2
            f, x = (y - 44) / 60, r.randint(0, DW)
            c.line([(x - 9 * f, y), (x - 3 * f, y - 2 * f), (x + 4 * f, y - f), (x + 10 * f, y + f)], caustic[r.randint(0, 2)])
        platforms_at(c, rgb('a08850'), rgb('d8c890'), rgb('e8dcb0'), rgb('a08850'))
        for x, y, col, dk in ((134, 84, 'f87898', 'b84870'), (248, 102, 'f8a050', 'c06838'), (26, 78, 'f8a050', 'c06838')):
            f = (y - 40) / 50        # sea stars
            for ang in range(0, 360, 72):
                a = math.radians(ang - 90)
                c.line([(x, y + 1), (x + math.cos(a) * 5 * f, y + 1 + math.sin(a) * 2.6 * f)], rgb(dk), 2)
                c.line([(x, y), (x + math.cos(a) * 5 * f, y + math.sin(a) * 2.6 * f)], rgb(col), 2)


def depth_peak(c, full, snow, mist):
    c.grad(0, 53, [rgb('3868c0'), rgb('5888d8'), rgb('80a8e8'), rgb('b0d0f0'), rgb('e0f0f8')])
    sky_clouds(c, ((22, 12, 44), (124, 13, 50), (216, 10, 46)), CSHADE)
    far, near, cap = rgb('98b0d8'), rgb('7890b8'), rgb('f0f8f8')
    c.poly([(-10, 54), (30, 32), (66, 46), (100, 30), (150, 50), (196, 33), (240, 48), (276, 31), (DW + 20, 50), (DW + 20, 54)], far)
    for x, y, w in ((58, 25, 42), (146, 24, 46), (256, 25, 44)):
        c.poly([(x - w, 54), (x, y), (x + w, 54)], near)
        c.poly([(x, y), (x + w, 54), (x + w * 0.35, 54), (x + 3, y + 10)], rgb('60789c'))
        c.poly([(x, y), (x - 13, y + 9), (x - 7, y + 8), (x - 3, y + 12), (x + 2, y + 8), (x + 7, y + 11), (x + 12, y + 8)], cap)
    r = random.Random(29)        # a sea of clouds below the summit; its edge is cycled and seems to roll
    for x in range(-6, DW + 12, 15):
        c.ell(x, 50 + r.randint(0, 2), 13, r.randint(4, 7), mist[(x // 15) % 3])
    for x in range(0, DW + 12, 13):
        c.ell(x, 53, 12, 4, cap)
    ground(c, [rgb('a89480'), rgb('988878'), rgb('786858')], rgb('685848'), rgb('b8a490'), full, 34)
    if full:
        for x, y, rx, ry in ((40, 60, 26, 3), (112, 68, 16, 3), (152, 94, 26, 5), (262, 92, 22, 5), (14, 84, 18, 4), (222, 106, 20, 4)):
            c.ell(x, y + 1, rx, ry, rgb('685848'))
            c.ell(x, y, rx, ry, CSHADE)
            c.ell(x - 1, y - 0.5, rx - 2, ry - 1, cap)
            for _ in range(int(rx * 0.7)):
                a, d = r.random() * 6.28, r.random() * 0.75
                c.px(x + math.cos(a) * d * rx, y + math.sin(a) * d * ry, snow[r.randint(0, 2)])
        platforms_at(c, rgb('544638'), rgb('a89480'), rgb('c0ac98'), rgb('544638'))


def cols(*h):
    return [rgb(x) for x in h]


# top: the first lines that move on their own, top_row: the ground line they move with (0: backdrop),
# drift: how far they float, wave: lines of the backdrop sway (water, hot air), swell: the ground too.
# Two sets of three colours are cycled; nothing else in the scene may use these colours.
DEPTH_SCENES = {
    'meadow': dict(fn=depth_meadow, top=24, drift=9, glitter=cols('a8e0f8', '60b8e8', '40a0d8'), flow=cols('a0e080', '50a050', '409048')),
    'beach': dict(fn=depth_beach, top=24, drift=9, glitter=cols('a8e0f8', '60b8e8', '40a0d8'), flow=cols('f0f8f8', 'c0f0f8', '80d0f0')),
    'ocean': dict(fn=depth_ocean, top=24, drift=9, swell=1, glitter=cols('a8e0f8', '68c0e8', '3088c8'), flow=cols('f0f8f8', 'c0f0f8', '80d8f8')),
    'volcano': dict(fn=depth_volcano, top=16, drift=8, wave=1, glitter=cols('f8d070', 'e88848', 'b85048'), flow=cols('f8e058', 'f89028', 'e05020')),
    'jungle': dict(fn=depth_jungle, top=20, top_row=104, glitter=cols('f0f890', 'a0c060', '406840'), flow=cols('78b050', '5c9040', '487838')),
    'cave': dict(fn=depth_cave, top=24, top_row=104, glitter=cols('d8f8f8', '88e8f0', '60c0d8'), flow=cols('f8d8f0', 'f0a8e0', 'd080c8')),
    'reef': dict(fn=depth_reef, wave=3, glitter=cols('e8f8f8', 'a0e0f8', '70d0f8'), flow=cols('f8f0c8', 'e8d8a8', 'd0c088')),
    'peak': dict(fn=depth_peak, top=24, drift=9, glitter=cols('f8f8f0', 'd0e8f8', 'a0c8f0'), flow=cols('e8f0f8', 'd8e8f0', 'c8d8f0')),
}


def depth_picture(scene):
    """256x224: the scene, below it the second half of the 512 pixel wide map. The second half
    continues the scene at both edges and has no platforms (evolutions are shown in front of it)."""
    shots = []
    for full in (True, False):
        c = Wide()
        scene['fn'](c, full, scene['glitter'], scene['flow'])
        shots.append(c.im)
    full, plain = shots
    out = Image.new('RGB', (W, H * 2))
    out.paste(full.crop((M, 0, M + W, H)), (0, 0))
    out.paste(plain.crop((M, 0, M + W, H)), (0, H))
    out.paste(full.crop((M + W, 0, 2 * M + W, H)), (0, H))
    out.paste(full.crop((0, 0, M, H)), (W - M, H))
    return out


def write_depth_header():
    """src/data/haluna_battle_depth.h: what src/haluna_battle_scene.c has to know about the scenes"""
    def rgb5(c):
        return '{%s}' % ', '.join('RGB(%d, %d, %d)' % tuple(v >> 3 for v in x) for x in c)
    with open(os.path.join(ROOT, 'src', 'data', 'haluna_battle_depth.h'), 'w', newline='\n') as f:
        f.write('// Written by tools/haluna_battle/backgrounds.py, do not edit.\n\n'
                'static const struct HalunaBattleDepth sDepths[HALUNA_SCENE_COUNT] =\n{\n')
        for name in SCENES:
            s = DEPTH_SCENES[name]
            f.write('    [HALUNA_SCENE_%s] =\n    {\n' % name.upper())
            for key, val in (('top', s.get('top', 0)), ('topRow', s.get('top_row', 0)), ('drift', s.get('drift', 0)),
                             ('wave', s.get('wave', 0)), ('swell', s.get('swell', 0)), ('groundTop', GROUND), ('pivot', 78),
                             ('glitter', rgb5(s['glitter'])), ('flow', rgb5(s['flow']))):
                f.write('        .%s = %s,\n' % (key, val))
            f.write('    },\n')
        f.write('};\n')


# ------------------------------------------------------------------------------------------ intro strips
# 256x48, drawn over the bottom of the scene at the start of a battle and wiped away; they repeat
# horizontally, so everything is drawn twice (x and x - 256).
class Strip(Canvas):
    def __init__(self):
        self.im = Image.new('RGB', (W, 48), KEY)
        self.d = ImageDraw.Draw(self.im)

    def wrap(self, fn):
        for off in (0, -W, W):
            fn(off)


def strip_bushes(c, leaf, leaf_d, flower, seed):
    r = random.Random(seed)
    items = [(r.randint(0, W), r.randint(10, 18)) for _ in range(14)]
    def draw(off):
        for x, rr in items:
            c.ell(x + off, 46, rr + 2, rr + 4, leaf_d)
        for x, rr in items:
            c.ell(x + off, 47, rr, rr + 2, leaf)
            for k in range(3):
                a = x + off + (k - 1) * rr * 0.6
                c.line([(a, 46), (a + (k - 1) * 4, 46 - rr)], leaf_d, 1)
        if flower:
            for x, rr in items[::3]:
                c.ell(x + off + 4, 46 - rr, 3, 2.5, flower)
                c.px(x + off + 4, 46 - rr, rgb('f8e070'))
    c.wrap(draw)


def strip_meadow(c):
    strip_bushes(c, rgb('48b048'), rgb('2c7838'), rgb('f85868'), 31)


def strip_jungle(c):
    r = random.Random(37)
    leaves = [(r.randint(0, W), r.randint(8, 30), r.choice((-1, 1))) for _ in range(16)]
    def draw(off):
        for x, h, d in leaves:
            c.poly([(x + off, 48), (x + off + d * 22, 48 - h), (x + off + d * 30, 48 - h + 8), (x + off + 10, 48)], rgb('2c5c34'))
            c.line([(x + off + 2, 48), (x + off + d * 24, 48 - h + 3)], rgb('4c8c48'), 1)
    c.wrap(draw)


def strip_beach(c):
    def draw(off):
        pts = [(x + off, 22 + math.sin(x / 16 * math.pi) * 6) for x in range(0, W + 1, 4)]
        c.poly(pts + [(W + off, 48), (off, 48)], rgb('3898d0'))
        pts2 = [(x + off, 28 + math.sin(x / 16 * math.pi + 1) * 5) for x in range(0, W + 1, 4)]
        c.poly(pts2 + [(W + off, 48), (off, 48)], rgb('2880c0'))
        for x in range(0, W, 32):
            c.ell(x + off + 8, 18, 9, 4, rgb('f8f8f8'))
            c.ell(x + off + 14, 21, 6, 3, rgb('a8e0f8'))
    c.wrap(draw)


def strip_ocean(c):
    def draw(off):
        for k, (y0, col) in enumerate(((14, rgb('58b0e0')), (24, rgb('2880c0')), (34, rgb('185898')))):
            pts = [(x + off, y0 + math.sin(x / 20 * math.pi + k) * 5) for x in range(0, W + 1, 4)]
            c.poly(pts + [(W + off, 48), (off, 48)], col)
            for x in range(0, W, 40):
                c.line([(x + off + k * 9, y0 - 3), (x + off + k * 9 + 10, y0 - 5)], rgb('f8f8f8'), 2)
    c.wrap(draw)


def strip_volcano(c):
    r = random.Random(41)
    rocks = [(r.randint(0, W), r.randint(8, 16)) for _ in range(12)]
    def draw(off):
        for x, rr in rocks:
            c.poly([(x + off - rr, 48), (x + off - rr * 0.6, 48 - rr * 1.6), (x + off + rr * 0.5, 48 - rr * 1.8), (x + off + rr, 48)], rgb('241c24'))
            c.line([(x + off - 2, 48), (x + off, 48 - rr), (x + off + 3, 48 - rr * 1.4)], rgb('f87830'), 1)
        for x, rr in rocks[::2]:
            c.px(x + off + 5, 48 - rr * 2 - 4, rgb('f8d070'))
    c.wrap(draw)


def strip_cave(c):
    r = random.Random(43)
    shards = [(r.randint(0, W), r.randint(10, 30), r.choice(((rgb('88e8f0'), rgb('48a0c0')), (rgb('f0a8e0'), rgb('b060a8'))))) for _ in range(14)]
    def draw(off):
        for x, h, (col, dark) in shards:
            c.poly([(x + off - 5, 48), (x + off, 48 - h), (x + off + 5, 48)], col)
            c.line([(x + off, 48 - h + 2), (x + off + 4, 47)], dark)
    c.wrap(draw)


def strip_reef(c):
    r = random.Random(47)
    items = [(r.randint(0, W), r.choice((rgb('f87898'), rgb('f8a050'), rgb('48a058')))) for _ in range(12)]
    def draw(off):
        for x, col in items:
            for ang in (-60, -90, -120):
                a = math.radians(ang)
                c.line([(x + off, 48), (x + off + math.cos(a) * 26, 48 + math.sin(a) * 26)], col, 3)
    c.wrap(draw)


def strip_peak(c):
    r = random.Random(53)
    blobs = [(r.randint(0, W), r.randint(18, 34), r.randint(10, 16)) for _ in range(16)]
    def draw(off):
        for x, y, rr in blobs:
            c.ell(x + off, y + 3, rr + 1, rr * 0.7, CSHADE)
        for x, y, rr in blobs:
            c.ell(x + off, y, rr, rr * 0.65, WHITE)
        c.d.rectangle([0, 40, W, 47], fill=WHITE)
    c.wrap(draw)


STRIPS = {'meadow': strip_meadow, 'beach': strip_beach, 'ocean': strip_ocean, 'volcano': strip_volcano,
          'jungle': strip_jungle, 'cave': strip_cave, 'reef': strip_reef, 'peak': strip_peak}

SCENES = ['meadow', 'beach', 'ocean', 'volcano', 'jungle', 'cave', 'reef', 'peak']    # order of enum HalunaBattleScene


# ------------------------------------------------------------------------------------------ tiles
KEY = (255, 0, 255)    # transparent in the intro strips


def cells_of(im):
    px = im.load()
    return [[[px[tx * 8 + x, ty * 8 + y] for x in range(8)] for y in range(8)]
            for ty in range(im.height // 8) for tx in range(im.width // 8)]


def dist(a, b):
    return (a[0] - b[0]) ** 2 * 3 + (a[1] - b[1]) ** 2 * 4 + (a[2] - b[2]) ** 2 * 2


def share_banks(cells, colours, cycled, rnd, limit):
    """Spreads the cells over 3 banks of 15 colours. Returns (error, banks, bank per cell, new cells)."""
    banks, assign, error, changed = [], [0] * len(cells), 0, list(cells)
    order = sorted(range(len(cells)), key=lambda i: -len(colours[i]) + (rnd.uniform(0, 6) if rnd else 0))
    for i in order:
        cs = colours[i]
        if not cs:
            continue
        fits = [(len(bank & cs) - len(bank | cs) * 0.01, b) for b, bank in enumerate(banks) if len(bank | cs) <= 15]
        if len(banks) < 3 and (not fits or max(fits)[0] < len(cs) * 0.3):
            banks.append(set(cs))
            assign[i] = len(banks) - 1
            continue
        if fits:
            b = max(fits)[1]
            banks[b] |= cs
            assign[i] = b
            continue
        # no room: the missing colours become the nearest ones, in the bank where that hurts least
        count = {c: sum(row.count(c) for row in cells[i]) for c in cs}
        options = []
        for b, bank in enumerate(banks):
            new = set(sorted(cs - bank, key=lambda c: (c not in cycled, -count[c]))[:15 - len(bank)])
            near = {c: min((bank | new) - set(cycled), key=lambda k: dist(k, c)) for c in cs - bank - new}
            options.append((sum(dist(c, n) * count[c] for c, n in near.items()), b, new, near))
        cost, b, new, near = min(options, key=lambda o: o[:2])
        error += cost
        if limit is not None and error >= limit:
            return None
        banks[b] |= new
        assign[i] = b
        changed[i] = [[near.get(c, c) for c in row] for row in cells[i]]
    return error, banks, assign, changed


def to_tiles(images, cycled):
    """RGB images -> one palette of 3 banks x 15 colours for all, and (tiles, tilemap) per image."""
    groups = [cells_of(im) for im in images]
    cells = [c for g in groups for c in g]
    colours = [{c for row in cell for c in row} - {KEY} for cell in cells]
    best = None
    for seed in range(120):      # many orders, the one that changes the fewest pixels wins
        result = share_banks(cells, colours, cycled, random.Random(seed) if seed else None, best[0] if best else None)
        if result and (best is None or result[0] < best[0]):
            best = result
        if best[0] == 0:
            break
    error, banks, assign, cells = best
    print('  colour error', error)
    pal, lists = [], []
    for b in range(3):
        cols = sorted(banks[b]) if b < len(banks) else []
        lists.append(cols)
        pal += [(0, 0, 0)] + cols + [(0, 0, 0)] * (15 - len(cols))
    result, k = [], 0
    for g in [len(g) for g in groups]:
        tiles, index, tmap = [tuple([0] * 64)], {tuple([0] * 64): 0}, []   # tile 0 stays empty
        for cell in cells[k:k + g]:
            b = assign[k]
            k += 1
            data = tuple(0 if c == KEY else lists[b].index(c) + 1 for row in cell for c in row)
            if data not in index:
                index[data] = len(tiles)
                tiles.append(data)
            tmap.append(index[data] | ((2 + b) << 12) if any(data) else 0)
        result.append((tiles, tmap))
    return result, pal


def save_tiles(path, tiles):
    rows = (len(tiles) + 15) // 16
    t = Image.new('P', (128, rows * 8), 0)
    gray = []
    for i in range(16):
        gray += [i * 16, i * 16, i * 16]
    t.putpalette(gray + [0] * (768 - len(gray)))
    tp = t.load()
    for k, data in enumerate(tiles):
        ox, oy = k % 16 * 8, k // 16 * 8
        for j, v in enumerate(data):
            tp[ox + j % 8, oy + j // 8] = v
    t.save(path)


def write(name, im, strip):
    cycled = DEPTH_SCENES[name]['glitter'] + DEPTH_SCENES[name]['flow']
    (scene, entry), pal = to_tiles([im, strip], cycled)
    assert all(c in pal for c in cycled), name
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    save_tiles(os.path.join(d, 'tiles.png'), scene[0])
    full = [0] * (32 * 64)    # 64x32 map (two screens), rows 30-31 repeat the sky for shaking screens
    for half in range(2):
        for r in list(range(14)) + [30, 31]:
            src = half * 14 + (r if r < 14 else r - 30)
            full[(half * 32 + r) * 32:(half * 32 + r + 1) * 32] = scene[1][src * 32:(src + 1) * 32]
    with open(os.path.join(d, 'map.bin'), 'wb') as f:
        f.write(struct.pack('<%dH' % len(full), *full))
    # intro strip: 32x32 map, the strip in rows 8-13 like the vanilla grass
    save_tiles(os.path.join(d, 'anim_tiles.png'), entry[0])
    amap = [0] * (32 * 32)
    for r in range(6):
        for col in range(32):
            amap[(8 + r) * 32 + col] = entry[1][r * 32 + col]
    with open(os.path.join(d, 'anim_map.bin'), 'wb') as f:
        f.write(struct.pack('<%dH' % len(amap), *amap))
    with open(os.path.join(d, 'palette.pal'), 'w', newline='\r\n') as f:
        f.write('JASC-PAL\n0100\n48\n')
        for c in pal:
            f.write('%d %d %d\n' % (c[0] & 0xF8, c[1] & 0xF8, c[2] & 0xF8))
    return len(scene[0]), len(entry[0])


def from_tiles(name, tiles='tiles.png', mapf='map.bin', row0=0, rows=14, base=None):
    """Renders the written files back (checks banks and tiles); the strip is drawn over base."""
    d = os.path.join(OUT, name)
    lines = open(os.path.join(d, 'palette.pal')).read().split()[3:]
    pal = [tuple(int(v) for v in lines[i * 3:i * 3 + 3]) for i in range(48)]
    t = Image.open(os.path.join(d, tiles)).load()
    m = open(os.path.join(d, mapf), 'rb').read()
    im = base.copy() if base else Image.new('RGB', (W, rows * 8))
    for i in range(32 * rows):
        e = struct.unpack_from('<H', m, (row0 * 32 + i) * 2)[0]
        idx, b = e & 0x3ff, (e >> 12) - 2
        for y in range(8):
            for x in range(8):
                v = t[idx % 16 * 8 + x, idx // 16 * 8 + y]
                if v:
                    im.putpixel((i % 32 * 8 + x, i // 32 * 8 + y + (H - rows * 8 if base else 0)), pal[b * 16 + v])
    return im


def main():
    preview = sys.argv[1] if len(sys.argv) > 1 else None
    shots = []
    write_depth_header()
    for name in SCENES:
        im = depth_picture(DEPTH_SCENES[name])
        strip = Strip()
        STRIPS[name](strip)
        n, e = write(name, im, strip.im)
        assert n <= 512, (name, n)      # the tilemaps start behind them
        print('%-8s %3d tiles, intro strip %3d tiles' % (name, n, e))
        scene = from_tiles(name)
        shots.append(scene.crop((0, 0, 240, 112)))
        shots.append(from_tiles(name, 'anim_tiles.png', 'anim_map.bin', 8, 6, scene).crop((0, 0, 240, 112)))
    if preview:
        sheet = Image.new('RGB', (240 * 2 + 8, (112 + 8) * 8), (30, 30, 36))
        for i, s in enumerate(shots):
            sheet.paste(s, (i % 2 * 248, i // 2 * 120))
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(preview)


if __name__ == '__main__':
    main()
