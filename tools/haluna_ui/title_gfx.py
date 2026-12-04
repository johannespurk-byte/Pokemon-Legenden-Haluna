#!/usr/bin/env python3
"""
Graphics for the Haluna intro and title screen (all drawn here, original art).

Background layers (mode 0, 4bpp tiles + tilemaps, written to graphics/haluna_title/):
  sky     BG3  sky gradient with stars, far and near sea            palette 4
  island  BG1  Haluna island: volcano, jungle, beach, palms (512 wide) palette 3
  layer2  BG2  clouds at the top (palette 5) and front waves (palette 2)
  logo    BG0  "POKeMON / HALUNA / LEGENDS" title logo               palette 0

Palettes exist in three moods (night, dawn, day); the intro blends between them.
Sprites: sun, the four guardian emblems, sea birds and a sail boat.

Run from the repository root:  python3 tools/haluna_ui/title_gfx.py
"""
import math
import os
import random
import struct

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "graphics", "haluna_title")
DOCS = os.path.join(ROOT, "docs")

W, H = 240, 160
HORIZON = 92
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dith(x, y, t):
    """True if a pixel at (x, y) should take the 'next' colour for blend factor t (0..1)."""
    return t * 16 > BAYER[y % 4][x % 4] + 0.5


# ---------------------------------------------------------------- palettes
def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def grad(c0, c1, k):
    return [lerp(c0, c1, i / (k - 1)) for i in range(k)]


SKY = {   # index 1..7 top -> horizon, 8/9 stars, 10..14 sea, 15 glint
    "day": grad((40, 104, 208), (196, 234, 252), 7) + [(150, 200, 240), (150, 200, 240),
            (210, 244, 252), (88, 176, 220), (48, 136, 204), (28, 96, 176), (180, 228, 248), (255, 255, 255)],
    "dawn": [(52, 48, 120), (104, 64, 140), (172, 84, 140), (228, 112, 120), (248, 152, 112), (255, 190, 120),
             (255, 222, 150), (255, 240, 220), (200, 150, 170),
             (255, 214, 150), (212, 132, 128), (128, 88, 136), (64, 56, 112), (255, 196, 150), (255, 236, 180)],
    "night": grad((4, 6, 24), (34, 46, 100), 7) + [(255, 255, 228), (140, 150, 200),
              (60, 76, 130), (18, 30, 70), (12, 22, 56), (8, 14, 40), (52, 70, 120), (110, 130, 190)],
}
ISLAND_DAY = [(18, 52, 40), (30, 96, 52), (56, 146, 58), (112, 196, 76), (178, 230, 110), (86, 70, 66),
              (138, 112, 92), (244, 224, 156), (210, 180, 110), (150, 100, 52), (98, 62, 36), (240, 250, 255),
              (140, 206, 240), (232, 80, 84), (250, 212, 80)]
WAVES_DAY = [(20, 78, 160), (36, 116, 198), (86, 168, 228), (170, 222, 248), (250, 254, 255)] + [(0, 0, 0)] * 10
CLOUDS_DAY = [(255, 255, 255), (226, 238, 250), (186, 206, 232), (150, 172, 210)] + [(0, 0, 0)] * 11
LOGO = [(20, 24, 64), (255, 214, 40), (232, 150, 24), (255, 250, 176), (40, 90, 200), (255, 140, 104),
        (240, 84, 92), (184, 40, 92), (255, 224, 206), (32, 172, 172), (20, 108, 120), (255, 255, 255),
        (10, 48, 72), (255, 232, 120), (150, 236, 224)]


def mood(colours, kind):
    """Night: dark blue silhouette, dawn: warm and a bit darker."""
    out = []
    for c in colours:
        if kind == "night":
            out.append(lerp(c, (10, 16, 40), 0.82))
        elif kind == "dawn":
            warm = (min(255, int(c[0] * 1.0 + 40)), int(c[1] * 0.78 + 10), int(c[2] * 0.7 + 20))
            out.append(lerp(c, warm, 0.6))
        else:
            out.append(c)
    return out


