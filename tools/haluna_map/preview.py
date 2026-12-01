#!/usr/bin/env python3
"""
Render a map layout to a PNG, the way it looks in the game (without people).

Usage (from the repository root):
  python3 tools/haluna_map/preview.py HalunaRoute4 out.png [--scale 2]

The layout's primary and secondary tileset are read from data/layouts/layouts.json.
"""
import json
import os
import struct
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _pal(path):
    lines = open(path).read().split("\n")[3:19]
    return [tuple(int(v) for v in l.split()[:3]) for l in lines if l.strip()]


def _tileset_dir(symbol):
    """gTileset_General -> data/tilesets/primary/general (secondary for the rest)."""
    name = symbol[len("gTileset_"):]
    snake = "".join(("_" + ch.lower()) if ch.isupper() else ch for ch in name).lstrip("_")
    for kind in ("primary", "secondary"):
        d = os.path.join(ROOT, "data", "tilesets", kind, snake)
        if os.path.isdir(d):
            return d
    raise SystemExit(f"tileset folder for {symbol} not found")


def _load(d):
    im = Image.open(os.path.join(d, "tiles.png"))
    px = im.load()
    w, h = im.size
    tiles = [[[px[tx * 8 + x, ty * 8 + y] % 16 for x in range(8)] for y in range(8)]
             for ty in range(h // 8) for tx in range(w // 8)]
    pals = [_pal(os.path.join(d, "palettes", f"{i:02d}.pal")) for i in range(16)]
    mt = open(os.path.join(d, "metatiles.bin"), "rb").read()
    metas = [struct.unpack_from("<8H", mt, i * 16) for i in range(len(mt) // 16)]
    return tiles, pals, metas


class Tilesets:
    def __init__(self, primary, secondary):
        self.pt, self.pp, self.pm = _load(_tileset_dir(primary))
        self.st, self.sp, self.sm = _load(_tileset_dir(secondary))
        self.cache = {}

    def metatile(self, mid):
        if mid in self.cache:
            return self.cache[mid]
        im = Image.new("RGB", (16, 16))
        P = im.load()
        m = self.pm[mid] if mid < 512 else (self.sm[mid - 512] if mid - 512 < len(self.sm) else None)
        if m:
            for layer in range(2):
                for q in range(4):
                    e = m[layer * 4 + q]
                    tid, fx, fy, pi = e & 0x3FF, (e >> 10) & 1, (e >> 11) & 1, (e >> 12) & 15
                    t = self.pt[tid] if tid < 512 else (self.st[tid - 512] if tid - 512 < len(self.st) else None)
                    if t is None:
                        continue
                    pal = self.pp[pi] if pi < 6 else self.sp[pi]
                    for y in range(8):
                        for x in range(8):
                            c = t[7 - y if fy else y][7 - x if fx else x]
                            if layer == 1 and c == 0:
                                continue
                            P[(q % 2) * 8 + x, (q // 2) * 8 + y] = pal[c]
        self.cache[mid] = im
        return im


def render(layout_name, out, scale=2):
    with open(os.path.join(ROOT, "data", "layouts", "layouts.json"), encoding="utf-8") as f:
        layouts = json.load(f)["layouts"]
    l = next(x for x in layouts if x.get("name") in (layout_name, layout_name + "_Layout"))
    ts = Tilesets(l["primary_tileset"], l["secondary_tileset"])
    w, h = l["width"], l["height"]
    b = open(os.path.join(ROOT, l["blockdata_filepath"]), "rb").read()
    im = Image.new("RGB", (w * 16, h * 16))
    for y in range(h):
        for x in range(w):
            v = struct.unpack_from("<H", b, (y * w + x) * 2)[0]
            im.paste(ts.metatile(v & 0x3FF), (x * 16, y * 16))
    im.resize((w * 16 * scale, h * 16 * scale), Image.NEAREST).save(out)


if __name__ == "__main__":
    scale = int(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 2
    render(sys.argv[1], sys.argv[2], scale)
