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


LONG_SLEEVES = ("grauwal", "marina", "ebbe_m", "ebbe_f", "nox", "koralia", "falko", "borea", "draco", "selene", "mara", "aurelia", "professor")

# viewer's left arm, viewer's right arm
POSES = {
    "player_m": ("hip", "ball"), "player_f": ("ball", "hip"), "rival": ("hip", "ball"),
    "professor": ("down", "hip"), "koralia": ("ball", "hip"), "sandro": ("cross", "cross"),
    "helios": ("hip", "fist"), "falko": ("hip", "point"), "flora": ("down", "ball"),
    "rocco": ("hip", "down"), "selene": ("orb", "down"), "perla": ("ball", "hip"),
    "nox": ("cross", "cross"), "mara": ("down", "lantern"), "borea": ("hip", "ball"),
    "draco": ("cross", "cross"), "aurelia": ("point", "hip"),
    "ebbe_m": ("hip", "point"), "ebbe_f": ("point", "hip"), "marina": ("cross", "cross"), "grauwal": ("hip", "point"),
}


def limb(P, a, b, w, c, r=None):
    """Thick line from a to b (a quad), painted as one region."""
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    n = max(1e-6, math.hypot(dx, dy))
    ox, oy = -dy / n * w / 2, dx / n * w / 2
    return P.poly([(x0 + ox, y0 + oy), (x1 + ox, y1 + oy), (x1 - ox, y1 - oy), (x0 - ox, y0 - oy)], c, r=r)


def pokeball(P, cx, cy, rad=4.5):
    P.ellipse(cx, cy, rad, rad, (230, 50, 50), ymax=cy - 1)
    P.ellipse(cx, cy, rad, rad, (245, 245, 245), ymin=cy)
    P.rect(int(cx - rad), cy, int(cx + rad), cy, (40, 40, 40), flat=True)
    P.rect(int(cx) - 1, cy - 1, int(cx) + 1, cy + 1, (250, 250, 250), flat=True)


