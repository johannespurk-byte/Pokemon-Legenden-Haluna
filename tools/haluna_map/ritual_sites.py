"""
The eight ritual sites of the island trials.

The captain, the three trial trainers, the two tiki torches and the totem Pokemon are not in the
arena but on a place of their own out on the island, one per trial:

  Palmenhain   Lagune der Wellen     west of Route 1
  Aschental    Aschenlichtung        south of Route 3
  Thermalstadt Lava-Altar            east wall of the Glutkrater
  Fallhoehe    Windterrassen         south of Fallhoehe
  Lianendorf   Bluetenlichtung       south of the clearing on Route 5
  Duenenposten Steinkreis            south of Route 7
  Sternhafen   Sternenhuegel         west of Sternhafen
  Perlendorf   Perlengrotte          west wall of the Mondgrotte

build_maps.py draws the maps (site maps and the openings on the existing maps) and calls
split_trial() once per arena: it moves the trial out of the arena's scripts into the site's
scripts. The king / queen in the arena waits for FLAG_HALUNA_TRIAL_n, which the totem gives, and
hands over the seal. The art comes from ritual_art.py.
"""
import os
import re

import rites
import ritual_art

ROOT = ritual_art.ROOT
W, H = 21, 27                            # every site; the gate is at the bottom, the last row leads out
OUTLOOK = 4                              # rows below the way out, only to look at
CX = 10
TOTEM = (CX, 6)                          # on the mosaic
TORCHES = [(6, 8), (14, 8)]              # as in the arena; every site has its own ones (rites.py)
STATUES = [(7, 4), (13, 4)]              # beside the great totem pole
ARRIVE = (CX, 24)                        # under the gate

# arena prefix -> site
#   en / de: name; where_en / where_de: how to get there ("The captain holds the trial …")
#   entry: cells of the opening that lead in; back: where the player comes out again
SITES = {
    "HalunaPalmenhain": dict(
        n=1, theme="water", tileset="dewford", secondary="gTileset_Dewford", mapsec="MAPSEC_HALUNA_ROUTE_1",
        en="WAVE LAGOON", de="LAGUNE DER WELLEN",
        where_en="west of ROUTE 1", where_de="westlich von ROUTE 1",
        host="MAP_HALUNA_ROUTE_1", entry=[(1, 22), (1, 23)], back=(3, 22), weather="WEATHER_SUNNY",
        captain=(7, 20), trainers=[(13, 16), (6, 13), (6, 10)]),
    "HalunaAschental": dict(
        n=2, theme="ash", tileset="fallarbor", secondary="gTileset_Fallarbor", mapsec="MAPSEC_HALUNA_ROUTE_3",
        en="ASHEN GLADE", de="ASCHENLICHTUNG",
        where_en="south of ROUTE 3", where_de="südlich von ROUTE 3",
        host="MAP_HALUNA_ROUTE_3", entry=[(14, 19), (15, 19)], back=(14, 17), weather="WEATHER_VOLCANIC_ASH",
        captain=(7, 20), trainers=[(10, 15), (4, 11), (16, 11)]),
    "HalunaThermalstadt": dict(
        n=3, theme="lava", tileset="lavaridge", secondary="gTileset_Lavaridge", mapsec="MAPSEC_HALUNA_GLUTKRATER",
        en="LAVA ALTAR", de="LAVA-ALTAR",
        where_en="in the east of EMBER CRATER", where_de="im Osten des GLUTKRATERS",
        host="MAP_HALUNA_GLUTKRATER", entry=[(31, 17), (31, 18)], back=(29, 17), weather="WEATHER_DROUGHT",
        captain=(7, 20), trainers=[(4, 15), (16, 14), (5, 11)]),
    "HalunaFallhoehe": dict(
        n=4, theme="sky", tileset="ever_grande", secondary="gTileset_EverGrande", mapsec="MAPSEC_HALUNA_FALLHOEHE",
        en="WIND TERRACES", de="WINDTERRASSEN",
        where_en="south of FALLTOP", where_de="südlich von FALLHÖHE",
        host="MAP_HALUNA_FALLHOEHE", entry=[(14, 25), (15, 25)], back=(14, 23), weather="WEATHER_SUNNY_CLOUDS",
        captain=(7, 21), trainers=[(6, 15), (13, 14), (4, 8)]),
    "HalunaLianendorf": dict(
        n=5, theme="jungle", tileset="fortree", secondary="gTileset_Fortree", mapsec="MAPSEC_HALUNA_ROUTE_5",
        en="BLOSSOM GLADE", de="BLÜTENLICHTUNG",
        where_en="in the jungle of ROUTE 5", where_de="im Dschungel von ROUTE 5",
        host="MAP_HALUNA_ROUTE_5", entry=[(22, 29), (23, 29)], back=(22, 27), weather="WEATHER_SUNNY",
        captain=(7, 20), trainers=[(4, 17), (9, 13), (16, 12)]),
    "HalunaDuenenposten": dict(
        n=6, theme="rock", tileset="ever_grande", secondary="gTileset_EverGrande", mapsec="MAPSEC_HALUNA_ROUTE_7",
        en="STONE CIRCLE", de="STEINKREIS",
        where_en="south of ROUTE 7", where_de="südlich von ROUTE 7",
        host="MAP_HALUNA_ROUTE_7", entry=[(12, 36), (13, 36)], back=(12, 34), weather="WEATHER_SUNNY",
        captain=(7, 21), trainers=[(13, 18), (7, 14), (10, 11)]),
    "HalunaSternhafen": dict(
        n=7, theme="stars", tileset="mossdeep", secondary="gTileset_Mossdeep", mapsec="MAPSEC_HALUNA_STERNHAFEN",
        en="STAR HILL", de="STERNENHÜGEL",
        where_en="west of STARHAVEN", where_de="westlich von STERNHAFEN",
        host="MAP_HALUNA_STERNHAFEN", entry=[(0, 28), (0, 29)], back=(2, 28), weather="WEATHER_SHADE",
        captain=(7, 20), trainers=[(6, 18), (14, 17), (6, 11)]),
    "HalunaPerlendorf": dict(
        n=8, theme="pearl", tileset="cave", secondary="gTileset_Cave", mapsec="MAPSEC_HALUNA_MONDGROTTE",
        en="PEARL GROTTO", de="PERLENGROTTE",
        where_en="in the west of MOON GROTTO", where_de="im Westen der MONDGROTTE",
        host="MAP_HALUNA_MONDGROTTE", entry=[(0, 12), (0, 13)], back=(2, 12), weather="WEATHER_NONE",
        captain=(7, 21), trainers=[(15, 17), (10, 14), (4, 11)]),
}
for _k, _s in SITES.items():
    _s["map"] = "MAP_" + re.sub(r"(?<=[a-z])(?=[A-Z])", "_", _k).upper() + "_RITUAL"
    _s["name"] = _k + "_Ritual"


