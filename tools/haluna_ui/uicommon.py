"""Shared helpers for the Haluna UI retheme: palettes, tilemaps and previews."""
import colorsys
import os
import struct

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def p(*a):
    return os.path.join(ROOT, *a)


def read_pal(path):
    if path.endswith(".png"):
        im = Image.open(path)
        raw = im.getpalette()[:256 * 3]
        return [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]
    lines = open(path).read().split("\n")
    n = int(lines[2])
    return [tuple(int(v) for v in l.split()[:3]) for l in lines[3:3 + n]]


def write_pal(path, colors):
    if path.endswith(".png"):
        im = Image.open(path)
        raw = im.getpalette()
        for i, c in enumerate(colors):
            raw[i * 3:i * 3 + 3] = list(c)
        im.putpalette(raw)
        im.save(path)
        return
    with open(path, "w", newline="\r\n" if b"\r\n" in open(path, "rb").read() else "\n") as f:
        f.write("JASC-PAL\n0100\n%d\n" % len(colors))
        for c in colors:
            f.write("%d %d %d\n" % c)


def gba(c):
    """Snap to the GBA's 5-bit colour depth like the game will."""
    return tuple((v >> 3) << 3 for v in c)


def tiles4(path):
    im = Image.open(path)
    px = im.load()
    w, h = im.size
    return [[[px[tx * 8 + x, ty * 8 + y] % 16 for x in range(8)] for y in range(8)]
            for ty in range(h // 8) for tx in range(w // 8)]


def render_screen(tiles, tilemap_path, pal, w=30, h=20, map_w=32, pal_base=None):
    b = open(tilemap_path, "rb").read()
    n = len(b) // 2
    entries = [struct.unpack_from("<H", b, i * 2)[0] for i in range(n)]
    if pal_base is None:
        pal_base = min(e >> 12 for e in entries)
    im = Image.new("RGB", (w * 8, h * 8))
    P = im.load()
    for ty in range(h):
        for tx in range(w):
            i = ty * map_w + tx
            if i >= n:
                continue
            e = entries[i]
            t = e & 0x3FF
            if t >= len(tiles):
                continue
            fx, fy, pi = (e >> 10) & 1, (e >> 11) & 1, (e >> 12) - pal_base
            row = pal[pi * 16:(pi + 1) * 16] if 0 <= pi * 16 < len(pal) else pal[:16]
            for y in range(8):
                for x in range(8):
                    c = tiles[t][7 - y if fy else y][7 - x if fx else x]
                    if c < len(row):
                        P[tx * 8 + x, ty * 8 + y] = row[c]
    return im


def dominant_hue(colors):
    buckets = [0] * 36
    for c in colors:
        h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
        if s > 0.25 and v > 0.2:
            buckets[int(h * 36) % 36] += 1
    return max(range(36), key=lambda i: buckets[i]) * 10
