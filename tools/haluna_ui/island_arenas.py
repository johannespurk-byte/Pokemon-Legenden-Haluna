#!/usr/bin/env python3
"""
Own layouts and colours for the eight Haluna island trial arenas.

Every arena gets
  - its own secondary tileset data/tilesets/secondary/haluna_arena_<key>/, a copy of the
    Rustboro gym kit (floor, raised blocks, the king's dais, statues) in the island's colours,
  - its own floor plan (LAYOUT_HALUNA_ARENA_<KEY>, 13x20): walls and dais on top, a different
    arrangement of raised blocks in the middle, statues and the door at the bottom,
  - fixed places for the island king / queen, the totem (two steps in front), the three trial
    trainers and the captain at the door (PLANS, used by tools/haluna_map/build_maps.py).

The raised blocks are drawn from a grid of '#' cells with the kit's edge pieces, so a plan is
just text. Blocks must be rectangles that do not touch each other (not even diagonally).

Run from the repository root:  python3 tools/haluna_ui/island_arenas.py
then python3 tools/haluna_map/build_maps.py to put the arenas on the new layouts.
Writes a preview of all eight to docs/haluna_arenen.png.
"""
import colorsys
import json
import os
import re
import shutil
import struct
import sys
from collections import deque

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SEC = os.path.join(ROOT, "data", "tilesets", "secondary")
LAYOUTS = os.path.join(ROOT, "data", "layouts")
SRC_TILESET = "rustboro_gym"
SRC_LAYOUT = "RustboroCity_Gym"      # 11x20, the shell (walls, dais, door) comes from here

W, H = 13, 20
CX = 6                               # dais centre; the door is (CX, H-1) and (CX+1, H-1)
MAZE_TOP = 5                         # rows 5..15 come from the plan

# Rustboro gym metatiles
FLOOR = 0x201
TOP_L, TOP_M, TOP_R, TOP_1 = 0x220, 0x221, 0x222, 0x223          # block surface (left, mid, right, 1 wide)
FRONT_L, FRONT_M, FRONT_R, FRONT_1 = 0x228, 0x229, 0x22A, 0x22B  # bottom row of a block (front face)
EDGE_L, EDGE_M, EDGE_R, EDGE_1 = 0x218, 0x219, 0x21A, 0x21B      # floor with a block's top edge below
SHADE_DOWN_L, SHADE_DOWN = 0x237, 0x203                         # floor under a block
SHADE_RIGHT = 0x216                                             # floor right of a block
STATUE_TOP, STATUE_BOTTOM = 0x21E, 0x226


# ------------------------------------------------------------------ plans ----
# rows 5..15, 13 columns. Places are (x, y); y counts from the top of the whole map.
PLANS = {
    "HalunaPalmenhain_Arena": dict(key="palmenhain", theme="water", plan="""
        .............
        ##..#####..##
        .............
        ..###...###..
        .............
        ##..#####..##
        .............
        ..###...###..
        .............
        .............
        .............""", trainers=[(2, 7), (10, 9), (6, 11)]),
    "HalunaAschental_Arena": dict(key="aschental", theme="ash", plan="""
        .............
        .##..##..##..
        .##..##..##..
        .............
        ...##..##..##
        ...##..##..##
        .............
        .##..##..##..
        .##..##..##..
        .............
        .............""", trainers=[(4, 8), (9, 11), (4, 14)]),
    "HalunaThermalstadt_Arena": dict(key="thermalstadt", theme="lava", plan="""
        .............
        ..#..#.#..#..
        ..#..#.#..#..
        ..#..#.#..#..
        ..#.......#..
        ..#..###..#..
        .....###.....
        .###.....###.
        .............
        .............
        .............""", trainers=[(4, 7), (8, 9), (6, 13)]),
    "HalunaFallhoehe_Arena": dict(key="fallhoehe", theme="sky", plan="""
        .............
        .####...####.
        .####...####.
        .............
        ...#######...
        ...#######...
        .............
        .###.....###.
        .###.....###.
        .............
        .............""", trainers=[(6, 7), (1, 10), (11, 11)]),
    "HalunaLianendorf_Arena": dict(key="lianendorf", theme="jungle", plan="""
        .............
        .#######.###.
        .............
        .###.#######.
        .............
        .#######.###.
        .............
        .###.#######.
        .............
        .............
        .............""", trainers=[(6, 7), (2, 9), (10, 11)]),
    "HalunaDuenenposten_Arena": dict(key="duenenposten", theme="rock", plan="""
        .............
        ..##.....##..
        ..##.....##..
        .............
        .....###.....
        ..#..###..#..
        ..#..###..#..
        .............
        ..##.....##..
        ..##.....##..
        .............""", trainers=[(6, 8), (1, 9), (11, 12)]),
    "HalunaSternhafen_Arena": dict(key="sternhafen", theme="stars", plan="""
        .............
        .##...##...##
        .............
        ...##...##...
        .............
        .##...##...##
        .............
        ..###...###..
        .............
        .............
        .............""", trainers=[(4, 7), (9, 9), (6, 13)]),
    "HalunaPerlendorf_Arena": dict(key="perlendorf", theme="pearl", plan="""
        .............
        .###.###.###.
        .###.###.###.
        .............
        .#.##...##.#.
        .#.##...##.#.
        .............
        .###.###.###.
        .............
        .............
        .............""", trainers=[(4, 8), (6, 10), (8, 13)]),
}
LEADER = (CX, 2)
TOTEM = (CX, 4)
CAPTAIN = (CX - 2, 18)
STATUES = [(2, 17), (W - 3, 17)]

