#!/usr/bin/env python3
"""
Pictures for the ritual sites of the island trials (tools/haluna_map/ritual_sites.py).

Draws a carved stone plaza with a mosaic, tiki torches (cold / burning), tiki statues, a great
tiki totem pole, a wooden gate, standing stones and stepping stones, and adds them to the free
tiles and to a free palette of the outdoor tilesets. The tilesets keep all their old metatiles, so
every other map on them looks the same; the new ones are appended after them. Running it again
replaces the appended ones (data/tilesets/secondary/<set>/ritual.json remembers where they start).

Run from the repository root:  python3 tools/haluna_map/ritual_art.py
"""
import json
import os
import struct
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "haluna_ui"))
from island_huts import Pic, tile_of, flips, write_jasc                      # noqa: E402
from island_arenas import (THEMES, DECOR, motif_rows, MOTIF_KEYS, draw_motif, tiki_statue, tiki_torch,  # noqa: E402
                           gba, O_, WD, WM, WL, A1, A2, A3, M1, M2, M3, WH, C1, C2, C3, GD)

SEC = os.path.join(ROOT, "data", "tilesets", "secondary")
GENERAL = os.path.join(ROOT, "data", "tilesets", "primary", "general")

# the stone of the plaza in every theme (dark, mid, light)
STONE = {
    "water":  [(112, 128, 128), (164, 176, 164), (212, 216, 196)],
    "ash":    [(60, 52, 58), (92, 82, 86), (132, 120, 118)],
    "lava":   [(64, 40, 46), (100, 64, 64), (144, 98, 86)],
    "sky":    [(144, 160, 188), (192, 204, 222), (232, 240, 248)],
    "jungle": [(80, 96, 68), (122, 138, 92), (168, 180, 124)],
    "rock":   [(152, 98, 58), (200, 146, 90), (236, 194, 136)],
    "stars":  [(52, 56, 108), (80, 86, 150), (124, 132, 196)],
    "pearl":  [(168, 130, 160), (208, 178, 200), (242, 222, 234)],
}

# tileset -> the sets it carries: (theme, palette slot, "full" / "statue", ground metatile under the art)
INSTALL = {
    "dewford":    [("water", 6, "full", 0x124), ("water", 6, "statue", 0x001)],
    "fallarbor":  [("ash", 12, "full", 0x279)],
    "lavaridge":  [("lava", 12, "full", 0x308)],
    "ever_grande": [("sky", 6, "full", 0x001), ("rock", 7, "full", 0x124)],
    "fortree":    [("jungle", 12, "full", 0x001), ("sky", 6, "statue", 0x001)],
    "mauville":   [("rock", 12, "statue", 0x251)],
    "mossdeep":   [("stars", 6, "full", 0x001)],
    "slateport":  [("stars", 12, "statue", 0x001)],
    "cave":       [("pearl", 12, "full", 0x201)],
}


def palette(theme):
    t = THEMES[theme]
    cols = [(115, 197, 164), (40, 30, 36), (96, 58, 34), (150, 96, 52), (204, 150, 92)]
    cols += t["accent"][:2] + [t["accent"][3]] + DECOR[theme][1] + [(248, 248, 240)] + STONE[theme] + [(240, 196, 64)]
    return [gba(c) for c in cols]


# ------------------------------------------------------------------- pictures ----
def big_motif(p, kind, x0, y0, z):
    for y, row in enumerate(motif_rows(kind)):
        for x, ch in enumerate(row):
            if ch != ".":
                p.rect(x0 + x * z, y0 + y * z, x0 + x * z + z - 1, y0 + y * z + z - 1, MOTIF_KEYS.get(ch, O_))


def plaza():
    """48x48: corners, edges and middle of the paved plaza; a coloured inlay runs along the edge"""
    p = Pic(48, 48)
    for y in range(48):
        for x in range(48):
            e = min(x, y, 47 - x, 47 - y)
            if min(x, 47 - x) + min(y, 47 - y) < 4:
                continue                                        # rounded corners
            gx, gy = x % 16, y % 16
            c = C2
            if gx == 15 or gy == 15:
                c = C1
            elif gx == 0 or gy == 0:
                c = C3
            elif (x * 7 + y * 13) % 41 == 0:
                c = C1
            elif (x * 11 + y * 5) % 37 == 0:
                c = C3
            if e == 0 or min(x, 47 - x) + min(y, 47 - y) < 6:
                c = O_
            elif e in (1, 2):
                c = C3 if e == 1 and y < 24 else C1 if e == 1 else C2
            elif e in (4, 5):
                c = A1 if (x + y) % 4 < 2 else A2
            p.set(x, y, c)
    return p


