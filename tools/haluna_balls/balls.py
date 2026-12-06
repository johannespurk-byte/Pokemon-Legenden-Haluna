"""Haluna Poke Balls: every ball of the game drawn in one island style.

All balls start from the same Poke Ball template (battle sprite, bag icon, follower ball) and get
their own colours for the top half, the bottom half and the band, plus an island motif painted
onto the top half (waves, lei flowers, lava cracks, tiki eyes ...).

    python3 tools/haluna_balls/balls.py            writes graphics/balls, item icons, follower balls
    python3 tools/haluna_balls/balls.py preview F  writes only a preview sheet to F
"""
import math
import os
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEMPLATE = os.path.join(os.path.dirname(__file__), "template")


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def shades(base):
    """dark, shade, base, light"""
    return mix(base, (0, 0, 0), 0.42), mix(base, (0, 0, 0), 0.2), base, mix(base, (255, 255, 255), 0.45)


WHITE = (248, 248, 240)
CREAM = (250, 238, 205)

# name, file names (battle, icon, follower), top colour, bottom colour, band colour, motif, accent, accent 2
# The bag names stay the same, only the look changes.
BALLS = [
    # name        top               bottom          band            motif       accent           accent2
    ("poke",     (230, 72, 64),    WHITE,          (60, 52, 52),   "lei",      (255, 214, 90),  (255, 255, 255)),
    ("great",    (48, 120, 216),   WHITE,          (40, 48, 72),   "wave",     (255, 255, 255), (240, 80, 96)),
    ("ultra",    (40, 40, 48),     WHITE,          (24, 24, 24),   "sun",      (255, 206, 48),  (255, 150, 40)),
    ("master",   (128, 48, 176),   WHITE,          (40, 24, 56),   "star",     (255, 120, 180), (255, 230, 120)),
    ("safari",   (96, 150, 64),    CREAM,          (56, 64, 40),   "spots",    (60, 92, 40),    (200, 180, 90)),
    ("net",      (40, 168, 176),   WHITE,          (24, 56, 64),   "grid",     (24, 72, 88),    (255, 255, 255)),
    ("dive",     (32, 88, 200),    (200, 232, 255), (20, 40, 88),  "bubbles",  (210, 240, 255), (120, 200, 255)),
    ("nest",     (88, 168, 72),    (240, 220, 160), (48, 72, 32),  "leaf",     (40, 104, 40),   (190, 230, 120)),
    ("repeat",   (240, 136, 40),   WHITE,          (64, 40, 24),   "ring",     (255, 230, 80),  (200, 60, 40)),
    ("timer",    WHITE,            WHITE,          (60, 52, 52),   "bars",     (224, 64, 56),   (40, 40, 40)),
    ("luxury",   (32, 32, 40),     (40, 40, 48),   (200, 160, 40), "lei",      (230, 60, 60),   (255, 214, 90)),
    ("premier",  WHITE,            WHITE,          (200, 40, 40),  "ring",     (224, 64, 56),   (255, 180, 170)),
    ("dusk",     (72, 56, 120),    (64, 72, 64),   (24, 24, 40),   "sunset",   (248, 140, 72),  (240, 90, 120)),
    ("heal",     (248, 150, 190),  WHITE,          (120, 60, 90),  "flower",   (255, 255, 255), (255, 214, 90)),
    ("quick",    (72, 176, 240),   WHITE,          (32, 56, 88),   "bolt",     (255, 226, 64),  (255, 255, 255)),
    ("cherish",  (208, 40, 48),    (150, 24, 32),  (64, 16, 24),   "dots",     (120, 16, 24),   (255, 200, 200)),
    ("park",     (250, 200, 64),   WHITE,          (64, 64, 120),  "wave",     (72, 104, 216),  (255, 255, 255)),
    ("fast",     WHITE,            WHITE,          (60, 52, 52),   "chevron",  (248, 150, 32),  (240, 60, 40)),
    ("level",    (150, 96, 56),    WHITE,          (64, 40, 24),   "bars",     (232, 72, 56),   (255, 214, 90)),
    ("lure",     (64, 200, 200),   WHITE,          (24, 64, 72),   "wave",     (32, 96, 168),   (255, 255, 255)),
    ("heavy",    (130, 136, 150),  WHITE,          (40, 44, 56),   "plates",   (64, 96, 176),   (210, 216, 230)),
    ("love",     (248, 128, 176),  WHITE,          (96, 40, 64),   "heart",    (210, 40, 96),   (255, 255, 255)),
    ("friend",   (80, 176, 96),    WHITE,          (32, 64, 40),   "leaf",     (224, 64, 56),   (255, 214, 90)),
    ("moon",     (40, 56, 112),    (200, 200, 220), (16, 24, 48),  "moon",     (255, 226, 96),  (200, 210, 255)),
    ("sport",    (240, 150, 48),   WHITE,          (72, 40, 24),   "dots",     (120, 64, 24),   (255, 230, 160)),
    ("dream",    (248, 176, 216),  WHITE,          (120, 72, 120), "stars",    (176, 120, 232), (255, 255, 255)),
    ("beast",    (40, 72, 176),    (40, 40, 64),   (16, 16, 40),   "star",     (255, 220, 64),  (120, 220, 255)),
    # Haluna balls
    ("island",   (32, 184, 176),   WHITE,          (40, 56, 56),   "sunset",   (255, 200, 64),  (248, 104, 64)),
    ("surf",     (56, 160, 232),   (240, 216, 160), (40, 64, 96),  "surf",     (255, 255, 255), (150, 220, 255)),
    ("lava",     (48, 36, 40),     (200, 64, 40),  (24, 16, 16),   "cracks",   (255, 120, 32),  (255, 210, 64)),
    ("tiki",     (150, 96, 48),    (230, 200, 140), (56, 32, 16),  "tiki",     (90, 200, 80),   (255, 240, 200)),
]