def site_of(arena):
    return SITES[arena[:-len("_Arena")]]


# ------------------------------------------------------------------ drawing ----
def coast(B, c, land):
    """sand with a water line around it; only the inner cells can be walked on"""
    def inside(x, y):
        return (min(max(x, 0), c.w - 1), min(max(y, 0), c.h - 1)) in land
    T = {"n": 0x11C, "s": 0x12C, "w": 0x123, "e": 0x125, "nw": 0x11B, "ne": 0x11D, "sw": 0x12B, "se": 0x12D,
         "inw": 0x13D, "ine": 0x13E, "isw": 0x145, "ise": 0x146}
    for (x, y) in land:
        n, s, w, e = not inside(x, y - 1), not inside(x, y + 1), not inside(x - 1, y), not inside(x + 1, y)
        k = ("n" if n else "s" if s else "") + ("w" if w else "e" if e else "")
        if not k:
            for d, dx, dy in (("inw", -1, -1), ("ine", 1, -1), ("isw", -1, 1), ("ise", 1, 1)):
                if not inside(x + dx, y + dy):
                    k = d
        c.set(x, y, B.blk(T[k], 1, 3) if k else B.SAND)


def rects(B, *rs):
    out = set()
    for r in rs:
        out |= B.cells_rect(*r)
    return {p for p in out if 0 <= p[0] < W and 0 <= p[1] < H}


def draw_lagoon(B):
    c = B.Canvas(W, H, B.WATER)
    for y in range(H):
        for x in range(W):
            c.set(x, y, B.blk(0x170, 1, 1))
    land = rects(B, (2, 18, 17, 9), (11, 14, 6, 5), (4, 12, 13, 4), (4, 9, 5, 5), (1, 0, 19, 11))
    coast(B, c, land)
    for x, y in ((0, 12), (18, 14), (18, 12), (7, 16)):
        c.stamp(x, y, [[v | 0x400 if not v & 0xC00 else v for v in r] for r in B.SEA_ROCK])
    for x, y in ((3, 2), (17, 2), (3, 6), (17, 6), (16, 24), (4, 24), (16, 20), (4, 19)):
        c.set(x, y, B.TREE_A)
    path = [(13, 20), (13, 18), (14, 16), (13, 14), (11, 13), (9, 13), (7, 12), (6, 11)]
    return c, [[B.blk(0x170, 1, 1)] * 2] * 2, path, [(4, 22), (16, 22)], {(x, y) for x, y in land if c.g[y][x] == B.SAND}


def draw_ash(B):
    c = B.Canvas(W, H, B.ASH)
    c.rect(0, 0, W, H, B.ash_forest)
    land = rects(B, (4, 18, 13, 9), (8, 13, 5, 6), (2, 10, 17, 6), (2, 0, 17, 12))
    for p in land:
        c.set(*p, B.ASH)
    for x0, y0, w, h in ((2, 14, 4, 2), (15, 14, 4, 2), (4, 24, 3, 2), (14, 18, 3, 3)):
        c.rect(x0, y0, w, h, B.ASH_GRASS)
    path = [(10, 21), (10, 19), (10, 17), (8, 14), (6, 13), (4, 12), (12, 14), (14, 13), (16, 12), (10, 12)]
    return c, [[B.ash_forest(0, 0), B.ash_forest(1, 0)], [B.ash_forest(0, 1), B.ash_forest(1, 1)]], path, \
        [(3, 2), (17, 2), (3, 6), (17, 6), (5, 20), (15, 23)], land


