#!/usr/bin/env python3
"""
Generator for the Haluna-Archipel region map (Pokemon Legenden ALOLA).

Writes:
  graphics/pokenav/region_map/map.png   (8bpp tile sheet, palette indices 112-143)
  graphics/pokenav/region_map/map.bin   (64x64 affine tilemap, 1 byte per tile)
  graphics/pokenav/region_map/map.pal   (32 colours, loaded to BG palette 7-8)
  src/data/region_map/region_map_layout.h
  src/data/region_map/region_map_sections.json  (adds/updates MAPSEC_HALUNA_* entries)

Run from the repository root:  python3 tools/haluna_map/gen_region_map.py [--preview out.png]

The map grid is 28x15 cells (MAP_WIDTH x MAP_HEIGHT in src/region_map.c).
Grid cell (gx, gy) is drawn at tile (gx + 1, gy + 2) of the background.
"""
import json
import math
import os
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GFX_DIR = os.path.join(ROOT, "graphics", "pokenav", "region_map")
DATA_DIR = os.path.join(ROOT, "src", "data", "region_map")

GRID_W, GRID_H = 28, 15
OFF_X, OFF_Y = 1, 2                 # grid -> tile offset
CANVAS_TW, CANVAS_TH = 32, 20       # drawn area in tiles (rest of the 64x64 map is sea)
PAL_BASE = 112                      # map.pal entry 0 == png index 112
MAX_TILES = 256

# ---------------------------------------------------------------------------
# Palette (map.pal entries 0-31). Entries 0-28 are the original Hoenn colours,
# 16/29/30/31 were unused and now hold the extra Haluna colours.
# ---------------------------------------------------------------------------
PALETTE = [
    (0, 0, 0), (156, 213, 255), (164, 180, 255), (123, 180, 213),
    (74, 156, 230), (41, 131, 230), (65, 106, 205), (0, 115, 172),
    (32, 74, 197), (0, 57, 139), (213, 255, 123), (172, 238, 49),
    (98, 213, 0), (57, 172, 8), (0, 115, 0), (205, 205, 148),
    (96, 64, 40),                                   # 16 dark brown (new)
    (255, 255, 255), (238, 230, 172), (238, 230, 115), (238, 189, 57),
    (246, 213, 82), (230, 164, 0), (255, 172, 16), (255, 57, 16),
    (246, 0, 0), (148, 0, 0), (205, 205, 205), (98, 98, 98),
    (156, 104, 64),                                 # 29 volcanic brown (new)
    (255, 148, 148),                                # 30 coral pink (new)
    (230, 205, 140),                                # 31 desert sand (new)
]

def C(i):
    return PAL_BASE + i

SEA_A, SEA_B = C(1), C(2)
WHITE, LGRAY, DGRAY = C(17), C(27), C(28)
DKBROWN, BROWN, CORAL, DESERT = C(16), C(29), C(30), C(31)

# ---------------------------------------------------------------------------
# Islands. Ellipses in grid units; cell (i, j) has its centre at (i+.5, j+.5).
# ---------------------------------------------------------------------------
ISLANDS = {
    "koral": dict(c=(5.0, 3.0), r=(4.4, 2.9), seed=1.0,
                  outline=C(14), beach=C(18), base=C(12), accent=C(11), shade=C(13)),
    "glut": dict(c=(23.0, 3.0), r=(4.7, 2.9), seed=2.3,
                 outline=DKBROWN, beach=C(15), base=C(13), accent=C(15), shade=BROWN),
    "nebel": dict(c=(23.0, 12.0), r=(4.7, 3.0), seed=3.7,
                  outline=C(14), beach=C(18), base=C(13), accent=C(14), shade=C(12)),
    "sichel": dict(c=(5.0, 11.0), r=(4.4, 3.7), seed=4.1,
                   hole_c=(7.6, 10.0), hole_r=(3.2, 2.6),
                   outline=C(22), beach=C(18), base=DESERT, accent=C(19), shade=BROWN),
    "himmel": dict(c=(14.0, 7.5), r=(2.4, 1.9), seed=5.9,
                   outline=C(14), beach=C(18), base=C(12), accent=C(11), shade=C(13)),
    # Zusatzinseln
    "perle": dict(c=(20.0, 7.5), r=(1.9, 1.3), seed=6.6,
                  outline=C(14), beach=C(18), base=C(12), accent=C(11), shade=C(13)),
    "bluete": dict(c=(11.0, 11.4), r=(1.6, 1.1), seed=7.2,
                   outline=C(14), beach=C(18), base=C(13), accent=C(14), shade=C(12)),
    "sturm": dict(c=(13.5, 3.6), r=(1.6, 1.0), seed=8.4,
                  outline=DKBROWN, beach=C(15), base=C(13), accent=C(15), shade=BROWN),
    "glas": dict(c=(17.5, 4.6), r=(1.2, 0.9), seed=9.1,
                 outline=DKBROWN, beach=C(15), base=C(13), accent=C(15), shade=BROWN),
    # Post-Game: Sternenatoll, nur per Faehre ab Sternhafen
    "stern": dict(c=(14.5, 11.6), r=(1.9, 1.1), seed=10.3,
                  outline=C(14), beach=C(18), base=C(12), accent=C(11), shade=C(13)),
}

