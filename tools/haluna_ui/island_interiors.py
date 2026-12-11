#!/usr/bin/env python3
"""
Pokemon Legenden Haluna - island-style Pokemon Center and Mart interiors.

Builds two own secondary tilesets from the (Haluna-recoloured) Emerald ones and two own layouts:

  gTileset_HalunaCenter  (data/tilesets/secondary/haluna_center, from pokemon_center)
  gTileset_HalunaMart    (data/tilesets/secondary/haluna_mart,   from shop)
  LAYOUT_HALUNA_POKEMON_CENTER  14x9: nurse counter as before, island cafe with a bar and a drinks
                                shelf where the escalator was, woven rug instead of the Poke Ball
                                floor, tiki mask + surfboard instead of the Hoenn map, palm, hibiscus
  LAYOUT_HALUNA_MART            11x8: clerk counter as before, island stall for local specialities,
                                fruit crates and Poke Ball baskets instead of the shelves

Tiles that none of the kept metatiles use are cleared and refilled with the new art (palette 10,
free in both tilesets). The Emerald tilesets themselves stay untouched.
tools/haluna_map/build_maps.py puts the Haluna Pokemon Centers and Marts on these layouts.

Run from the repository root:  python3 tools/haluna_ui/island_interiors.py
"""
import json
import os
import shutil
import struct
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from island_huts import Pic, tile_of, flips, write_jasc, hibiscus  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SEC = os.path.join(ROOT, "data", "tilesets", "secondary")
LAYOUTS = os.path.join(ROOT, "data", "layouts")
NUM_TILES_IN_PRIMARY = 512
ART_PAL = 10

BED_X, BED_Y = 12, 4                 # the bed in the Pokemon Center (two metatiles high)

MB_NORMAL, MB_COUNTER = 0x00, 0x80
LAYER_NORMAL, LAYER_COVERED = 0, 1

PAL = [
    (115, 197, 164),   # 0 transparent
    (56, 36, 28),      # 1 outline
    (110, 66, 34),     # 2 wood dark
    (160, 104, 56),    # 3 wood
    (208, 160, 88),    # 4 bamboo
    (240, 216, 140),   # 5 straw
    (224, 88, 64),     # 6 coral
    (248, 156, 120),   # 7 coral light
    (240, 80, 144),    # 8 hibiscus
    (255, 214, 72),    # 9 yellow
    (34, 110, 60),     # 10 leaf dark
    (82, 170, 72),     # 11 leaf
    (156, 214, 98),    # 12 leaf light
    (36, 158, 168),    # 13 turquoise
    (140, 224, 216),   # 14 turquoise light
    (248, 248, 236),   # 15 white
]
O, WD, W, BB, ST, CO, CL, HI, YE, LD, LF, LL, TQ, TL, WH = range(1, 16)


# ---------------------------------------------------------------- art ----
def rug():
    p = Pic(64, 48)
    for y in range(1, 47):
        for x in range(1, 63):
            if (x in (1, 62)) and (y in (1, 46)):
                continue
            edge = min(x - 1, 62 - x, y - 1, 46 - y)
            if edge < 1:
                c = O
            elif edge < 3:
                c = CO
            elif edge < 4:
                c = YE
            elif edge < 5:
                c = CO
            else:
                c = ST if ((x // 2 + y // 2) % 2) else BB
                if (x + y) % 8 == 0:
                    c = W
            p.set(x, y, c)
    # turquoise wave band through the middle with white crests
    for x in range(6, 58):
        w = [0, 1, 2, 2, 1, 0, -1, -1][x % 8]
        for y in range(21 + w, 27 + w):
            p.set(x, y, TQ if y > 22 + w else TL)
        p.set(x, 21 + w, WH)
    # small hibiscus in the four inner corners
    for cx, cy in ((10, 9), (53, 9), (10, 38), (53, 38)):
        hibiscus_c(p, cx, cy)
    return p


def hibiscus_c(p, cx, cy, c=HI):
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1), (-1, -1), (1, 1), (1, -1), (-1, 1)):
        p.set(cx + dx, cy + dy, c)
    p.set(cx, cy - 2, c)
    p.set(cx - 2, cy, c)
    p.set(cx + 2, cy, c)
    p.set(cx, cy + 2, c)
    p.set(cx, cy, YE)


