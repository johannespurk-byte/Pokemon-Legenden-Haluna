#!/usr/bin/env python3
"""
Generator for the Haluna-Archipel region map (Pokemon Legenden Haluna).

Writes:
  graphics/pokenav/region_map/map.png   (8bpp tile sheet, palette indices 112-159)
  graphics/pokenav/region_map/map.bin   (64x64 affine tilemap, 1 byte per tile)
  graphics/pokenav/region_map/map.pal   (48 colours, loaded to BG palettes 7-9)
  graphics/pokedex/region_map.bin       (the same map for the Pokedex area screen)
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
# Palette (48 colours, loaded to BG palettes 7-9). Named, see P[...] below.
# ---------------------------------------------------------------------------
_COLORS = [
    ("black", (0, 0, 0)),
    # water
    ("sea", (90, 172, 238)), ("wave", (123, 197, 246)), ("deep", (74, 148, 222)),
    ("shal", (123, 222, 230)), ("shal2", (172, 238, 238)), ("foam", (255, 255, 255)),
    ("lane", (57, 115, 197)), ("river", (65, 156, 238)),
    # sand
    ("sand", (246, 230, 172)), ("sand2", (230, 205, 139)), ("sand3", (205, 172, 106)),
    # meadow / tropical forest
    ("g1", (189, 238, 106)), ("g2", (139, 213, 74)), ("g3", (90, 180, 57)),
    ("g4", (49, 139, 49)), ("g5", (24, 98, 41)),
    # jungle (cooler, darker)
    ("j1", (106, 189, 90)), ("j2", (49, 148, 74)), ("j3", (24, 106, 65)), ("j4", (8, 65, 49)),
    # desert
    ("d1", (255, 222, 139)), ("d2", (238, 189, 98)), ("d3", (213, 148, 65)), ("d4", (164, 98, 41)),
    # ash and rock
    ("a1", (189, 172, 148)), ("a2", (148, 131, 115)), ("a3", (106, 90, 82)), ("a4", (65, 49, 49)),
    # volcano
    ("v1", (189, 123, 82)), ("v2", (139, 82, 57)), ("v3", (90, 49, 41)),
    ("l1", (255, 238, 98)), ("l2", (255, 148, 32)), ("l3", (222, 49, 24)),
    # grey rock, snow
    ("r1", (222, 230, 238)), ("r2", (172, 180, 197)), ("r3", (115, 123, 148)), ("r4", (65, 74, 98)),
    # paths, accents
    ("path", (255, 238, 180)), ("pedge", (172, 115, 57)),
    ("pink", (255, 164, 197)), ("pink2", (230, 98, 148)),
    ("roofr", (213, 65, 57)), ("roofb", (57, 98, 205)), ("violet", (139, 98, 189)),
    ("cyan", (164, 246, 255)),
    ("white", (255, 255, 246)),
]
PALETTE = [c for _, c in _COLORS]
assert len(PALETTE) == 48, len(PALETTE)
P = {n: PAL_BASE + i for i, (n, _) in enumerate(_COLORS)}

# ---------------------------------------------------------------------------
# Islands. Ellipses in grid units; cell (i, j) has its centre at (i+.5, j+.5).
# ---------------------------------------------------------------------------
ISLANDS = {
    "koral": dict(c=(5.0, 3.0), r=(4.4, 2.9), seed=1.0, kind="tropic"),
    "glut": dict(c=(23.0, 3.0), r=(4.7, 2.9), seed=2.3, kind="ash"),
    "nebel": dict(c=(23.0, 12.0), r=(4.7, 3.0), seed=3.7, kind="jungle"),
    "sichel": dict(c=(5.0, 11.0), r=(4.4, 3.7), seed=4.1, kind="desert",
                   hole_c=(7.6, 10.0), hole_r=(3.2, 2.6)),
    "himmel": dict(c=(14.0, 7.5), r=(2.4, 1.9), seed=5.9, kind="tropic"),
    # Zusatzinseln
    "perle": dict(c=(20.0, 7.5), r=(1.9, 1.3), seed=6.6, kind="tropic"),
    "bluete": dict(c=(11.0, 11.4), r=(1.6, 1.1), seed=7.2, kind="blossom"),
    "sturm": dict(c=(13.5, 3.6), r=(1.6, 1.0), seed=8.4, kind="rock"),
    "glas": dict(c=(17.5, 4.6), r=(1.2, 0.9), seed=9.1, kind="glass"),
    # Post-Game: Sternenatoll, nur per Faehre ab Sternhafen
    "stern": dict(c=(14.5, 11.6), r=(1.9, 1.1), seed=10.3, kind="tropic"),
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
    ("MAPSEC_HALUNA_MUSCHELBUCHT", "SHELLCOVE", "town", [(2, 4)]),
    ("MAPSEC_HALUNA_PALMENHAIN", "PALMGROVE", "town", [(6, 1)]),
    ("MAPSEC_HALUNA_KORALLENRIFF", "CORAL REEF", "dungeon", [(8, 4)]),
    ("MAPSEC_HALUNA_ROUTE_1", "ROUTE 1", "route", col(2, 1, 3) + row(1, 3, 5)),
    ("MAPSEC_HALUNA_ROUTE_2", "ROUTE 2", "route", row(1, 7, 18)),
    # Insel 2 - Glutinsel
    ("MAPSEC_HALUNA_ASCHENTAL", "ASHVALE", "town", [(19, 1)]),
    ("MAPSEC_HALUNA_THERMALSTADT", "THERMAL CITY", "city", [(26, 3)]),
    ("MAPSEC_HALUNA_GLUTKRATER", "EMBER CRATER", "dungeon", [(22, 1), (23, 1), (22, 2), (23, 2)]),
    ("MAPSEC_HALUNA_ROUTE_3", "ROUTE 3", "route", col(19, 2, 3) + row(3, 20, 25)),
    ("MAPSEC_HALUNA_ROUTE_4", "ROUTE 4", "route", col(26, 4, 9)),
    # Insel 3 - Nebelwaldinsel
    ("MAPSEC_HALUNA_FALLHOEHE", "FALLTOP", "town", [(26, 10)]),
    ("MAPSEC_HALUNA_LIANENDORF", "VINEVILLE", "town", [(20, 13)]),
    ("MAPSEC_HALUNA_DSCHUNGELRUINEN", "JUNGLE RUINS", "dungeon", [(23, 12), (24, 12)]),
    ("MAPSEC_HALUNA_ROUTE_5", "ROUTE 5", "route", row(10, 20, 25) + col(20, 11, 12)),
    ("MAPSEC_HALUNA_ROUTE_6", "ROUTE 6", "route", row(13, 8, 19)),
    # Insel 4 - Sichelinsel
    ("MAPSEC_HALUNA_DUENENPOSTEN", "DUNE POST", "town", [(7, 13)]),
    ("MAPSEC_HALUNA_STERNHAFEN", "STARHAVEN", "city", [(2, 8), (3, 8)]),
    ("MAPSEC_HALUNA_SALZHOEHLE", "SALT CAVE", "dungeon", [(3, 11)]),
    ("MAPSEC_HALUNA_ROUTE_7", "ROUTE 7", "route", row(13, 2, 6) + col(2, 9, 12)),
    ("MAPSEC_HALUNA_ROUTE_8", "ROUTE 8", "route", row(8, 4, 11)),
    # Insel 5 - Himmelsinsel
    ("MAPSEC_HALUNA_GIPFELLIGA", "SUMMIT LEAGUE", "city", [(13, 6), (14, 6)]),
    ("MAPSEC_HALUNA_HIMMELSPFAD", "SKY PATH", "dungeon",
     [(12, 7), (13, 7), (14, 7), (15, 7), (12, 8), (13, 8), (14, 8), (15, 8)]),
    # Zusatzinseln
    ("MAPSEC_HALUNA_PERLENDORF", "PEARLTON", "town", [(19, 7)]),
    ("MAPSEC_HALUNA_MONDGROTTE", "MOON GROTTO", "dungeon", [(20, 8)]),
    ("MAPSEC_HALUNA_ROUTE_9", "ROUTE 9", "route", row(7, 20, 25)),
    ("MAPSEC_HALUNA_BLUETENHAIN", "BLOOMGROVE", "town", [(11, 11)]),
    ("MAPSEC_HALUNA_ROUTE_10", "ROUTE 10", "route", [(11, 12)]),
    ("MAPSEC_HALUNA_STURMFELS", "STORMROCK", "dungeon", [(13, 3), (14, 3)]),
    ("MAPSEC_HALUNA_ROUTE_11", "ROUTE 11", "route", [(13, 2)]),
    ("MAPSEC_HALUNA_GLASSTRAND", "GLASS BEACH", "dungeon", [(17, 4)]),
    ("MAPSEC_HALUNA_ROUTE_12", "ROUTE 12", "route", col(17, 2, 3)),
    # Post-Game
    ("MAPSEC_HALUNA_STERNENATOLL", "STAR ATOLL", "town", [(14, 12)]),
    ("MAPSEC_HALUNA_URZEITWALD", "PRIMEVAL FOREST", "route", [(13, 11), (14, 11), (15, 11)]),
    ("MAPSEC_HALUNA_WAECHTERSCHREIN", "GUARDIAN SHRINE", "dungeon", [(16, 12)]),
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

# ground: (coast line, beach light, beach dark, ground light, ground, ground dark)
GROUND = {
    "tropic":  ("sand3", "sand", "sand2", "g1", "g2", "g3"),
    "blossom": ("sand3", "sand", "sand2", "g1", "g2", "g3"),
    "jungle":  ("sand3", "sand", "sand2", "j1", "j2", "j3"),
    "desert":  ("d4", "sand", "d1", "d1", "d2", "d3"),
    "ash":     ("a4", "a1", "a1", "a1", "a2", "a3"),
    "rock":    ("r4", "r1", "r2", "r2", "r2", "r3"),
    "glass":   ("r3", "shal2", "sand", "sand", "sand2", "r2"),
}

# Little pictures, one character per pixel; '.' is see-through.
KEY = {
    "k": "black", "w": "white", "s": "sand", "S": "sand3",
    "1": "g1", "2": "g2", "3": "g3", "4": "g4", "5": "g5",
    "6": "j1", "7": "j2", "8": "j3", "9": "j4",
    "a": "a1", "b": "a2", "c": "a3", "d": "a4",
    "e": "v1", "f": "v2", "g": "v3", "x": "l1", "y": "l2", "z": "l3",
    "m": "r1", "n": "r2", "o": "r3", "q": "r4",
    "p": "pink", "P": "pink2", "R": "roofr", "B": "roofb", "V": "violet", "C": "cyan",
    "D": "d1", "E": "d2", "F": "d3", "G": "d4", "W": "wave", "L": "river", "T": "lane",
    "t": "pedge", "h": "shal", "H": "shal2", "v": "sand2",
}

TREE = {
    "tropic": (".114.", "12234", "12344", ".445.", "..t.."),
    "jungle": (".667.", "66778", "67788", "77889", ".899."),
    "blossom": (".wpp.", "wpppP", "ppPPP", ".PPV.", "..t.."),
}
PALM = ("12.44", ".124.", "34t45", "..t..", "..tt.")
CACTUS = ("..3..", "3.2.3", "2324.", "..2..", ".G3G.")
DEADTREE = ("c..d", ".cd.", "..d.", ".dd.")
BOULDER = (".ab.", "abbc", "bccd")
DUNE = ("...DD...", ".DDEEFF.", "DEEFFF..")
HOUSE_R = (".RR.", "RRRR", "swks", "swks")
HOUSE_B = (".BB.", "BBBB", "wskw", "wskw")
HOUSE_T = (".tt.", "tttt", "svks", "svks")

VOLCANO = (
    "..............n.m...............",
    "............n.mmn...............",
    ".............mnn................",
    "............gxyxzg..............",
    "...........egyzyzgg.............",
    "..........eefgxzggfg............",
    ".........eeefgyzggffg...........",
    "........eeefeffyzgffgg..........",
    ".......eeeffefgyygfffgg.........",
    "......eeeffeffgzyzgffggg........",
    ".....eeeffeefffgzyzgffggg.......",
    "....eeeffeeffgffgzyyzffggg......",
    "...eeeffeeeffgfffgfzyzfgfggg....",
    "..eeeffeeefffgffffggzyyzffgggg..",
    ".eeeffeeeffffggffffggfzyyzfgggd.",
    "eeffffeeffffgggfffffggffzyzffggd",
)
MOUNTAIN = (
    "...............mw...............",
    "..............mwwo..............",
    ".............mwwwoo.............",
    ".............mwwnoo.............",
    "............mwwwooqo............",
    "...........mwwwnooqoo...........",
    "........m..mwwnwooqno...........",
    ".......mwo.wwnnwoqonooo.........",
    "......mwwoonnnwnooqoooqo........",
    ".....mwwnoonnnnnoqooqooqo.......",
    "....mwnnoqnnonnoqqooqqooqo......",
    "...nnnnoqonnonnoqoooqoqooqo.....",
    "..nnonoqonnoonoqqooqqooqooqo....",
    ".4nn4ooqnno4ooqqoo4qoooqq4oq4...",
    "424434q442444q4424434qq42443454.",
    ".54454.5445.54.5445.5544.5445...",
)
RUINS = (
    "......om........",
    ".....onnq.......",
    "....omnnoq...o..",
    ".n..onkkoq..nq..",
    "nq.omnkkooq.oq..",
    "oq.onnkknoq.oq7.",
    "oqomnnkknnoqoq78",
    "7onnnnkknnnoq788",
)
WATERFALL = (
    "onWLWnoq",
    "onLwLWoq",
    "nnWLwLoq",
    "onwLWLoq",
    "onLWLwnq",
    "nwwLwwwq",
    ".HwwwwH.",
    "..LLLL..",
)
SALT_LAKE = (
    "....FFFFFF......",
    "..FFwwwwwwFF....",
    ".FwwmHHHHmwwF...",
    "FwwHHhhhhHHwwF..",
    "FwHhhCCChhhHwF..",
    "FwHhhhhCChhHwwF.",
    "FwwHHhhhhhHHwwF.",
    ".FwwmHHHHHmwwF..",
    "..DwwwwwwwwwD...",
    "....DDDDDDD.....",
)
CAVE = (
    "..onnq..",
    ".onnnoq.",
    "onnkkooq",
    "onkkkkoq",
    "nokkkkoq",
    "ookkkkqq",
)
CRAGS = (
    "......n.........",
    ".....nno....n...",
    ".n...nnoq..nno..",
    "nno.nnooq..noq..",
    "noq.nnoqqonnoqq.",
    "nooqnoooqnnooqq.",
    "nooqnooqqnnooqqq",
    "qooqqooqqqnooqqq",
)
BOLT = ("..x", ".xl", "xxx", ".x.", "x..")
CRYSTALS = (
    "...C....",
    "..Cwh.C.",
    "C.CwhCwh",
    "whCwhCwh",
    "whhwhhwT",
    "ChTwhTCT",
)
SHRINE = (
    "..R..R..",
    ".RRRRRR.",
    "..R..R..",
    "..RRRR..",
    "..R..R..",
    "..R..R..",
    "..R..R..",
    ".wwWWww.",
)
CORAL = ("P.p.P", "pPp.p", ".PpPp", "..Pp.")
CORAL2 = ("y.x", ".yx", "xy.")
SHIP = (
    "....w....",
    "...wwR...",
    "..www.RR.",
    "....t....",
    "ttttttttt",
    ".teeeeet.",
    "wWwwWwwWw",
)
WHALE = (
    "..w.w.....",
    "...w......",
    "..BBBB..B.",
    ".BBBBBBBB.",
    ".BkBBBBB..",
    "wWwwwwWwWw",
)
COMPASS = (
    ".......RR.......",
    ".......RR.......",
    "......RRRR......",
    "...o..RRRR..o...",
    "....nooRRoon....",
    "....onowwono....",
    "..mmoowwqwooqq..",
    "mmmmmwwqwwqqqqqq",
    "mmmmmwwwqwqqqqqq",
    "..mmoowqwwooqq..",
    "....onowwono....",
    "....noommoon....",
    "...o..mmqq..o...",
    "......mmqq......",
    ".......mq.......",
    ".......mq.......",
)


def stamp(img, x, y, art, mask=None, on=None):
    for yy, r in enumerate(art):
        for xx, ch in enumerate(r):
            if ch == ".":
                continue
            X, Y = x + xx, y + yy
            if not (0 <= Y < len(img) and 0 <= X < len(img[0])):
                continue
            if on is not None and not on[Y][X]:
                continue
            img[Y][X] = P[KEY.get(ch, "l1")]
            if mask is not None:
                mask[Y][X] = True


def sea_px(px, py):
    """Calm sea with small wave crests; repeats every 16 pixels."""
    x, y = px % 16, py % 16
    if (x, y) in ((2, 3), (3, 2), (4, 2), (5, 3), (10, 11), (11, 10), (12, 10), (13, 11)):
        return P["wave"]
    if (x, y) in ((3, 3), (4, 3), (11, 11), (12, 11)):
        return P["deep"]
    return P["sea"]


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

    # distance to the coast in pixels (both sides), up to 9
    def dist(x, y, want):
        best = 9.0
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                X, Y = x + dx, y + dy
                if 0 <= X < W and 0 <= Y < H and bool(land[Y][X]) == want:
                    best = min(best, math.hypot(dx, dy))
        return best

    img = [[sea_px(px, py) for px in range(W)] for py in range(H)]
    for py in range(H):
        for px in range(W):
            name = land[py][px]
            if not name:
                d = dist(px, py, True)
                if d < 1.5:
                    img[py][px] = P["foam"]
                elif d < 2.4:
                    img[py][px] = P["shal2"]
                elif d < 3.3:
                    img[py][px] = P["shal"]
                continue
            isl = ISLANDS[name]
            coast, b1, b2, lo, mid, dk = (P[c] for c in GROUND[isl["kind"]])
            d = dist(px, py, False)
            t = tex(px, py, isl["seed"])
            south = not land[min(py + 1, H - 1)][px] or not land[min(py + 2, H - 1)][px]
            if d < 1.1 and south:
                img[py][px] = coast            # shaded edge on the south side
            elif d < 2.1:
                img[py][px] = b1
            elif d < 3.3:
                img[py][px] = b2
            elif t > 0.64:
                img[py][px] = lo
            elif t < 0.30 and (px + py) % 2:
                img[py][px] = dk               # dithered darker ground
            else:
                img[py][px] = mid
    return img, land


def cell_px(gx, gy):
    return (gx + OFF_X) * 8, (gy + OFF_Y) * 8


def section_cells():
    m = {}
    for sid, _, kind, cells in SECTIONS:
        for c in cells:
            m[c] = (sid, kind)
    return m


def is_land_cell(land, gx, gy):
    px, py = cell_px(gx, gy)
    return land[py + 4][px + 4] is not None


def features():
    """(x, y, picture) of every landmark, in pixels."""
    def at(gx, gy, dx=0, dy=0):
        x, y = cell_px(gx, gy)
        return x + dx, y + dy
    return [
        (*at(21, 1, 0, -1), VOLCANO),
        (*at(12, 7, 0, 0), MOUNTAIN),
        (*at(25, 11, 0, 0), WATERFALL),
        (*at(23, 12, 0, 0), RUINS),
        (*at(3, 11, -4, -2), SALT_LAKE),
        (*at(20, 8, 0, 0), CAVE),
        (*at(13, 3, 0, 0), CRAGS),
        (*at(17, 4, 0, 1), CRYSTALS),
        (*at(16, 12, 0, 0), SHRINE),
        # blossom trees and the primeval forest: placed by hand, the islands are small
        (*at(9, 11, 6, -1), TREE["blossom"]), (*at(9, 11, 3, 3), TREE["blossom"]),
        (*at(12, 11, 0, -1), TREE["blossom"]), (*at(12, 11, 2, 3), TREE["blossom"]),
        (*at(11, 10, -5, 4), TREE["blossom"]),
        (*at(13, 11, 0, -3), TREE["jungle"]), (*at(13, 11, 5, -5), TREE["jungle"]),
        (*at(14, 11, 2, -4), TREE["jungle"]), (*at(14, 11, 7, -5), TREE["jungle"]),
        (*at(15, 11, 4, -3), TREE["jungle"]), (*at(13, 11, 2, 0), TREE["jungle"]),
        (*at(13, 11, 7, -1), TREE["jungle"]), (*at(14, 11, 4, 0), TREE["jungle"]),
        (*at(15, 11, 1, 0), TREE["jungle"]), (*at(15, 11, 6, 1), TREE["jungle"]),
    ]


def sea_features():
    def at(gx, gy, dx=0, dy=0):
        x, y = cell_px(gx, gy)
        return x + dx, y + dy
    return [
        (*at(8, 4, 5, 0), CORAL), (*at(9, 4, 5, 3), CORAL2), (*at(8, 5, 2, 2), CORAL2),
        (*at(9, 5, 2, 1), CORAL), (*at(8, 5, -4, 4), CORAL),
        (*at(9, 9, 0, 1), WHALE),
        (*at(17, 10, 0, 0), SHIP),
        (*at(6, 9, 4, 4), COMPASS),
    ]


def draw_nature(img, land, taken):
    """Trees, cacti, dunes and boulders on free ground, back to front."""
    W, H = len(img[0]), len(img)

    def free(x, y, w, h):
        for yy in range(-1, h + 1):
            for xx in range(-1, w + 1):
                X, Y = x + xx, y + yy
                if not (0 <= X < W and 0 <= Y < H) or not land[Y][X] or taken[Y][X]:
                    return False
        return True

    def rnd(x, y, s):
        h = (x * 73856093 ^ y * 19349663 ^ s * 83492791) & 0xFFFFFFFF
        h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
        return ((h >> 16) & 0xFF) / 255.0

    for y in range(0, H, 4):
        for x0 in range(0, W, 4):
            x = x0 + (2 if (y // 4) % 2 else 0)
            if x >= W or not land[y][x]:
                continue
            kind = ISLANDS[land[y][x]]["kind"]
            r = rnd(x, y, 5)
            near_sea = any(not (0 <= y + dy < H and 0 <= x + dx < W) or not land[y + dy][x + dx]
                           for dy in (-5, 0, 8) for dx in (-5, 0, 8))
            art, p = None, 0
            if kind == "jungle":
                art, p = TREE["jungle"], 0.82
            elif kind == "tropic":
                woods = tex(x, y, 2.2) < 0.50
                art, p = (PALM, 0.40) if near_sea else (TREE["tropic"], 0.80 if woods else 0.14)
            elif kind == "blossom":
                art, p = TREE["blossom"], 0.75
            elif kind == "desert":
                if r < 0.16:
                    art, p = CACTUS, 1
                elif r < 0.42:
                    art, p = DUNE, 1
                elif r < 0.47:
                    art, p = BOULDER, 1
                r = 0
            elif kind == "ash":
                if r < 0.16:
                    art, p = DEADTREE, 1
                elif r < 0.30:
                    art, p = BOULDER, 1
                elif r < 0.52:
                    art, p = TREE["tropic"], 1
                r = 0
            if art and r < p and free(x, y, max(map(len, art)), len(art)):
                stamp(img, x, y, art)
                if kind in ("desert", "ash"):      # these stand alone, forests overlap
                    for yy in range(len(art)):
                        for xx in range(len(art[0])):
                            taken[y + yy][x + xx] = True


def path_pixels():
    """Pixels of all routes: {(x, y): (is middle of the path, index along it)}"""
    cells = section_cells()
    path = {c for c, (sid, k) in cells.items()
            if k in ("route", "town", "city") and sid != "MAPSEC_HALUNA_URZEITWALD"}
    out = {}
    for (gx, gy) in path:
        if cells[(gx, gy)][1] != "route":
            continue
        bx, by = cell_px(gx, gy)
        n, s = (gx, gy - 1) in path, (gx, gy + 1) in path
        w, e = (gx - 1, gy) in path, (gx + 1, gy) in path
        if not (n or s or w or e):
            w = e = True
        for yy in range(8):
            for xx in range(8):
                ci = 2 <= xx <= 5 and 2 <= yy <= 5
                arm = ((n and yy < 2) or (s and yy > 5)) and 2 <= xx <= 5
                arm = arm or (((w and xx < 2) or (e and xx > 5)) and 2 <= yy <= 5)
                if ci or arm:
                    out[(bx + xx, by + yy)] = True
    return out


def draw_routes(img, land, px):
    for (x, y) in px:
        edge = any((x + dx, y + dy) not in px for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if land[y][x]:
            img[y][x] = P["pedge"] if edge else P["path"]
        else:
            # ferry lane: dark water with a white dashed line in the middle
            img[y][x] = P["lane"] if edge else P["white"] if (x + y) // 4 % 2 else P["river"]


def draw_markers(img):
    for sid, _, kind, cells in SECTIONS:
        if kind not in ("town", "city"):
            continue
        xs = [c[0] for c in cells]
        ys = [c[1] for c in cells]
        x0, y0 = cell_px(min(xs), min(ys))
        w = (max(xs) - min(xs) + 1) * 8
        h = (max(ys) - min(ys) + 1) * 8
        fill, hi, sh = (P["roofr"], P["pink"], P["v3"]) if kind == "city" else (P["roofb"], P["wave"], P["r4"])
        for yy in range(h):
            for xx in range(w):
                qx = min(max(xx + 0.5, h / 2), w - h / 2)
                dx, dy = xx + 0.5 - qx, yy + 0.5 - h / 2
                d = math.hypot(dx, dy)
                if d > h / 2:
                    continue
                if d > h / 2 - 1.2:
                    c = P["white"]
                elif dx + dy > 1.9:
                    c = sh
                elif dx < -0.4 and dy < -0.4 and d < 2.3:
                    c = hi
                else:
                    c = fill
                img[y0 + yy][x0 + xx] = c


def draw_houses(img, land, taken):
    """A few huts around every town."""
    for n, (sid, _, kind, cells) in enumerate(SECTIONS):
        if kind not in ("town", "city"):
            continue
        x0, y0 = cell_px(*cells[0])
        w = 8 * len(cells)
        count = 0
        spots = [(-5, -4), (w + 1, -4), (1, -5), (w + 1, 5), (-5, 5), (2, 9), (w + 1, 1), (-5, 0)]
        for i, (dx, dy) in enumerate(spots):
            x, y = x0 + dx, y0 + dy
            if count >= (4 if kind == "city" else 3):
                break
            if all(0 <= x + a < len(img[0]) and land[y + b][x + a] and not taken[y + b][x + a]
                   for a in range(4) for b in range(4)):
                stamp(img, x, y, (HOUSE_R, HOUSE_B, HOUSE_T)[(i + n) % 3], taken)
                count += 1


def draw_map():
    img, land = build_canvas()
    W, H = len(img[0]), len(img)
    taken = [[False] * W for _ in range(H)]
    px = path_pixels()
    for (x, y) in px:
        taken[y][x] = True
    for _, _, kind, cells in SECTIONS:
        if kind in ("town", "city"):
            for c in cells:
                bx, by = cell_px(*c)
                for yy in range(8):
                    for xx in range(8):
                        taken[by + yy][bx + xx] = True
    sea = [[not land[y][x] for x in range(W)] for y in range(H)]
    for x, y, art in sea_features():
        stamp(img, x, y, art, on=sea)
    for x, y, art in features():
        for yy, r in enumerate(art):
            for xx, ch in enumerate(r):
                if ch != ".":
                    taken[y + yy][x + xx] = True
    draw_houses(img, land, taken)
    draw_nature(img, land, taken)
    for x, y, art in features():
        stamp(img, x, y, art)
    stamp(img, *[a + b for a, b in zip(cell_px(14, 2), (5, 2))], BOLT)
    draw_routes(img, land, px)
    draw_markers(img)
    return img, land


# ---------------------------------------------------------------------------
# Tile conversion
# ---------------------------------------------------------------------------
def to_tiles(img):
    """Cuts the picture into tiles; merges the most similar ones until they fit."""
    sea_tile = tuple(sea_px(x, y) for y in range(8) for x in range(8))
    index, tmap = {sea_tile: 0}, []
    for ty in range(64):
        tmap.append([])
        for tx in range(64):
            if ty < CANVAS_TH and tx < CANVAS_TW:
                t = tuple(img[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))
            else:
                t = tuple(sea_px(tx * 8 + x, ty * 8 + y) for y in range(8) for x in range(8))
            tmap[ty].append(index.setdefault(t, len(index)))
    tiles = list(index)
    n = len(tiles)
    use = [0] * n
    for r in tmap:
        for t in r:
            use[t] += 1
    extra = n - MAX_TILES
    print(f"{n} different tiles, {max(0, extra)} to merge")
    if extra > 0:
        cdist = [[sum((p - q) ** 2 for p, q in zip(a, b)) ** 0.5 for b in PALETTE] for a in PALETTE]
        wet = [sum(c == P["sea"] for c in t) > 20 for t in tiles]
        town = {tmap[gy + OFF_Y][gx + OFF_X] for (gx, gy), (_, k) in section_cells().items()
                if k in ("town", "city")}
        pairs = []
        for i in range(n):
            a = [cdist[c - PAL_BASE] for c in tiles[i]]
            for j in range(i + 1, n):
                d = sum(row[c - PAL_BASE] for row, c in zip(a, tiles[j]))
                if wet[i] or wet[j]:
                    d *= 1.8                # flaws show much more on the calm sea
                if i in town or j in town:
                    d *= 5
                pairs.append((d * min(use[i], use[j]), d, i, j))
        pairs.sort()
        to = list(range(n))
        worst = 0
        for _, d, i, j in pairs:
            if extra == 0:
                break
            if to[i] != i or to[j] != j:
                continue
            a, b = (i, j) if use[i] >= use[j] or i == 0 else (j, i)
            to[b] = a
            use[a] += use[b]
            worst = max(worst, d / 64)
            extra -= 1
            to = [a if t == b else t for t in to]
        print(f"worst merge: mean colour distance {worst:.0f}")
        keep = sorted(set(to))
        new = {o: k for k, o in enumerate(keep)}
        tmap = [[new[to[t]] for t in r] for r in tmap]
        tiles = [tiles[o] for o in keep]
    return tiles, tmap


def image_from_tiles(tiles, tmap):
    return [[tiles[tmap[y // 8][x // 8]][(y % 8) * 8 + x % 8] for x in range(CANVAS_TW * 8)]
            for y in range(CANVAS_TH * 8)]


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

    # the Pokedex area map uses the same tiles and colours on a 32x32 text background
    with open(os.path.join(ROOT, "graphics", "pokedex", "region_map.bin"), "wb") as f:
        for r in tmap[:32]:
            for v in r[:32]:
                f.write(v.to_bytes(2, "little"))

    with open(os.path.join(GFX_DIR, "map.pal"), "w", newline="\n") as f:
        f.write("JASC-PAL\n0100\n48\n")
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
    img, _ = draw_map()
    tiles, tmap = to_tiles(img)
    img = image_from_tiles(tiles, tmap)
    n = write_outputs(tiles, tmap, img)
    update_num_tiles(n)
    write_layout()
    write_sections_json()
    print(f"tiles: {n}")
    if "--preview" in sys.argv:
        write_preview(img, sys.argv[sys.argv.index("--preview") + 1])

if __name__ == "__main__":
    main()