# ---------------------------------------------------------------------------
# Map sections. kind: town (blue marker), city (red marker), route, dungeon.
# cells: list of (gx, gy). Towns/cities with 2 cells are drawn as a pill.
# ---------------------------------------------------------------------------
def row(y, x0, x1):
    return [(x, y) for x in range(x0, x1 + 1)]

def col(x, y0, y1):
    return [(x, y) for y in range(y0, y1 + 1)]

SECTIONS = [
    # Insel 1 - Korallinsel
    ("MAPSEC_HALUNA_MUSCHELBUCHT", "MUSCHELBUCHT", "town", [(2, 4)]),
    ("MAPSEC_HALUNA_PALMENHAIN", "PALMENHAIN", "town", [(6, 1)]),
    ("MAPSEC_HALUNA_KORALLENRIFF", "KORALLENRIFF", "dungeon", [(8, 4)]),
    ("MAPSEC_HALUNA_ROUTE_1", "ROUTE 1", "route", col(2, 1, 3) + row(1, 3, 5)),
    ("MAPSEC_HALUNA_ROUTE_2", "ROUTE 2", "route", row(1, 7, 18)),
    # Insel 2 - Glutinsel
    ("MAPSEC_HALUNA_ASCHENTAL", "ASCHENTAL", "town", [(19, 1)]),
    ("MAPSEC_HALUNA_THERMALSTADT", "THERMALSTADT", "city", [(26, 3)]),
    ("MAPSEC_HALUNA_GLUTKRATER", "GLUTKRATER", "dungeon", [(22, 1), (23, 1), (22, 2), (23, 2)]),
    ("MAPSEC_HALUNA_ROUTE_3", "ROUTE 3", "route", col(19, 2, 3) + row(3, 20, 25)),
    ("MAPSEC_HALUNA_ROUTE_4", "ROUTE 4", "route", col(26, 4, 9)),
    # Insel 3 - Nebelwaldinsel
    ("MAPSEC_HALUNA_FALLHOEHE", "FALLHÖHE", "town", [(26, 10)]),
    ("MAPSEC_HALUNA_LIANENDORF", "LIANENDORF", "town", [(20, 13)]),
    ("MAPSEC_HALUNA_DSCHUNGELRUINEN", "DSCHUNGELRUINEN", "dungeon", [(23, 12), (24, 12)]),
    ("MAPSEC_HALUNA_ROUTE_5", "ROUTE 5", "route", row(10, 20, 25) + col(20, 11, 12)),
    ("MAPSEC_HALUNA_ROUTE_6", "ROUTE 6", "route", row(13, 8, 19)),
    # Insel 4 - Sichelinsel
    ("MAPSEC_HALUNA_DUENENPOSTEN", "DÜNENPOSTEN", "town", [(7, 13)]),
    ("MAPSEC_HALUNA_STERNHAFEN", "STERNHAFEN", "city", [(2, 8), (3, 8)]),
    ("MAPSEC_HALUNA_SALZHOEHLE", "SALZHÖHLE", "dungeon", [(3, 11)]),
    ("MAPSEC_HALUNA_ROUTE_7", "ROUTE 7", "route", row(13, 2, 6) + col(2, 9, 12)),
    ("MAPSEC_HALUNA_ROUTE_8", "ROUTE 8", "route", row(8, 4, 11)),
    # Insel 5 - Himmelsinsel
    ("MAPSEC_HALUNA_GIPFELLIGA", "GIPFELLIGA", "city", [(13, 6), (14, 6)]),
    ("MAPSEC_HALUNA_HIMMELSPFAD", "HIMMELSPFAD", "dungeon",
     [(12, 7), (13, 7), (14, 7), (15, 7), (12, 8), (13, 8), (14, 8), (15, 8)]),
    # Zusatzinseln
    ("MAPSEC_HALUNA_PERLENDORF", "PERLENDORF", "town", [(19, 7)]),
    ("MAPSEC_HALUNA_MONDGROTTE", "MONDGROTTE", "dungeon", [(20, 8)]),
    ("MAPSEC_HALUNA_ROUTE_9", "ROUTE 9", "route", row(7, 20, 25)),
    ("MAPSEC_HALUNA_BLUETENHAIN", "BLÜTENHAIN", "town", [(11, 11)]),
    ("MAPSEC_HALUNA_ROUTE_10", "ROUTE 10", "route", [(11, 12)]),
    ("MAPSEC_HALUNA_STURMFELS", "STURMFELS", "dungeon", [(13, 3), (14, 3)]),
    ("MAPSEC_HALUNA_ROUTE_11", "ROUTE 11", "route", [(13, 2)]),
    ("MAPSEC_HALUNA_GLASSTRAND", "GLASSTRAND", "dungeon", [(17, 4)]),
    ("MAPSEC_HALUNA_ROUTE_12", "ROUTE 12", "route", col(17, 2, 3)),
    # Post-Game
    ("MAPSEC_HALUNA_STERNENATOLL", "STERNENATOLL", "town", [(14, 12)]),
    ("MAPSEC_HALUNA_URZEITWALD", "URZEITWALD", "route", [(13, 11), (14, 11), (15, 11)]),
    ("MAPSEC_HALUNA_WAECHTERSCHREIN", "WÄCHTERSCHREIN", "dungeon", [(16, 12)]),
]