def frond(p, x0, y0, dx, dy, n):
    x, y = float(x0), float(y0)
    for i in range(n):
        x += dx
        y += dy + i * 0.09
        xi, yi = int(round(x)), int(round(y))
        p.set(xi, yi, LF)
        p.set(xi, yi - 1, LL)
        if i % 2 == 0 and i > 1:
            p.set(xi, yi + 1, LD)
            p.set(xi, yi + 2, LD)


def palm():
    p = Pic(32, 48)
    # woven basket pot
    for y in range(35, 47):
        half = 10 if y < 44 else 9
        for x in range(16 - half, 16 + half):
            p.set(x, y, W if (y + (x // 3)) % 3 else BB)
    p.rect(5, 34, 26, 35, WD)
    p.rect(6, 46, 25, 46, WD)
    # trunk
    for y in range(13, 35):
        sway = 0 if y > 26 else (1 if y > 19 else 2)
        for x in range(14 + sway, 18 + sway):
            p.set(x, y, W if (y % 4) else WD)
        p.set(14 + sway, y, WD)
    # fronds from the crown
    for dx, dy, n in ((-1.1, -0.45, 14), (1.1, -0.45, 14), (-1.2, 0.15, 13), (1.2, 0.15, 13),
                      (-0.6, -0.8, 9), (0.6, -0.8, 9), (-0.25, 0.4, 9), (0.3, 0.45, 9)):
        frond(p, 17, 12, dx, dy, n)
    p.rect(15, 10, 19, 13, LD)
    p.set(16, 13, WD)
    p.set(18, 14, WD)
    p.outline(O)
    return p


def bar_counter():
    """48x16: bamboo front, straw top with a coconut drink, pineapple and juice glasses"""
    p = Pic(48, 16)
    p.rect(0, 0, 47, 4, ST)
    p.rect(0, 5, 47, 5, WD)
    for x in range(48):
        for y in range(6, 15):
            c = BB if x % 4 else W
            if (y == 9 or y == 13) and x % 4:
                c = W
            p.set(x, y, c)
    p.rect(0, 15, 47, 15, WD)
    # coconut with straw and a flower
    p.rect(4, 0, 9, 3, WD)
    p.rect(5, 0, 8, 1, W)
    p.set(9, 0, CO)
    p.set(10, 0, CO)
    p.set(4, 0, HI)
    # pineapple
    p.rect(21, 0, 25, 3, YE)
    p.set(22, 1, W)
    p.set(24, 2, W)
    p.set(23, 0, LF)
    # two juice glasses
    for gx, c in ((36, CO), (41, YE)):
        p.rect(gx, 0, gx + 2, 3, c)
        p.set(gx, 0, WH)
    return p


def drinks_shelf():
    """48x16 back shelf with coconuts, bottles and a little flag"""
    p = Pic(48, 16)
    p.rect(0, 0, 47, 15, WD)
    p.rect(1, 1, 46, 6, W)
    p.rect(1, 8, 46, 14, W)
    p.rect(0, 7, 47, 7, ST)
    p.rect(0, 15, 47, 15, ST)
    for i, bx in enumerate(range(3, 45, 6)):
        c = (TQ, CO, YE, LF, TL, CL, HI)[i % 7]
        p.rect(bx, 2, bx + 2, 6, c)
        p.set(bx + 1, 1, c)
        p.set(bx, 3, WH)
    for bx in range(3, 45, 8):
        p.rect(bx, 10, bx + 4, 14, WD)
        p.rect(bx + 1, 10, bx + 3, 11, W)
    return p


def wall_decor():
    """32x32 on the wall: carved tiki mask (left) and a surfboard (right)"""
    p = Pic(32, 32)
    # tiki mask
    p.rect(3, 4, 12, 27, W)
    p.rect(4, 3, 11, 3, W)
    p.rect(2, 8, 2, 22, W)
    p.rect(13, 8, 13, 22, W)
    p.rect(4, 9, 6, 11, YE)
    p.rect(9, 9, 11, 11, YE)
    p.set(5, 10, O)
    p.set(10, 10, O)
    p.rect(7, 12, 8, 17, WD)
    p.rect(4, 20, 11, 23, WH)
    for x in range(4, 12, 2):
        p.set(x, 21, O)
        p.set(x + 1, 22, O)
    p.rect(3, 5, 12, 5, CO)
    p.rect(3, 26, 12, 27, WD)
    # surfboard
    for y in range(1, 31):
        half = 4 if 6 < y < 25 else (3 if 3 < y < 28 else 2)
        for x in range(23 - half, 23 + half):
            p.set(x, y, CO)
        p.set(22, y, WH)
        p.set(23, y, WH)
    for y in (12, 13, 18, 19):
        for x in range(19, 27):
            if p.get(x, y):
                p.set(x, y, TQ)
    p.outline(O)
    return p


def flower_pot():
    p = Pic(16, 16)
    p.rect(4, 10, 11, 15, CO)
    p.rect(3, 9, 12, 10, CL)
    p.rect(5, 15, 10, 15, WD)
    for x, y in ((5, 6), (10, 6), (7, 3), (3, 4), (12, 4), (8, 7)):
        p.rect(x - 1, y, x + 1, y + 2, LF)
        p.set(x, y + 1, LL)
    hibiscus_c(p, 5, 3)
    hibiscus_c(p, 11, 5, CO)
    p.outline(O)
    return p


def bed():
    """16x32 island bed seen from above: bamboo frame, white pillow, turquoise blanket with a
    hibiscus. Sleeping in it switches between day and night (data/scripts/haluna_bed.inc)."""
    p = Pic(16, 32)
    p.rect(1, 1, 14, 30, BB)                 # bamboo frame
    for y in (1, 30):
        for x in range(1, 15, 3):
            p.set(x, y, W)
    p.rect(2, 3, 13, 28, WH)                 # sheet
    p.rect(3, 4, 12, 9, WH)                  # pillow with a soft shadow line
    p.rect(3, 9, 12, 9, ST)
    p.rect(2, 12, 13, 28, TQ)                # blanket
    p.rect(2, 12, 13, 13, TL)                # folded edge
    for x in range(2, 14):
        if x % 4 == 0:
            p.set(x, 20, TL)
            p.set(x + 1, 21, TL)
    hibiscus_c(p, 8, 24)
    p.outline(O)
    return p


def market_counter():
    """48x16 wooden stall table with baskets of stones, berries and shells"""
    p = Pic(48, 16)
    p.rect(0, 5, 47, 7, W)
    p.rect(0, 8, 47, 15, WD)
    for x in range(0, 48, 6):
        p.rect(x, 8, x, 15, O)
    p.rect(0, 5, 47, 5, BB)
    for i, bx in enumerate((2, 18, 34)):
        p.rect(bx, 1, bx + 11, 6, BB)
        for x in range(bx, bx + 12, 2):
            p.set(x, 4, W)
        if i == 0:      # evolution stones
            for k, c in enumerate((TQ, CO, YE, TL)):
                p.rect(bx + 1 + k * 3, 0, bx + 2 + k * 3, 2, c)
                p.set(bx + 1 + k * 3, 0, WH)
        elif i == 1:    # berries
            for k, c in enumerate((HI, CO, LF, HI, YE)):
                p.rect(bx + 1 + k * 2, 0, bx + 2 + k * 2, 1, c)
        else:           # shells
            for k in range(3):
                p.rect(bx + 1 + k * 4, 0, bx + 3 + k * 4, 2, CL)
                p.set(bx + 2 + k * 4, 1, WH)
    p.outline(O)
    return p


def crate_stall(kind):
    """32x32 wooden crates, filled with fruit or with Poke Balls in woven baskets"""
    p = Pic(32, 32)
    for bx in (1, 16):
        p.rect(bx, 12, bx + 14, 30, W)
        for y in (17, 23, 29):
            p.rect(bx, y, bx + 14, y, WD)
        p.rect(bx, 12, bx, 30, WD)
        p.rect(bx + 14, 12, bx + 14, 30, WD)
    if kind == "fruit":
        for bx, (a, b) in ((1, (YE, LF)), (16, (CO, YE))):
            for y in range(4, 13):
                for x in range(bx + 1, bx + 14):
                    if (x - bx - 7) ** 2 / 49 + (y - 12) ** 2 / 64 <= 1:
                        p.set(x, y, a if (x + y) % 3 else b)
        # pineapple tops
        for x in (5, 10):
            p.set(x, 3, LF)
            p.set(x - 1, 2, LL)
            p.set(x + 1, 2, LD)
    else:
        for bx in (1, 16):
            p.rect(bx, 9, bx + 14, 12, BB)
            for k in range(3):
                cx = bx + 3 + k * 4
                for y in range(4, 10):
                    for x in range(cx - 2, cx + 2):
                        if (x - cx + 0.5) ** 2 + (y - 7) ** 2 <= 5:
                            p.set(x, y, CO if y < 7 else WH)
                p.set(cx, 7, O)
                p.set(cx - 1, 7, O)
    p.outline(O)
    return p


# ------------------------------------------------------------ tileset ----
class Tileset:
    def __init__(self, src, dst):
        self.dir = os.path.join(SEC, dst)
        s = os.path.join(SEC, src)
        os.makedirs(os.path.join(self.dir, "palettes"), exist_ok=True)
        for i in range(16):
            shutil.copy(os.path.join(s, "palettes", f"{i:02d}.pal"), os.path.join(self.dir, "palettes", f"{i:02d}.pal"))
        old = Image.open(os.path.join(s, "tiles.png"))
        self.im = Image.new("P", (128, 256), 0)
        self.im.putpalette(old.getpalette())
        self.im.paste(old, (0, 0))
        mt = open(os.path.join(s, "metatiles.bin"), "rb").read()
        at = open(os.path.join(s, "metatile_attributes.bin"), "rb").read()
        self.metas = [list(struct.unpack_from("<8H", mt, i * 16)) for i in range(len(mt) // 16)]
        self.attrs = [struct.unpack_from("<H", at, i * 2)[0] for i in range(len(at) // 2)]
        self.free = []
        self.lookup = {}

    def reserve(self, keep_metatiles):
        """clear every tile that none of the kept metatiles use; they become the art slots"""
        used = {0}
        for m in keep_metatiles:
            if m >= 512:
                for e in self.metas[m - 512]:
                    if (e & 0x3FF) >= NUM_TILES_IN_PRIMARY:
                        used.add((e & 0x3FF) - NUM_TILES_IN_PRIMARY)
        px = self.im.load()
        self.free = [i for i in range(512) if i not in used]
        for i in self.free:
            for y in range(8):
                for x in range(8):
                    px[(i % 16) * 8 + x, (i // 16) * 8 + y] = 0

    def tile(self, t):
        if not any(t):
            return 0
        if t not in self.lookup:
            if not self.free:
                raise SystemExit("island_interiors: out of tile slots")
            i = self.free.pop(0)
            px = self.im.load()
            for y in range(8):
                for x in range(8):
                    px[(i % 16) * 8 + x, (i // 16) * 8 + y] = t[y * 8 + x]
            for ft, f in flips(t):
                self.lookup.setdefault(ft, (i, f))
        i, f = self.lookup[t]
        return (NUM_TILES_IN_PRIMARY + i) | (f << 10) | (ART_PAL << 12)

    def add_art(self, pic, bases, behaviours, layers):
        """pic -> metatiles (row major). bases[r][c] = metatile whose bottom layer is kept."""
        ids = []
        for my in range(pic.h // 16):
            row = []
            for mx in range(pic.w // 16):
                top = [self.tile(tile_of(pic, mx * 2 + dx, my * 2 + dy)) for dy in (0, 1) for dx in (0, 1)]
                base = self.metas[bases[my][mx] - 512]
                self.metas.append(list(base[:4]) + top)
                self.attrs.append(behaviours[my][mx] | (layers[my][mx] << 12))
                row.append(512 + len(self.metas) - 1)
            ids.append(row)
        return ids

    def save(self, palettes):
        self.im.save(os.path.join(self.dir, "tiles.png"))
        with open(os.path.join(self.dir, "metatiles.bin"), "wb") as f:
            f.write(b"".join(struct.pack("<8H", *m) for m in self.metas))
        with open(os.path.join(self.dir, "metatile_attributes.bin"), "wb") as f:
            f.write(b"".join(struct.pack("<H", a) for a in self.attrs))
        for slot, cols in palettes.items():
            write_jasc(os.path.join(self.dir, "palettes", f"{slot:02d}.pal"), cols)


def grid(w, h, v):
    return [[v] * w for _ in range(h)]


def read_layout(name, w, h):
    b = open(os.path.join(LAYOUTS, name, "map.bin"), "rb").read()
    v = struct.unpack(f"<{w * h}H", b)
    return [list(v[y * w:(y + 1) * w]) for y in range(h)]


def put(m, x, y, ids, collide=True):
    for dy, row in enumerate(ids):
        for dx, mid in enumerate(row):
            m[y + dy][x + dx] = mid | (0xC00 if collide else 0)


def write_layout(name, m, border_from):
    d = os.path.join(LAYOUTS, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "map.bin"), "wb") as f:
        f.write(b"".join(struct.pack("<H", v) for row in m for v in row))
    shutil.copy(os.path.join(LAYOUTS, border_from, "border.bin"), os.path.join(d, "border.bin"))


def register_layout(lid, name, w, h, secondary, border_from):
    path = os.path.join(LAYOUTS, "layouts.json")
    data = json.load(open(path, encoding="utf-8"))
    entry = {"id": lid, "name": name + "_Layout", "width": w, "height": h,
             "primary_tileset": "gTileset_Building", "secondary_tileset": secondary,
             "border_filepath": f"data/layouts/{name}/border.bin",
             "blockdata_filepath": f"data/layouts/{name}/map.bin", "layout_version": "emerald"}
    data["layouts"] = [l for l in data["layouts"] if l.get("id") != lid] + [entry]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


# ------------------------------------------------------------- center ----
def build_center():
    W_, H_ = 14, 9
    m = read_layout("PokemonCenter_1F", W_, H_)
    ts = Tileset("pokemon_center", "haluna_center")
    floor, lwall, wall0, wall1 = 0x202, 0x220, 0x20B, 0x215
    # metatiles we keep from the old room (everything except the escalator, map, Poke Ball floor, table)
    drop = {0x280, 0x281, 0x288, 0x289, 0x290, 0x291, 0x20D, 0x20E, 0x215, 0x216, 0x23D, 0x23E, 0x245, 0x246}
    drop |= set(range(0x230, 0x234)) | set(range(0x238, 0x23C)) | set(range(0x240, 0x244))
    keep = {v & 0x3FF for row in m for v in row} - drop
    keep |= {floor, lwall, wall0, wall1}
    ts.reserve(keep)

    rug_ids = ts.add_art(rug(), grid(4, 3, floor), grid(4, 3, MB_NORMAL), grid(4, 3, LAYER_COVERED))
    palm_ids = ts.add_art(palm(), grid(2, 3, floor), grid(2, 3, MB_NORMAL),
                         [[LAYER_NORMAL] * 2, [LAYER_NORMAL] * 2, [LAYER_COVERED] * 2])
    bar_ids = ts.add_art(bar_counter(), [[lwall, floor, floor]], grid(3, 1, MB_COUNTER), grid(3, 1, LAYER_COVERED))
    shelf_ids = ts.add_art(drinks_shelf(), [[lwall, floor, floor]], grid(3, 1, MB_NORMAL), grid(3, 1, LAYER_COVERED))
    deco_ids = ts.add_art(wall_decor(), [[wall0, wall0], [wall1, wall1]], grid(2, 2, MB_NORMAL), grid(2, 2, LAYER_COVERED))
    pot_ids = ts.add_art(flower_pot(), [[floor]], [[MB_NORMAL]], [[LAYER_COVERED]])
    bed_ids = ts.add_art(bed(), [[floor], [floor]], [[MB_NORMAL], [MB_NORMAL]], [[LAYER_COVERED], [LAYER_COVERED]])

    # cafe where the escalator was: shelf (row 4), barista stands at (1, 5), bar (row 6), stools (row 7)
    for y in (5, 7):
        m[y][0], m[y][1], m[y][2] = lwall, floor, floor
    put(m, 0, 4, shelf_ids)
    put(m, 0, 6, bar_ids)
    m[7][0] = 0x226
    m[7][2] = 0x234
    m[3][1] = m[3][2] = floor
    put(m, 1, 3, pot_ids)
    # woven rug instead of the Poke Ball floor
    put(m, 5, 5, rug_ids, collide=False)
    m[4][6] = m[4][7] = 0x26C          # the Poke Ball pattern reached into this row
    # tiki mask and surfboard instead of the Hoenn map
    put(m, 11, 0, deco_ids)
    # palm in the corner instead of the table and stools
    for y in (6, 7):
        for x in (10, 11, 12):
            m[y][x] = floor
    m[8][11], m[8][12] = floor, floor
    put(m, 11, 6, palm_ids)
    put(m, 10, 8, pot_ids)
    put(m, 12, 3, pot_ids)
    # bed for travellers along the right wall (BED_X, BED_Y and the row below; a sign event in
    # tools/haluna_map/build_maps.py starts the sleep script)
    put(m, BED_X, BED_Y, bed_ids)
    write_layout("HalunaPokemonCenter", m, "PokemonCenter_1F")
    register_layout("LAYOUT_HALUNA_POKEMON_CENTER", "HalunaPokemonCenter", W_, H_, "gTileset_HalunaCenter", "PokemonCenter_1F")
    ts.save({ART_PAL: PAL})
    return m, ts


# --------------------------------------------------------------- mart ----
def build_mart():
    W_, H_ = 11, 8
    m = read_layout("Mart", W_, H_)
    ts = Tileset("shop", "haluna_mart")
    floor = 0x201
    drop = {0x22B, 0x22C, 0x233, 0x234, 0x23B, 0x23C}
    keep = {v & 0x3FF for row in m for v in row} - drop
    keep |= {floor}
    ts.reserve(keep)

    counter_ids = ts.add_art(market_counter(), grid(3, 1, floor), grid(3, 1, MB_COUNTER), grid(3, 1, LAYER_COVERED))
    fruit_ids = ts.add_art(crate_stall("fruit"), grid(2, 2, floor), grid(2, 2, MB_NORMAL), grid(2, 2, LAYER_COVERED))
    balls_ids = ts.add_art(crate_stall("balls"), grid(2, 2, floor), grid(2, 2, MB_NORMAL), grid(2, 2, LAYER_COVERED))
    pot_ids = ts.add_art(flower_pot(), [[floor]], [[MB_NORMAL]], [[LAYER_COVERED]])

    # clear the free-standing shelves
    for y in range(3, 7):
        for x in range(5, 11):
            m[y][x] = floor
    # island stall for local specialities: vendor stands at (8, 2), the counter in row 3
    put(m, 7, 3, counter_ids)
    put(m, 5, 5, fruit_ids)
    put(m, 9, 5, balls_ids)
    m[3][10] = 0x22D | 0xC00           # keep the old potted plant in the corner
    put(m, 6, 7, pot_ids)
    write_layout("HalunaMart", m, "Mart")
    register_layout("LAYOUT_HALUNA_MART", "HalunaMart", W_, H_, "gTileset_HalunaMart", "Mart")
    ts.save({ART_PAL: PAL})
    return m, ts


def preview(out):
    sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_map"))
    from preview import render
    a, b = out + ".center.png", out + ".mart.png"
    render("HalunaPokemonCenter", a, 3)
    render("HalunaMart", b, 3)
    ia, ib = Image.open(a), Image.open(b)
    im = Image.new("RGB", (ia.width + ib.width + 12, max(ia.height, ib.height)), (34, 40, 52))
    im.paste(ia, (0, 0))
    im.paste(ib, (ia.width + 12, 0))
    im.save(out)
    os.remove(a)
    os.remove(b)


def main():
    build_center()
    build_mart()
    preview(os.path.join(ROOT, "docs", "haluna_center_mart.png"))
    print("island_interiors: tilesets haluna_center / haluna_mart, layouts HalunaPokemonCenter / HalunaMart")


if __name__ == "__main__":
    main()