def palette_set(kind):
    """BG palettes 0..5 for one mood (16 colours each, index 0 transparent)."""
    sky = SKY[kind]
    pals = [
        [(0, 0, 0)] + LOGO,                                   # 0 logo
        [(0, 0, 0)] * 16,                                     # 1 unused
        [(0, 0, 0)] + mood(WAVES_DAY, kind),                  # 2 front waves
        [(0, 0, 0)] + mood(ISLAND_DAY, kind),                 # 3 island
        [sky[0]] + sky,                                       # 4 sky / sea
        [(0, 0, 0)] + mood(CLOUDS_DAY, kind),                 # 5 clouds
    ]
    if kind == "night":
        pals[5] = [(0, 0, 0)] + [(52, 62, 104), (40, 50, 90), (30, 38, 74), (22, 30, 60)] + [(0, 0, 0)] * 11
    if kind == "dawn":
        pals[5] = [(0, 0, 0)] + [(255, 214, 196), (248, 176, 168), (212, 132, 150), (160, 104, 140)] + [(0, 0, 0)] * 11
    return pals


def gba(c):
    return (c[0] >> 3) | ((c[1] >> 3) << 5) | ((c[2] >> 3) << 10)


def write_gbapal(path, pals):
    with open(path, "wb") as f:
        for p in pals:
            for c in p:
                f.write(struct.pack("<H", gba(c)))


def write_jasc(path, pals):
    """The committed source of a .gbapal (*.gbapal is gitignored; make builds it from the .pal)."""
    cols = [c for p in pals for c in p]
    with open(path, "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n%d\n" % len(cols))
        for c in cols:
            f.write("%d %d %d\n" % tuple(c[:3]))


