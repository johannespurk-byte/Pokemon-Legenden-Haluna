#!/usr/bin/env python3
"""
Builds the overworld maps of the Haluna-Archipel.

Each map is drawn in code from terrain fills and building "stamps" that are
copied block for block (metatile + collision + elevation) out of existing
layouts, so the pieces always match the tileset they came from.

Writes per map:
  data/layouts/<Name>/map.bin, border.bin   + entry in data/layouts/layouts.json
  data/maps/<Name>/map.json, scripts.inc    + entry in data/maps/map_groups.json
  include line in data/event_scripts.s

Run from the repository root:  python3 tools/haluna_map/build_maps.py
Re-running is safe: generated entries are replaced, scripts.inc is only
written when it does not exist yet (so hand-written scripts are kept).
"""
import json
import os
import re
import struct

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MAP_GROUP = "gMapGroup_Haluna"


def path(*p):
    return os.path.join(ROOT, *p)


def read_layout(name, w, h):
    with open(path("data", "layouts", name, "map.bin"), "rb") as f:
        b = f.read()
    return [[struct.unpack_from("<H", b, (y * w + x) * 2)[0] for x in range(w)] for y in range(h)]


def blk(metatile, collision=0, elevation=3):
    return metatile | (collision << 10) | (elevation << 12)


class Canvas:
    def __init__(self, w, h, fill):
        self.w, self.h = w, h
        self.g = [[fill] * w for _ in range(h)]

    def set(self, x, y, v):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = v

    def rect(self, x0, y0, w, h, v):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.set(x, y, v(x, y) if callable(v) else v)

    def stamp(self, x0, y0, st):
        for dy, row in enumerate(st):
            for dx, v in enumerate(row):
                if v is not None:
                    self.set(x0 + dx, y0 + dy, v)

    def bytes(self):
        return b"".join(struct.pack("<H", v) for r in self.g for v in r)


def cut(src, x, y, w, h):
    return [row[x:x + w] for row in src[y:y + h]]


# --------------------------------------------------------------------------
# Pieces for gTileset_General + gTileset_Dewford (beach towns)
# --------------------------------------------------------------------------
DEW = read_layout("DewfordTown", 20, 20)
SAND = blk(0x124, 0, 3)
WATER = blk(0x170, 0, 1)
SHORE_TOP = blk(0x12C, 0, 1)          # water with sand along its north edge
TREE_A, TREE_B, TREE_C = DEW[0][0], DEW[2][0], DEW[0][17]   # bushy island trees
BOULDER = DEW[15][18]
SIGN = DEW[10][10]
HOUSE_SMALL = cut(DEW, 7, 5, 4, 4)    # door at local (1, 3)
HOUSE_SMALL_2 = cut(DEW, 16, 11, 4, 4)
HALL = cut(DEW, 1, 0, 5, 4)           # door at local (2, 3)
POKECENTER = cut(DEW, 1, 7, 4, 4)     # door at local (1, 3)
DOCK = [cut(DEW, 11, 9, 3, 1)[0], [DEW[10][12]] * 3]


def tree(x, y):
    return (TREE_A, TREE_B, TREE_C)[(x * 7 + y * 3) % 3]