NEW_BALLS = ["island", "surf", "lava", "tiki"]


# ---------------------------------------------------------------- motifs
# u, v: position on the top half, u = -1 (left) .. 1 (right), v = -1 (top) .. 0 (band).
# Return 0 = no paint, 1 = accent, 2 = accent 2.

def frac(x):
    return x - math.floor(x)


def motif(name, u, v):
    if name == "lei":  # flower garland just above the band
        if -0.5 < v < -0.12:
            return 1 if frac((u + 1) * 2.2) < 0.55 else 2
    elif name == "wave":
        w = -0.42 + 0.14 * math.sin(u * 5.5)
        if abs(v - w) < 0.13:
            return 1
        if abs(v - w + 0.32) < 0.08:
            return 2
    elif name == "sun":  # rays rising from the band
        a = math.atan2(-v + 0.05, u)
        if frac(a / math.pi * 5) < 0.42 and v < -0.15:
            return 1
        if u * u + (v + 0.05) ** 2 < 0.14:
            return 2
    elif name == "star":
        a = math.atan2(v + 0.5, u)
        r = math.hypot(u, v + 0.5)
        lim = 0.22 + 0.2 * (0.5 + 0.5 * math.cos(5 * (a + math.pi / 2)))
        if r < lim:
            return 1
        if abs(v + 0.15) < 0.08:
            return 2
    elif name == "spots":
        for cx, cy in ((-0.5, -0.6), (0.2, -0.75), (0.55, -0.35), (-0.15, -0.3)):
            if (u - cx) ** 2 + (v - cy) ** 2 < 0.05:
                return 1
    elif name == "grid":
        if frac((u + v) * 2.2) < 0.22 or frac((u - v) * 2.2) < 0.22:
            return 1
    elif name == "bubbles":
        for cx, cy, r in ((-0.45, -0.55, 0.22), (0.3, -0.7, 0.16), (0.35, -0.3, 0.12)):
            d = math.hypot(u - cx, v - cy)
            if d < r:
                return 2 if d < r * 0.55 else 1
    elif name == "leaf":
        if abs(v + 0.5 - 0.3 * u * u) < 0.3 - 0.25 * abs(u) and abs(u) < 0.75:
            return 2 if abs(v + 0.5 - 0.3 * u * u) < 0.06 else 1
    elif name == "ring":
        d = math.hypot(u, (v + 0.5) * 1.3)
        if abs(d - 0.38) < 0.12:
            return 1
        if d < 0.15:
            return 2
    elif name == "bars":
        if v < -0.2 and frac((u + 1) * 1.6) < 0.32:
            return 1
    elif name == "sunset":  # horizon bands of an island evening
        if -0.42 < v < -0.12:
            return 1
        if -0.68 < v <= -0.42:
            return 2
    elif name == "flower":  # plumeria
        a = math.atan2(v + 0.5, u)
        r = math.hypot(u, v + 0.5)
        if r < 0.12:
            return 2
        if r < 0.45 * (0.55 + 0.45 * abs(math.cos(2.5 * a))):
            return 1
    elif name == "bolt":
        x = u + (v + 0.5) * 0.9
        if -0.85 < v < -0.1 and abs(x - (0.18 if v < -0.5 else -0.18)) < 0.18:
            return 1
    elif name == "dots":
        if frac((u + 1) * 2.4) < 0.42 and frac((v + 1) * 2.4) < 0.42:
            return 1
    elif name == "chevron":
        if abs(v + 0.5 - abs(u) * 0.7 + 0.1) < 0.14:
            return 1
        if abs(v + 0.5 - abs(u) * 0.7 + 0.42) < 0.1:
            return 2
    elif name == "plates":
        if abs(v + 0.4) < 0.1 or abs(u) < 0.08:
            return 1
    elif name == "heart":
        x, y = u * 2.6, -(v + 0.5) * 2.6 + 0.3
        if (x * x + y * y - 1) ** 3 - x * x * y ** 3 < 0:
            return 1
    elif name == "moon":
        if math.hypot(u, v + 0.5) < 0.42 and math.hypot(u - 0.22, v + 0.62) > 0.34:
            return 1
        if (u + 0.6) ** 2 + (v + 0.75) ** 2 < 0.012 or (u - 0.6) ** 2 + (v + 0.25) ** 2 < 0.012:
            return 2
    elif name == "stars":
        for cx, cy in ((-0.45, -0.6), (0.4, -0.45), (0.0, -0.25)):
            if abs(u - cx) + abs(v - cy) < 0.18:
                return 1 if (cx, cy) != (0.0, -0.25) else 2
    elif name == "surf":  # rolling wave with white crest
        w = -0.38 + 0.18 * math.sin(u * 4 + 1.2)
        if v > w:
            return 2
        if v > w - 0.16:
            return 1
    elif name == "cracks":  # glowing lava veins
        for x0, y0, x1, y1 in ((-0.8, -0.2, -0.2, -0.55), (-0.2, -0.55, 0.15, -0.9), (-0.2, -0.55, 0.4, -0.35),
                               (0.4, -0.35, 0.85, -0.5), (0.4, -0.35, 0.3, -0.05)):
            dx, dy = x1 - x0, y1 - y0
            t = max(0, min(1, ((u - x0) * dx + (v - y0) * dy) / (dx * dx + dy * dy)))
            d = math.hypot(u - x0 - t * dx, v - y0 - t * dy)
            if d < 0.07:
                return 2
            if d < 0.15:
                return 1
    elif name == "tiki":  # two carved eyes and a mouth line
        for cx in (-0.38, 0.38):
            d = math.hypot(u - cx, (v + 0.55) * 1.2)
            if d < 0.12:
                return 2
            if d < 0.24:
                return 1
        if abs(v + 0.2) < 0.07 and abs(u) < 0.5:
            return 1
    return 0