# ---------------------------------------------------------------------------
# Terrain
# ---------------------------------------------------------------------------
def island_value(isl, gx, gy):
    """<1 means land. Includes a wobble so coasts are not perfect ellipses."""
    cx, cy = isl["c"]
    rx, ry = isl["r"]
    dx, dy = (gx - cx) / rx, (gy - cy) / ry
    v = dx * dx + dy * dy
    th = math.atan2(dy, dx)
    s = isl["seed"]
    wob = 0.10 * math.sin(5 * th + s) + 0.06 * math.sin(11 * th + 2 * s) + 0.03 * math.sin(23 * th + 3 * s)
    v = v / (1 + wob)
    if "hole_c" in isl:
        hx, hy = isl["hole_c"]
        hrx, hry = isl["hole_r"]
        ex, ey = (gx - hx) / hrx, (gy - hy) / hry
        hv = ex * ex + ey * ey
        hth = math.atan2(ey, ex)
        hv = hv / (1 + 0.08 * math.sin(7 * hth + s))
        if hv < 1:
            return 1.5            # inside the crescent bay -> sea
        # treat closeness to the bay like closeness to the coast
        v = max(v, 1.0 - (hv - 1.0) * 1.6)
    return v

TEX_PERIOD, TEX_CELL = 16, 4    # periodic so interior tiles repeat and dedupe

def _lattice(ix, iy, seed):
    n = TEX_PERIOD // TEX_CELL
    ix, iy = ix % n, iy % n
    h = (ix * 7349 + iy * 1931 + int(seed * 1000) * 97) * 2654435761 & 0xFFFFFFFF
    return ((h >> 13) & 0xFF) / 255.0

def tex(px, py, seed):
    """Smooth blobby value noise 0..1 with a 16px period."""
    fx, fy = px / TEX_CELL, py / TEX_CELL
    ix, iy = int(fx), int(fy)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a = _lattice(ix, iy, seed) * (1 - tx) + _lattice(ix + 1, iy, seed) * tx
    b = _lattice(ix, iy + 1, seed) * (1 - tx) + _lattice(ix + 1, iy + 1, seed) * tx
    return a * (1 - ty) + b * ty

def sea_px(px, py):
    return SEA_B if (py % 4) == 0 else SEA_A