def _typical_blocks():
    """metatile -> most common full block value (collision + elevation) in the General layouts."""
    from collections import Counter
    with open(path("data", "layouts", "layouts.json"), encoding="utf-8") as f:
        layouts = json.load(f)["layouts"]
    seen = {}
    for l in layouts:
        if l.get("primary_tileset") != "gTileset_General" or "Haluna" in l.get("name", ""):
            continue
        try:
            with open(path(l["blockdata_filepath"]), "rb") as f:
                b = f.read()
        except OSError:
            continue
        for i in range(len(b) // 2):
            v = struct.unpack_from("<H", b, i * 2)[0]
            seen.setdefault(v & 0x3FF, Counter())[v] += 1
    # rare neighbour patterns are usually special pieces (lava rims, decorations): skip them
    return {k: c.most_common(1)[0][0] for k, c in seen.items() if c.most_common(1)[0][1] >= 3}


TYPICAL = _typical_blocks()


def typ(metatile):
    return TYPICAL[metatile]


_TS_BLOCKS = {}


def tileset_blocks(secondary):
    """metatile -> Counter of full block values, over the vanilla layouts of one secondary tileset."""
    from collections import Counter
    if secondary not in _TS_BLOCKS:
        with open(path("data", "layouts", "layouts.json"), encoding="utf-8") as f:
            layouts = json.load(f)["layouts"]
        seen = {}
        for l in layouts:
            if l.get("secondary_tileset") != secondary or "Haluna" in l.get("name", ""):
                continue
            try:
                with open(path(l["blockdata_filepath"]), "rb") as f:
                    b = f.read()
            except OSError:
                continue
            for i in range(len(b) // 2):
                v = struct.unpack_from("<H", b, i * 2)[0]
                seen.setdefault(v & 0x3FF, Counter())[v] += 1
        _TS_BLOCKS[secondary] = seen
    return _TS_BLOCKS[secondary]


def fix_secondary_blocks(c, secondary, name):
    """typ() looks at all tilesets, but secondary metatiles (>= 0x200) mean different things in
    each one. A block whose collision/elevation never occurs with this tileset gets the most
    common variant this tileset really uses (e.g. ash grass was solid on Route 3)."""
    seen = tileset_blocks(secondary)
    fixed = {}
    for y in range(c.h):
        for x in range(c.w):
            v = c.g[y][x]
            m = v & 0x3FF
            if m >= 0x200 and m in seen and v not in seen[m]:
                nv = seen[m].most_common(1)[0][0]
                c.g[y][x] = nv
                fixed[(hex(v), hex(nv))] = fixed.get((hex(v), hex(nv)), 0) + 1
    if fixed:
        print("  fixed", name, fixed)


GRASS = typ(0x001)
TALL_GRASS = typ(0x00D)
# sand patch on grass (3x3: corners, edges, centre)
SAND_PATCH = [[typ(0x118), typ(0x119), typ(0x11A)],
              [typ(0x120), SAND, typ(0x122)],
              [typ(0x128), typ(0x129), typ(0x12A)]]
# pond with a rocky rim (3x3: corners, edges, water)
POND = [[typ(0x188), typ(0x189), typ(0x18A)],
        [typ(0x190), WATER, typ(0x192)],
        [typ(0x002), typ(0x002), typ(0x002)]]


OLD = read_layout("OldaleTown", 20, 20)
MART = cut(OLD, 13, 3, 4, 4)          # door at local (1, 3)
MART[0][3] = typ(0x02B)               # Oldale has a tree overlapping the roof corner
FLOWERS = typ(0x004)
# dirt path on grass (3x3)
DIRT_PATCH = [[typ(0x1D0), typ(0x1D1), typ(0x1D2)],
              [typ(0x1D8), typ(0x1D9), typ(0x1DA)],
              [typ(0x1E0), typ(0x1E1), typ(0x1E2)]]


SEA_ROCK = [[typ(0x150), typ(0x151)], [typ(0x158), typ(0x159)]]   # 2x2 rock in the sea
# small sand bank in the sea: top row = water with sand below, bottom row = water with sand above
SANDBANK_TOP = (typ(0x11B), typ(0x11C), typ(0x11D))
SANDBANK_BOTTOM = (typ(0x12B), typ(0x12C), typ(0x12D))


def sandbank(c, x0, y0, w):
    for i in range(w):
        k = 0 if i == 0 else (2 if i == w - 1 else 1)
        c.set(x0 + i, y0, SANDBANK_TOP[k])
        c.set(x0 + i, y0 + 1, SANDBANK_BOTTOM[k])


# --- Glutinsel pieces (gTileset_General + gTileset_Fallarbor: ash) ---
FAL = read_layout("FallarborTown", 20, 20)
ASH = typ(0x279)
ASH_GRASS = typ(0x20A)                 # tall grass covered in ash (encounters)
ASH_CLIFF_TOP = typ(0x31E)
ASH_CLIFF = typ(0x269)
ASH_PATH = [[typ(0x2E8), typ(0x2E9), typ(0x2EA)],
            [typ(0x2F0), typ(0x2F1), typ(0x2F2)],
            [typ(0x2F8), typ(0x2F9), typ(0x2FA)]]
ASH_PC = cut(FAL, 13, 4, 4, 4)         # door at local (1, 3)
ASH_MART = cut(FAL, 14, 12, 4, 4)      # door at local (1, 3)
ASH_HOUSE = cut(FAL, 0, 3, 4, 4)       # door at local (1, 3)
ASH_HOUSE_CHIMNEY = cut(FAL, 5, 13, 4, 5)   # door at local (1, 4)


LAV = read_layout("LavaridgeTown", 20, 20)
LAV_PC = cut(LAV, 8, 3, 4, 4)          # door at local (1, 3)
LAV_MART = cut(LAV, 14, 2, 4, 4)       # door at local (1, 3)
LAV_HOUSE_A = cut(LAV, 11, 12, 4, 4)   # door at local (1, 3)
LAV_HOUSE_B = cut(LAV, 15, 12, 4, 4)   # door at local (1, 3)
HOT_SPRING = cut(LAV, 2, 2, 6, 8)      # steaming pool with its sandy bank


# --- Nebelwaldinsel pieces (gTileset_General + gTileset_Fortree: jungle) ---
FOR = read_layout("FortreeCity", 40, 20)
R119 = read_layout("Route119", 40, 140)
JUNGLE_PC = cut(FOR, 4, 3, 4, 4)          # door at local (1, 3)
JUNGLE_MART = cut(FOR, 3, 11, 4, 4)       # door at local (1, 3)
TREEHOUSE_A = cut(FOR, 8, 1, 5, 6)        # door at local (2, 2), ladder below it
TREEHOUSE_B = cut(FOR, 23, 1, 5, 6)       # door at local (2, 2)
WATERFALL = cut(R119, 15, 20, 7, 13)      # river on the cliff, the falls and the pool below
R120 = read_layout("Route120", 40, 100)
RUIN_MOUND = cut(R120, 5, 52, 5, 4)       # rocky mound with a door, door at local (2, 3)
TOMB = read_layout("AncientTomb", 17, 33)
RUIN_EXIT = cut(TOMB, 7, 29, 3, 2)        # exit mat and the opening in the wall below it
JUNGLE_DIRT = [[typ(0x258), typ(0x259), typ(0x25A)],
               [typ(0x260), typ(0x261), typ(0x262)],
               [typ(0x268), typ(0x269), typ(0x26A)]]


def jungle(x, y):
    """Dense jungle canopy (blocks movement)."""
    return typ(0x0C6) if (x * 3 + y * 5) % 3 == 0 else typ(0x0C7)


# --- Sichelinsel pieces (gTileset_General + gTileset_Mauville: desert) ---
MAU = read_layout("MauvilleCity", 40, 20)
DESERT_SAND = typ(0x251)                  # deep desert sand (encounters)
DESERT_ROCK = typ(0x071)                  # rocky plateau (blocks movement)
DESERT_PC = cut(MAU, 21, 2, 4, 4)         # door at local (1, 3)
DESERT_MART = cut(MAU, 22, 11, 4, 4)      # door at local (1, 3)
DESERT_HOUSE_A = cut(MAU, 18, 11, 4, 4)   # door at local (1, 3)
DESERT_HOUSE_B = cut(MAU, 31, 11, 4, 4)   # door at local (1, 3)


def ash_forest(x, y):
    if y % 2 == 0:
        return typ(0x26D + (x % 2))
    return typ(0x275 + (x % 2))


def forest(x, y):
    """Dense General-tileset forest; the 2x2 tree pattern repeats every 2 blocks."""
    if y % 2 == 0:
        return blk(0x1D4 + (x % 2), 1, 0)
    return blk(0x1E4 + (x % 2), 1, 0)


def learn_walls(layout_ids, floor_tiles, allowed=None, min_count=3):
    """Learn which wall block sits where: for every non-floor block next to floor in the given
    layouts, key = which of the 8 neighbours are floor -> most common block. Returns a lookup."""
    from collections import Counter
    with open(path("data", "layouts", "layouts.json"), encoding="utf-8") as f:
        layouts = {l["id"]: l for l in json.load(f)["layouts"] if "id" in l}
    seen = {}
    dirs = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    for lid in layout_ids:
        l = layouts[lid]
        g = read_layout(os.path.basename(os.path.dirname(l["blockdata_filepath"])), l["width"], l["height"])
        h, w = l["height"], l["width"]
        for y in range(h):
            for x in range(w):
                if g[y][x] & 0x3FF in floor_tiles or (g[y][x] >> 10) & 3 != 1:
                    continue   # only learn real (solid) wall blocks
                if allowed is not None and g[y][x] & 0x3FF not in allowed:
                    continue
                key = tuple((0 <= x + dx < w and 0 <= y + dy < h and (g[y + dy][x + dx] & 0x3FF) in floor_tiles)
                            for dx, dy in dirs)
                seen.setdefault(key, Counter())[g[y][x]] += 1
    # rare neighbour patterns are usually special pieces (lava rims, decorations): skip them
    return {k: c.most_common(1)[0][0] for k, c in seen.items() if c.most_common(1)[0][1] >= min_count}


def wall_autotile(c, floor, walls, plain):
    """Every cell not in `floor` becomes a wall block chosen by its floor neighbours."""
    dirs = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    for y in range(c.h):
        for x in range(c.w):
            if (x, y) in floor:
                continue
            key = tuple((x + dx, y + dy) in floor for dx, dy in dirs)
            if not any(key):
                c.set(x, y, plain)
                continue
            v = walls.get(key)
            if v is None:   # fall back to the 4 direct neighbours only
                k4 = (key[1], key[3], key[4], key[6])
                best = [val for kk, val in walls.items() if (kk[1], kk[3], kk[4], kk[6]) == k4]
                v = best[0] if best else plain
            c.set(x, y, v)


def autotile(c, cells, p):
    """Draw a set of (x, y) cells with a 3x3 edge set; edges follow the shape of the set.
    Cells outside the map count as part of the set so paths run off the edge cleanly."""
    def inside(x, y):
        return (x, y) in cells or not (0 <= x < c.w and 0 <= y < c.h)
    for (x, y) in cells:
        n, s_, w, e = inside(x, y - 1), inside(x, y + 1), inside(x - 1, y), inside(x + 1, y)
        r = 1 if (n and s_) else (0 if not n else 2)
        k = 1 if (w and e) else (0 if not w else 2)
        c.set(x, y, p[r][k])


def cells_rect(x0, y0, w, h):
    return {(x, y) for y in range(y0, y0 + h) for x in range(x0, x0 + w)}


def patch(c, x0, y0, w, h, p, open_bottom=False):
    """Fill a rectangle with a 3x3 edge set (p[row][col])."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            r = 0 if y == y0 else (2 if y == y0 + h - 1 and not open_bottom else 1)
            k = 0 if x == x0 else (2 if x == x0 + w - 1 else 1)
            c.set(x, y, p[r][k])


# --------------------------------------------------------------------------
# Muschelbucht - Startort auf der Korallinsel
# --------------------------------------------------------------------------
def muschelbucht():
    W, H = 26, 22
    c = Canvas(W, H, SAND)
    # forest on the sides and along the top, with the path north to Route 1
    c.rect(0, 0, 2, 15, tree)
    c.rect(24, 0, 2, 14, tree)        # beach (rows 14-15) stays open towards Korallenriff
    c.rect(2, 0, 9, 2, tree)
    c.rect(15, 0, 9, 2, tree)
    c.rect(2, 2, 1, 2, tree)
    c.rect(23, 2, 1, 2, tree)
    # buildings
    c.stamp(4, 4, HOUSE_SMALL)        # Spielerhaus      door (5, 7)
    c.stamp(17, 4, HOUSE_SMALL_2)     # Nachbarhaus      door (18, 7)
    c.stamp(10, 8, HALL)              # Strand-Labor     door (12, 11)
    c.stamp(3, 10, POKECENTER)        # Pokemon-Center   door (4, 13)
    c.set(9, 6, SIGN)                 # Ortsschild
    c.set(15, 11, SIGN)               # Laborschild
    # beach decoration
    for x, y in ((8, 14), (21, 13), (2, 15)):
        c.set(x, y, BOULDER)
    # sea
    c.rect(0, 16, W, 1, SHORE_TOP)
    c.rect(0, 17, W, H - 17, WATER)
    c.stamp(19, 16, DOCK)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_WOMAN_2", 7, 9, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaMuschelbucht_EventScript_Woman"),
        npc("OBJ_EVENT_GFX_FISHERMAN", 20, 17, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaMuschelbucht_EventScript_Fisherman", elevation=3),
        npc("OBJ_EVENT_GFX_LITTLE_BOY", 15, 13, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 2, 0, "HalunaMuschelbucht_EventScript_Boy"),
    ]
    bg = [
        sign(9, 6, "HalunaMuschelbucht_EventScript_TownSign"),
        sign(15, 11, "HalunaMuschelbucht_EventScript_LabSign"),
        sign(5, 13, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaMuschelbucht", id="MAP_HALUNA_MUSCHELBUCHT",
        mapsec="MAPSEC_HALUNA_MUSCHELBUCHT", music="MUS_HALUNA_TOWN", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, bg=bg,
        warps=[door(5, 7, "MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_1F"),
               door(18, 7, "MAP_HALUNA_MUSCHELBUCHT_NACHBARHAUS"),
               door(12, 11, "MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR"),
               door(4, 13, "MAP_HALUNA_MUSCHELBUCHT_POKEMON_CENTER_1F")],
        coords=[trigger(x, 2, "HalunaMuschelbucht_EventScript_NoPokemonNorth") for x in range(11, 15)]
              + [trigger(23, y, "HalunaMuschelbucht_EventScript_NoPokemonEast") for y in (14, 15)],
        connections=[{"map": "MAP_HALUNA_ROUTE_1", "offset": 0, "direction": "up"},
                     {"map": "MAP_HALUNA_KORALLENRIFF", "offset": 0, "direction": "right"}],
        scripts=MUSCHELBUCHT_SCRIPTS,
    )


MUSCHELBUCHT_SCRIPTS = """HalunaMuschelbucht_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaMuschelbucht_OnTransition
	.byte 0

HalunaMuschelbucht_OnTransition:
	setflag FLAG_VISITED_HALUNA_MUSCHELBUCHT
	end

HalunaMuschelbucht_EventScript_TownSign::
	msgbox HalunaMuschelbucht_Text_TownSign, MSGBOX_SIGN
	end

HalunaMuschelbucht_EventScript_LabSign::
	msgbox HalunaMuschelbucht_Text_LabSign, MSGBOX_SIGN
	end

HalunaMuschelbucht_EventScript_Woman::
	msgbox HalunaMuschelbucht_Text_Woman, MSGBOX_NPC
	end

HalunaMuschelbucht_EventScript_Fisherman::
	msgbox HalunaMuschelbucht_Text_Fisherman, MSGBOX_NPC
	end

HalunaMuschelbucht_EventScript_Boy::
	msgbox HalunaMuschelbucht_Text_Boy, MSGBOX_NPC
	end

HalunaMuschelbucht_EventScript_NoPokemonNorth::
	lock
	msgbox HalunaMuschelbucht_Text_NoPokemon, MSGBOX_DEFAULT
	applymovement OBJ_EVENT_ID_PLAYER, HalunaMuschelbucht_Movement_StepDown
	waitmovement 0
	release
	end

HalunaMuschelbucht_EventScript_NoPokemonEast::
	lock
	msgbox HalunaMuschelbucht_Text_NoPokemon, MSGBOX_DEFAULT
	applymovement OBJ_EVENT_ID_PLAYER, HalunaMuschelbucht_Movement_StepLeft
	waitmovement 0
	release
	end

HalunaMuschelbucht_Movement_StepDown:
	walk_down
	step_end

HalunaMuschelbucht_Movement_StepLeft:
	walk_left
	step_end

HalunaMuschelbucht_Text_NoPokemon:
	.string "Draußen laufen überall wilde\\n"
	.string "Pokémon herum! Hol dir erst eins\\l"
	.string "bei Professor Marino im Strand-Labor.$"

HalunaMuschelbucht_Text_TownSign:
	.string "MUSCHELBUCHT\\n"
	.string "“Wo die Wellen jede Reise beginnen.”$"

HalunaMuschelbucht_Text_LabSign:
	.string "STRAND-LABOR\\n"
	.string "Forschung über die Pokémon der Inseln.$"

HalunaMuschelbucht_Text_Woman:
	.string "Riechst du das Meer? Auf der\\n"
	.string "Korallinsel ist jeder Morgen ein\\l"
	.string "kleiner Urlaub.$"

HalunaMuschelbucht_Text_Fisherman:
	.string "Hier am Steg beißen Wishiwashi.\\n"
	.string "Allein sind sie klein, aber im\\l"
	.string "Schwarm … pass bloß auf!$"

HalunaMuschelbucht_Text_Boy:
	.string "Im hohen Gras nördlich vom Dorf\\n"
	.string "laufen die Pokémon ganz offen\\l"
	.string "herum. Manche rennen sogar weg!$"
"""


# --------------------------------------------------------------------------
# Route 1 - von Muschelbucht nach Norden, dann nach Osten Richtung Palmenhain
# --------------------------------------------------------------------------
def route1():
    W, H = 32, 36
    c = Canvas(W, H, 0)
    c.rect(0, 0, W, H, forest)
    # paths and meadows
    c.rect(10, 8, 6, 22, GRASS)       # main path north from Muschelbucht
    c.rect(10, 4, 22, 6, GRASS)       # path east to Palmenhain
    c.rect(3, 3, 7, 7, GRASS)         # meadow north-west
    c.rect(3, 12, 7, 15, GRASS)       # meadow west with the pond
    c.rect(16, 12, 12, 13, GRASS)     # meadow east
    c.rect(24, 10, 4, 2, GRASS)
    # tall grass (overworld Pokemon spawn here)
    c.rect(4, 4, 5, 5, TALL_GRASS)
    c.rect(17, 13, 6, 5, TALL_GRASS)
    c.rect(22, 18, 5, 6, TALL_GRASS)
    c.rect(4, 20, 5, 4, TALL_GRASS)
    c.rect(12, 14, 3, 6, TALL_GRASS)
    c.rect(19, 5, 6, 3, TALL_GRASS)
    # pond (fishing, surfing later)
    patch(c, 3, 13, 6, 6, POND)
    # sandy entrance coming up from the beach
    patch(c, 9, 30, 8, 6, SAND_PATCH, open_bottom=True)
    c.set(16, 29, SIGN)
    border = [[forest(0, 0), forest(1, 0)], [forest(0, 1), forest(1, 1)]]

    obj = [
        npc("OBJ_EVENT_GFX_BUG_CATCHER", 14, 22, "MOVEMENT_TYPE_WANDER_UP_AND_DOWN", 0, 2, "HalunaRoute1_EventScript_BugCatcher"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 5, 24, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 8, 25, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 26, 11, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    bg = [sign(16, 29, "HalunaRoute1_EventScript_Sign")]
    return dict(
        name="HalunaRoute1", id="MAP_HALUNA_ROUTE_1",
        mapsec="MAPSEC_HALUNA_ROUTE_1", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=bg,
        connections=[{"map": "MAP_HALUNA_MUSCHELBUCHT", "offset": 0, "direction": "down"},
                     {"map": "MAP_HALUNA_PALMENHAIN", "offset": -3, "direction": "right"}],
        scripts=ROUTE1_SCRIPTS,
    )


ROUTE1_SCRIPTS = """HalunaRoute1_MapScripts::
	.byte 0

HalunaRoute1_EventScript_Sign::
	msgbox HalunaRoute1_Text_Sign, MSGBOX_SIGN
	end

HalunaRoute1_EventScript_BugCatcher::
	msgbox HalunaRoute1_Text_BugCatcher, MSGBOX_NPC
	end

HalunaRoute1_Text_Sign:
	.string "ROUTE 1\\n"
	.string "Süden: MUSCHELBUCHT\\l"
	.string "Osten: PALMENHAIN$"

HalunaRoute1_Text_BugCatcher:
	.string "Peppeck fliegt weg, sobald es mich\\n"
	.string "sieht. Aber Mangunior rennt direkt\\l"
	.string "auf mich zu!$"
"""


# --------------------------------------------------------------------------
# Palmenhain - Blumendorf im Palmenwald, Hafen fuer Route 2
# --------------------------------------------------------------------------
def palmenhain():
    W, H = 30, 22
    c = Canvas(W, H, 0)
    c.rect(0, 0, W, H, forest)
    c.rect(1, 1, W - 2, 12, GRASS)
    c.rect(0, 7, 1, 6, GRASS)                     # west entrance from Route 1 (y 7-12)
    # buildings along the north
    c.stamp(3, 1, POKECENTER)                     # door (4, 4)
    c.stamp(8, 1, MART)                           # door (9, 4)
    c.stamp(14, 1, HOUSE_SMALL)                   # door (15, 4)
    c.stamp(20, 1, GYM_BUILDING)                  # Arena, door (23, 5)
    # dirt path from the entrance across the village
    patch(c, 1, 8, 20, 3, SAND_PATCH)
    patch(c, 10, 5, 3, 4, SAND_PATCH, open_bottom=True)
    c.set(11, 8, SAND)
    # palm grove: sandy square with palms
    patch(c, 13, 6, 8, 2, SAND_PATCH)
    for x in (13, 15, 18, 20):
        c.set(x, 6, tree(x, 6))
    # flower meadow with tall grass (overworld encounters)
    c.rect(22, 6, 7, 7, FLOWERS)
    c.rect(23, 7, 5, 5, TALL_GRASS)
    c.rect(2, 5, 1, 2, FLOWERS)
    c.rect(7, 5, 1, 2, FLOWERS)
    # beach and harbour (Route 2 starts on the sea to the east)
    for x in range(W):
        c.set(x, 13, SAND_PATCH[0][1])
    c.rect(0, 14, W, 2, SAND)
    c.rect(0, 16, W, 1, SHORE_TOP)
    c.rect(0, 17, W, H - 17, WATER)
    c.stamp(24, 16, DOCK)
    c.set(2, 6, SIGN)
    border = [[forest(0, 0), forest(1, 0)], [forest(0, 1), forest(1, 1)]]

    obj = [
        npc("OBJ_EVENT_GFX_OLD_WOMAN", 21, 9, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, "HalunaPalmenhain_EventScript_OldWoman"),
        npc("OBJ_EVENT_GFX_SAILOR", 25, 15, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaStory_Palmenhain_Sailor"),
        npc("OBJ_EVENT_GFX_TWIN", 16, 7, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 2, 0, "HalunaPalmenhain_EventScript_Girl"),
    ]
    bg = [
        sign(2, 6, "HalunaPalmenhain_EventScript_TownSign"),
        sign(5, 4, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaPalmenhain", id="MAP_HALUNA_PALMENHAIN",
        mapsec="MAPSEC_HALUNA_PALMENHAIN", music="MUS_HALUNA_TOWN", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, bg=bg,
        warps=[door(4, 4, "MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F"),
               door(9, 4, "MAP_HALUNA_PALMENHAIN_MART"),
               door(15, 4, "MAP_HALUNA_PALMENHAIN_HOUSE1"),
               door(23, 5, "MAP_HALUNA_PALMENHAIN_ARENA")],
        connections=[{"map": "MAP_HALUNA_ROUTE_1", "offset": 3, "direction": "left"},
                     {"map": "MAP_HALUNA_ROUTE_2", "offset": 10, "direction": "right"}],
        scripts=PALMENHAIN_SCRIPTS,
    )


PALMENHAIN_SCRIPTS = """HalunaPalmenhain_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPalmenhain_OnTransition
	.byte 0

HalunaPalmenhain_OnTransition:
	setflag FLAG_VISITED_HALUNA_PALMENHAIN
	end

HalunaPalmenhain_EventScript_TownSign::
	msgbox HalunaPalmenhain_Text_TownSign, MSGBOX_SIGN
	end

HalunaPalmenhain_EventScript_OldWoman::
	msgbox HalunaPalmenhain_Text_OldWoman, MSGBOX_NPC
	end

HalunaPalmenhain_EventScript_Sailor::
	msgbox HalunaPalmenhain_Text_Sailor, MSGBOX_NPC
	end

HalunaPalmenhain_EventScript_Girl::
	msgbox HalunaPalmenhain_Text_Girl, MSGBOX_NPC
	end

HalunaPalmenhain_Text_TownSign:
	.string "PALMENHAIN\\n"
	.string "“Wo Blumen und Palmen tanzen.”$"

HalunaPalmenhain_Text_OldWoman:
	.string "In meiner Blumenwiese wohnt ein\\n"
	.string "scheues Curelei. Es flieht, sobald\\l"
	.string "jemand näher kommt.$"

HalunaPalmenhain_Text_Sailor:
	.string "Östlich von hier liegt Route 2.\\n"
	.string "Ohne Surfer kommst du aber nicht\\l"
	.string "bis zur Glutinsel.$"

HalunaPalmenhain_Text_Girl:
	.string "Die Palmen hier sind älter als das\\n"
	.string "ganze Dorf!$"
"""


# --------------------------------------------------------------------------
# Route 2 - Seeroute von Palmenhain nach Osten zur Glutinsel
# --------------------------------------------------------------------------
def route2():
    W, H = 64, 24
    c = Canvas(W, H, WATER)
    for x, y in ((8, 2), (19, 17), (33, 9), (45, 3), (50, 18), (58, 11), (27, 1)):
        c.stamp(x, y, SEA_ROCK)
    sandbank(c, 12, 10, 5)
    sandbank(c, 28, 16, 6)
    sandbank(c, 41, 8, 4)
    sandbank(c, 54, 5, 5)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SWIMMER_M", 22, 8, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute2_EventScript_SwimmerM", elevation=1),
        npc("OBJ_EVENT_GFX_SWIMMER_F", 47, 14, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute2_EventScript_SwimmerF", elevation=1),
    ]
    return dict(
        name="HalunaRoute2", id="MAP_HALUNA_ROUTE_2",
        mapsec="MAPSEC_HALUNA_ROUTE_2", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_PALMENHAIN", "offset": -10, "direction": "left"},
                     {"map": "MAP_HALUNA_ASCHENTAL", "offset": -10, "direction": "right"},
                     {"map": "MAP_HALUNA_ROUTE_11", "offset": 14, "direction": "down"},
                     {"map": "MAP_HALUNA_ROUTE_12", "offset": 50, "direction": "down"}],
        scripts=ROUTE2_SCRIPTS,
    )


ROUTE2_SCRIPTS = """HalunaRoute2_MapScripts::
	.byte 0

HalunaRoute2_EventScript_SwimmerM::
	msgbox HalunaRoute2_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute2_EventScript_SwimmerF::
	msgbox HalunaRoute2_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute2_Text_SwimmerM:
	.string "Siehst du die Rauchwolke im Osten?\\n"
	.string "Das ist der Vulkan der Glutinsel!$"

HalunaRoute2_Text_SwimmerF:
	.string "Wenn das Wasser plötzlich brodelt,\\n"
	.string "ist ein ganzer Schwarm Wishiwashi\\l"
	.string "in der Nähe. Lieber weiterschwimmen!$"
"""


# --------------------------------------------------------------------------
# Korallenriff - Kueste oestlich von Muschelbucht mit Duenengras und Riff
# --------------------------------------------------------------------------
def korallenriff():
    W, H = 34, 22
    c = Canvas(W, H, 0)
    c.rect(0, 0, W, 13, forest)
    c.rect(2, 4, W - 4, 9, GRASS)
    c.rect(26, 1, 5, 4, GRASS)                    # small clearing in the north-east
    # dune grass (overworld encounters)
    c.rect(3, 5, 7, 4, TALL_GRASS)
    c.rect(12, 7, 6, 5, TALL_GRASS)
    c.rect(20, 5, 8, 3, TALL_GRASS)
    c.rect(21, 9, 9, 3, TALL_GRASS)
    c.rect(27, 2, 3, 2, TALL_GRASS)
    # beach continuing from Muschelbucht
    for x in range(1, W - 1):
        c.set(x, 13, SAND_PATCH[0][1])
    c.set(0, 13, forest(0, 13))
    c.set(W - 1, 13, forest(W - 1, 13))
    c.rect(0, 14, W, 2, SAND)
    c.rect(W - 1, 14, 1, 2, forest)
    c.rect(0, 16, W, 1, SHORE_TOP)
    c.rect(0, 17, W, H - 17, WATER)
    # the reef: rocks and sand banks in the shallow water
    for x, y in ((6, 18), (11, 20), (17, 17), (23, 19), (29, 17), (14, 18)):
        c.stamp(x, y, SEA_ROCK)
    sandbank(c, 20, 17, 3)
    sandbank(c, 26, 20, 4)
    for x, y in ((9, 14), (25, 15)):
        c.set(x, y, BOULDER)
    c.set(3, 13, SIGN)
    border = [[forest(0, 0), forest(1, 0)], [forest(0, 1), forest(1, 1)]]

    obj = [
        npc("OBJ_EVENT_GFX_FISHERMAN", 18, 15, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaKorallenriff_EventScript_Fisherman"),
        npc("OBJ_EVENT_GFX_HIKER", 8, 10, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaKorallenriff_EventScript_Hiker"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 15, 14, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 30, 14, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
    ]
    bg = [sign(3, 13, "HalunaKorallenriff_EventScript_Sign")]
    return dict(
        name="HalunaKorallenriff", id="MAP_HALUNA_KORALLENRIFF",
        mapsec="MAPSEC_HALUNA_KORALLENRIFF", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=bg,
        connections=[{"map": "MAP_HALUNA_MUSCHELBUCHT", "offset": 0, "direction": "left"}],
        scripts=KORALLENRIFF_SCRIPTS,
    )


KORALLENRIFF_SCRIPTS = """HalunaKorallenriff_MapScripts::
	.byte 0

HalunaKorallenriff_EventScript_Sign::
	msgbox HalunaKorallenriff_Text_Sign, MSGBOX_SIGN
	end

HalunaKorallenriff_EventScript_Fisherman::
	msgbox HalunaKorallenriff_Text_Fisherman, MSGBOX_NPC
	end

HalunaKorallenriff_EventScript_Hiker::
	msgbox HalunaKorallenriff_Text_Hiker, MSGBOX_NPC
	end

HalunaKorallenriff_Text_Sign:
	.string "KORALLENRIFF\\n"
	.string "Bitte die Korallen nicht betreten!$"

HalunaKorallenriff_Text_Fisherman:
	.string "Zwischen den Riffsteinen leben\\n"
	.string "Corasonn und Mareanie. Mit etwas\\l"
	.string "Glück beißt sogar ein Dhelmise an!$"

HalunaKorallenriff_Text_Hiker:
	.string "Im Dünengras verstecken sich\\n"
	.string "Wimpod. Die rennen weg, bevor man\\l"
	.string "überhaupt hallo sagen kann!$"
"""


# --------------------------------------------------------------------------
# Interiors: existing room layouts with our own warps, people and scripts
# --------------------------------------------------------------------------
def trigger(x, y, script, var="VAR_HALUNA_STORY", value=0):
    return {"type": "trigger", "x": x, "y": y, "elevation": 3, "var": var,
            "var_value": str(value), "script": script}


def door(x, y, dest, warp_id=0):
    return {"x": x, "y": y, "elevation": 0, "dest_map": dest, "dest_warp_id": str(warp_id)}


def interior(name, map_id, src, town, town_warp, mapsec, music, objects, bg=(), links=None, scripts=""):
    """Room built on the layout of map `src`. Warps of `src` that lead outside go to
    (town, town_warp); warps listed in `links` (source dest map -> our map) are kept."""
    with open(path("data", "maps", src, "map.json"), encoding="utf-8") as f:
        s = json.load(f)
    links = links or {}
    warps = []
    outside = None
    for w in s["warp_events"]:
        if w["dest_map"] in links:
            warps.append(door(w["x"], w["y"], links[w["dest_map"]], w["dest_warp_id"]))
        elif outside in (None, w["dest_map"]) and not w["dest_map"].endswith(("_2F", "_1F", "_B1F")):
            outside = w["dest_map"]
            warps.append(door(w["x"], w["y"], town, town_warp))
    return dict(
        name=name, id=map_id, layout_id=s["layout"], mapsec=mapsec, music=music,
        map_type="MAP_TYPE_INDOOR", weather="WEATHER_NONE", show_name=False,
        objects=list(objects), warps=warps, bg=list(bg), connections=[], scripts=scripts,
    )


def nurse_room(prefix, map_id, town, town_warp, mapsec, music, heal, extra_npc, text):
    lid = "LOCALID_" + map_id[4:] + "_NURSE"
    nurse = npc("OBJ_EVENT_GFX_NURSE", 7, 2, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, prefix + "_EventScript_Nurse")
    nurse["local_id"] = lid
    scripts = f"""{prefix}_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, {prefix}_OnTransition
	.byte 0

{prefix}_OnTransition:
	setrespawn {heal}
	end

{prefix}_EventScript_Nurse::
	setvar VAR_0x800B, {lid}
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

{prefix}_EventScript_Npc::
	msgbox {prefix}_Text_Npc, MSGBOX_NPC
	end

{prefix}_Text_Npc:
{text}"""
    other = npc(extra_npc, 4, 5, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, prefix + "_EventScript_Npc")
    return interior(prefix, map_id, "DewfordTown_PokemonCenter_1F", town, town_warp, mapsec, music,
                    [nurse, other], scripts=scripts)


def talk_room(prefix, map_id, src, town, town_warp, mapsec, music, people):
    """people: list of (graphics, x, y, movement, text)"""
    objs, lines = [], [f"{prefix}_MapScripts::\n\t.byte 0\n"]
    for i, (gfx, x, y, move, text) in enumerate(people):
        label = f"{prefix}_EventScript_Npc{i + 1}"
        objs.append(npc(gfx, x, y, move, 1 if "WANDER" in move else 0, 1 if "WANDER" in move else 0, label))
        lines.append(f"{label}::\n\tmsgbox {prefix}_Text_Npc{i + 1}, MSGBOX_NPC\n\tend\n")
        lines.append(f"{prefix}_Text_Npc{i + 1}:\n{text}")
    return interior(prefix, map_id, src, town, town_warp, mapsec, music, objs, scripts="\n".join(lines))


def s(*lines):
    """German text lines -> .string directives (\\n after line 1, \\l after the rest)."""
    out = []
    for i, l in enumerate(lines):
        end = "$" if i == len(lines) - 1 else ("\\n" if i == 0 else "\\l")
        out.append(f'\t.string "{l}{end}"')
    return "\n".join(out) + "\n"


def muschelbucht_interiors():
    town, sec, mus = "MAP_HALUNA_MUSCHELBUCHT", "MAPSEC_HALUNA_MUSCHELBUCHT", "MUS_HALUNA_TOWN"
    house1 = talk_room("HalunaMuschelbucht_Spielerhaus_1F", "MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_1F",
                       "LittlerootTown_BrendansHouse_1F", town, 0, sec, "MUS_LITTLEROOT", [
        ("OBJ_EVENT_GFX_MOM", 2, 6, "MOVEMENT_TYPE_FACE_RIGHT",
         s("Na, Schatz? Der Professor im", "Strand-Labor hat nach dir gefragt.", "Geh doch mal vorbei!")),
    ])
    house1["warps"].append(door(8, 2, "MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F"))
    house2 = interior("HalunaMuschelbucht_Spielerhaus_2F", "MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F",
                      "LittlerootTown_BrendansHouse_2F", town, 0, sec, "MUS_LITTLEROOT", [],
                      bg=[sign(0, 1, "LittlerootTown_BrendansHouse_2F_EventScript_PC", facing="BG_EVENT_PLAYER_FACING_NORTH")],
                      links={"MAP_LITTLEROOT_TOWN_BRENDANS_HOUSE_1F": "MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_1F"},
                      scripts=BEDROOM_SCRIPTS)
    house2["warps"] = [door(7, 1, "MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_1F", 2)]
    neighbour = talk_room("HalunaMuschelbucht_Nachbarhaus", "MAP_HALUNA_MUSCHELBUCHT_NACHBARHAUS",
                          "DewfordTown_House2", town, 1, sec, mus, [
        ("OBJ_EVENT_GFX_WOMAN_3", 6, 5, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Mein Mann fährt jeden Morgen mit", "dem Boot zur Glutinsel. Von dort", "bringt er heiße Quellsteine mit.")),
        ("OBJ_EVENT_GFX_LITTLE_GIRL", 2, 3, "MOVEMENT_TYPE_FACE_DOWN",
         s("Ich will auch mal ein Pokémon!", "Am liebsten ein Pikipek!")),
    ])
    lab = interior("HalunaMuschelbucht_Strandlabor", "MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR",
                   "LittlerootTown_ProfessorBirchsLab", town, 2, sec, "MUS_BIRCH_LAB",
                   [npc("OBJ_EVENT_GFX_PROF_BIRCH", 6, 4, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaMuschelbucht_Strandlabor_EventScript_Professor"),
                    npc("OBJ_EVENT_GFX_SCIENTIST_2", 9, 8, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaMuschelbucht_Strandlabor_EventScript_Aide"),
                    npc("OBJ_EVENT_GFX_WALLY", 4, 5, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, "HalunaMuschelbucht_Strandlabor_EventScript_Rival")],
                   scripts=LAB_SCRIPTS)
    pc = nurse_room("HalunaMuschelbucht_PokemonCenter_1F", "MAP_HALUNA_MUSCHELBUCHT_POKEMON_CENTER_1F",
                    town, 3, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_MUSCHELBUCHT", "OBJ_EVENT_GFX_FAT_MAN",
                    s("Ich warte hier auf die Fähre nach", "Palmenhain. Oder war es die Fähre", "zurück? Ich bin ganz verwirrt."))
    return [house1, house2, neighbour, lab, pc]


def palmenhain_interiors():
    town, sec, mus = "MAP_HALUNA_PALMENHAIN", "MAPSEC_HALUNA_PALMENHAIN", "MUS_HALUNA_TOWN"
    pc = nurse_room("HalunaPalmenhain_PokemonCenter_1F", "MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_PALMENHAIN", "OBJ_EVENT_GFX_GIRL_3",
                    s("Meine Pokémon lieben die Blumen", "hier. Sie riechen nach Sommer!"))
    mart = interior("HalunaPalmenhain_Mart", "MAP_HALUNA_PALMENHAIN_MART", "OldaleTown_Mart", town, 1, sec, "MUS_POKE_MART",
                    [npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 1, 3, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, "HalunaPalmenhain_Mart_EventScript_Clerk"),
                     npc("OBJ_EVENT_GFX_BOY_1", 9, 4, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaPalmenhain_Mart_EventScript_Boy")],
                    scripts=MART_SCRIPTS)
    h1 = talk_room("HalunaPalmenhain_House1", "MAP_HALUNA_PALMENHAIN_HOUSE1", "DewfordTown_House1", town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_OLD_MAN", 3, 3, "MOVEMENT_TYPE_FACE_DOWN",
         s("Früher gab es auf der Korallinsel", "nur Palmen und Muscheln. Heute gibt", "es sogar einen Mart!")),
        ("OBJ_EVENT_GFX_WOMAN_2", 6, 3, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Mein Opa erzählt jeden Tag", "dieselbe Geschichte.")),
    ])
    return [pc, mart, h1, palmenhain_arena()]


# Erweiterte Starterwahl: erst die Region, dann eines von drei Pokemon
STARTER_GROUPS = [
    ("ALOLA", [("ROWLET", "BAUZ"), ("LITTEN", "FLAMIAU"), ("POPPLIO", "ROBBALL")]),
    ("KANTO", [("BULBASAUR", "BISASAM"), ("CHARMANDER", "GLUMANDA"), ("SQUIRTLE", "SCHIGGY")]),
    ("JOHTO", [("CHIKORITA", "ENDIVIE"), ("CYNDAQUIL", "FEURIGEL"), ("TOTODILE", "KARNIMANI")]),
    ("HOENN", [("TREECKO", "GECKARBOR"), ("TORCHIC", "FLEMMLI"), ("MUDKIP", "HYDROPI")]),
    ("SINNOH", [("TURTWIG", "CHELAST"), ("CHIMCHAR", "PANFLAM"), ("PIPLUP", "PLINFA")]),
    ("EINALL", [("SNIVY", "SERPIFEU"), ("TEPIG", "FLOINK"), ("OSHAWOTT", "OTTARO")]),
    ("KALOS", [("CHESPIN", "IGAMARO"), ("FENNEKIN", "FYNX"), ("FROAKIE", "FROXY")]),
    ("GALAR", [("GROOKEY", "CHIMPEP"), ("SCORBUNNY", "HOPPLO"), ("SOBBLE", "MEMMEON")]),
    ("PALDEA", [("SPRIGATITO", "FELORI"), ("FUECOCO", "KROKEL"), ("QUAXLY", "KWAKS")]),
    ("PARTNER", [("PIKACHU", "PIKACHU"), ("EEVEE", "EVOLI"), ("VULPIX_ALOLA", "ALOLA-VULPIX")]),
]


def _starter_scripts():
    P = "HalunaMuschelbucht_Strandlabor"
    out = [f"{P}_EventScript_ChooseStarter::",
           f"\tmessage {P}_Text_WhichRegion",
           "\twaitmessage",
           "\tdynmultichoice 0, 0, TRUE, 5, 0, DYN_MULTICHOICE_CB_NONE, "
           + ", ".join(f"{P}_Text_Region{i}" for i in range(len(STARTER_GROUPS))),
           "\tswitch VAR_RESULT"]
    out += [f"\tcase {i}, {P}_EventScript_Region{i}" for i in range(len(STARTER_GROUPS))]
    out += [f"\tgoto {P}_EventScript_ChooseStarter", ""]
    for i, (region, mons) in enumerate(STARTER_GROUPS):
        out += [f"{P}_EventScript_Region{i}::",
                f"\tmessage {P}_Text_Which",
                "\twaitmessage",
                "\tdynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, "
                + ", ".join(f"{P}_Text_Mon{i}_{j}" for j in range(3)),
                "\tswitch VAR_RESULT"]
        out += [f"\tcase {j}, {P}_EventScript_Give{i}_{j}" for j in range(3)]
        out += [f"\tgoto {P}_EventScript_ChooseStarter", ""]
        for j, (species, _) in enumerate(mons):
            out += [f"{P}_EventScript_Give{i}_{j}::",
                    f"\tgivemon SPECIES_{species}, 5",
                    f"\tsetvar VAR_HALUNA_STARTER, {j}",
                    f"\tgoto {P}_EventScript_ReceivedStarter", ""]
    out += [f"{P}_Text_WhichRegion:", '\t.string "Aus welcher Region soll dein\\n"',
            '\t.string "Partner stammen?$"', ""]
    for i, (region, mons) in enumerate(STARTER_GROUPS):
        out += [f"{P}_Text_Region{i}:", f'\t.string "{region}$"', ""]
        for j, (_, name) in enumerate(mons):
            out += [f"{P}_Text_Mon{i}_{j}:", f'\t.string "{name}$"', ""]
    return "\n".join(out) + "\n"


STARTER_SCRIPTS = _starter_scripts()


# A new game starts in bed (1,4): the player wakes up and hops out of bed once.
BEDROOM_SCRIPTS = """HalunaMuschelbucht_Spielerhaus_2F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaMuschelbucht_Spielerhaus_2F_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HalunaMuschelbucht_Spielerhaus_2F_OnFrame
	.byte 0

HalunaMuschelbucht_Spielerhaus_2F_OnTransition:
	goto_if_set FLAG_HALUNA_WOKE_UP, HalunaMuschelbucht_Spielerhaus_2F_EventScript_Awake
	setvar VAR_TEMP_1, 1
HalunaMuschelbucht_Spielerhaus_2F_EventScript_Awake::
	end

HalunaMuschelbucht_Spielerhaus_2F_OnFrame:
	map_script_2 VAR_TEMP_1, 1, HalunaMuschelbucht_Spielerhaus_2F_EventScript_WakeUp
	.2byte 0

HalunaMuschelbucht_Spielerhaus_2F_EventScript_WakeUp::
	lockall
	delay 40
	applymovement LOCALID_PLAYER, HalunaMuschelbucht_Spielerhaus_2F_Movement_Stretch
	waitmovement 0
	msgbox HalunaMuschelbucht_Spielerhaus_2F_Text_WakeUp, MSGBOX_DEFAULT
	closemessage
	playse SE_LEDGE
	applymovement LOCALID_PLAYER, HalunaMuschelbucht_Spielerhaus_2F_Movement_OutOfBed
	waitmovement 0
	msgbox HalunaMuschelbucht_Spielerhaus_2F_Text_Today, MSGBOX_DEFAULT
	setflag FLAG_HALUNA_WOKE_UP
	setvar VAR_TEMP_1, 0
	releaseall
	end

HalunaMuschelbucht_Spielerhaus_2F_Movement_Stretch:
	face_left
	delay_16
	face_right
	delay_16
	face_down
	delay_8
	step_end

HalunaMuschelbucht_Spielerhaus_2F_Movement_OutOfBed:
	jump_right
	face_down
	step_end

HalunaMuschelbucht_Spielerhaus_2F_Text_WakeUp:
	.string "Gääähn…\\p"
	.string "Die Sonne scheint schon ins Zimmer.\\n"
	.string "Zeit aufzustehen!$"

HalunaMuschelbucht_Spielerhaus_2F_Text_Today:
	.string "Heute ist der große Tag!\\p"
	.string "Professor Marino wartet im\\n"
	.string "Strandlabor auf mich.$"
"""


LAB_SCRIPTS = """HalunaMuschelbucht_Strandlabor_MapScripts::
	.byte 0

HalunaMuschelbucht_Strandlabor_EventScript_Professor::
	lock
	faceplayer
	goto_if_set FLAG_HALUNA_RECEIVED_STARTER, HalunaMuschelbucht_Strandlabor_EventScript_ProfessorAfter
	msgbox HalunaMuschelbucht_Strandlabor_Text_Intro, MSGBOX_DEFAULT
"""+STARTER_SCRIPTS+"""HalunaMuschelbucht_Strandlabor_EventScript_ReceivedStarter::
	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaMuschelbucht_Strandlabor_Text_Received, MSGBOX_DEFAULT
	waitfanfare
	setflag FLAG_HALUNA_RECEIVED_STARTER
	setflag FLAG_SYS_POKEMON_GET
	setflag FLAG_SYS_POKEDEX_GET
	setflag FLAG_ADVENTURE_STARTED
	setflag FLAG_SYS_B_DASH
	setvar VAR_HALUNA_STORY, 1
	msgbox HalunaMuschelbucht_Strandlabor_Text_Gifts, MSGBOX_DEFAULT
	special EnableNationalPokedex
	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaMuschelbucht_Strandlabor_Text_NationalDex, MSGBOX_DEFAULT
	waitfanfare
	setflag FLAG_HALUNA_DEXNAV_GET
	setflag FLAG_HALUNA_DEXNAV_DETECTOR
	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaMuschelbucht_Strandlabor_Text_DexNav, MSGBOX_DEFAULT
	waitfanfare
	giveitem ITEM_POKE_BALL, 5
	msgbox HalunaMuschelbucht_Strandlabor_Text_QuickBalls, MSGBOX_DEFAULT
	giveitem ITEM_QUICK_BALL, 20
	msgbox HalunaMuschelbucht_Strandlabor_Text_PokeVial, MSGBOX_DEFAULT
	setvar VAR_HALUNA_VIAL_CHARGES, POKE_VIAL_CHARGES
	giveitem ITEM_POKE_VIAL
	msgbox HalunaMuschelbucht_Strandlabor_Text_ShinyCharm, MSGBOX_DEFAULT
	giveitem ITEM_SHINY_CHARM
	msgbox HalunaMuschelbucht_Strandlabor_Text_GoodLuck, MSGBOX_DEFAULT
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalBattle
	end

@ Jonah takes the Alola starter with the type advantage and battles right away.
@ An early-rival battle: losing does not black out.
HalunaMuschelbucht_Strandlabor_EventScript_RivalBattle::
	msgbox HalunaMuschelbucht_Strandlabor_Text_RivalChallenge, MSGBOX_DEFAULT
	switch VAR_HALUNA_STARTER
	case 0, HalunaMuschelbucht_Strandlabor_EventScript_RivalFire
	case 1, HalunaMuschelbucht_Strandlabor_EventScript_RivalWater
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalGrass

HalunaMuschelbucht_Strandlabor_EventScript_RivalFire::
	trainerbattle_earlyrival TRAINER_BRENDAN_ROUTE_103_TORCHIC, 1, HalunaMuschelbucht_Strandlabor_Text_RivalDefeat, HalunaMuschelbucht_Strandlabor_Text_RivalVictory
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalAfterBattle

HalunaMuschelbucht_Strandlabor_EventScript_RivalWater::
	trainerbattle_earlyrival TRAINER_BRENDAN_ROUTE_103_MUDKIP, 1, HalunaMuschelbucht_Strandlabor_Text_RivalDefeat, HalunaMuschelbucht_Strandlabor_Text_RivalVictory
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalAfterBattle

HalunaMuschelbucht_Strandlabor_EventScript_RivalGrass::
	trainerbattle_earlyrival TRAINER_BRENDAN_ROUTE_103_TREECKO, 1, HalunaMuschelbucht_Strandlabor_Text_RivalDefeat, HalunaMuschelbucht_Strandlabor_Text_RivalVictory
	goto HalunaMuschelbucht_Strandlabor_EventScript_RivalAfterBattle

HalunaMuschelbucht_Strandlabor_EventScript_RivalAfterBattle::
	msgbox HalunaMuschelbucht_Strandlabor_Text_RivalAfter, MSGBOX_DEFAULT
	setvar VAR_HALUNA_STORY, 2
	release
	end

HalunaMuschelbucht_Strandlabor_EventScript_Rival::
	lock
	faceplayer
	goto_if_set FLAG_HALUNA_RECEIVED_STARTER, HalunaMuschelbucht_Strandlabor_EventScript_RivalLater
	msgbox HalunaMuschelbucht_Strandlabor_Text_RivalWaiting, MSGBOX_DEFAULT
	release
	end

HalunaMuschelbucht_Strandlabor_EventScript_RivalLater::
	msgbox HalunaMuschelbucht_Strandlabor_Text_RivalLater, MSGBOX_DEFAULT
	release
	end

HalunaMuschelbucht_Strandlabor_EventScript_ProfessorAfter::
	msgbox HalunaMuschelbucht_Strandlabor_Text_After, MSGBOX_DEFAULT
	release
	end

HalunaMuschelbucht_Strandlabor_EventScript_Aide::
	msgbox HalunaMuschelbucht_Strandlabor_Text_Aide, MSGBOX_NPC
	end

HalunaMuschelbucht_Strandlabor_Text_Intro:
	.string "Ah, da bist du ja! Ich bin Professor\\n"
	.string "Marino und erforsche die Pokémon\\l"
	.string "des Haluna-Archipels.\\p"
	.string "Jede Reise auf den fünf Inseln\\n"
	.string "beginnt mit einem Partner.\\l"
	.string "Such dir einen aus!$"

HalunaMuschelbucht_Strandlabor_Text_Which:
	.string "Welches Pokémon wählst du?$"

HalunaMuschelbucht_Strandlabor_Text_Received:
	.string "{PLAYER} hat ein Pokémon erhalten!$"

HalunaMuschelbucht_Strandlabor_Text_Gifts:
	.string "Nimm auch diesen POKéDEX und ein\\n"
	.string "paar POKéBÄLLE mit. Damit kannst du\\l"
	.string "die wilden Pokémon fangen!$"

HalunaMuschelbucht_Strandlabor_Text_NationalDex:
	.string "Ich habe deinen POKéDEX gleich auf\\n"
	.string "den NATIONALEN MODUS gestellt.\\p"
	.string "Auf Haluna leben Pokémon aus allen\\n"
	.string "Regionen der Welt!$"

HalunaMuschelbucht_Strandlabor_Text_DexNav:
	.string "{PLAYER} hat den DEXNAV erhalten!\\p"
	.string "Mit dem DEXNAV im Menü siehst du,\\n"
	.string "welche Pokémon hier leben.\\p"
	.string "Wähle eins aus und drücke R, dann\\n"
	.string "spürst du es im hohen Gras auf!$"

HalunaMuschelbucht_Strandlabor_Text_QuickBalls:
	.string "Und weil die Pokémon auf Haluna\\n"
	.string "so flink sind, bekommst du noch\\l"
	.string "20 FLOTTBÄLLE dazu!\\p"
	.string "Wirf sie gleich zu Beginn eines\\n"
	.string "Kampfes, dann wirken sie am besten!$"

HalunaMuschelbucht_Strandlabor_Text_PokeVial:
	.string "Diese POKé-PHIOLE heilt dein ganzes\\n"
	.string "Team, wo immer du bist!\\p"
	.string "Sie hat drei Ladungen. In jedem\\n"
	.string "POKéMON-CENTER füllt sie sich wieder.$"

HalunaMuschelbucht_Strandlabor_Text_ShinyCharm:
	.string "Und das hier ist der SCHILLERPIN.\\p"
	.string "Mit ihm triffst du öfter auf\\n"
	.string "schillernde Pokémon. Pass gut\\l"
	.string "darauf auf!$"

HalunaMuschelbucht_Strandlabor_Text_GoodLuck:
	.string "Die Pokémon laufen hier frei herum.\\n"
	.string "Manche fliehen, andere greifen an.\\p"
	.string "Geh über Route 1 nach Palmenhain.\\n"
	.string "Viel Glück, {PLAYER}!$"

HalunaMuschelbucht_Strandlabor_Text_After:
	.string "Wie geht es deinem Partner?\\n"
	.string "Erkunde ruhig die ganze Korallinsel!$"

HalunaMuschelbucht_Strandlabor_Text_RivalWaiting:
	.string "JONAH: Hey, {PLAYER}! Ich bin auch\\n"
	.string "hier, um mein erstes Pokémon zu\\l"
	.string "holen. Du darfst zuerst wählen!$"

HalunaMuschelbucht_Strandlabor_Text_RivalChallenge:
	.string "JONAH: Super Wahl, {PLAYER}!\\p"
	.string "Dann nehme ich eins von Professor\\n"
	.string "Marinos Alola-Pokémon. Und zwar\\l"
	.string "das, das gegen deins gut ist!\\p"
	.string "Lass uns gleich testen, wer der\\n"
	.string "bessere Trainer ist!$"

HalunaMuschelbucht_Strandlabor_Text_RivalDefeat:
	.string "Wow, du bist ja echt gut!$"

HalunaMuschelbucht_Strandlabor_Text_RivalVictory:
	.string "Ha! Diesmal habe ich gewonnen!$"

HalunaMuschelbucht_Strandlabor_Text_RivalAfter:
	.string "JONAH: Das war ein toller erster\\n"
	.string "Kampf!\\p"
	.string "Ich will alle Inseln bereisen und\\n"
	.string "die Gipfelliga besiegen.\\l"
	.string "Wir sehen uns unterwegs, {PLAYER}!$"

HalunaMuschelbucht_Strandlabor_Text_RivalLater:
	.string "JONAH: Ich trainiere noch ein\\n"
	.string "bisschen hier im Labor. Geh ruhig\\l"
	.string "schon vor!$"

HalunaMuschelbucht_Strandlabor_Text_Aide:
	.string "Auf diesen Inseln laufen wilde\\n"
	.string "Pokémon frei herum. Man sieht sie,\\l"
	.string "bevor man kämpft!$"
"""



# Shop inventories: basic goods grow with the journey, plus a local speciality
# (the evolution stone of the island and goods that fit the place).
SHOP_ITEMS = {
    "HalunaPalmenhain_Mart": ["POKE_BALL", "NET_BALL", "POTION", "ANTIDOTE", "PARALYZE_HEAL", "AWAKENING",
                              "REPEL", "ESCAPE_ROPE", "WATER_STONE"],
    "HalunaAschental_Mart": ["POKE_BALL", "GREAT_BALL", "HEAL_BALL", "POTION", "SUPER_POTION", "ANTIDOTE",
                             "BURN_HEAL", "PARALYZE_HEAL", "AWAKENING", "REPEL", "X_ATTACK", "X_DEFENSE"],
    "HalunaThermalstadt_Mart": ["POKE_BALL", "GREAT_BALL", "SUPER_POTION", "BURN_HEAL", "ICE_HEAL",
                                "PARALYZE_HEAL", "AWAKENING", "ESCAPE_ROPE", "SUPER_REPEL", "LAVA_COOKIE",
                                "X_SP_ATK", "FIRE_STONE"],
    "HalunaFallhoehe_Mart": ["POKE_BALL", "GREAT_BALL", "NET_BALL", "QUICK_BALL", "SUPER_POTION", "ANTIDOTE",
                             "PARALYZE_HEAL", "AWAKENING", "ESCAPE_ROPE", "SUPER_REPEL", "X_SPEED", "LEAF_STONE"],
    "HalunaDuenenposten_Mart": ["GREAT_BALL", "ULTRA_BALL", "DUSK_BALL", "SUPER_POTION", "HYPER_POTION",
                                "FULL_HEAL", "REVIVE", "ESCAPE_ROPE", "SUPER_REPEL", "ETHER", "SUN_STONE",
                                "THUNDER_STONE"],
    "HalunaSternhafen_Mart": ["GREAT_BALL", "ULTRA_BALL", "NET_BALL", "DIVE_BALL", "LUXURY_BALL",
                              "HYPER_POTION", "FULL_HEAL", "REVIVE", "MAX_REPEL", "ETHER", "MOON_STONE"],
    "HalunaBluetenhain_Mart": ["GREAT_BALL", "ULTRA_BALL", "NEST_BALL", "HEAL_BALL", "SUPER_POTION",
                               "HYPER_POTION", "FULL_HEAL", "REVIVE", "SUPER_REPEL", "SHINY_STONE"],
    "HalunaGipfelliga_Halle": ["ULTRA_BALL", "QUICK_BALL", "HYPER_POTION", "MAX_POTION", "FULL_RESTORE",
                               "FULL_HEAL", "REVIVE", "MAX_REVIVE", "ELIXIR", "MAX_REPEL"],
    "HalunaSternenatoll_Mart": ["ULTRA_BALL", "DUSK_BALL", "QUICK_BALL", "TIMER_BALL", "FULL_RESTORE",
                                "MAX_REVIVE", "MAX_REPEL", "RARE_CANDY", "PP_UP", "HP_UP", "PROTEIN",
                                "CALCIUM", "DAWN_STONE", "ICE_STONE", "DRAGON_SCALE"],
}

def mart_scripts(prefix, items, text):
    items = SHOP_ITEMS.get(prefix, items)
    lines = "\n".join(f"\t.2byte ITEM_{i}" for i in items)
    return f"""{prefix}_MapScripts::
	.byte 0

{prefix}_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart {prefix}_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
{prefix}_Items:
{lines}
	pokemartlistend

{prefix}_EventScript_Npc::
	msgbox {prefix}_Text_Npc, MSGBOX_NPC
	end

{prefix}_Text_Npc:
{text}"""


def aschental_interiors():
    town, sec, mus = "MAP_HALUNA_ASCHENTAL", "MAPSEC_HALUNA_ASCHENTAL", "MUS_FALLARBOR"
    pc = nurse_room("HalunaAschental_PokemonCenter_1F", "MAP_HALUNA_ASCHENTAL_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_ASCHENTAL", "OBJ_EVENT_GFX_HIKER",
                    s("Die heißen Quellen in Thermalstadt", "heilen angeblich jede Müdigkeit.", "Ich glaube eher an Schwester Joy!"))
    P = "HalunaAschental_Mart"
    mart = interior(P, "MAP_HALUNA_ASCHENTAL_MART", "FallarborTown_Mart", town, 1, sec, "MUS_POKE_MART",
                    [npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 1, 3, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, P + "_EventScript_Clerk"),
                     npc("OBJ_EVENT_GFX_WOMAN_5", 7, 5, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, P + "_EventScript_Npc")],
                    scripts=mart_scripts(P, ["POKE_BALL", "GREAT_BALL", "POTION", "SUPER_POTION", "ANTIDOTE",
                                             "BURN_HEAL", "PARALYZE_HEAL", "AWAKENING", "REPEL"],
                                         s("Gegen die Feuer-Pokémon am Vulkan", "brauchst du Feuerheiler.")))
    h1 = talk_room("HalunaAschental_House1", "MAP_HALUNA_ASCHENTAL_HOUSE1", "FallarborTown_MoveRelearnersHouse",
                   town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_WOMAN_4", 3, 3, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Jeden Morgen fege ich die Asche", "vom Fensterbrett. Jeden Abend", "liegt sie wieder da.")),
    ])
    h2 = talk_room("HalunaAschental_House2", "MAP_HALUNA_ASCHENTAL_HOUSE2", "FallarborTown_CozmosHouse",
                   town, 3, sec, mus, [
        ("OBJ_EVENT_GFX_SCIENTIST_1", 4, 4, "MOVEMENT_TYPE_FACE_DOWN",
         s("Ich messe die Beben des Vulkans.", "Seit ein paar Tagen grollt er", "lauter als sonst ...")),
        ("OBJ_EVENT_GFX_LITTLE_BOY", 6, 6, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Papa sagt, im Glutkrater wohnt", "ein riesiges Turtonator!")),
    ])
    return [pc, mart, h1, h2, aschental_arena()]


MART_SCRIPTS = """HalunaPalmenhain_Mart_MapScripts::
	.byte 0

HalunaPalmenhain_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HalunaPalmenhain_Mart_Items
	msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaPalmenhain_Mart_Items:
""" + "".join(f"\t.2byte ITEM_{x}\n" for x in SHOP_ITEMS["HalunaPalmenhain_Mart"]) + """	pokemartlistend

HalunaPalmenhain_Mart_EventScript_Boy::
	msgbox HalunaPalmenhain_Mart_Text_Boy, MSGBOX_NPC
	end

HalunaPalmenhain_Mart_Text_Boy:
	.string "Mit Schutz-Spray kommst du an den\\n"
	.string "Pokémon im Gras einfach vorbei.$"
"""


# --------------------------------------------------------------------------
# Aschental - Dorf am Fuss des Vulkans auf der Glutinsel
# --------------------------------------------------------------------------
def aschental():
    W, H = 30, 24
    c = Canvas(W, H, ASH)
    c.rect(0, 0, W, 1, ASH_CLIFF_TOP)
    c.rect(0, 1, W, 2, ASH_CLIFF)                # the volcano slope in the north
    c.rect(0, 3, 2, 11, ash_forest)
    c.rect(W - 2, 3, 2, 5, ash_forest)
    c.rect(W - 2, 11, 2, 3, ash_forest)
    # ash road from the harbour side to Route 3 in the east (y 8-10)
    patch(c, -1, 8, W + 2, 3, ASH_PATH)
    patch(c, 14, 11, 3, 3, ASH_PATH, open_bottom=True)
    # buildings
    c.stamp(3, 4, ASH_PC)                       # door (4, 7)
    c.stamp(8, 4, ASH_MART)                     # door (9, 7)
    c.stamp(17, 4, ASH_HOUSE)                   # door (18, 7)
    c.stamp(22, 3, ASH_HOUSE_CHIMNEY)           # door (23, 7)
    c.stamp(12, 2, ASH_ARENA)                   # Arena in front of the slope, door (14, 6)
    c.set(12, 7, SIGN)
    # black sand beach and the sea (Route 2 arrives from the west)
    c.rect(0, 14, W, 2, SAND)
    c.rect(0, 16, W, 1, SHORE_TOP)
    c.rect(0, 17, W, H - 17, WATER)
    for x, y in ((9, 15), (23, 14)):
        c.set(x, y, BOULDER)                   # Dewford's dock tiles do not exist in this tileset
    border = [[ASH_CLIFF, ASH_CLIFF], [ASH_CLIFF, ASH_CLIFF]]

    obj = [
        npc("OBJ_EVENT_GFX_OLD_MAN", 11, 11, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaAschental_EventScript_OldMan"),
        npc("OBJ_EVENT_GFX_HIKER", 20, 9, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 2, 0, "HalunaAschental_EventScript_Hiker"),
        npc("OBJ_EVENT_GFX_SAILOR", 15, 15, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaAschental_EventScript_Sailor"),
    ]
    bg = [
        sign(12, 7, "HalunaAschental_EventScript_TownSign"),
        sign(5, 7, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
        sign(10, 7, "Common_EventScript_ShowPokemartSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaAschental", id="MAP_HALUNA_ASCHENTAL",
        mapsec="MAPSEC_HALUNA_ASCHENTAL", music="MUS_FALLARBOR", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Fallarbor", canvas=c, border=border, weather="WEATHER_VOLCANIC_ASH",
        objects=obj, bg=bg,
        warps=[door(4, 7, "MAP_HALUNA_ASCHENTAL_POKEMON_CENTER_1F"),
               door(9, 7, "MAP_HALUNA_ASCHENTAL_MART"),
               door(18, 7, "MAP_HALUNA_ASCHENTAL_HOUSE1"),
               door(23, 7, "MAP_HALUNA_ASCHENTAL_HOUSE2"),
               door(14, 6, "MAP_HALUNA_ASCHENTAL_ARENA")],
        connections=[{"map": "MAP_HALUNA_ROUTE_2", "offset": 10, "direction": "left"},
                     {"map": "MAP_HALUNA_ROUTE_3", "offset": 0, "direction": "right"}],
        scripts=ASCHENTAL_SCRIPTS,
    )


ASCHENTAL_SCRIPTS = """HalunaAschental_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaAschental_OnTransition
	.byte 0

HalunaAschental_OnTransition:
	setflag FLAG_VISITED_HALUNA_ASCHENTAL
	end

HalunaAschental_EventScript_TownSign::
	msgbox HalunaAschental_Text_TownSign, MSGBOX_SIGN
	end

HalunaAschental_EventScript_OldMan::
	msgbox HalunaAschental_Text_OldMan, MSGBOX_NPC
	end

HalunaAschental_EventScript_Hiker::
	msgbox HalunaAschental_Text_Hiker, MSGBOX_NPC
	end

HalunaAschental_EventScript_Sailor::
	msgbox HalunaAschental_Text_Sailor, MSGBOX_NPC
	end

HalunaAschental_Text_TownSign:
	.string "ASCHENTAL\\n"
	.string "“Am Fuß des grollenden Berges.”$"

HalunaAschental_Text_OldMan:
	.string "Der Vulkan spuckt jeden Tag ein\\n"
	.string "bisschen Asche. Unsere Dächer sind\\l"
	.string "deshalb alle aus Stroh!$"

HalunaAschental_Text_Hiker:
	.string "Östlich von hier führt Route 3 an\\n"
	.string "den Glutkrater vorbei bis nach\\l"
	.string "Thermalstadt. Pass auf Salandit auf!$"

HalunaAschental_Text_Sailor:
	.string "Mit dem Boot sind es nur ein paar\\n"
	.string "Stunden bis Palmenhain.$"
"""


# --------------------------------------------------------------------------
# Route 3 - Ascheroute von Aschental nach Thermalstadt, Aufgang zum Glutkrater
# --------------------------------------------------------------------------
def route3():
    W, H = 48, 24
    c = Canvas(W, H, ASH)
    c.rect(0, 0, W, 1, ASH_CLIFF_TOP)
    c.rect(0, 1, W, 2, ASH_CLIFF)
    c.rect(20, 0, 4, 3, ASH)                     # pass up to the Glutkrater (north)
    c.rect(0, 3, W, 5, ash_forest)
    c.rect(0, 18, W, 6, ash_forest)
    c.rect(0, 11, 10, 7, ash_forest)
    c.rect(38, 3, 10, 9, ash_forest)
    c.rect(18, 3, 8, 5, ASH)                     # clearing below the crater pass
    c.rect(26, 15, 12, 3, ASH)
    c.rect(10, 11, 28, 7, ASH)
    # ash grass (overworld encounters)
    for x0, y0, w, h in ((11, 12, 7, 5), (24, 13, 6, 4), (31, 11, 6, 6), (19, 4, 6, 3), (3, 3, 0, 0)):
        c.rect(x0, y0, w, h, ASH_GRASS)
    # the road: west exit (y 8-10) -> east, bend south at x 20-22, east exit (y 12-14)
    road = cells_rect(0, 8, 23, 3) | cells_rect(20, 8, 3, 7) | cells_rect(20, 12, W - 20, 3) | cells_rect(20, 3, 3, 5)
    autotile(c, road, ASH_PATH)
    c.rect(20, 0, 3, 3, ASH)
    c.set(23, 8, SIGN)
    for x, y in ((14, 9), (36, 9), (28, 10)):
        c.set(x, y, BOULDER)
    border = [[ash_forest(0, 0), ash_forest(1, 0)], [ash_forest(0, 1), ash_forest(1, 1)]]

    obj = [
        npc("OBJ_EVENT_GFX_HIKER", 27, 13, "MOVEMENT_TYPE_WANDER_AROUND", 2, 1, "HalunaRoute3_EventScript_Hiker"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 17, 11, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 33, 17, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 24, 5, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    bg = [sign(23, 8, "HalunaRoute3_EventScript_Sign")]
    return dict(
        name="HalunaRoute3", id="MAP_HALUNA_ROUTE_3",
        mapsec="MAPSEC_HALUNA_ROUTE_3", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Fallarbor", canvas=c, border=border, weather="WEATHER_VOLCANIC_ASH",
        objects=obj, warps=[], bg=bg,
        connections=[{"map": "MAP_HALUNA_ASCHENTAL", "offset": 0, "direction": "left"},
                     {"map": "MAP_HALUNA_GLUTKRATER", "offset": 0, "direction": "up"},
                     {"map": "MAP_HALUNA_THERMALSTADT", "offset": 0, "direction": "right"}],
        scripts=ROUTE3_SCRIPTS,
    )


ROUTE3_SCRIPTS = """HalunaRoute3_MapScripts::
	.byte 0

HalunaRoute3_EventScript_Sign::
	msgbox HalunaRoute3_Text_Sign, MSGBOX_SIGN
	end

HalunaRoute3_EventScript_Hiker::
	msgbox HalunaRoute3_Text_Hiker, MSGBOX_NPC
	end

HalunaRoute3_Text_Sign:
	.string "ROUTE 3\\n"
	.string "Norden: GLUTKRATER\\l"
	.string "Osten: THERMALSTADT$"

HalunaRoute3_Text_Hiker:
	.string "Im Aschegras laufen Pampuli herum.\\n"
	.string "Die rennen direkt auf dich zu,\\l"
	.string "wenn sie dich sehen!$"
"""


# --------------------------------------------------------------------------
# Glutkrater - Vulkankrater mit Lavasee noerdlich von Route 3
# --------------------------------------------------------------------------
def glutkrater():
    W, H = 32, 30
    cave_floor = {0x308, 0x310}
    walls = learn_walls(["LAYOUT_FIERY_PATH", "LAYOUT_MAGMA_HIDEOUT_1F", "LAYOUT_MAGMA_HIDEOUT_2F_1R",
                         "LAYOUT_MAGMA_HIDEOUT_4F", "LAYOUT_MT_CHIMNEY"], cave_floor | {0x3A2, 0x2BD, 0x333})
    FLOOR = typ(0x308)
    LAVA = (blk(0x2BD, 1, 0), blk(0x333, 1, 0))  # molten lava (two looks)
    ROCK = typ(0x271)
    floor, lava = set(), set()
    cx, cy = 16, 12
    for y in range(H):
        for x in range(W):
            outer = ((x - cx) / 13.0) ** 2 + ((y - cy) / 9.5) ** 2
            lake = ((x - cx) / 5.5) ** 2 + ((y - cy) / 3.6) ** 2
            ring = ((x - cx) / 7.0) ** 2 + ((y - cy) / 5.0) ** 2
            if lake < 1:
                lava.add((x, y))
            elif outer < 1 and ring >= 1:
                floor.add((x, y))
    floor |= cells_rect(20, 20, 3, H - 20)       # path down to Route 3
    floor |= cells_rect(3, 4, 4, 4) | cells_rect(26, 16, 4, 4)
    c = Canvas(W, H, ROCK)
    wall_autotile(c, floor | lava, walls, ROCK)
    for (x, y) in floor:
        c.set(x, y, FLOOR)
    for (x, y) in lava:
        c.set(x, y, LAVA[(x * 3 + y * 5) % 7 == 0])
    border = [[ROCK, ROCK], [ROCK, ROCK]]

    obj = [
        npc("OBJ_EVENT_GFX_HIKER", 7, 15, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaGlutkrater_EventScript_Hiker"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 5, 6, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 27, 17, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 24, 5, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    return dict(
        name="HalunaGlutkrater", id="MAP_HALUNA_GLUTKRATER",
        mapsec="MAPSEC_HALUNA_GLUTKRATER", music="MUS_MT_CHIMNEY", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Lavaridge", canvas=c, border=border, weather="WEATHER_DROUGHT",
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_ROUTE_3", "offset": 0, "direction": "down"}],
        scripts=GLUTKRATER_SCRIPTS,
    )


GLUTKRATER_SCRIPTS = """HalunaGlutkrater_MapScripts::
	.byte 0

HalunaGlutkrater_EventScript_Hiker::
	msgbox HalunaGlutkrater_Text_Hiker, MSGBOX_NPC
	end

HalunaGlutkrater_Text_Hiker:
	.string "Puh, ist das heiß hier! Am Lavasee\\n"
	.string "habe ich ein Turtonator schlafen\\l"
	.string "sehen. Weck es bloß nicht auf!$"
"""


# --------------------------------------------------------------------------
# Thermalstadt - Kurstadt mit heissen Quellen im Osten der Glutinsel
# --------------------------------------------------------------------------
def thermalstadt():
    W, H = 34, 28
    c = Canvas(W, H, GRASS)
    c.rect(0, 0, W, 2, forest)
    c.rect(0, 2, 2, 10, forest)
    c.rect(0, 15, 2, 6, forest)
    c.rect(W - 2, 2, 2, 19, forest)
    # sand roads: west entrance (y 12-14) across town, branches to the buildings and the harbour
    roads = (cells_rect(0, 12, 30, 3) | cells_rect(14, 6, 3, 7) | cells_rect(25, 6, 3, 15)
             | cells_rect(5, 6, 3, 7) | cells_rect(18, 18, 7, 3))
    autotile(c, roads, SAND_PATCH)
    # buildings
    c.stamp(4, 2, LAV_PC)                       # door (5, 5)
    c.stamp(10, 2, LAV_MART)                    # door (11, 5)
    c.stamp(24, 2, LAV_HOUSE_A)                 # door (25, 5)
    c.stamp(3, 16, LAV_HOUSE_B)                 # door (4, 19)
    c.stamp(16, 2, HOT_SPRING)                  # the famous hot springs
    c.stamp(9, 15, LAV_GYM)                     # Arena, door (12, 19)
    c.set(23, 15, SIGN)
    for x, y in ((20, 16), (12, 9), (21, 10)):
        c.set(x, y, FLOWERS)
    # harbour in the south, Route 4 leads south over the sea
    for x in range(W):
        c.set(x, 21, SAND_PATCH[0][1])
    c.rect(0, 21, 2, 1, forest)
    c.rect(W - 2, 21, 2, 1, forest)
    c.rect(0, 22, W, 1, SAND)
    c.rect(0, 23, W, 1, SHORE_TOP)
    c.rect(0, 24, W, H - 24, WATER)
    border = [[forest(0, 0), forest(1, 0)], [forest(0, 1), forest(1, 1)]]

    obj = [
        npc("OBJ_EVENT_GFX_EXPERT_F", 18, 11, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaThermalstadt_EventScript_Bather"),
        npc("OBJ_EVENT_GFX_GENTLEMAN", 9, 13, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 2, 0, "HalunaThermalstadt_EventScript_Gentleman"),
        npc("OBJ_EVENT_GFX_SAILOR", 26, 22, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaThermalstadt_EventScript_Sailor"),
        npc("OBJ_EVENT_GFX_TWIN", 17, 16, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaThermalstadt_EventScript_Girl"),
    ]
    bg = [
        sign(23, 15, "HalunaThermalstadt_EventScript_CitySign"),
        sign(6, 5, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
        sign(12, 5, "Common_EventScript_ShowPokemartSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaThermalstadt", id="MAP_HALUNA_THERMALSTADT",
        mapsec="MAPSEC_HALUNA_THERMALSTADT", music="MUS_OLDALE", map_type="MAP_TYPE_CITY",
        secondary="gTileset_Lavaridge", canvas=c, border=border,
        objects=obj, bg=bg,
        warps=[door(5, 5, "MAP_HALUNA_THERMALSTADT_POKEMON_CENTER_1F"),
               door(11, 5, "MAP_HALUNA_THERMALSTADT_MART"),
               door(25, 5, "MAP_HALUNA_THERMALSTADT_HOUSE1"),
               door(4, 19, "MAP_HALUNA_THERMALSTADT_HOUSE2"),
               door(12, 19, "MAP_HALUNA_THERMALSTADT_ARENA")],
        connections=[{"map": "MAP_HALUNA_ROUTE_3", "offset": 0, "direction": "left"},
                     {"map": "MAP_HALUNA_ROUTE_4", "offset": 0, "direction": "down"}],
        scripts=THERMALSTADT_SCRIPTS,
    )


THERMALSTADT_SCRIPTS = """HalunaThermalstadt_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaThermalstadt_OnTransition
	.byte 0

HalunaThermalstadt_OnTransition:
	setflag FLAG_VISITED_HALUNA_THERMALSTADT
	end

HalunaThermalstadt_EventScript_CitySign::
	msgbox HalunaThermalstadt_Text_CitySign, MSGBOX_SIGN
	end

HalunaThermalstadt_EventScript_Bather::
	msgbox HalunaThermalstadt_Text_Bather, MSGBOX_NPC
	end

HalunaThermalstadt_EventScript_Gentleman::
	msgbox HalunaThermalstadt_Text_Gentleman, MSGBOX_NPC
	end

HalunaThermalstadt_EventScript_Sailor::
	msgbox HalunaThermalstadt_Text_Sailor, MSGBOX_NPC
	end

HalunaThermalstadt_EventScript_Girl::
	msgbox HalunaThermalstadt_Text_Girl, MSGBOX_NPC
	end

HalunaThermalstadt_Text_CitySign:
	.string "THERMALSTADT\\n"
	.string "“Heiße Quellen für Mensch und Pokémon.”$"

HalunaThermalstadt_Text_Bather:
	.string "Ahhh ... Die Quellen werden direkt\\n"
	.string "vom Vulkan geheizt. Herrlich!$"

HalunaThermalstadt_Text_Gentleman:
	.string "Thermalstadt ist der berühmteste\\n"
	.string "Kurort des Haluna-Archipels.\\l"
	.string "Sogar Pokémon kommen zum Baden!$"

HalunaThermalstadt_Text_Sailor:
	.string "Südlich von hier liegt Route 4.\\n"
	.string "Dahinter der Nebel über der\\l"
	.string "Nebelwaldinsel.$"

HalunaThermalstadt_Text_Girl:
	.string "Ein Togedemaru hat sich in der\\n"
	.string "Quelle eingerollt und schläft!$"
"""


# --------------------------------------------------------------------------
# Route 4 - Seeroute von Thermalstadt nach Sueden zur Nebelwaldinsel
# --------------------------------------------------------------------------
def route4():
    W, H = 34, 44
    c = Canvas(W, H, WATER)
    for x, y in ((4, 3), (25, 6), (14, 11), (29, 17), (3, 21), (19, 26), (8, 33), (27, 36), (15, 40)):
        c.stamp(x, y, SEA_ROCK)
    sandbank(c, 8, 14, 5)
    sandbank(c, 22, 23, 4)
    sandbank(c, 5, 28, 4)
    sandbank(c, 20, 32, 6)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SWIMMER_F", 16, 8, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute4_EventScript_SwimmerF", elevation=1),
        npc("OBJ_EVENT_GFX_SWIMMER_M", 11, 24, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute4_EventScript_SwimmerM", elevation=1),
        npc("OBJ_EVENT_GFX_FISHERMAN", 22, 32, "MOVEMENT_TYPE_FACE_LEFT", 0, 0, "HalunaRoute4_EventScript_Fisherman", elevation=3),
    ]
    return dict(
        name="HalunaRoute4", id="MAP_HALUNA_ROUTE_4",
        mapsec="MAPSEC_HALUNA_ROUTE_4", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_THERMALSTADT", "offset": 0, "direction": "up"},
                     {"map": "MAP_HALUNA_FALLHOEHE", "offset": 0, "direction": "down"},
                     {"map": "MAP_HALUNA_ROUTE_9", "offset": 10, "direction": "left"}],
        scripts=ROUTE4_SCRIPTS,
    )


ROUTE4_SCRIPTS = """HalunaRoute4_MapScripts::
	.byte 0

HalunaRoute4_EventScript_SwimmerF::
	msgbox HalunaRoute4_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute4_EventScript_SwimmerM::
	msgbox HalunaRoute4_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute4_EventScript_Fisherman::
	msgbox HalunaRoute4_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute4_Text_SwimmerF:
	.string "Je weiter du nach Süden schwimmst,\\n"
	.string "desto dichter wird der Nebel.\\l"
	.string "Dahinter liegt die Nebelwaldinsel!$"

HalunaRoute4_Text_SwimmerM:
	.string "Vorhin hat mich ein Wattrel\\n"
	.string "überholt. Im Wasser, nicht in\\l"
	.string "der Luft!$"

HalunaRoute4_Text_Fisherman:
	.string "Hier draußen beißt manchmal ein\\n"
	.string "riesiges Dondozo an. Ich warte\\l"
	.string "schon seit drei Tagen ...$"
"""


# --------------------------------------------------------------------------
# Fallhoehe - Dorf am grossen Wasserfall im Norden der Nebelwaldinsel
# --------------------------------------------------------------------------
def fallhoehe():
    W, H = 34, 30
    c = Canvas(W, H, GRASS)
    # the sea in the north (Route 4 arrives here) and a sandy shore
    c.rect(0, 0, 24, 6, WATER)
    c.rect(0, 6, 24, 1, SANDBANK_TOP[1])
    c.rect(0, 7, 24, 1, SAND)
    c.rect(0, 8, 24, 1, SAND_PATCH[2][1])
    # the great waterfall in the north-east, its river comes down from the highlands
    c.rect(24, 0, W - 24, 13, forest)
    c.stamp(25, 0, WATERFALL)
    c.rect(26, 13, 5, 1, typ(0x002))           # bank below the plunge pool
    # jungle around the village, exit west to Route 5 (y 18-21)
    c.rect(0, 24, W, H - 24, forest)
    c.rect(0, 9, 1, 9, forest)
    c.rect(0, 22, 1, 2, forest)
    c.rect(W - 2, 13, 2, 11, forest)
    roads = cells_rect(0, 18, 26, 3) | cells_rect(9, 9, 3, 9)
    autotile(c, roads, SAND_PATCH)
    # buildings
    c.stamp(2, 10, JUNGLE_PC)                  # door (3, 13)
    c.stamp(2, 19, JUNGLE_MART)                # door (3, 22) - below the road
    c.stamp(13, 10, TREEHOUSE_A)               # door (15, 12)
    c.stamp(26, 16, TREEHOUSE_B)               # door (28, 18)
    c.stamp(18, 13, FOR_GYM)                   # Arena, door (21, 17)
    c.set(12, 17, SIGN)
    for x, y in ((6, 15), (25, 15), (7, 22), (21, 22)):
        c.set(x, y, FLOWERS)
    border = [[forest(0, 0), forest(1, 0)], [forest(0, 1), forest(1, 1)]]

    obj = [
        npc("OBJ_EVENT_GFX_FISHERMAN", 27, 14, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaFallhoehe_EventScript_Fisherman"),
        npc("OBJ_EVENT_GFX_PICNICKER", 8, 16, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaFallhoehe_EventScript_Girl"),
        npc("OBJ_EVENT_GFX_SAILOR", 10, 7, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaFallhoehe_EventScript_Sailor"),
    ]
    bg = [
        sign(12, 17, "HalunaFallhoehe_EventScript_TownSign"),
        sign(4, 13, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
        sign(4, 22, "Common_EventScript_ShowPokemartSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaFallhoehe", id="MAP_HALUNA_FALLHOEHE",
        mapsec="MAPSEC_HALUNA_FALLHOEHE", music="MUS_HALUNA_TOWN", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Fortree", canvas=c, border=border, weather="WEATHER_FOG_HORIZONTAL",
        objects=obj, bg=bg,
        warps=[door(3, 13, "MAP_HALUNA_FALLHOEHE_POKEMON_CENTER_1F"),
               door(3, 22, "MAP_HALUNA_FALLHOEHE_MART"),
               door(15, 12, "MAP_HALUNA_FALLHOEHE_HOUSE1"),
               door(28, 18, "MAP_HALUNA_FALLHOEHE_HOUSE2"),
               door(21, 17, "MAP_HALUNA_FALLHOEHE_ARENA")],
        connections=[{"map": "MAP_HALUNA_ROUTE_4", "offset": 0, "direction": "up"},
                     {"map": "MAP_HALUNA_ROUTE_5", "offset": 12, "direction": "left"}],
        scripts=FALLHOEHE_SCRIPTS,
    )


FALLHOEHE_SCRIPTS = """HalunaFallhoehe_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaFallhoehe_OnTransition
	.byte 0

HalunaFallhoehe_OnTransition:
	setflag FLAG_VISITED_HALUNA_FALLHOEHE
	end

HalunaFallhoehe_EventScript_TownSign::
	msgbox HalunaFallhoehe_Text_TownSign, MSGBOX_SIGN
	end

HalunaFallhoehe_EventScript_Fisherman::
	msgbox HalunaFallhoehe_Text_Fisherman, MSGBOX_NPC
	end

HalunaFallhoehe_EventScript_Girl::
	msgbox HalunaFallhoehe_Text_Girl, MSGBOX_NPC
	end

HalunaFallhoehe_EventScript_Sailor::
	msgbox HalunaFallhoehe_Text_Sailor, MSGBOX_NPC
	end

HalunaFallhoehe_Text_TownSign:
	.string "FALLHÖHE\\n"
	.string "“Wo der Nebel vom Wasserfall kommt.”$"

HalunaFallhoehe_Text_Fisherman:
	.string "Im Becken unter dem Wasserfall\\n"
	.string "schwimmen sogar Barschuft!$"

HalunaFallhoehe_Text_Girl:
	.string "Der Nebel hier kommt vom Wasserfall.\\n"
	.string "Im Wald dahinter wird er noch\\l"
	.string "dichter. Verlauf dich nicht!$"

HalunaFallhoehe_Text_Sailor:
	.string "Die Fähre zurück nach Thermalstadt\\n"
	.string "fährt, sobald sich der Nebel lichtet.$"
"""


# --------------------------------------------------------------------------
# Route 5 - Dschungelpfad von Fallhoehe nach Westen und Sueden zu Lianendorf
# --------------------------------------------------------------------------
def route5():
    W, H = 40, 40
    c = Canvas(W, H, 0)
    c.rect(0, 0, W, H, jungle)
    open_ground = (cells_rect(4, 3, 33, 9) | cells_rect(3, 12, 12, 26) | cells_rect(15, 16, 16, 12)
                   | cells_rect(30, 28, 7, 8) | cells_rect(36, 5, 4, 5))
    for (x, y) in open_ground:
        c.set(x, y, GRASS)
    # tall jungle grass (overworld encounters)
    for x0, y0, w, h in ((6, 4, 8, 4), (20, 4, 9, 3), (16, 17, 6, 5), (24, 21, 6, 6),
                         (4, 22, 4, 8), (11, 30, 3, 6), (31, 29, 5, 6), (30, 8, 5, 3)):
        c.rect(x0, y0, w, h, TALL_GRASS)
    # jungle pond (surfing and fishing)
    patch(c, 17, 9, 7, 5, POND)
    # dirt path: east entrance (y 6-8) -> west, then south to Lianendorf (x 6-8)
    path = cells_rect(6, 6, W - 6, 3) | cells_rect(6, 6, 3, H - 6) | cells_rect(9, 18, 6, 3) | cells_rect(14, 18, 3, 8)
    autotile(c, path, JUNGLE_DIRT)
    c.set(10, 5, SIGN)
    c.stamp(31, 28, RUIN_MOUND)                # entrance to the Dschungelruinen, door (33, 31)
    border = [[jungle(0, 0), jungle(1, 0)], [jungle(0, 1), jungle(1, 1)]]

    obj = [
        npc("OBJ_EVENT_GFX_BUG_CATCHER", 26, 22, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute5_EventScript_BugCatcher"),
        npc("OBJ_EVENT_GFX_PICNICKER", 20, 15, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaRoute5_EventScript_Picnicker"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 35, 34, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 4, 34, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 37, 9, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    bg = [sign(10, 5, "HalunaRoute5_EventScript_Sign")]
    return dict(
        name="HalunaRoute5", id="MAP_HALUNA_ROUTE_5",
        mapsec="MAPSEC_HALUNA_ROUTE_5", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Fortree", canvas=c, border=border, weather="WEATHER_FOG_HORIZONTAL",
        objects=obj, warps=[door(33, 31, "MAP_HALUNA_DSCHUNGELRUINEN")], bg=bg,
        connections=[{"map": "MAP_HALUNA_FALLHOEHE", "offset": -12, "direction": "right"},
                     {"map": "MAP_HALUNA_LIANENDORF", "offset": 0, "direction": "down"}],
        scripts=ROUTE5_SCRIPTS,
    )


ROUTE5_SCRIPTS = """HalunaRoute5_MapScripts::
	.byte 0

HalunaRoute5_EventScript_Sign::
	msgbox HalunaRoute5_Text_Sign, MSGBOX_SIGN
	end

HalunaRoute5_EventScript_BugCatcher::
	msgbox HalunaRoute5_Text_BugCatcher, MSGBOX_NPC
	end

HalunaRoute5_EventScript_Picnicker::
	msgbox HalunaRoute5_Text_Picnicker, MSGBOX_NPC
	end

HalunaRoute5_Text_Sign:
	.string "ROUTE 5\\n"
	.string "Osten: FALLHÖHE\\l"
	.string "Süden: LIANENDORF$"

HalunaRoute5_Text_BugCatcher:
	.string "Im Dschungelgras sitzen Imantis.\\n"
	.string "Die sehen aus wie Blätter, bis sie\\l"
	.string "dich plötzlich anschauen!$"

HalunaRoute5_Text_Picnicker:
	.string "An diesem Teich trinken nachts die\\n"
	.string "Pokémon aus dem ganzen Wald.$"
"""


# --------------------------------------------------------------------------
# Lianendorf - Baumhausdorf im Dschungel, Hafen fuer Route 6 nach Westen
# --------------------------------------------------------------------------
def lianendorf():
    W, H = 36, 30
    c = Canvas(W, H, GRASS)
    c.rect(0, 0, W, 2, jungle)
    c.rect(0, 2, 2, 19, jungle)
    c.rect(W - 2, 2, 2, 19, jungle)
    c.rect(9, 0, W - 9, 3, jungle)
    c.rect(2, 0, 4, 2, jungle)
    # jungle grass at the edge of the village (overworld encounters)
    for x0, y0, w, h in ((2, 15, 6, 5), (27, 3, 7, 4), (28, 14, 6, 6), (14, 3, 6, 2)):
        c.rect(x0, y0, w, h, TALL_GRASS)
    # dirt paths: from Route 5 (north, x 6-8) through the village to the harbour
    path = (cells_rect(6, 0, 3, 13) | cells_rect(6, 10, 22, 3) | cells_rect(16, 10, 3, 10)
            | cells_rect(25, 10, 3, 4))
    autotile(c, path, JUNGLE_DIRT)
    # treehouses on the canopy and the Pokemon Center
    c.stamp(10, 4, TREEHOUSE_A)                # door (12, 6)
    c.stamp(20, 3, TREEHOUSE_B)                # door (22, 5)
    c.stamp(21, 13, TREEHOUSE_A)               # door (23, 15)
    c.stamp(9, 14, JUNGLE_PC)                  # door (10, 17)
    c.stamp(28, 7, FOR_GYM)                    # Arena, door (31, 11)
    c.set(5, 12, SIGN)
    # beach and the sea in the south (Route 6 leaves to the west)
    for x in range(W):
        c.set(x, 21, SAND_PATCH[0][1])
    c.rect(0, 22, W, 1, SAND)
    c.rect(0, 23, W, 1, SHORE_TOP)
    c.rect(0, 24, W, H - 24, WATER)
    border = [[jungle(0, 0), jungle(1, 0)], [jungle(0, 1), jungle(1, 1)]]

    obj = [
        npc("OBJ_EVENT_GFX_NINJA_BOY", 14, 11, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 2, 0, "HalunaLianendorf_EventScript_Boy"),
        npc("OBJ_EVENT_GFX_WOMAN_4", 20, 18, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaLianendorf_EventScript_Woman"),
        npc("OBJ_EVENT_GFX_SAILOR", 17, 22, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaLianendorf_EventScript_Sailor"),
    ]
    bg = [
        sign(5, 12, "HalunaLianendorf_EventScript_TownSign"),
        sign(11, 17, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaLianendorf", id="MAP_HALUNA_LIANENDORF",
        mapsec="MAPSEC_HALUNA_LIANENDORF", music="MUS_HALUNA_TOWN", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Fortree", canvas=c, border=border, weather="WEATHER_FOG_HORIZONTAL",
        objects=obj, bg=bg,
        warps=[door(10, 17, "MAP_HALUNA_LIANENDORF_POKEMON_CENTER_1F"),
               door(12, 6, "MAP_HALUNA_LIANENDORF_HOUSE1"),
               door(22, 5, "MAP_HALUNA_LIANENDORF_HOUSE2"),
               door(23, 15, "MAP_HALUNA_LIANENDORF_HOUSE3"),
               door(31, 11, "MAP_HALUNA_LIANENDORF_ARENA")],
        connections=[{"map": "MAP_HALUNA_ROUTE_5", "offset": 0, "direction": "up"},
                     {"map": "MAP_HALUNA_ROUTE_6", "offset": 14, "direction": "left"}],
        scripts=LIANENDORF_SCRIPTS,
    )


LIANENDORF_SCRIPTS = """HalunaLianendorf_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaLianendorf_OnTransition
	.byte 0

HalunaLianendorf_OnTransition:
	setflag FLAG_VISITED_HALUNA_LIANENDORF
	end

HalunaLianendorf_EventScript_TownSign::
	msgbox HalunaLianendorf_Text_TownSign, MSGBOX_SIGN
	end

HalunaLianendorf_EventScript_Boy::
	msgbox HalunaLianendorf_Text_Boy, MSGBOX_NPC
	end

HalunaLianendorf_EventScript_Woman::
	msgbox HalunaLianendorf_Text_Woman, MSGBOX_NPC
	end

HalunaLianendorf_EventScript_Sailor::
	msgbox HalunaLianendorf_Text_Sailor, MSGBOX_NPC
	end

HalunaLianendorf_Text_TownSign:
	.string "LIANENDORF\\n"
	.string "“Wir wohnen mit den Pokémon in\\l"
	.string "den Baumkronen.”$"

HalunaLianendorf_Text_Boy:
	.string "Ich kann schneller klettern als\\n"
	.string "ein Passimian! Na gut, fast.$"

HalunaLianendorf_Text_Woman:
	.string "Im Dschungel südlich vom Dorf\\n"
	.string "liegen alte Ruinen. Dort spukt es\\l"
	.string "angeblich ...$"

HalunaLianendorf_Text_Sailor:
	.string "Westlich von hier liegt Route 6.\\n"
	.string "Sie führt übers Meer bis zur\\l"
	.string "Sichelinsel.$"
"""


# --------------------------------------------------------------------------
# Route 6 - Seeroute von Lianendorf nach Westen zur Sichelinsel
# --------------------------------------------------------------------------
def route6():
    W, H = 64, 24
    c = Canvas(W, H, WATER)
    for x, y in ((6, 4), (17, 18), (26, 3), (38, 14), (44, 2), (55, 19), (59, 7), (12, 12), (49, 10)):
        c.stamp(x, y, SEA_ROCK)
    sandbank(c, 20, 9, 6)
    sandbank(c, 33, 19, 4)
    sandbank(c, 52, 13, 5)
    sandbank(c, 3, 17, 4)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SWIMMER_F", 30, 6, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute6_EventScript_SwimmerF", elevation=1),
        npc("OBJ_EVENT_GFX_SWIMMER_M", 45, 17, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute6_EventScript_SwimmerM", elevation=1),
        npc("OBJ_EVENT_GFX_FISHERMAN", 22, 9, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaRoute6_EventScript_Fisherman", elevation=3),
    ]
    return dict(
        name="HalunaRoute6", id="MAP_HALUNA_ROUTE_6",
        mapsec="MAPSEC_HALUNA_ROUTE_6", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_LIANENDORF", "offset": -14, "direction": "right"},
                     {"map": "MAP_HALUNA_DUENENPOSTEN", "offset": -6, "direction": "left"},
                     {"map": "MAP_HALUNA_ROUTE_10", "offset": 16, "direction": "up"}],
        scripts=ROUTE6_SCRIPTS,
    )


ROUTE6_SCRIPTS = """HalunaRoute6_MapScripts::
	.byte 0

HalunaRoute6_EventScript_SwimmerF::
	msgbox HalunaRoute6_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute6_EventScript_SwimmerM::
	msgbox HalunaRoute6_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute6_EventScript_Fisherman::
	msgbox HalunaRoute6_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute6_Text_SwimmerF:
	.string "Im Westen siehst du schon die\\n"
	.string "gelben Dünen der Sichelinsel!$"

HalunaRoute6_Text_SwimmerM:
	.string "Unter mir ist gerade ein riesiger\\n"
	.string "Schatten vorbeigeschwommen.\\l"
	.string "Ich schwimme jetzt schneller!$"

HalunaRoute6_Text_Fisherman:
	.string "Heute hat ein Agiluza angebissen.\\n"
	.string "Es war schneller als meine Angel!$"
"""


# --------------------------------------------------------------------------
# Duenenposten - Wuestenposten an einer Oase im Osten der Sichelinsel
# --------------------------------------------------------------------------
def duenenposten():
    W, H = 32, 26
    c = Canvas(W, H, GRASS)
    # rocky plateau around the outpost, open to the west (Route 7, y 9-12)
    c.rect(0, 0, W, 2, DESERT_ROCK)
    c.rect(0, 2, 1, 7, DESERT_ROCK)
    c.rect(0, 13, 1, 3, DESERT_ROCK)
    c.rect(W - 1, 2, 1, 14, DESERT_ROCK)
    # dunes at the edge (encounters, as on the routes)
    c.rect(1, 2, 1, 7, DESERT_SAND)
    c.rect(27, 2, 4, 5, DESERT_SAND)
    # sand roads: west exit -> across the outpost -> beach, plus squares in front of the buildings
    roads = (cells_rect(0, 9, 11, 4) | cells_rect(22, 9, 3, 7) | cells_rect(2, 7, 9, 2)
             | cells_rect(22, 7, 9, 2) | cells_rect(7, 12, 4, 4) | cells_rect(11, 16, 11, 1))
    autotile(c, roads, SAND_PATCH)
    # the oasis: a pond with palms on the grass
    patch(c, 13, 9, 7, 5, POND)
    for x, y in ((12, 8), (20, 8), (12, 14), (20, 14)):
        c.set(x, y, forest(x, y))
    # buildings
    c.stamp(2, 3, DESERT_PC)                    # door (3, 6)
    c.stamp(7, 3, DESERT_MART)                  # door (8, 6)
    c.stamp(22, 3, DESERT_HOUSE_A)              # door (23, 6)
    c.stamp(25, 9, DESERT_HOUSE_B)              # door (26, 12)
    c.stamp(12, 3, MAU_GYM)                     # Arena, door (15, 7)
    c.set(4, 9, SIGN)
    # beach and the sea in the south (Route 6 arrives from the east)
    for x in range(W):
        c.set(x, 16, SAND_PATCH[0][1])
    c.rect(0, 17, W, 2, SAND)
    c.rect(0, 19, W, 1, SHORE_TOP)
    c.rect(0, 20, W, H - 20, WATER)
    border = [[DESERT_ROCK, DESERT_ROCK], [DESERT_ROCK, DESERT_ROCK]]

    obj = [
        npc("OBJ_EVENT_GFX_HIKER", 10, 10, "MOVEMENT_TYPE_WANDER_UP_AND_DOWN", 0, 2, "HalunaDuenenposten_EventScript_Hiker"),
        npc("OBJ_EVENT_GFX_WOMAN_5", 18, 16, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaDuenenposten_EventScript_Woman"),
        npc("OBJ_EVENT_GFX_SAILOR", 28, 18, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaDuenenposten_EventScript_Sailor"),
    ]
    bg = [
        sign(4, 9, "HalunaDuenenposten_EventScript_TownSign"),
        sign(4, 6, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
        sign(9, 6, "Common_EventScript_ShowPokemartSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaDuenenposten", id="MAP_HALUNA_DUENENPOSTEN",
        mapsec="MAPSEC_HALUNA_DUENENPOSTEN", music="MUS_HALUNA_TOWN", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Mauville", canvas=c, border=border, weather="WEATHER_SUNNY",
        objects=obj, bg=bg,
        warps=[door(3, 6, "MAP_HALUNA_DUENENPOSTEN_POKEMON_CENTER_1F"),
               door(8, 6, "MAP_HALUNA_DUENENPOSTEN_MART"),
               door(23, 6, "MAP_HALUNA_DUENENPOSTEN_HOUSE1"),
               door(26, 12, "MAP_HALUNA_DUENENPOSTEN_HOUSE2"),
               door(15, 7, "MAP_HALUNA_DUENENPOSTEN_ARENA")],
        connections=[{"map": "MAP_HALUNA_ROUTE_6", "offset": 6, "direction": "right"},
                     {"map": "MAP_HALUNA_ROUTE_7", "offset": -19, "direction": "left"}],
        scripts=DUENENPOSTEN_SCRIPTS,
    )


DUENENPOSTEN_SCRIPTS = """HalunaDuenenposten_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaDuenenposten_OnTransition
	.byte 0

HalunaDuenenposten_OnTransition:
	setflag FLAG_VISITED_HALUNA_DUENENPOSTEN
	end

HalunaDuenenposten_EventScript_TownSign::
	msgbox HalunaDuenenposten_Text_TownSign, MSGBOX_SIGN
	end

HalunaDuenenposten_EventScript_Hiker::
	msgbox HalunaDuenenposten_Text_Hiker, MSGBOX_NPC
	end

HalunaDuenenposten_EventScript_Woman::
	msgbox HalunaDuenenposten_Text_Woman, MSGBOX_NPC
	end

HalunaDuenenposten_EventScript_Sailor::
	msgbox HalunaDuenenposten_Text_Sailor, MSGBOX_NPC
	end

HalunaDuenenposten_Text_TownSign:
	.string "DÜNENPOSTEN\\n"
	.string "“Die letzte Oase vor der Wüste.”$"

HalunaDuenenposten_Text_Hiker:
	.string "Westlich von hier beginnt die\\n"
	.string "Wüste von Route 7. Nimm genug\\l"
	.string "Wasser mit!$"

HalunaDuenenposten_Text_Woman:
	.string "In der Oase leben Felino.\\n"
	.string "Die sind giftig, aber sehr\\l"
	.string "gemütlich.$"

HalunaDuenenposten_Text_Sailor:
	.string "Die Fähre nach Lianendorf fährt\\n"
	.string "über Route 6 nach Osten.$"
"""


# --------------------------------------------------------------------------
# Route 7 - Wuestenroute von Duenenposten nach Westen und Norden zu Sternhafen
# --------------------------------------------------------------------------
def route7():
    W, H = 40, 40
    walls = learn_walls(["LAYOUT_ROUTE111"], {0x251, 0x121, 0x001, 0x00D, 0x124}, allowed=set(range(0x070, 0x090)))
    sand = (cells_rect(4, 0, 4, 6)            # north exit to Sternhafen (x 4-7)
            | cells_rect(2, 4, 14, 9)         # northern dunes
            | cells_rect(3, 13, 6, 18)        # western valley
            | cells_rect(3, 25, 34, 10)       # southern dunes
            | cells_rect(30, 28, 10, 4)       # east exit to Duenenposten (y 28-31)
            | cells_rect(16, 14, 12, 8)       # central basin
            | cells_rect(9, 17, 7, 3) | cells_rect(20, 22, 4, 3)
            | cells_rect(28, 5, 9, 9) | cells_rect(26, 13, 4, 3) | cells_rect(16, 8, 12, 3))
    c = Canvas(W, H, DESERT_ROCK)
    wall_autotile(c, sand, walls, DESERT_ROCK)
    for (x, y) in sand:
        c.set(x, y, DESERT_SAND)
    for x, y in ((10, 6), (24, 26), (34, 9), (18, 20), (5, 20)):
        c.set(x, y, BOULDER)
    c.set(8, 2, SIGN)
    c.stamp(3, 22, DESERT_CAVE)                 # Salzhoehle, door (5, 25)
    border = [[DESERT_ROCK, DESERT_ROCK], [DESERT_ROCK, DESERT_ROCK]]

    obj = [
        npc("OBJ_EVENT_GFX_CAMPER", 20, 28, "MOVEMENT_TYPE_WANDER_AROUND", 2, 1, "HalunaRoute7_EventScript_Camper"),
        npc("OBJ_EVENT_GFX_EXPERT_M", 22, 15, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaRoute7_EventScript_RuinManiac"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 30, 6, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 4, 16, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 35, 33, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    bg = [sign(8, 2, "HalunaRoute7_EventScript_Sign")]
    return dict(
        name="HalunaRoute7", id="MAP_HALUNA_ROUTE_7",
        mapsec="MAPSEC_HALUNA_ROUTE_7", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Mauville", canvas=c, border=border, weather="WEATHER_SANDSTORM",
        objects=obj, warps=[door(5, 25, "MAP_HALUNA_SALZHOEHLE")], bg=bg,
        connections=[{"map": "MAP_HALUNA_DUENENPOSTEN", "offset": 19, "direction": "right"},
                     {"map": "MAP_HALUNA_STERNHAFEN", "offset": 0, "direction": "up"}],
        scripts=ROUTE7_SCRIPTS,
    )


ROUTE7_SCRIPTS = """HalunaRoute7_MapScripts::
	.byte 0

HalunaRoute7_EventScript_Sign::
	msgbox HalunaRoute7_Text_Sign, MSGBOX_SIGN
	end

HalunaRoute7_EventScript_Camper::
	msgbox HalunaRoute7_Text_Camper, MSGBOX_NPC
	end

HalunaRoute7_EventScript_RuinManiac::
	msgbox HalunaRoute7_Text_RuinManiac, MSGBOX_NPC
	end

HalunaRoute7_Text_Sign:
	.string "ROUTE 7\\n"
	.string "Norden: STERNHAFEN\\l"
	.string "Osten: DÜNENPOSTEN$"

HalunaRoute7_Text_Camper:
	.string "Der Sand ist so heiß, dass ich\\n"
	.string "Eier darin kochen könnte.\\l"
	.string "Ein Paprabeli hat es probiert!$"

HalunaRoute7_Text_RuinManiac:
	.string "Unter diesen Dünen liegt angeblich\\n"
	.string "ein riesiges Schlurm. Wenn es sich\\l"
	.string "bewegt, bebt die ganze Wüste!$"
"""



# --------------------------------------------------------------------------
# Pieces for gTileset_General + gTileset_Slateport (harbour city)
# --------------------------------------------------------------------------
SLA = read_layout("SlateportCity", 40, 60)


def typ_in(grid):
    """metatile -> most common full block inside one layout (secondary ids differ per tileset)."""
    from collections import Counter
    seen = {}
    for row in grid:
        for v in row:
            seen.setdefault(v & 0x3FF, Counter())[v] += 1
    return {k: c.most_common(1)[0][0] for k, c in seen.items()}


SLA_T = typ_in(SLA)
QUAY_FLOOR = SLA_T[0x202]
QUAY = [[SLA_T[0x255], SLA_T[0x245], SLA_T[0x24D]],
        [SLA_T[0x234], SLA_T[0x202], SLA_T[0x23C]],
        [SLA_T[0x2FE], SLA_T[0x25D], SLA_T[0x2FF]]]
COBBLE = [[SLA_T[0x208], SLA_T[0x209], SLA_T[0x20A]],
          [SLA_T[0x210], SLA_T[0x211], SLA_T[0x212]],
          [SLA_T[0x218], SLA_T[0x219], SLA_T[0x21A]]]
HARBOR_PC = cut(SLA, 18, 16, 4, 4)       # door at local (1, 3)
HARBOR_MART = cut(SLA, 12, 23, 4, 4)     # door at local (1, 3)
HARBOR_HOUSE = cut(SLA, 4, 16, 4, 4)     # door at local (1, 3)
HARBOR_BIG_HOUSE = cut(SLA, 2, 22, 5, 5)  # door at local (2, 4)
HARBOR_HALL = cut(SLA, 24, 32, 8, 7)     # warehouse, door at local (2, 6)
MARKET_TENT = cut(SLA, 10, 41, 4, 3)     # market stall on cobblestones
SAILBOAT = cut(SLA, 34, 44, 3, 3)        # moored sailing boat (in the water)
SEA_FAMILY = {0x170, 0x178, 0x179, 0x188, 0x189, 0x18A, 0x190, 0x192, 0x198, 0x19A,
              0x338, 0x339, 0x33A, 0x340, 0x341, 0x342, 0x348, 0x349, 0x34A, 0x150, 0x151, 0x158, 0x159}
WATER_EDGES = {0x170, 0x178, 0x179, 0x188, 0x189, 0x18A, 0x190, 0x192, 0x198, 0x19A}


def learn_water(grids, family=SEA_FAMILY, edges=WATER_EDGES):
    """Shaded water blocks: key = which of the 8 neighbours are land -> most common water block."""
    from collections import Counter
    dirs = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    seen = {}
    for g in grids:
        h, w = len(g), len(g[0])
        for y in range(h):
            for x in range(w):
                if g[y][x] & 0x3FF not in edges:
                    continue
                key = tuple(0 <= x + dx < w and 0 <= y + dy < h and (g[y + dy][x + dx] & 0x3FF) not in family
                            for dx, dy in dirs)
                seen.setdefault(key, Counter())[g[y][x]] += 1
    return {k: c.most_common(1)[0][0] for k, c in seen.items()}


def water_autotile(c, water, table):
    """Shade every water cell by the land around it (cells outside the map count as water)."""
    dirs = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    for (x, y) in water:
        key = tuple(0 <= x + dx < c.w and 0 <= y + dy < c.h and (x + dx, y + dy) not in water
                    for dx, dy in dirs)
        if not any(key):
            continue
        v = table.get(key)
        if v is None:
            k4 = (key[1], key[3], key[4], key[6])
            best = [val for kk, val in table.items() if (kk[1], kk[3], kk[4], kk[6]) == k4 and not any(
                kk[i] for i in (0, 2, 5, 7) if not key[i])]
            v = best[0] if best else None
        if v is not None:
            c.set(x, y, v)


# --------------------------------------------------------------------------
# Sternhafen - Hafenstadt im Norden der Sichelinsel
# --------------------------------------------------------------------------
def sternhafen():
    W, H = 40, 40
    c = Canvas(W, H, GRASS)
    # the harbour basin in the north (Route 8 leaves to the east over rows 0-11)
    sea = cells_rect(0, 0, W, 12)
    quay = cells_rect(0, 12, W, 3) | cells_rect(6, 5, 4, 7) | cells_rect(24, 3, 5, 9)
    sea -= quay
    for (x, y) in sea:
        c.set(x, y, WATER)

    def inside(x, y):
        return (x, y) in quay or y >= 15 or not (0 <= x < W)
    for (x, y) in quay:
        n, s_, w, e = inside(x, y - 1) or y == 0, inside(x, y + 1), inside(x - 1, y), inside(x + 1, y)
        r = 1 if (n and s_) else (0 if not n else 2)
        k = 1 if (w and e) else (0 if not w else 2)
        c.set(x, y, QUAY[r][k])
    # slipway: open quay floor down to the water, the place to start surfing towards Route 8
    for x in range(33, 38):
        c.set(x, 12, QUAY_FLOOR)
    water_autotile(c, sea, learn_water([SLA, read_layout("LilycoveCity", 80, 40)]))
    for x, y in ((2, 7), (12, 6), (19, 2), (31, 5), (35, 1)):
        c.stamp(x, y, SAILBOAT)
    c.stamp(36, 8, SEA_ROCK)
    for x in (5, 10, 23, 29):
        c.set(x, 12, SLA_T[0x32D])          # bollards on the quay edge
    # trees around the town
    c.rect(0, 15, 2, H - 15, forest)
    c.rect(W - 2, 15, 2, H - 15, forest)
    c.rect(0, H - 2, W, 2, forest)
    # cobblestone streets: avenue to the south exit (Route 7, x 4-7), two cross streets, market square
    streets = (cells_rect(4, 15, 4, H - 15) | cells_rect(4, 22, 34, 3) | cells_rect(8, 31, 14, 3)
               | cells_rect(19, 15, 10, 7) | cells_rect(12, 15, 7, 2))
    autotile(c, streets, COBBLE)
    c.stamp(20, 16, MARKET_TENT)
    c.stamp(24, 16, MARKET_TENT)
    # buildings
    c.stamp(8, 18, HARBOR_PC)                # door (9, 21)
    c.stamp(13, 18, HARBOR_MART)             # door (14, 21)
    c.stamp(30, 15, HARBOR_HALL)             # door (32, 21)
    c.stamp(9, 26, HARBOR_BIG_HOUSE)         # door (11, 30)
    c.stamp(15, 27, HARBOR_HOUSE)            # door (16, 30)
    # the park with tall grass in the south-east
    c.rect(23, 26, 14, 11, TALL_GRASS)
    for x, y in ((26, 25), (37, 25), (22, 30), (9, 35), (14, 36), (18, 35), (2, 18), (3, 27)):
        c.set(x, y, FLOWERS)
    c.stamp(31, 25, STAR_DOME)               # Arena in the park, door (33, 29)
    c.set(33, 30, GRASS)
    c.rect(9, 34, 13, 1, GRASS)
    c.set(3, 21, SIGN)
    c.set(22, 25, SIGN)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SAILOR", 26, 4, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaSternhafen_EventScript_FerrySailor"),
        npc("OBJ_EVENT_GFX_FISHERMAN", 7, 6, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaSternhafen_EventScript_Fisherman"),
        npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 22, 19, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaSternhafen_EventScript_Merchant"),
        npc("OBJ_EVENT_GFX_WOMAN_2", 16, 13, "MOVEMENT_TYPE_WANDER_AROUND", 2, 1, "HalunaSternhafen_EventScript_Woman"),
        npc("OBJ_EVENT_GFX_BUG_CATCHER", 30, 29, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaSternhafen_EventScript_Kid"),
        npc("OBJ_EVENT_GFX_OLD_MAN", 6, 35, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, "HalunaSternhafen_EventScript_OldMan"),
    ]
    bg = [
        sign(3, 21, "HalunaSternhafen_EventScript_TownSign"),
        sign(22, 25, "HalunaSternhafen_EventScript_ParkSign"),
        sign(10, 21, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
        sign(15, 21, "Common_EventScript_ShowPokemartSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaSternhafen", id="MAP_HALUNA_STERNHAFEN",
        mapsec="MAPSEC_HALUNA_STERNHAFEN", music="MUS_HALUNA_TOWN", map_type="MAP_TYPE_CITY",
        secondary="gTileset_Slateport", canvas=c, border=border,
        objects=obj, bg=bg,
        warps=[door(9, 21, "MAP_HALUNA_STERNHAFEN_POKEMON_CENTER_1F"),
               door(14, 21, "MAP_HALUNA_STERNHAFEN_MART"),
               door(32, 21, "MAP_HALUNA_STERNHAFEN_HAFENHALLE"),
               door(11, 30, "MAP_HALUNA_STERNHAFEN_HOUSE1"),
               door(16, 30, "MAP_HALUNA_STERNHAFEN_HOUSE2"),
               door(33, 29, "MAP_HALUNA_STERNHAFEN_ARENA")],
        connections=[{"map": "MAP_HALUNA_ROUTE_7", "offset": 0, "direction": "down"},
                     {"map": "MAP_HALUNA_ROUTE_8", "offset": 0, "direction": "right"}],
        scripts=STERNHAFEN_SCRIPTS,
    )


STERNHAFEN_SCRIPTS = """HalunaSternhafen_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSternhafen_OnTransition
	.byte 0

HalunaSternhafen_OnTransition:
	setflag FLAG_VISITED_HALUNA_STERNHAFEN
	end

HalunaSternhafen_EventScript_TownSign::
	msgbox HalunaSternhafen_Text_TownSign, MSGBOX_SIGN
	end

HalunaSternhafen_EventScript_ParkSign::
	msgbox HalunaSternhafen_Text_ParkSign, MSGBOX_SIGN
	end

HalunaSternhafen_EventScript_FerrySailor::
	lock
	faceplayer
	goto_if_set FLAG_IS_CHAMPION, HalunaSternhafen_EventScript_FerryOffer
	msgbox HalunaSternhafen_Text_FerrySailor, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_EventScript_FerryOffer::
	msgbox HalunaSternhafen_Text_FerryOffer, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HalunaSternhafen_EventScript_FerryDecline
	msgbox HalunaSternhafen_Text_FerryGo, MSGBOX_DEFAULT
	closemessage
	warp MAP_HALUNA_STERNENATOLL, 14, 17
	waitstate
	release
	end

HalunaSternhafen_EventScript_FerryDecline::
	msgbox HalunaSternhafen_Text_FerryDecline, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_EventScript_Fisherman::
	msgbox HalunaSternhafen_Text_Fisherman, MSGBOX_NPC
	end

HalunaSternhafen_EventScript_Merchant::
	msgbox HalunaSternhafen_Text_Merchant, MSGBOX_NPC
	end

HalunaSternhafen_EventScript_Woman::
	msgbox HalunaSternhafen_Text_Woman, MSGBOX_NPC
	end

HalunaSternhafen_EventScript_Kid::
	msgbox HalunaSternhafen_Text_Kid, MSGBOX_NPC
	end

HalunaSternhafen_EventScript_OldMan::
	msgbox HalunaSternhafen_Text_OldMan, MSGBOX_NPC
	end

HalunaSternhafen_Text_FerryOffer:
	.string "Ah, der neue CHAMP! Mein Boot\\n"
	.string "fährt jetzt zum STERNENATOLL.\\p"
	.string "Dort leben Pokémon, die man sonst\\n"
	.string "nirgends sieht. Willst du mit?$"

HalunaSternhafen_Text_FerryGo:
	.string "Leinen los! Halt dich gut fest!$"

HalunaSternhafen_Text_FerryDecline:
	.string "Kein Problem. Ich warte hier,\\n"
	.string "wann immer du bereit bist.$"

HalunaSternhafen_Text_TownSign:
	.string "STERNHAFEN\\n"
	.string "“Wo Schiffe den Sternen folgen.”$"

HalunaSternhafen_Text_ParkSign:
	.string "STERNPARK\\n"
	.string "Bitte keine wilden Pokémon füttern!$"

HalunaSternhafen_Text_FerrySailor:
	.string "Hinter dem Hafen beginnt Route 8.\\n"
	.string "Ganz im Osten ragt die Himmelsinsel\\l"
	.string "aus dem Meer. Nur wer surfen kann,\\l"
	.string "kommt dorthin!$"

HalunaSternhafen_Text_Fisherman:
	.string "Im Hafenbecken beißen Agiluza und\\n"
	.string "Nigiragi. Manchmal sogar ein\\l"
	.string "Riesenfisch!$"

HalunaSternhafen_Text_Merchant:
	.string "Frische Beeren vom Markt! Leider\\n"
	.string "hat ein Squawkabilly die besten\\l"
	.string "schon gestohlen.$"

HalunaSternhafen_Text_Woman:
	.string "Nachts spiegeln sich die Sterne im\\n"
	.string "Hafenbecken. Daher hat die Stadt\\l"
	.string "ihren Namen.$"

HalunaSternhafen_Text_Kid:
	.string "Im Sternpark leben Alola-Mauzi.\\n"
	.string "Sie klauen mir immer die Snacks!$"

HalunaSternhafen_Text_OldMan:
	.string "Im Süden liegt die Wüste. Im Westen\\n"
	.string "an der Küste soll es eine Höhle aus\\l"
	.string "reinem Salz geben.$"
"""


def sternhafen_interiors():
    town, sec, mus = "MAP_HALUNA_STERNHAFEN", "MAPSEC_HALUNA_STERNHAFEN", "MUS_HALUNA_TOWN"
    pc = nurse_room("HalunaSternhafen_PokemonCenter_1F", "MAP_HALUNA_STERNHAFEN_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_STERNHAFEN", "OBJ_EVENT_GFX_SAILOR",
                    s("Seeleute aus dem ganzen Archipel", "lassen hier ihre Pokémon heilen.", "Es riecht immer nach Meer!"))
    P = "HalunaSternhafen_Mart"
    mart = interior(P, "MAP_HALUNA_STERNHAFEN_MART", "SlateportCity_Mart", town, 1, sec, "MUS_POKE_MART",
                    [npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 1, 3, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, P + "_EventScript_Clerk"),
                     npc("OBJ_EVENT_GFX_WOMAN_5", 5, 5, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, P + "_EventScript_Npc")],
                    scripts=mart_scripts(P, ["POKE_BALL", "GREAT_BALL", "ULTRA_BALL", "NET_BALL", "DIVE_BALL",
                                             "SUPER_POTION", "HYPER_POTION", "FULL_HEAL", "REVIVE",
                                             "ESCAPE_ROPE", "SUPER_REPEL", "MAX_REPEL"],
                                         s("Tauchbälle und Netzbälle sind", "hier der Renner. Logisch, bei", "so viel Wasser!")))
    hall = talk_room("HalunaSternhafen_Hafenhalle", "MAP_HALUNA_STERNHAFEN_HAFENHALLE", "SlateportCity_SternsShipyard_1F",
                     town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_SCIENTIST_1", 10, 7, "MOVEMENT_TYPE_FACE_DOWN",
         s("Wir bauen hier ein Schiff, das", "eines Tages bis zur Himmelsinsel", "segeln soll. Noch fehlt der Mast.")),
        ("OBJ_EVENT_GFX_SAILOR", 12, 11, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Ein Mantax hat unser letztes", "Boot bis in den Hafen gezogen.", "Ganz ohne Segel!")),
    ])
    h1 = talk_room("HalunaSternhafen_House1", "MAP_HALUNA_STERNHAFEN_HOUSE1", "SlateportCity_PokemonFanClub",
                   town, 3, sec, mus, [
        ("OBJ_EVENT_GFX_BEAUTY", 6, 2, "MOVEMENT_TYPE_FACE_DOWN",
         s("Willkommen im Sternenclub! Wir", "beobachten nachts den Himmel über", "dem Hafen.")),
        ("OBJ_EVENT_GFX_GIRL_3", 3, 9, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Letzte Woche fiel ein Meteno vom", "Himmel! Es lag mitten auf dem", "Marktplatz.")),
    ])
    h2 = talk_room("HalunaSternhafen_House2", "MAP_HALUNA_STERNHAFEN_HOUSE2", "SlateportCity_House",
                   town, 4, sec, mus, [
        ("OBJ_EVENT_GFX_FISHERMAN", 4, 4, "MOVEMENT_TYPE_FACE_DOWN",
         s("Mit der Superangel habe ich im", "Hafen ein Quabbel gefangen. Oder", "es hat mich gefangen.")),
    ])
    return [pc, mart, hall, h1, h2, sternhafen_arena()]



# --------------------------------------------------------------------------
# Salzhoehle - Hoehle mit Salzsee (Eingang auf Route 7) und Salzkristallkammer
# --------------------------------------------------------------------------
R111 = read_layout("Route111", 40, 140)
DESERT_CAVE = [[None, R111[84][28], R111[84][29], R111[84][30], None]] + cut(R111, 27, 85, 5, 3)  # door local (2, 3)
HTE = read_layout("ShoalCave_HighTideEntranceRoom", 35, 35)
CAVE_HOLE = cut(HTE, 5, 1, 3, 2)                 # dark passage in the north wall, warp at local (1, 1)
ICE = read_layout("ShoalCave_LowTideIceRoom", 20, 30)
ICE_LADDER = cut(ICE, 17, 9, 1, 2)               # ladder in the wall, warp at local (0, 1)


def salzhoehle():
    W, H = 32, 26
    floor_tiles = {0x201, 0x207, 0x211}
    walls = learn_walls(["LAYOUT_ANCIENT_TOMB", "LAYOUT_DESERT_RUINS", "LAYOUT_ISLAND_CAVE",
                         "LAYOUT_GRANITE_CAVE_1F", "LAYOUT_SEALED_CHAMBER_OUTER_ROOM", "LAYOUT_VICTORY_ROAD_B2F"],
                        floor_tiles | SEA_FAMILY)
    FLOOR = typ(0x201)
    ROCK = typ(0x212) if 0x212 in TYPICAL else walls.get(tuple([False] * 8), 0)
    floor = (cells_rect(12, 19, 8, 5)         # entrance hall
             | cells_rect(14, 16, 4, 3)       # passage north
             | cells_rect(2, 3, 26, 13)       # the hall of the salt lake
             | cells_rect(26, 2, 4, 4)        # niche with the passage to the crystal chamber
             | cells_rect(15, 24, 3, 1))      # exit
    lake = cells_rect(7, 6, 16, 7) - cells_rect(7, 6, 2, 2) - cells_rect(21, 11, 2, 2) - cells_rect(14, 9, 2, 1)
    c = Canvas(W, H, ROCK)
    wall_autotile(c, floor, walls, ROCK)
    for (x, y) in floor:
        c.set(x, y, FLOOR)
    vr = read_layout("VictoryRoad_B2F", 46, 31)
    VR = typ_in(vr)
    cave_water = {0x27B, 0x180, 0x181, 0x189, 0x190, 0x192, 0x198, 0x19A, 0x179}
    for (x, y) in lake:
        c.set(x, y, VR[0x27B])
    water_autotile(c, lake, learn_water([vr], cave_water | {0x0B9, 0x0BB, 0x0B3, 0x0BC, 0x374, 0x375, 0x376,
                                                            0x150, 0x151, 0x158, 0x159, 0x15A, 0x15B}, cave_water))
    for (x, y) in floor:                      # sandy shore below the water
        if (x, y - 1) in lake and (x, y) not in lake:
            c.set(x, y, VR[0x357])
    c.stamp(15, 24, RUIN_EXIT)
    c.stamp(27, 1, CAVE_HOLE)
    border = [[ROCK, ROCK], [ROCK, ROCK]]

    obj = [
        npc("OBJ_EVENT_GFX_HIKER", 18, 15, "MOVEMENT_TYPE_WANDER_AROUND", 2, 0, "HalunaSalzhoehle_EventScript_Hiker"),
        npc("OBJ_EVENT_GFX_FISHERMAN", 4, 9, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, "HalunaSalzhoehle_EventScript_Fisherman"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 3, 4, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 25, 14, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 13, 21, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    return dict(
        name="HalunaSalzhoehle", id="MAP_HALUNA_SALZHOEHLE",
        mapsec="MAPSEC_HALUNA_SALZHOEHLE", music="MUS_CAVE_OF_ORIGIN", map_type="MAP_TYPE_UNDERGROUND",
        secondary="gTileset_Cave", canvas=c, border=border, weather="WEATHER_NONE",
        objects=obj, bg=[], connections=[],
        warps=[door(16, 24, "MAP_HALUNA_ROUTE_7"),
               door(28, 2, "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER")],
        scripts=SALZHOEHLE_SCRIPTS,
    )


SALZHOEHLE_SCRIPTS = """HalunaSalzhoehle_MapScripts::
	.byte 0

HalunaSalzhoehle_EventScript_Hiker::
	msgbox HalunaSalzhoehle_Text_Hiker, MSGBOX_NPC
	end

HalunaSalzhoehle_EventScript_Fisherman::
	msgbox HalunaSalzhoehle_Text_Fisherman, MSGBOX_NPC
	end

HalunaSalzhoehle_Text_Hiker:
	.string "Die Wände hier sind aus reinem\\n"
	.string "Salz. Leck lieber nicht daran,\\l"
	.string "ich habe es schon probiert…$"

HalunaSalzhoehle_Text_Fisherman:
	.string "Der Salzsee ist so salzig, dass\\n"
	.string "man fast darauf laufen kann. Und\\l"
	.string "trotzdem beißt hier etwas an!$"
"""


def salzhoehle_kammer():
    W, H = 24, 22
    floor_tiles = {0x385, 0x387, 0x38F, 0x38E, 0x38C, 0x38D, 0x28F}
    walls = learn_walls(["LAYOUT_SHOAL_CAVE_LOW_TIDE_ICE_ROOM"], floor_tiles, min_count=1)
    I = typ_in(ICE)
    FLOOR = blk(0x385, 0, 3)
    ROCK = I[0x381] & ~(3 << 10) | (1 << 10)
    floor = (cells_rect(9, 2, 6, 5)           # below the ladder
             | cells_rect(2, 6, 20, 6)        # crystal hall
             | cells_rect(3, 12, 6, 7)        # west grotto
             | cells_rect(14, 12, 8, 8)       # east grotto
             | cells_rect(9, 15, 5, 3))       # connecting passage
    c = Canvas(W, H, ROCK)
    wall_autotile(c, floor, walls, ROCK)
    for (x, y) in floor:
        c.set(x, y, FLOOR)
    crystals = ((4, 7), (8, 10), (12, 8), (17, 7), (20, 10), (5, 15), (16, 14), (20, 18), (11, 3))
    for i, (x, y) in enumerate(crystals):
        c.set(x, y, I[0x37D] if i % 2 else I[0x37E])
    for x, y in ((6, 9), (15, 10), (18, 16), (4, 13)):
        c.set(x, y, I[0x28F])
    c.stamp(12, 0, ICE_LADDER)
    border = [[ROCK, ROCK], [ROCK, ROCK]]

    obj = [
        npc("OBJ_EVENT_GFX_SCIENTIST_1", 18, 13, "MOVEMENT_TYPE_FACE_LEFT", 0, 0, "HalunaSalzhoehleKammer_EventScript_Scientist"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 3, 17, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 20, 19, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 2, 7, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    return dict(
        name="HalunaSalzhoehle_Kristallkammer", id="MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER",
        mapsec="MAPSEC_HALUNA_SALZHOEHLE", music="MUS_CAVE_OF_ORIGIN", map_type="MAP_TYPE_UNDERGROUND",
        secondary="gTileset_Cave", canvas=c, border=border, weather="WEATHER_NONE", show_name=False,
        objects=obj, bg=[], connections=[],
        warps=[door(12, 1, "MAP_HALUNA_SALZHOEHLE", 1)],
        scripts=KAMMER_SCRIPTS,
    )


KAMMER_SCRIPTS = """HalunaSalzhoehle_Kristallkammer_MapScripts::
	.byte 0

HalunaSalzhoehleKammer_EventScript_Scientist::
	msgbox HalunaSalzhoehleKammer_Text_Scientist, MSGBOX_NPC
	end

HalunaSalzhoehleKammer_Text_Scientist:
	.string "Diese Kristalle sind Salz, das\\n"
	.string "über Jahrtausende gewachsen ist.\\p"
	.string "Die Pokémon hier fressen davon.\\n"
	.string "Deshalb sind sie so robust!$"
"""


# --------------------------------------------------------------------------
# Route 8 - Seeroute von Sternhafen nach Osten zur Himmelsinsel
# --------------------------------------------------------------------------
def route8():
    W, H = 72, 28
    c = Canvas(W, H, WATER)
    # a reef of rocks across the middle with three gaps to pass through
    for y in range(0, 28, 2):
        if y not in (6, 14, 22):
            c.stamp(34, y, SEA_ROCK)
    for x, y in ((8, 16), (14, 3), (21, 21), (27, 9), (44, 4), (49, 18), (56, 10), (62, 22), (66, 3), (40, 12)):
        c.stamp(x, y, SEA_ROCK)
    sandbank(c, 10, 9, 5)
    sandbank(c, 24, 15, 4)
    sandbank(c, 46, 23, 6)
    sandbank(c, 58, 6, 5)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SWIMMER_M", 18, 6, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute8_EventScript_SwimmerM", elevation=1),
        npc("OBJ_EVENT_GFX_SWIMMER_F", 38, 14, "MOVEMENT_TYPE_WANDER_UP_AND_DOWN", 0, 2, "HalunaRoute8_EventScript_SwimmerF", elevation=1),
        npc("OBJ_EVENT_GFX_FISHERMAN", 48, 23, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaRoute8_EventScript_Fisherman", elevation=3),
        npc("OBJ_EVENT_GFX_TUBER_F", 60, 6, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaRoute8_EventScript_Tuber", elevation=3),
    ]
    return dict(
        name="HalunaRoute8", id="MAP_HALUNA_ROUTE_8",
        mapsec="MAPSEC_HALUNA_ROUTE_8", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border, weather="WEATHER_SUNNY_CLOUDS",
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_STERNHAFEN", "offset": 0, "direction": "left"},
                     {"map": "MAP_HALUNA_HIMMELSPFAD", "offset": -22, "direction": "right"}],
        scripts=ROUTE8_SCRIPTS,
    )


ROUTE8_SCRIPTS = """HalunaRoute8_MapScripts::
	.byte 0

HalunaRoute8_EventScript_SwimmerM::
	msgbox HalunaRoute8_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute8_EventScript_SwimmerF::
	msgbox HalunaRoute8_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute8_EventScript_Fisherman::
	msgbox HalunaRoute8_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute8_EventScript_Tuber::
	msgbox HalunaRoute8_Text_Tuber, MSGBOX_NPC
	end

HalunaRoute8_Text_SwimmerM:
	.string "Mitten auf dem Meer liegt ein Riff.\\n"
	.string "Nur durch drei Lücken kommt man\\l"
	.string "auf die andere Seite!$"

HalunaRoute8_Text_SwimmerF:
	.string "Ich schwimme jeden Tag ein Stück\\n"
	.string "näher an die Himmelsinsel heran.\\l"
	.string "Irgendwann schaffe ich es!$"

HalunaRoute8_Text_Fisherman:
	.string "Hier draußen beißen Dragalge an.\\n"
	.string "Und wenn du richtig Glück hast,\\l"
	.string "sogar ein Dratini!$"

HalunaRoute8_Text_Tuber:
	.string "Von dieser Sandbank aus sieht man\\n"
	.string "die Wolken um den Gipfel der\\l"
	.string "Himmelsinsel!$"
"""


# --------------------------------------------------------------------------
# Himmelspfad - Bergpfad auf der Himmelsinsel, vom Strand hinauf zur Gipfelliga
# --------------------------------------------------------------------------
MPE = read_layout("MtPyre_Exterior", 38, 51)


def himmelspfad():
    W, H = 36, 50
    M = typ_in(MPE)
    walls = learn_walls(["LAYOUT_MT_PYRE_EXTERIOR", "LAYOUT_MT_PYRE_SUMMIT"],
                        {0x001, 0x004, 0x00D, 0x1E0, 0x1E2, 0x1D8, 0x1D9, 0x0AF, 0x0CF, 0x251, 0x121},
                        allowed=set(range(0x070, 0x0B0)))
    ROCK = M[0x071]
    beach = cells_rect(0, 38, W, 4)
    meadow = cells_rect(3, 28, 30, 9)
    middle = cells_rect(6, 17, 25, 8)
    upper = cells_rect(4, 6, 21, 7)
    summit = cells_rect(15, 0, 4, 6)
    stairs = cells_rect(16, 36, 2, 2) | cells_rect(26, 25, 2, 3) | cells_rect(8, 13, 2, 4)
    floor = beach | meadow | middle | upper | summit | stairs
    c = Canvas(W, H, ROCK)
    wall_autotile(c, floor, walls, ROCK)
    for (x, y) in floor:
        c.set(x, y, GRASS)
    for (x, y) in stairs:
        c.set(x, y, M[0x0AF] if x % 2 == 0 else M[0x0CF])
    # tall grass on every terrace
    c.rect(5, 30, 10, 6, TALL_GRASS)
    c.rect(21, 29, 11, 5, TALL_GRASS)
    c.rect(8, 19, 12, 5, TALL_GRASS)
    c.rect(5, 7, 7, 4, TALL_GRASS)
    # a cold mountain lake on the upper terrace
    patch(c, 14, 7, 8, 5, POND)
    for x, y in ((24, 18), (29, 22), (4, 34), (30, 35), (23, 11), (28, 20), (32, 30)):
        c.set(x, y, FLOWERS)
    # beach and the sea (Route 8 arrives from the west)
    c.rect(0, 38, W, 4, SAND)
    c.rect(0, 42, W, 1, SHORE_TOP)
    c.rect(0, 43, W, H - 43, WATER)
    c.stamp(28, 45, SEA_ROCK)
    c.stamp(6, 46, SEA_ROCK)
    c.set(15, 38, SIGN)
    border = [[ROCK, ROCK], [ROCK, ROCK]]

    obj = [
        npc("OBJ_EVENT_GFX_HIKER", 24, 32, "MOVEMENT_TYPE_WANDER_AROUND", 2, 1, "HalunaHimmelspfad_EventScript_Hiker"),
        npc("OBJ_EVENT_GFX_BLACK_BELT", 22, 21, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaHimmelspfad_EventScript_BlackBelt"),
        npc("OBJ_EVENT_GFX_EXPERT_F", 13, 9, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, "HalunaHimmelspfad_EventScript_Expert"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 32, 28, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 6, 22, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 23, 6, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    bg = [sign(15, 38, "HalunaHimmelspfad_EventScript_Sign")]
    return dict(
        name="HalunaHimmelspfad", id="MAP_HALUNA_HIMMELSPFAD",
        mapsec="MAPSEC_HALUNA_HIMMELSPFAD", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Facility", canvas=c, border=border, weather="WEATHER_FOG_HORIZONTAL",
        objects=obj, warps=[], bg=bg,
        connections=[{"map": "MAP_HALUNA_ROUTE_8", "offset": 22, "direction": "left"},
                     {"map": "MAP_HALUNA_GIPFELLIGA", "offset": 0, "direction": "up"}],
        scripts=HIMMELSPFAD_SCRIPTS,
    )


HIMMELSPFAD_SCRIPTS = """HalunaHimmelspfad_MapScripts::
	.byte 0

HalunaHimmelspfad_EventScript_Sign::
	msgbox HalunaHimmelspfad_Text_Sign, MSGBOX_SIGN
	end

HalunaHimmelspfad_EventScript_Hiker::
	msgbox HalunaHimmelspfad_Text_Hiker, MSGBOX_NPC
	end

HalunaHimmelspfad_EventScript_BlackBelt::
	msgbox HalunaHimmelspfad_Text_BlackBelt, MSGBOX_NPC
	end

HalunaHimmelspfad_EventScript_Expert::
	msgbox HalunaHimmelspfad_Text_Expert, MSGBOX_NPC
	end

HalunaHimmelspfad_Text_Sign:
	.string "HIMMELSPFAD\\n"
	.string "Norden: GIPFELLIGA\\l"
	.string "Nur für Trainer mit acht Siegeln!$"

HalunaHimmelspfad_Text_Hiker:
	.string "Je höher man steigt, desto dichter\\n"
	.string "wird der Nebel. Und desto stärker\\l"
	.string "werden die Pokémon!$"

HalunaHimmelspfad_Text_BlackBelt:
	.string "Ich trainiere hier mit einem\\n"
	.string "Grandiras. Seine Schuppen klingen\\l"
	.string "wie Becken beim Kampf!$"

HalunaHimmelspfad_Text_Expert:
	.string "In diesem Bergsee leben Dratini.\\n"
	.string "Man sagt, sie seien vom Himmel\\l"
	.string "gefallen wie Meteno.$"
"""


# --------------------------------------------------------------------------
# Gipfelliga - die Pokemon-Liga auf dem Gipfel der Himmelsinsel
# --------------------------------------------------------------------------
EG = read_layout("EverGrandeCity", 40, 80)
LEAGUE_HALL = cut(EG, 13, 0, 11, 10)        # league building with its forecourt, door at local (5, 5)
LEAGUE_ARCH = cut(EG, 15, 11, 6, 3)         # stone arch over the path
LEAGUE_PC = cut(EG, 26, 45, 4, 4)           # door at local (1, 3)


def gipfelliga():
    W, H = 32, 30
    E = typ_in(EG)
    walls = learn_walls(["LAYOUT_EVER_GRANDE_CITY"],
                        {0x001, 0x003, 0x00E, 0x016, 0x0C6, 0x23D, 0x27C} | set(range(0x288, 0x290)),
                        allowed=set(range(0x070, 0x0B0)))
    ROCK = E[0x071]
    floor = (cells_rect(11, 0, 11, 10)        # league building and forecourt
             | cells_rect(3, 10, 26, 16)      # the summit plateau
             | cells_rect(15, 26, 4, 4))      # path down to the Himmelspfad (x 15-18)
    c = Canvas(W, H, ROCK)
    wall_autotile(c, floor, walls, ROCK)
    for (x, y) in floor:
        c.set(x, y, GRASS)
    # flower beds left and right of the path
    beds = (cells_rect(4, 11, 9, 14) | cells_rect(20, 11, 8, 6) | cells_rect(26, 17, 2, 8)
            | cells_rect(20, 24, 6, 1))
    for (x, y) in beds:
        c.set(x, y, E[0x288 + (y - x + 2) % 8])
    # brick path from the Himmelspfad up to the league, with a branch to the Pokemon Center
    path = cells_rect(16, 10, 2, 20) | cells_rect(15, 26, 4, 4) | cells_rect(18, 22, 6, 2)
    for (x, y) in path:
        c.set(x, y, E[0x23D])
    c.stamp(11, 0, LEAGUE_HALL)               # door (16, 5)
    c.stamp(14, 15, LEAGUE_ARCH)
    c.stamp(21, 18, LEAGUE_PC)                # door (22, 21)
    c.set(14, 25, SIGN)
    border = [[ROCK, ROCK], [ROCK, ROCK]]

    obj = [
        npc("OBJ_EVENT_GFX_COOLTRAINER_M", 13, 12, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, "HalunaGipfelliga_EventScript_CooltrainerM"),
        npc("OBJ_EVENT_GFX_COOLTRAINER_F", 19, 20, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaGipfelliga_EventScript_CooltrainerF"),
        npc("OBJ_EVENT_GFX_OLD_MAN", 18, 27, "MOVEMENT_TYPE_FACE_LEFT", 0, 0, "HalunaGipfelliga_EventScript_OldMan"),
    ]
    bg = [
        sign(14, 25, "HalunaGipfelliga_EventScript_Sign"),
        sign(23, 21, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaGipfelliga", id="MAP_HALUNA_GIPFELLIGA",
        mapsec="MAPSEC_HALUNA_GIPFELLIGA", music="MUS_EVER_GRANDE", map_type="MAP_TYPE_CITY",
        secondary="gTileset_EverGrande", canvas=c, border=border, weather="WEATHER_SUNNY_CLOUDS",
        objects=obj, bg=bg,
        warps=[door(16, 5, "MAP_HALUNA_GIPFELLIGA_HALLE"),
               door(22, 21, "MAP_HALUNA_GIPFELLIGA_POKEMON_CENTER_1F")],
        connections=[{"map": "MAP_HALUNA_HIMMELSPFAD", "offset": 0, "direction": "down"}],
        scripts=GIPFELLIGA_SCRIPTS,
    )


GIPFELLIGA_SCRIPTS = """HalunaGipfelliga_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaGipfelliga_OnTransition
	.byte 0

HalunaGipfelliga_OnTransition:
	setflag FLAG_VISITED_HALUNA_GIPFELLIGA
	end

HalunaGipfelliga_EventScript_Sign::
	msgbox HalunaGipfelliga_Text_Sign, MSGBOX_SIGN
	end

HalunaGipfelliga_EventScript_CooltrainerM::
	msgbox HalunaGipfelliga_Text_CooltrainerM, MSGBOX_NPC
	end

HalunaGipfelliga_EventScript_CooltrainerF::
	msgbox HalunaGipfelliga_Text_CooltrainerF, MSGBOX_NPC
	end

HalunaGipfelliga_EventScript_OldMan::
	msgbox HalunaGipfelliga_Text_OldMan, MSGBOX_NPC
	end

HalunaGipfelliga_Text_Sign:
	.string "GIPFELLIGA\\n"
	.string "“Über den Wolken wartet der Titel.”$"

HalunaGipfelliga_Text_CooltrainerM:
	.string "Ich habe alle fünf Inseln bereist,\\n"
	.string "um hier oben zu stehen. Und jetzt\\l"
	.string "zittern mir die Knie…$"

HalunaGipfelliga_Text_CooltrainerF:
	.string "Die Blumen hier oben blühen das\\n"
	.string "ganze Jahr. Die Wolken geben ihnen\\l"
	.string "genug Wasser.$"

HalunaGipfelliga_Text_OldMan:
	.string "Von hier oben sieht man das ganze\\n"
	.string "Haluna-Archipel. Jede Insel hat\\l"
	.string "ihre eigenen Pokémon!$"
"""


def gipfelliga_interiors():
    town, sec = "MAP_HALUNA_GIPFELLIGA", "MAPSEC_HALUNA_GIPFELLIGA"
    pc = nurse_room("HalunaGipfelliga_PokemonCenter_1F", "MAP_HALUNA_GIPFELLIGA_POKEMON_CENTER_1F",
                    town, 1, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_GIPFELLIGA", "OBJ_EVENT_GFX_COOLTRAINER_F",
                    s("Wer die Gipfelliga herausfordert,", "sollte vorher gut ausruhen.", "Hier oben ist die Luft dünn!"))
    P = "HalunaGipfelliga_Halle"
    nurse = npc("OBJ_EVENT_GFX_NURSE", 3, 2, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, P + "_EventScript_Nurse")
    nurse["local_id"] = "LOCALID_HALUNA_GIPFELLIGA_HALLE_NURSE"
    scripts = mart_scripts(P, ["ULTRA_BALL", "HYPER_POTION", "MAX_POTION", "FULL_RESTORE", "FULL_HEAL",
                               "REVIVE", "MAX_REPEL"],
                           s("Nur wer alle acht Inselsiegel des", "Archipels besitzt, darf zu den", "TOP VIER."))
    # the guards step away (hidden by FLAG_TEMP_1) once the player has all eight badges
    scripts = scripts.replace(f"{P}_MapScripts::\n\t.byte 0\n", f"""{P}_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, {P}_OnTransition
	.byte 0

{P}_OnTransition:
	setrespawn HEAL_LOCATION_HALUNA_GIPFELLIGA
	goto_if_unset FLAG_BADGE01_GET, {P}_EventScript_End
	goto_if_unset FLAG_BADGE02_GET, {P}_EventScript_End
	goto_if_unset FLAG_BADGE03_GET, {P}_EventScript_End
	goto_if_unset FLAG_BADGE04_GET, {P}_EventScript_End
	goto_if_unset FLAG_BADGE05_GET, {P}_EventScript_End
	goto_if_unset FLAG_BADGE06_GET, {P}_EventScript_End
	goto_if_unset FLAG_BADGE07_GET, {P}_EventScript_End
	goto_if_unset FLAG_BADGE08_GET, {P}_EventScript_End
	setflag FLAG_TEMP_1
	setflag FLAG_ENTERED_ELITE_FOUR
{P}_EventScript_End:
	end
""", 1)
    assert "_OnTransition" in scripts
    scripts += """
HalunaGipfelliga_Halle_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_HALUNA_GIPFELLIGA_HALLE_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end
"""
    hall = interior(P, "MAP_HALUNA_GIPFELLIGA_HALLE", "EverGrandeCity_PokemonLeague_1F", town, 0, sec,
                    "MUS_VICTORY_ROAD",
                    [nurse,
                     npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 16, 2, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, P + "_EventScript_Clerk"),
                     npc("OBJ_EVENT_GFX_MAN_3", 9, 2, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, P + "_EventScript_Npc", flag="FLAG_TEMP_1"),
                     npc("OBJ_EVENT_GFX_MAN_3", 10, 2, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, P + "_EventScript_Npc", flag="FLAG_TEMP_1")],
                    links={"MAP_EVER_GRANDE_CITY_HALL5": "MAP_EVER_GRANDE_CITY_HALL5"},
                    scripts=scripts)
    return [pc, hall]


# --------------------------------------------------------------------------
# Zusatzinsel Perleninsel: Perlendorf - Perlentaucherdorf mit dem Eingang zur Mondgrotte
# --------------------------------------------------------------------------
R106 = read_layout("Route106", 80, 20)
CAVE_ROCK = cut(R106, 40, 12, 11, 5)          # rock on the beach with a cave mouth, door at local (8, 4)
CAVE_ROCK[0][0] = None                         # that corner piece still had a bit of sea in it


def perlendorf():
    W, H = 30, 26
    c = Canvas(W, H, SAND)
    c.rect(0, 0, W, 4, WATER)
    c.rect(0, 4, W, 1, SANDBANK_TOP[1])       # north beach, the sea above it
    c.rect(0, 5, 2, 15, tree)
    c.rect(W - 2, 5, 2, 15, tree)
    c.stamp(3, 5, CAVE_ROCK)                  # Mondgrotte, door (11, 9)
    c.stamp(16, 6, POKECENTER)                # door (17, 9)
    c.stamp(21, 6, HOUSE_SMALL)               # door (22, 9)
    c.stamp(3, 12, HALL)                      # Perlenhalle, door (5, 15)
    c.stamp(9, 12, HOUSE_SMALL_2)             # door (10, 15)
    # palm meadow with tall grass in the south-east
    c.rect(16, 11, 12, 7, GRASS)
    c.rect(17, 12, 10, 5, TALL_GRASS)
    c.stamp(21, 12, GYM_BUILDING)             # Arena, door (24, 16)
    for x, y in ((16, 11), (27, 11), (16, 17), (27, 17)):
        c.set(x, y, tree(x, y))
    for x, y in ((14, 12), (2, 18), (24, 19), (14, 6)):
        c.set(x, y, BOULDER)
    c.set(14, 10, SIGN)
    # south beach and the sea with the pearl divers' jetty
    c.rect(0, 20, W, 1, SHORE_TOP)
    c.rect(0, 21, W, H - 21, WATER)
    c.stamp(12, 20, DOCK)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SWIMMER_F", 18, 23, "MOVEMENT_TYPE_WANDER_AROUND", 2, 1, "HalunaPerlendorf_EventScript_Diver", elevation=1),
        npc("OBJ_EVENT_GFX_OLD_WOMAN", 7, 17, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaPerlendorf_EventScript_OldWoman"),
        npc("OBJ_EVENT_GFX_LITTLE_BOY", 20, 18, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 2, 0, "HalunaPerlendorf_EventScript_Boy"),
        npc("OBJ_EVENT_GFX_HIKER", 12, 10, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaPerlendorf_EventScript_Hiker"),
    ]
    bg = [
        sign(14, 10, "HalunaPerlendorf_EventScript_TownSign"),
        sign(18, 9, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaPerlendorf", id="MAP_HALUNA_PERLENDORF",
        mapsec="MAPSEC_HALUNA_PERLENDORF", music="MUS_HALUNA_TOWN", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, bg=bg,
        warps=[door(17, 9, "MAP_HALUNA_PERLENDORF_POKEMON_CENTER_1F"),
               door(22, 9, "MAP_HALUNA_PERLENDORF_HOUSE1"),
               door(5, 15, "MAP_HALUNA_PERLENDORF_PERLENHALLE"),
               door(10, 15, "MAP_HALUNA_PERLENDORF_HOUSE2"),
               door(11, 9, "MAP_HALUNA_MONDGROTTE"),
               door(24, 16, "MAP_HALUNA_PERLENDORF_ARENA")],
        connections=[{"map": "MAP_HALUNA_ROUTE_9", "offset": 0, "direction": "right"}],
        scripts=PERLENDORF_SCRIPTS,
    )


PERLENDORF_SCRIPTS = """HalunaPerlendorf_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaPerlendorf_OnTransition
	.byte 0

HalunaPerlendorf_OnTransition:
	setflag FLAG_VISITED_HALUNA_PERLENDORF
	end

HalunaPerlendorf_EventScript_TownSign::
	msgbox HalunaPerlendorf_Text_TownSign, MSGBOX_SIGN
	end

HalunaPerlendorf_EventScript_Diver::
	msgbox HalunaPerlendorf_Text_Diver, MSGBOX_NPC
	end

HalunaPerlendorf_EventScript_OldWoman::
	msgbox HalunaPerlendorf_Text_OldWoman, MSGBOX_NPC
	end

HalunaPerlendorf_EventScript_Boy::
	msgbox HalunaPerlendorf_Text_Boy, MSGBOX_NPC
	end

HalunaPerlendorf_EventScript_Hiker::
	msgbox HalunaPerlendorf_Text_Hiker, MSGBOX_NPC
	end

HalunaPerlendorf_Text_TownSign:
	.string "PERLENDORF\\n"
	.string "“Jede Welle bringt eine Perle.”$"

HalunaPerlendorf_Text_Diver:
	.string "Ich tauche jeden Morgen nach\\n"
	.string "Perlen. Die Perlu hier helfen mir\\l"
	.string "beim Suchen!$"

HalunaPerlendorf_Text_OldWoman:
	.string "Früher kamen Händler von allen\\n"
	.string "Inseln, um unsere Perlen zu kaufen.\\l"
	.string "Heute kommen nur noch Trainer.$"

HalunaPerlendorf_Text_Boy:
	.string "Im hohen Gras wohnen Krabbox! Sie\\n"
	.string "boxen gegen die Palmen, bis die\\l"
	.string "Kokosnüsse fallen.$"

HalunaPerlendorf_Text_Hiker:
	.string "In der Höhle da drüben leuchtet\\n"
	.string "nachts etwas wie der Mond. Man\\l"
	.string "nennt sie die Mondgrotte.$"
"""


def perlendorf_interiors():
    town, sec, mus = "MAP_HALUNA_PERLENDORF", "MAPSEC_HALUNA_PERLENDORF", "MUS_HALUNA_TOWN"
    pc = nurse_room("HalunaPerlendorf_PokemonCenter_1F", "MAP_HALUNA_PERLENDORF_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_PERLENDORF", "OBJ_EVENT_GFX_SWIMMER_F",
                    s("Nach dem Tauchen ruhen sich meine", "Pokémon hier aus. Schwester Joy", "kennt uns schon alle!"))
    h1 = talk_room("HalunaPerlendorf_House1", "MAP_HALUNA_PERLENDORF_HOUSE1", "DewfordTown_House1",
                   town, 1, sec, mus, [
        ("OBJ_EVENT_GFX_FISHERMAN", 3, 3, "MOVEMENT_TYPE_FACE_DOWN",
         s("Liebiskus schwimmen immer zu", "zweit. Wenn du eines siehst, ist", "das andere nicht weit!")),
    ])
    hall = talk_room("HalunaPerlendorf_Perlenhalle", "MAP_HALUNA_PERLENDORF_PERLENHALLE", "DewfordTown_Hall",
                     town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_BEAUTY", 5, 2, "MOVEMENT_TYPE_FACE_DOWN",
         s("Willkommen in der Perlenhalle!", "Hier zeigen wir die schönsten", "Perlen des Archipels.")),
        ("OBJ_EVENT_GFX_OLD_MAN", 9, 3, "MOVEMENT_TYPE_FACE_DOWN",
         s("Diese riesige Perle hat ein Perlu", "über hundert Jahre lang gehütet.", "Sie leuchtet sogar im Dunkeln!")),
        ("OBJ_EVENT_GFX_TWIN", 12, 3, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Ich will auch Perlentaucherin", "werden! Aber erst lerne ich", "schwimmen.")),
    ])
    h2 = talk_room("HalunaPerlendorf_House2", "MAP_HALUNA_PERLENDORF_HOUSE2", "DewfordTown_House2",
                   town, 3, sec, mus, [
        ("OBJ_EVENT_GFX_WOMAN_2", 2, 3, "MOVEMENT_TYPE_FACE_DOWN",
         s("Mein Corasonn hat sich in die", "Lagune verliebt. Es will gar nicht", "mehr nach Hause kommen.")),
    ])
    return [pc, h1, hall, h2, perlendorf_arena()]


# --------------------------------------------------------------------------
# Route 9 - Seeroute von Perlendorf nach Osten zu Route 4
# --------------------------------------------------------------------------
def route9():
    W, H = 48, 26
    c = Canvas(W, H, WATER)
    # two diagonal rock chains that form a winding channel
    for i in range(6):
        c.stamp(10 + i * 2, 2 + i * 3, SEA_ROCK)
        c.stamp(30 - i * 2, 6 + i * 3, SEA_ROCK)
    for x, y in ((4, 20), (22, 1), (40, 4), (43, 18), (36, 23), (6, 8)):
        c.stamp(x, y, SEA_ROCK)
    sandbank(c, 3, 13, 5)
    sandbank(c, 20, 21, 6)
    sandbank(c, 37, 11, 5)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SWIMMER_F", 16, 6, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute9_EventScript_SwimmerF", elevation=1),
        npc("OBJ_EVENT_GFX_SWIMMER_M", 33, 18, "MOVEMENT_TYPE_WANDER_UP_AND_DOWN", 0, 2, "HalunaRoute9_EventScript_SwimmerM", elevation=1),
        npc("OBJ_EVENT_GFX_FISHERMAN", 39, 11, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaRoute9_EventScript_Fisherman", elevation=3),
        npc("OBJ_EVENT_GFX_TUBER_M", 5, 13, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, "HalunaRoute9_EventScript_Tuber", elevation=3),
    ]
    return dict(
        name="HalunaRoute9", id="MAP_HALUNA_ROUTE_9",
        mapsec="MAPSEC_HALUNA_ROUTE_9", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_PERLENDORF", "offset": 0, "direction": "left"},
                     {"map": "MAP_HALUNA_ROUTE_4", "offset": -10, "direction": "right"}],
        scripts=ROUTE9_SCRIPTS,
    )


ROUTE9_SCRIPTS = """HalunaRoute9_MapScripts::
	.byte 0

HalunaRoute9_EventScript_SwimmerF::
	msgbox HalunaRoute9_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute9_EventScript_SwimmerM::
	msgbox HalunaRoute9_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute9_EventScript_Fisherman::
	msgbox HalunaRoute9_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute9_EventScript_Tuber::
	msgbox HalunaRoute9_Text_Tuber, MSGBOX_NPC
	end

HalunaRoute9_Text_SwimmerF:
	.string "Die Felsen hier bilden einen\\n"
	.string "Kanal. Folge ihm, dann kommst du\\l"
	.string "sicher nach Perlendorf!$"

HalunaRoute9_Text_SwimmerM:
	.string "Nachts leuchten hier Lampi unter\\n"
	.string "Wasser. Es sieht aus wie ein\\l"
	.string "Sternenhimmel im Meer!$"

HalunaRoute9_Text_Fisherman:
	.string "Mit der Superangel habe ich hier\\n"
	.string "schon ein Wailord gesehen. Gefangen\\l"
	.string "habe ich es natürlich nicht…$"

HalunaRoute9_Text_Tuber:
	.string "Ich warte auf die Ebbe. Dann kann\\n"
	.string "ich bis nach Perlendorf laufen!\\l"
	.string "…Glaube ich.$"
"""


# --------------------------------------------------------------------------
# Mondgrotte - Hoehle unter der Perleninsel mit einem runden "Mondsee"
# --------------------------------------------------------------------------
def mondgrotte():
    W, H = 30, 28
    floor_tiles = {0x201, 0x207, 0x211}
    walls = learn_walls(["LAYOUT_ANCIENT_TOMB", "LAYOUT_DESERT_RUINS", "LAYOUT_ISLAND_CAVE",
                         "LAYOUT_GRANITE_CAVE_1F", "LAYOUT_SEALED_CHAMBER_OUTER_ROOM", "LAYOUT_VICTORY_ROAD_B2F"],
                        floor_tiles | SEA_FAMILY)
    FLOOR = typ(0x201)
    ROCK = typ(0x212) if 0x212 in TYPICAL else walls.get(tuple([False] * 8), 0)
    cx, cy = 15, 12
    floor, lake = set(), set()
    for y in range(H):
        for x in range(W):
            outer = ((x + 0.5 - cx) / 12.5) ** 2 + ((y + 0.5 - cy) / 9.5) ** 2
            moon = ((x + 0.5 - cx) / 7.0) ** 2 + ((y + 0.5 - cy) / 5.0) ** 2
            isle = ((x + 0.5 - cx) / 2.2) ** 2 + ((y + 0.5 - cy) / 1.6) ** 2
            if outer < 1:
                floor.add((x, y))
                if moon < 1 and isle >= 1:
                    lake.add((x, y))
    floor |= cells_rect(14, 21, 3, 6)         # passage to the exit
    c = Canvas(W, H, ROCK)
    wall_autotile(c, floor, walls, ROCK)
    for (x, y) in floor:
        c.set(x, y, FLOOR)
    vr = read_layout("VictoryRoad_B2F", 46, 31)
    VR = typ_in(vr)
    cave_water = {0x27B, 0x180, 0x181, 0x189, 0x190, 0x192, 0x198, 0x19A, 0x179}
    for (x, y) in lake:
        c.set(x, y, VR[0x27B])
    water_autotile(c, lake, learn_water([vr], cave_water | {0x0B9, 0x0BB, 0x0B3, 0x0BC, 0x374, 0x375, 0x376,
                                                            0x150, 0x151, 0x158, 0x159, 0x15A, 0x15B}, cave_water))
    for (x, y) in floor:
        if (x, y - 1) in lake and (x, y) not in lake:
            c.set(x, y, VR[0x357])
    c.stamp(14, 26, RUIN_EXIT)
    border = [[ROCK, ROCK], [ROCK, ROCK]]

    obj = [
        npc("OBJ_EVENT_GFX_PSYCHIC_M", 15, 12, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaMondgrotte_EventScript_Psychic"),
        npc("OBJ_EVENT_GFX_HEX_MANIAC", 21, 19, "MOVEMENT_TYPE_FACE_LEFT", 0, 0, "HalunaMondgrotte_EventScript_HexManiac"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 8, 5, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 24, 17, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 5, 16, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    return dict(
        name="HalunaMondgrotte", id="MAP_HALUNA_MONDGROTTE",
        mapsec="MAPSEC_HALUNA_MONDGROTTE", music="MUS_RG_SEVII_CAVE", map_type="MAP_TYPE_UNDERGROUND",
        secondary="gTileset_Cave", canvas=c, border=border, weather="WEATHER_NONE",
        objects=obj, bg=[], connections=[],
        warps=[door(15, 26, "MAP_HALUNA_PERLENDORF", 4)],
        scripts=MONDGROTTE_SCRIPTS,
    )


MONDGROTTE_SCRIPTS = """HalunaMondgrotte_MapScripts::
	.byte 0

HalunaMondgrotte_EventScript_Psychic::
	msgbox HalunaMondgrotte_Text_Psychic, MSGBOX_NPC
	end

HalunaMondgrotte_EventScript_HexManiac::
	msgbox HalunaMondgrotte_Text_HexManiac, MSGBOX_NPC
	end

HalunaMondgrotte_Text_Psychic:
	.string "Diese kleine Insel liegt genau in\\n"
	.string "der Mitte des Mondsees. Bei\\l"
	.string "Vollmond tanzen hier Piepi!$"

HalunaMondgrotte_Text_HexManiac:
	.string "Hihihi… In der Dunkelheit leuchten\\n"
	.string "Lunastein und Sonnfel. Aber nie\\l"
	.string "beide gleichzeitig…$"
"""


# --------------------------------------------------------------------------
# Zusatzinsel Blueteninsel: Bluetenhain - Dorf zwischen Blumenwiesen
# --------------------------------------------------------------------------
PB = read_layout("PetalburgCity", 30, 30)
FLOWER_PC = cut(PB, 19, 13, 4, 4)         # door at local (1, 3)
FLOWER_MART = MART                         # Oldale's mart, same tileset; door at local (1, 3)
FLOWER_HOUSE_A = cut(PB, 9, 16, 4, 4)     # door at local (1, 3)
FLOWER_HOUSE_B = cut(PB, 19, 21, 4, 4)    # door at local (1, 3)


def bluetenhain():
    W, H = 32, 30
    c = Canvas(W, H, GRASS)
    c.rect(0, 0, W, 2, forest)
    c.rect(0, 2, 2, 23, forest)
    c.rect(W - 2, 2, 2, 23, forest)
    # sandy paths: down the middle to the beach, and two cross streets
    paths = (cells_rect(14, 2, 2, 23) | cells_rect(4, 12, 24, 2) | cells_rect(4, 19, 24, 2)
             | cells_rect(10, 11, 1, 1) | cells_rect(19, 11, 1, 1))
    autotile(c, paths, SAND_PATCH)
    c.stamp(9, 8, FLOWER_PC)              # door (10, 11)
    c.stamp(18, 8, FLOWER_MART)           # door (19, 11)
    c.stamp(5, 15, FLOWER_HOUSE_A)        # door (6, 18)
    c.stamp(22, 15, FLOWER_HOUSE_B)       # door (23, 18)
    # pond in the north-west, flower beds and the big blossom meadows (tall grass)
    patch(c, 3, 3, 8, 4, POND)
    for x in range(18, 28):
        for y in (4, 5):
            c.set(x, y, FLOWERS)
    c.rect(3, 21, 10, 3, TALL_GRASS)
    c.rect(18, 21, 10, 3, TALL_GRASS)
    for x, y in ((3, 14), (12, 15), (17, 15), (28, 14), (12, 22), (17, 22), (3, 10), (27, 10), (21, 7), (13, 6)):
        c.set(x, y, FLOWERS)
    c.set(16, 3, SIGN)
    # beach and the sea in the south (Route 10 leaves to the south)
    c.rect(0, 24, W, 1, SAND)
    c.rect(0, 25, W, 1, SHORE_TOP)
    c.rect(0, 26, W, H - 26, WATER)
    for x in (14, 15):
        c.set(x, 24, SAND)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_LASS", 22, 6, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 3, 0, "HalunaBluetenhain_EventScript_Lass"),
        npc("OBJ_EVENT_GFX_OLD_WOMAN", 11, 5, "MOVEMENT_TYPE_FACE_LEFT", 0, 0, "HalunaBluetenhain_EventScript_OldWoman"),
        npc("OBJ_EVENT_GFX_BUG_CATCHER", 8, 20, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 2, 0, "HalunaBluetenhain_EventScript_BugCatcher"),
        npc("OBJ_EVENT_GFX_GIRL_3", 25, 13, "MOVEMENT_TYPE_WANDER_AROUND", 1, 0, "HalunaBluetenhain_EventScript_Girl"),
    ]
    bg = [
        sign(16, 3, "HalunaBluetenhain_EventScript_TownSign"),
        sign(11, 11, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
        sign(20, 11, "Common_EventScript_ShowPokemartSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaBluetenhain", id="MAP_HALUNA_BLUETENHAIN",
        mapsec="MAPSEC_HALUNA_BLUETENHAIN", music="MUS_HALUNA_TOWN", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Petalburg", canvas=c, border=border,
        objects=obj, bg=bg,
        warps=[door(10, 11, "MAP_HALUNA_BLUETENHAIN_POKEMON_CENTER_1F"),
               door(19, 11, "MAP_HALUNA_BLUETENHAIN_MART"),
               door(6, 18, "MAP_HALUNA_BLUETENHAIN_HOUSE1"),
               door(23, 18, "MAP_HALUNA_BLUETENHAIN_HOUSE2")],
        connections=[{"map": "MAP_HALUNA_ROUTE_10", "offset": 0, "direction": "down"}],
        scripts=BLUETENHAIN_SCRIPTS,
    )


BLUETENHAIN_SCRIPTS = """HalunaBluetenhain_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaBluetenhain_OnTransition
	.byte 0

HalunaBluetenhain_OnTransition:
	setflag FLAG_VISITED_HALUNA_BLUETENHAIN
	end

HalunaBluetenhain_EventScript_TownSign::
	msgbox HalunaBluetenhain_Text_TownSign, MSGBOX_SIGN
	end

HalunaBluetenhain_EventScript_Lass::
	msgbox HalunaBluetenhain_Text_Lass, MSGBOX_NPC
	end

HalunaBluetenhain_EventScript_OldWoman::
	msgbox HalunaBluetenhain_Text_OldWoman, MSGBOX_NPC
	end

HalunaBluetenhain_EventScript_BugCatcher::
	msgbox HalunaBluetenhain_Text_BugCatcher, MSGBOX_NPC
	end

HalunaBluetenhain_EventScript_Girl::
	msgbox HalunaBluetenhain_Text_Girl, MSGBOX_NPC
	end

HalunaBluetenhain_Text_TownSign:
	.string "BLÜTENHAIN\\n"
	.string "“Hier blüht es das ganze Jahr.”$"

HalunaBluetenhain_Text_Lass:
	.string "Jede Blume hier hat ihr eigenes\\n"
	.string "Flabébé. Ich habe schon fünf\\l"
	.string "Farben gezählt!$"

HalunaBluetenhain_Text_OldWoman:
	.string "Im Teich wachsen Seerosen. Darauf\\n"
	.string "sitzen manchmal Loturzel und\\l"
	.string "sonnen sich.$"

HalunaBluetenhain_Text_BugCatcher:
	.string "In den Blumenwiesen leben Wommel!\\n"
	.string "Sie sind winzig, aber stechen\\l"
	.string "ganz schön zu.$"

HalunaBluetenhain_Text_Girl:
	.string "Ein Curelei hat mir einen\\n"
	.string "Blumenkranz geschenkt. Ich trage\\l"
	.string "ihn jeden Tag!$"
"""


def bluetenhain_interiors():
    town, sec, mus = "MAP_HALUNA_BLUETENHAIN", "MAPSEC_HALUNA_BLUETENHAIN", "MUS_HALUNA_TOWN"
    pc = nurse_room("HalunaBluetenhain_PokemonCenter_1F", "MAP_HALUNA_BLUETENHAIN_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_BLUETENHAIN", "OBJ_EVENT_GFX_LASS",
                    s("Schwester Joy stellt jeden Tag", "frische Blumen auf den Tresen.", "Das beruhigt die Pokémon!"))
    P = "HalunaBluetenhain_Mart"
    mart = interior(P, "MAP_HALUNA_BLUETENHAIN_MART", "PetalburgCity_Mart", town, 1, sec, "MUS_POKE_MART",
                    [npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 1, 3, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, P + "_EventScript_Clerk"),
                     npc("OBJ_EVENT_GFX_WOMAN_2", 5, 5, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, P + "_EventScript_Npc")],
                    scripts=mart_scripts(P, ["POKE_BALL", "GREAT_BALL", "ULTRA_BALL", "NEST_BALL", "SUPER_POTION",
                                             "HYPER_POTION", "FULL_HEAL", "REVIVE", "SUPER_REPEL", "MAX_REPEL"],
                                         s("Nestbälle fangen junge Pokémon", "besonders gut. Perfekt für die", "Blumenwiesen!")))
    h1 = talk_room("HalunaBluetenhain_House1", "MAP_HALUNA_BLUETENHAIN_HOUSE1", "PetalburgCity_House1",
                   town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_OLD_MAN", 3, 3, "MOVEMENT_TYPE_FACE_DOWN",
         s("Ich züchte Blumen, seit ich ein", "kleiner Junge war. Mein Fruyal", "hilft mir beim Gießen.")),
    ])
    h2 = talk_room("HalunaBluetenhain_House2", "MAP_HALUNA_BLUETENHAIN_HOUSE2", "PetalburgCity_House2",
                   town, 3, sec, mus, [
        ("OBJ_EVENT_GFX_WOMAN_5", 4, 4, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Hisui-Silvarro tanzen nur im", "Morgentau. Steh früh auf, wenn", "du eines sehen willst!")),
    ])
    return [pc, mart, h1, h2]


# --------------------------------------------------------------------------
# Route 10 - kurze Seeroute von Bluetenhain nach Sueden zu Route 6
# --------------------------------------------------------------------------
def route10():
    W, H = 32, 24
    c = Canvas(W, H, WATER)
    for x, y in ((3, 3), (25, 2), (12, 8), (20, 12), (5, 15), (27, 17), (15, 20)):
        c.stamp(x, y, SEA_ROCK)
    sandbank(c, 21, 6, 5)
    sandbank(c, 6, 11, 4)
    sandbank(c, 18, 18, 5)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SWIMMER_F", 10, 4, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute10_EventScript_SwimmerF", elevation=1),
        npc("OBJ_EVENT_GFX_SWIMMER_M", 24, 14, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 3, 0, "HalunaRoute10_EventScript_SwimmerM", elevation=1),
        npc("OBJ_EVENT_GFX_PICNICKER", 7, 11, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaRoute10_EventScript_Picnicker", elevation=3),
    ]
    return dict(
        name="HalunaRoute10", id="MAP_HALUNA_ROUTE_10",
        mapsec="MAPSEC_HALUNA_ROUTE_10", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_BLUETENHAIN", "offset": 0, "direction": "up"},
                     {"map": "MAP_HALUNA_ROUTE_6", "offset": -16, "direction": "down"}],
        scripts=ROUTE10_SCRIPTS,
    )


ROUTE10_SCRIPTS = """HalunaRoute10_MapScripts::
	.byte 0

HalunaRoute10_EventScript_SwimmerF::
	msgbox HalunaRoute10_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute10_EventScript_SwimmerM::
	msgbox HalunaRoute10_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute10_EventScript_Picnicker::
	msgbox HalunaRoute10_Text_Picnicker, MSGBOX_NPC
	end

HalunaRoute10_Text_SwimmerF:
	.string "Riechst du das? Der Wind trägt den\\n"
	.string "Blumenduft von Blütenhain bis\\l"
	.string "aufs Meer hinaus!$"

HalunaRoute10_Text_SwimmerM:
	.string "Liebiskus schwimmen hier in\\n"
	.string "Herzform. Na ja, fast.$"

HalunaRoute10_Text_Picnicker:
	.string "Ein Picknick auf einer Sandbank!\\n"
	.string "Nur die Wingull wollen ständig\\l"
	.string "mein Sandwich klauen.$"
"""


# --------------------------------------------------------------------------
# Zusatzinsel Sturmfels - felsige Gewitterinsel, Klippen direkt aus dem Meer
# --------------------------------------------------------------------------
ISLAND_WATER = {0x170, 0x172, 0x173, 0x174, 0x178, 0x179, 0x17C, 0x180, 0x181, 0x188, 0x189, 0x18A,
                0x190, 0x192, 0x198, 0x19A, 0x150, 0x151, 0x158, 0x159}
ISLAND_ROCK = set(range(0x070, 0x0B0)) - {0x0A7}


def _island_class(v):
    m = v & 0x3FF
    if m in ISLAND_WATER:
        return "W"
    if m in ISLAND_ROCK and (v >> 10) & 3 == 1:
        return "R"
    return "F"


def learn_island(names):
    """For rock and water cells: key = class of the 8 neighbours (F floor, R rock, W water)."""
    from collections import Counter
    dirs = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    seen = {}
    for name, w, h in names:
        g = read_layout(name, w, h)
        for y in range(h):
            for x in range(w):
                me = _island_class(g[y][x])
                if me == "F":
                    continue
                key = (me,) + tuple(_island_class(g[y + dy][x + dx]) if 0 <= x + dx < w and 0 <= y + dy < h else "W"
                                    for dx, dy in dirs)
                seen.setdefault(key, Counter())[g[y][x]] += 1
    return {k: c.most_common(1)[0][0] for k, c in seen.items()}


def island_autotile(c, cls, table, rock, water):
    """cls[(x, y)] in F/R/W. Rock and water cells get the learned block for their neighbourhood."""
    dirs = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    for (x, y), me in cls.items():
        if me == "F":
            continue
        nb = tuple(cls.get((x + dx, y + dy), "W" if me == "W" else "R") for dx, dy in dirs)
        v = table.get((me,) + nb)
        if v is None:   # same direct neighbours, any corners
            best = [val for k, val in table.items()
                    if k[0] == me and (k[2], k[4], k[5], k[7]) == (nb[1], nb[3], nb[4], nb[6])]
            v = best[0] if best else (rock if me == "R" else water)
        if me == "W" and not any(n != "W" for n in nb):
            v = water
        c.set(x, y, v)


def sturmfels():
    W, H = 36, 32
    cx, cy = 18, 17
    cls = {}
    for y in range(H):
        for x in range(W):
            d = (abs(x + 0.5 - cx) / 15.0) ** 4 + (abs(y + 0.5 - cy) / 12.5) ** 4
            inner = (abs(x + 0.5 - cx) / 12.5) ** 4 + (abs(y + 0.5 - cy) / 10.0) ** 4
            cls[(x, y)] = "W" if d >= 1 else ("R" if inner >= 1 else "F")
    # landing beach in the north (from Route 11), and two rock spurs inside the island
    for y in range(0, 12):
        for x in range(15, 21):
            if cls[(x, y)] != "W":
                cls[(x, y)] = "F"
    for (x, y) in cells_rect(7, 13, 5, 4) | cells_rect(24, 18, 4, 5) | cells_rect(15, 23, 6, 2):
        cls[(x, y)] = "R"
    c = Canvas(W, H, WATER)
    rock = typ(0x071)
    island_autotile(c, cls, learn_island([("NavelRock_Exterior", 21, 24), ("BirthIsland_Exterior", 30, 30)]),
                    rock, WATER)
    floor = {p for p, k in cls.items() if k == "F"}
    for (x, y) in floor:
        c.set(x, y, GRASS)
    # sandy landing: the top row of the beach meets the sea
    top = min(y for (x, y) in floor if 15 <= x < 21)
    for (x, y) in floor:
        if 15 <= x < 21 and y <= top + 2:
            c.set(x, y, SANDBANK_TOP[1] if y == top else SAND)
    # storm-flattened tall grass between the rocks
    for (x, y) in floor:
        if y >= top + 4 and (6 <= x <= 13 or 22 <= x <= 30) and (x, y) not in cells_rect(5, 12, 8, 6):
            c.set(x, y, TALL_GRASS)
    for x, y in ((13, 9), (22, 10), (9, 20), (28, 14)):
        c.set(x, y, BOULDER)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SCIENTIST_2", 18, 11, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaSturmfels_EventScript_Scientist"),
        npc("OBJ_EVENT_GFX_HIKER", 18, 20, "MOVEMENT_TYPE_WANDER_UP_AND_DOWN", 0, 2, "HalunaSturmfels_EventScript_Hiker"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 12, 12, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 23, 17, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 14, 22, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    return dict(
        name="HalunaSturmfels", id="MAP_HALUNA_STURMFELS",
        mapsec="MAPSEC_HALUNA_STURMFELS", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border, weather="WEATHER_RAIN_THUNDERSTORM",
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_ROUTE_11", "offset": 0, "direction": "up"}],
        scripts=STURMFELS_SCRIPTS,
    )


STURMFELS_SCRIPTS = """HalunaSturmfels_MapScripts::
	.byte 0

HalunaSturmfels_EventScript_Scientist::
	msgbox HalunaSturmfels_Text_Scientist, MSGBOX_NPC
	end

HalunaSturmfels_EventScript_Hiker::
	msgbox HalunaSturmfels_Text_Hiker, MSGBOX_NPC
	end

HalunaSturmfels_Text_Scientist:
	.string "Über Sturmfels blitzt es fast\\n"
	.string "jeden Tag. Die Elektro-Pokémon hier\\l"
	.string "laden sich an den Blitzen auf!$"

HalunaSturmfels_Text_Hiker:
	.string "Bei diesem Wetter fliegen nur\\n"
	.string "Kramurx und Krarmor. Selbst die\\l"
	.string "Wingull bleiben zu Hause.$"
"""


# --------------------------------------------------------------------------
# Route 11 - kurze Seeroute von Route 2 nach Sueden zum Sturmfels
# --------------------------------------------------------------------------
def route11():
    W, H = 36, 20
    c = Canvas(W, H, WATER)
    for x, y in ((4, 2), (28, 4), (10, 9), (24, 11), (3, 15), (31, 16), (13, 16)):
        c.stamp(x, y, SEA_ROCK)
    sandbank(c, 19, 6, 4)
    sandbank(c, 6, 12, 4)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SWIMMER_M", 17, 3, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute11_EventScript_SwimmerM", elevation=1),
        npc("OBJ_EVENT_GFX_FISHERMAN", 20, 6, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaRoute11_EventScript_Fisherman", elevation=3),
        npc("OBJ_EVENT_GFX_SWIMMER_F", 26, 15, "MOVEMENT_TYPE_WANDER_UP_AND_DOWN", 0, 2, "HalunaRoute11_EventScript_SwimmerF", elevation=1),
    ]
    return dict(
        name="HalunaRoute11", id="MAP_HALUNA_ROUTE_11",
        mapsec="MAPSEC_HALUNA_ROUTE_11", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border, weather="WEATHER_RAIN",
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_ROUTE_2", "offset": -14, "direction": "up"},
                     {"map": "MAP_HALUNA_STURMFELS", "offset": 0, "direction": "down"}],
        scripts=ROUTE11_SCRIPTS,
    )


ROUTE11_SCRIPTS = """HalunaRoute11_MapScripts::
	.byte 0

HalunaRoute11_EventScript_SwimmerM::
	msgbox HalunaRoute11_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute11_EventScript_Fisherman::
	msgbox HalunaRoute11_Text_Fisherman, MSGBOX_NPC
	end

HalunaRoute11_EventScript_SwimmerF::
	msgbox HalunaRoute11_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute11_Text_SwimmerM:
	.string "Siehst du die dunklen Wolken im\\n"
	.string "Süden? Darunter liegt Sturmfels.\\l"
	.string "Dort hört der Regen nie auf!$"

HalunaRoute11_Text_Fisherman:
	.string "Bei Gewitter beißen hier Eelektrik\\n"
	.string "an. Der Schlag an der Angel ist\\l"
	.string "nicht von schlechten Eltern!$"

HalunaRoute11_Text_SwimmerF:
	.string "Im Regen zu schwimmen ist herrlich!\\n"
	.string "Nass bin ich ja sowieso.$"
"""


# --------------------------------------------------------------------------
# Zusatzinsel Glasstrand - kleine Vulkaninsel mit schwarzem Aschestrand
# --------------------------------------------------------------------------
def glasstrand():
    W, H = 30, 26
    cx, cy = 15, 14
    cls = {}
    for y in range(H):
        for x in range(W):
            d = (abs(x + 0.5 - cx) / 12.5) ** 3 + (abs(y + 0.5 - cy) / 10.0) ** 3
            inner = (abs(x + 0.5 - cx) / 10.0) ** 3 + (abs(y + 0.5 - cy) / 7.5) ** 3
            cls[(x, y)] = "W" if d >= 1 else ("R" if inner >= 1 else "F")
    for y in range(0, 10):                     # landing in the north (from Route 12)
        for x in range(12, 18):
            if cls[(x, y)] != "W":
                cls[(x, y)] = "F"
    for (x, y) in cells_rect(20, 9, 4, 3) | cells_rect(6, 17, 3, 3):   # lava rock spurs
        cls[(x, y)] = "R"
    c = Canvas(W, H, WATER)
    island_autotile(c, cls, learn_island([("NavelRock_Exterior", 21, 24), ("BirthIsland_Exterior", 30, 30)]),
                    typ(0x071), WATER)
    floor = {p for p, k in cls.items() if k == "F"}
    for (x, y) in floor:
        c.set(x, y, ASH)
    top = min(y for (x, y) in floor if 12 <= x < 18)
    for x in range(12, 18):
        c.set(x, top, SANDBANK_TOP[1])
        c.set(x, top + 1, SAND)
    # ash-covered grass (encounters) and a warm lagoon in the middle of the island
    for (x, y) in floor:
        if y >= top + 3 and (x <= 10 or x >= 19) and (x, y) not in cells_rect(19, 8, 6, 5):
            c.set(x, y, ASH_GRASS)
    patch(c, 11, 13, 8, 4, POND, open_bottom=True)   # the grassy pond rim would not fit the ash
    for x, y in ((9, 10), (20, 19), (13, 20)):
        c.set(x, y, BOULDER)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_CAMPER", 15, 11, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 2, 0, "HalunaGlasstrand_EventScript_Camper"),
        npc("OBJ_EVENT_GFX_FISHERMAN", 14, 17, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaGlasstrand_EventScript_Fisherman"),
        npc("OBJ_EVENT_GFX_PICNICKER", 22, 16, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, "HalunaGlasstrand_EventScript_Picnicker"),
    ]
    return dict(
        name="HalunaGlasstrand", id="MAP_HALUNA_GLASSTRAND",
        mapsec="MAPSEC_HALUNA_GLASSTRAND", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Fallarbor", canvas=c, border=border, weather="WEATHER_VOLCANIC_ASH",
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_ROUTE_12", "offset": 0, "direction": "up"}],
        scripts=GLASSTRAND_SCRIPTS,
    )


GLASSTRAND_SCRIPTS = """HalunaGlasstrand_MapScripts::
	.byte 0

HalunaGlasstrand_EventScript_Camper::
	msgbox HalunaGlasstrand_Text_Camper, MSGBOX_NPC
	end

HalunaGlasstrand_EventScript_Fisherman::
	msgbox HalunaGlasstrand_Text_Fisherman, MSGBOX_NPC
	end

HalunaGlasstrand_EventScript_Picnicker::
	msgbox HalunaGlasstrand_Text_Picnicker, MSGBOX_NPC
	end

HalunaGlasstrand_Text_Camper:
	.string "Der Strand hier besteht aus\\n"
	.string "Vulkanglas. Bei Sonnenuntergang\\l"
	.string "funkelt er wie tausend Sterne!$"

HalunaGlasstrand_Text_Fisherman:
	.string "Die Lagune ist warm wie eine\\n"
	.string "Badewanne. Die Pokémon darin sind\\l"
	.string "trotzdem ganz schön bissig!$"

HalunaGlasstrand_Text_Picnicker:
	.string "Vorsicht in der Asche! Dort\\n"
	.string "verstecken sich Grillchita. Die\\l"
	.string "sind heißer als mein Tee!$"
"""


# --------------------------------------------------------------------------
# Route 12 - Seeroute von Route 2 nach Sueden zum Glasstrand
# --------------------------------------------------------------------------
def route12():
    W, H = 30, 20
    c = Canvas(W, H, WATER)
    for x, y in ((20, 2), (3, 6), (25, 9), (8, 13), (22, 16), (1, 17)):
        c.stamp(x, y, SEA_ROCK)
    sandbank(c, 12, 5, 4)
    sandbank(c, 17, 12, 5)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SWIMMER_F", 7, 3, "MOVEMENT_TYPE_WANDER_AROUND", 2, 2, "HalunaRoute12_EventScript_SwimmerF", elevation=1),
        npc("OBJ_EVENT_GFX_TUBER_M", 19, 12, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaRoute12_EventScript_Tuber", elevation=3),
        npc("OBJ_EVENT_GFX_SWIMMER_M", 14, 16, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 3, 0, "HalunaRoute12_EventScript_SwimmerM", elevation=1),
    ]
    return dict(
        name="HalunaRoute12", id="MAP_HALUNA_ROUTE_12",
        mapsec="MAPSEC_HALUNA_ROUTE_12", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_ROUTE_2", "offset": -50, "direction": "up"},
                     {"map": "MAP_HALUNA_GLASSTRAND", "offset": 0, "direction": "down"}],
        scripts=ROUTE12_SCRIPTS,
    )


ROUTE12_SCRIPTS = """HalunaRoute12_MapScripts::
	.byte 0

HalunaRoute12_EventScript_SwimmerF::
	msgbox HalunaRoute12_Text_SwimmerF, MSGBOX_NPC
	end

HalunaRoute12_EventScript_Tuber::
	msgbox HalunaRoute12_Text_Tuber, MSGBOX_NPC
	end

HalunaRoute12_EventScript_SwimmerM::
	msgbox HalunaRoute12_Text_SwimmerM, MSGBOX_NPC
	end

HalunaRoute12_Text_SwimmerF:
	.string "Das Wasser wird wärmer, je näher\\n"
	.string "man dem Glasstrand kommt. Fast wie\\l"
	.string "in einer heißen Quelle!$"

HalunaRoute12_Text_Tuber:
	.string "Siehst du die Rauchwolke im Süden?\\n"
	.string "Da liegt eine kleine Vulkaninsel!$"

HalunaRoute12_Text_SwimmerM:
	.string "Hier schwimmen Garstella herum.\\n"
	.string "Fass bloß nicht ihre Stacheln an!$"
"""


# --------------------------------------------------------------------------
# Arenen
# --------------------------------------------------------------------------
GYM_BUILDING = cut(DEW, 5, 13, 6, 5)          # Dewford gym, door at local (3, 4)


def gym_trainer(gfx, src, script):
    """Gym trainer object at the place and facing of a trainer `src` of the source gym map."""
    o = dict(src)
    o["graphics_id"] = gfx
    o["script"] = script
    if o.get("trainer_type") == "TRAINER_TYPE_NORMAL":
        o["movement_type"] = "MOVEMENT_TYPE_LOOK_AROUND"
        o["trainer_type"] = "TRAINER_TYPE_SEE_ALL_DIRECTIONS"   # trial trainers see in all directions
    return o


# Island trials: the gym guide becomes the trial captain, the three gym trainers are the captain's
# trial, then the king / queen (six Pokemon, smart AI), then the totem Pokemon two steps in front of
# them; beating the totem gives the seal.
# island n -> map prefix, town, king / queen, title, defeated flag, trial trainers, captain name,
# captain graphics, name of the trial group, totem species, level, aura (atk, def, spe, spa, spd)
ISLAND_TRIALS = {
    "HalunaPalmenhain_Arena": (1, "Palmenhain", "KORALIA", "Inselkönigin", "FLAG_DEFEATED_RUSTBORO_GYM",
                               ("TRAINER_JOSH", "TRAINER_TOMMY", "TRAINER_MARC"), "MARLIN",
                               "OBJ_EVENT_GFX_TUCKER", "Wellenreiter", "ARAQUANID", 15, (0, 1, 0, 0, 1),
                               "Das Wasser am Altar schäumt auf…"),
    "HalunaAschental_Arena": (2, "Aschental", "SANDRO", "Inselkönig", "FLAG_DEFEATED_DEWFORD_GYM",
                              ("TRAINER_TAKAO", "TRAINER_JOCELYN", "TRAINER_LAURA"), "BALDUR",
                              "OBJ_EVENT_GFX_BRANDON", "Aschenwanderer", "PALOSSAND", 21, (0, 1, 0, 0, 0),
                              "Aschesand wirbelt am Altar auf…"),
    "HalunaThermalstadt_Arena": (3, "Thermalstadt", "HELIOS", "Inselkönig", "FLAG_DEFEATED_LAVARIDGE_GYM",
                                 ("TRAINER_COLE", "TRAINER_GERALD", "TRAINER_AXLE"), "KIANA",
                                 "OBJ_EVENT_GFX_ANABEL", "Glutwächter", "SALAZZLE", 27, (0, 0, 0, 0, 1),
                                 "Giftiger Dampf steigt auf…"),
    "HalunaFallhoehe_Arena": (4, "Fallhöhe", "FALKO", "Inselkönig", "FLAG_DEFEATED_FORTREE_GYM",
                              ("TRAINER_JARED", "TRAINER_FLINT", "TRAINER_ASHLEY"), "AURO",
                              "OBJ_EVENT_GFX_SPENSER", "Windreiter", "BRAVIARY", 33, (1, 0, 0, 0, 0),
                              "Ein Sturm fegt über den Altar…"),
    "HalunaLianendorf_Arena": (5, "Lianendorf", "FLORA", "Inselkönigin", "FLAG_DEFEATED_MAUVILLE_GYM",
                               ("TRAINER_SHAWN", "TRAINER_VIVIAN", "TRAINER_BEN"), "MAILE",
                               "OBJ_EVENT_GFX_GRETA", "Lianengärtner", "LURANTIS", 39, (1, 1, 0, 0, 0),
                               "Blütenblätter wirbeln umher…"),
    "HalunaDuenenposten_Arena": (6, "Dünenposten", "ROCCO", "Inselkönig", "FLAG_DEFEATED_PETALBURG_GYM",
                                 ("TRAINER_RANDALL", "TRAINER_MARY", "TRAINER_PARKER"), "KOA",
                                 "OBJ_EVENT_GFX_NOLAND", "Felshüter", "STONJOURNER", 45, (0, 1, 0, 0, 0),
                                 "Der Boden am Altar bebt…"),
    "HalunaSternhafen_Arena": (7, "Sternhafen", "SELENE", "Inselkönigin", "FLAG_DEFEATED_MOSSDEEP_GYM",
                               ("TRAINER_PRESTON", "TRAINER_MAURA", "TRAINER_SAMANTHA"), "NOA",
                               "OBJ_EVENT_GFX_LUCY", "Sterndeuter", "GARDEVOIR", 51, (0, 0, 0, 1, 1),
                               "Die Sterne über dem Altar glühen…"),
    "HalunaPerlendorf_Arena": (8, "Perlendorf", "PERLA", "Inselkönigin", "FLAG_DEFEATED_SOOTOPOLIS_GYM",
                               ("TRAINER_ANDREA", "TRAINER_CRISSY", "TRAINER_BRIANNA"), "LANI",
                               "OBJ_EVENT_GFX_SCOTT", "Perlentaucher", "MIMIKYU", 56, (1, 1, 1, 0, 0),
                               "Ein Schatten huscht vorbei…"),
}
STAT_NAMES = ("ANGR", "VERT", "INIT", "SP.ANGR", "SP.VERT")


def trial_objects(P, objs, leader, guide):
    """guide -> captain, plus the totem Pokemon two steps in front of the king / queen"""
    t = ISLAND_TRIALS[P]
    for o in objs:
        if o["script"] == P + "_EventScript_Guide":
            o["graphics_id"] = t[7]
            o["script"] = P + "_EventScript_Captain"
    totem = npc(f"OBJ_EVENT_GFX_SPECIES({t[9]})", leader["x"], leader["y"] + 2, "MOVEMENT_TYPE_FACE_DOWN",
                0, 0, P + "_EventScript_Totem", elevation=leader["elevation"], flag=f"FLAG_HALUNA_TRIAL_{t[0]}")
    return objs + [totem]


def trial_scripts(P, scripts):
    """turns gym scripts into an island trial:
    captain's three trial trainers -> king / queen (six Pokemon, smart AI) -> totem Pokemon -> seal"""
    n, town, king, title, defeated, trainers, captain, _, group, species, level, aura, omen = ISLAND_TRIALS[P]
    trial = f"FLAG_HALUNA_TRIAL_{n}"
    king_id = re.search(rf"^{P}_EventScript_Leader::\n(?:.*\n)*?\ttrainerbattle_single (\w+),", scripts, re.M).group(1)
    checks = "".join(f"\tgoto_if_not_defeated {tr}, {P}_EventScript_{{dest}}\n" for tr in trainers)
    # king / queen: only after the three trial trainers; beating them opens the altar, the seal
    # comes with the totem (the old badge script LeaderDefeated runs after the totem battle)
    lead = P + "_EventScript_Leader::\n"
    assert lead in scripts
    scripts = scripts.replace(lead, lead + checks.format(dest="LeaderWait"), 1)
    old = f"{P}_EventScript_LeaderDefeated, NO_MUSIC\n"
    assert old in scripts
    scripts = scripts.replace(old, f"{P}_EventScript_LeaderBeaten, NO_MUSIC\n"
                                   f"\tgoto_if_unset {defeated}, {P}_EventScript_LeaderBeaten\n", 1)
    # the guide's type hint (without the greeting) and the after-text go to the captain
    m = re.search(rf"^{P}_Text_Guide:\n((?:\t\.string .*\n?)+)", scripts, re.M)
    hint = [l for l in m.group(1).splitlines() if l.strip()]
    hint = "\n".join(hint[1:] if "angehender Champ" in hint[0] else hint)
    m2 = re.search(rf"^{P}_Text_GuideAfter:\n((?:\t\.string .*\n?)+)", scripts, re.M)
    after = m2.group(1).rstrip("\n")
    for lab in ("EventScript_GuideAfter", "EventScript_Guide", "Text_GuideAfter", "Text_Guide"):
        scripts = re.sub(rf"^{P}_{lab}:+\n(?:.+\n?)*?(?=\n|\Z)", "", scripts, flags=re.M)
    scripts = re.sub(r"\n{3,}", "\n\n", scripts).rstrip("\n") + "\n"
    boost = ", ".join(str(v) for v in aura)
    stats = [STAT_NAMES[i] for i, v in enumerate(aura) if v]
    aura_txt = stats[0] if len(stats) == 1 else ", ".join(stats[:-1]) + " und " + stats[-1]
    queen = title.endswith("in")
    nom = "die" if queen else "der"
    pron = "Sie" if queen else "Er"
    return scripts + f"""
{P}_EventScript_LeaderWait::
	msgbox {P}_Text_LeaderWait, MSGBOX_NPC
	end

{P}_EventScript_LeaderBeaten::
	msgbox {P}_Text_LeaderBeaten, MSGBOX_DEFAULT
	release
	end

@ ---- island trial: Captain {captain} ----
{P}_EventScript_Captain::
	lock
	faceplayer
	goto_if_set {defeated}, {P}_EventScript_CaptainAfter
{checks.format(dest="CaptainStart")}	goto_if_not_defeated {king_id}, {P}_EventScript_CaptainKing
	msgbox {P}_Text_CaptainAltar, MSGBOX_DEFAULT
	release
	end

{P}_EventScript_CaptainStart::
	msgbox {P}_Text_Captain, MSGBOX_DEFAULT
	release
	end

{P}_EventScript_CaptainKing::
	msgbox {P}_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

{P}_EventScript_CaptainAfter::
	msgbox {P}_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the totem Pokemon at the altar ----
{P}_EventScript_Totem::
	lock
{checks.format(dest="TotemWait")}	goto_if_not_defeated {king_id}, {P}_EventScript_TotemWaitKing
	msgbox {P}_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_{species}, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, {boost}
	setwildbattle SPECIES_{species}, {level}
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, {P}_EventScript_TotemStay
	setflag {trial}
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox {P}_Text_TrialCleared, MSGBOX_DEFAULT
	goto {P}_EventScript_LeaderDefeated
	end

{P}_EventScript_TotemWait::
	msgbox {P}_Text_TotemWait, MSGBOX_DEFAULT
	release
	end

{P}_EventScript_TotemWaitKing::
	msgbox {P}_Text_TotemWaitKing, MSGBOX_DEFAULT
	release
	end

{P}_EventScript_TotemStay::
	release
	end

{P}_Text_Captain:
	.string "Willkommen! Ich bin Captain\\n"
	.string "{captain}.\\p"
	.string "Hier beginnt die INSELPRÜFUNG\\n"
	.string "von {town}!\\p"
	.string "Besiege zuerst die drei\\n"
	.string "{group} in dieser Halle.\\p"
	.string "Dann fordere {title}\\n"
	.string "{king} heraus.\\p"
	.string "Zum Schluss wartet am Altar das\\n"
	.string "HERRSCHER-POKéMON!\\p"
{hint}

{P}_Text_CaptainKing:
	.string "Die drei {group}\\n"
	.string "sind geschlagen!\\p"
	.string "Jetzt wartet {title} {king}.\\n"
	.string "{pron} kämpft mit sechs Pokémon\\l"
	.string "und durchschaut jeden Trick!$"

{P}_Text_CaptainAltar:
	.string "Du hast {king} besiegt!\\p"
	.string "Jetzt fehlt nur noch das\\n"
	.string "HERRSCHER-POKéMON am Altar.\\p"
	.string "Pass auf: Eine Aura stärkt\\n"
	.string "{aura_txt}!\\p"
	.string "Fliehen kannst du nicht!$"

{P}_Text_CaptainAfter:
{after}

{P}_Text_TotemWait:
	.string "Eine mächtige Aura liegt über dem\\n"
	.string "Altar…\\p"
	.string "Besiege zuerst die drei\\n"
	.string "{group} von Captain {captain}!$"

{P}_Text_TotemWaitKing:
	.string "Eine mächtige Aura liegt über dem\\n"
	.string "Altar…\\p"
	.string "Das HERRSCHER-POKéMON erscheint\\n"
	.string "erst, wenn {king} besiegt ist!$"

{P}_Text_TotemAppears:
	.string "{omen}\\p"
	.string "Das HERRSCHER-POKéMON erscheint!$"

{P}_Text_TrialCleared:
	.string "Das HERRSCHER-POKéMON zieht sich\\n"
	.string "zurück.\\p"
	.string "Die INSELPRÜFUNG von {town}\\n"
	.string "ist bestanden!$"

{P}_Text_LeaderWait:
	.string "Ich bin {king}, {nom} {title}\\n"
	.string "von {town}.\\p"
	.string "Besiege zuerst die drei\\n"
	.string "{group} von Captain\\l"
	.string "{captain}. Dann kämpfen wir!$"

{P}_Text_LeaderBeaten:
	.string "Stark! Doch deine Prüfung ist noch\\n"
	.string "nicht vorbei.\\p"
	.string "Am Altar wartet das\\n"
	.string "HERRSCHER-POKéMON.\\p"
	.string "Besiegst du es, gehört mein\\n"
	.string "Siegel dir!$"
"""


def palmenhain_arena():
    """Island trial of Palmenhain (see ISLAND_TRIALS)."""
    P = "HalunaPalmenhain_Arena"
    with open(path("data", "maps", "RustboroCity_Gym", "map.json"), encoding="utf-8") as f:
        src = json.load(f)["object_events"]
    leader, josh, tommy, guide, marc = src
    objs = [gym_trainer("OBJ_EVENT_GFX_ROXANNE", leader, P + "_EventScript_Leader"),
            gym_trainer("OBJ_EVENT_GFX_SAILOR", josh, P + "_EventScript_Jannik"),
            gym_trainer("OBJ_EVENT_GFX_TUBER_F", tommy, P + "_EventScript_Lotta"),
            gym_trainer("OBJ_EVENT_GFX_MAN_2", guide, P + "_EventScript_Guide"),
            gym_trainer("OBJ_EVENT_GFX_FISHERMAN", marc, P + "_EventScript_Bernd")]
    return interior(P, "MAP_HALUNA_PALMENHAIN_ARENA", "RustboroCity_Gym", "MAP_HALUNA_PALMENHAIN", 3,
                    "MAPSEC_HALUNA_PALMENHAIN", "MUS_GYM", trial_objects(P, objs, leader, guide),
                    scripts=trial_scripts(P, PALMENHAIN_ARENA_SCRIPTS))


PALMENHAIN_ARENA_SCRIPTS = """HalunaPalmenhain_Arena_MapScripts::
	.byte 0

HalunaPalmenhain_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_ROXANNE_1, HalunaPalmenhain_Arena_Text_LeaderIntro, HalunaPalmenhain_Arena_Text_LeaderDefeat, HalunaPalmenhain_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_ROCK_TOMB, HalunaPalmenhain_Arena_EventScript_GiveTM
	msgbox HalunaPalmenhain_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_LeaderDefeated::
	message HalunaPalmenhain_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaPalmenhain_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_RUSTBORO_GYM
	setflag FLAG_BADGE01_GET
	setvar VAR_0x8008, 1
	call Common_EventScript_SetGymTrainers
	goto HalunaPalmenhain_Arena_EventScript_GiveTM
	end

HalunaPalmenhain_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_WATER_PULSE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_ROCK_TOMB
	msgbox HalunaPalmenhain_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaPalmenhain_Arena_EventScript_Jannik::
	trainerbattle_single TRAINER_JOSH, HalunaPalmenhain_Arena_Text_JannikIntro, HalunaPalmenhain_Arena_Text_JannikDefeat
	msgbox HalunaPalmenhain_Arena_Text_JannikPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Arena_EventScript_Lotta::
	trainerbattle_single TRAINER_TOMMY, HalunaPalmenhain_Arena_Text_LottaIntro, HalunaPalmenhain_Arena_Text_LottaDefeat
	msgbox HalunaPalmenhain_Arena_Text_LottaPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Arena_EventScript_Bernd::
	trainerbattle_single TRAINER_MARC, HalunaPalmenhain_Arena_Text_BerndIntro, HalunaPalmenhain_Arena_Text_BerndDefeat
	msgbox HalunaPalmenhain_Arena_Text_BerndPost, MSGBOX_AUTOCLOSE
	end

HalunaPalmenhain_Arena_Text_LeaderIntro:
	.string "Du hast die Wellenreiter von\\n"
	.string "Captain MARLIN geschlagen!\\p"
	.string "Ich bin KORALIA, die Inselkönigin\\n"
	.string "von Palmenhain.\\p"
	.string "Meine Pokémon sind mit den Wellen\\n"
	.string "des Korallenriffs aufgewachsen.\\p"
	.string "Die GROSSE PRÜFUNG beginnt!$"

HalunaPalmenhain_Arena_Text_LeaderDefeat:
	.string "Die Flut ist zurückgegangen…\\n"
	.string "Du hast gewonnen!$"

HalunaPalmenhain_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das KORALLENSIEGEL\\n"
	.string "von KORALIA.$"

HalunaPalmenhain_Arena_Text_BadgeInfo:
	.string "Mit dem KORALLENSIEGEL gehorchen\\n"
	.string "dir Pokémon bis Level 20.\\p"
	.string "Und das hier nimmst du auch mit!$"

HalunaPalmenhain_Arena_Text_ExplainTM:
	.string "Das ist WASSERPULS. Die Welle kann\\n"
	.string "deinen Gegner sogar verwirren!\\p"
	.string "Auf der Glutinsel wartet die\\n"
	.string "nächste Inselprüfung. Viel Glück!$"

HalunaPalmenhain_Arena_Text_LeaderPostBattle:
	.string "Folge den Wellen nach Osten, bis\\n"
	.string "zur Glutinsel!$"

HalunaPalmenhain_Arena_Text_JannikIntro:
	.string "Ahoi! Ich bin ein Wellenreiter\\n"
	.string "von Captain MARLIN. Los geht's!$"

HalunaPalmenhain_Arena_Text_JannikDefeat:
	.string "Mann über Bord!$"

HalunaPalmenhain_Arena_Text_JannikPost:
	.string "Das HERRSCHER-POKéMON ist noch\\n"
	.string "viel stärker als ich. Pass auf!$"

HalunaPalmenhain_Arena_Text_LottaIntro:
	.string "Mein Schwimmring und ich sind\\n"
	.string "unschlagbar!$"

HalunaPalmenhain_Arena_Text_LottaDefeat:
	.string "Blubb… die Luft ist raus.$"

HalunaPalmenhain_Arena_Text_LottaPost:
	.string "Wenn ich groß bin, werde ich\\n"
	.string "Inselkönigin!$"

HalunaPalmenhain_Arena_Text_BerndIntro:
	.string "Heute hat noch nichts angebissen.\\n"
	.string "Vielleicht beißt du ja an?$"

HalunaPalmenhain_Arena_Text_BerndDefeat:
	.string "Der Fang ist mir entwischt!$"

HalunaPalmenhain_Arena_Text_BerndPost:
	.string "Geduld ist alles. Beim Angeln und\\n"
	.string "bei der Inselprüfung.$"

HalunaPalmenhain_Arena_Text_Guide:
	.string "Hey, angehender Champ!\\p"
	.string "Inselkönigin KORALIA setzt auf\\n"
	.string "Wasser-Pokémon.\\p"
	.string "Pflanzen- und Elektro-Attacken\\n"
	.string "sind hier Gold wert!$"

HalunaPalmenhain_Arena_Text_GuideAfter:
	.string "Das KORALLENSIEGEL! Du bist\\n"
	.string "bereit für die nächste Insel!$"
"""


ASH_ARENA = cut(FAL, 6, 3, 5, 5)              # Fallarbor's tent hall as the ash gym, door at local (2, 4)


def aschental_arena():
    P = "HalunaAschental_Arena"
    with open(path("data", "maps", "DewfordTown_Gym", "map.json"), encoding="utf-8") as f:
        src = json.load(f)["object_events"]
    leader, takao, jocelyn, laura, guide = src[:5]
    objs = [gym_trainer("OBJ_EVENT_GFX_BRAWLY", leader, P + "_EventScript_Leader"),
            gym_trainer("OBJ_EVENT_GFX_HIKER", takao, P + "_EventScript_Hugo"),
            gym_trainer("OBJ_EVENT_GFX_PICNICKER", jocelyn, P + "_EventScript_Ella"),
            gym_trainer("OBJ_EVENT_GFX_CAMPER", laura, P + "_EventScript_Tim"),
            gym_trainer("OBJ_EVENT_GFX_MAN_2", guide, P + "_EventScript_Guide")]
    return interior(P, "MAP_HALUNA_ASCHENTAL_ARENA", "DewfordTown_Gym", "MAP_HALUNA_ASCHENTAL", 4,
                    "MAPSEC_HALUNA_ASCHENTAL", "MUS_GYM", trial_objects(P, objs, leader, guide),
                    scripts=trial_scripts(P, ASCHENTAL_ARENA_SCRIPTS))


ASCHENTAL_ARENA_SCRIPTS = """HalunaAschental_Arena_MapScripts::
	.byte 0

HalunaAschental_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_BRAWLY_1, HalunaAschental_Arena_Text_LeaderIntro, HalunaAschental_Arena_Text_LeaderDefeat, HalunaAschental_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_BULK_UP, HalunaAschental_Arena_EventScript_GiveTM
	msgbox HalunaAschental_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_LeaderDefeated::
	message HalunaAschental_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaAschental_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_DEWFORD_GYM
	setflag FLAG_BADGE02_GET
	setvar VAR_0x8008, 2
	call Common_EventScript_SetGymTrainers
	goto HalunaAschental_Arena_EventScript_GiveTM
	end

HalunaAschental_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_DIG
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_BULK_UP
	msgbox HalunaAschental_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	goto_if_set FLAG_RECEIVED_HM_ROCK_SMASH, HalunaAschental_Arena_EventScript_End
	giveitem ITEM_HM_ROCK_SMASH
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_HM_ROCK_SMASH
	msgbox HalunaAschental_Arena_Text_ExplainHM, MSGBOX_DEFAULT
HalunaAschental_Arena_EventScript_End::
	release
	end

HalunaAschental_Arena_EventScript_Hugo::
	trainerbattle_single TRAINER_TAKAO, HalunaAschental_Arena_Text_HugoIntro, HalunaAschental_Arena_Text_HugoDefeat
	msgbox HalunaAschental_Arena_Text_HugoPost, MSGBOX_AUTOCLOSE
	end

HalunaAschental_Arena_EventScript_Ella::
	trainerbattle_single TRAINER_JOCELYN, HalunaAschental_Arena_Text_EllaIntro, HalunaAschental_Arena_Text_EllaDefeat
	msgbox HalunaAschental_Arena_Text_EllaPost, MSGBOX_AUTOCLOSE
	end

HalunaAschental_Arena_EventScript_Tim::
	trainerbattle_single TRAINER_LAURA, HalunaAschental_Arena_Text_TimIntro, HalunaAschental_Arena_Text_TimDefeat
	msgbox HalunaAschental_Arena_Text_TimPost, MSGBOX_AUTOCLOSE
	end

HalunaAschental_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_DEWFORD_GYM, HalunaAschental_Arena_EventScript_GuideAfter
	msgbox HalunaAschental_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_EventScript_GuideAfter::
	msgbox HalunaAschental_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaAschental_Arena_Text_Guide:
	.string "Hey, angehender Champ!\\p"
	.string "Inselkönig SANDRO kämpft mit\\n"
	.string "Boden-Pokémon.\\p"
	.string "Wasser-, Pflanzen- und Eis-Attacken\\n"
	.string "helfen dir hier am meisten!$"

HalunaAschental_Arena_Text_GuideAfter:
	.string "Du hast SANDRO besiegt! Die\\n"
	.string "Asche hat dich nicht aufgehalten!$"

HalunaAschental_Arena_Text_LeaderIntro:
	.string "Ich bin SANDRO, Inselkönig von\\n"
	.string "Aschental.\\p"
	.string "Unter der Asche liegt fester Boden.\\n"
	.string "Genau wie meine Pokémon!\\p"
	.string "Zeig mir, ob du standhaft bist!$"

HalunaAschental_Arena_Text_LeaderDefeat:
	.string "Der Boden bebt… aber du stehst\\n"
	.string "noch. Gut gemacht!$"

HalunaAschental_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das ASCHESIEGEL\\n"
	.string "von SANDRO.$"

HalunaAschental_Arena_Text_BadgeInfo:
	.string "Mit dem ASCHESIEGEL gehorchen\\n"
	.string "dir Pokémon bis Level 26.\\p"
	.string "Nimm das hier auch mit!$"

HalunaAschental_Arena_Text_ExplainTM:
	.string "Das ist SCHAUFLER. Dein Pokémon\\n"
	.string "gräbt sich ein und greift danach\\l"
	.string "von unten an!\\p"
	.string "Die nächste Prüfung wartet in\\n"
	.string "Thermalstadt. Viel Glück!$"

HalunaAschental_Arena_Text_ExplainHM:
	.string "Und das hier ist ZERTRÜMMERER.\\n"
	.string "Damit zerschlägst du Felsen. Oft\\l"
	.string "stecken wilde Pokémon darin!$"

HalunaAschental_Arena_Text_LeaderPostBattle:
	.string "In Thermalstadt brennt es noch\\n"
	.string "heißer. Bleib standhaft!$"

HalunaAschental_Arena_Text_HugoIntro:
	.string "Ich grabe mich durch jeden Berg!\\n"
	.string "Auch durch dich!$"

HalunaAschental_Arena_Text_HugoDefeat:
	.string "Verschüttet…$"

HalunaAschental_Arena_Text_HugoPost:
	.string "SANDRO hat mir beigebracht, nie\\n"
	.string "aufzugeben.$"

HalunaAschental_Arena_Text_EllaIntro:
	.string "Asche im Haar ist ganz normal\\n"
	.string "hier. Los gehts!$"

HalunaAschental_Arena_Text_EllaDefeat:
	.string "Puh, jetzt brauche ich eine\\n"
	.string "Dusche!$"

HalunaAschental_Arena_Text_EllaPost:
	.string "Die heißen Quellen in Thermalstadt\\n"
	.string "sind gut gegen Asche.$"

HalunaAschental_Arena_Text_TimIntro:
	.string "Meine Pokémon lieben den weichen\\n"
	.string "Sand!$"

HalunaAschental_Arena_Text_TimDefeat:
	.string "Im Sand verlaufen…$"

HalunaAschental_Arena_Text_TimPost:
	.string "Knacklion buddelt Fallen. Pass\\n"
	.string "auf, wo du hintrittst!$"
"""


LAV_GYM = cut(LAV, 2, 11, 6, 5)                # Lavaridge gym, door at local (3, 4)


def thermalstadt_arena():
    P = "HalunaThermalstadt_Arena"
    with open(path("data", "maps", "RustboroCity_Gym", "map.json"), encoding="utf-8") as f:
        src = json.load(f)["object_events"]
    leader, josh, tommy, guide, marc = src
    objs = [gym_trainer("OBJ_EVENT_GFX_FLANNERY", leader, P + "_EventScript_Leader"),
            gym_trainer("OBJ_EVENT_GFX_HIKER", josh, P + "_EventScript_Finn"),
            gym_trainer("OBJ_EVENT_GFX_BEAUTY", tommy, P + "_EventScript_Lena"),
            gym_trainer("OBJ_EVENT_GFX_MAN_2", guide, P + "_EventScript_Guide"),
            gym_trainer("OBJ_EVENT_GFX_HIKER", marc, P + "_EventScript_Karl")]
    return interior(P, "MAP_HALUNA_THERMALSTADT_ARENA", "RustboroCity_Gym", "MAP_HALUNA_THERMALSTADT", 4,
                    "MAPSEC_HALUNA_THERMALSTADT", "MUS_GYM", trial_objects(P, objs, leader, guide),
                    scripts=trial_scripts(P, THERMALSTADT_ARENA_SCRIPTS))


THERMALSTADT_ARENA_SCRIPTS = """HalunaThermalstadt_Arena_MapScripts::
	.byte 0

HalunaThermalstadt_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_FLANNERY_1, HalunaThermalstadt_Arena_Text_LeaderIntro, HalunaThermalstadt_Arena_Text_LeaderDefeat, HalunaThermalstadt_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_OVERHEAT, HalunaThermalstadt_Arena_EventScript_GiveTM
	msgbox HalunaThermalstadt_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_LeaderDefeated::
	message HalunaThermalstadt_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaThermalstadt_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_LAVARIDGE_GYM
	setflag FLAG_BADGE03_GET
	setvar VAR_0x8008, 4
	call Common_EventScript_SetGymTrainers
	goto HalunaThermalstadt_Arena_EventScript_GiveTM
	end

HalunaThermalstadt_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_FLAMETHROWER
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_OVERHEAT
	msgbox HalunaThermalstadt_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	goto_if_set FLAG_RECEIVED_HM_FLY, HalunaThermalstadt_Arena_EventScript_End
	giveitem ITEM_HM_FLY
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_HM_FLY
	msgbox HalunaThermalstadt_Arena_Text_ExplainHM, MSGBOX_DEFAULT
HalunaThermalstadt_Arena_EventScript_End::
	release
	end

HalunaThermalstadt_Arena_EventScript_Finn::
	trainerbattle_single TRAINER_COLE, HalunaThermalstadt_Arena_Text_FinnIntro, HalunaThermalstadt_Arena_Text_FinnDefeat
	msgbox HalunaThermalstadt_Arena_Text_FinnPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Arena_EventScript_Lena::
	trainerbattle_single TRAINER_GERALD, HalunaThermalstadt_Arena_Text_LenaIntro, HalunaThermalstadt_Arena_Text_LenaDefeat
	msgbox HalunaThermalstadt_Arena_Text_LenaPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Arena_EventScript_Karl::
	trainerbattle_single TRAINER_AXLE, HalunaThermalstadt_Arena_Text_KarlIntro, HalunaThermalstadt_Arena_Text_KarlDefeat
	msgbox HalunaThermalstadt_Arena_Text_KarlPost, MSGBOX_AUTOCLOSE
	end

HalunaThermalstadt_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_LAVARIDGE_GYM, HalunaThermalstadt_Arena_EventScript_GuideAfter
	msgbox HalunaThermalstadt_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_EventScript_GuideAfter::
	msgbox HalunaThermalstadt_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaThermalstadt_Arena_Text_Guide:
	.string "Hey, angehender Champ!\\p"
	.string "Inselkönig HELIOS ist heißer als\\n"
	.string "jede Quelle in der Stadt.\\p"
	.string "Wasser-, Boden- und Gestein-\\n"
	.string "Attacken kühlen ihn ab!$"

HalunaThermalstadt_Arena_Text_GuideAfter:
	.string "Unglaublich! Du hast HELIOS\\n"
	.string "gelöscht!$"

HalunaThermalstadt_Arena_Text_LeaderIntro:
	.string "Ich bin HELIOS! Das Feuer des\\n"
	.string "Glutkraters brennt in mir.\\p"
	.string "Meine Pokémon wurden in der Lava\\n"
	.string "geschmiedet. Spürst du die Hitze?$"

HalunaThermalstadt_Arena_Text_LeaderDefeat:
	.string "Meine Flamme ist erloschen…\\n"
	.string "Fürs Erste!$"

HalunaThermalstadt_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das GLUTSIEGEL\\n"
	.string "von HELIOS.$"

HalunaThermalstadt_Arena_Text_BadgeInfo:
	.string "Mit dem GLUTSIEGEL gehorchen\\n"
	.string "dir Pokémon bis Level 32.\\p"
	.string "Und außerhalb von Kämpfen kannst\\n"
	.string "du jetzt FLIEGEN einsetzen!\\p"
	.string "Nimm das hier auch mit!$"

HalunaThermalstadt_Arena_Text_ExplainTM:
	.string "Das ist FLAMMENWURF. Eine echte\\n"
	.string "Feuerwalze, die Gegner verbrennt!\\p"
	.string "Im Süden liegt die Nebelwaldinsel.\\n"
	.string "Dort wartet die nächste Prüfung!$"

HalunaThermalstadt_Arena_Text_ExplainHM:
	.string "Nimm auch FLIEGEN mit. Damit\\n"
	.string "reist du zu jeder Stadt, die du\\l"
	.string "schon besucht hast!$"

HalunaThermalstadt_Arena_Text_LeaderPostBattle:
	.string "Entspann dich in den heißen\\n"
	.string "Quellen, bevor du weiterziehst!$"

HalunaThermalstadt_Arena_Text_FinnIntro:
	.string "Ich jongliere mit Feuer! Und\\n"
	.string "gleich auch mit dir!$"

HalunaThermalstadt_Arena_Text_FinnDefeat:
	.string "Autsch, verbrannt!$"

HalunaThermalstadt_Arena_Text_FinnPost:
	.string "HELIOS ist noch viel heißer als\\n"
	.string "ich!$"

HalunaThermalstadt_Arena_Text_LenaIntro:
	.string "Nach dem Bad in der Quelle bin\\n"
	.string "ich voll aufgewärmt!$"

HalunaThermalstadt_Arena_Text_LenaDefeat:
	.string "Jetzt brauche ich noch ein Bad!$"

HalunaThermalstadt_Arena_Text_LenaPost:
	.string "Fynx ist so süß, oder? Und es\\n"
	.string "beißt nicht. Meistens.$"

HalunaThermalstadt_Arena_Text_KarlIntro:
	.string "Ich habe Kohle im Rucksack. Für\\n"
	.string "meine Pokémon!$"

HalunaThermalstadt_Arena_Text_KarlDefeat:
	.string "Asche zu Asche…$"

HalunaThermalstadt_Arena_Text_KarlPost:
	.string "Qurtel raucht mehr als jeder\\n"
	.string "Schornstein hier.$"
"""


FOR_GYM = cut(FOR, 19, 7, 6, 5)                # Fortree gym, door at local (3, 4)


def fallhoehe_arena():
    P = "HalunaFallhoehe_Arena"
    with open(path("data", "maps", "FortreeCity_Gym", "map.json"), encoding="utf-8") as f:
        src = json.load(f)["object_events"]
    leader, jared, flint, ashley, _, guide = src[:6]
    objs = [gym_trainer("OBJ_EVENT_GFX_WINONA", leader, P + "_EventScript_Leader"),
            gym_trainer("OBJ_EVENT_GFX_MAN_5", jared, P + "_EventScript_Paul"),
            gym_trainer("OBJ_EVENT_GFX_CAMPER", flint, P + "_EventScript_Tobi"),
            gym_trainer("OBJ_EVENT_GFX_WOMAN_5", ashley, P + "_EventScript_Mira"),
            gym_trainer("OBJ_EVENT_GFX_MAN_2", guide, P + "_EventScript_Guide")]
    return interior(P, "MAP_HALUNA_FALLHOEHE_ARENA", "FortreeCity_Gym", "MAP_HALUNA_FALLHOEHE", 4,
                    "MAPSEC_HALUNA_FALLHOEHE", "MUS_GYM", trial_objects(P, objs, leader, guide),
                    scripts=trial_scripts(P, FALLHOEHE_ARENA_SCRIPTS))


FALLHOEHE_ARENA_SCRIPTS = """HalunaFallhoehe_Arena_MapScripts::
	.byte 0

HalunaFallhoehe_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_WINONA_1, HalunaFallhoehe_Arena_Text_LeaderIntro, HalunaFallhoehe_Arena_Text_LeaderDefeat, HalunaFallhoehe_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_AERIAL_ACE, HalunaFallhoehe_Arena_EventScript_GiveTM
	msgbox HalunaFallhoehe_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_LeaderDefeated::
	message HalunaFallhoehe_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaFallhoehe_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_FORTREE_GYM
	setflag FLAG_BADGE04_GET
	setvar VAR_0x8008, 6
	call Common_EventScript_SetGymTrainers
	goto HalunaFallhoehe_Arena_EventScript_GiveTM
	end

HalunaFallhoehe_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_AERIAL_ACE
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_AERIAL_ACE
	msgbox HalunaFallhoehe_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_Paul::
	trainerbattle_single TRAINER_JARED, HalunaFallhoehe_Arena_Text_PaulIntro, HalunaFallhoehe_Arena_Text_PaulDefeat
	msgbox HalunaFallhoehe_Arena_Text_PaulPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Arena_EventScript_Tobi::
	trainerbattle_single TRAINER_FLINT, HalunaFallhoehe_Arena_Text_TobiIntro, HalunaFallhoehe_Arena_Text_TobiDefeat
	msgbox HalunaFallhoehe_Arena_Text_TobiPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Arena_EventScript_Mira::
	trainerbattle_single TRAINER_ASHLEY, HalunaFallhoehe_Arena_Text_MiraIntro, HalunaFallhoehe_Arena_Text_MiraDefeat
	msgbox HalunaFallhoehe_Arena_Text_MiraPost, MSGBOX_AUTOCLOSE
	end

HalunaFallhoehe_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_FORTREE_GYM, HalunaFallhoehe_Arena_EventScript_GuideAfter
	msgbox HalunaFallhoehe_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_EventScript_GuideAfter::
	msgbox HalunaFallhoehe_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaFallhoehe_Arena_Text_Guide:
	.string "Hey, angehender Champ!\\p"
	.string "Inselkönig FALKO trainiert seine\\n"
	.string "Flug-Pokémon am Wasserfall.\\p"
	.string "Elektro-, Eis- und Gestein-\\n"
	.string "Attacken holen sie vom Himmel!$"

HalunaFallhoehe_Arena_Text_GuideAfter:
	.string "Du hast FALKO besiegt! Jetzt\\n"
	.string "fliegst du ganz oben mit!$"

HalunaFallhoehe_Arena_Text_LeaderIntro:
	.string "Ich bin FALKO. Jeden Morgen fliege\\n"
	.string "ich mit meinen Pokémon durch den\\l"
	.string "Nebel über dem Wasserfall.\\p"
	.string "Kannst du mit dem Wind mithalten?$"

HalunaFallhoehe_Arena_Text_LeaderDefeat:
	.string "Der Wind hat sich gedreht… Du\\n"
	.string "hast gewonnen!$"

HalunaFallhoehe_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das NEBELSIEGEL\\n"
	.string "von FALKO.$"

HalunaFallhoehe_Arena_Text_BadgeInfo:
	.string "Mit dem NEBELSIEGEL gehorchen\\n"
	.string "dir Pokémon bis Level 38.\\p"
	.string "Nimm das hier auch mit!$"

HalunaFallhoehe_Arena_Text_ExplainTM:
	.string "Das ist AERO-ASS. Diese Attacke\\n"
	.string "trifft immer, schnell wie der Wind!\\p"
	.string "Im Westen, in Lianendorf, wartet\\n"
	.string "die nächste Prüfung!$"

HalunaFallhoehe_Arena_Text_LeaderPostBattle:
	.string "Wenn der Nebel sich lichtet, sieht\\n"
	.string "man die Himmelsinsel. Dein Ziel!$"

HalunaFallhoehe_Arena_Text_PaulIntro:
	.string "Meine Vögel sehen dich schon von\\n"
	.string "Weitem!$"

HalunaFallhoehe_Arena_Text_PaulDefeat:
	.string "Bruchlandung!$"

HalunaFallhoehe_Arena_Text_PaulPost:
	.string "Die Hecken hier sind wie ein\\n"
	.string "Labyrinth. Nicht verlaufen!$"

HalunaFallhoehe_Arena_Text_TobiIntro:
	.string "Ich zelte jede Nacht am\\n"
	.string "Wasserfall. Ich bin topfit!$"

HalunaFallhoehe_Arena_Text_TobiDefeat:
	.string "Zelt abgebaut…$"

HalunaFallhoehe_Arena_Text_TobiPost:
	.string "Dartiri wird mal ein richtig\\n"
	.string "starkes Pokémon!$"

HalunaFallhoehe_Arena_Text_MiraIntro:
	.string "Mein Schirm schützt mich vor dem\\n"
	.string "Sprühnebel. Und vor dir!$"

HalunaFallhoehe_Arena_Text_MiraDefeat:
	.string "Mein Schirm ist umgeklappt!$"

HalunaFallhoehe_Arena_Text_MiraPost:
	.string "Wablu sind weich wie Wolken.$"
"""


def lianendorf_arena():
    P = "HalunaLianendorf_Arena"
    with open(path("data", "maps", "DewfordTown_Gym", "map.json"), encoding="utf-8") as f:
        src = json.load(f)["object_events"]
    leader, takao, jocelyn, laura, guide = src[:5]
    objs = [gym_trainer("OBJ_EVENT_GFX_WATTSON", leader, P + "_EventScript_Leader"),
            gym_trainer("OBJ_EVENT_GFX_MANIAC", takao, P + "_EventScript_Jonas"),
            gym_trainer("OBJ_EVENT_GFX_WOMAN_2", jocelyn, P + "_EventScript_Rosa"),
            gym_trainer("OBJ_EVENT_GFX_CAMPER", laura, P + "_EventScript_Lukas"),
            gym_trainer("OBJ_EVENT_GFX_MAN_2", guide, P + "_EventScript_Guide")]
    return interior(P, "MAP_HALUNA_LIANENDORF_ARENA", "DewfordTown_Gym", "MAP_HALUNA_LIANENDORF", 4,
                    "MAPSEC_HALUNA_LIANENDORF", "MUS_GYM", trial_objects(P, objs, leader, guide),
                    scripts=trial_scripts(P, LIANENDORF_ARENA_SCRIPTS))


LIANENDORF_ARENA_SCRIPTS = """HalunaLianendorf_Arena_MapScripts::
	.byte 0

HalunaLianendorf_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_WATTSON_1, HalunaLianendorf_Arena_Text_LeaderIntro, HalunaLianendorf_Arena_Text_LeaderDefeat, HalunaLianendorf_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_SHOCK_WAVE, HalunaLianendorf_Arena_EventScript_GiveTM
	msgbox HalunaLianendorf_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_LeaderDefeated::
	message HalunaLianendorf_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaLianendorf_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_MAUVILLE_GYM
	setflag FLAG_BADGE05_GET
	setvar VAR_0x8008, 3
	call Common_EventScript_SetGymTrainers
	goto HalunaLianendorf_Arena_EventScript_GiveTM
	end

HalunaLianendorf_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_GIGA_DRAIN
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_SHOCK_WAVE
	msgbox HalunaLianendorf_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_Jonas::
	trainerbattle_single TRAINER_SHAWN, HalunaLianendorf_Arena_Text_JonasIntro, HalunaLianendorf_Arena_Text_JonasDefeat
	msgbox HalunaLianendorf_Arena_Text_JonasPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Arena_EventScript_Rosa::
	trainerbattle_single TRAINER_VIVIAN, HalunaLianendorf_Arena_Text_RosaIntro, HalunaLianendorf_Arena_Text_RosaDefeat
	msgbox HalunaLianendorf_Arena_Text_RosaPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Arena_EventScript_Lukas::
	trainerbattle_single TRAINER_BEN, HalunaLianendorf_Arena_Text_LukasIntro, HalunaLianendorf_Arena_Text_LukasDefeat
	msgbox HalunaLianendorf_Arena_Text_LukasPost, MSGBOX_AUTOCLOSE
	end

HalunaLianendorf_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MAUVILLE_GYM, HalunaLianendorf_Arena_EventScript_GuideAfter
	msgbox HalunaLianendorf_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_EventScript_GuideAfter::
	msgbox HalunaLianendorf_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaLianendorf_Arena_Text_Guide:
	.string "Hey, angehender Champ!\\p"
	.string "Inselkönigin FLORA ist die\\n"
	.string "Gärtnerin des Nebelwalds.\\p"
	.string "Feuer-, Flug-, Eis- und Käfer-\\n"
	.string "Attacken lassen ihre Pflanzen\\l"
	.string "welken!$"

HalunaLianendorf_Arena_Text_GuideAfter:
	.string "Du hast FLORA besiegt! Der\\n"
	.string "Dschungel verneigt sich vor dir!$"

HalunaLianendorf_Arena_Text_LeaderIntro:
	.string "Willkommen in meinem Garten! Ich\\n"
	.string "bin FLORA.\\p"
	.string "Jede Liane in diesem Dorf habe ich\\n"
	.string "mit meinen Pokémon gezogen.\\p"
	.string "Mal sehen, ob du Wurzeln schlägst\\n"
	.string "oder verwelkst!$"

HalunaLianendorf_Arena_Text_LeaderDefeat:
	.string "Meine Blüten sind verwelkt…\\n"
	.string "Aber sie blühen wieder!$"

HalunaLianendorf_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das LIANENSIEGEL\\n"
	.string "von FLORA.$"

HalunaLianendorf_Arena_Text_BadgeInfo:
	.string "Mit dem LIANENSIEGEL gehorchen\\n"
	.string "dir Pokémon bis Level 44.\\p"
	.string "Nimm das hier auch mit!$"

HalunaLianendorf_Arena_Text_ExplainTM:
	.string "Das ist GIGASAUGER. Damit saugt\\n"
	.string "dein Pokémon dem Gegner Kraft ab\\l"
	.string "und heilt sich dabei!\\p"
	.string "Die nächste Prüfung liegt auf der\\n"
	.string "Sichelinsel, in Dünenposten.$"

HalunaLianendorf_Arena_Text_LeaderPostBattle:
	.string "In der Wüste wachsen kaum\\n"
	.string "Pflanzen. Nimm genug Wasser mit!$"

HalunaLianendorf_Arena_Text_JonasIntro:
	.string "Hier krabbelt und wächst es\\n"
	.string "überall. Herrlich!$"

HalunaLianendorf_Arena_Text_JonasDefeat:
	.string "Zertrampelt…$"

HalunaLianendorf_Arena_Text_JonasPost:
	.string "Mantidea tarnen sich als Blüten.\\n"
	.string "Hast du eins bemerkt?$"

HalunaLianendorf_Arena_Text_RosaIntro:
	.string "Riechst du die Blumen? Sie\\n"
	.string "machen dich ganz schläfrig…$"

HalunaLianendorf_Arena_Text_RosaDefeat:
	.string "Oh! Du bist ja hellwach!$"

HalunaLianendorf_Arena_Text_RosaPost:
	.string "FLORA hat mir gezeigt, wie man\\n"
	.string "Kräutertee macht.$"

HalunaLianendorf_Arena_Text_LukasIntro:
	.string "Ich schütze den Nebelwald! Zeig,\\n"
	.string "dass du ihn verdienst!$"

HalunaLianendorf_Arena_Text_LukasDefeat:
	.string "Du darfst passieren.$"

HalunaLianendorf_Arena_Text_LukasPost:
	.string "Respektiere die Natur. Dann\\n"
	.string "respektiert sie dich auch.$"
"""


MAU_GYM = cut(MAU, 5, 1, 6, 5)                 # Mauville gym, door at local (3, 4)


def duenenposten_arena():
    P = "HalunaDuenenposten_Arena"
    with open(path("data", "maps", "RustboroCity_Gym", "map.json"), encoding="utf-8") as f:
        src = json.load(f)["object_events"]
    leader, josh, tommy, guide, marc = src
    objs = [gym_trainer("OBJ_EVENT_GFX_NORMAN", leader, P + "_EventScript_Leader"),
            gym_trainer("OBJ_EVENT_GFX_HIKER", josh, P + "_EventScript_Oda"),
            gym_trainer("OBJ_EVENT_GFX_PICNICKER", tommy, P + "_EventScript_Greta"),
            gym_trainer("OBJ_EVENT_GFX_MAN_2", guide, P + "_EventScript_Guide"),
            gym_trainer("OBJ_EVENT_GFX_HIKER", marc, P + "_EventScript_Emil")]
    return interior(P, "MAP_HALUNA_DUENENPOSTEN_ARENA", "RustboroCity_Gym", "MAP_HALUNA_DUENENPOSTEN", 4,
                    "MAPSEC_HALUNA_DUENENPOSTEN", "MUS_GYM", trial_objects(P, objs, leader, guide),
                    scripts=trial_scripts(P, DUENENPOSTEN_ARENA_SCRIPTS))


DUENENPOSTEN_ARENA_SCRIPTS = """HalunaDuenenposten_Arena_MapScripts::
	.byte 0

HalunaDuenenposten_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_NORMAN_1, HalunaDuenenposten_Arena_Text_LeaderIntro, HalunaDuenenposten_Arena_Text_LeaderDefeat, HalunaDuenenposten_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_FACADE, HalunaDuenenposten_Arena_EventScript_GiveTM
	msgbox HalunaDuenenposten_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_LeaderDefeated::
	message HalunaDuenenposten_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaDuenenposten_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_PETALBURG_GYM
	setflag FLAG_BADGE06_GET
	setvar VAR_0x8008, 5
	call Common_EventScript_SetGymTrainers
	goto HalunaDuenenposten_Arena_EventScript_GiveTM
	end

HalunaDuenenposten_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_ROCK_TOMB
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_FACADE
	msgbox HalunaDuenenposten_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_Oda::
	trainerbattle_single TRAINER_RANDALL, HalunaDuenenposten_Arena_Text_OdaIntro, HalunaDuenenposten_Arena_Text_OdaDefeat
	msgbox HalunaDuenenposten_Arena_Text_OdaPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Arena_EventScript_Greta::
	trainerbattle_single TRAINER_MARY, HalunaDuenenposten_Arena_Text_GretaIntro, HalunaDuenenposten_Arena_Text_GretaDefeat
	msgbox HalunaDuenenposten_Arena_Text_GretaPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Arena_EventScript_Emil::
	trainerbattle_single TRAINER_PARKER, HalunaDuenenposten_Arena_Text_EmilIntro, HalunaDuenenposten_Arena_Text_EmilDefeat
	msgbox HalunaDuenenposten_Arena_Text_EmilPost, MSGBOX_AUTOCLOSE
	end

HalunaDuenenposten_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_PETALBURG_GYM, HalunaDuenenposten_Arena_EventScript_GuideAfter
	msgbox HalunaDuenenposten_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_EventScript_GuideAfter::
	msgbox HalunaDuenenposten_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaDuenenposten_Arena_Text_Guide:
	.string "Hey, angehender Champ!\\p"
	.string "Inselkönig ROCCO ist hart wie\\n"
	.string "der Fels der Wüste.\\p"
	.string "Wasser-, Pflanzen-, Kampf-, Boden-\\n"
	.string "und Stahl-Attacken knacken ihn!$"

HalunaDuenenposten_Arena_Text_GuideAfter:
	.string "Du hast ROCCO zerbröselt!\\n"
	.string "Unglaublich!$"

HalunaDuenenposten_Arena_Text_LeaderIntro:
	.string "Ich bin ROCCO. Ich habe jahrelang\\n"
	.string "die Felsen der Wüste erforscht.\\p"
	.string "Meine Pokémon sind so alt wie die\\n"
	.string "Sichelinsel selbst.\\p"
	.string "Zeig mir, ob du sie ins Wanken\\n"
	.string "bringst!$"

HalunaDuenenposten_Arena_Text_LeaderDefeat:
	.string "Steinschlag! Ich gebe mich\\n"
	.string "geschlagen.$"

HalunaDuenenposten_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das DÜNENSIEGEL\\n"
	.string "von ROCCO.$"

HalunaDuenenposten_Arena_Text_BadgeInfo:
	.string "Mit dem DÜNENSIEGEL gehorchen\\n"
	.string "dir Pokémon bis Level 50.\\p"
	.string "Nimm das hier auch mit!$"

HalunaDuenenposten_Arena_Text_ExplainTM:
	.string "Das ist FELSGRAB. Es trifft den\\n"
	.string "Gegner und macht ihn langsamer!\\p"
	.string "Durch die Wüste im Norden, in\\n"
	.string "Sternhafen, wartet die nächste\\l"
	.string "Prüfung!$"

HalunaDuenenposten_Arena_Text_LeaderPostBattle:
	.string "Unter dem Sand von Route 7 liegen\\n"
	.string "noch viele Geheimnisse.$"

HalunaDuenenposten_Arena_Text_OdaIntro:
	.string "Ich klopfe jeden Stein ab. Mal\\n"
	.string "sehen, wie hart du bist!$"

HalunaDuenenposten_Arena_Text_OdaDefeat:
	.string "Weicher als gedacht… ich!$"

HalunaDuenenposten_Arena_Text_OdaPost:
	.string "Sedimantur haben Salz in der\\n"
	.string "Rüstung. Das macht sie zäh.$"

HalunaDuenenposten_Arena_Text_GretaIntro:
	.string "Mein Wuffels buddelt am liebsten\\n"
	.string "im Sand!$"

HalunaDuenenposten_Arena_Text_GretaDefeat:
	.string "Sand im Getriebe!$"

HalunaDuenenposten_Arena_Text_GretaPost:
	.string "Meteno sind vom Himmel gefallen.\\n"
	.string "Wusstest du das?$"

HalunaDuenenposten_Arena_Text_EmilIntro:
	.string "Ich habe Fossilien in der Wüste\\n"
	.string "gefunden. Und wiederbelebt!$"

HalunaDuenenposten_Arena_Text_EmilDefeat:
	.string "Wieder ausgestorben…$"

HalunaDuenenposten_Arena_Text_EmilPost:
	.string "Vielleicht liegen in der Salzhöhle\\n"
	.string "noch mehr Fossilien.$"
"""


STAR_DOME = cut(SLA, 8, 8, 5, 5)               # Slateport's dome hall as the star gym, door at local (2, 4)


def sternhafen_arena():
    P = "HalunaSternhafen_Arena"
    with open(path("data", "maps", "DewfordTown_Gym", "map.json"), encoding="utf-8") as f:
        src = json.load(f)["object_events"]
    leader, takao, jocelyn, laura, guide = src[:5]
    objs = [gym_trainer("OBJ_EVENT_GFX_TATE", leader, P + "_EventScript_Leader"),
            gym_trainer("OBJ_EVENT_GFX_PSYCHIC_M", takao, P + "_EventScript_Viktor"),
            gym_trainer("OBJ_EVENT_GFX_LASS", jocelyn, P + "_EventScript_Luna"),
            gym_trainer("OBJ_EVENT_GFX_HEX_MANIAC", laura, P + "_EventScript_Iris"),
            gym_trainer("OBJ_EVENT_GFX_MAN_2", guide, P + "_EventScript_Guide")]
    return interior(P, "MAP_HALUNA_STERNHAFEN_ARENA", "DewfordTown_Gym", "MAP_HALUNA_STERNHAFEN", 5,
                    "MAPSEC_HALUNA_STERNHAFEN", "MUS_GYM", trial_objects(P, objs, leader, guide),
                    scripts=trial_scripts(P, STERNHAFEN_ARENA_SCRIPTS))


STERNHAFEN_ARENA_SCRIPTS = """HalunaSternhafen_Arena_MapScripts::
	.byte 0

HalunaSternhafen_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_TATE_AND_LIZA_1, HalunaSternhafen_Arena_Text_LeaderIntro, HalunaSternhafen_Arena_Text_LeaderDefeat, HalunaSternhafen_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_CALM_MIND, HalunaSternhafen_Arena_EventScript_GiveTM
	msgbox HalunaSternhafen_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_LeaderDefeated::
	message HalunaSternhafen_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaSternhafen_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_MOSSDEEP_GYM
	setflag FLAG_BADGE07_GET
	setvar VAR_0x8008, 7
	call Common_EventScript_SetGymTrainers
	goto HalunaSternhafen_Arena_EventScript_GiveTM
	end

HalunaSternhafen_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_PSYCHIC
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_CALM_MIND
	msgbox HalunaSternhafen_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_Viktor::
	trainerbattle_single TRAINER_PRESTON, HalunaSternhafen_Arena_Text_ViktorIntro, HalunaSternhafen_Arena_Text_ViktorDefeat
	msgbox HalunaSternhafen_Arena_Text_ViktorPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Arena_EventScript_Luna::
	trainerbattle_single TRAINER_MAURA, HalunaSternhafen_Arena_Text_LunaIntro, HalunaSternhafen_Arena_Text_LunaDefeat
	msgbox HalunaSternhafen_Arena_Text_LunaPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Arena_EventScript_Iris::
	trainerbattle_single TRAINER_SAMANTHA, HalunaSternhafen_Arena_Text_IrisIntro, HalunaSternhafen_Arena_Text_IrisDefeat
	msgbox HalunaSternhafen_Arena_Text_IrisPost, MSGBOX_AUTOCLOSE
	end

HalunaSternhafen_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_MOSSDEEP_GYM, HalunaSternhafen_Arena_EventScript_GuideAfter
	msgbox HalunaSternhafen_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_EventScript_GuideAfter::
	msgbox HalunaSternhafen_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaSternhafen_Arena_Text_Guide:
	.string "Hey, angehender Champ!\\p"
	.string "Inselkönigin SELENE liest die\\n"
	.string "Zukunft in den Sternen.\\p"
	.string "Käfer-, Geist- und Unlicht-\\n"
	.string "Attacken überraschen sie!$"

HalunaSternhafen_Arena_Text_GuideAfter:
	.string "Du hast SELENE besiegt! Das\\n"
	.string "hat sie wohl nicht kommen sehen!$"

HalunaSternhafen_Arena_Text_LeaderIntro:
	.string "Ich bin SELENE. Ich wusste, dass\\n"
	.string "du heute kommst.\\p"
	.string "Die Sterne über dem Hafen haben\\n"
	.string "es mir verraten.\\p"
	.string "Aber wie dieser Kampf ausgeht…\\n"
	.string "das zeigen sie mir nicht!$"

HalunaSternhafen_Arena_Text_LeaderDefeat:
	.string "Das stand nicht in den Sternen…\\n"
	.string "Du hast gewonnen.$"

HalunaSternhafen_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das STERNENSIEGEL\\n"
	.string "von SELENE.$"

HalunaSternhafen_Arena_Text_BadgeInfo:
	.string "Mit dem STERNENSIEGEL gehorchen\\n"
	.string "dir Pokémon bis Level 55.\\p"
	.string "Nimm das hier auch mit!$"

HalunaSternhafen_Arena_Text_ExplainTM:
	.string "Das ist PSYCHOKINESE. Eine starke\\n"
	.string "Attacke aus reiner Gedankenkraft!\\p"
	.string "Das letzte Siegel wartet in\\n"
	.string "Perlendorf, östlich der\\l"
	.string "Himmelsinsel.$"

HalunaSternhafen_Arena_Text_LeaderPostBattle:
	.string "Ich sehe einen Champion in deiner\\n"
	.string "Zukunft. Vielleicht.$"

HalunaSternhafen_Arena_Text_ViktorIntro:
	.string "Ich habe deinen Zug schon\\n"
	.string "vorhergesehen!$"

HalunaSternhafen_Arena_Text_ViktorDefeat:
	.string "Diesen Zug nicht…$"

HalunaSternhafen_Arena_Text_ViktorPost:
	.string "Psiaugon kann Gedanken lesen.\\n"
	.string "Meins liest gerade deine!$"

HalunaSternhafen_Arena_Text_LunaIntro:
	.string "Die Sterne sagen, du verlierst!\\n"
	.string "Glaube ich jedenfalls.$"

HalunaSternhafen_Arena_Text_LunaDefeat:
	.string "Die Sterne haben gelogen!$"

HalunaSternhafen_Arena_Text_LunaPost:
	.string "SELENE sieht wirklich alles.\\n"
	.string "Fast alles.$"

HalunaSternhafen_Arena_Text_IrisIntro:
	.string "Hihihi… Ich spüre eine starke\\n"
	.string "Aura um dich herum…$"

HalunaSternhafen_Arena_Text_IrisDefeat:
	.string "Die Aura war zu stark…$"

HalunaSternhafen_Arena_Text_IrisPost:
	.string "Nachts glitzern die Sterne im\\n"
	.string "Hafenbecken. Hihihi…$"
"""


def perlendorf_arena():
    P = "HalunaPerlendorf_Arena"
    with open(path("data", "maps", "RustboroCity_Gym", "map.json"), encoding="utf-8") as f:
        src = json.load(f)["object_events"]
    leader, josh, tommy, guide, marc = src
    objs = [gym_trainer("OBJ_EVENT_GFX_JUAN", leader, P + "_EventScript_Leader"),
            gym_trainer("OBJ_EVENT_GFX_BEAUTY", josh, P + "_EventScript_Amelie"),
            gym_trainer("OBJ_EVENT_GFX_LASS", tommy, P + "_EventScript_Bella"),
            gym_trainer("OBJ_EVENT_GFX_MAN_2", guide, P + "_EventScript_Guide"),
            gym_trainer("OBJ_EVENT_GFX_WOMAN_2", marc, P + "_EventScript_Clara")]
    return interior(P, "MAP_HALUNA_PERLENDORF_ARENA", "RustboroCity_Gym", "MAP_HALUNA_PERLENDORF", 5,
                    "MAPSEC_HALUNA_PERLENDORF", "MUS_GYM", trial_objects(P, objs, leader, guide),
                    scripts=trial_scripts(P, PERLENDORF_ARENA_SCRIPTS))


PERLENDORF_ARENA_SCRIPTS = """HalunaPerlendorf_Arena_MapScripts::
	.byte 0

HalunaPerlendorf_Arena_EventScript_Leader::
	trainerbattle_single TRAINER_JUAN_1, HalunaPerlendorf_Arena_Text_LeaderIntro, HalunaPerlendorf_Arena_Text_LeaderDefeat, HalunaPerlendorf_Arena_EventScript_LeaderDefeated, NO_MUSIC
	goto_if_unset FLAG_RECEIVED_TM_WATER_PULSE, HalunaPerlendorf_Arena_EventScript_GiveTM
	msgbox HalunaPerlendorf_Arena_Text_LeaderPostBattle, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_LeaderDefeated::
	message HalunaPerlendorf_Arena_Text_ReceivedBadge
	waitmessage
	call Common_EventScript_PlayGymBadgeFanfare
	msgbox HalunaPerlendorf_Arena_Text_BadgeInfo, MSGBOX_DEFAULT
	setflag FLAG_DEFEATED_SOOTOPOLIS_GYM
	setflag FLAG_BADGE08_GET
	setvar VAR_0x8008, 8
	call Common_EventScript_SetGymTrainers
	goto HalunaPerlendorf_Arena_EventScript_GiveTM
	end

HalunaPerlendorf_Arena_EventScript_GiveTM::
	giveitem ITEM_TM_CALM_MIND
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_TM_WATER_PULSE
	msgbox HalunaPerlendorf_Arena_Text_ExplainTM, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_Amelie::
	trainerbattle_single TRAINER_ANDREA, HalunaPerlendorf_Arena_Text_AmelieIntro, HalunaPerlendorf_Arena_Text_AmelieDefeat
	msgbox HalunaPerlendorf_Arena_Text_AmeliePost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Arena_EventScript_Bella::
	trainerbattle_single TRAINER_CRISSY, HalunaPerlendorf_Arena_Text_BellaIntro, HalunaPerlendorf_Arena_Text_BellaDefeat
	msgbox HalunaPerlendorf_Arena_Text_BellaPost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Arena_EventScript_Clara::
	trainerbattle_single TRAINER_BRIANNA, HalunaPerlendorf_Arena_Text_ClaraIntro, HalunaPerlendorf_Arena_Text_ClaraDefeat
	msgbox HalunaPerlendorf_Arena_Text_ClaraPost, MSGBOX_AUTOCLOSE
	end

HalunaPerlendorf_Arena_EventScript_Guide::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_SOOTOPOLIS_GYM, HalunaPerlendorf_Arena_EventScript_GuideAfter
	msgbox HalunaPerlendorf_Arena_Text_Guide, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_EventScript_GuideAfter::
	msgbox HalunaPerlendorf_Arena_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

HalunaPerlendorf_Arena_Text_Guide:
	.string "Hey, angehender Champ!\\p"
	.string "PERLA ist die stärkste Königin\\n"
	.string "des Archipels. Ihre Fee-Pokémon\\l"
	.string "sind zäher, als sie aussehen.\\p"
	.string "Gift- und Stahl-Attacken helfen\\n"
	.string "dir hier am meisten!$"

HalunaPerlendorf_Arena_Text_GuideAfter:
	.string "Alle acht Siegel! Jetzt wartet\\n"
	.string "nur noch die Gipfelliga!$"

HalunaPerlendorf_Arena_Text_LeaderIntro:
	.string "Willkommen, ich bin PERLA.\\p"
	.string "Eine Perle wächst über viele\\n"
	.string "Jahre in der Muschel, ganz still.\\p"
	.string "So ist auch die Stärke meiner\\n"
	.string "Pokémon gewachsen.\\p"
	.string "Zeig mir, ob du bereit für die\\n"
	.string "Gipfelliga bist!$"

HalunaPerlendorf_Arena_Text_LeaderDefeat:
	.string "Wie wunderschön… Du glänzt\\n"
	.string "heller als jede Perle.$"

HalunaPerlendorf_Arena_Text_ReceivedBadge:
	.string "{PLAYER} erhält das PERLENSIEGEL\\n"
	.string "von PERLA.$"

HalunaPerlendorf_Arena_Text_BadgeInfo:
	.string "Mit dem PERLENSIEGEL gehorcht\\n"
	.string "dir jedes Pokémon bis zur Liga.\\p"
	.string "Nimm das hier auch mit!$"

HalunaPerlendorf_Arena_Text_ExplainTM:
	.string "Das ist GEDANKENGUT. Es stärkt\\n"
	.string "Spezial-Angriff und Spezial-\\l"
	.string "Verteidigung.\\p"
	.string "Mit allen acht Siegeln darfst du\\n"
	.string "die Gipfelliga auf der\\l"
	.string "Himmelsinsel herausfordern!$"

HalunaPerlendorf_Arena_Text_LeaderPostBattle:
	.string "Die Gipfelliga wartet. Ich glaube\\n"
	.string "an dich!$"

HalunaPerlendorf_Arena_Text_AmelieIntro:
	.string "Riechst du das? Mein Parfum macht\\n"
	.string "meine Pokémon unwiderstehlich!$"

HalunaPerlendorf_Arena_Text_AmelieDefeat:
	.string "Verduftet…$"

HalunaPerlendorf_Arena_Text_AmeliePost:
	.string "PERLA taucht jeden Morgen nach\\n"
	.string "Perlen. Ganz ohne Tauchflasche!$"

HalunaPerlendorf_Arena_Text_BellaIntro:
	.string "Fee-Pokémon sind süß UND stark.\\n"
	.string "Pass auf!$"

HalunaPerlendorf_Arena_Text_BellaDefeat:
	.string "Gar nicht süß, dieser Ausgang!$"

HalunaPerlendorf_Arena_Text_BellaPost:
	.string "Backel riecht nach frischem Brot.\\n"
	.string "Ich bekomme immer Hunger.$"

HalunaPerlendorf_Arena_Text_ClaraIntro:
	.string "Unterschätz nie ein kleines\\n"
	.string "Pokémon mit einem großen Hammer!$"

HalunaPerlendorf_Arena_Text_ClaraDefeat:
	.string "Daneben gehämmert!$"

HalunaPerlendorf_Arena_Text_ClaraPost:
	.string "PERLAs Granforgita hat den\\n"
	.string "größten Hammer von allen.$"
"""


# --------------------------------------------------------------------------
# Post-Game: Sternenatoll - Atoll fuer Champions, Faehre ab Sternhafen
# --------------------------------------------------------------------------
def sternenatoll():
    W, H = 30, 24
    c = Canvas(W, H, SAND)
    c.rect(0, 0, W, 2, forest)
    c.rect(13, 0, 4, 2, GRASS)              # path north into the Urzeitwald (x 13-16)
    c.rect(0, 2, 2, 15, forest)
    c.rect(W - 2, 2, 2, 15, forest)
    c.rect(2, 2, W - 4, 15, GRASS)          # grassy inside of the atoll, sandy beach only in the south
    c.stamp(4, 3, POKECENTER)               # door (5, 6)
    c.stamp(9, 3, MART)                     # door (10, 6)
    c.stamp(20, 3, HOUSE_SMALL)             # door (21, 6)
    # a lagoon in the middle of the atoll
    patch(c, 10, 9, 10, 5, POND)
    for x, y in ((4, 10), (24, 10), (7, 14), (23, 14), (16, 7), (6, 9), (22, 9)):
        c.set(x, y, FLOWERS)
    for x, y in ((2, 16), (26, 16)):
        c.set(x, y, BOULDER)
    c.set(15, 6, SIGN)
    # beach and the ferry jetty in the south
    c.rect(0, 19, W, 1, SHORE_TOP)
    c.rect(0, 20, W, H - 20, WATER)
    c.stamp(13, 19, DOCK)
    border = [[WATER, WATER], [WATER, WATER]]

    obj = [
        npc("OBJ_EVENT_GFX_SAILOR", 15, 18, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaSternenatoll_EventScript_Sailor"),
        npc("OBJ_EVENT_GFX_COOLTRAINER_M", 8, 11, "MOVEMENT_TYPE_WANDER_UP_AND_DOWN", 0, 2, "HalunaSternenatoll_EventScript_Cooltrainer"),
        npc("OBJ_EVENT_GFX_EXPERT_F", 22, 12, "MOVEMENT_TYPE_FACE_LEFT", 0, 0, "HalunaSternenatoll_EventScript_Expert"),
    ]
    bg = [
        sign(15, 6, "HalunaSternenatoll_EventScript_Sign"),
        sign(6, 6, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaSternenatoll", id="MAP_HALUNA_STERNENATOLL",
        mapsec="MAPSEC_HALUNA_STERNENATOLL", music="MUS_HALUNA_TOWN", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Dewford", canvas=c, border=border, weather="WEATHER_SUNNY_CLOUDS",
        objects=obj, bg=bg,
        connections=[{"map": "MAP_HALUNA_URZEITWALD", "offset": 0, "direction": "up"}],
        warps=[door(5, 6, "MAP_HALUNA_STERNENATOLL_POKEMON_CENTER_1F"),
               door(10, 6, "MAP_HALUNA_STERNENATOLL_MART"),
               door(21, 6, "MAP_HALUNA_STERNENATOLL_HOUSE1")],
        scripts=STERNENATOLL_SCRIPTS,
    )


STERNENATOLL_SCRIPTS = """HalunaSternenatoll_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HalunaSternenatoll_OnTransition
	.byte 0

HalunaSternenatoll_OnTransition:
	setflag FLAG_VISITED_HALUNA_STERNENATOLL
	end

HalunaSternenatoll_EventScript_Sign::
	msgbox HalunaSternenatoll_Text_Sign, MSGBOX_SIGN
	end

HalunaSternenatoll_EventScript_Sailor::
	lock
	faceplayer
	msgbox HalunaSternenatoll_Text_Sailor, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HalunaSternenatoll_EventScript_SailorStay
	closemessage
	warp MAP_HALUNA_STERNHAFEN, 26, 6
	waitstate
	release
	end

HalunaSternenatoll_EventScript_SailorStay::
	msgbox HalunaSternenatoll_Text_SailorStay, MSGBOX_DEFAULT
	release
	end

HalunaSternenatoll_EventScript_Cooltrainer::
	msgbox HalunaSternenatoll_Text_Cooltrainer, MSGBOX_NPC
	end

HalunaSternenatoll_EventScript_Expert::
	msgbox HalunaSternenatoll_Text_Expert, MSGBOX_NPC
	end

HalunaSternenatoll_Text_Sign:
	.string "STERNENATOLL\\n"
	.string "“Nur für Champions.”$"

HalunaSternenatoll_Text_Sailor:
	.string "Zurück nach Sternhafen?$"

HalunaSternenatoll_Text_SailorStay:
	.string "Gut, ich warte am Steg.$"

HalunaSternenatoll_Text_Cooltrainer:
	.string "Hinter dem Atoll liegt ein uralter\\n"
	.string "Wald. Dort leben Drachen-Pokémon\\l"
	.string "wie vor tausend Jahren!$"

HalunaSternenatoll_Text_Expert:
	.string "Man sagt, die vier Wächter des\\n"
	.string "Archipels schlafen in einem Schrein\\l"
	.string "auf dieser Insel.$"
"""


def sternenatoll_interiors():
    town, sec, mus = "MAP_HALUNA_STERNENATOLL", "MAPSEC_HALUNA_STERNENATOLL", "MUS_HALUNA_TOWN"
    pc = nurse_room("HalunaSternenatoll_PokemonCenter_1F", "MAP_HALUNA_STERNENATOLL_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_STERNENATOLL", "OBJ_EVENT_GFX_COOLTRAINER_F",
                    s("Hier treffen sich die stärksten", "Trainer des ganzen Archipels!"))
    P = "HalunaSternenatoll_Mart"
    mart = interior(P, "MAP_HALUNA_STERNENATOLL_MART", "OldaleTown_Mart", town, 1, sec, "MUS_POKE_MART",
                    [npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 1, 3, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, P + "_EventScript_Clerk"),
                     npc("OBJ_EVENT_GFX_MAN_3", 9, 4, "MOVEMENT_TYPE_FACE_UP", 0, 0, P + "_EventScript_Npc")],
                    scripts=mart_scripts(P, ["ULTRA_BALL", "DUSK_BALL", "QUICK_BALL", "TIMER_BALL", "FULL_RESTORE",
                                             "MAX_POTION", "MAX_REVIVE", "FULL_HEAL", "MAX_REPEL",
                                             "RARE_CANDY", "PP_UP", "HP_UP", "PROTEIN", "CALCIUM"],
                                         s("Hier gibt es Ware, die man nur", "als Champion bekommt!")))
    h1 = talk_room("HalunaSternenatoll_House1", "MAP_HALUNA_STERNENATOLL_HOUSE1", "DewfordTown_House1",
                   town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_OLD_MAN", 3, 3, "MOVEMENT_TYPE_FACE_DOWN",
         s("Mein Großvater hat die Tapu", "noch mit eigenen Augen gesehen.", "Sie beschützen unsere Inseln.")),
    ])
    return [pc, mart, h1]


# --------------------------------------------------------------------------
# Post-Game: Urzeitwald - uralter Dschungel hinter dem Sternenatoll
# --------------------------------------------------------------------------
def urzeitwald():
    W, H = 30, 44
    c = Canvas(W, H, 0)
    c.rect(0, 0, W, H, jungle)
    open_ground = (cells_rect(11, 30, 8, 14)        # entrance from the atoll (x 13-16)
                   | cells_rect(3, 24, 16, 7)         # lower clearing
                   | cells_rect(3, 12, 8, 13)         # western glade
                   | cells_rect(9, 14, 18, 6)         # middle clearing
                   | cells_rect(19, 19, 8, 9)         # eastern glade
                   | cells_rect(5, 2, 21, 11))        # the clearing of the shrine
    for (x, y) in open_ground:
        c.set(x, y, GRASS)
    for x0, y0, w, h in ((4, 25, 6, 5), (12, 31, 2, 9), (4, 13, 5, 8), (14, 15, 6, 4),
                         (20, 21, 6, 6), (6, 8, 5, 4), (20, 8, 5, 4)):
        c.rect(x0, y0, w, h, TALL_GRASS)
    patch(c, 21, 2, 5, 4, POND)
    path = (cells_rect(14, 26, 3, H - 26) | cells_rect(10, 26, 6, 3) | cells_rect(10, 14, 3, 14)
            | cells_rect(10, 13, 14, 3) | cells_rect(13, 6, 3, 9))
    autotile(c, path, JUNGLE_DIRT)
    c.stamp(12, 2, RUIN_MOUND)                  # entrance to the Waechterschrein, door (14, 5)
    c.set(17, 40, SIGN)
    border = [[jungle(0, 0), jungle(1, 0)], [jungle(0, 1), jungle(1, 1)]]

    obj = [
        npc("OBJ_EVENT_GFX_EXPERT_M", 22, 24, "MOVEMENT_TYPE_FACE_LEFT", 0, 0, "HalunaUrzeitwald_EventScript_Researcher"),
        npc("OBJ_EVENT_GFX_COOLTRAINER_F", 6, 18, "MOVEMENT_TYPE_WANDER_UP_AND_DOWN", 0, 2, "HalunaUrzeitwald_EventScript_Cooltrainer"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 4, 12, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_11"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 26, 20, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_12"),
        npc("OBJ_EVENT_GFX_BREAKABLE_ROCK", 18, 30, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "EventScript_RockSmash", flag="FLAG_TEMP_13"),
    ]
    bg = [sign(17, 40, "HalunaUrzeitwald_EventScript_Sign")]
    return dict(
        name="HalunaUrzeitwald", id="MAP_HALUNA_URZEITWALD",
        mapsec="MAPSEC_HALUNA_URZEITWALD", music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Fortree", canvas=c, border=border, weather="WEATHER_SHADE",
        objects=obj, warps=[door(14, 5, "MAP_HALUNA_WAECHTERSCHREIN")], bg=bg,
        connections=[{"map": "MAP_HALUNA_STERNENATOLL", "offset": 0, "direction": "down"}],
        scripts=URZEITWALD_SCRIPTS,
    )


URZEITWALD_SCRIPTS = """HalunaUrzeitwald_MapScripts::
	.byte 0

HalunaUrzeitwald_EventScript_Sign::
	msgbox HalunaUrzeitwald_Text_Sign, MSGBOX_SIGN
	end

HalunaUrzeitwald_EventScript_Researcher::
	msgbox HalunaUrzeitwald_Text_Researcher, MSGBOX_NPC
	end

HalunaUrzeitwald_EventScript_Cooltrainer::
	msgbox HalunaUrzeitwald_Text_Cooltrainer, MSGBOX_NPC
	end

HalunaUrzeitwald_Text_Sign:
	.string "URZEITWALD\\n"
	.string "Achtung: wilde Drachen-Pokémon!$"

HalunaUrzeitwald_Text_Researcher:
	.string "Dieser Wald hat sich seit Urzeiten\\n"
	.string "nicht verändert. Hier leben die\\l"
	.string "Vorfahren der stärksten Drachen.\\p"
	.string "Mit etwas Glück siehst du sogar\\n"
	.string "ein Dragoran oder Despotar!$"

HalunaUrzeitwald_Text_Cooltrainer:
	.string "Ganz im Norden steht ein alter\\n"
	.string "Steinhügel. Er ist verschlossen,\\l"
	.string "aber man hört etwas darin…$"
"""


# --------------------------------------------------------------------------
# Post-Game: Waechterschrein - Schrein der vier Kapu unter dem Urzeitwald
# --------------------------------------------------------------------------
def waechterschrein():
    W, H = 27, 26
    floor_tiles = {0x201, 0x207, 0x211}
    walls = learn_walls(["LAYOUT_ANCIENT_TOMB", "LAYOUT_DESERT_RUINS", "LAYOUT_ISLAND_CAVE",
                         "LAYOUT_GRANITE_CAVE_1F", "LAYOUT_SEALED_CHAMBER_OUTER_ROOM", "LAYOUT_VICTORY_ROAD_B2F"],
                        floor_tiles | SEA_FAMILY)
    FLOOR = typ(0x201)
    ROCK = typ(0x212) if 0x212 in TYPICAL else walls.get(tuple([False] * 8), 0)
    floor = (cells_rect(6, 8, 15, 10)          # the great hall with the spring
             | cells_rect(12, 18, 3, 7)         # passage to the exit
             | cells_rect(11, 2, 5, 6)          # north alcove (Kapu-Riki)
             | cells_rect(1, 10, 5, 5)          # west alcove (Kapu-Fala)
             | cells_rect(21, 10, 5, 5)         # east alcove (Kapu-Toro)
             | cells_rect(3, 18, 6, 4) | cells_rect(6, 17, 3, 1))   # south-west alcove (Kapu-Kime)
    lake = cells_rect(10, 11, 7, 4)
    c = Canvas(W, H, ROCK)
    wall_autotile(c, floor, walls, ROCK)
    for (x, y) in floor:
        c.set(x, y, FLOOR)
    vr = read_layout("VictoryRoad_B2F", 46, 31)
    VR = typ_in(vr)
    cave_water = {0x27B, 0x180, 0x181, 0x189, 0x190, 0x192, 0x198, 0x19A, 0x179}
    for (x, y) in lake:
        c.set(x, y, VR[0x27B])
    water_autotile(c, lake, learn_water([vr], cave_water | {0x0B9, 0x0BB, 0x0B3, 0x0BC, 0x374, 0x375, 0x376,
                                                            0x150, 0x151, 0x158, 0x159, 0x15A, 0x15B}, cave_water))
    for (x, y) in floor:
        if (x, y - 1) in lake and (x, y) not in lake:
            c.set(x, y, VR[0x357])
    c.stamp(12, 24, RUIN_EXIT)
    border = [[ROCK, ROCK], [ROCK, ROCK]]

    obj = []
    for up, cap, x, y in TAPUS:
        o = npc(f"OBJ_EVENT_GFX_SPECIES(TAPU_{up})", x, y, "MOVEMENT_TYPE_FACE_DOWN", 0, 0,
                f"HalunaWaechterschrein_EventScript_Tapu{cap}", flag=f"FLAG_HALUNA_MET_TAPU_{up}")
        obj.append(o)
    obj.append(npc("OBJ_EVENT_GFX_OLD_WOMAN", 14, 20, "MOVEMENT_TYPE_FACE_UP", 0, 0, "HalunaWaechterschrein_EventScript_Priestess"))
    return dict(
        name="HalunaWaechterschrein", id="MAP_HALUNA_WAECHTERSCHREIN",
        mapsec="MAPSEC_HALUNA_WAECHTERSCHREIN", music="MUS_SEALED_CHAMBER", map_type="MAP_TYPE_UNDERGROUND",
        secondary="gTileset_Cave", canvas=c, border=border, weather="WEATHER_NONE",
        objects=obj, bg=[], connections=[],
        warps=[door(13, 24, "MAP_HALUNA_URZEITWALD")],
        scripts=WAECHTERSCHREIN_SCRIPTS,
    )


TAPUS = [('KOKO', 'Koko', 13, 3), ('LELE', 'Lele', 2, 12), ('BULU', 'Bulu', 24, 12), ('FINI', 'Fini', 5, 20)]

WAECHTERSCHREIN_SCRIPTS = """HalunaWaechterschrein_MapScripts::
	.byte 0

HalunaWaechterschrein_EventScript_TapuKoko::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TAPU_KOKO, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TAPU_KOKO, 70
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_TapuKoko_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_TapuKoko_Stay
	setflag FLAG_HALUNA_MET_TAPU_KOKO
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_TapuKoko_Stay::
	release
	end

HalunaWaechterschrein_EventScript_TapuLele::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TAPU_LELE, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TAPU_LELE, 70
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_TapuLele_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_TapuLele_Stay
	setflag FLAG_HALUNA_MET_TAPU_LELE
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_TapuLele_Stay::
	release
	end

HalunaWaechterschrein_EventScript_TapuBulu::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TAPU_BULU, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TAPU_BULU, 70
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_TapuBulu_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_TapuBulu_Stay
	setflag FLAG_HALUNA_MET_TAPU_BULU
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_TapuBulu_Stay::
	release
	end

HalunaWaechterschrein_EventScript_TapuFini::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_TAPU_FINI, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setwildbattle SPECIES_TAPU_FINI, 70
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaWaechterschrein_EventScript_TapuFini_Stay
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaWaechterschrein_EventScript_TapuFini_Stay
	setflag FLAG_HALUNA_MET_TAPU_FINI
	goto Common_EventScript_RemoveStaticPokemon
	end

HalunaWaechterschrein_EventScript_TapuFini_Stay::
	release
	end

HalunaWaechterschrein_EventScript_Priestess::
	msgbox HalunaWaechterschrein_Text_Priestess, MSGBOX_NPC
	end

HalunaWaechterschrein_Text_Priestess:
	.string "Willkommen im Wächterschrein.\\p"
	.string "Hier ruhen die vier Kapu, die\\n"
	.string "Wächter des Haluna-Archipels.\\p"
	.string "Sie kämpfen nur gegen Trainer, die\\n"
	.string "die Gipfelliga bezwungen haben.\\l"
	.string "Zeig ihnen deine Stärke!$"
"""

def duenenposten_interiors():
    town, sec, mus = "MAP_HALUNA_DUENENPOSTEN", "MAPSEC_HALUNA_DUENENPOSTEN", "MUS_HALUNA_TOWN"
    pc = nurse_room("HalunaDuenenposten_PokemonCenter_1F", "MAP_HALUNA_DUENENPOSTEN_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_DUENENPOSTEN", "OBJ_EVENT_GFX_CAMPER",
                    s("Im Sand der Wüste graben sich", "Pokémon ein. Man sieht nur ihre", "Augen herausschauen!"))
    P = "HalunaDuenenposten_Mart"
    mart = interior(P, "MAP_HALUNA_DUENENPOSTEN_MART", "MauvilleCity_Mart", town, 1, sec, "MUS_POKE_MART",
                    [npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 1, 3, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, P + "_EventScript_Clerk"),
                     npc("OBJ_EVENT_GFX_MAN_3", 7, 5, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, P + "_EventScript_Npc")],
                    scripts=mart_scripts(P, ["POKE_BALL", "GREAT_BALL", "ULTRA_BALL", "SUPER_POTION", "HYPER_POTION",
                                             "FULL_HEAL", "REVIVE", "ESCAPE_ROPE", "SUPER_REPEL", "MAX_REPEL"],
                                         s("In der Wüste ist ein Hypertrank", "Gold wert. Na ja, fast.")))
    h1 = talk_room("HalunaDuenenposten_House1", "MAP_HALUNA_DUENENPOSTEN_HOUSE1", "MauvilleCity_House2",
                   town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_OLD_MAN", 3, 3, "MOVEMENT_TYPE_FACE_DOWN",
         s("Früher führte eine Karawane", "durch die Wüste bis nach", "Sternhafen. Heute nimmt man das", "Fahrrad.")),
    ])
    h2 = talk_room("HalunaDuenenposten_House2", "MAP_HALUNA_DUENENPOSTEN_HOUSE2", "MauvilleCity_House1",
                   town, 3, sec, mus, [
        ("OBJ_EVENT_GFX_GIRL_3", 4, 4, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Ich habe ein Knattox in den", "Dünen gesehen. Es fuhr schneller", "als jedes Auto!")),
    ])
    return [pc, mart, h1, h2, duenenposten_arena()]


def lianendorf_interiors():
    town, sec, mus = "MAP_HALUNA_LIANENDORF", "MAPSEC_HALUNA_LIANENDORF", "MUS_HALUNA_TOWN"
    pc = nurse_room("HalunaLianendorf_PokemonCenter_1F", "MAP_HALUNA_LIANENDORF_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_LIANENDORF", "OBJ_EVENT_GFX_HIKER",
                    s("Die Baumhäuser sind durch Lianen", "verbunden. Nachts schaukeln dort", "die Tukanon hin und her."))
    h1 = talk_room("HalunaLianendorf_House1", "MAP_HALUNA_LIANENDORF_HOUSE1", "FortreeCity_House3",
                   town, 1, sec, mus, [
        ("OBJ_EVENT_GFX_OLD_WOMAN", 3, 2, "MOVEMENT_TYPE_FACE_DOWN",
         s("Ein Curelei bringt mir jeden", "Morgen frische Blumen. Wie lieb!")),
    ])
    h2 = talk_room("HalunaLianendorf_House2", "MAP_HALUNA_LIANENDORF_HOUSE2", "FortreeCity_House4",
                   town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_MAN_1", 4, 3, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Squawkabilly klauen hier alles,", "was glänzt. Sogar meine Brille!")),
    ])
    h3 = talk_room("HalunaLianendorf_House3", "MAP_HALUNA_LIANENDORF_HOUSE3", "FortreeCity_House5",
                   town, 3, sec, mus, [
        ("OBJ_EVENT_GFX_LITTLE_GIRL", 3, 3, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Von unserem Baumhaus aus sieht", "man bei klarer Sicht die", "Himmelsinsel!")),
    ])
    return [pc, h1, h2, h3, lianendorf_arena()]


# --------------------------------------------------------------------------
# Dschungelruinen - alte Hallen unter dem Dschungel, Eingang auf Route 5
# --------------------------------------------------------------------------
def dschungelruinen():
    W, H = 26, 24
    floor_tiles = {0x201, 0x207}
    walls = learn_walls(["LAYOUT_ANCIENT_TOMB", "LAYOUT_DESERT_RUINS", "LAYOUT_ISLAND_CAVE",
                         "LAYOUT_GRANITE_CAVE_1F", "LAYOUT_SEALED_CHAMBER_OUTER_ROOM"], floor_tiles)
    FLOOR = typ(0x201)
    ROCK = typ(0x212) if 0x212 in TYPICAL else walls.get(tuple([False] * 8), 0)
    floor = (cells_rect(9, 15, 8, 6)          # entrance hall
             | cells_rect(11, 10, 4, 5)       # corridor north
             | cells_rect(4, 4, 18, 6)        # great hall
             | cells_rect(1, 6, 3, 7)         # west chamber
             | cells_rect(22, 2, 3, 6)        # east chamber
             | cells_rect(1, 13, 6, 5)        # lower west chamber
             | cells_rect(12, 21, 3, 1))      # exit
    # pillars in the great hall
    for px in (7, 11, 15, 19):
        floor.discard((px, 6))
        floor.discard((px, 7))
    c = Canvas(W, H, ROCK)
    wall_autotile(c, floor, walls, ROCK)
    for (x, y) in floor:
        c.set(x, y, FLOOR)
    c.stamp(12, 21, RUIN_EXIT)
    border = [[ROCK, ROCK], [ROCK, ROCK]]

    obj = [
        npc("OBJ_EVENT_GFX_HEX_MANIAC", 3, 8, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, "HalunaDschungelruinen_EventScript_HexManiac"),
        npc("OBJ_EVENT_GFX_HIKER", 18, 9, "MOVEMENT_TYPE_WANDER_AROUND", 1, 0, "HalunaDschungelruinen_EventScript_Hiker"),
    ]
    return dict(
        name="HalunaDschungelruinen", id="MAP_HALUNA_DSCHUNGELRUINEN",
        mapsec="MAPSEC_HALUNA_DSCHUNGELRUINEN", music="MUS_SEALED_CHAMBER", map_type="MAP_TYPE_UNDERGROUND",
        secondary="gTileset_Cave", canvas=c, border=border, weather="WEATHER_NONE", show_name=True,
        objects=obj, warps=[door(13, 21, "MAP_HALUNA_ROUTE_5")], bg=[], connections=[],
        scripts=RUINEN_SCRIPTS,
    )


RUINEN_SCRIPTS = """HalunaDschungelruinen_MapScripts::
	.byte 0

HalunaDschungelruinen_EventScript_HexManiac::
	msgbox HalunaDschungelruinen_Text_HexManiac, MSGBOX_NPC
	end

HalunaDschungelruinen_EventScript_Hiker::
	msgbox HalunaDschungelruinen_Text_Hiker, MSGBOX_NPC
	end

HalunaDschungelruinen_Text_HexManiac:
	.string "Hihihi ... Hörst du das Klirren?\\n"
	.string "Das sind die Zwirrlicht in ihren\\l"
	.string "Teetassen. Sie mögen Besuch!$"

HalunaDschungelruinen_Text_Hiker:
	.string "Diese Hallen hat ein altes Volk\\n"
	.string "gebaut, lange vor den Dörfern.\\l"
	.string "Jetzt wohnen hier nur noch Geister.$"
"""


def fallhoehe_interiors():
    town, sec, mus = "MAP_HALUNA_FALLHOEHE", "MAPSEC_HALUNA_FALLHOEHE", "MUS_HALUNA_TOWN"
    pc = nurse_room("HalunaFallhoehe_PokemonCenter_1F", "MAP_HALUNA_FALLHOEHE_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_FALLHOEHE", "OBJ_EVENT_GFX_BUG_CATCHER",
                    s("In den Ruinen im Süden spukt es.", "Ich habe ein Zwirrlicht in einer", "alten Teetasse gesehen!"))
    P = "HalunaFallhoehe_Mart"
    mart = interior(P, "MAP_HALUNA_FALLHOEHE_MART", "FortreeCity_Mart", town, 1, sec, "MUS_POKE_MART",
                    [npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 1, 3, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, P + "_EventScript_Clerk"),
                     npc("OBJ_EVENT_GFX_WOMAN_2", 7, 5, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, P + "_EventScript_Npc")],
                    scripts=mart_scripts(P, ["POKE_BALL", "GREAT_BALL", "NET_BALL", "DUSK_BALL", "SUPER_POTION",
                                             "ANTIDOTE", "PARALYZE_HEAL", "AWAKENING", "ESCAPE_ROPE", "SUPER_REPEL"],
                                         s("Netzbälle sind super gegen die", "Käfer- und Wasser-Pokémon hier.")))
    h1 = talk_room("HalunaFallhoehe_House1", "MAP_HALUNA_FALLHOEHE_HOUSE1", "FortreeCity_House1",
                   town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_OLD_MAN", 3, 2, "MOVEMENT_TYPE_FACE_DOWN",
         s("Von hier oben höre ich den", "Wasserfall die ganze Nacht.", "Das beste Schlaflied der Welt!")),
    ])
    h2 = talk_room("HalunaFallhoehe_House2", "MAP_HALUNA_FALLHOEHE_HOUSE2", "FortreeCity_House2",
                   town, 3, sec, mus, [
        ("OBJ_EVENT_GFX_GIRL_2", 4, 3, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Mein Bruder klettert jeden Tag auf", "die Lianen in Lianendorf. Ich", "bleibe lieber hier unten!")),
    ])
    return [pc, mart, h1, h2, fallhoehe_arena()]


def thermalstadt_interiors():
    town, sec, mus = "MAP_HALUNA_THERMALSTADT", "MAPSEC_HALUNA_THERMALSTADT", "MUS_OLDALE"
    pc = nurse_room("HalunaThermalstadt_PokemonCenter_1F", "MAP_HALUNA_THERMALSTADT_POKEMON_CENTER_1F",
                    town, 0, sec, "MUS_POKE_CENTER", "HEAL_LOCATION_HALUNA_THERMALSTADT", "OBJ_EVENT_GFX_EXPERT_M",
                    s("Nach einem Bad in den Quellen und", "einer Runde bei Schwester Joy sind", "meine Pokémon wie neu!"))
    P = "HalunaThermalstadt_Mart"
    mart = interior(P, "MAP_HALUNA_THERMALSTADT_MART", "LavaridgeTown_Mart", town, 1, sec, "MUS_POKE_MART",
                    [npc("OBJ_EVENT_GFX_MART_EMPLOYEE", 1, 3, "MOVEMENT_TYPE_FACE_RIGHT", 0, 0, P + "_EventScript_Clerk"),
                     npc("OBJ_EVENT_GFX_MAN_3", 7, 5, "MOVEMENT_TYPE_WANDER_AROUND", 1, 1, P + "_EventScript_Npc")],
                    scripts=mart_scripts(P, ["POKE_BALL", "GREAT_BALL", "POTION", "SUPER_POTION", "ANTIDOTE",
                                             "BURN_HEAL", "ICE_HEAL", "PARALYZE_HEAL", "AWAKENING", "ESCAPE_ROPE",
                                             "REPEL", "SUPER_REPEL"],
                                         s("Ein Fluchtseil ist Pflicht, wenn man", "in den Glutkrater will.")))
    h1 = talk_room("HalunaThermalstadt_House1", "MAP_HALUNA_THERMALSTADT_HOUSE1", "LavaridgeTown_HerbShop",
                   town, 2, sec, mus, [
        ("OBJ_EVENT_GFX_OLD_WOMAN", 4, 3, "MOVEMENT_TYPE_FACE_DOWN",
         s("Hier verkaufe ich bald Kräuter", "aus dem Nebelwald. Sie sind bitter,", "aber sie helfen!")),
    ])
    h2 = talk_room("HalunaThermalstadt_House2", "MAP_HALUNA_THERMALSTADT_HOUSE2", "LavaridgeTown_House",
                   town, 3, sec, mus, [
        ("OBJ_EVENT_GFX_MAN_1", 3, 3, "MOVEMENT_TYPE_WANDER_AROUND",
         s("Wusstest du, dass Togedemaru", "Strom aus den heißen Quellen", "speichern kann? Na ja, fast.")),
    ])
    return [pc, mart, h1, h2, thermalstadt_arena()]


def npc(gfx, x, y, move, rx, ry, script, elevation=3, flag="0"):
    return {
        "graphics_id": gfx, "x": x, "y": y, "elevation": elevation,
        "movement_type": move, "movement_range_x": rx, "movement_range_y": ry,
        "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": "0",
        "script": script, "flag": flag,
    }


def sign(x, y, script, facing="BG_EVENT_PLAYER_FACING_ANY"):
    return {"type": "sign", "x": x, "y": y, "elevation": 0,
            "player_facing_dir": facing, "script": script}


# --------------------------------------------------------------------------
# Writing
# --------------------------------------------------------------------------
def write_map(m):
    if m.get("layout_id"):
        write_map_json(m, m["layout_id"])
        print("wrote", m["name"], "(layout", m["layout_id"] + ")")
        return
    c = m["canvas"]
    fix_secondary_blocks(c, m["secondary"], m["name"])
    lay_dir = path("data", "layouts", m["name"])
    os.makedirs(lay_dir, exist_ok=True)
    with open(os.path.join(lay_dir, "map.bin"), "wb") as f:
        f.write(c.bytes())
    with open(os.path.join(lay_dir, "border.bin"), "wb") as f:
        f.write(b"".join(struct.pack("<H", v) for r in m["border"] for v in r))

    layout_id = "LAYOUT_" + m["id"][4:]
    lj = path("data", "layouts", "layouts.json")
    with open(lj, encoding="utf-8") as f:
        layouts = json.load(f)
    entry = {
        "id": layout_id, "name": m["name"] + "_Layout", "width": c.w, "height": c.h,
        "primary_tileset": "gTileset_General", "secondary_tileset": m["secondary"],
        "border_filepath": f"data/layouts/{m['name']}/border.bin",
        "blockdata_filepath": f"data/layouts/{m['name']}/map.bin",
        "layout_version": "emerald",
    }
    layouts["layouts"] = [l for l in layouts["layouts"] if l.get("id") != layout_id] + [entry]
    with open(lj, "w", encoding="utf-8") as f:
        json.dump(layouts, f, indent=2, ensure_ascii=False)
        f.write("\n")

    write_map_json(m, layout_id)
    print("wrote", m["name"], f"{c.w}x{c.h}")


def write_map_json(m, layout_id):
    import sys
    sys.path.insert(0, path("tools", "haluna_trainers"))
    from route_trainers import objects_for
    sys.path.insert(0, path("tools", "haluna_story"))
    from story import objects_for as story_objects_for, coords_for as story_coords_for
    m["objects"] = list(m["objects"]) + objects_for(m["id"]) + story_objects_for(m["id"])
    m["coords"] = list(m.get("coords", [])) + story_coords_for(m["id"])
    map_dir = path("data", "maps", m["name"])
    os.makedirs(map_dir, exist_ok=True)
    indoor = m.get("map_type") == "MAP_TYPE_INDOOR"
    mj = {
        "id": m["id"], "name": m["name"], "layout": layout_id, "music": m["music"],
        "region": "REGION_HOENN", "region_map_section": m["mapsec"],
        "requires_flash": False, "weather": m.get("weather", "WEATHER_SUNNY"), "map_type": m["map_type"],
        "allow_cycling": not indoor, "allow_escaping": False, "allow_running": True,
        "show_map_name": m.get("show_name", True), "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
        "connections": m["connections"], "object_events": m["objects"],
        "warp_events": m["warps"], "coord_events": m.get("coords", []), "bg_events": m["bg"],
    }
    with open(os.path.join(map_dir, "map.json"), "w", encoding="utf-8") as f:
        json.dump(mj, f, indent=2, ensure_ascii=False)
        f.write("\n")
    scripts = os.path.join(map_dir, "scripts.inc")
    if not os.path.exists(scripts):
        with open(scripts, "w", encoding="utf-8") as f:
            f.write(m["scripts"])

    gj = path("data", "maps", "map_groups.json")
    with open(gj, encoding="utf-8") as f:
        groups = json.load(f)
    if MAP_GROUP not in groups["group_order"]:
        groups["group_order"].append(MAP_GROUP)
    groups.setdefault(MAP_GROUP, [])
    if m["name"] not in groups[MAP_GROUP]:
        groups[MAP_GROUP].append(m["name"])
    with open(gj, "w", encoding="utf-8") as f:
        json.dump(groups, f, indent=2, ensure_ascii=False)
        f.write("\n")

    es = path("data", "event_scripts.s")
    line = f'\t.include "data/maps/{m["name"]}/scripts.inc"\n'
    with open(es, encoding="utf-8") as f:
        text = f.read()
    if line not in text:
        anchor = "\t.include \"data/maps/DewfordTown/scripts.inc\"\n"
        assert anchor in text
        text = text.replace(anchor, anchor + line)
        with open(es, "w", encoding="utf-8") as f:
            f.write(text)


MAPS = [muschelbucht, route1, palmenhain, route2, korallenriff, aschental, route3, glutkrater, thermalstadt, route4, fallhoehe, route5, lianendorf, dschungelruinen, route6, duenenposten, route7, sternhafen, salzhoehle, salzhoehle_kammer, route8, himmelspfad, gipfelliga, perlendorf, route9, mondgrotte, bluetenhain, route10, sturmfels, route11, glasstrand, route12, sternenatoll, urzeitwald, waechterschrein]
INTERIORS = [muschelbucht_interiors, palmenhain_interiors, aschental_interiors, thermalstadt_interiors, fallhoehe_interiors, lianendorf_interiors, duenenposten_interiors, sternhafen_interiors, gipfelliga_interiors, perlendorf_interiors, bluetenhain_interiors, sternenatoll_interiors]

HEAL_LOCATIONS = [
    {"id": "HEAL_LOCATION_HALUNA_MUSCHELBUCHT", "map": "MAP_HALUNA_MUSCHELBUCHT", "x": 4, "y": 14,
     "respawn_map": "MAP_HALUNA_MUSCHELBUCHT_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_MUSCHELBUCHT_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_PALMENHAIN", "map": "MAP_HALUNA_PALMENHAIN", "x": 4, "y": 5,
     "respawn_map": "MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_PALMENHAIN_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_ASCHENTAL", "map": "MAP_HALUNA_ASCHENTAL", "x": 4, "y": 8,
     "respawn_map": "MAP_HALUNA_ASCHENTAL_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_ASCHENTAL_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_THERMALSTADT", "map": "MAP_HALUNA_THERMALSTADT", "x": 5, "y": 6,
     "respawn_map": "MAP_HALUNA_THERMALSTADT_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_THERMALSTADT_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_FALLHOEHE", "map": "MAP_HALUNA_FALLHOEHE", "x": 3, "y": 14,
     "respawn_map": "MAP_HALUNA_FALLHOEHE_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_FALLHOEHE_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_LIANENDORF", "map": "MAP_HALUNA_LIANENDORF", "x": 10, "y": 18,
     "respawn_map": "MAP_HALUNA_LIANENDORF_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_LIANENDORF_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_DUENENPOSTEN", "map": "MAP_HALUNA_DUENENPOSTEN", "x": 3, "y": 7,
     "respawn_map": "MAP_HALUNA_DUENENPOSTEN_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_DUENENPOSTEN_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_STERNHAFEN", "map": "MAP_HALUNA_STERNHAFEN", "x": 9, "y": 22,
     "respawn_map": "MAP_HALUNA_STERNHAFEN_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_STERNHAFEN_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_GIPFELLIGA", "map": "MAP_HALUNA_GIPFELLIGA", "x": 22, "y": 22,
     "respawn_map": "MAP_HALUNA_GIPFELLIGA_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_GIPFELLIGA_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_PERLENDORF", "map": "MAP_HALUNA_PERLENDORF", "x": 17, "y": 10,
     "respawn_map": "MAP_HALUNA_PERLENDORF_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_PERLENDORF_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_BLUETENHAIN", "map": "MAP_HALUNA_BLUETENHAIN", "x": 10, "y": 12,
     "respawn_map": "MAP_HALUNA_BLUETENHAIN_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_BLUETENHAIN_POKEMON_CENTER_1F_NURSE"},
    {"id": "HEAL_LOCATION_HALUNA_STERNENATOLL", "map": "MAP_HALUNA_STERNENATOLL", "x": 5, "y": 7,
     "respawn_map": "MAP_HALUNA_STERNENATOLL_POKEMON_CENTER_1F",
     "respawn_npc": "LOCALID_HALUNA_STERNENATOLL_POKEMON_CENTER_1F_NURSE"},
]


def write_heal_locations():
    hp = path("src", "data", "heal_locations.json")
    with open(hp, encoding="utf-8") as f:
        data = json.load(f)
    ids = {h["id"] for h in HEAL_LOCATIONS}
    data["heal_locations"] = [h for h in data["heal_locations"] if h["id"] not in ids] + HEAL_LOCATIONS
    with open(hp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    for fn in MAPS:
        write_map(fn())
    for fn in INTERIORS:
        for m in fn():
            write_map(m)
    write_heal_locations()
