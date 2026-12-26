#!/usr/bin/env python3
"""
The tileset of the sky area (gTileset_HalunaSky): islands of cloud in a blue sky, rainbow bridges,
wind crystals, pillars and the wind whirl. Everything is drawn here; build_maps.py imports the ids.

Run from the repository root:  python3 tools/haluna_map/sky_art.py
"""
import math
import os
import re
import struct

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIR = os.path.join(ROOT, "data", "tilesets", "secondary", "haluna_sky")

SKY1, SKY2, SKY3, OUT, C1, C2, C3, WHITE, GOLD, GOLD2, DARK, PINK, MINT, TUFT, VIOLET = range(1, 16)
COLOURS = [(255, 0, 255), (88, 144, 224), (112, 168, 240), (152, 200, 248), (120, 144, 208), (168, 184, 232),
           (200, 212, 244), (228, 236, 252), (248, 252, 255), (248, 208, 88), (208, 144, 48), (72, 80, 136),
           (248, 168, 200), (152, 232, 200), (144, 164, 216), (176, 144, 224)]
SLOT = 6

NAMES = ["sky", "sky_b", "sky_c", "sky_d", "nw", "n", "ne", "w", "c", "e", "sw", "s", "se", "inw", "ine", "isw", "ise",
         "c_b", "c_c", "tuft", "h_top", "h_mid", "h_low", "v_left", "v_mid", "v_right", "pillar_top", "pillar",
         "crystal", "whirl", "sign", "star", "under_l", "under", "under_r", "ring", "throne_l", "throne_r"]
ID = {n: 0x200 + i for i, n in enumerate(NAMES)}


def puff(t):
    """edge of a row of cloud puffs, 8 pixels each: how far the edge is set back at t"""
    u = t % 8 - 3.5
    return 4 - math.sqrt(max(0.0, 16 - u * u))


def sky(x, y, kind=0):
    if kind == 1 and ((x - 7) / 6) ** 2 + ((y - 9) / 2.2) ** 2 < 1:
        return SKY2 if y > 8 else SKY3
    if kind == 2 and (((x - 4) / 4) ** 2 + ((y - 5) / 1.6) ** 2 < 1 or ((x - 11) / 4) ** 2 + ((y - 12) / 1.6) ** 2 < 1):
        return SKY2
    if kind == 3 and (x, y) in ((4, 3), (3, 4), (4, 4), (5, 4), (4, 5), (12, 11)):
        return SKY3 if (x, y) != (4, 4) else WHITE
    return SKY1


def fluff(x, y, seed=0):
    """soft pattern on top of the cloud"""
    a = ((x - 4 - seed * 3) % 16 - 3.5) / 4.5, ((y - 3 - seed * 5) % 16 - 2.5) / 2.6
    r = a[0] ** 2 + a[1] ** 2
    if r < 1:
        return C3 if a[1] > 0.35 and r > 0.45 else WHITE
    return WHITE if (x * 5 + y * 3 + seed) % 23 else C3


def cloud(x, y, n=False, s=False, w=False, e=False, inner=None):
    """one pixel of a cloud block; n/s/w/e: open sky on that side, inner: (dx, dy) of an open corner"""
    dn = y - 2 - puff(x) if n else 99
    ds = 13 - y - puff(x + 4) if s else 99
    dw = x - 2 - puff(y) if w else 99
    de = 13 - x - puff(y + 4) if e else 99

    def join(a, b):
        r = 9
        return r - math.hypot(max(r - a, 0), max(r - b, 0)) if a < 99 and b < 99 else min(a, b)
    d = min(join(dn, dw), join(dn, de), join(ds, dw), join(ds, de))
    low = ds if s else 99
    if inner:
        cx, cy = (-0.5 if inner[0] < 0 else 15.5), (-0.5 if inner[1] < 0 else 15.5)
        d = math.hypot(x - cx, y - cy) - 4.2
        low = d if inner[1] > 0 else 99
    if d < 0:
        return sky(x, y)
    if d < 1:
        return OUT
    if low < 3:
        return C1
    if low < 6 or d < 2:
        return C2
    if low < 8 or d < 3.4:
        return C3
    return fluff(x, y)