def draw_lava(B):
    cave_floor = {0x308, 0x310}
    walls = B.learn_walls(["LAYOUT_FIERY_PATH", "LAYOUT_MAGMA_HIDEOUT_1F", "LAYOUT_MAGMA_HIDEOUT_2F_1R",
                           "LAYOUT_MAGMA_HIDEOUT_4F", "LAYOUT_MT_CHIMNEY"], cave_floor | {0x3A2, 0x2BD, 0x333})
    rock, floor_b = B.typ(0x271), B.typ(0x308)
    floor = rects(B, (4, 19, 13, 8), (2, 10, 5, 11), (14, 10, 5, 11), (2, 2, 17, 8))
    lava = rects(B, (8, 12, 5, 5))
    lava -= {(8, 12), (12, 12), (8, 16), (12, 16)}
    ring = rects(B, (7, 11, 7, 7))
    c = B.Canvas(W, H, rock)
    B.wall_autotile(c, floor | lava, walls, rock)
    for p in floor - ring:
        c.set(*p, floor_b)
    for (x, y) in lava:
        c.set(x, y, (B.blk(0x2BD, 1, 0), B.blk(0x333, 1, 0))[(x * 3 + y * 5) % 7 == 0])
    path = [(10, 21), (7, 20), (4, 19), (4, 17), (3, 14), (4, 12), (14, 20), (16, 18), (17, 15), (16, 12)]
    return c, [[rock, rock], [rock, rock]], path, [(3, 4), (17, 4), (5, 23), (15, 23)], floor - ring


def draw_terraces(B):
    M = B.typ_in(B.MPE)
    walls = B.learn_walls(["LAYOUT_MT_PYRE_EXTERIOR", "LAYOUT_MT_PYRE_SUMMIT"],
                          {0x001, 0x004, 0x00D, 0x1E0, 0x1E2, 0x1D8, 0x1D9, 0x0AF, 0x0CF, 0x251, 0x121},
                          allowed=set(range(0x070, 0x0B0)))
    rock = M[0x071]
    stairs = rects(B, (5, 17, 2, 3), (14, 10, 2, 3))
    floor = rects(B, (3, 20, 15, 7), (3, 13, 15, 4), (2, 1, 17, 9)) | stairs
    c = B.Canvas(W, H, rock)
    B.wall_autotile(c, floor, walls, rock)
    for p in floor:
        c.set(*p, B.GRASS)
    for (x, y) in stairs:
        c.set(x, y, M[0x0AF] if (x - (5 if y > 14 else 14)) == 0 else M[0x0CF])
    for x, y in ((4, 21), (16, 21), (4, 25), (16, 25), (17, 13), (9, 13), (3, 3), (17, 3), (3, 8), (17, 8), (3, 16), (12, 16)):
        c.set(x, y, B.FLOWERS)
    path = [(10, 21), (8, 21), (6, 20), (7, 16), (9, 15), (11, 15), (13, 14), (15, 13)]
    return c, [[rock, rock], [rock, rock]], path, [(3, 6), (17, 6), (16, 16), (4, 23)], floor - stairs


def draw_glade(B):
    c = B.Canvas(W, H, 0)
    c.rect(0, 0, W, H, B.jungle)
    land = rects(B, (3, 19, 15, 8), (2, 11, 5, 9), (2, 11, 17, 5), (2, 1, 17, 10))
    for p in land:
        c.set(*p, B.GRASS)
    for x, y in ((3, 13), (17, 14), (12, 15), (3, 2), (17, 2), (3, 6), (17, 6), (4, 25), (16, 25), (14, 20), (16, 22),
                 (8, 11), (12, 11), (4, 22), (2, 18), (6, 15)):
        c.set(x, y, B.FLOWERS)
    c.rect(13, 14, 4, 2, B.TALL_GRASS)
    B.patch(c, 9, 16, 9, 3, B.POND)
    for x in range(9, 18):                 # the pond only decorates the jungle between the clearings
        for y in (16, 17, 18):
            c.set(x, y, (c.g[y][x] & 0xF3FF) | 0x400)
    path = [(10, 21), (8, 20), (6, 19), (5, 17), (4, 15), (6, 13), (8, 12), (10, 12)]
    return c, [[B.jungle(0, 0), B.jungle(1, 0)], [B.jungle(0, 1), B.jungle(1, 1)]], path, \
        [(4, 4), (16, 4), (15, 23), (5, 24)], land


def draw_circle(B):
    walls = B.learn_walls(["LAYOUT_ROUTE111"], {0x251, 0x121, 0x001, 0x00D, 0x124}, allowed=set(range(0x070, 0x090)))
    rock = B.DESERT_ROCK
    floor = rects(B, (2, 1, 17, 18), (4, 18, 15, 9)) - rects(B, (2, 1, 2, 2))
    c = B.Canvas(W, H, rock)
    B.wall_autotile(c, floor, walls, rock)
    for p in floor:
        c.set(*p, B.SAND)
    path = [(10, 21), (10, 19), (10, 17), (10, 15), (10, 13)]
    # the stone circle around the way to the altar
    stones = [(3, 6), (17, 6), (3, 10), (17, 10), (4, 14), (16, 14), (7, 17), (13, 16), (5, 22), (15, 22)]
    stones += rites.RITES["HalunaDuenenposten"]["stones"]
    return c, [[rock, rock], [rock, rock]], path, stones, floor


def draw_hill(B):
    c = B.Canvas(W, H, 0)
    c.rect(0, 0, W, H, B.forest)
    land = rects(B, (4, 18, 13, 9), (2, 10, 17, 9), (2, 0, 17, 11))
    for p in land:
        c.set(*p, B.GRASS)
    for x0 in (2, 13):                     # two ponds that mirror the stars
        B.patch(c, x0, 12, 6, 5, B.POND)
        for (x, y) in B.cells_rect(x0, 12, 6, 5):
            c.set(x, y, (c.g[y][x] & 0xF3FF) | 0x400)
    for x, y in ((3, 2), (17, 2), (3, 6), (17, 6), (8, 12), (12, 12), (8, 16), (12, 16), (5, 20), (15, 20), (5, 25), (15, 25),
                 (3, 10), (17, 10), (4, 17), (16, 17)):
        c.set(x, y, B.FLOWERS)
    path = [(10, 21), (10, 19), (10, 17), (10, 15), (10, 13), (10, 11)]
    return c, [[B.forest(0, 0), B.forest(1, 0)], [B.forest(0, 1), B.forest(1, 1)]], path, \
        [(3, 4), (17, 4), (6, 23), (14, 23)], land


