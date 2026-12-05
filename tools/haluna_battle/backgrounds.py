"""Haluna battle backgrounds: paints the island scenes and turns them into GBA tiles.

    python3 tools/haluna_battle/backgrounds.py [preview.png]

Every scene is 256x112 pixels (the part of BG3 above the text box) with the two battle platforms
at the same places as the vanilla ones. Output per scene in graphics/battle_environment/haluna/<scene>/:
tiles.png (4bpp), map.bin (32x64 tilemap, banks 2-4) and palette.pal (3 x 16 colours).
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


def palm(c, x, y, h, lean, trunk, trunk_d, leaf, leaf_d, outline):
    def draw(l):
        pts = [(x + lean * (i / 10) ** 1.6, y - h * i / 10) for i in range(11)]
        l.line(pts, trunk, 5)
        for i in range(1, 10, 2):
            px_, py_ = pts[i]
            l.line([(px_ - 2, py_), (px_ + 2, py_ + 1)], trunk_d, 1)
        tx, ty = pts[-1]
        for ang, ln in ((-170, 26), (-140, 30), (-100, 22), (-60, 30), (-20, 27), (10, 22), (160, 22)):
            a = math.radians(ang)
            ex, ey = tx + math.cos(a) * ln, ty + math.sin(a) * ln * 0.6 + ln * 0.35
            mx, my = (tx + ex) / 2, (ty + ey) / 2 - 5
            nx, ny = -(ey - ty) / ln * 3.5, (ex - tx) / ln * 3.5
            l.poly([(tx, ty), (mx + nx, my + ny), (ex, ey), (mx - nx * 0.4, my - ny * 0.4)], leaf)
            l.line([(tx, ty), (mx, my), (ex, ey)], leaf_d, 1)
        l.ell(tx, ty + 2, 3, 3, trunk_d)
    c.layer(draw, outline)


def island(c, x, y, w, h, col, palm_col=None):
    c.ell(x, y, w, h, col)
    if palm_col:
        for dx in (-w * 0.3, w * 0.25):
            bx, by = x + dx, y - h + 1
            c.line([(bx, by), (bx + 1, by - 6)], palm_col, 1)
            c.line([(bx - 3, by - 5), (bx + 1, by - 7), (bx + 5, by - 5)], palm_col, 1)


def sea(c, y0, y1, cols, sparkle, seed=3):
    c.grad(y0, y1, cols)
    r = random.Random(seed)
    for _ in range((y1 - y0) * 3):
        y = r.randint(y0 + 1, y1 - 1)
        x = r.randint(0, W - 1)
        ln = r.randint(2, 4 + (y - y0) // 3)
        c.line([(x, y), (x + ln, y)], sparkle)


# ------------------------------------------------------------------------------------------ scenes
SKY = [rgb('4878d0'), rgb('5c90e0'), rgb('78a8e8'), rgb('98c4f0'), rgb('c0e0f8')]
WHITE, CSHADE = rgb('f8f8f8'), rgb('b8d0f0')
SEA = [rgb('3090c8'), rgb('2878b8'), rgb('2068a8')]
SPARK = rgb('a8e0f8')
OUT_DARK = rgb('203028')


def scene_meadow(c):
    c.grad(0, 60, SKY)
    cloud(c, 20, 14, 60, WHITE, CSHADE)
    cloud(c, 120, 26, 44, WHITE, CSHADE)
    cloud(c, 200, 10, 50, WHITE, CSHADE)
    sea(c, 60, 68, SEA[:2], SPARK)
    island(c, 60, 61, 26, 5, rgb('488868'), rgb('305848'))
    c.grad(68, 112, [rgb('88d070'), rgb('70c060'), rgb('58a850')])
    r = random.Random(5)
    for _ in range(160):
        x, y = r.randint(0, W - 1), r.randint(70, 111)
        c.line([(x, y), (x + 1, y - 2)], rgb('48904a'))
    for x, y, col in ((30, 84, rgb('f85868')), (100, 92, rgb('f8d048')), (220, 96, rgb('f85868')), (8, 104, rgb('f8f8f8'))):
        c.ell(x, y, 2, 1.5, col)
    palm(c, 252, 112, 104, -8, rgb('a07040'), rgb('684828'), rgb('48b048'), rgb('2c7838'), OUT_DARK)
    palm(c, 4, 112, 96, 22, rgb('a07040'), rgb('684828'), rgb('48b048'), rgb('2c7838'), OUT_DARK)
    platform(c, ENEMY, rgb('3c8040'), rgb('60b058'), rgb('78c868'), rgb('3c8040'))
    platform(c, PLAYER, rgb('3c8040'), rgb('60b058'), rgb('78c868'), rgb('3c8040'), 2)


def scene_beach(c):
    c.grad(0, 52, SKY)
    cloud(c, 30, 12, 56, WHITE, CSHADE)
    cloud(c, 170, 20, 60, WHITE, CSHADE)
    sea(c, 52, 80, [rgb('48a8d8'), rgb('3898d0'), rgb('2880c0')], SPARK)
    island(c, 210, 53, 30, 5, rgb('488868'), rgb('305848'))
    c.grad(80, 112, [rgb('f8e8b0'), rgb('f0d898'), rgb('e8c880')])
    for x in range(0, W, 1):
        y = 80 + round(math.sin(x / 9) * 1.5)
        c.line([(x, y - 1), (x, y + 1)], rgb('f8f8f8'))
        c.px(x, y + 2, rgb('a8e0f8'))
    r = random.Random(7)
    for _ in range(120):
        c.px(r.randint(0, W - 1), r.randint(84, 111), rgb('d8b870'))
    for x, y in ((40, 94), (210, 104)):
        c.ell(x, y, 3, 2, rgb('f8a8b8'))
        c.px(x, y - 1, rgb('f8f8f8'))
    palm(c, 6, 112, 100, 26, rgb('a07040'), rgb('684828'), rgb('48b048'), rgb('2c7838'), OUT_DARK)
    platform(c, ENEMY, rgb('c8a060'), rgb('e8d090'), rgb('f8e8b8'), rgb('c8a060'))
    platform(c, PLAYER, rgb('c8a060'), rgb('e8d090'), rgb('f8e8b8'), rgb('c8a060'), 2)


def scene_ocean(c):
    c.grad(0, 48, SKY)
    cloud(c, 60, 16, 60, WHITE, CSHADE)
    cloud(c, 190, 8, 40, WHITE, CSHADE)
    island(c, 40, 49, 22, 6, rgb('407860'), rgb('305848'))
    island(c, 120, 49, 12, 3, rgb('5888a0'))
    sea(c, 48, 112, [rgb('58b0e0'), rgb('3898d0'), rgb('2880c0'), rgb('2068a8'), rgb('185898')], SPARK, 9)
    for spec, seed in ((ENEMY, 1), (PLAYER, 2)):
        cx, cy, rx, ry = spec
        c.ell(cx, cy, rx, ry, rgb('f8f8f8'))
        c.ell(cx, cy, rx - 2, ry - 2, rgb('70c8f0'))
        c.ell(cx, cy + 1, rx - 8, ry - 5, rgb('48a8e0'))
        r = random.Random(seed)
        for _ in range(30):
            a = r.random() * 2 * math.pi
            c.px(cx + math.cos(a) * (rx - 4), cy + math.sin(a) * (ry - 3), rgb('f8f8f8'))


def scene_volcano(c):
    c.grad(0, 70, [rgb('382848'), rgb('603050'), rgb('a04848'), rgb('e07040'), rgb('f8a050')])
    # volcano with smoke and a lava stream
    c.poly([(4, 72), (60, 18), (86, 18), (146, 72)], rgb('2c2030'))
    c.line([(60, 18), (4, 72)], rgb('5c3c48'))
    c.line([(86, 18), (146, 72)], rgb('5c3c48'))
    c.poly([(60, 18), (86, 18), (79, 27), (67, 27)], rgb('f8a030'))
    c.line([(73, 28), (70, 40), (76, 52), (70, 66)], rgb('f87830'), 2)
    for i, (x, y, rr) in enumerate(((73, 14, 7), (80, 6, 9), (92, -2, 11), (66, 4, 6))):
        c.ell(x, y, rr, rr * 0.8, rgb('786878') if i % 2 else rgb('988898'))
    c.poly([(146, 72), (196, 48), (240, 72)], rgb('342838'))
    r = random.Random(11)
    for _ in range(18):
        c.px(r.randint(0, W - 1), r.randint(2, 40), rgb('f8d070'))
    c.grad(70, 112, [rgb('50404c'), rgb('403440'), rgb('342834')])
    for _ in range(14):
        x, y = r.randint(0, W - 1), r.randint(76, 110)
        c.line([(x, y), (x + r.randint(3, 8), y + r.randint(-1, 1))], rgb('f87830'))
    platform(c, ENEMY, rgb('241c24'), rgb('5c4c58'), rgb('706070'), rgb('f87830'))
    platform(c, PLAYER, rgb('241c24'), rgb('5c4c58'), rgb('706070'), rgb('f87830'), 2)


def scene_jungle(c):
    c.grad(0, 112, [rgb('1c4028'), rgb('245030'), rgb('306838'), rgb('3c7840')])
    r = random.Random(13)
    for col, n, ymax in ((rgb('2c5c34'), 40, 90), (rgb('387040'), 34, 80), (rgb('4c8c48'), 26, 60)):
        for _ in range(n):
            x, y = r.randint(-10, W + 10), r.randint(-6, ymax)
            c.ell(x, y, r.randint(8, 16), r.randint(5, 9), col)
    for x in (30, 96, 150, 214, 248):     # light rays
        c.poly([(x, 0), (x + 8, 0), (x + 30, 112), (x + 20, 112)], rgb('5c9c58'))
    for x in (16, 70, 128, 186, 230):     # hanging vines
        ln = r.randint(24, 46)
        c.line([(x, 0), (x + 2, ln * 0.5), (x - 1, ln)], rgb('68a848'), 1)
        for yy in range(6, ln, 7):
            c.ell(x + (2 if yy % 14 else -2), yy, 2, 1.5, rgb('80c058'))
    c.grad(78, 112, [rgb('406c34'), rgb('38602e'), rgb('2e5226')], 0, W)
    for _ in range(80):
        x, y = r.randint(0, W - 1), r.randint(80, 111)
        c.line([(x, y), (x + 1, y - 2)], rgb('5c9040'))
    platform(c, ENEMY, rgb('2c4a24'), rgb('6c9a48'), rgb('88b458'), rgb('a0c868'))
    platform(c, PLAYER, rgb('2c4a24'), rgb('6c9a48'), rgb('88b458'), rgb('a0c868'), 2)


def scene_cave(c):
    c.grad(0, 112, [rgb('202030'), rgb('2c2c40'), rgb('383850'), rgb('444460')])
    r = random.Random(17)
    x = 0
    while x < W:      # stalactites
        w = r.randint(6, 14)
        c.poly([(x, 0), (x + w, 0), (x + w / 2 + r.randint(-2, 2), r.randint(8, 22))], rgb('302c44'))
        x += w + r.randint(0, 6)
    for bx, by, col, dark in ((24, 70, rgb('88e8f0'), rgb('48a0c0')), (120, 56, rgb('f0a8e0'), rgb('b060a8')),
                              (232, 74, rgb('88e8f0'), rgb('48a0c0')), (200, 30, rgb('f0a8e0'), rgb('b060a8'))):
        for dx, h, w in ((-6, 12, 3), (0, 18, 4), (6, 10, 3), (10, 7, 2)):
            c.poly([(bx + dx - w, by), (bx + dx, by - h), (bx + dx + w, by)], col)
            c.line([(bx + dx, by - h + 2), (bx + dx + w - 1, by - 1)], dark)
    c.grad(80, 112, [rgb('3c3850'), rgb('343048'), rgb('2c2840')])
    for _ in range(40):
        c.px(r.randint(0, W - 1), r.randint(2, 70), rgb('6c6c90'))
    platform(c, ENEMY, rgb('1c1a28'), rgb('585470'), rgb('6c6888'), rgb('88e8f0'))
    platform(c, PLAYER, rgb('1c1a28'), rgb('585470'), rgb('6c6888'), rgb('88e8f0'), 2)


def scene_reef(c):
    c.grad(0, 112, [rgb('58b8e8'), rgb('3898d0'), rgb('2878c0'), rgb('2060a8'), rgb('184c90')])
    for x in (20, 80, 150, 210):
        c.poly([(x, 0), (x + 14, 0), (x + 44, 112), (x + 26, 112)], rgb('4ca8e0'))
    r = random.Random(19)
    for _ in range(24):
        x, y = r.randint(0, W - 1), r.randint(4, 100)
        c.ell(x, y, 1.5, 1.5, rgb('a8e0f8'))
    c.grad(84, 112, [rgb('d8c890'), rgb('c8b478'), rgb('b8a068')])
    for bx, by, col in ((10, 90, rgb('f87898')), (100, 86, rgb('f8a050')), (232, 92, rgb('f87898')), (150, 88, rgb('c080e0'))):
        for ang in (-60, -90, -120, -75, -105):
            a = math.radians(ang)
            ex, ey = bx + math.cos(a) * 18, by + math.sin(a) * 18
            c.line([(bx, by), (ex, ey)], col, 3)
            c.line([(ex, ey), (ex + math.cos(a - 0.6) * 6, ey + math.sin(a - 0.6) * 6)], col, 2)
    for x in (48, 60, 190, 202):
        c.line([(x, 92), (x - 3, 80), (x + 2, 68), (x - 2, 56)], rgb('48a058'), 2)
    platform(c, ENEMY, rgb('a08850'), rgb('d8c890'), rgb('e8dcb0'), rgb('a08850'))
    platform(c, PLAYER, rgb('a08850'), rgb('d8c890'), rgb('e8dcb0'), rgb('a08850'), 2)


def scene_peak(c):
    c.grad(0, 112, [rgb('3868c0'), rgb('5888d8'), rgb('80a8e8'), rgb('b0d0f0'), rgb('e0f0f8')])
    c.poly([(-10, 80), (40, 30), (70, 52), (110, 18), (150, 60), (200, 26), (266, 80)], rgb('8090b0'))
    for px_, py_ in ((40, 30), (110, 18), (200, 26)):
        c.poly([(px_ - 9, py_ + 9), (px_, py_), (px_ + 9, py_ + 9), (px_ + 3, py_ + 7), (px_ - 3, py_ + 10)], rgb('f0f8f8'))
    cloud(c, 0, 70, 70, WHITE, CSHADE)
    cloud(c, 150, 74, 80, WHITE, CSHADE)
    c.grad(84, 112, [rgb('988878'), rgb('887868'), rgb('786858')])
    r = random.Random(23)
    for _ in range(60):
        x, y = r.randint(0, W - 1), r.randint(86, 111)
        c.line([(x, y), (x + r.randint(2, 5), y)], rgb('685848'))
    platform(c, ENEMY, rgb('544638'), rgb('a89480'), rgb('c0ac98'), rgb('544638'))
    platform(c, PLAYER, rgb('544638'), rgb('a89480'), rgb('c0ac98'), rgb('544638'), 2)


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

SCENES = [('meadow', scene_meadow), ('beach', scene_beach), ('ocean', scene_ocean), ('volcano', scene_volcano),
          ('jungle', scene_jungle), ('cave', scene_cave), ('reef', scene_reef), ('peak', scene_peak)]


# ------------------------------------------------------------------------------------------ tiles
KEY = (255, 0, 255)    # transparent in the intro strips


def cells_of(im):
    px = im.load()
    return [[[px[tx * 8 + x, ty * 8 + y] for x in range(8)] for y in range(8)]
            for ty in range(im.height // 8) for tx in range(im.width // 8)]


def to_tiles(images):
    """RGB images -> one palette of 3 banks x 15 colours for all, and (tiles, tilemap) per image."""
    groups = [cells_of(im) for im in images]
    cells = [c for g in groups for c in g]
    colours = [{c for row in cell for c in row} - {KEY} for cell in cells]
    banks = []
    order = sorted(range(len(cells)), key=lambda i: -len(colours[i]))
    assign = [0] * len(cells)

    def dist(a, b):
        return (a[0] - b[0]) ** 2 * 3 + (a[1] - b[1]) ** 2 * 4 + (a[2] - b[2]) ** 2 * 2

    for i in order:
        cs = colours[i]
        if not cs:
            continue
        best = None
        for b, bank in enumerate(banks):
            if len(bank | cs) <= 15:
                score = len(bank & cs) - len(bank | cs) * 0.01
                if best is None or score > best[0]:
                    best = (score, b)
        if best is None and len(banks) < 3:
            banks.append(set(cs))
            assign[i] = len(banks) - 1
            continue
        if best is None:      # no room: the bank that shares most, missing colours become the nearest ones
            b = max(range(len(banks)), key=lambda k: len(banks[k] & cs))
            bank = banks[b]
            room = 15 - len(bank)
            missing = sorted(cs - bank, key=lambda c: -sum(row.count(c) for row in cells[i]))
            bank |= set(missing[:room])
            for y in range(8):
                for x in range(8):
                    if cells[i][y][x] != KEY and cells[i][y][x] not in bank:
                        cells[i][y][x] = min(bank, key=lambda k: dist(k, cells[i][y][x]))
            assign[i] = b
            continue
        banks[best[1]] |= cs
        assign[i] = best[1]
    pal, lists = [], []
    for b in range(3):
        cols = sorted(banks[b]) if b < len(banks) else []
        lists.append(cols)
        pal += [(0, 0, 0)] + cols + [(0, 0, 0)] * (15 - len(cols))
    result, k = [], 0
    for g in groups:
        tiles, index, tmap = [tuple([0] * 64)], {tuple([0] * 64): 0}, []   # tile 0 stays empty
        for cell in g:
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
    (scene, entry), pal = to_tiles([im, strip])
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    save_tiles(os.path.join(d, 'tiles.png'), scene[0])
    # 32x64 map: the scene in rows 0-13 and again in rows 30-43 (the vanilla maps repeat their sky there)
    full = [0] * (32 * 64)
    for r in range(14):
        for col in range(32):
            full[r * 32 + col] = scene[1][r * 32 + col]
            full[(30 + r) * 32 + col] = scene[1][r * 32 + col]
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
    for name, fn in SCENES:
        c = Canvas()
        fn(c)
        strip = Strip()
        STRIPS[name](strip)
        n, e = write(name, c.im, strip.im)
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