BANDS = [OUT, PINK, PINK, GOLD, GOLD, MINT, MINT, SKY3, SKY3, VIOLET, VIOLET, OUT]


def rainbow(t, along):
    """a bridge 3 blocks wide: t runs across it (0..47)"""
    if t < 5 or t > 42:
        return None
    if t in (5, 6, 41, 42):
        return OUT if t in (5, 42) else WHITE
    band = [PINK, GOLD, MINT, SKY3, VIOLET][(t - 7) * 5 // 34]
    if (along + t) % 16 in (0, 1) and (t * 7) % 3 == 0:
        return WHITE
    return band


def draw(name):
    def f(x, y):
        if name.startswith("sky"):
            return sky(x, y, {"sky": 0, "sky_b": 1, "sky_c": 2, "sky_d": 3}[name])
        if name in ("nw", "n", "ne", "w", "e", "sw", "s", "se"):
            return cloud(x, y, *(k in name for k in "nswe"))
        if name in ("inw", "ine", "isw", "ise"):
            return cloud(x, y, inner=(-1 if name[2] == "w" else 1, -1 if name[1] == "n" else 1))
        if name in ("c", "c_b", "c_c"):
            return fluff(x, y, {"c": 0, "c_b": 1, "c_c": 2}[name])
        base = fluff(x, y)
        if name == "tuft":
            for cx, cy in ((4, 6), (12, 6), (8, 12), (0, 12), (16, 12)):
                r = math.hypot((x - cx), (y - cy) * 1.15)
                if r < 4.6:
                    return TUFT if r > 3.7 or y - cy > 2 else C1 if y - cy > 0 else C2 if r > 2 else C3
            return C2
        if name.startswith("h_"):
            k = rainbow(y + 16 * ("h_top", "h_mid", "h_low").index(name), x)
            return k if k is not None else sky(x, y)
        if name.startswith("v_"):
            k = rainbow(x + 16 * ("v_left", "v_mid", "v_right").index(name), y)
            return k if k is not None else sky(x, y)
        if name in ("pillar_top", "pillar"):
            yy = y + (16 if name == "pillar" else 0)
            if 3 <= yy <= 7 and 2 <= x <= 13:
                return DARK if yy in (3, 7) or x in (2, 13) else GOLD if yy < 6 else GOLD2
            if 8 <= yy <= 26 and 4 <= x <= 11:
                return DARK if x in (4, 11) else WHITE if x == 6 else C1 if x in (9, 10) else C3
            if 27 <= yy <= 30 and 2 <= x <= 13:
                return DARK if yy in (27, 30) or x in (2, 13) else C2
            return base
        if name == "crystal":
            u, v = abs(x - 7.5), y
            top = 1 + u * 1.3
            if u < 5.5 and top <= v <= 14 - u * 0.5:
                edge = u > 4.4 or v < top + 1.3 or v > 13 - u * 0.5
                return DARK if edge else MINT if x < 6 else SKY3 if x < 9 else VIOLET
            return C2 if v > 11 and u < 7 else base
        if name == "whirl":
            dx, dy = x - 7.5, (y - 8) * 1.4
            r = math.hypot(dx, dy)
            a = (math.atan2(dy, dx) + r * 0.75) % (2 * math.pi)
            if r < 7.8:
                return DARK if r < 1.4 else SKY1 if a < 1.6 else SKY3 if a < 3.2 else SKY2 if a < 4.8 else WHITE
            return base
        if name == "sign":
            if 1 <= x <= 14 and 2 <= y <= 10:
                if x in (1, 14) or y in (2, 10):
                    return DARK
                return GOLD2 if y in (5, 7) and 4 <= x <= 11 else GOLD
            if 11 <= y <= 14 and x in (6, 7, 8, 9):
                return DARK if x in (6, 9) else GOLD2
            return base
        if name == "star":
            u, v = x - 7.5, y - 7.5
            r = math.hypot(u, v)
            k = 4.2 + 2.6 * math.cos(5 * (math.atan2(v, u) + math.pi / 2))
            return GOLD2 if k - 1.2 < r < k else GOLD if r < k else base
        if name.startswith("under"):
            u = x + {"under_l": 0, "under": 16, "under_r": 32}[name]
            if name == "under_l" and x < 6 or name == "under_r" and x > 9:
                return sky(x, y)
            return SKY2 if y < 5 - puff(u) else sky(x, y)
        if name == "ring":
            r = math.hypot(x - 7.5, y - 7.5)
            return GOLD if 5 < r < 6.6 else GOLD2 if 6.6 <= r < 7.4 else base
        if name in ("throne_l", "throne_r"):
            xx = x if name == "throne_l" else 31 - (x + 16) + 0
            if name == "throne_r":
                xx = 15 - x
            if y > 12 or xx < 3:
                return base
            return DARK if xx == 3 or y in (0, 12) else GOLD if y < 3 or xx < 6 else C1 if y > 8 else C3
        raise KeyError(name)
    return [[f(x, y) for x in range(16)] for y in range(16)]


def behaviours():
    text = open(os.path.join(ROOT, "include", "constants", "metatile_behaviors.h")).read()
    body = text[text.index("enum"):]
    names = re.findall(r"^\s*(MB_\w+)", body, re.M)
    return {n: i for i, n in enumerate(names)}


def main():
    os.makedirs(os.path.join(DIR, "palettes"), exist_ok=True)
    mb = behaviours()
    tiles, seen, metas, attrs = [bytes(64)], {bytes(64): (0, 0)}, [], []

    def tile(t):
        for hf in (0, 1):
            for vf in (0, 1):
                u = bytes(t[(7 - y if vf else y) * 8 + (7 - x if hf else x)] for y in range(8) for x in range(8))
                if u in seen:
                    return seen[u][0], hf | vf << 1
        seen[bytes(t)] = (len(tiles), 0)
        tiles.append(bytes(t))
        return len(tiles) - 1, 0
    for n in NAMES:
        g = draw(n)
        ent = []
        for ty in (0, 1):
            for tx in (0, 1):
                i, fl = tile([g[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)])
                ent.append((512 + i) | fl << 10 | SLOT << 12)
        metas.append(ent + [0] * 4)
        attrs.append(0x1000 | (mb["MB_INDOOR_ENCOUNTER" if n == "tuft" else "MB_AQUA_HIDEOUT_WARP" if n == "whirl" else "MB_NORMAL"]))
    rows = (len(tiles) + 15) // 16
    im = Image.new("P", (128, rows * 8), 0)
    flat = [v for c in COLOURS for v in c]
    im.putpalette(flat + [0] * (768 - len(flat)))
    px = im.load()
    for i, t in enumerate(tiles):
        for k, v in enumerate(t):
            px[(i % 16) * 8 + k % 8, i // 16 * 8 + k // 8] = v
    im.save(os.path.join(DIR, "tiles.png"), bits=4)
    for k in range(16):
        cols = COLOURS if k == SLOT else [(0, 0, 0)] * 16
        with open(os.path.join(DIR, "palettes", f"{k:02d}.pal"), "w", newline="\r\n") as f:
            f.write("JASC-PAL\n0100\n16\n" + "".join("%d %d %d\n" % c for c in cols))
    with open(os.path.join(DIR, "metatiles.bin"), "wb") as f:
        f.write(b"".join(struct.pack("<8H", *m) for m in metas))
    with open(os.path.join(DIR, "metatile_attributes.bin"), "wb") as f:
        f.write(struct.pack(f"<{len(attrs)}H", *attrs))
    print("sky tileset:", len(tiles), "tiles,", len(metas), "metatiles")


if __name__ == "__main__":
    main()
