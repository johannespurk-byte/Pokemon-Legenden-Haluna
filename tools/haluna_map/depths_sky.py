"""
The deep and the sky: dive spots with their seabeds, climbable waterfalls, the Spring Grotto, the Sunken
Temple and the islands in the clouds that only Rayquaza reaches (ISLAND PAD).

A seabed has exactly the size of the map above it: diving and surfacing keep the coordinates.
"""
import os
import sys

import ritual_art
import sky_art
import terrain

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "haluna_story"))
import depths_sky_story as story   # noqa: E402

D = sky_art.ID
OCTAGON = [(1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (0, 2), (1, 2), (2, 2), (3, 2), (1, 3), (2, 3)]

# map -> upper left corners of the 4x4 patches of deep water
DEEP = {
    "MAP_HALUNA_KORALLENRIFF": [(1, 17), (8, 17)],
    "MAP_HALUNA_ROUTE_8": [(4, 4), (28, 19), (51, 12)],
    "MAP_HALUNA_ROUTE_9": [(24, 4), (10, 19), (43, 12)],
    "MAP_HALUNA_ROUTE_12": [(8, 8), (25, 12)],
}
SEABED = {"MAP_HALUNA_KORALLENRIFF": "KORALLENRIFF", "MAP_HALUNA_ROUTE_8": "ROUTE_8", "MAP_HALUNA_ROUTE_9": "ROUTE_9",
          "MAP_HALUNA_ROUTE_12": "ROUTE_12"}
TEMPLE_POOL = (12, 22)


def holes(host):
    return {(x + dx, y + dy) for x, y in DEEP[host] for dx, dy in OCTAGON}


def deep_water(B, c, x, y, elevation=1):
    for dx, dy in OCTAGON:
        mid = dx in (1, 2) and dy in (1, 2)
        c.set(x + dx, y + dy, B.blk(0x14E if mid else 0x14F, 0, elevation))


def surface(B, m):
    """dark, deep water on an existing sea map, connected to its seabed"""
    if m["id"] not in DEEP:
        return m
    c = m["canvas"]
    busy = {(o["x"], o["y"]) for o in m["objects"]}
    for x, y in DEEP[m["id"]]:
        for dx, dy in OCTAGON:
            q = (x + dx, y + dy)
            assert c.g[q[1]][q[0]] == B.WATER and q not in busy, (m["id"], "no open water at", q)
        deep_water(B, c, x, y)
    m["connections"] = list(m.get("connections", [])) + [
        {"map": "MAP_HALUNA_UNTERWASSER_" + SEABED[m["id"]], "offset": 0, "direction": "dive"}]
    return m


# ------------------------------------------------------------------ seabeds ----
def seabed(B, w, h, light, trench, weed):
    """light: cells below the deep water (surface here), trench: dark ground, weed: seaweed (wild Pokemon)"""
    c = B.Canvas(w, h, terrain.rock(0x213))
    floor = {q for q in light | trench if 0 < q[0] < w - 1 and 0 < q[1] < h - 1} | light
    terrain.cliffs(c, {(x, y) for y in range(h) for x in range(w)} - floor,
                   lambda x, y: "hole" if (x, y) in light else "trench")
    for q in floor:
        c.set(*q, B.blk(0x216 if q in light else 0x281 if q in weed else 0x2A9, 0, 3))
    return c, floor


def rects(B, *rs):
    out = set()
    for r in rs:
        out |= B.cells_rect(*r)
    return out


def underwater(B, name, host, w, h, trench, weed, objects=(), warps=(), bg=(), stamp=None):
    light = holes(host)
    c, floor = seabed(B, w, h, light, trench, weed)
    if stamp:
        stamp(c)
    rock = terrain.rock(0x213)
    return dict(
        name="HalunaUnterwasser_" + name, id="MAP_HALUNA_UNTERWASSER_" + SEABED[host],
        mapsec=host.replace("MAP_", "MAPSEC_"), music="MUS_UNDERWATER", map_type="MAP_TYPE_UNDERWATER",
        secondary="gTileset_Underwater", canvas=c, border=[[rock, rock], [rock, rock]],
        weather="WEATHER_UNDERWATER_BUBBLES", objects=list(objects), warps=list(warps), bg=list(bg),
        connections=[{"map": host, "offset": 0, "direction": "emerge"}],
        scripts=f"HalunaUnterwasser_{name}_MapScripts::\n\t.byte 0\n")


def tablet(B, c, x, y, n):
    """a tablet of the tide in the wall north of (x, y + 1)"""
    c.set(x, y, B.blk(0x227, 1, 3))
    return B.sign(x, y, f"HalunaDeep_EventScript_Tablet{n}")


def sea_reef(B):
    trench = rects(B, (1, 13, 4, 7), (8, 11, 4, 8), (1, 8, 12, 5), (10, 3, 14, 6), (20, 8, 4, 10), (23, 10, 8, 5), (27, 3, 4, 8))
    weed = rects(B, (4, 9, 7, 3), (13, 4, 8, 3), (24, 11, 5, 3))
    out = []
    m = underwater(B, "Korallenriff", "MAP_HALUNA_KORALLENRIFF", 34, 22, trench, weed,
                   stamp=lambda c: out.append(tablet(B, c, 28, 3, 1)))
    m["bg"] += out
    return m


def sea_route8(B):
    trench = rects(B, (4, 6, 4, 14), (4, 16, 27, 5), (20, 6, 5, 12), (20, 4, 26, 4), (42, 6, 4, 10), (42, 12, 11, 4),
                   (52, 14, 4, 9), (52, 20, 16, 4), (62, 8, 6, 14))
    weed = rects(B, (8, 17, 11, 3), (21, 9, 3, 6), (26, 5, 14, 2), (54, 21, 10, 2), (63, 12, 4, 7))
    out = []
    m = underwater(B, "Route8", "MAP_HALUNA_ROUTE_8", 72, 28, trench, weed,
                   stamp=lambda c: out.append(tablet(B, c, 64, 8, 2)))
    m["bg"] += out
    return m


def sea_route9(B):
    trench = rects(B, (10, 10, 4, 11), (10, 8, 15, 5), (24, 6, 4, 14), (24, 16, 19, 4), (42, 13, 4, 6), (3, 9, 8, 4),
                   (3, 3, 5, 8), (14, 19, 8, 4), (19, 12, 3, 9))
    weed = rects(B, (12, 9, 10, 3), (27, 17, 12, 2), (4, 6, 3, 5))
    out = []
    m = underwater(B, "Route9", "MAP_HALUNA_ROUTE_9", 48, 26, trench, weed,
                   stamp=lambda c: out.append(tablet(B, c, 5, 3, 3)))
    m["bg"] += out
    return m


def sea_route12(B):
    trench = rects(B, (8, 10, 4, 6), (8, 13, 18, 3), (15, 6, 5, 9), (13, 5, 9, 4))
    weed = rects(B, (12, 13, 11, 2), (14, 9, 1, 1))

    def gate(c):
        for dy in (0, 1):                        # a high wall with the gate of the temple
            for x in range(12, 23):
                c.set(x, 3 + dy, terrain.rock(0x21E if dy == 0 else 0x21B))
        for i in range(3):
            c.set(16 + i, 3, terrain.rock(0x265 + i))
            c.set(16 + i, 4, terrain.rock(0x26D + i) if i != 1 else B.blk(0x26E, 0, 3))
    seal = B.npc("OBJ_EVENT_GFX_TRICK_HOUSE_STATUE", 17, 5, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaDeep_EventScript_Seal",
                 flag="FLAG_TEMP_1A")
    seal["local_id"] = "LOCALID_HALUNA_DEEP_SEAL"
    m = underwater(B, "Route12", "MAP_HALUNA_ROUTE_12", 30, 20, trench, weed, objects=[seal], stamp=gate,
                   warps=[B.door(17, 4, "MAP_HALUNA_UNTERWASSER_TEMPEL")])
    m["scripts"] = ("HalunaUnterwasser_Route12_MapScripts::\n"
                    "\tmap_script MAP_SCRIPT_ON_TRANSITION, HalunaDeep_Gate_OnTransition\n\t.byte 0\n")
    return m


def sea_temple(B):
    """the shaft below the temple's pool"""
    w, h = 28, 30
    x0, y0 = TEMPLE_POOL
    light = {(x0 + dx, y0 + dy) for dx, dy in OCTAGON}
    c, floor = seabed(B, w, h, light, rects(B, (10, 20, 8, 7), (13, 26, 2, 2)), set())
    c.set(13, 27, B.blk(0x224, 0, 3))
    c.set(14, 27, terrain.rock(0x21C))
    for i in range(3):
        c.set(12 + i, 28, terrain.rock(0x22B + i))
    rock = terrain.rock(0x213)
    return dict(
        name="HalunaUnterwasser_Tempel", id="MAP_HALUNA_UNTERWASSER_TEMPEL", mapsec="MAPSEC_HALUNA_ROUTE_12",
        music="MUS_UNDERWATER", map_type="MAP_TYPE_UNDERWATER", secondary="gTileset_Underwater", canvas=c,
        border=[[rock, rock], [rock, rock]], weather="WEATHER_UNDERWATER_BUBBLES", show_name=False,
        objects=[], warps=[B.door(13, 27, "MAP_HALUNA_UNTERWASSER_ROUTE_12")], bg=[],
        connections=[{"map": "MAP_HALUNA_TIEFENTEMPEL", "offset": 0, "direction": "emerge"}],
        scripts="HalunaUnterwasser_Tempel_MapScripts::\n\t.byte 0\n")


# ------------------------------------------------------------------ caves ----
def cave(B, w, h, floor):
    c = B.Canvas(w, h, B.CAVE_FILL)
    B.wall_autotile(c, floor, None, B.CAVE_FILL, "cave")
    for q in floor:
        c.set(*q, B.typ(0x201))
    return c


def cave_falls(B, c, x, y, rows, x0, x1):
    """falls three blocks wide between two levels of a cave; the cliff runs from x0 to x1"""
    for r in range(rows):
        for xx in range(x0, x1 + 1):
            if not x <= xx < x + 3:
                c.set(xx, y + r, terrain.rock(0x219))
        for i in range(3):
            c.set(x + i, y + r, B.blk((0x0BB, 0x0B3, 0x0BC)[i] if r == 0 else 0x0B9, 0, 1))
    for i in range(3):
        c.set(x + i, y + rows, B.blk(0x374 + i, 0, 1))


def cave_water(B, c, floor, lake, fall_x=None, foot_y=None, top_y=None):
    plain = B.blk(0x27B, 0, 1)
    terrain.lake(c, lake, plain)
    for (x, y) in lake:                          # no rim where the falls begin
        if fall_x is not None and y == top_y and fall_x <= x < fall_x + 3:
            c.set(x, y, B.blk((0x190, 0x27B, 0x192)[x - fall_x], 0, 1) if (x - 1, y) not in lake or (x + 1, y) not in lake
                  else plain)
    for (x, y) in floor:
        if (x, y - 1) in lake and (x, y) not in lake:
            c.set(x, y, B.blk(0x357, 0, 3))


def spring_grotto(B):
    W, H = 30, 30
    lower = rects(B, (5, 15, 20, 9), (12, 23, 6, 5))
    upper = rects(B, (4, 4, 22, 8), (11, 2, 8, 3))
    floor = lower | upper
    c = cave(B, W, H, floor)
    low_lake = rects(B, (9, 15, 12, 5))
    top_lake = rects(B, (9, 7, 12, 4), (14, 11, 3, 1))
    cave_water(B, c, floor, low_lake | top_lake)
    cave_falls(B, c, 14, 12, 3, 5, 24)
    for x in range(4, 26):                         # edge of the upper level
        if (x, 11) not in top_lake:
            c.set(x, 11, B.typ(0x201))
    for x in (13, 17):
        c.set(x, 11, terrain.rock(0x209))
    c.set(14, 11, B.blk(0x190, 0, 1))
    c.set(16, 11, B.blk(0x192, 0, 1))
    for i in range(3):                              # below the falls the lower lake starts with the foam
        c.set(14 + i, 15, B.blk(0x374 + i, 0, 1))
    c.stamp(14, 26, B.RUIN_EXIT)
    ids = ritual_art.load("cave")["pearl"]
    stone(B, c, ids, 6, 6)
    suicune = B.npc("OBJ_EVENT_GFX_SPECIES(SUICUNE)", 15, 4, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaDeep_EventScript_Suicune",
                    flag="FLAG_TEMP_1B")
    suicune["local_id"] = "LOCALID_HALUNA_DEEP_SUICUNE"
    hiker = B.npc("OBJ_EVENT_GFX_HIKER", 22, 6, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "HalunaQuellgrotte_EventScript_Hiker")
    fill = B.CAVE_FILL
    return dict(
        name="HalunaQuellgrotte", id="MAP_HALUNA_QUELLGROTTE", mapsec="MAPSEC_HALUNA_FALLHOEHE",
        music="MUS_RG_SEVII_CAVE", map_type="MAP_TYPE_UNDERGROUND", secondary="gTileset_Cave", canvas=c,
        border=[[fill, fill], [fill, fill]], weather="WEATHER_NONE", show_name=False,
        objects=[suicune, hiker], bg=[B.sign(6, 6, "HalunaDeep_EventScript_Spring1")], connections=[],
        warps=[B.door(15, 26, "MAP_HALUNA_FALLHOEHE", 5)],
        scripts="HalunaQuellgrotte_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, HalunaDeep_Grotto_OnTransition\n\t.byte 0\n"
        + story.people_script("HalunaQuellgrotte"))


def stone(B, c, ids, x, y):
    """standing stone, its foot at (x, y)"""
    c.set(x, y - 1, B.blk(ids["stone"][0], 1, 3))
    c.set(x, y, B.blk(ids["stone"][1], 1, 3))


def sunken_temple(B):
    W, H = 28, 30
    floor = rects(B, (8, 19, 12, 9), (12, 13, 4, 7), (3, 3, 22, 11), (2, 15, 7, 6), (19, 15, 7, 6), (4, 13, 2, 3), (22, 13, 2, 3))
    pillars = rects(B, (5, 5, 2, 2), (21, 5, 2, 2), (5, 9, 2, 2), (21, 9, 2, 2))
    floor -= pillars
    c = cave(B, W, H, floor)
    pool = rects(B, (11, 21, 6, 5))
    cave_water(B, c, floor, pool)
    deep_water(B, c, *TEMPLE_POOL)
    ids = ritual_art.load("cave")["pearl"]
    solid, free = (lambda m: B.blk(m, 1, 3)), (lambda m: B.blk(m, 0, 3))
    for y in range(3, 11):                          # the altar with the mosaic
        for x in range(9, 19):
            r = 0 if y == 3 else 2 if y == 10 else 1
            c.set(x, y, free(ids["plaza"][r][0 if x == 9 else 2 if x == 18 else 1]))
    for r in range(3):
        for k in range(3):
            c.set(13 + k - 1, 6 + r, free(ids["mosaic"][r][k]))
    for x in (10, 17):
        for r in (0, 1):
            c.set(x, 4 + r, solid(ids["statue_plaza"][r]))
    for x, y in ((3, 17), (24, 17), (10, 12), (17, 12)):
        stone(B, c, ids, x, y)
    lugia = B.npc("OBJ_EVENT_GFX_SPECIES(LUGIA)", 13, 4, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaDeep_EventScript_Lugia",
                  flag="FLAG_TEMP_1B")
    lugia["local_id"] = "LOCALID_HALUNA_DEEP_LUGIA"
    murena = B.npc("OBJ_EVENT_GFX_SWIMMER_F", 13, 9, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaDeep_EventScript_Murena")
    scholar = B.npc("OBJ_EVENT_GFX_SCIENTIST_1", 8, 12, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "HalunaTiefentempel_EventScript_Scholar")
    fill = B.CAVE_FILL
    return dict(
        name="HalunaTiefentempel", id="MAP_HALUNA_TIEFENTEMPEL", mapsec="MAPSEC_HALUNA_ROUTE_12",
        music="MUS_SEALED_CHAMBER", map_type="MAP_TYPE_UNDERGROUND", secondary="gTileset_Cave", canvas=c,
        border=[[fill, fill], [fill, fill]], weather="WEATHER_NONE", show_name=False,
        objects=[lugia, murena, scholar], warps=[],
        bg=[B.sign(x, y, "HalunaDeep_EventScript_TempleStone") for x, y in ((10, 12), (17, 12))],
        connections=[{"map": "MAP_HALUNA_UNTERWASSER_TEMPEL", "offset": 0, "direction": "dive"}],
        scripts="HalunaTiefentempel_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, HalunaDeep_Temple_OnTransition\n\t.byte 0\n"
        + story.people_script("HalunaTiefentempel"))


# ------------------------------------------------------- waterfalls outdoors ----
def falls(B, c, x0, y0, door=False):
    """10x13 blocks: a spring on a ledge high up, falls and a pool. The river is at x0+3..5."""
    ledge = rects(B, (x0 + 2, y0 + 2, 6, 3))
    rock = rects(B, (x0, y0, 10, 8)) - ledge
    river = rects(B, (x0 + 3, y0 + 2, 3, 3))
    pool = rects(B, (x0 + 2, y0 + 8, 5, 4))
    kind = B.ground_kind(c)

    def ground(x, y):
        if x is None or (x, y) in ledge or y >= y0 + 8:
            return "grass"
        if (x, y) in rock:
            return None
        v = c.g[y][x]
        return "water" if v in (B.WATER, B.SHORE_TOP) else kind(x, y)
    for x, y in ledge | rects(B, (x0 + 1, y0 + 8, 7, 5)):
        c.set(x, y, B.GRASS)
    terrain.cliffs(c, rock, ground)
    for y in range(y0 + 5, y0 + 8):
        for x in range(x0 + 1, x0 + 9):
            c.set(x, y, terrain.rock(0x079))
        for i in range(3):
            c.set(x0 + 3 + i, y, B.blk((0x0BB, 0x0B3, 0x0BC)[i] if y == y0 + 5 else 0x0B9, 0, 1))
    terrain.lake(c, river, B.WATER)
    terrain.lake(c, pool, B.WATER)
    for i in range(3):
        c.set(x0 + 3 + i, y0 + 8, B.WATER)
    if door:
        for r in (0, 1):
            c.set(x0 + 7, y0 + r, B.CAVE_ROCK[3 + r][8])


def grotto_falls(B, c):
    """Mondgrotte: a hidden balcony in the north-east above a small pool"""
    balcony = rects(B, (23, 1, 6, 3))
    pool = rects(B, (23, 7, 3, 3))
    bank = rects(B, (21, 7, 7, 5))
    return balcony | bank | pool, pool | rects(B, (23, 1, 3, 3)), (23, 4)


# ------------------------------------------------------------------ the sky ----
def cloud_canvas(B, w, h, land, bridges_h=(), bridges_v=(), tufts=()):
    c = B.Canvas(w, h, 0)
    for y in range(h):
        for x in range(w):
            k = (x * 7 + y * 13 + x * y) % 29
            c.set(x, y, B.blk(D["sky"] if k > 4 else D[("sky_b", "sky_c", "sky_d", "sky", "sky_b")[k]], 1, 0))
    walk = set()
    for (x, y) in land:
        n, s, w_, e = (q not in land for q in ((x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)))
        k = ("n" if n else "s" if s else "") + ("w" if w_ else "e" if e else "")
        if k:
            c.set(x, y, B.blk(D[k], 1, 0))
            continue
        for name, dx, dy in (("inw", -1, -1), ("ine", 1, -1), ("isw", -1, 1), ("ise", 1, 1)):
            if (x + dx, y + dy) not in land:
                c.set(x, y, B.blk(D[name], 1, 0))
                break
        else:
            c.set(x, y, B.blk(D[("c", "c_b", "c", "c_c")[(x * 3 + y * 5) % 4]], 0, 3))
            walk.add((x, y))
    for (x, y) in land:                             # shade below every island
        if (x, y + 1) not in land and y + 1 < h:
            c.set(x, y + 1, B.blk(D["under_l" if (x - 1, y) not in land else "under_r" if (x + 1, y) not in land else "under"], 1, 0))
    for x0, x1, y in bridges_h:
        for x in range(x0, x1 + 1):
            for i, n in enumerate(("h_top", "h_mid", "h_low")):
                c.set(x, y - 1 + i, B.blk(D[n], 0 if i == 1 else 1, 3))
    for x, y0, y1 in bridges_v:
        for y in range(y0, y1 + 1):
            for i, n in enumerate(("v_left", "v_mid", "v_right")):
                c.set(x - 1 + i, y, B.blk(D[n], 0 if i == 1 else 1, 3))
    for r in tufts:
        for q in B.cells_rect(*r):
            assert q in walk, ("tuft off the cloud", q)
            c.set(*q, B.blk(D["tuft"], 0, 3))
    return c, walk


def decorate(B, c, crystals=(), pillars=(), stars=()):
    for x, y in crystals:
        c.set(x, y, B.blk(D["crystal"], 1, 3))
    for x, y in pillars:
        c.set(x, y - 1, B.blk(D["pillar_top"], 1, 3))
        c.set(x, y, B.blk(D["pillar"], 1, 3))
    for x, y in stars:
        c.set(x, y, B.blk(D["star"], 0, 3))


def cloud_isles(B):
    W, H = 46, 44
    land = rects(B, (16, 33, 14, 9), (18, 32, 10, 11),                 # landing
                 (13, 19, 20, 9), (15, 18, 16, 11),                    # middle island
                 (2, 15, 9, 14), (3, 14, 7, 16),                       # west
                 (36, 13, 9, 14), (37, 12, 7, 16),                     # east
                 (12, 4, 22, 9), (15, 3, 16, 11))                      # upper island
    c, walk = cloud_canvas(B, W, H, land,
                           bridges_h=((10, 13, 23), (32, 36, 21)),
                           bridges_v=((23, 28, 32), (23, 13, 18)),
                           tufts=((17, 20, 5, 6), (26, 20, 5, 3), (4, 17, 4, 5), (38, 18, 4, 6), (15, 6, 5, 4)))
    decorate(B, c, crystals=((20, 34), (26, 34), (15, 26), (31, 25), (4, 26), (8, 16), (42, 14), (38, 25), (14, 10), (31, 6), (22, 5), (24, 5), (23, 4)),
             pillars=((22, 11), (24, 11), (21, 34), (25, 34)), stars=((23, 36), (23, 24), (6, 24), (40, 17)))
    c.set(23, 5, B.blk(D["whirl"], 0, 3))
    c.set(26, 38, B.blk(D["sign"], 1, 3))
    healer = B.npc("OBJ_EVENT_GFX_TEALA", 20, 38, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaSky_EventScript_Healer")
    scholar = B.npc("OBJ_EVENT_GFX_EXPERT_F", 6, 22, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaWolkeninseln_EventScript_Elder")
    aeria = B.npc("OBJ_EVENT_GFX_BEAUTY", 23, 6, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaSky_EventScript_Aeria",
                  flag="FLAG_TEMP_1A")
    aeria["local_id"] = "LOCALID_HALUNA_SKY_AERIA"
    aeria2 = B.npc("OBJ_EVENT_GFX_BEAUTY", 26, 7, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaSky_EventScript_AeriaDaily",
                   flag="FLAG_TEMP_1B")
    aeria2["local_id"] = "LOCALID_HALUNA_SKY_AERIA_2"
    girl = B.npc("OBJ_EVENT_GFX_LITTLE_GIRL", 40, 15, "MOVEMENT_TYPE_LOOK_AROUND", 0, 0, "HalunaWolkeninseln_EventScript_Girl")
    sky = B.blk(D["sky"], 1, 0)
    return dict(
        name="HalunaWolkeninseln", id="MAP_HALUNA_WOLKENINSELN", mapsec="MAPSEC_HALUNA_HIMMELSPFAD",
        music="MUS_HALUNA_ROUTE", map_type="MAP_TYPE_ROUTE", secondary="gTileset_HalunaSky", canvas=c,
        border=[[sky, sky], [sky, sky]], weather="WEATHER_SUNNY", show_name=False,
        objects=[healer, scholar, girl, aeria, aeria2], warps=[B.door(23, 5, "MAP_HALUNA_HIMMELSTHRON")],
        bg=[B.sign(26, 38, "HalunaSky_EventScript_Sign")], connections=[],
        scripts="HalunaWolkeninseln_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, HalunaSky_Isles_OnTransition\n\t.byte 0\n"
        + story.people_script("HalunaWolkeninseln"))


def sky_throne(B):
    W, H = 27, 31
    land = rects(B, (5, 3, 17, 13), (7, 2, 13, 15), (10, 21, 7, 8))
    c, walk = cloud_canvas(B, W, H, land, bridges_v=((13, 16, 21),))
    decorate(B, c, crystals=((7, 5), (19, 5), (7, 12), (19, 12)), pillars=((9, 7), (17, 7), (9, 11), (17, 11)),
             stars=((13, 9), (13, 11), (11, 7), (15, 7)))
    c.set(13, 26, B.blk(D["whirl"], 0, 3))
    hooh = B.npc("OBJ_EVENT_GFX_SPECIES(HO_OH)", 13, 6, "MOVEMENT_TYPE_FACE_DOWN", 0, 0, "HalunaSky_EventScript_HoOh",
                 flag="FLAG_TEMP_1B")
    hooh["local_id"] = "LOCALID_HALUNA_SKY_HOOH"
    sky = B.blk(D["sky"], 1, 0)
    return dict(
        name="HalunaHimmelsthron", id="MAP_HALUNA_HIMMELSTHRON", mapsec="MAPSEC_HALUNA_HIMMELSPFAD",
        music="MUS_SEALED_CHAMBER", map_type="MAP_TYPE_ROUTE", secondary="gTileset_HalunaSky", canvas=c,
        border=[[sky, sky], [sky, sky]], weather="WEATHER_SUNNY", show_name=False,
        objects=[hooh], warps=[B.door(13, 26, "MAP_HALUNA_WOLKENINSELN")], bg=[], connections=[],
        scripts="HalunaHimmelsthron_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, HalunaSky_Throne_OnTransition\n\t.byte 0\n")


NEW = [sea_reef, sea_route8, sea_route9, sea_route12, sea_temple, sunken_temple, spring_grotto, cloud_isles, sky_throne]
