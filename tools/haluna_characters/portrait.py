#!/usr/bin/env python3
"""
Detailed 64x64 battle portraits (head and upper body) for the Haluna characters.

Each body part is painted into its own region; afterwards every region gets three tones
(light from the upper left) and dark contour lines where regions meet, which gives
the hand-pixelled look of the GBA trainer pictures.
"""
import math

from PIL import Image

OUT_LINE = (34, 28, 44)
EYE_W = (250, 250, 250)


def tone(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


class Painter:
    def __init__(self, w=64, h=64):
        self.w, self.h = w, h
        self.col = [[None] * w for _ in range(h)]     # base colour
        self.reg = [[0] * w for _ in range(h)]        # region id
        self.flat = [[False] * w for _ in range(h)]   # no shading (eyes, details)
        self.next = 1

    def region(self):
        self.next += 1
        return self.next

    def px(self, x, y, c, r, flat=False):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.col[y][x] = c
            self.reg[y][x] = r
            self.flat[y][x] = flat

    def rect(self, x0, y0, x1, y1, c, r=None, flat=False):
        r = r or self.region()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c, r, flat)
        return r

    def ellipse(self, cx, cy, rx, ry, c, r=None, ymin=-99, ymax=99, flat=False):
        r = r or self.region()
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1 and ymin <= y <= ymax:
                    self.px(x, y, c, r, flat)
        return r

    def poly(self, pts, c, r=None, flat=False):
        r = r or self.region()
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
                if (y0 <= y + 0.5 < y1) or (y1 <= y + 0.5 < y0):
                    xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(round(a)), int(round(b))):
                    self.px(x, y, c, r, flat)
        return r

    def render(self):
        """Three tones per region and contour lines -> RGBA image."""
        bbox = {}
        for y in range(self.h):
            for x in range(self.w):
                r = self.reg[y][x]
                if self.col[y][x] is None:
                    continue
                b = bbox.setdefault(r, [x, y, x, y])
                b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        p = im.load()
        for y in range(self.h):
            for x in range(self.w):
                c = self.col[y][x]
                if c is None:
                    continue
                r = self.reg[y][x]
                if not self.flat[y][x]:
                    x0, y0, x1, y1 = bbox[r]
                    fx = (x - x0) / max(1, x1 - x0)
                    fy = (y - y0) / max(1, y1 - y0)
                    if fx > 0.7 or (fy > 0.85 and y1 - y0 > 6):
                        c = tone(c, 0.78)
                    elif fx < 0.28 and fy < 0.4:
                        c = tone(c, 1.12)
                # contour where this region meets another one or the outside
                edge = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < self.w and 0 <= ny < self.h) or self.col[ny][nx] is None:
                        edge = True
                    elif (self.reg[ny][nx] != r and self.col[ny][nx] != self.col[y][x]
                          and (dx > 0 or dy > 0) and not self.flat[y][x]):
                        c = tone(c, 0.62)
                p[x, y] = (OUT_LINE if edge else c) + (255,)
        return im