def draw_grotto(B):
    floor_tiles = {0x201, 0x207, 0x211}
    walls = B.learn_walls(["LAYOUT_ANCIENT_TOMB", "LAYOUT_DESERT_RUINS", "LAYOUT_ISLAND_CAVE",
                           "LAYOUT_GRANITE_CAVE_1F", "LAYOUT_SEALED_CHAMBER_OUTER_ROOM", "LAYOUT_VICTORY_ROAD_B2F"],
                          floor_tiles | B.SEA_FAMILY)
    plain = B.typ(0x201)
    rock = B.typ(0x212) if 0x212 in B.TYPICAL else walls.get(tuple([False] * 8), 0)
    floor = rects(B, (2, 2, 17, 22), (5, 22, 11, 5))
    lake = rects(B, (2, 16, 10, 3), (9, 11, 10, 2)) - {(2, 11)}
    c = B.Canvas(W, H, rock)
    B.wall_autotile(c, floor, walls, rock)
    for p in floor:
        c.set(*p, plain)
    vr = B.read_layout("VictoryRoad_B2F", 46, 31)
    VR = B.typ_in(vr)
    cave_water = {0x27B, 0x180, 0x181, 0x189, 0x190, 0x192, 0x198, 0x19A, 0x179}
    for p in lake:
        c.set(*p, VR[0x27B])
    B.water_autotile(c, lake, B.learn_water([vr], cave_water | {0x0B9, 0x0BB, 0x0B3, 0x0BC, 0x374, 0x375, 0x376,
                                                                0x150, 0x151, 0x158, 0x159, 0x15A, 0x15B}, cave_water))
    for (x, y) in floor:
        if (x, y - 1) in lake and (x, y) not in lake:
            c.set(x, y, VR[0x357])
    path = [(10, 22), (12, 20), (14, 18), (14, 16), (12, 15), (10, 14), (8, 14), (6, 13), (5, 11)]
    return c, [[rock, rock], [rock, rock]], path, [(6, 24), (14, 24)] + rites.RITES["HalunaPerlendorf"]["spots"], floor - lake


DRAW = {"water": draw_lagoon, "ash": draw_ash, "lava": draw_lava, "sky": draw_terraces, "jungle": draw_glade,
        "rock": draw_circle, "stars": draw_hill, "pearl": draw_grotto}


def build_site(B, key):
    cfg = SITES[key]
    ids = ritual_art.load(cfg["tileset"])[cfg["theme"]]
    c, border, path, stones, land = DRAW[cfg["theme"]](B)
    B.fix_secondary_blocks(c, cfg["secondary"], cfg["name"])
    solid = lambda m: B.blk(m, 1, 3)        # noqa: E731
    free = lambda m: B.blk(m, 0, 3)         # noqa: E731
    people = [TOTEM, cfg["captain"]] + cfg["trainers"]
    for x, y in path:
        if (x, y) in land and (x, y) not in people:
            c.set(x, y, free(ids["step"]))
    # the plaza with the mosaic, the great pole, statues and the cold torches
    for y in range(2, 10):
        for x in range(5, 16):
            r = 0 if y == 2 else 2 if y == 9 else 1
            k = 0 if x == 5 else 2 if x == 15 else 1
            c.set(x, y, free(ids["plaza"][r][k]))
    for r in range(3):
        for k in range(3):
            c.set(CX - 1 + k, 2 + r, solid(ids["pole"][r][k]))
            c.set(CX - 1 + k, 5 + r, free(ids["mosaic"][r][k]))
    for x, y in STATUES:
        c.set(x, y - 1, solid(ids["statue_plaza"][0]))
        c.set(x, y, solid(ids["statue_plaza"][1]))
    for r in range(3):
        for k in range(5):
            c.set(CX - 2 + k, 22 + r, (solid if k in (0, 4) else free)(ids["gate"][r][k]))
    for x, y in stones:
        c.set(x, y - 1, solid(ids["stone"][0]))
        c.set(x, y, solid(ids["stone"][1]))
    rites.patch_canvas(B, key, ids, c, solid, free)
    check(key, cfg, c)
    out = exits(c)
    c = with_outlook(B, c)

    P = cfg["name"]
    arena = key + "_Arena"
    t = B.ISLAND_TRIALS[arena]
    gfx = trainer_people(arena)
    E = P + "_EventScript_"
    obj = []
    for (who, pic, sight), (x, y) in zip(gfx, cfg["trainers"]):
        o = B.npc(pic, x, y, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, E + who)
        if rites.RITES[key]["kind"] != "BOULDERS":      # there nobody may walk into the way of the boulders
            o["trainer_type"], o["trainer_sight_or_berry_tree_id"] = "TRAINER_TYPE_SEE_ALL_DIRECTIONS", sight
        obj.append(o)
    obj.append(B.npc(t[7], *cfg["captain"], "MOVEMENT_TYPE_FACE_DOWN", 0, 0, E + "Captain"))
    totem = B.npc(f"OBJ_EVENT_GFX_SPECIES({t[9]})", *TOTEM, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, E + "Totem",
                  flag="FLAG_TEMP_13")
    totem["local_id"] = totem_local_id(P)
    obj.append(totem)
    bg, boulders = rites.events(B, key, E)
    obj += boulders
    bg += [B.sign(x, y, E + "Pole") for x, y in ((CX - 1, 4), (CX, 4), (CX + 1, 4))]
    bg += [B.sign(x, y, E + "Sign") for x, y in ((CX - 2, 24), (CX + 2, 24))]
    return dict(
        name=P, id=cfg["map"], mapsec=cfg["mapsec"], music="MUS_SEALED_CHAMBER", map_type="MAP_TYPE_ROUTE",
        secondary=cfg["secondary"], canvas=c, border=border, weather=cfg["weather"], show_name=False,
        objects=obj, warps=[], bg=bg, connections=[],
        coords=[B.trigger(x, y, E + "Leave", "VAR_TEMP_1", 0) 
                for x, y in out], scripts="")