# ---------------------------------------------------------------- tiles
class Layer:
    """An indexed canvas plus a palette number per 8x8 tile."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[0] * w for _ in range(h)]
        self.pal = [[0] * (w // 8) for _ in range(h // 8)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return 0

    def from_mask(self, mask, colour_fn):
        """mask: PIL 'L' image; colour_fn(x, y) -> index for every set pixel."""
        mp = mask.load()
        for y in range(min(self.h, mask.size[1])):
            for x in range(min(self.w, mask.size[0])):
                if mp[x, y] > 127:
                    self.px[y][x] = colour_fn(x, y)


def build_tiles(layers, tile_offset=0):
    """layers: list of Layer sharing one tileset. Returns (tiles, maps)."""
    tiles, index, maps = [], {}, []
    blank = tuple([0] * 64)
    tiles.append(blank)
    index[blank] = 0
    for L in layers:
        tw, th = L.w // 8, L.h // 8
        m = []
        for ty in range(th):
            for tx in range(tw):
                key = tuple(L.px[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))
                if key not in index:
                    index[key] = len(tiles)
                    tiles.append(key)
                m.append((tx, ty, index[key] + tile_offset, L.pal[ty][tx]))
        maps.append((tw, th, m))
    return tiles, maps


def save_tiles(path, tiles):
    rows = (len(tiles) + 15) // 16
    im = Image.new("P", (128, rows * 8), 0)
    im.putpalette([v for i in range(16) for v in (i * 16, i * 16, i * 16)])
    for i, t in enumerate(tiles):
        ox, oy = (i % 16) * 8, (i // 16) * 8
        for k, c in enumerate(t):
            im.putpixel((ox + k % 8, oy + k // 8), c)
    im.save(path, bits=4)


def save_map(path, tw, th, m):
    """Text BG tilemap. Maps wider than 32 tiles are split into 32x32 screen blocks."""
    blocks_x = max(1, tw // 32)
    data = bytearray()
    grid = {(x, y): (t, p) for x, y, t, p in m}
    for bx in range(blocks_x):
        for y in range(32):
            for x in range(32):
                t, p = grid.get((bx * 32 + x, y), (0, 0))
                data += struct.pack("<H", (t & 0x3FF) | (p << 12))
    with open(path, "wb") as f:
        f.write(data)


def save_sprite(path, img_rows, pal):
    """img_rows: list of rows of indices."""
    h, w = len(img_rows), len(img_rows[0])
    im = Image.new("P", (w, h), 0)
    flat = [v for c in pal for v in c]
    im.putpalette(flat + [0] * (48 - len(flat)))
    for y in range(h):
        for x in range(w):
            im.putpixel((x, y), img_rows[y][x])
    im.save(path, bits=4)


# ---------------------------------------------------------------- sky / sea (BG3)
def draw_sky():
    L = Layer(256, 256)
    rnd = random.Random(7)
    for y in range(256):
        for x in range(256):
            if y < HORIZON:
                f = y / HORIZON * 6.0
                band = int(f)
                c = 1 + band + (1 if dith(x, y, f - band) and band < 6 else 0)
            elif y < HORIZON + 2:
                c = 10
            elif y < 108:
                c = 11 if not dith(x, y, (y - HORIZON) / 16 * 0.5) else 12
            elif y < 126:
                c = 12 if not dith(x, y, (y - 108) / 18) else 13
            else:
                c = 13
            L.set(x, y, c)
    # stars
    for _ in range(70):
        x, y = rnd.randrange(256), rnd.randrange(2, HORIZON - 26)
        L.set(x, y, 8 if rnd.random() < 0.4 else 9)
        if rnd.random() < 0.15:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                L.set(x + dx, y + dy, 9)
    # sea shimmer: short highlight dashes, denser towards the horizon
    for _ in range(260):
        y = rnd.randrange(HORIZON + 3, 160)
        x = rnd.randrange(256)
        ln = rnd.randint(3, 9) if y < 110 else rnd.randint(5, 14)
        col = 14 if rnd.random() < 0.8 else 15
        for i in range(ln):
            L.set((x + i) % 256, y, col)
    # sun reflection column (glint colour 15, palette-cycled in code)
    for y in range(HORIZON + 3, 150):
        w = 3 + (y - HORIZON) // 6
        cx = 150
        for i in range(-w, w + 1):
            if rnd.random() < 0.35 and (y % 3 == 0):
                L.set(cx + i, y, 15)
    for ty in range(32):
        for tx in range(32):
            L.pal[ty][tx] = 4
    return L


# ---------------------------------------------------------------- island (BG1)
def draw_island():
    S = 4  # supersampling
    Wd, Hd = 512, 256
    base = 101
    mount = Image.new("L", (Wd * S, Hd * S), 0)
    d = ImageDraw.Draw(mount)

    def P(pts):
        return [(x * S, y * S) for x, y in pts]

    # main volcano with a soft caldera, left hill, right headland
    volcano = [(176, base), (214, 86), (246, 70), (272, 52), (290, 40), (300, 37), (312, 37), (322, 42),
               (338, 54), (362, 68), (392, 82), (420, 94), (436, base)]
    hill = [(150, base), (168, 90), (190, 78), (210, 74), (230, 80), (246, 92), (256, base)]
    head = [(400, base), (414, 92), (430, 86), (446, 88), (462, 96), (470, base)]
    for poly in (volcano, hill, head):
        d.polygon(P(poly), 255)
    mask = mount.resize((Wd, Hd), Image.LANCZOS)
    L = Layer(Wd, Hd)
    rnd = random.Random(11)
    noise = {}

    def nz(x, y):
        k = (x // 7, y // 5)
        if k not in noise:
            noise[k] = rnd.random()
        return noise[k]

    def jungle(x, y):
        # light from the upper left: shade by distance to the ridge line x=305
        h = (y - 37) / (base - 37)
        side = (x - 305) / 130.0
        lightv = 0.78 - side * 0.6 - h * 0.3 + (nz(x, y) - 0.5) * 0.18
        if y < 50:     # bare rock near the summit
            r = 0.5 - side * 0.3 + (nz(x, y) - 0.5) * 0.4
            return 7 if dith(x, y, max(0, min(1, r))) else 6
        levels = [1, 2, 3, 4, 5]
        f = max(0, min(3.999, lightv * 4))
        i = int(f)
        return levels[i + 1] if dith(x, y, f - i) else levels[i]

    L.from_mask(mask, jungle)
    # tree-top bumps along the silhouettes for a jungle edge
    for x in range(150, 471):
        for y in range(30, base):
            if L.get(x, y) and not L.get(x, y - 1):
                if rnd.random() < 0.35:
                    L.set(x, y - 1, 3)
                break
    # dark outline on the sky side
    edge = [(x, y) for y in range(Hd) for x in range(Wd) if L.get(x, y) and
            any(not L.get(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, -1)))]
    for x, y in edge:
        L.set(x, y, 1)
    # waterfall on the volcano
    for y in range(60, 98):
        x = 332 + (y - 60) // 10
        for i in range(2):
            L.set(x + i, y, 12 if (y + i) % 3 else 13)
    for i in range(-3, 6):
        L.set(332 + 4 + i, 98, 13)
    # beach strip
    for x in range(140, 480):
        top = base - 3 + int(1.5 * math.sin(x / 11.0))
        for y in range(top, base + 3):
            if 146 + (y - top) * 2 < x < 474 - (y - top) * 2:
                L.set(x, y, 8 if dith(x, y, 0.25 + (y - top) / 8) is False else 9)
    # palm trees
    def palm(px, py, lean, height):
        top_x, top_y = px + lean, py - height
        for i in range(height):
            t = i / height
            x = int(round(px + lean * t * t))
            y = py - i
            L.set(x, y, 10)
            L.set(x + 1, y, 11)
        for ang, ln in ((-160, 14), (-130, 12), (-20, 14), (-50, 12), (-95, 8), (180, 11), (0, 11)):
            a = math.radians(ang)
            for i in range(ln):
                droop = (i / ln) ** 2 * 5
                x = int(round(top_x + math.cos(a) * i))
                y = int(round(top_y + math.sin(a) * i * 0.6 + droop))
                L.set(x, y, 2)
                L.set(x, y + 1, 1 if i > ln - 3 else 3)
        L.set(top_x, top_y + 1, 11)
        L.set(top_x + 1, top_y + 2, 11)

    palm(160, base - 1, -6, 20)
    palm(174, base - 1, 5, 16)
    palm(452, base - 1, 7, 18)
    palm(440, base - 2, -4, 13)
    # red and yellow flowers in the jungle
    for _ in range(40):
        x, y = rnd.randrange(180, 430), rnd.randrange(70, base - 4)
        if L.get(x, y) in (3, 4):
            L.set(x, y, 14 if rnd.random() < 0.5 else 15)
    for ty in range(Hd // 8):
        for tx in range(Wd // 8):
            L.pal[ty][tx] = 3
    return L


# ---------------------------------------------------------------- clouds + waves (BG2)
def draw_layer2():
    L = Layer(256, 256)
    S = 4
    m = Image.new("L", (256 * S, 64 * S), 0)
    d = ImageDraw.Draw(m)
    rnd = random.Random(5)
    puffs = []
    for cx, cy, scale in ((30, 26, 1.0), (118, 16, 0.8), (190, 32, 1.15), (250, 20, 0.7)):
        for k in range(7):
            ox = (k - 3) * 9 * scale + rnd.uniform(-3, 3)
            oy = -abs(k - 3) * -2.2 * scale - (6 - abs(k - 3) * 2) * scale
            r = (11 - abs(k - 3) * 1.6) * scale
            puffs.append((cx + ox, cy + oy, r))
        puffs.append((cx, cy + 4 * scale, 18 * scale))
    for cx, cy, r in puffs:
        for wrap in (-256, 0, 256):
            d.ellipse([((cx + wrap) - r) * S, (cy - r) * S, ((cx + wrap) + r) * S, (cy + r) * S], 255)
    # flat bottoms
    d.rectangle([0, 38 * S, 256 * S, 64 * S], 0)
    mask = m.resize((256, 64), Image.LANCZOS)
    mp = mask.load()
    for y in range(64):
        for x in range(256):
            if mp[x, y] > 127:
                # lit from above: lighter at the top of each cloud
                above = sum(1 for k in range(1, 7) if y - k >= 0 and mp[x, y - k] > 127)
                below = sum(1 for k in range(1, 5) if y + k < 64 and mp[x, y + k] > 127)
                if above < 2:
                    c = 1
                elif below < 1:
                    c = 4
                elif below < 3:
                    c = 3
                else:
                    c = 2 if dith(x, y, 0.3) else 1
                L.set(x, y, c)
    for ty in range(8):
        for tx in range(32):
            L.pal[ty][tx] = 5
    # front waves (rows 17..19 -> y 136..159), periodic every 64 px
    for y in range(136, 160):
        for x in range(256):
            crest = 140 + 3 * math.sin(x * 2 * math.pi / 64) + 1.5 * math.sin(x * 2 * math.pi / 32 + 1)
            if y < crest:
                continue
            dy = y - crest
            if dy < 1.2:
                c = 5
            elif dy < 2.6:
                c = 4
            elif dy < 6:
                c = 3 if dith(x, y, 1 - (dy - 2.6) / 3.4) else 2
            else:
                c = 2 if dith(x, y, max(0, 1 - (dy - 6) / 10)) else 1
            L.set(x, y, c)
        # foam streaks
    for k in range(10):
        x0 = (k * 26 + 9) % 256
        y0 = 150 + (k * 7) % 8
        for i in range(6 + k % 4):
            L.set((x0 + i) % 256, y0, 4)
    for ty in range(17, 20):
        for tx in range(32):
            L.pal[ty][tx] = 2
    return L


# ---------------------------------------------------------------- logo (BG0)
def arc(cx, cy, rx, ry, a0, a1, steps=10):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]


GLYPHS = {
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]],
    "A": [[(0, 1), (0, .45)] + arc(.5, .45, .5, .45, 180, 360) + [(1, 1)], [(0, .6), (1, .6)]],
    "L": [[(0, 0), (0, 1), (1, 1)]],
    "U": [[(0, 0), (0, .55)] + arc(.5, .55, .5, .45, 180, 0) + [(1, 0)]],
    "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    "P": [[(0, 1), (0, 0), (.55, 0)] + arc(.55, .27, .45, .27, -90, 90) + [(0, .54)]],
    "O": [arc(.5, .5, .5, .5, 0, 360, 24)],
    "K": [[(0, 0), (0, 1)], [(1, 0), (0, .62)], [(.32, .42), (1, 1)]],
    "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .5), (.82, .5)]],
    "M": [[(0, 1), (0, 0), (.5, .62), (1, 0), (1, 1)]],
    "G": [arc(.5, .5, .5, .5, -40, -320, 20) , [(.55, .58), (1, .58), (1, 1)]],
    "D": [[(0, 0), (0, 1), (.45, 1)] + arc(.45, .5, .55, .5, 90, -90) + [(0, 0)]],
    "S": [arc(.5, .27, .5, .25, -20, -270, 16) + arc(.5, .75, .5, .25, -90, 160, 16)],
}
WIDTH = {"M": 1.25, "O": 1.05, "G": 1.05, "L": .8, "E": .8, "K": .9, "P": .85}


def text_mask(text, h, stroke, spacing, S=4):
    """Render bold rounded stroke letters; returns an 'L' mask of the text."""
    widths = [h * WIDTH.get(ch, .9) * 0.78 for ch in text]
    tot = sum(widths) + spacing * (len(text) - 1) + stroke * 2 + 4
    im = Image.new("L", (int(tot * S) + 8, int((h + stroke * 2 + 8) * S)), 0)
    d = ImageDraw.Draw(im)
    x = stroke + 2
    accents = []
    for ch, w in zip(text, widths):
        g = "E" if ch == "É" else ch
        for path in GLYPHS[g]:
            pts = [((x + px * w) * S, (stroke + 4 + py * h) * S) for px, py in path]
            d.line(pts, fill=255, width=int(stroke * S), joint="curve")
            r = stroke * S / 2
            for px, py in (pts[0], pts[-1]):
                d.ellipse([px - r, py - r, px + r, py + r], 255)
        if ch == "É":
            accents.append(x + w * .55)
        x += w + spacing
    for ax in accents:   # accent over the E
        d.line([((ax - 1) * S, (2.5) * S), ((ax + 3) * S, (0.2) * S)], fill=255, width=int(stroke * .8 * S))
    return im.resize((im.size[0] // S, im.size[1] // S), Image.LANCZOS)


def stamp(L, mask, ox, oy, fill_fn, outline, outline_w=1, shadow=None):
    mp = mask.load()
    mw, mh = mask.size
    on = lambda x, y: 0 <= x < mw and 0 <= y < mh and mp[x, y] > 110
    pts = [(x, y) for y in range(mh) for x in range(mw) if on(x, y)]
    s = set(pts)
    ys = [y for _, y in pts]
    y0, y1 = min(ys), max(ys)
    if shadow is not None:
        for x, y in pts:
            for k in range(1, outline_w + 3):
                if (x, y + k) not in s:
                    L.set(ox + x + 1, oy + y + k, shadow)
    ring = set()
    for x, y in pts:
        for dx in range(-outline_w, outline_w + 1):
            for dy in range(-outline_w, outline_w + 1):
                if abs(dx) + abs(dy) <= outline_w + (1 if outline_w > 1 else 0) and (x + dx, y + dy) not in s:
                    ring.add((x + dx, y + dy))
    for x, y in ring:
        L.set(ox + x, oy + y, outline)
    for x, y in pts:
        top_edge = (x, y - 1) not in s
        L.set(ox + x, oy + y, fill_fn(x, y, (y - y0) / max(1, y1 - y0), top_edge))


def draw_logo():
    L = Layer(256, 256)
    # palette 0 indices: 1 navy outline, 2 yellow, 3 yellow shade, 4 yellow light, 5 blue,
    # 6 coral light, 7 coral, 8 coral dark, 9 coral highlight, 10 teal, 11 teal dark,
    # 12 white, 13 deep shadow, 14 gold, 15 light teal
    # "POKeMON"
    m = text_mask("POKÉMON", 13, 4.2, 2.5)
    ox = (240 - m.size[0]) // 2
    stamp(L, m, ox, 2, lambda x, y, t, top: 4 if top else (2 if dith(x, y, 1 - t * 1.4) else 3), 5, 2, shadow=1)
    # "HALUNA"
    m = text_mask("HALUNA", 30, 7.0, 10)
    ox = (240 - m.size[0]) // 2
    def coral(x, y, t, top):
        if top or (t < .12 and dith(x, y, .5)):
            return 9
        f = t * 2.2
        i = int(min(1.999, f))
        return [6, 7, 8][i + 1] if dith(x, y, f - i) else [6, 7, 8][i]
    stamp(L, m, ox, 22, coral, 1, 2, shadow=13)
    # ribbon with "LEGENDS"
    rx0, rx1, ry0, ry1 = 62, 178, 63, 76
    for y in range(ry0 - 2, ry1 + 3):
        for x in range(rx0 - 12, rx1 + 13):
            inside = rx0 <= x <= rx1 and ry0 <= y <= ry1
            tail = (rx0 - 12 <= x < rx0 or rx1 < x <= rx1 + 12) and ry0 + 3 <= y <= ry1 + 2 \
                and not (abs(y - (ry0 + ry1 + 5) / 2) < (abs(x - (rx0 if x < rx0 else rx1)) - 7))
            if inside:
                L.set(x, y, 15 if y == ry0 else (10 if y < ry1 - 1 else 11))
            elif tail:
                L.set(x, y, 11)
            if (inside and (y in (ry0 - 1, ry1 + 1))):
                L.set(x, y, 1)
    for x in range(rx0 - 1, rx1 + 2):
        L.set(x, ry0 - 1, 1)
        L.set(x, ry1 + 1, 1)
    m = text_mask("LEGENDS", 7, 2.0, 2.2)
    ox = (240 - m.size[0]) // 2
    stamp(L, m, ox, ry0 - 2, lambda x, y, t, top: 12, 13, 1)
    # sparkle stars
    for sx, sy in ((214, 24), (30, 56), (204, 66)):
        for i in range(-3, 4):
            L.set(sx + i, sy, 14 if abs(i) < 3 else 12)
            L.set(sx, sy + i, 14 if abs(i) < 3 else 12)
        L.set(sx, sy, 12)
    for ty in range(32):
        for tx in range(32):
            L.pal[ty][tx] = 0
    return L


# ---------------------------------------------------------------- sprites
GUARD_PAL = [(0, 0, 0), (255, 255, 255), (40, 30, 56), (255, 236, 110), (248, 184, 40), (196, 112, 24),
             (255, 186, 220), (236, 104, 170), (160, 56, 120), (176, 240, 120), (80, 184, 72), (32, 112, 56),
             (170, 220, 255), (70, 140, 230), (36, 74, 160), (255, 120, 60)]
MISC_PAL = [(0, 0, 0), (255, 252, 230), (255, 230, 130), (255, 186, 90), (255, 140, 70), (250, 250, 250),
            (190, 200, 214), (60, 64, 84), (196, 64, 48), (130, 40, 36), (240, 224, 200), (120, 90, 60),
            (255, 255, 255), (0, 0, 0), (0, 0, 0), (0, 0, 0)]


def sprite_canvas(w, h):
    return [[0] * w for _ in range(h)]


def poly_fill(c, pts, col, S=4):
    h, w = len(c), len(c[0])
    im = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(im).polygon([(x * S, y * S) for x, y in pts], 255)
    im = im.resize((w, h), Image.LANCZOS)
    p = im.load()
    for y in range(h):
        for x in range(w):
            if p[x, y] > 120:
                c[y][x] = col


def ellipse_fill(c, cx, cy, rx, ry, col):
    for y in range(len(c)):
        for x in range(len(c[0])):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                c[y][x] = col


def outline(c, col, glow=None):
    h, w = len(c), len(c[0])
    src = [r[:] for r in c]
    for y in range(h):
        for x in range(w):
            if src[y][x] == 0 and any(0 <= x + dx < w and 0 <= y + dy < h and src[y + dy][x + dx] not in (0,)
                                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                c[y][x] = col
    if glow:
        src = [r[:] for r in c]
        for y in range(h):
            for x in range(w):
                if src[y][x] == 0 and any(0 <= x + dx < w and 0 <= y + dy < h and src[y + dy][x + dx] == col
                                          for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    c[y][x] = glow


def shade(c, cols, light=(-1, -1)):
    """Re-colour a filled region (cols[1]) with a light and a dark rim."""
    h, w = len(c), len(c[0])
    src = [r[:] for r in c]
    for y in range(h):
        for x in range(w):
            if src[y][x] == cols[1]:
                lx, ly = x - light[0] * 2, y - light[1] * 2
                if not (0 <= lx < w and 0 <= ly < h) or src[ly][lx] != cols[1]:
                    c[y][x] = cols[0]
                dx, dy = x + light[0] * 2, y + light[1] * 2
                if not (0 <= dx < w and 0 <= dy < h) or src[dy][dx] != cols[1]:
                    c[y][x] = cols[2]


def guardian(kind):
    c = sprite_canvas(32, 32)
    cols = {"elec": (3, 4, 5), "psy": (6, 7, 8), "grass": (9, 10, 11), "water": (12, 13, 14)}[kind]
    # two shell halves forming a mask
    poly_fill(c, [(16, 5), (8, 8), (5, 15), (7, 23), (12, 27), (16, 25)], cols[1])
    poly_fill(c, [(16, 5), (24, 8), (27, 15), (25, 23), (20, 27), (16, 25)], cols[1])
    if kind == "elec":      # zig-zag crest
        poly_fill(c, [(13, 6), (16, 0), (17, 4), (20, 1), (19, 7)], cols[1])
    elif kind == "psy":     # butterfly wings
        poly_fill(c, [(6, 12), (1, 6), (2, 16), (6, 19)], cols[1])
        poly_fill(c, [(26, 12), (31, 6), (30, 16), (26, 19)], cols[1])
    elif kind == "grass":   # horns
        poly_fill(c, [(9, 9), (4, 2), (7, 3), (12, 7)], cols[1])
        poly_fill(c, [(23, 9), (28, 2), (25, 3), (20, 7)], cols[1])
    elif kind == "water":   # fin tail below
        poly_fill(c, [(13, 25), (16, 31), (19, 25)], cols[1])
        poly_fill(c, [(5, 17), (1, 22), (7, 22)], cols[1])
        poly_fill(c, [(27, 17), (31, 22), (25, 22)], cols[1])
    shade(c, cols)
    # seam and eyes
    for y in range(7, 26):
        if c[y][16]:
            c[y][16] = cols[2]
    for ex in (11, 20):
        ellipse_fill(c, ex + .5, 16, 2.2, 1.4, 1)
        c[16][ex] = 2
        c[16][ex + 1] = 2
    outline(c, 2, glow=1)
    return c


def sun():
    c = sprite_canvas(32, 32)
    ellipse_fill(c, 16, 16, 15, 15, 4)
    ellipse_fill(c, 16, 16, 12.5, 12.5, 3)
    ellipse_fill(c, 16, 16, 10, 10, 2)
    ellipse_fill(c, 15, 15, 7, 7, 1)
    return c


def bird(frame):
    c = sprite_canvas(16, 16)
    if frame == 0:   # wings up
        poly_fill(c, [(8, 9), (2, 3), (4, 3), (8, 7), (12, 3), (14, 3)], 5)
    else:            # wings down
        poly_fill(c, [(8, 7), (1, 10), (3, 11), (8, 9), (13, 11), (15, 10)], 5)
    ellipse_fill(c, 8, 8.5, 2.5, 1.6, 5)
    c[8][10] = 4
    c[8][11] = 3
    shade(c, (12, 5, 6), light=(0, -1))
    outline(c, 7)
    return c


def boat():
    c = sprite_canvas(32, 32)
    poly_fill(c, [(15, 4), (15, 24), (5, 24)], 10)      # front sail
    poly_fill(c, [(17, 2), (17, 24), (27, 24)], 5)      # main sail
    for y in range(2, 27):
        c[y][16] = 11
    poly_fill(c, [(3, 25), (29, 25), (25, 30), (7, 30)], 8)
    for x in range(7, 26):
        c[29][x] = 9
    shade(c, (12, 5, 6), light=(-1, 0))
    outline(c, 7)
    return c


# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True)
    sky, island, layer2, logo = draw_sky(), draw_island(), draw_layer2(), draw_logo()
    # charbase 0: sky + logo, charbase 1: island, charbase 2: clouds + waves
    t0, (msky, mlogo) = build_tiles([sky, logo])
    t1, (misl,) = build_tiles([island])
    t2, (ml2,) = build_tiles([layer2])
    print("tiles: sky+logo", len(t0), "island", len(t1), "layer2", len(t2))
    assert len(t0) <= 512 and len(t1) <= 512 and len(t2) <= 512
    save_tiles(os.path.join(OUT, "tiles_sky_logo.png"), t0)
    save_tiles(os.path.join(OUT, "tiles_island.png"), t1)
    save_tiles(os.path.join(OUT, "tiles_layer2.png"), t2)
    save_map(os.path.join(OUT, "sky.bin"), *msky)
    save_map(os.path.join(OUT, "logo.bin"), *mlogo)
    save_map(os.path.join(OUT, "island.bin"), *misl)
    save_map(os.path.join(OUT, "layer2.bin"), *ml2)
    for kind in ("night", "dawn", "day"):
        write_gbapal(os.path.join(OUT, f"bg_{kind}.gbapal"), palette_set(kind))
        write_jasc(os.path.join(OUT, f"bg_{kind}.pal"), palette_set(kind))
    # sprites
    gsheet = sum((guardian(k) for k in ("elec", "psy", "grass", "water")), [])
    save_sprite(os.path.join(OUT, "guardians.png"), gsheet, GUARD_PAL)
    save_sprite(os.path.join(OUT, "sun.png"), sun(), MISC_PAL)
    save_sprite(os.path.join(OUT, "birds.png"), bird(0) + bird(1), MISC_PAL)
    save_sprite(os.path.join(OUT, "boat.png"), boat(), MISC_PAL)
    preview(sky, island, layer2, logo)


def compose(sky, island, layer2, logo, kind, island_x, with_logo, sprites=()):
    pals = palette_set(kind)
    img = Image.new("RGB", (W, H))
    p = img.load()
    for y in range(H):
        for x in range(W):
            c = pals[4][sky.px[y][x]]
            lc = layer2.px[y][x]
            if lc:
                c = pals[layer2.pal[y // 8][x // 8]][lc]
            ic = island.px[y][(x + island_x) % 512]
            if ic:
                c = pals[3][ic]
            if with_logo and logo.px[y][x]:
                c = pals[0][logo.px[y][x]]
            p[x, y] = c
    for spr, pal, sx, sy in sprites:
        for yy, row in enumerate(spr):
            for xx, v in enumerate(row):
                if v and 0 <= sx + xx < W and 0 <= sy + yy < H:
                    p[sx + xx, sy + yy] = pal[v]
    return img


def preview(sky, island, layer2, logo):
    g = [guardian(k) for k in ("elec", "psy", "grass", "water")]
    frames = [
        ("Nacht", compose(sky, island, layer2, logo, "night", 40, False)),
        ("Morgen", compose(sky, island, layer2, logo, "dawn", 120, False, [(sun(), MISC_PAL, 136, 60)])),
        ("Waechter", compose(sky, island, layer2, logo, "day", 180, False,
                             [(g[0], GUARD_PAL, 40, 30), (g[1], GUARD_PAL, 170, 26), (g[2], GUARD_PAL, 60, 90),
                              (g[3], GUARD_PAL, 150, 96), (sun(), MISC_PAL, 200, 12)])),
        ("Titel", compose(sky, island, layer2, logo, "day", 200, True,
                          [(bird(0), MISC_PAL, 190, 84), (bird(1), MISC_PAL, 206, 92), (boat(), MISC_PAL, 30, 104)])),
    ]
    sheet = Image.new("RGB", (W * 2 * 2 + 12, H * 2 * 2 + 12), (30, 30, 40))
    for i, (_, im) in enumerate(frames):
        sheet.paste(im.resize((W * 2, H * 2), Image.NEAREST), (4 + (i % 2) * (W * 2 + 4), 4 + (i // 2) * (H * 2 + 4)))
    sheet.save(os.path.join(DOCS, "haluna_intro_title.png"))
    print("wrote docs/haluna_intro_title.png")


if __name__ == "__main__":
    main()