# colour roles of the kit's palette 06 (indices) and 07; every theme sets them
# tops: block surface 9, 10, 11 / accent: wall and floor squares 12..15 / face: block front (pal 07 12..15)
# floor: plain floor 6, 7, 8 (None keeps the grey)
THEMES = {
    "water":  dict(tops=[(196, 160, 96), (226, 196, 132), (244, 228, 170)],
                   accent=[(48, 150, 160), (72, 176, 184), (128, 212, 208), (196, 240, 232)],
                   face=[(40, 104, 168), (64, 136, 192), (96, 168, 216), (150, 206, 236)], floor=None),
    "ash":    dict(tops=[(112, 100, 96), (148, 134, 124), (186, 174, 160)],
                   accent=[(176, 88, 48), (140, 130, 126), (176, 168, 160), (210, 202, 194)],
                   face=[(160, 80, 44), (196, 112, 60), (224, 146, 84), (244, 196, 140)],
                   floor=[(176, 172, 164), (196, 192, 184), (214, 210, 202)]),
    "lava":   dict(tops=[(92, 70, 70), (124, 94, 86), (162, 124, 108)],
                   accent=[(196, 64, 44), (228, 104, 52), (248, 156, 68), (252, 206, 124)],
                   face=[(112, 64, 136), (144, 88, 168), (176, 120, 200), (208, 168, 228)],
                   floor=[(150, 128, 120), (176, 152, 140), (198, 178, 164)]),
    "sky":    dict(tops=[(176, 194, 222), (208, 220, 240), (240, 244, 252)],
                   accent=[(88, 144, 212), (128, 180, 232), (172, 210, 244), (214, 234, 252)],
                   face=[(72, 98, 150), (100, 132, 182), (132, 166, 208), (178, 202, 232)],
                   floor=[(200, 214, 232), (218, 228, 242), (234, 240, 250)]),
    "jungle": dict(tops=[(80, 132, 60), (116, 166, 78), (162, 204, 110)],
                   accent=[(212, 88, 136), (234, 136, 174), (248, 182, 206), (252, 222, 234)],
                   face=[(36, 96, 56), (56, 128, 72), (90, 162, 94), (140, 200, 128)],
                   floor=[(196, 200, 160), (214, 218, 180), (230, 232, 204)]),
    "rock":   dict(tops=[(172, 124, 78), (202, 158, 102), (228, 196, 144)],
                   accent=[(188, 150, 100), (212, 182, 130), (230, 208, 160), (244, 232, 196)],
                   face=[(100, 70, 46), (130, 94, 62), (162, 122, 86), (196, 160, 120)],
                   floor=[(214, 196, 162), (228, 212, 180), (240, 228, 202)]),
    "stars":  dict(tops=[(52, 52, 100), (78, 78, 134), (110, 110, 166)],
                   accent=[(196, 164, 60), (226, 198, 92), (244, 226, 138), (252, 244, 200)],
                   face=[(92, 62, 140), (124, 86, 174), (158, 118, 204), (196, 168, 228)],
                   floor=[(70, 74, 110), (86, 90, 130), (104, 108, 148)]),
    "pearl":  dict(tops=[(172, 156, 198), (202, 190, 222), (232, 224, 244)],
                   accent=[(146, 116, 180), (180, 150, 206), (206, 182, 228), (232, 216, 244)],
                   face=[(70, 54, 102), (94, 74, 130), (122, 98, 158), (158, 134, 190)],
                   floor=[(150, 140, 170), (176, 168, 196), (200, 194, 216)]),
}