def mosaic(kind):
    """48x48: the great round mosaic where the totem Pokemon appears"""
    p = Pic(48, 48)
    for y in range(48):
        for x in range(48):
            d = ((x - 23.5) ** 2 + (y - 23.5) ** 2) ** 0.5
            gx, gy = x % 16, y % 16
            c = C1 if gx == 15 or gy == 15 else C3 if gx == 0 or gy == 0 else C2
            if d <= 23:
                c = O_ if d > 22 else GD if d > 20 else O_ if d > 19 else C3
                if d <= 19:
                    ax, ay = abs(x - 23.5), abs(y - 23.5)
                    ray = min(ax, ay) < 2.5 or abs(ax - ay) < 2.5
                    c = A2 if ray else (A3 if d < 17 else A1)
            p.set(x, y, c)
    big_motif(p, kind, 12, 12, 3)
    return p


def stepping_stone():
    p = Pic(16, 16)
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 6.4) ** 2 + ((y - 7.5) / 5.4) ** 2
            if d <= 1:
                p.set(x, y, C3 if y < 6 and d > 0.35 else C1 if y > 10 else C2)
    p.outline(O_)
    return p


def standing_stone(kind):
    """16x32: a rough stone slab with the island's sign"""
    p = Pic(16, 32)
    for y in range(3, 31):
        half = 4 + min(2, (y - 3) // 3)
        for x in range(8 - half, 8 + half):
            c = C3 if x < 8 - half + 2 else C1 if x > 8 + half - 4 else C2
            if (x * 5 + y * 3) % 17 == 0:
                c = C1
            p.set(x, y, c)
    draw_motif(p, kind, 4, 9)
    p.rect(3, 29, 12, 30, C1)
    p.outline(O_)
    return p


def totem_pole(kind):
    """48x48: the great carved tiki behind the altar (symmetric, so it needs few tiles)"""
    p = Pic(48, 48)

    def m(x0, y0, x1, y1, c):                 # both halves at once
        p.rect(x0, y0, x1, y1, c)
        p.rect(47 - x1, y0, 47 - x0, y1, c)

    # headdress: a fan of feathers
    for x in range(2, 24):
        h = 2 + (23 - x) * 10 // 23
        p_c = (A1, A2, GD)[(x // 3) % 3]
        m(x, h, x, 17, p_c)
        if x % 3 == 2:
            m(x, h + 1, x, 17, O_)
    # head
    m(8, 15, 23, 41, WM)
    m(8, 15, 9, 41, WD)
    m(8, 15, 23, 17, A1)                      # head band
    m(10, 16, 23, 16, GD)
    m(11, 20, 18, 21, WD)                     # brows
    m(12, 22, 18, 27, O_)                     # eyes
    m(13, 23, 17, 26, WH)
    m(15, 24, 16, 26, A1)
    m(22, 20, 23, 29, WL)                     # nose
    m(20, 27, 23, 30, WL)
    m(20, 30, 23, 30, WD)
    m(11, 32, 23, 38, O_)                     # mouth with teeth
    m(12, 33, 23, 34, WH)
    m(13, 36, 23, 37, WH)
    for x in (15, 19, 23):
        m(x, 33, x, 37, O_)
    m(11, 28, 13, 30, A2)                     # war paint
    m(5, 22, 7, 29, WL)                       # ears with gold rings
    m(5, 30, 7, 32, GD)
    # stone base
    m(5, 41, 23, 46, C2)
    m(5, 41, 23, 41, C3)
    m(5, 45, 23, 46, C1)
    p.outline(O_)
    draw_motif(p, kind, 20, 5)                # sign of the island in the headdress
    return p


def gate(kind):
    """80x48: wooden gate, the middle three columns can be walked through"""
    p = Pic(80, 48)

    def m(x0, y0, x1, y1, c):
        p.rect(x0, y0, x1, y1, c)
        p.rect(79 - x1, y0, 79 - x0, y1, c)

    m(5, 8, 11, 46, WM)                       # posts
    m(5, 8, 6, 46, WL)
    m(10, 8, 11, 46, WD)
    for y in (22, 34):
        m(4, y, 12, y + 2, A1)
        m(4, y + 1, 12, y + 1, GD)
    m(4, 43, 12, 46, C2)
    m(4, 46, 12, 46, C1)
    m(1, 4, 39, 10, WM)                       # upper beam with raised ends
    m(1, 4, 39, 5, WL)
    m(1, 10, 39, 10, WD)
    m(0, 2, 3, 8, WM)
    m(0, 2, 3, 3, WL)
    m(8, 15, 39, 18, WM)                      # lower beam
    m(8, 18, 39, 18, WD)
    for i in range(12, 40):                   # flower garland hanging from the lower beam
        dip = 19 + (3 - abs((i - 12) % 10 - 5) // 2)
        m(i, dip, i, dip + 1, (M2, M3, A1, M3)[i // 2 % 4])
    p.outline(O_)
    for cx in (31,):                          # shield with the sign
        p.rect(cx, 1, cx + 17, 20, O_)
        p.rect(cx + 1, 2, cx + 16, 19, C3)
        p.rect(cx + 2, 3, cx + 15, 18, A3)
        draw_motif(p, kind, cx + 5, 7)
    return p


def star(lit):
    """16x16: a star lying in the grass"""
    p = Pic(16, 16)
    rows = ["...............", ".......#.......", ".......#.......", "......###......", "......###......", ".#############.",
            "..###########..", "...#########...", "....#######....", "....#######....", "...#########...", "...####.####...",
            "..###.....###..", "..#.........#.."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                d = abs(x - 7) + abs(y - 7)
                p.set(x, y + 1, (WH if d < 3 else GD) if lit else (C2 if d < 3 else C1))
    p.outline(O_)
    return p


def stone_plate(kind):
    """16x16: a square plate with the island's sign, a boulder belongs on it"""
    p = Pic(16, 16)
    p.rect(1, 1, 14, 14, O_)
    p.rect(2, 2, 13, 13, A1)
    p.rect(3, 3, 12, 12, C3)
    draw_motif(p, kind, 4, 4)
    return p


# -------------------------------------------------------------------- tileset ----
def _metas(d):
    mt = open(os.path.join(d, "metatiles.bin"), "rb").read()
    at = open(os.path.join(d, "metatile_attributes.bin"), "rb").read()
    return ([list(struct.unpack_from("<8H", mt, i * 16)) for i in range(len(mt) // 16)],
            list(struct.unpack(f"<{len(at) // 2}H", at)))


# tiles that the engine animates (src/tileset_anims.c): never put art there
ANIMATED = {"dewford": range(170, 176), "slateport": range(224, 228), "lavaridge": list(range(288, 296)) + list(range(160, 164)),
            "cave": range(416, 420), "ever_grande": range(224, 256), "mauville": range(96, 160)}


class Set:
    """one tileset that gets art appended"""

    def __init__(self, key):
        self.key, self.dir = key, os.path.join(SEC, key)
        self.metas, self.attrs = _metas(self.dir)
        state = os.path.join(self.dir, "ritual.json")
        self.first = json.load(open(state))["first"] if os.path.exists(state) else len(self.metas)
        self.metas, self.attrs = self.metas[:self.first], self.attrs[:self.first]
        self.primary = _metas(GENERAL)[0]
        old = Image.open(os.path.join(self.dir, "tiles.png"))
        self.im = Image.new("P", (128, 256), 0)
        self.im.putpalette(old.getpalette())
        self.im.paste(old, (0, 0))
        used = {0} | set(ANIMATED.get(key, ()))
        for m in self.metas:
            used |= {(e & 0x3FF) - 512 for e in m if (e & 0x3FF) >= 512}
        self.free = [i for i in range(512) if i not in used]
        self.start_free = len(self.free)
        self.lookup = {}
        self.ids = {}

    def tile(self, t, slot):
        if not any(t):
            return 0
        if t not in self.lookup:
            if not self.free:
                raise SystemExit(f"ritual_art: {self.key} is out of tiles")
            i = self.free.pop(0)
            px = self.im.load()
            for y in range(8):
                for x in range(8):
                    px[(i % 16) * 8 + x, (i // 16) * 8 + y] = t[y * 8 + x]
            for ft, f in flips(t):
                self.lookup.setdefault(ft, (i, f))
        i, f = self.lookup[t]
        return (512 + i) | (f << 10) | (slot << 12)

    def ground(self, mt):
        """the four tiles that show the plain ground"""
        m = self.primary[mt] if mt < 512 else self.metas[mt - 512]
        return list(m[:4]) if any(m[:4]) and not any(m[4:]) else list(m[4:]) if not any(m[:4]) else list(m[:4])

    def meta(self, pic, mx, my, bottom, slot, layer):
        top = [self.tile(tile_of(pic, mx * 2 + dx, my * 2 + dy), slot) for dy in (0, 1) for dx in (0, 1)]
        self.metas.append(list(bottom) + top)
        self.attrs.append(layer << 12)
        n = 512 + len(self.metas) - 1
        assert n < 1024, f"{self.key}: too many metatiles"
        return n

    def add(self, theme, slot, what, ground):
        kind, g = DECOR[theme][0], self.ground(ground)
        ids = self.ids.setdefault(theme, {})
        st = tiki_statue(kind)
        ids["statue"] = [self.meta(st, 0, r, g, slot, 1) for r in (0, 1)]
        if what == "statue":
            return
        pl = plaza()
        ids["plaza"] = [[self.meta(pl, c, r, g, slot, 1) for c in range(3)] for r in range(3)]
        slab = self.metas[ids["plaza"][1][1] - 512][4:]          # the paved middle as a bottom layer
        mo = mosaic(kind)
        ids["mosaic"] = [[self.meta(mo, c, r, slab, slot, 1) for c in range(3)] for r in range(3)]
        ids["statue_plaza"] = [self.meta(st, 0, r, slab, slot, 1) for r in (0, 1)]
        for lit in (False, True):
            t = tiki_torch(kind, lit)
            ids["torch_lit" if lit else "torch_cold"] = [self.meta(t, 0, r, slab, slot, 1) for r in (0, 1)]
        pole = totem_pole(kind)
        edge = [self.metas[ids["plaza"][0][1] - 512][4:]] + [slab, slab]
        ids["pole"] = [[self.meta(pole, c, r, edge[r], slot, 1) for c in range(3)] for r in range(3)]
        ids["step"] = self.meta(stepping_stone(), 0, 0, g, slot, 1)
        stone = standing_stone(kind)
        ids["stone"] = [self.meta(stone, 0, r, g, slot, 1) for r in (0, 1)]
        gt = gate(kind)
        # rows 0 and 1 of the passage hang above the player (normal layer), the posts are solid
        ids["gate"] = [[self.meta(gt, c, r, g, slot, 0 if r < 2 else 1) if (r < 2 or c in (0, 4)) else ground
                        for c in range(5)] for r in range(3)]

    def extras(self, theme, slot, ground):
        """what the tasks of the trials need (rites.py); appended last, so all other ids stay"""
        kind, g, ids = DECOR[theme][0], self.ground(ground), self.ids[theme]
        if theme == "ash":
            for lit in (False, True):
                t = tiki_torch(kind, lit)
                ids["torch_ground_lit" if lit else "torch_ground_cold"] = [self.meta(t, 0, r, g, slot, 1) for r in (0, 1)]
        if theme in ("lava", "sky"):     # torches on the rim of the plaza: its inlay shows behind them
            top, slab, low = (self.metas[ids["plaza"][r][1] - 512][4:] for r in range(3))
            for what, ground2, rows in (("torch_low", low, (1,)), ("torch_top", top, (0,))):
                if what == "torch_top" and theme == "lava":
                    continue
                for lit in (False, True):
                    t = tiki_torch(kind, lit)
                    ids[what + ("_lit" if lit else "_cold")] = [
                        self.meta(t, 0, r, ground2, slot, 1) if r in rows else ids["torch_lit" if lit else "torch_cold"][r] for r in (0, 1)]
        if theme == "stars":
            ids["star"] = [self.meta(star(lit), 0, 0, g, slot, 1) for lit in (False, True)] + [ground]
        if theme == "rock":
            ids["plate"] = self.meta(stone_plate(kind), 0, 0, g, slot, 1)

    def save(self, slots):
        self.im.save(os.path.join(self.dir, "tiles.png"))
        with open(os.path.join(self.dir, "metatiles.bin"), "wb") as f:
            f.write(b"".join(struct.pack("<8H", *m) for m in self.metas))
        with open(os.path.join(self.dir, "metatile_attributes.bin"), "wb") as f:
            f.write(struct.pack(f"<{len(self.attrs)}H", *self.attrs))
        for slot, theme in slots.items():
            write_jasc(os.path.join(self.dir, "palettes", f"{slot:02d}.pal"), palette(theme))
        with open(os.path.join(self.dir, "ritual.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"first": self.first, "ids": self.ids}, f, indent=1)
            f.write("\n")


def load(key):
    """{theme: {piece: metatile ids}} of a tileset"""
    return json.load(open(os.path.join(SEC, key, "ritual.json"), encoding="utf-8"))["ids"]


def main():
    for key, sets in INSTALL.items():
        s = Set(key)
        for theme, slot, what, ground in sets:
            ids = dict(s.ids.get(theme, {}))
            s.add(theme, slot, what, ground)
            if what == "statue" and "plaza" in ids:              # the same statue on a second ground
                second = s.ids[theme]["statue"]
                s.ids[theme]["statue"] = ids["statue"]
                s.ids[theme]["statue_grass"] = second
        for theme, slot, what, ground in sets:
            if what == "full":
                s.extras(theme, slot, ground)
        s.save({slot: theme for theme, slot, _, _ in sets})
        print(f"ritual_art: {key}: metatiles {s.first}-{len(s.metas) - 1}, {s.start_free - len(s.free)} tiles, "
              f"{len(s.free)} free")


if __name__ == "__main__":
    main()