def portrait(ch):
    P = Painter()
    ex = set(ch["extras"])
    skin, hair, top, bot, acc = ch["skin"], ch["hair"], ch["top"], ch["bottom"], ch["accent"]
    key = ch["key"]
    hs = ch["hair_style"]

    # ---- behind the body: cape, long hair, backpack
    if "cape" in ex:
        cape = top if key == "selene" else (acc if key != "aurelia" else (245, 245, 240))
        P.poly([(9, 38), (55, 38), (62, 64), (2, 64)], tone(cape, 0.9))
        if key in ("draco", "aurelia"):
            P.rect(2, 61, 62, 63, (255, 200, 60) if key == "draco" else acc)
    if hs == "long":
        P.poly([(16, 14), (48, 14), (51, 54), (13, 54)], hair)
    if hs == "tied":
        P.poly([(42, 14), (50, 16), (54, 44), (47, 46)], hair)
    if "backpack" in ex:
        P.rect(11, 38, 53, 58, tone(acc, 0.75))

    # ---- body
    shirt = top
    P.poly([(18, 37), (46, 37), (50, 64), (14, 64)], shirt)                 # torso
    P.poly([(18, 37), (11, 41), (9, 64), (17, 64)], shirt if "coat" in ex or key in ("nox", "koralia", "falko", "borea", "draco", "selene", "mara", "aurelia") else skin)
    P.poly([(46, 37), (53, 41), (55, 64), (47, 64)], shirt if "coat" in ex or key in ("nox", "koralia", "falko", "borea", "draco", "selene", "mara", "aurelia") else skin)
    if key in ("player_m", "player_f", "sandro", "rocco", "flora", "perla", "helios"):
        P.rect(15, 38, 19, 44, shirt)                                       # short sleeves
        P.rect(45, 38, 49, 44, shirt)
    # neck
    P.rect(28, 32, 36, 38, tone(skin, 0.9))
    # collar / neckline details
    if key in ("rocco", "professor", "falko"):
        P.poly([(26, 37), (32, 44), (38, 37)], (245, 245, 240) if key != "falko" else tone(top, 1.2))
    if key == "koralia":
        P.rect(16, 46, 48, 48, acc)                                         # suit stripes
        P.rect(14, 54, 50, 55, acc)
    if key == "sandro":
        P.rect(21, 44, 43, 64, (107, 74, 42))                               # dungarees
        P.rect(21, 38, 24, 44, (107, 74, 42))
        P.rect(40, 38, 43, 44, (107, 74, 42))
        P.rect(24, 50, 27, 52, (255, 210, 63), flat=True)
    if "apron" in ex:
        P.poly([(22, 42), (42, 42), (45, 64), (19, 64)], (138, 90, 48))
        P.rect(18, 41, 46, 42, (90, 60, 30))
    if "coat" in ex:
        coat = (245, 245, 240) if key == "professor" else (top if key != "borea" else (250, 250, 255))
        P.poly([(18, 37), (27, 37), (26, 64), (13, 64), (11, 41)], coat)
        P.poly([(37, 37), (46, 37), (53, 41), (51, 64), (38, 64)], coat)
        if key == "professor":
            for x, y in ((30, 46), (34, 52), (29, 57), (35, 41)):
                P.rect(x, y, x + 1, y + 1, (255, 210, 63), flat=True)
        if key == "borea":
            P.rect(12, 60, 53, 63, (200, 220, 240))                        # fur trim
    if "scarf" in ex:
        P.poly([(22, 34), (42, 34), (44, 40), (20, 40)], acc)
        P.poly([(37, 39), (43, 39), (45, 58), (39, 58)], acc)
    if "pearls" in ex:
        for i in range(9):
            a = math.pi * (0.15 + 0.7 * i / 8)
            x = int(32 - 11 * math.cos(a))
            y = int(36 + 9 * math.sin(a))
            P.rect(x, y, x + 1, y + 1, (250, 250, 255), flat=True)
    if "bag" in ex:
        for i in range(30):
            P.rect(17 + i, 38 + int(i * 0.8), 18 + i, 39 + int(i * 0.8), tone(acc, 0.7))
    if "backpack" in ex:
        P.rect(19, 37, 21, 64, tone(acc, 0.6))
        P.rect(43, 37, 45, 64, tone(acc, 0.6))
    if "lantern" in ex:
        P.rect(50, 50, 58, 62, (60, 60, 70))
        P.rect(52, 52, 56, 60, acc, flat=True)
    if key == "selene":
        for x, y in ((22, 46), (38, 52), (30, 58), (44, 44), (19, 56)):
            P.rect(x, y, x, y, (255, 210, 63), flat=True)
    if key == "flora":
        P.poly([(16, 58), (24, 54), (32, 60), (40, 54), (48, 58), (50, 64), (14, 64)], tone(top, 0.85))

    # ---- head
    P.ellipse(32, 21, 11.5, 12.5, skin)
    P.ellipse(20.5, 22, 2, 3, tone(skin, 0.92))                           # ears
    P.ellipse(43.5, 22, 2, 3, tone(skin, 0.92))
    # eyes, brows, nose, mouth
    dark = (30, 30, 46)
    for ex0 in (25, 35):
        P.rect(ex0, 20, ex0 + 3, 24, EYE_W, flat=True)
        P.rect(ex0 + 1, 20, ex0 + 3, 24, (60, 90, 140) if key not in ("nox", "mara") else (120, 60, 160), flat=True)
        P.rect(ex0 + 2, 21, ex0 + 3, 23, dark, flat=True)
        P.rect(ex0 + 1, 20, ex0 + 1, 20, EYE_W, flat=True)
        P.rect(ex0 - 1, 17, ex0 + 3, 17, tone(hair, 0.7), flat=True)        # brow
    P.rect(32, 25, 32, 27, tone(skin, 0.8), flat=True)                       # nose
    P.rect(29, 29, 34, 29, (150, 70, 70), flat=True)                         # mouth
    if key in ("player_m", "player_f", "rival", "perla", "aurelia", "flora"):
        P.rect(30, 30, 33, 30, (200, 110, 110), flat=True)                   # smile
    if key == "draco":
        P.rect(37, 18, 37, 26, (150, 70, 60), flat=True)                     # scar
    if "beard" in ex:
        P.poly([(22, 24), (42, 24), (40, 34), (32, 37), (24, 34)], hair)
        P.rect(28, 28, 36, 30, tone(skin, 0.95))
        P.rect(29, 29, 34, 29, (150, 70, 70), flat=True)
    if "mask" in ex:
        P.poly([(20, 25), (44, 25), (42, 34), (22, 34)], (40, 40, 44))
        P.rect(21, 25, 43, 25, acc, flat=True)

    # ---- hair (front)
    if hs != "bald":
        P.ellipse(32, 15, 13, 9, hair, ymax=16)
        P.poly([(19, 14), (23, 14), (22, 24), (19, 22)], hair)
        P.poly([(41, 14), (45, 14), (45, 22), (42, 24)], hair)
        for x in (22, 27, 32, 37):                                           # fringe
            P.poly([(x, 13), (x + 5, 13), (x + 3, 18)], hair)
        P.rect(24, 8, 30, 8, tone(hair, 1.35), flat=True)                    # shine
        P.rect(22, 9, 24, 9, tone(hair, 1.35), flat=True)
    if hs == "spiky":
        for x in (18, 25, 32, 39):
            P.poly([(x, 10), (x + 7, 10), (x + 4, 0)], hair)
    if hs == "bun":
        P.ellipse(32, 4, 6, 5, hair)
    if hs == "long":
        P.poly([(19, 16), (23, 16), (22, 46), (16, 44)], hair)
        P.poly([(41, 16), (45, 16), (48, 44), (42, 46)], hair)

    # ---- headwear
    if "cap" in ex:
        P.ellipse(32, 12, 13.5, 8, acc, ymax=14)
        P.poly([(26, 13), (50, 13), (52, 17), (30, 17)], tone(acc, 0.8))
        P.ellipse(32, 9, 2.5, 2, (245, 245, 240), flat=True)
    if "strawhat" in ex:
        P.ellipse(32, 13, 25, 5, (232, 200, 112))
        P.ellipse(32, 8, 13, 7, (232, 200, 112), ymax=12)
        P.rect(20, 10, 44, 11, acc)
    if "headband" in ex:
        P.rect(20, 12, 44, 14, acc)
        P.poly([(44, 12), (52, 16), (50, 19), (44, 14)], acc)
    if "helmet" in ex:
        col = (255, 210, 63) if key == "sandro" else ((232, 220, 192) if key == "rocco" else (140, 140, 150))
        P.ellipse(32, 11, 14, 10, col, ymax=13)
        P.rect(16, 12, 48, 15, tone(col, 0.85))
        if key == "sandro":
            P.ellipse(32, 6, 3, 3, (250, 250, 220), flat=True)
        if key == "draco":
            P.poly([(17, 10), (21, 6), (12, -2)], (245, 245, 235))
            P.poly([(47, 10), (43, 6), (52, -2)], (245, 245, 235))
    if "goggles" in ex:
        P.rect(19, 10, 45, 12, tone(acc, 0.7))
        P.ellipse(26, 11, 4, 3, (170, 225, 255))
        P.ellipse(38, 11, 4, 3, (170, 225, 255))
    if "sunglasses" in ex:
        P.rect(23, 7, 41, 9, (30, 30, 30))
    if "hood" in ex:
        P.poly([(18, 6), (46, 6), (52, 20), (50, 40), (44, 40), (44, 14), (20, 14), (20, 40), (14, 40), (12, 20)], top)
    if "crown" in ex:
        P.poly([(22, 8), (42, 8), (44, 2), (39, 5), (32, 0), (25, 5), (20, 2)], acc)
        P.rect(31, 4, 33, 6, (255, 80, 80) if key == "aurelia" else (240, 240, 255), flat=True)
    if "flowers" in ex:
        for i, x in enumerate(range(19, 46, 5)):
            c = (acc, (250, 250, 250), (255, 210, 63))[i % 3]
            P.ellipse(x, 6 + (i % 2), 2.5, 2.5, c)
            P.rect(x, 6 + (i % 2), x, 6 + (i % 2), (255, 230, 120), flat=True)
    if key == "koralia":
        P.ellipse(43, 16, 2.5, 2, (255, 160, 150))                           # shell clip
    return P.render()