# ------------------------------------------------------------- helpers ----
def gba(c):
    return tuple(min(255, (v >> 3) << 3) for v in c)


def read_pal(p):
    lines = open(p).read().split()
    return [tuple(int(v) for v in lines[3 + i * 3:6 + i * 3]) for i in range(16)]


def write_pal(p, cols):
    with open(p, "w", newline="\r\n") as f:      # *.pal is eol=crlf in .gitattributes
        f.write("JASC-PAL\n0100\n16\n" + "".join("%d %d %d\n" % c for c in cols))


def parse_plan(text):
    rows = [r.strip() for r in text.strip().splitlines()]
    assert len(rows) == 11 and all(len(r) == W for r in rows), rows
    return rows


def solid_grid(plan):
    g = [[False] * W for _ in range(H)]
    for j, row in enumerate(plan):
        for x, ch in enumerate(row):
            g[MAZE_TOP + j][x] = ch == "#"
    return g


def check_rectangles(g, P):
    """every '#' group is a rectangle and no two groups touch, not even at a corner"""
    seen = set()
    groups = []
    for y in range(H):
        for x in range(W):
            if g[y][x] and (x, y) not in seen:
                q, cells = [(x, y)], []
                seen.add((x, y))
                while q:
                    cx, cy = q.pop()
                    cells.append((cx, cy))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < W and 0 <= ny < H and g[ny][nx] and (nx, ny) not in seen:
                                seen.add((nx, ny))
                                q.append((nx, ny))
                groups.append(cells)
    for cells in groups:
        xs, ys = [c[0] for c in cells], [c[1] for c in cells]
        if len(cells) != (max(xs) - min(xs) + 1) * (max(ys) - min(ys) + 1):
            raise SystemExit(f"{P}: block at {min(xs)},{min(ys)} is not a separate rectangle")


def autotile(g, x, y):
    s = lambda xx, yy: 0 <= xx < W and 0 <= yy < H and g[yy][xx]  # noqa: E731
    if g[y][x]:
        left, right, below = s(x - 1, y), s(x + 1, y), s(x, y + 1)
        if below:
            return TOP_1 if not left and not right else TOP_L if not left else TOP_R if not right else TOP_M, True
        return FRONT_1 if not left and not right else FRONT_L if not left else FRONT_R if not right else FRONT_M, True
    if s(x, y + 1):
        l, r = s(x - 1, y + 1), s(x + 1, y + 1)
        return EDGE_1 if not l and not r else EDGE_L if not l else EDGE_R if not r else EDGE_M, False
    if s(x, y - 1):
        return SHADE_DOWN if s(x - 1, y - 1) else SHADE_DOWN_L, False
    if s(x - 1, y):
        return SHADE_RIGHT, False
    return FLOOR, False


def src_layout():
    b = open(os.path.join(LAYOUTS, SRC_LAYOUT, "map.bin"), "rb").read()
    sw = 11
    return [[struct.unpack_from("<H", b, (y * sw + x) * 2)[0] for x in range(sw)] for y in range(20)]


def shell_column(x):
    """column of the 11-wide Rustboro gym that our column x copies (rows 0..4)"""
    if x == 0:
        return 0
    if x == W - 1:
        return 10
    if CX - 2 <= x <= CX + 2:
        return 5 + (x - CX)
    if x < CX:
        return 1 if x == 1 else 2
    return 9 if x == W - 2 else 8


def build_layout(P, cfg):
    src = src_layout()
    floor_bits = src[4][1] & 0xF000                 # elevation of the floor
    solid_bits = src[6][3] & 0xFC00                  # elevation and collision of a block
    g = solid_grid(parse_plan(cfg["plan"]))
    check_rectangles(g, P)
    m = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < MAZE_TOP - 1:
                m[y][x] = src[y][shell_column(x)]
            else:
                mt, solid = autotile(g, x, y)
                m[y][x] = mt | (solid_bits if solid else floor_bits)
    # row 4 left edge as in Rustboro (wall shadow), statues, the door mat
    for sx, sy in STATUES:
        m[sy][sx] = STATUE_TOP | solid_bits
        m[sy + 1][sx] = STATUE_BOTTOM | solid_bits
        if sy + 2 < H:
            m[sy + 2][sx] = SHADE_DOWN_L | floor_bits
    m[H - 1][CX] = src[19][5]
    m[H - 1][CX + 1] = src[19][6]
    check_paths(P, m, cfg)
    return m