# ---------------------------------------------------------------- drawing

def load(name):
    return Image.open(os.path.join(TEMPLATE, name))


def paint(im, box, top_idx, acc_idx, spec, sub=3):
    """paint the motif onto all top-half pixels of one frame; box = (x0, y0, size, cx, cy, r)"""
    x0, y0, size, cx, cy, r = box
    out = im.copy()
    for y in range(y0, y0 + size):
        for x in range(x0, x0 + size):
            i = im.getpixel((x, y))
            if i not in top_idx:
                continue
            votes = [0, 0, 0]
            for sy in range(sub):
                for sx in range(sub):
                    u = (x + (sx + 0.5) / sub - cx) / r
                    v = (y + (sy + 0.5) / sub - cy) / r
                    votes[motif(spec, u, v)] += 1
            m = max(range(3), key=lambda k: votes[k])
            if m and votes[m] * 2 >= sub * sub:
                out.putpixel((x, y), acc_idx[m - 1])
    return out


def pal_list(cols):
    flat = []
    for c in cols:
        flat += list(c)
    flat += [0] * (48 - len(flat))
    return flat


def battle(ball):
    name, top, bottom, band, spec, a1, a2 = ball
    im = load("battle.png")
    d, s, b, l = shades(top)
    bl = mix(bottom, (255, 255, 255), 0.3)
    bs = mix(bottom, (40, 40, 60), 0.38)
    pal = [(255, 255, 255), d, s, b, l, bl, bs, mix(band, (65, 65, 65), 0.35), mix(band, (0, 0, 0), 0.4), a1, a2]
    pal += [(255, 255, 255)] * (16 - len(pal))
    im = paint(im, (0, 0, 16, 8, 8, 6), {1, 2, 3, 4}, (9, 10), spec)
    im.putpalette(pal_list(pal))
    return im


