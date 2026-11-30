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
    return {k: c.most_common(1)[0][0] for k, c in seen.items()}


TYPICAL = _typical_blocks()


def typ(metatile):
    return TYPICAL[metatile]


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


def forest(x, y):
    """Dense General-tileset forest; the 2x2 tree pattern repeats every 2 blocks."""
    if y % 2 == 0:
        return blk(0x1D4 + (x % 2), 1, 0)
    return blk(0x1E4 + (x % 2), 1, 0)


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
        mapsec="MAPSEC_HALUNA_MUSCHELBUCHT", music="MUS_DEWFORD", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=bg,
        connections=[{"map": "MAP_HALUNA_ROUTE_1", "offset": 0, "direction": "up"},
                     {"map": "MAP_HALUNA_KORALLENRIFF", "offset": 0, "direction": "right"}],
        scripts=MUSCHELBUCHT_SCRIPTS,
    )


MUSCHELBUCHT_SCRIPTS = """HalunaMuschelbucht_MapScripts::
	.byte 0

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
        mapsec="MAPSEC_HALUNA_ROUTE_1", music="MUS_ROUTE101", map_type="MAP_TYPE_ROUTE",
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
    c.stamp(20, 1, HOUSE_SMALL_2)                 # door (21, 4)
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
        npc("OBJ_EVENT_GFX_SAILOR", 25, 15, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaPalmenhain_EventScript_Sailor"),
        npc("OBJ_EVENT_GFX_TWIN", 16, 7, "MOVEMENT_TYPE_WANDER_LEFT_AND_RIGHT", 2, 0, "HalunaPalmenhain_EventScript_Girl"),
    ]
    bg = [
        sign(2, 6, "HalunaPalmenhain_EventScript_TownSign"),
        sign(5, 4, "Common_EventScript_ShowPokemonCenterSign", facing="BG_EVENT_PLAYER_FACING_NORTH"),
    ]
    return dict(
        name="HalunaPalmenhain", id="MAP_HALUNA_PALMENHAIN",
        mapsec="MAPSEC_HALUNA_PALMENHAIN", music="MUS_OLDALE", map_type="MAP_TYPE_TOWN",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=bg,
        connections=[{"map": "MAP_HALUNA_ROUTE_1", "offset": 3, "direction": "left"},
                     {"map": "MAP_HALUNA_ROUTE_2", "offset": 10, "direction": "right"}],
        scripts=PALMENHAIN_SCRIPTS,
    )


PALMENHAIN_SCRIPTS = """HalunaPalmenhain_MapScripts::
	.byte 0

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
        mapsec="MAPSEC_HALUNA_ROUTE_2", music="MUS_ROUTE104", map_type="MAP_TYPE_ROUTE",
        secondary="gTileset_Dewford", canvas=c, border=border,
        objects=obj, warps=[], bg=[],
        connections=[{"map": "MAP_HALUNA_PALMENHAIN", "offset": -10, "direction": "left"}],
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
        mapsec="MAPSEC_HALUNA_KORALLENRIFF", music="MUS_ROUTE104", map_type="MAP_TYPE_ROUTE",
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
    c = m["canvas"]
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

    map_dir = path("data", "maps", m["name"])
    os.makedirs(map_dir, exist_ok=True)
    mj = {
        "id": m["id"], "name": m["name"], "layout": layout_id, "music": m["music"],
        "region": "REGION_HOENN", "region_map_section": m["mapsec"],
        "requires_flash": False, "weather": "WEATHER_SUNNY", "map_type": m["map_type"],
        "allow_cycling": True, "allow_escaping": False, "allow_running": True,
        "show_map_name": True, "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
        "connections": m["connections"], "object_events": m["objects"],
        "warp_events": m["warps"], "coord_events": [], "bg_events": m["bg"],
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
    print("wrote", m["name"], f"{c.w}x{c.h}")


MAPS = [muschelbucht, route1, palmenhain, route2, korallenriff]

if __name__ == "__main__":
    for fn in MAPS:
        write_map(fn())