def check_paths(P, m, cfg):
    """door -> totem and every trainer / the captain reachable, with all people standing"""
    walk = lambda v: not (v & 0x0C00)  # noqa: E731
    people = [LEADER, TOTEM, CAPTAIN] + list(cfg["trainers"])
    for px, py in people:
        if not walk(m[py][px]):
            raise SystemExit(f"{P}: person at {px},{py} stands on a wall")
    blocked = set(people)

    def reach(start):
        seen, q = {start}, deque([start])
        while q:
            x, y = q.popleft()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and walk(m[ny][nx]) and (nx, ny) not in blocked:
                    seen.add((nx, ny))
                    q.append((nx, ny))
        return seen

    r = reach((CX, H - 1))
    for px, py in people:
        if not any((px + dx, py + dy) in r for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            raise SystemExit(f"{P}: nobody can walk up to the person at {px},{py}")


# -------------------------------------------------------------- tileset ----
def build_tileset(cfg):
    src = os.path.join(SEC, SRC_TILESET)
    dst = os.path.join(SEC, "haluna_arena_" + cfg["key"])
    os.makedirs(os.path.join(dst, "palettes"), exist_ok=True)
    for f in ("tiles.png", "metatiles.bin", "metatile_attributes.bin"):
        shutil.copy(os.path.join(src, f), os.path.join(dst, f))
    t = THEMES[cfg["theme"]]
    for i in range(16):
        cols = read_pal(os.path.join(src, "palettes", f"{i:02d}.pal"))
        if i == 6:
            for k, c in zip((9, 10, 11), t["tops"]):
                cols[k] = gba(c)
            for k, c in zip((12, 13, 14, 15), t["accent"]):
                cols[k] = gba(c)
            if t["floor"]:
                for k, c in zip((6, 7, 8), t["floor"]):
                    cols[k] = gba(c)
        if i == 7:
            for k, c in zip((12, 13, 14, 15), t["face"]):
                cols[k] = gba(c)
        write_pal(os.path.join(dst, "palettes", f"{i:02d}.pal"), cols)


def camel(key):
    return "HalunaArena" + key[0].upper() + key[1:]


def register_tileset(cfg):
    """C declarations of the tileset (graphics.h, metatiles.h, headers.h, include/tilesets.h)"""
    c, key = camel(cfg["key"]), cfg["key"]
    d = f"data/tilesets/secondary/haluna_arena_{key}"
    adds = {
        "src/data/tilesets/graphics.h":
            f"\nconst u32 gTilesetTiles_{c}[] = INCGFX_U32(\"{d}/tiles.png\", \".4bpp.fastSmol\");\n\n"
            f"const u16 gTilesetPalettes_{c}[][16] =\n{{\n"
            + "".join(f"    INCGFX_U16(\"{d}/palettes/{i:02d}.pal\", \".gbapal\"),\n" for i in range(16)) + "};\n",
        "src/data/tilesets/metatiles.h":
            f"\nconst u16 gMetatiles_{c}[] = INCBIN_U16(\"{d}/metatiles.bin\");\n"
            f"const u16 gMetatileAttributes_{c}[] = INCBIN_U16(\"{d}/metatile_attributes.bin\");\n",
        "src/data/tilesets/headers.h":
            f"\nconst struct Tileset gTileset_{c} =\n{{\n    .isCompressed = TRUE,\n    .isSecondary = TRUE,\n"
            f"    .tiles = gTilesetTiles_{c},\n    .palettes = gTilesetPalettes_{c},\n"
            f"    .metatiles = gMetatiles_{c},\n    .metatileAttributes = gMetatileAttributes_{c},\n"
            f"    .callback = NULL,\n}};\n",
    }
    for rel, text in adds.items():
        p = os.path.join(ROOT, rel)
        s = open(p, encoding="utf-8").read()
        if f"_{c}[]" not in s and f"gTileset_{c} =" not in s:
            open(p, "w", encoding="utf-8", newline="\n").write(s.rstrip("\n") + "\n" + text)
    p = os.path.join(ROOT, "include", "tilesets.h")
    s = open(p, encoding="utf-8").read()
    line = f"extern const struct Tileset gTileset_{c};\n"
    if line not in s:
        anchor = "extern const struct Tileset gTileset_HalunaCenter;\n"
        assert anchor in s
        s = s.replace(anchor, anchor + line, 1)
        open(p, "w", encoding="utf-8", newline="\n").write(s)


def layout_name(cfg):
    return "HalunaArena" + cfg["key"][0].upper() + cfg["key"][1:]


def layout_id(P):
    return "LAYOUT_HALUNA_ARENA_" + PLANS[P]["key"].upper()


def write_layout(P, cfg, m):
    name = layout_name(cfg)
    d = os.path.join(LAYOUTS, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "map.bin"), "wb") as f:
        f.write(b"".join(struct.pack("<H", v) for row in m for v in row))
    shutil.copy(os.path.join(LAYOUTS, SRC_LAYOUT, "border.bin"), os.path.join(d, "border.bin"))
    p = os.path.join(LAYOUTS, "layouts.json")
    data = json.load(open(p, encoding="utf-8"))
    entry = {"id": layout_id(P), "name": name + "_Layout", "width": W, "height": H,
             "primary_tileset": "gTileset_Building", "secondary_tileset": "gTileset_" + camel(cfg["key"]),
             "border_filepath": f"data/layouts/{name}/border.bin",
             "blockdata_filepath": f"data/layouts/{name}/map.bin", "layout_version": "emerald"}
    ids = [l.get("id") for l in data["layouts"]]
    if layout_id(P) in ids:                       # keep its place: layout ids are saved in save files
        data["layouts"][ids.index(layout_id(P))] = entry
    else:
        data["layouts"].append(entry)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