def exits(c):
    """the whole bottom row leads out again"""
    return [(x, H - 1) for x in range(W) if not c.g[H - 1][x] & 0xC00]


def with_outlook(B, c):
    """a few more rows below the way out (nobody gets there): otherwise the player would walk
    towards the border blocks"""
    n = B.Canvas(W, H + OUTLOOK, 0)
    for y in range(H + OUTLOOK):
        src = y if y < H else H - 2 + (y - H) % 2
        for x in range(W):
            n.g[y][x] = c.g[src][x]
    return n


def check(key, cfg, c):
    """everybody can be talked to and the way out is open"""
    people = {TOTEM, cfg["captain"]} | set(cfg["trainers"])
    boulders = set(rites.RITES[key].get("boulders", []))
    ok = {(x, y) for y in range(H) for x in range(W) if not c.g[y][x] & 0xC00 and c.g[y][x] >> 12 != 1} - people - boulders
    for p in people:
        assert not c.g[p[1]][p[0]] & 0xC00, f"{key}: person on a wall at {p}"
    seen, todo = {ARRIVE}, [ARRIVE]
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in ok and q not in seen:
                seen.add(q)
                todo.append(q)
    for x, y in people:
        assert any(q in seen for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))), f"{key}: no way to {x, y}"
    for cells in rites.targets(key):
        assert any(q in seen for x, y in cells for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))), \
            f"{key}: no way to {cells}"
    if rites.RITES[key]["kind"] == "TIMER":
        rites.RITES[key]["steps"] = rites.budget(key, seen)
    assert (CX, H - 1) in exits(c) and all(e in seen for e in exits(c)), key


def measure_rites():
    """rites.py on its own: the step budget comes from the finished map"""
    import build_maps
    for key in SITES:
        build_site(build_maps, key)


def totem_local_id(P):
    return f"LOCALID_{P.upper()}_TOTEM"


# the three trial trainers of every site: name, graphics (tools/haluna_characters/gym_crew.py), sight
_CREW = {
    "HalunaPalmenhain_Arena": [("Jannik", 2), ("Lotta", 3), ("Bernd", 3)],
    "HalunaAschental_Arena": [("Hugo", 3), ("Ella", 3), ("Tim", 2)],
    "HalunaThermalstadt_Arena": [("Finn", 2), ("Lena", 3), ("Karl", 3)],
    "HalunaFallhoehe_Arena": [("Paul", 3), ("Tobi", 2), ("Mira", 2)],
    "HalunaLianendorf_Arena": [("Jonas", 3), ("Rosa", 3), ("Lukas", 2)],
    "HalunaDuenenposten_Arena": [("Oda", 2), ("Greta", 3), ("Emil", 3)],
    "HalunaSternhafen_Arena": [("Viktor", 3), ("Luna", 3), ("Iris", 2)],
    "HalunaPerlendorf_Arena": [("Amelie", 3), ("Bella", 3), ("Clara", 2)],
}


def trainer_people(arena):
    return [(n, "OBJ_EVENT_GFX_GYM_" + n.upper(), str(r)) for n, r in _CREW[arena]]


# ---------------------------------------------------------------- entrances ----
def entrance(B, m):
    """the opening on an existing map: two tiki statues beside it, the way in and the sign"""
    for key, cfg in SITES.items():
        if cfg["host"] != m["id"]:
            continue
        c = m["canvas"]
        B.fix_secondary_blocks(c, m["secondary"], m["name"])
        theme, host = cfg["theme"], HOST_ART[cfg["host"]]
        ids = ritual_art.load(host[0])[theme]
        st = ids[host[1]]
        E = cfg["name"] + "_EventScript_"
        for x, y in host[2]:
            for r in (0, 1):
                assert not c.g[y - 1 + r][x] & 0xC00, (key, "statue on a wall", x, y - 1 + r)
                c.set(x, y - 1 + r, B.blk(st[r], 1, 3))
            m["bg"] = list(m.get("bg", [])) + [B.sign(x, y, E + "Sign")]
        for x, y in cfg["entry"]:
            assert not c.g[y][x] & 0xC00, (key, "entry blocked", x, y)
        m["coords"] = list(m.get("coords", [])) + [B.trigger(x, y, E + "Enter", "VAR_TEMP_1", 0) for x, y in cfg["entry"]]
    return m


