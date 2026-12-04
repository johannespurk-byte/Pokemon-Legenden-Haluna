#!/usr/bin/env python3
"""
The eight Haluna badges for the trainer card (graphics/trainer_card/badges.png, 8 x 16x16).

1 Korallensiegel  2 Aschesiegel  3 Glutsiegel  4 Nebelsiegel
5 Lianensiegel    6 Duenensiegel 7 Sternensiegel 8 Perlensiegel

Run from the repository root:  python3 tools/haluna_ui/badges.py
"""
import math
import os

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "graphics", "trainer_card", "badges.png")

PAL = [(136, 96, 112), (248, 248, 248), (208, 208, 208), (144, 144, 152), (248, 136, 120), (200, 64, 72),
       (248, 168, 48), (216, 64, 16), (168, 216, 248), (64, 128, 200), (112, 208, 80), (40, 120, 48),
       (248, 216, 96), (168, 112, 48), (176, 112, 224), (0, 0, 0)]
W, LG, G, CO, COD, OR, RD, LB, BL, GR, DG, YE, BR, PU, K = range(1, 16)


class Badge:
    def __init__(self):
        self.px = [[0] * 16 for _ in range(16)]

    def set(self, x, y, c):
        if 0 <= x < 16 and 0 <= y < 16:
            self.px[y][x] = c

    def disc(self, cx, cy, r, c):
        for y in range(16):
            for x in range(16):
                if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
                    self.set(x, y, c)

    def poly(self, pts, c):
        for y in range(16):
            xs = []
            for i in range(len(pts)):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
                if (y0 <= y + 0.5 < y1) or (y1 <= y + 0.5 < y0):
                    xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(round(a)), int(round(b))):
                    self.set(x, y, c)

    def line(self, x0, y0, x1, y1, c, w=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            y = y0 + (y1 - y0) * i / n
            for dx in range(w):
                for dy in range(w):
                    self.set(int(x) + dx, int(y) + dy, c)

    def outlined(self):
        out = [row[:] for row in self.px]
        for y in range(16):
            for x in range(16):
                if self.px[y][x] == 0 and any(0 <= x + dx < 16 and 0 <= y + dy < 16 and self.px[y + dy][x + dx] not in (0, K)
                                              for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    out[y][x] = K
        return out


def coral():
    b = Badge()
    b.line(7, 14, 7, 6, CO, 2)
    b.line(7, 9, 3, 4, CO, 2)
    b.line(8, 8, 12, 3, CO, 2)
    b.line(4, 6, 2, 2, COD, 1)
    b.line(11, 5, 13, 1, COD, 1)
    b.disc(3, 3, 1.5, CO)
    b.disc(12.5, 2.5, 1.5, CO)
    b.disc(7.5, 5, 1.5, W)
    return b


def ash():
    b = Badge()
    b.poly([(2, 13), (8, 3), (14, 13)], G)
    b.poly([(6, 7), (8, 3), (10, 7)], LG)
    b.disc(5, 4, 2, LG)
    b.disc(10, 2.5, 1.8, LG)
    b.line(3, 12, 13, 12, BR, 1)
    return b


def ember():
    b = Badge()
    b.poly([(8, 1), (13, 9), (11, 14), (5, 14), (3, 9), (6, 6), (7, 9)], RD)
    b.poly([(8, 5), (11, 10), (10, 13), (6, 13), (5, 10)], OR)
    b.poly([(8, 9), (9.5, 12), (6.5, 12)], YE)
    return b


def mist():
    b = Badge()
    b.disc(6, 9, 4, LB)
    b.disc(10.5, 8, 4, LB)
    b.disc(8, 6, 3.5, W)
    b.poly([(1, 11), (15, 11), (14, 13), (2, 13)], LB)
    b.line(3, 12, 13, 12, BL)
    b.poly([(9, 5), (15, 1), (12, 6)], W)        # wing tip
    return b


def vine():
    b = Badge()
    for i in range(12):
        x = 2 + i
        y = 8 + int(3 * math.sin(i / 2.0))
        b.set(x, y, DG)
        b.set(x, y + 1, DG)
    b.poly([(5, 4), (9, 2), (8, 7)], GR)
    b.poly([(8, 12), (13, 10), (12, 15)], GR)
    b.poly([(2, 12), (5, 10), (5, 14)], GR)
    return b


def dune():
    b = Badge()
    b.disc(11, 5, 3, YE)
    b.poly([(0, 14), (6, 7), (11, 11), (16, 9), (16, 15), (0, 15)], BR)
    b.poly([(1, 14), (6, 8), (9, 11), (4, 14)], OR)
    return b


def star():
    b = Badge()
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = 7 if k % 2 == 0 else 3
        pts.append((8 + r * math.cos(a), 8.5 + r * math.sin(a)))
    b.poly(pts, PU)
    b.disc(8, 8.5, 2, YE)
    b.set(7, 7, W)
    return b


def pearl():
    b = Badge()
    b.poly([(1, 10), (4, 6), (12, 6), (15, 10), (13, 14), (3, 14)], CO)
    b.line(3, 10, 13, 10, COD)
    b.disc(8, 8, 3.2, W)
    b.disc(8, 8, 2, LG)
    b.set(7, 6, W)
    b.set(7, 7, W)
    return b


def main():
    im = Image.new("P", (128, 16), 0)
    flat = [v for c in PAL for v in c]
    im.putpalette(flat + [0] * (768 - len(flat)))
    for i, fn in enumerate((coral, ash, ember, mist, vine, dune, star, pearl)):
        px = fn().outlined()
        for y in range(16):
            for x in range(16):
                im.putpixel((i * 16 + x, y), px[y][x])
    im.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