def arm(P, side, pose, sleeve, skin, extra=None):
    """side -1 = viewer's left, +1 = viewer's right. Returns a callback for parts drawn after the head."""
    m = (lambda x: x) if side < 0 else (lambda x: 64 - x)
    sh = (m(17), 40)
    if pose == "down":
        P.poly([(m(18), 37), (m(11), 41), (m(9), 64), (m(17), 64)], sleeve)
        return None
    if pose == "hip":
        el, hand = (m(6), 52), (m(17), 59)
        limb(P, sh, el, 7, sleeve)
        limb(P, el, hand, 6, sleeve)
        P.ellipse(hand[0], hand[1], 3, 3, skin)
        return None
    if pose == "cross":
        limb(P, sh, (m(12), 52), 7, sleeve)
        return lambda: (limb(P, (m(12), 52), (m(42), 47), 7, sleeve), P.ellipse(m(43), 47, 3, 3, skin))
    if pose in ("ball", "fist", "orb"):
        el, hand = (m(8), 47), (m(12), 33)
        limb(P, sh, el, 7, sleeve)

        def after():
            limb(P, el, hand, 6, sleeve)
            P.ellipse(hand[0], hand[1], 3.5, 3.5, skin)
            if pose == "ball":
                pokeball(P, hand[0], hand[1] - 4)
            elif pose == "orb":
                P.ellipse(hand[0], hand[1] - 5, 4.5, 4.5, (200, 190, 255))
                P.rect(hand[0] - 2, hand[1] - 8, hand[0] - 1, hand[1] - 7, (255, 255, 255), flat=True)
        return after
    if pose == "point":
        el, hand = (m(6), 46), (m(2), 36)
        limb(P, sh, el, 7, sleeve)

        def after():
            limb(P, el, hand, 6, sleeve)
            P.ellipse(hand[0], hand[1], 3, 3, skin)
        return after
    if pose == "lantern":
        el, hand = (m(6), 50), (m(10), 56)
        limb(P, sh, el, 7, sleeve)
        limb(P, el, hand, 6, sleeve)
        P.rect(hand[0] - 4, hand[1] - 2, hand[0] + 4, hand[1] + 7, (60, 60, 70))
        P.rect(hand[0] - 2, hand[1], hand[0] + 2, hand[1] + 5, extra or (122, 208, 255), flat=True)
        P.ellipse(hand[0], hand[1] - 1, 3, 2, skin)
        return None
    return None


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
    P.poly([(20, 37), (44, 37), (48, 64), (16, 64)], shirt)                 # torso
    sleeve = (245, 245, 240) if key == "professor" else (shirt if "coat" in ex or key in LONG_SLEEVES else skin)
    if key == "borea":
        sleeve = (250, 250, 255)
    pose_l, pose_r = POSES.get(key, ("down", "down"))
    later = [arm(P, -1, pose_l, sleeve, skin, acc), arm(P, 1, pose_r, sleeve, skin, acc)]
    if key in ("player_m", "player_f", "sandro", "rocco", "flora", "perla", "helios"):
        P.rect(15, 38, 19, 44, shirt)                                       # short sleeves
        P.rect(45, 38, 49, 44, shirt)
    for cx in (17, 47):                                                     # round shoulders
        for y in range(37, 42):
            for x in range(cx - 6, cx + 7):
                if ((x - cx) / 6.5) ** 2 + ((y - 42) / 5.0) ** 2 > 1 and P.reg[y][x] and P.col[y][x] is not None \
                        and (x < 15 or x > 49):
                    P.col[y][x] = None
    # neck
    P.rect(29, 33, 35, 38, tone(skin, 0.88))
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
    if key == "selene":
        for x, y in ((22, 46), (38, 52), (30, 58), (44, 44), (19, 56)):
            P.rect(x, y, x, y, (255, 210, 63), flat=True)
    if key == "flora":
        P.poly([(16, 58), (24, 54), (32, 60), (40, 54), (48, 58), (50, 64), (14, 64)], tone(top, 0.85))

    # ---- head: anime proportions, round forehead and a pointed chin
    face = P.region()
    P.ellipse(32, 19, 11.5, 10.5, skin, r=face, ymax=23)
    P.poly([(20.5, 20), (43.5, 20), (42, 27), (37, 33), (32, 35), (27, 33), (22, 27)], skin, r=face)
    P.ellipse(20.5, 23, 1.6, 2.5, tone(skin, 0.92))                         # ears
    P.ellipse(43.5, 23, 1.6, 2.5, tone(skin, 0.92))
    if key not in ("sandro", "draco", "professor", "nox"):
        P.rect(23, 28, 25, 28, (240, 150, 140), flat=True)                   # blush
        P.rect(39, 28, 41, 28, (240, 150, 140), flat=True)
    # big eyes: lash line, white, two-tone iris, pupil and two highlights
    dark = (28, 24, 40)
    iris = {"nox": (130, 60, 170), "mara": (120, 80, 200), "borea": (90, 170, 230),
            "selene": (150, 120, 220), "aurelia": (230, 160, 40), "helios": (220, 90, 40),
            "flora": (70, 150, 60), "koralia": (40, 170, 170), "perla": (220, 110, 160)}.get(key, (70, 110, 170))
    narrow = key in ("nox", "draco", "sandro", "professor")
    for x0, side in ((24, -1), (35, 1)):
        top_y = 22 if narrow else 20
        P.rect(x0, top_y, x0 + 5, 26, EYE_W, flat=True)
        P.rect(x0 + 1, top_y, x0 + 4, 26, iris, flat=True)
        P.rect(x0 + 1, top_y + 3, x0 + 4, 26, tone(iris, 0.7), flat=True)
        P.rect(x0 + 2, top_y + 1, x0 + 3, 25, dark, flat=True)
        P.rect(x0 + 1, top_y + 1, x0 + 1, top_y + 1, EYE_W, flat=True)
        P.rect(x0 + 4, 25, x0 + 4, 25, (220, 230, 255), flat=True)
        P.rect(x0 - 1 if side < 0 else x0, top_y - 1, x0 + 5 if side < 0 else x0 + 6, top_y - 1, dark, flat=True)
        P.rect(x0 + (-1 if side < 0 else 6), top_y, x0 + (-1 if side < 0 else 6), top_y, dark, flat=True)
        by = top_y - 4
        P.rect(x0, by + (1 if side < 0 else 0), x0 + 2, by + (1 if side < 0 else 0), tone(hair, 0.6), flat=True)
        P.rect(x0 + 3, by + (0 if side < 0 else 1), x0 + 5, by + (0 if side < 0 else 1), tone(hair, 0.6), flat=True)
    P.rect(32, 28, 32, 29, tone(skin, 0.78), flat=True)                     # nose
    smile = key in ("player_m", "player_f", "rival", "perla", "aurelia", "flora", "koralia", "falko", "professor")
    if smile:
        P.rect(30, 31, 34, 31, (150, 60, 70), flat=True)
        P.rect(29, 30, 29, 30, (150, 60, 70), flat=True)
        P.rect(35, 30, 35, 30, (150, 60, 70), flat=True)
    else:
        P.rect(30, 31, 33, 31, (150, 60, 70), flat=True)
    if key == "draco":
        P.rect(38, 17, 38, 27, (150, 70, 60), flat=True)
    if "beard" in ex:
        P.poly([(21, 25), (43, 25), (40, 33), (32, 37), (24, 33)], hair)
        P.rect(29, 30, 35, 32, tone(skin, 0.95))
        P.rect(29, 31, 35, 31, (120, 50, 60), flat=True)
    if "mask" in ex:
        P.poly([(20, 27), (44, 27), (39, 34), (32, 36), (25, 34)], (40, 40, 44))
        P.rect(21, 27, 43, 27, acc, flat=True)

    # ---- hair: volume over the head, pointed locks, side bangs framing the face
    if hs != "bald":
        hr = P.region()
        P.ellipse(32, 15, 14.5, 11, hair, r=hr, ymax=17)
        # pointed fringe between the eyes
        for x, tip in ((19, 22), (23, 21), (27, 19), (31, 20), (35, 19), (39, 21), (42, 22)):
            P.poly([(x - 1, 14), (x + 5, 14), (x + 2, tip)], hair, r=hr)
        # side locks down to the chin
        P.poly([(17, 14), (23, 15), (22, 33), (18, 30)], hair, r=hr)
        P.poly([(41, 15), (47, 14), (46, 30), (42, 33)], hair, r=hr)
        # curved shine
        for x in range(22, 32):
            y = 8 + int(((x - 27) / 5) ** 2 * 1.5)
            P.rect(x, y, x, y, tone(hair, 1.45), flat=True)
    if hs == "spiky":
        sp = P.region()
        for x0, x1, tx, ty in ((15, 27, 11, 0), (21, 35, 25, -3), (29, 43, 40, -3), (36, 49, 52, 1), (40, 49, 56, 9)):
            P.poly([(x0, 13), (x1, 10), (tx, ty)], hair, r=sp)
    if hs == "bun":
        P.ellipse(32, 4, 6.5, 5, hair)
        P.rect(29, 2, 31, 2, tone(hair, 1.4), flat=True)
    if hs == "long":
        P.poly([(17, 18), (22, 18), (20, 50), (14, 54), (15, 40)], hair)
        P.poly([(42, 18), (47, 18), (49, 40), (50, 54), (44, 50)], hair)
    if hs == "tied":
        P.ellipse(46, 12, 3, 3, acc)                                         # hair tie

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
    for f in later:          # raised hands and crossed forearms go in front of the body and hair
        if f:
            f()
    return P.render()