# host map -> tileset of that map, name of the statue, lower halves of the two statues
HOST_ART = {
    "MAP_HALUNA_ROUTE_1": ("dewford", "statue_grass", [(3, 21), (3, 25)]),
    "MAP_HALUNA_ROUTE_3": ("fallarbor", "statue", [(13, 17), (16, 17)]),
    "MAP_HALUNA_GLUTKRATER": ("lavaridge", "statue", [(29, 16), (29, 20)]),
    "MAP_HALUNA_FALLHOEHE": ("fortree", "statue", [(13, 23), (16, 23)]),
    "MAP_HALUNA_ROUTE_5": ("fortree", "statue", [(21, 27), (24, 27)]),
    "MAP_HALUNA_ROUTE_7": ("mauville", "statue", [(11, 34), (14, 34)]),
    "MAP_HALUNA_STERNHAFEN": ("slateport", "statue", [(2, 27), (2, 31)]),
    "MAP_HALUNA_MONDGROTTE": ("cave", "statue", [(3, 11), (3, 15)]),
}


# ------------------------------------------------------------------ scripts ----
def blocks(text):
    """[(label or None, text)] in file order"""
    out, pos = [], 0
    marks = [m.start() for m in re.finditer(r"^\w+:{1,2}\s*$", text, re.M)]
    if not marks:
        return [(None, text)]
    out.append((None, text[:marks[0]]))
    for a, b in zip(marks, marks[1:] + [len(text)]):
        out.append((re.match(r"\w+", text[a:]).group(0), text[a:b]))
    return out


def lines(*pages):
    """pages of at most two lines -> .string directives"""
    out = []
    for i, p in enumerate(pages):
        ls = p.split("|")
        for j, l in enumerate(ls):
            assert len(re.sub(r"\{\w+\}", "00", l)) <= 40, l
            end = "\\n" if j == 0 and len(ls) > 1 else "\\l" if j < len(ls) - 1 else "\\p" if i < len(pages) - 1 else "$"
            out.append(f'\t.string "{l}{end}"')
    return "\n".join(out) + "\n"


GUIDES = {   # who stands at the door of the arena now
    "HalunaPalmenhain_Arena": "OBJ_EVENT_GFX_WOMAN_2", "HalunaAschental_Arena": "OBJ_EVENT_GFX_MAN_3",
    "HalunaThermalstadt_Arena": "OBJ_EVENT_GFX_EXPERT_F", "HalunaFallhoehe_Arena": "OBJ_EVENT_GFX_CAMPER",
    "HalunaLianendorf_Arena": "OBJ_EVENT_GFX_PICNICKER", "HalunaDuenenposten_Arena": "OBJ_EVENT_GFX_EXPERT_M",
    "HalunaSternhafen_Arena": "OBJ_EVENT_GFX_PSYCHIC_M", "HalunaPerlendorf_Arena": "OBJ_EVENT_GFX_BEAUTY",
}