# --------------------------------------------- used by build_maps.py ----
def apply(P, room, door_fn):
    """put an arena room (from build_maps.interior) on its own layout and places"""
    cfg = PLANS[P]
    room["layout_id"] = layout_id(P)
    dest, warp = room["warps"][0]["dest_map"], room["warps"][0]["dest_warp_id"]
    room["warps"] = [door_fn(CX, H - 1, dest, warp), door_fn(CX + 1, H - 1, dest, warp)]
    trainers = iter(cfg["trainers"])
    for o in room["objects"]:
        s = o["script"]
        if s.endswith("_EventScript_Leader"):
            o["x"], o["y"] = LEADER
        elif s.endswith("_EventScript_Totem"):
            o["x"], o["y"] = TOTEM
        elif s.endswith("_EventScript_Captain"):
            o["x"], o["y"] = CAPTAIN
            o["movement_type"] = "MOVEMENT_TYPE_FACE_DOWN"
        else:
            o["x"], o["y"] = next(trainers)
        o["elevation"] = 3
    return room


# ------------------------------------------------------------- preview ----
def preview(out):
    sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_map"))
    from preview import render
    tiles = []
    for P, cfg in PLANS.items():
        tmp = out + "." + cfg["key"] + ".png"
        render(layout_name(cfg), tmp, 2)
        im = Image.open(tmp).convert("RGB")
        os.remove(tmp)
        # people as markers: king/queen gold, totem red, trainers white, captain blue
        from PIL import ImageDraw
        dr = ImageDraw.Draw(im)
        z = im.width // W
        marks = [(LEADER, (240, 200, 40)), (TOTEM, (220, 50, 50)), (CAPTAIN, (60, 110, 230))]
        marks += [(t, (255, 255, 255)) for t in cfg["trainers"]]
        for (x, y), col in marks:
            dr.ellipse((x * z + z // 4, y * z + z // 4, x * z + 3 * z // 4, y * z + 3 * z // 4),
                       fill=col, outline=(0, 0, 0))
        tiles.append(im)
    gap = 10
    sheet = Image.new("RGB", (4 * tiles[0].width + 5 * gap, 2 * tiles[0].height + 3 * gap), (34, 40, 52))
    for i, im in enumerate(tiles):
        sheet.paste(im, (gap + (i % 4) * (im.width + gap), gap + (i // 4) * (im.height + gap)))
    sheet.save(out)


def main():
    for P, cfg in PLANS.items():
        build_tileset(cfg)
        register_tileset(cfg)
        write_layout(P, cfg, build_layout(P, cfg))
    preview(os.path.join(ROOT, "docs", "haluna_arenen.png"))
    print("island_arenas: 8 arena tilesets and layouts, preview docs/haluna_arenen.png")


if __name__ == "__main__":
    main()