def build_canvas():
    W, H = CANVAS_TW * 8, CANVAS_TH * 8
    land = [[None] * W for _ in range(H)]
    val = [[9.0] * W for _ in range(H)]
    for py in range(H):
        for px in range(W):
            gx = (px + 0.5) / 8 - OFF_X
            gy = (py + 0.5) / 8 - OFF_Y
            for name, isl in ISLANDS.items():
                v = island_value(isl, gx, gy)
                if v < 1 and v < val[py][px]:
                    land[py][px] = name
                    val[py][px] = v

    img = [[sea_px(px, py) for px in range(W)] for py in range(H)]
    for py in range(H):
        for px in range(W):
            name = land[py][px]
            if not name:
                # soft shallow-water ring around every island
                near = any(
                    0 <= py + dy < H and 0 <= px + dx < W and land[py + dy][px + dx]
                    for dy in (-2, -1, 0, 1, 2) for dx in (-2, -1, 0, 1, 2)
                )
                if near:
                    img[py][px] = C(1)
                continue
            isl = ISLANDS[name]
            edge = any(
                not (0 <= py + dy < H and 0 <= px + dx < W) or land[py + dy][px + dx] != name
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            v = val[py][px]
            if edge:
                img[py][px] = isl["outline"]
            elif v > 0.80:
                img[py][px] = isl["beach"]
            else:
                t = tex(px, py, isl["seed"])
                if v > 0.62:
                    img[py][px] = isl["accent"] if t < 0.55 else isl["base"]
                elif t < 0.30:
                    img[py][px] = isl["shade"]
                elif t > 0.70:
                    img[py][px] = isl["accent"]
                else:
                    img[py][px] = isl["base"]
    return img, land

def cell_px(gx, gy):
    return (gx + OFF_X) * 8, (gy + OFF_Y) * 8

def put(img, x, y, c):
    if 0 <= y < len(img) and 0 <= x < len(img[0]):
        img[y][x] = c

def draw_features(img, land):
    # Volcano on Glutinsel: cone over cells (22,1)-(23,2)
    bx, by = cell_px(22, 1)
    cx = bx + 8
    for yy in range(16):
        half = 1 + yy * 7 // 15
        for xx in range(cx - half, cx + half):
            c = BROWN if xx < cx else DKBROWN
            if yy < 3:
                c = C(25) if (xx + yy) % 2 else C(24)
            elif yy < 9 and xx in (cx - 1, cx) and yy % 2 == 0:
                c = C(23)            # lava streak
            put(img, xx, by + yy, c)
    # smoke
    for (dx, dy) in ((0, -2), (1, -3), (-1, -4), (0, -5), (1, -6)):
        put(img, cx + dx, by + dy, LGRAY)

    # Mountain on Himmelsinsel: cells (13,7)-(14,8)
    bx, by = cell_px(13, 7)
    cx = bx + 8
    for yy in range(13):
        half = 1 + yy * 7 // 12
        for xx in range(cx - half, cx + half):
            c = LGRAY if xx < cx else DGRAY
            if yy < 4:
                c = WHITE if xx < cx else LGRAY
            put(img, xx, by + 1 + yy, c)

    # Waterfall next to Fallhoehe: cell (25,11)
    bx, by = cell_px(25, 11)
    for yy in range(8):
        for xx in (bx + 3, bx + 4):
            put(img, xx, by + yy, WHITE if (yy + xx) % 3 else C(1))
        put(img, bx + 2, by + yy, C(4))
        put(img, bx + 5, by + yy, C(4))
    for xx in range(bx + 1, bx + 7):
        put(img, xx, by + 7, C(1))

    # Ruins in the jungle: cells (23,12)-(24,12)
    bx, by = cell_px(23, 12)
    for (rx, ry, w, h) in ((2, 2, 3, 5), (7, 1, 3, 6), (12, 3, 2, 4)):
        for yy in range(h):
            for xx in range(w):
                put(img, bx + rx + xx, by + ry + yy, LGRAY if yy == 0 or xx == 0 else DGRAY)

    # Salt lake on Sichelinsel around cell (3,11)
    bx, by = cell_px(3, 11)
    for yy in range(-2, 9):
        for xx in range(-1, 9):
            d = ((xx - 3.5) / 4.6) ** 2 + ((yy - 3.0) / 4.2) ** 2
            if d < 1:
                put(img, bx + xx, by + yy, WHITE if d < 0.45 else LGRAY)

    # Coral reef dots in the sea around Korallenriff (8,4)
    bx, by = cell_px(8, 4)
    for (dx, dy) in ((9, 1), (11, 4), (8, 7), (12, 9), (10, 12), (14, 6), (6, 11)):
        x, y = bx + dx, by + dy
        if not land[y][x]:
            put(img, x, y, CORAL)
            put(img, x + 1, y, CORAL)

def section_cells():
    m = {}
    for sid, _, kind, cells in SECTIONS:
        for c in cells:
            m[c] = (sid, kind)
    return m

def is_land_cell(land, gx, gy):
    px, py = cell_px(gx, gy)
    return land[py + 4][px + 4] is not None

def draw_routes(img, land):
    cells = section_cells()
    path = {c for c, (_, k) in cells.items() if k in ("route", "town", "city")}
    for (gx, gy), (_, kind) in cells.items():
        if kind != "route":
            continue
        bx, by = cell_px(gx, gy)
        on_land = is_land_cell(land, gx, gy)
        for yy in range(8):
            for xx in range(8):
                if on_land:
                    c = C(19) if (xx + yy * 3) % 5 == 0 else C(21)
                else:
                    c = C(5) if yy % 3 == 0 else C(4)
                edge = None
                if yy == 0 and (gx, gy - 1) not in path: edge = True
                if yy == 7 and (gx, gy + 1) not in path: edge = True
                if xx == 0 and (gx - 1, gy) not in path: edge = True
                if xx == 7 and (gx + 1, gy) not in path: edge = True
                if edge:
                    c = C(22) if on_land else C(6)
                img[by + yy][bx + xx] = c

def draw_markers(img):
    for sid, _, kind, cells in SECTIONS:
        if kind not in ("town", "city"):
            continue
        xs = [c[0] for c in cells]
        ys = [c[1] for c in cells]
        x0, y0 = cell_px(min(xs), min(ys))
        w = (max(xs) - min(xs) + 1) * 8
        h = (max(ys) - min(ys) + 1) * 8
        if kind == "city":
            fill, hi, sh = C(25), C(24), C(26)
        else:
            fill, hi, sh = C(5), C(1), C(8)
        # rounded marker: a circle for one cell, a pill for wider sections
        for yy in range(h):
            for xx in range(w):
                cx_ = xx + 0.5
                cy_ = yy + 0.5
                qx = min(max(cx_, h / 2), w - h / 2)
                dx, dy = cx_ - qx, cy_ - h / 2
                d = math.hypot(dx, dy)
                if d > h / 2:
                    continue
                if d > h / 2 - 1.2:
                    c = WHITE
                elif dx + dy > 1.2:
                    c = sh
                elif dx < -0.4 and dy < -0.4 and d < 2.3:
                    c = hi
                else:
                    c = fill
                img[y0 + yy][x0 + xx] = c

# ---------------------------------------------------------------------------
# Tile conversion
# ---------------------------------------------------------------------------
def to_tiles(img):
    sea_tile = tuple(sea_px(x, y) for y in range(8) for x in range(8))
    tiles = [sea_tile]
    index = {sea_tile: 0}
    tmap = [[0] * 64 for _ in range(64)]
    usage = {0: 0}
    for ty in range(CANVAS_TH):
        for tx in range(CANVAS_TW):
            t = tuple(img[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))
            if t not in index:
                index[t] = len(tiles)
                tiles.append(t)
            tmap[ty][tx] = index[t]
            usage[index[t]] = usage.get(index[t], 0) + 1

    if len(tiles) > MAX_TILES:
        # merge the least used tiles into their closest remaining tile
        rgb = [PALETTE[i - PAL_BASE] if PAL_BASE <= i < PAL_BASE + 32 else (0, 0, 0) for i in range(256)]

        def dist(a, b):
            return sum(sum((p - q) ** 2 for p, q in zip(rgb[x], rgb[y])) for x, y in zip(a, b))

        order = sorted(range(1, len(tiles)), key=lambda i: usage.get(i, 0))
        drop = set(order[: len(tiles) - MAX_TILES])
        keep = [i for i in range(len(tiles)) if i not in drop]
        remap = {}
        for i in drop:
            remap[i] = min(keep, key=lambda k: dist(tiles[i], tiles[k]))
        newidx = {old: n for n, old in enumerate(keep)}
        tmap = [[newidx[remap.get(t, t)] for t in r] for r in tmap]
        tiles = [tiles[i] for i in keep]
        print(f"warning: merged {len(drop)} tiles to fit {MAX_TILES}", file=sys.stderr)
    return tiles, tmap

def write_outputs(tiles, tmap, img):
    # tile sheet, 16 tiles per row
    rows = (len(tiles) + 15) // 16
    sheet = Image.new("P", (128, rows * 8), 0)
    pal = [0] * 768
    for i, (r, g, b) in enumerate(PALETTE):
        pal[(PAL_BASE + i) * 3: (PAL_BASE + i) * 3 + 3] = [r, g, b]
    sheet.putpalette(pal)
    px = sheet.load()
    for n, t in enumerate(tiles):
        ox, oy = (n % 16) * 8, (n // 16) * 8
        for i, c in enumerate(t):
            px[ox + i % 8, oy + i // 8] = c
    sheet.save(os.path.join(GFX_DIR, "map.png"))

    with open(os.path.join(GFX_DIR, "map.bin"), "wb") as f:
        f.write(bytes(v for r in tmap for v in r))

    with open(os.path.join(GFX_DIR, "map.pal"), "w", newline="\n") as f:
        f.write("JASC-PAL\n0100\n32\n")
        for r, g, b in PALETTE:
            f.write(f"{r} {g} {b}\n")
    return len(tiles)

def write_layout():
    grid = [["MAPSEC_NONE"] * GRID_W for _ in range(GRID_H)]
    for sid, _, _, cells in SECTIONS:
        for gx, gy in cells:
            if grid[gy][gx] != "MAPSEC_NONE":
                raise SystemExit(f"cell {(gx, gy)} used twice ({grid[gy][gx]} / {sid})")
            grid[gy][gx] = sid
    out = ["// Generated by tools/haluna_map/gen_region_map.py - edit the script, not this file.",
           "static const mapsec_u8_t sRegionMap_MapSectionLayout[MAP_HEIGHT][MAP_WIDTH] = {"]
    for r in grid:
        out.append("    {" + ", ".join(r) + "},")
    out.append("};")
    with open(os.path.join(DATA_DIR, "region_map_layout.h"), "w") as f:
        f.write("\n".join(out) + "\n")

def write_sections_json():
    path = os.path.join(DATA_DIR, "region_map_sections.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    secs = [s for s in data["map_sections"] if not s["id"].startswith("MAPSEC_HALUNA_")]
    for sid, name, _, cells in SECTIONS:
        xs = [c[0] for c in cells]
        ys = [c[1] for c in cells]
        secs.append({
            "id": sid,
            "name": name,
            "x": min(xs),
            "y": min(ys),
            "width": max(xs) - min(xs) + 1,
            "height": max(ys) - min(ys) + 1,
        })
    if len(secs) + 1 > 0xFD:
        raise SystemExit("too many map sections (METLOC values start at 0xFD)")
    data["map_sections"] = secs
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

def update_num_tiles(n):
    """Keep the -num_tiles argument in src/region_map.c in sync with the sheet."""
    import re
    path = os.path.join(ROOT, "src", "region_map.c")
    with open(path, encoding="utf-8") as f:
        src = f.read()
    new = re.sub(r'(region_map/map\.png", "\.8bpp\.smol", "-num_tiles )\d+', rf"\g<1>{n}", src)
    if new != src:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)

def write_preview(img, path, scale=3):
    W, H = len(img[0]), len(img)
    im = Image.new("RGB", (W, H))
    p = im.load()
    for y in range(H):
        for x in range(W):
            p[x, y] = PALETTE[img[y][x] - PAL_BASE]
    im.resize((W * scale, H * scale), Image.NEAREST).save(path)

def main():
    img, land = build_canvas()
    draw_features(img, land)
    draw_routes(img, land)
    draw_markers(img)
    tiles, tmap = to_tiles(img)
    n = write_outputs(tiles, tmap, img)
    update_num_tiles(n)
    write_layout()
    write_sections_json()
    print(f"tiles: {n}")
    if "--preview" in sys.argv:
        write_preview(img, sys.argv[sys.argv.index("--preview") + 1])

if __name__ == "__main__":
    main()