def split_trial(B, arena, text, torch_ids):
    """the arena's scripts with the whole trial inside -> (arena scripts, site scripts).
    None if the trial has been moved already."""
    A, cfg = arena, site_of(arena)
    S = cfg["name"]
    if f"{A}_EventScript_Totem::" not in text:
        return None
    n, town, king, title, defeated, trainers, captain, _, group, species, level, aura, omen = B.ISLAND_TRIALS[A]
    trial = f"FLAG_HALUNA_TRIAL_{n}"
    bl = blocks(text)
    by = dict(b for b in bl if b[0])
    names = [x[0] for x in _CREW[A]]
    crew = "".join(re.sub(r"^@ ----.*\n", "", t, flags=re.M) for l, t in bl if l and any(
        re.fullmatch(rf"{A}_(EventScript_{w}|Text_{w}(Intro|Defeat|Post))", l) for w in names))
    crew = crew.replace(A + "_", S + "_")
    assert crew.count("trainerbattle_single") == 3, A
    hint = re.search(r'altar!\\p"\n((?:\t\.string .*\n)+)', by[f"{A}_Text_Captain"]).group(1)
    after = "".join(re.findall(r"^\t\.string .*\n", by[f"{A}_Text_CaptainAfter"], re.M))

    gone = re.compile(rf"{A}_((EventScript|Text)_(Captain\w*|Totem\w*|Torch\w*|TrialCleared|LeaderBeaten|LeaderTorches|LeaderWait"
                      rf"|Light(Left|Right))|On(Transition|Load)|MapScripts"
                      rf"|EventScript_({'|'.join(names)})|Text_({'|'.join(names)})(Intro|Defeat|Post))")
    keep = [(l, re.sub(r"^@ ----.*\n", "", t, flags=re.M)) for l, t in bl if l and not gone.fullmatch(l)]
    rest = "".join(t for _, t in keep)
    checks = "".join(f"\tgoto_if_not_defeated {tr}, {A}_EventScript_LeaderWait\n" for tr in trainers)
    assert checks in rest, A
    rest = rest.replace(checks, f"\tgoto_if_unset {trial}, {A}_EventScript_LeaderWait\n", 1)
    assert rest.count(f"{A}_EventScript_LeaderBeaten") == 2, A
    rest = rest.replace(f"{A}_EventScript_LeaderBeaten", f"{A}_EventScript_LeaderDefeated")
    rest = re.sub(r"\n{3,}", "\n\n", rest).strip("\n") + "\n"

    def light(where, pos):
        (lx, ly), (rx, ry) = pos
        out = ""
        for side, x, y in (("Left", lx, ly), ("Right", rx, ry)):
            a, b = torch_ids[where][side]
            out += f"""{A if where == 'arena' else S}_EventScript_Light{side}::
	setmetatile {x}, {y - 1}, {a}, TRUE
	setmetatile {x}, {y}, {b}, TRUE
	return

"""
        return out
    obstacle = B.TRIAL_OBSTACLES[A]
    arena_text = f"""{A}_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, {A}_OnLoad
	.byte 0

{A}_OnLoad:
	call_if_set {trial}, {A}_EventScript_LightLeft
	call_if_set {trial}, {A}_EventScript_LightRight
	end

{light('arena', [(x, y + 1) for x, y in B.island_arenas.TORCHES])}{rest}
@ ---- the island trial itself is at {cfg['en']} ({S}) ----
{A}_EventScript_LeaderWait::
	msgbox {A}_Text_LeaderWait, MSGBOX_NPC
	end

{A}_EventScript_Guide::
	lock
	faceplayer
	goto_if_set {defeated}, {A}_EventScript_GuideAfter
	msgbox {A}_Text_Guide, MSGBOX_DEFAULT
	goto_if_set {trial}, {A}_EventScript_GuideKing
	msgbox {A}_Text_GuideTrial, MSGBOX_DEFAULT
	release
	end

{A}_EventScript_GuideKing::
	msgbox {A}_Text_GuideKing, MSGBOX_DEFAULT
	msgbox {A}_Text_GuideHint, MSGBOX_DEFAULT
	release
	end

{A}_EventScript_GuideAfter::
	msgbox {A}_Text_GuideAfter, MSGBOX_DEFAULT
	release
	end

{A}_EventScript_TorchLeft::
{A}_EventScript_TorchRight::
	lockall
	goto_if_set {trial}, {A}_EventScript_TorchBurning
	msgbox {A}_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

{A}_EventScript_TorchBurning::
	msgbox {A}_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

{A}_Text_LeaderWait:
{lines(f"I'm {king}, the {title}|of {town}.", f"First, pass Captain {captain}'s|ISLAND TRIAL!", f"It is held at the {cfg['en']},|{cfg['where_en']}.")}
{A}_Text_Guide:
{lines(f"Welcome to the arena of|{town}!", f"{obstacle[0]}|{obstacle[1]}")}
{A}_Text_GuideTrial:
{lines(f"But {title} {king}|only battles those who have passed|the ISLAND TRIAL.", f"Captain {captain} is waiting for you at the|{cfg['en']}.", f"You'll find it|{cfg['where_en']}.")}
{A}_Text_GuideKing:
{lines("You passed the trial! I can tell by|the burning torches.", f"{title} {king} battles with|six Pokémon and sees through|every trick!")}
{A}_Text_GuideHint:
{hint}
{A}_Text_GuideAfter:
{after}
{A}_Text_TorchCold:
{lines("A cold tiki torch.", "It lights up by itself when someone|passes the ISLAND TRIAL.")}
{A}_Text_TorchBurning:
{lines(f"The tiki torch burns with the fire of|the {cfg['en']}.")}"""

    # a single boosted stat gets +2 from the 3rd trial on, two stats from the 5th (texts name the stats only)
    single = sum(1 for v in aura if v)
    aura = [v * 2 if (single == 1 and n >= 3) or (single == 2 and n >= 5) else v for v in aura]
    boost = ", ".join(str(v) for v in aura)
    stats = [B.STAT_NAMES[i] for i, v in enumerate(aura) if v]
    aura_txt = stats[0] if len(stats) == 1 else ", ".join(stats[:-1]) + " and " + stats[-1]

    def todo(dest):
        return "".join(f"\tgoto_if_not_defeated {tr}, {S}_EventScript_{dest}\n" for tr in trainers)

    def torch(side, flag):
        return f"""{S}_EventScript_Torch{side}::
	lockall
	goto_if_set {flag}, {S}_EventScript_TorchBurning
	goto_if_set {trial}, {S}_EventScript_TorchBurning
{todo('TorchCold')}	setflag {flag}
	playse SE_M_FLAME_WHEEL
	call {S}_EventScript_Light{side}
	special DrawWholeMapView
	waitse
	msgbox {S}_Text_TorchLit, MSGBOX_DEFAULT
	goto {S}_EventScript_TorchCheck
	end

"""
    (bx, by_) = cfg["back"]
    site_text = f"""{S}_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, {S}_OnTransition
	map_script MAP_SCRIPT_ON_LOAD, {S}_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, {S}_OnWarp
	.byte 0

@ the totem Pokemon hides until both torches burn (again after a lost or interrupted battle)
{S}_OnTransition:
	setflag FLAG_TEMP_13
	end

{S}_OnWarp:
	map_script_2 VAR_TEMP_2, 0, {S}_OnWarpFaceAltar
	.2byte 0

{S}_OnWarpFaceAltar:
	setvar VAR_TEMP_2, 1
	turnobject OBJ_EVENT_ID_PLAYER, DIR_NORTH
	end

{S}_OnLoad:
	call_if_set {trial}, {S}_EventScript_LightLeft
	call_if_set {trial}, {S}_EventScript_LightRight
	call_if_set FLAG_TEMP_11, {S}_EventScript_LightLeft
	call_if_set FLAG_TEMP_12, {S}_EventScript_LightRight
	end

{light('site', TORCHES)}@ ---- the way in (from {cfg['host']}) and out ----
{S}_EventScript_Enter::
	lockall
	playse SE_EXIT
	warp {cfg['map']}, {ARRIVE[0]}, {ARRIVE[1]}
	waitstate
	releaseall
	end

{S}_EventScript_Leave::
	lockall
	playse SE_EXIT
	warp {cfg['host']}, {bx}, {by_}
	waitstate
	releaseall
	end

{S}_EventScript_Sign::
	msgbox {S}_Text_Sign, MSGBOX_SIGN
	end

{S}_EventScript_Pole::
	msgbox {S}_Text_Pole, MSGBOX_SIGN
	end

@ ---- Captain {captain} ----
{S}_EventScript_Captain::
	lock
	faceplayer
	goto_if_set {defeated}, {S}_EventScript_CaptainAfter
	goto_if_set {trial}, {S}_EventScript_CaptainKing
{todo('CaptainStart')}	msgbox {S}_Text_CaptainTorches, MSGBOX_DEFAULT
	release
	end

{S}_EventScript_CaptainStart::
	msgbox {S}_Text_Captain, MSGBOX_DEFAULT
	release
	end

{S}_EventScript_CaptainKing::
	msgbox {S}_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

{S}_EventScript_CaptainAfter::
	msgbox {S}_Text_CaptainAfter, MSGBOX_DEFAULT
	release
	end

@ ---- the tiki torches: both lit -> the totem Pokemon appears on the mosaic ----
{torch('Left', 'FLAG_TEMP_11')}{torch('Right', 'FLAG_TEMP_12')}{S}_EventScript_TorchCheck::
	goto_if_unset FLAG_TEMP_11, {S}_EventScript_TorchDone
	goto_if_unset FLAG_TEMP_12, {S}_EventScript_TorchDone
	msgbox {S}_Text_TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject {totem_local_id(S)}
	playse SE_M_DETECT
	waitse
{S}_EventScript_TorchDone::
	releaseall
	end

{S}_EventScript_TorchBurning::
	msgbox {S}_Text_TorchBurning, MSGBOX_DEFAULT
	releaseall
	end

{S}_EventScript_TorchCold::
	msgbox {S}_Text_TorchCold, MSGBOX_DEFAULT
	releaseall
	end

@ ---- the totem Pokemon ----
{S}_EventScript_Totem::
	lock
	msgbox {S}_Text_TotemAppears, MSGBOX_DEFAULT
	waitse
	playmoncry SPECIES_{species}, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setflag FLAG_HALUNA_TOTEM_BATTLE
	settotemboost B_POSITION_OPPONENT_LEFT, {boost}
	setwildbattle SPECIES_{species}, {level}
	setvar VAR_0x8004, {n}
	special HalunaSetUpTotem
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_HALUNA_TOTEM_BATTLE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, {S}_EventScript_TotemStay
	setflag {trial}
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	msgbox {S}_Text_TrialCleared, MSGBOX_DEFAULT
	msgbox {S}_Text_CaptainKing, MSGBOX_DEFAULT
	release
	end

{S}_EventScript_TotemStay::
	release
	end

@ ---- the three trial trainers ----
{crew.strip(chr(10))}

{S}_Text_Sign:
{lines(cfg['en'] + f"|Trial site of {town}")}
{S}_Text_Pole:
{lines("A huge carved totem pole.", "The islanders have left leis and|shells at its foot.")}
{S}_Text_Captain:
{lines(f"Welcome! I'm Captain {captain}.", f"Here at the {cfg['en']}, the|ISLAND TRIAL of {town} begins!", f"First, defeat my three|{group}.", "Then light both tiki torches on the|plaza. Their fire calls the TOTEM!")}
{S}_Text_CaptainTorches:
{lines(f"You beat all three {group}!", "Now light the two tiki torches.|The TOTEM POKéMON will appear|on the mosaic.", f"Careful: an aura boosts its|{aura_txt}!", "And you can't run away from it!")}
{S}_Text_CaptainKing:
{lines(f"The {cfg['en']}|has accepted you!", f"Now go to the arena of|{town}.", f"{title} {king} is waiting|there for the GRAND TRIAL!")}
{S}_Text_CaptainAfter:
{lines(f"You defeated {king}, too!|The torches will burn for you forever.")}
{S}_Text_TorchCold:
{lines("A cold tiki torch.", "It only burns for someone who has|defeated all three|" + group + ".")}
{S}_Text_TorchLit:
	.string "{{PLAYER}} lit the tiki torch!$"

{S}_Text_TorchBurning:
{lines("The tiki torch burns brightly.")}
{S}_Text_TotemAwakens:
{lines("Both torches are burning…", "Something stirs on the mosaic!")}
{S}_Text_TotemAppears:
{lines(omen, "The TOTEM POKéMON appears!")}
{S}_Text_TrialCleared:
{lines("The TOTEM POKéMON withdraws.", f"You have passed the ISLAND TRIAL|of {town}!")}"""
    return arena_text, site_text


def move_trial(B, arena):
    """splits data/maps/<arena>/scripts.inc once (hand-edited texts are carried over)"""
    src = os.path.join(ROOT, "data", "maps", arena, "scripts.inc")
    cfg = site_of(arena)
    ids = ritual_art.load(cfg["tileset"])[cfg["theme"]]["torch_lit"]
    t = B.island_arenas.torch_metatiles(arena)
    torch_ids = {"arena": {"Left": t["lit_left"], "Right": t["lit_right"]}, "site": {"Left": ids, "Right": ids}}
    res = split_trial(B, arena, open(src, encoding="utf-8").read(), torch_ids)
    if res is None:
        return
    d = os.path.join(ROOT, "data", "maps", cfg["name"])
    os.makedirs(d, exist_ok=True)
    for path, text in ((src, res[0]), (os.path.join(d, "scripts.inc"), res[1])):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print("moved the trial of", arena, "to", cfg["name"])