def icon(ball):
    name, top, bottom, band, spec, a1, a2 = ball
    im = load("icon.png")
    d, s, b, l = shades(top)
    pal = [(180, 180, 180), mix(band, (40, 40, 40), 0.85), band,
           mix(bottom, (60, 60, 80), 0.45), mix(bottom, (90, 90, 130), 0.25), bottom, mix(bottom, (255, 255, 255), 0.6),
           d, s, mix(s, b, 0.5), b, l, a1, a2, (255, 0, 255), (255, 0, 255)]
    im = paint(im, (0, 0, 24, 12, 12, 9), {7, 8, 9, 10, 11}, (12, 13), spec)
    im.putpalette(pal_list(pal))
    return im, pal


def overworld(ball):
    name, top, bottom, band, spec, a1, a2 = ball
    im = load("overworld.png").copy()
    # the bottom half gets its own colour (index 1); the white beam of the opening frames stays white
    for f in range(5):
        for y in range(16, 32):
            for x in range(f * 16, f * 16 + 16):
                if im.getpixel((x, y)) == 0xE and (f < 3 or (f == 3 and y >= 26) or (f == 4 and y >= 29)):
                    im.putpixel((x, y), 1)
    for f in range(3):
        im = paint(im, (f * 16, 16, 16, f * 16 + 8, 25.5 if f < 2 else 24.5, 4.5), {0xB, 0xC}, (2, 3), spec, sub=4)
    src = im.getpalette()[:48]
    pal = [tuple(src[i * 3:i * 3 + 3]) for i in range(16)]
    d, s, b, l = shades(top)
    pal[1] = mix(bottom, (255, 255, 255), 0.25)
    pal[2], pal[3] = a1, a2
    pal[5], pal[6], pal[7] = mix(bottom, (60, 60, 90), 0.2), mix(bottom, (60, 60, 90), 0.4), mix(bottom, (20, 20, 60), 0.65)
    pal[0xB], pal[0xC], pal[0xD] = b, s, d
    pal[0xF] = mix(band, (0, 0, 0), 0.4)
    im.putpalette(pal_list(pal))
    return im


def write_pal(path, pal):
    with open(path, "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n16\n")
        for c in pal:
            f.write("%d %d %d\n" % c)


def write_all():
    for ball in BALLS:
        name = ball[0]
        battle(ball).save(os.path.join(ROOT, "graphics", "balls", name + ".png"))
        im, pal = icon(ball)
        im.save(os.path.join(ROOT, "graphics", "items", "icons", name + "_ball.png"))
        write_pal(os.path.join(ROOT, "graphics", "items", "icon_palettes", name + "_ball.pal"), pal)
        overworld(ball).save(os.path.join(ROOT, "graphics", "object_events", "pics", "misc", "ball_" + name + ".png"))
    print(len(BALLS), "balls written")


def preview(out):
    from PIL import ImageDraw
    cols = 8
    cw, chh = 120, 150
    rows = (len(BALLS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * chh), (40, 44, 52))
    dr = ImageDraw.Draw(sheet)
    for k, ball in enumerate(BALLS):
        x, y = (k % cols) * cw, (k // cols) * chh
        im, _ = icon(ball)
        ic = im.convert("RGBA")
        ic.putdata([(0, 0, 0, 0) if p[:3] == (180, 180, 180) else p for p in ic.getdata()])
        sheet.paste(ic.resize((96, 96), Image.NEAREST), (x + 12, y + 2), ic.resize((96, 96), Image.NEAREST))
        bt = battle(ball).convert("RGBA").crop((0, 0, 16, 16))
        bt.putdata([(0, 0, 0, 0) if i == 0 else p for i, p in zip(battle(ball).crop((0, 0, 16, 16)).getdata(), bt.getdata())])
        sheet.paste(bt.resize((32, 32), Image.NEAREST), (x + 14, y + 98), bt.resize((32, 32), Image.NEAREST))
        ow = overworld(ball).convert("RGBA").crop((0, 16, 16, 32))
        raw = overworld(ball).crop((0, 16, 16, 32))
        ow.putdata([(0, 0, 0, 0) if i == 0 else p for i, p in zip(raw.getdata(), ow.getdata())])
        sheet.paste(ow.resize((32, 32), Image.NEAREST), (x + 70, y + 98), ow.resize((32, 32), Image.NEAREST))
        label = name_of(ball[0])
        col = (255, 220, 120) if ball[0] in NEW_BALLS else (230, 230, 230)
        dr.text((x + 60 - len(label) * 3, y + 134), label, fill=col)
    sheet.save(out)


def name_of(n):
    return {"island": "Island Ball", "surf": "Surf Ball", "lava": "Lava Ball", "tiki": "Tiki Ball"}.get(
        n, n.capitalize() + " Ball")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "preview":
        preview(sys.argv[2])
    else:
        write_all()
