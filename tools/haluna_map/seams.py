"""
Map seams between outdoor maps with different secondary tilesets.

VRAM only ever holds the secondary tileset of the map the player stands on. The strip of a
connected map that is visible across the edge is drawn with the *current* map's metatile
table, so every secondary metatile (>= 0x200) of the neighbour shows up as garbage (wrong
tiles, black palettes 6/7/12). Vanilla Hoenn avoids that by using only primary metatiles near
connections; this pass does the same automatically: within the visible strip, each secondary
metatile is replaced by the primary (gTileset_General) metatile with the same behavior that
looks most like it. Collision and elevation of the block are kept.

(src/field_camera.c redraws the whole view after the edge is crossed, so only the strip that is
visible *before* crossing matters.)
"""
import json
import os
import struct

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
VIS_ROWS, VIS_COLS = 6, 8      # how far the screen reaches into a map above/below, left/right


def _p(*a):
    return os.path.join(ROOT, *a)


def _read_pal(path):
    lines = open(path).read().split("\n")[3:19]
    return [tuple(map(int, l.split())) for l in lines if l.strip()]


class _Tileset:
    def __init__(self, kind, folder):
        d = _p("data", "tilesets", kind, folder)
        self.img = Image.open(os.path.join(d, "tiles.png"))
        self.px = self.img.load()
        self.tw = self.img.width // 8
        self.meta = open(os.path.join(d, "metatiles.bin"), "rb").read()
        self.attr = open(os.path.join(d, "metatile_attributes.bin"), "rb").read()
        self.pals = [_read_pal(os.path.join(d, "palettes", f"{i:02d}.pal")) for i in range(16)]

    def tile(self, t, x, y):
        if (t // self.tw) * 8 >= self.img.height:
            return 0
        return self.px[(t % self.tw) * 8 + x, (t // self.tw) * 8 + y]

    def behavior(self, local):
        return struct.unpack_from("<H", self.attr, local * 2)[0] & 0xFF


_PRIMARY = None
_SECONDARY = {}
_RENDER = {}


def _folder(secondary_symbol):
    """gTileset_EverGrande -> ever_grande"""
    name = secondary_symbol[len("gTileset_"):]
    out = ""
    for i, ch in enumerate(name):
        if ch.isupper() and i:
            out += "_"
        out += ch.lower()
    return out


def _sets(secondary_symbol):
    global _PRIMARY
    if _PRIMARY is None:
        _PRIMARY = _Tileset("primary", "general")
    if secondary_symbol not in _SECONDARY:
        _SECONDARY[secondary_symbol] = _Tileset("secondary", _folder(secondary_symbol))
    return _PRIMARY, _SECONDARY[secondary_symbol]


def _render(secondary_symbol, mt):
    """16x16 RGB pixels (list of 256 tuples) of metatile mt as the given tileset pair shows it."""
    key = (secondary_symbol, mt)
    if key in _RENDER:
        return _RENDER[key]
    prim, sec = _sets(secondary_symbol)
    src, local = (prim, mt) if mt < 0x200 else (sec, mt - 0x200)
    ent = struct.unpack_from("<8H", src.meta, local * 16)
    out = [(0, 0, 0)] * 256
    for layer in range(2):
        for q in range(4):
            e = ent[layer * 4 + q]
            t, hf, vf, pn = e & 0x3FF, e & 0x400, e & 0x800, e >> 12
            ts = prim if t < 512 else sec
            pal = (prim if pn < 6 else sec).pals[pn]
            for y in range(8):
                for x in range(8):
                    c = ts.tile(t if t < 512 else t - 512, 7 - x if hf else x, 7 - y if vf else y)
                    if c == 0 and layer == 1:
                        continue
                    out[((q // 2) * 8 + y) * 16 + (q % 2) * 8 + x] = pal[c] if c < len(pal) else (0, 0, 0)
    _RENDER[key] = out
    return out


def _behavior(secondary_symbol, mt):
    prim, sec = _sets(secondary_symbol)
    return prim.behavior(mt) if mt < 0x200 else sec.behavior(mt - 0x200)


_BEST = {}


def _best_primary(secondary_symbol, mt, usable, solid):
    """usable: {primary metatile: its typical collision in vanilla maps}"""
    key = (secondary_symbol, mt, solid)
    if key not in _BEST:
        want = _render(secondary_symbol, mt)
        beh = _behavior(secondary_symbol, mt)
        best, best_d = None, None
        for cand, cand_solid in usable.items():
            if _behavior(secondary_symbol, cand) != beh or cand_solid != solid:
                continue
            got = _render(secondary_symbol, cand)
            d = 0
            for a, b in zip(want, got):
                d += (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2
                if best_d is not None and d >= best_d:
                    break
            if best_d is None or d < best_d:
                best, best_d = cand, d
        _BEST[key] = best
    return _BEST[key]


def fix_seams(maps, usable_primary):
    """maps: the build_maps dicts of the outdoor maps (id, canvas, secondary, connections).
    usable_primary: {metatile: most common block value in vanilla layouts} (build_maps.TYPICAL);
    only primary metatiles seen there are placed, and only where their usual collision fits."""
    by_id = {m["id"]: m for m in maps if m.get("canvas") is not None}
    usable = {mt: bool((v >> 10) & 3) for mt, v in usable_primary.items() if mt < 0x200}
    report = []
    for m in by_id.values():
        for c in m.get("connections") or []:
            o = by_id.get(c["map"])
            if o is None or o["secondary"] == m["secondary"]:
                continue
            a, b = m["canvas"], o["canvas"]
            d, off = c["direction"], c["offset"]
            # the strip of the neighbour b that is on screen while standing in a
            if d == "up":
                cells = [(x, y) for y in range(b.h - VIS_ROWS, b.h) for x in range(b.w)
                         if -VIS_COLS <= x + off < a.w + VIS_COLS]
            elif d == "down":
                cells = [(x, y) for y in range(VIS_ROWS) for x in range(b.w)
                         if -VIS_COLS <= x + off < a.w + VIS_COLS]
            elif d == "left":
                cells = [(x, y) for x in range(b.w - VIS_COLS, b.w) for y in range(b.h)
                         if -VIS_ROWS <= y + off < a.h + VIS_ROWS]
            else:
                cells = [(x, y) for x in range(VIS_COLS) for y in range(b.h)
                         if -VIS_ROWS <= y + off < a.h + VIS_ROWS]
            fixed = kept = 0
            for x, y in cells:
                if not (0 <= x < b.w and 0 <= y < b.h):
                    continue
                v = b.g[y][x]
                mt = v & 0x3FF
                if mt < 0x200:
                    continue
                rep = _best_primary(o["secondary"], mt, usable, bool((v >> 10) & 3))
                if rep is None:
                    kept += 1
                    continue
                b.g[y][x] = (v & ~0x3FF) | rep
                fixed += 1
            if fixed or kept:
                report.append(f"  seam {m['id'][9:]} -> {o['id'][9:]} ({d}): {fixed} blocks made primary"
                              + (f", {kept} without a match" if kept else ""))
    return report
