#!/usr/bin/env python3
"""
Own layouts and colours for the eight Haluna island trial arenas.

Every arena gets
  - its own secondary tileset data/tilesets/secondary/haluna_arena_<key>/, a copy of the
    Rustboro gym kit (floor, raised blocks, the king's dais, statues) in the island's colours,
  - its own floor plan (LAYOUT_HALUNA_ARENA_<KEY>, 13x20): walls and dais on top, a different
    arrangement of raised blocks in the middle, statues and the door at the bottom,
  - fixed places for the island king / queen, the totem (two steps in front), the three trial
    trainers and the captain at the door (PLANS, used by tools/haluna_map/build_maps.py),
  - island decoration in palette 10 (DECOR): carved tiki statues instead of the Hoenn statues,
    tiki torches beside the dais, a woven carpet from the door and the arena's motif (shell,
    stones, flame, feather, flower, crystal, star, pearl) inlaid on the top row of the blocks.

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
FLOOR_TILES = (0x20, 0x21, 0x30, 0x31, 0x3A, 0x3B)              # kit tiles of the floor and its shades


# ------------------------------------------------------------ obstacles ----
# Every arena has an obstacle in front of the dais, built from the engine's own floor behaviours:
#   > < ^ v   arrow fields; what they do is the arena's "arrows" mechanic:
#             walk  (water current: pushes the player along, MB_WALK_*)
#             slide (lava chute / vine: fast slide along, MB_SLIDE_*)
#             spin  (wind / psychic whirl: spins on, over plain floor too, until a wall or a
#                    stop field 'o', MB_SPIN_*)
#   i         slippery floor (MB_ICE): slide on in the direction of travel
#   o         stop field for spinning (MB_STOP_SPINNING)
#   n s e w   step / ledge: can only be jumped over to the north / south / east / west (MB_JUMP_*)
# check_paths() plays the floor plan the way the engine moves the player and refuses plans that
# cannot be solved, that let the player get stuck, or whose obstacle can be walked around.
DIRS = {"^": (0, -1), "v": (0, 1), "<": (-1, 0), ">": (1, 0)}
LEDGES = {"n": "^", "s": "v", "e": ">", "w": "<"}
MB_NAME = {"walk": "WALK", "slide": "SLIDE", "spin": "SPIN"}
DIR_WORD = {"^": "NORTH", "v": "SOUTH", "<": "WEST", ">": "EAST"}
SPIN_WORD = {"^": "UP", "v": "DOWN", "<": "LEFT", ">": "RIGHT"}


def behaviours():
    """MB_* name -> number, read from include/constants/metatile_behaviors.h"""
    text = open(os.path.join(ROOT, "include", "constants", "metatile_behaviors.h")).read()
    body = text[text.index("enum {") + 6:text.index("};", text.index("enum {"))]
    ids, i = {}, 0
    for line in body.split("\n"):
        line = line.split("//")[0].strip().rstrip(",")   # comments may name other MB_* too
        if not line:
            continue
        m = re.match(r"(\w+)\s*=\s*(\w+)", line)
        if m:
            i = int(m.group(2), 0)
            line = m.group(1)
        ids[line] = i
        i += 1
    return ids


def field_behaviour(ch, arrows):
    mb = behaviours()
    if ch in DIRS:
        word = SPIN_WORD[ch] if arrows == "spin" else DIR_WORD[ch]
        return mb[f"MB_{MB_NAME[arrows]}_{word}"]
    if ch == "i":
        return mb["MB_ICE"]
    if ch == "o":
        return mb["MB_STOP_SPINNING"]
    return mb[f"MB_JUMP_{DIR_WORD[LEDGES[ch]]}"]


# ------------------------------------------------------------------ plans ----
# rows 5..15, 13 columns. Places are (x, y); y counts from the top of the whole map.
PLANS = {
    # Palmenhain - currents: the wide current pushes the player to the edges, only from there
    # does the way lead up to the queen
    "HalunaPalmenhain_Arena": dict(key="palmenhain", theme="water", arrows="walk",
                                   obstacle="Strömungen", plan="""
        ##..#####..##
        ##..#####..##
        .............
        ..###...###..
        #<<<<<<>>>>>#
        .............
        ####.....####
        .>>>>>.<<<<<.
        ..###...###..
        .............
        .............""", trainers=[(2, 7), (10, 10), (8, 11)]),
    # Aschental - ash ledges: two rows of ledges that can only be jumped down; each has one
    # step that can be jumped up
    "HalunaAschental_Arena": dict(key="aschental", theme="ash", obstacle="Aschestufen", plan="""
        .............
        .##..##..##..
        .##..##..##..
        .............
        ssnssssssssss
        .............
        .............
        ...##..##..##
        ssssssssssnss
        .............
        .............""", trainers=[(4, 8), (9, 11), (4, 14)]),
    # Thermalstadt - lava chutes: up only through the two chutes that carry the player to the
    # middle, down through the chutes at the walls
    "HalunaThermalstadt_Arena": dict(key="thermalstadt", theme="lava", arrows="slide",
                                     obstacle="Lavarutschen", plan="""
        .............
        ..#..#.#..#..
        ..#..#.#..#..
        ..#..#.#..#..
        .............
        .............
        #v#>>>^<<<#v#
        #v#^#####^#v#
        .............
        .............
        .............""", trainers=[(4, 7), (8, 9), (6, 13)]),
    # Fallhoehe - gusts: a wall of clouds, only the gust at the east wall blows the player up;
    # the gusts in the middle blow them back to the west
    "HalunaFallhoehe_Arena": dict(key="fallhoehe", theme="sky", arrows="spin",
                                  obstacle="Windböen", plan="""
        .............
        .####...####.
        .####...####.
        .............
        v###########^
        .....<.......
        o...........<
        .###.^...###.
        .###.....###.
        .............
        .............""", trainers=[(6, 7), (1, 10), (8, 14)]),
    # Lianendorf - vines and roots: a vine pulls the player up through the lowest hedge, a root
    # step leads through the next one; the way back is a vine down and a root ledge
    "HalunaLianendorf_Arena": dict(key="lianendorf", theme="jungle", arrows="slide",
                                   obstacle="Lianen und Wurzelstufen", plan="""
        .#######.###.
        .#######.###.
        .............
        .###.#######.
        .............
        .#######n###.
        .............
        v###^#######s
        v###^#######.
        .............
        .............""", trainers=[(6, 7), (2, 9), (10, 11)]),
    # Duenenposten - scree slope: loose scree, the player slides until a rock stops them; only
    # one gap in the rock wall leads up
    "HalunaDuenenposten_Arena": dict(key="duenenposten", theme="rock", obstacle="Geröllhang", plan="""
        .............
        ..##.....##..
        ..##.....##..
        .............
        ###i#########
        iiiiiiiiiiiii
        iiiiiiii#iiii
        ii#iiiiiiiiii
        iiiiiiiiiiiii
        ...#.........
        .............""", trainers=[(6, 8), (1, 15), (11, 15)]),
    # Sternhafen - psychic whirls: the whirl in the wall throws the player up and then across
    # the hall to the east wall
    "HalunaSternhafen_Arena": dict(key="sternhafen", theme="stars", arrows="spin",
                                   obstacle="Psycho-Wirbel", plan="""
        .##...##...##
        .##...##...##
        .............
        ...##...##...
        .....>......o
        .............
        #####^###v###
        .............
        ..###...###..
        ..###...###..
        .............""", trainers=[(4, 7), (9, 9), (6, 13)]),
    # Perlendorf - mother-of-pearl ice and fairy whirls: slide over the ice to the pearl (stop
    # field) under the whirl that lifts the player through the wall
    "HalunaPerlendorf_Arena": dict(key="perlendorf", theme="pearl", arrows="spin",
                                   obstacle="Perlmutt-Eis und Feenwirbel", plan="""
        .............
        .###.###.###.
        .###.###.###.
        .............
        .#.##...##.#.
        .#.##...##.#.
        .............
        ####^###v####
        iiiioiiiiiiii
        ii#i#iiiiii#i
        iiiiiiiiiiiii""", trainers=[(4, 8), (6, 10), (2, 16)]),
}
LEADER = (CX, 2)
TOTEM = (CX, 4)
CAPTAIN = (CX - 2, 18)
STATUES = [(2, 17), (W - 3, 17)]     # island tiki statues (two metatiles high)
TORCHES = [(1, 2), (W - 2, 2)]       # tiki torches beside the king's dais (two metatiles high)
CARPET = [(CX, y) for y in (16, 17, 18)]   # woven carpet from the door (two columns: CX, CX+1)

# colour roles of the kit's palette 06 (indices) and 07; every theme sets them
# tops: block surface 9, 10, 11 / accent: wall and floor squares 12..15 / face: block front (pal 07 12..15)
# floor: plain floor 6, 7, 8 (None keeps the grey)
# tropical look: warm sand or wood floors, saturated lagoon, coral, palm and sunset colours
THEMES = {
    # Palmenhain: white beach sand, turquoise lagoon pools, deep reef blue
    "water":  dict(tops=[(24, 168, 192), (64, 204, 216), (152, 236, 232)],
                   accent=[(0, 150, 168), (40, 192, 200), (236, 216, 168), (248, 234, 196)],
                   face=[(16, 84, 152), (24, 116, 184), (48, 152, 208), (120, 200, 232)],
                   floor=[(236, 218, 172), (246, 232, 196), (252, 244, 220)]),
    # Aschental: black volcanic beach, warm terracotta and ochre
    "ash":    dict(tops=[(72, 60, 64), (104, 88, 88), (140, 120, 112)],
                   accent=[(200, 96, 48), (232, 140, 64), (176, 150, 128), (206, 182, 156)],
                   face=[(168, 72, 40), (208, 108, 56), (236, 152, 88), (248, 200, 140)],
                   floor=[(184, 156, 132), (204, 178, 152), (222, 200, 176)]),
    # Thermalstadt: sunset over basalt, mango and hibiscus red
    "lava":   dict(tops=[(80, 48, 56), (112, 68, 72), (152, 96, 88)],
                   accent=[(232, 64, 56), (248, 120, 56), (244, 184, 120), (252, 214, 156)],
                   face=[(184, 40, 88), (224, 72, 104), (244, 120, 120), (252, 176, 152)],
                   floor=[(232, 180, 128), (242, 198, 148), (250, 216, 172)]),
    # Fallhoehe: bright tropical sky over white sand, seabird white blocks
    "sky":    dict(tops=[(196, 224, 240), (226, 242, 250), (252, 252, 252)],
                   accent=[(32, 152, 224), (72, 188, 240), (226, 222, 196), (242, 238, 218)],
                   face=[(24, 104, 192), (48, 136, 216), (96, 176, 236), (168, 216, 248)],
                   floor=[(230, 226, 200), (242, 238, 218), (252, 250, 238)]),
    # Lianendorf: lush palm green, bamboo floor, hibiscus pink
    "jungle": dict(tops=[(32, 140, 64), (64, 180, 72), (136, 216, 96)],
                   accent=[(232, 56, 120), (248, 112, 160), (196, 172, 104), (220, 200, 132)],
                   face=[(16, 84, 48), (24, 116, 56), (48, 148, 64), (104, 188, 88)],
                   floor=[(212, 184, 116), (228, 204, 140), (240, 222, 168)]),
    # Duenenposten: golden dunes, terracotta rock, a turquoise oasis accent
    "rock":   dict(tops=[(200, 120, 64), (228, 156, 88), (244, 196, 132)],
                   accent=[(32, 168, 168), (72, 200, 192), (226, 196, 140), (240, 218, 170)],
                   face=[(128, 68, 40), (164, 92, 52), (196, 124, 72), (228, 168, 112)],
                   floor=[(236, 200, 140), (244, 216, 164), (250, 232, 192)]),
    # Sternhafen: tropical night, deep lagoon teal, gold stars, purple blocks
    "stars":  dict(tops=[(40, 40, 104), (64, 56, 144), (96, 84, 184)],
                   accent=[(232, 184, 48), (248, 216, 88), (40, 104, 120), (56, 128, 140)],
                   face=[(104, 40, 136), (140, 64, 168), (176, 96, 200), (212, 152, 228)],
                   floor=[(20, 64, 84), (28, 82, 104), (40, 100, 122)]),
    # Perlendorf: pink shell sand, coral and mother-of-pearl
    "pearl":  dict(tops=[(236, 176, 196), (248, 208, 220), (252, 236, 240)],
                   accent=[(240, 96, 120), (248, 144, 152), (240, 210, 206), (250, 228, 222)],
                   face=[(184, 64, 112), (216, 96, 136), (236, 140, 164), (248, 188, 204)],
                   floor=[(240, 214, 208), (248, 228, 222), (252, 242, 238)]),
}


# island decoration of every theme: the motif inlaid on the blocks (and carried by the tiki statues)
# and its three colours (dark, mid, light); the torches burn in the same colours
DECOR = {
    "water":  ("shell",   [(36, 112, 176), (96, 176, 224), (200, 240, 248)]),
    "ash":    ("stones",  [(70, 62, 60), (126, 114, 108), (190, 180, 170)]),
    "lava":   ("flame",   [(200, 56, 32), (248, 136, 40), (252, 224, 96)]),
    "sky":    ("feather", [(64, 104, 176), (136, 176, 232), (236, 244, 252)]),
    "jungle": ("flower",  [(184, 36, 92), (240, 88, 144), (252, 200, 216)]),
    "rock":   ("crystal", [(112, 60, 150), (176, 112, 214), (232, 208, 248)]),
    "stars":  ("star",    [(200, 140, 24), (248, 208, 64), (252, 248, 200)]),
    "pearl":  ("pearl",   [(150, 120, 170), (226, 214, 236), (252, 252, 252)]),
}

# 8x8 motifs: . transparent, o outline, a/b/c motif dark/mid/light, w white, y gold
MOTIFS = {
    "shell": """
        ...oo...
        ..obco..
        .obcbco.
        obcbcbco
        obcbcbco
        .obbbbo.
        ..oaao..
        ...oo...""",
    "stones": """
        ........
        ...ooo..
        ..obcco.
        .oabbbo.
        oooaaooo
        obcooabo
        oabbbabo
        .oooooo.""",
    "flame": """
        ...o....
        ..obo...
        ..obbo..
        .obcbo..
        .obccbo.
        obcwcbo.
        obccccbo
        .oaaaao.""",
    "feather": """
        .....ooo
        ....obco
        ...obcco
        ..obcco.
        .obcco..
        .obco...
        oaoo....
        oo......""",
    "flower": """
        .oo..oo.
        obboocco
        obbbbcco
        .obyybo.
        .obyybo.
        obbbbbbo
        obbooabo
        .oo..oo.""",
    "crystal": """
        ...oo...
        ..occo..
        .obccbo.
        .obcwbo.
        .obcbbo.
        .oabbao.
        ..oaao..
        ...oo...""",
    "star": """
        ...oo...
        ...obo..
        oooccooo
        obcwccbo
        .obccbo.
        .obbbbo.
        obbooabo
        oo....oo""",
    "pearl": """
        ..oooo..
        .obbbco.
        obbbcwco
        obbbbcco
        oabbbbbo
        oaabbbbo
        .oaaabo.
        ..oooo..""",
}

# palette 10 of every arena tileset (free in the Rustboro kit): decoration colours
ART_PAL = 10
T_, O_, WD, WM, WL, A1, A2, A3, M1, M2, M3, WH, C1, C2, C3, GD = range(16)
MOTIF_KEYS = {".": T_, "o": O_, "a": M1, "b": M2, "c": M3, "w": WH, "y": GD}


def art_palette(theme):
    t = THEMES[theme]
    cols = [(115, 197, 164), (40, 30, 36), (96, 58, 34), (150, 96, 52), (204, 150, 92)]
    cols += t["accent"][:3]
    cols += DECOR[theme][1]
    cols += [(248, 248, 240)]
    cols += t["face"][:3]
    cols += [(240, 196, 64)]
    return [gba(c) for c in cols]


def motif_rows(kind):
    rows = [r.strip() for r in MOTIFS[kind].strip().splitlines()]
    assert len(rows) == 8 and all(len(r) == 8 for r in rows), kind
    return rows


def draw_motif(p, kind, x0, y0):
    for y, row in enumerate(motif_rows(kind)):
        for x, ch in enumerate(row):
            if ch != ".":
                p.set(x0 + x, y0 + y, MOTIF_KEYS.get(ch, O_))


def tiki_statue(kind):
    """16x32: carved wooden tiki on a stone base, headdress in the arena colours, motif on the chest"""
    from island_huts import Pic
    p = Pic(16, 32)
    p.rect(2, 27, 13, 30, C1)                 # base
    p.rect(3, 27, 12, 27, C2)
    p.rect(3, 26, 12, 26, C3)
    p.rect(4, 6, 11, 25, WM)                  # body
    p.rect(4, 6, 5, 25, WD)
    p.rect(10, 6, 11, 25, WL)
    for x in range(1, 15):                     # headdress
        h = 5 - abs(x - 7.5) // 2
        p.rect(x, int(6 - h), x, 6, (A1, A2, A3)[x % 3])
    p.rect(5, 9, 6, 10, WH)                    # eyes
    p.rect(9, 9, 10, 10, WH)
    p.set(6, 10, O_)
    p.set(9, 10, O_)
    p.rect(7, 11, 8, 13, WD)                   # nose
    p.rect(5, 14, 10, 15, O_)                  # mouth
    p.rect(6, 14, 9, 14, WH)
    draw_motif(p, kind, 4, 17)                 # chest
    p.rect(4, 25, 11, 25, WD)
    p.outline(O_)
    return p


def tiki_torch(kind, lit=True):
    """16x32: bamboo torch with a flame in the arena's colours (lit) or cold embers (not lit)"""
    from island_huts import Pic
    p = Pic(16, 32)
    p.rect(6, 12, 9, 30, WM)                  # pole
    p.rect(6, 12, 6, 30, WD)
    p.rect(9, 12, 9, 30, WL)
    for y in (16, 21, 26):
        p.rect(6, y, 9, y, WD)
    p.rect(4, 9, 11, 12, WD)                  # bowl
    p.rect(5, 9, 10, 10, WL)
    p.rect(4, 13, 11, 13, A1)                 # binding in the arena colour
    flame = ["....o...", "...obo..", "..obbo..", ".obcbbo.", ".obccbo.", "obcwcbbo", "obccccbo", "obbbbbbo"]
    if not lit:
        flame = ["........"] * 6 + [".o.oo.o.", "oaoaaoao"]
    for y, row in enumerate(flame):
        for x, ch in enumerate(row):
            if ch != ".":
                p.set(4 + x, 1 + y, MOTIF_KEYS[ch])
    p.rect(5, 31, 10, 31, C1)
    p.outline(O_)
    return p


def carpet():
    """32x16: two-column woven carpet (left, right half) in the arena's block colours"""
    from island_huts import Pic
    p = Pic(32, 16)
    p.rect(1, 0, 30, 15, C2)
    p.rect(1, 0, 2, 15, GD)
    p.rect(29, 0, 30, 15, GD)
    p.rect(0, 0, 0, 15, C1)
    p.rect(31, 0, 31, 15, C1)
    for y in range(16):
        for x in range(4, 28):
            if (x + y) % 8 in (0, 1) or (x - y) % 8 in (0, 1):
                p.set(x, y, C3)
    for y in (3, 11):
        p.rect(4, y, 27, y, C1)
    return p


def block_motif(kind):
    from island_huts import Pic
    p = Pic(16, 16)
    draw_motif(p, kind, 4, 4)
    return p


def rotate(p, ch):
    """a picture drawn pointing east, turned to point in direction ch"""
    from island_huts import Pic
    q = Pic(16, 16)
    for y in range(16):
        for x in range(16):
            sx, sy = {">": (x, y), "<": (15 - x, y), "v": (y, 15 - x), "^": (15 - y, x)}[ch]
            q.px[y][x] = p.px[sy][sx]
    return q


def arrow_field(ch, arrows, theme):
    """16x16 overlay of an arrow field, pointing in direction ch"""
    from island_huts import Pic
    p = Pic(16, 16)
    if arrows == "walk":            # water current: three wave lines and a chevron
        for y0 in (3, 8, 13):
            for x in range(1, 15):
                p.set(x, y0 + (1 if (x // 2) % 2 else 0), A2)
        for i in range(5):
            p.set(9 + i, 3 + i, WH)
            p.set(9 + i, 12 - i, WH)
            p.set(8 + i, 3 + i, A1)
            p.set(8 + i, 12 - i, A1)
    elif arrows == "slide":         # chute: a channel with a double chevron
        p.rect(0, 2, 15, 13, M1)
        p.rect(0, 3, 15, 12, M2)
        for cx in (3, 9):
            for i in range(5):
                p.rect(cx + i, 3 + i, cx + i + 1, 3 + i, M3)
                p.rect(cx + i, 12 - i, cx + i + 1, 12 - i, M3)
        p.rect(0, 2, 15, 2, O_)
        p.rect(0, 13, 15, 13, O_)
    else:                           # spin: round plate with a bold arrow
        for y in range(16):
            for x in range(16):
                d = (x - 7.5) ** 2 + (y - 7.5) ** 2
                if d <= 7.6 ** 2:
                    p.set(x, y, O_ if d > 6.6 ** 2 else (C1 if d > 5.4 ** 2 else C2))
        p.rect(3, 6, 9, 9, WH)
        for i in range(5):
            p.rect(9 + i, 3 + i, 9 + i, 12 - i, WH)
    return rotate(p, ch)


def ice_field(theme):
    """slippery floor: glossy plate with streaks (pearl ice, loose scree...)"""
    from island_huts import Pic
    p = Pic(16, 16)
    p.rect(0, 0, 15, 15, A3)
    for i in range(16):
        if i % 2 == 0:
            p.set(i, 15 - i, WH)
    for x0, y0 in ((2, 9), (8, 3), (10, 11)):
        for i in range(3):
            p.set(x0 + i, y0 - i, WH)
    for x in range(16):
        p.set(x, 15, A2)
    for y in range(16):
        p.set(15, y, A2)
    return p


def stop_field():
    from island_huts import Pic
    p = Pic(16, 16)
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if 4.2 ** 2 <= d <= 6.6 ** 2:
                p.set(x, y, GD)
            elif d < 2.2 ** 2:
                p.set(x, y, GD)
    p.outline(O_)
    return p


def ledge_field(ch):
    """step that can only be jumped over in direction ch: a ridge with a chevron"""
    from island_huts import Pic
    p = Pic(16, 16)
    # drawn for "jump east": a ridge on the right side, sloping to the east
    p.rect(9, 0, 13, 15, WM)
    p.rect(9, 0, 9, 15, WL)
    p.rect(13, 0, 13, 15, WD)
    p.rect(14, 0, 15, 15, O_)
    for i in range(4):
        p.set(3 + i, 4 + i, A1)
        p.set(3 + i, 11 - i, A1)
        p.set(2 + i, 4 + i, A2)
        p.set(2 + i, 11 - i, A2)
    return rotate(p, LEDGES[ch])


def obstacle_pic(ch, arrows, theme):
    if ch in DIRS:
        return arrow_field(ch, arrows, theme)
    if ch == "i":
        return ice_field(theme)
    if ch == "o":
        return stop_field()
    return ledge_field(ch)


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


def build_layout(P, cfg, ids=None):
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
    if ids:
        decorate(m, g, ids, floor_bits, solid_bits, parse_plan(cfg["plan"]))
    check_paths(P, m, cfg)
    return m


def decorate(m, g, ids, floor_bits, solid_bits, plan):
    """tiki statues, torches at the dais, the carpet, the motifs inlaid in the blocks and the
    obstacle fields of the plan"""
    for j, row in enumerate(plan):
        for x, ch in enumerate(row):
            if ("field", ch) in ids:
                m[MAZE_TOP + j][x] = ids[("field", ch)] | (solid_bits if ch in LEDGES else floor_bits)
    for sx, sy in STATUES:
        m[sy][sx] = ids["statue"][0] | solid_bits
        m[sy + 1][sx] = ids["statue"][1] | solid_bits
    for tx, ty in TORCHES:
        top, bottom = ids[("torch", tx, False)]      # cold until the king / queen is beaten
        m[ty][tx] = top | solid_bits
        m[ty + 1][tx] = bottom | solid_bits
    for cx, cy in CARPET:
        for c in (0, 1):
            if m[cy][cx + c] & 0x3FF == FLOOR:
                m[cy][cx + c] = ids["carpet"][c] | floor_bits
    for y in range(MAZE_TOP, H):
        for x in range(W):
            mt = m[y][x] & 0x3FF
            # only the top row of a block, every second cell
            if ("motif", mt) in ids and not g[y - 1][x] and (x + y) % 2 == 0:
                m[y][x] = ids[("motif", mt)] | (m[y][x] & 0xFC00)


class Floor:
    """the arena as the engine moves the player over it (see the obstacle notes at the top)"""

    def __init__(self, m, cfg, fields_solid=False):
        self.arrows = cfg.get("arrows")
        self.field = {}
        for j, row in enumerate(parse_plan(cfg["plan"])):
            for x, ch in enumerate(row):
                if ch not in ".#":
                    self.field[(x, MAZE_TOP + j)] = ch
        self.solid = {(x, y) for y in range(H) for x in range(W) if m[y][x] & 0x0C00}
        self.solid |= {(tx, ty + r) for tx, ty in TORCHES for r in (0, 1)}
        if fields_solid:                       # the plan without its obstacle: is it needed?
            self.solid |= {p for p, ch in self.field.items() if ch != "o"}
            self.field = {}
        self.people = {LEADER, TOTEM, CAPTAIN} | set(cfg["trainers"])
        self.doors = {(CX, H - 1), (CX + 1, H - 1)}

    def blocked(self, p):
        x, y = p
        return not (0 <= x < W and 0 <= y < H) or p in self.solid or p in self.people or p in self.doors

    def ledge(self, p, d):
        return LEDGES.get(self.field.get(p)) == d

    def step(self, p, d):
        """where a press of direction d at p ends (the player is idle at p)"""
        dx, dy = DIRS[d]
        t = (p[0] + dx, p[1] + dy)
        if self.ledge(t, d):
            land = (t[0] + dx, t[1] + dy)
            return p if self.blocked(land) else self.settle(land, d)
        if t in self.doors:
            return "out"
        if self.blocked(t):
            return p
        return self.settle(t, d)

    def settle(self, p, d, spin=None):
        seen = set()
        while True:
            if (p, d, spin) in seen:
                raise ValueError(f"endless forced movement at {p}")
            seen.add((p, d, spin))
            ch = self.field.get(p)
            if ch == "o":
                return p
            if ch in DIRS and self.arrows == "spin":
                spin = ch
            if spin:
                nd = spin
            elif ch in DIRS:
                nd = ch
            elif ch == "i":
                nd = d
            else:
                return p
            dx, dy = DIRS[nd]
            t = (p[0] + dx, p[1] + dy)
            if self.ledge(t, nd):
                if spin:
                    raise ValueError(f"spinning into a ledge at {t}")
                land = (t[0] + dx, t[1] + dy)
                if self.blocked(land):
                    return p
                p, d = land, nd
                continue
            if self.blocked(t):
                return p
            p, d = t, nd

    def graph(self, starts):
        edges, todo = {}, deque(starts)
        while todo:
            p = todo.popleft()
            if p in edges:
                continue
            edges[p] = set()
            for d in DIRS:
                q = self.step(p, d)
                if q not in ("out", p):
                    edges[p].add(q)
                    todo.append(q)
        return edges


def check_paths(P, m, cfg):
    """plays the arena like the engine: every person can be talked to, the player can never get
    stuck (the door is always reachable again) and the obstacle cannot be walked around"""
    fl = Floor(m, cfg)
    for p in fl.people:
        if p in fl.solid or p in fl.field:
            raise SystemExit(f"{P}: person at {p} stands on a wall or an obstacle field")
    start = (CX, H - 2)
    try:
        edges = fl.graph([start])
    except ValueError as e:
        raise SystemExit(f"{P}: {e}")
    near = lambda q: [(q[0] + dx, q[1] + dy) for dx, dy in DIRS.values()]  # noqa: E731
    talk = list(fl.people) + [(tx, ty + 1) for tx, ty in TORCHES]
    for q in talk:
        if not any(n in edges for n in near(q)):
            raise SystemExit(f"{P}: nobody can walk up to {q}\n" + show(fl, edges))
    back = {start}
    changed = True
    while changed:                                   # positions from which the door is reachable
        changed = False
        for p, out in edges.items():
            if p not in back and out & back:
                back.add(p)
                changed = True
    stuck = set(edges) - back
    if stuck:
        raise SystemExit(f"{P}: the player gets stuck at {sorted(stuck)}\n" + show(fl, edges))
    if fl.field:
        plain = Floor(m, cfg, fields_solid=True).graph([start])
        if any(n in plain for n in near(LEADER) + near(TOTEM)):
            raise SystemExit(f"{P}: the obstacle can be walked around\n" + show(fl, plain))


def show(fl, reach):
    def cell(x, y):
        if (x, y) in fl.people:
            return "P"
        if (x, y) in fl.field:
            return fl.field[(x, y)]
        if (x, y) in fl.solid:
            return "#"
        return "+" if (x, y) in reach else "."
    return "\n".join("".join(cell(x, y) for x in range(W)) for y in range(H))


# -------------------------------------------------------------- tileset ----
def build_tileset(cfg):
    """the recoloured Rustboro kit plus the island decoration (palette 10); returns the new metatiles"""
    sys.path.insert(0, os.path.dirname(__file__))
    from island_interiors import Tileset
    from island_huts import tile_of
    src = os.path.join(SEC, SRC_TILESET)
    dst = os.path.join(SEC, "haluna_arena_" + cfg["key"])
    ts = Tileset(SRC_TILESET, "haluna_arena_" + cfg["key"])
    ts.reserve(range(512, 512 + len(ts.metas)))
    kind = DECOR[cfg["theme"]][0]

    def meta(pic, mx, my, bottom, layer, behaviour=0):
        top = [ts.tile(tile_of(pic, mx * 2 + dx, my * 2 + dy)) for dy in (0, 1) for dx in (0, 1)]
        ts.metas.append(list(bottom) + top)
        ts.attrs.append(behaviour | (layer << 12))
        return 512 + len(ts.metas) - 1

    def base(mt):
        return ts.metas[(mt & 0x3FF) - 512][:4]

    ids = {}
    statue = tiki_statue(kind)
    ids["statue"] = [meta(statue, 0, r, base(FLOOR), 0) for r in (0, 1)]
    shell = src_layout()
    for lit in (False, True):
        torch = tiki_torch(kind, lit)
        for tx, ty in TORCHES:
            ids[("torch", tx, lit)] = [meta(torch, 0, r, base(shell[ty + r][shell_column(tx)]), 0) for r in (0, 1)]
    for ch in sorted(set("".join(parse_plan(cfg["plan"]))) - set(".#")):
        pic = obstacle_pic(ch, cfg.get("arrows"), cfg["theme"])
        ids[("field", ch)] = meta(pic, 0, 0, base(FLOOR), 1, field_behaviour(ch, cfg.get("arrows")))
    rug = carpet()
    ids["carpet"] = [meta(rug, c, 0, base(FLOOR), 1) for c in (0, 1)]
    inlay = block_motif(kind)
    for mt in (TOP_L, TOP_M, TOP_R, TOP_1):
        # the block's surface (its top layer) moves to the bottom layer, the motif goes on top
        surface = ts.metas[mt - 512][4:]
        ids[("motif", mt)] = meta(inlay, 0, 0, surface, 0, ts.attrs[mt - 512] & 0xFF)
    # the floor's grout lines used the block-top colours (10, 9) and white (4): give them the free
    # palette-6 slots 3 and 5, coloured as soft shades of the floor (see GROUT below)
    px = ts.im.load()
    for t in FLOOR_TILES:
        for y in range(8):
            for x in range(8):
                p = ((t % 16) * 8 + x, (t // 16) * 8 + y)
                px[p] = {10: 3, 9: 3, 4: 5}.get(px[p], px[p])   # 9: grout of the shaded floor
    ts.save({ART_PAL: art_palette(cfg["theme"])})
    t = THEMES[cfg["theme"]]
    for i in range(16):
        if i == ART_PAL:
            continue
        cols = read_pal(os.path.join(src, "palettes", f"{i:02d}.pal"))
        if i == 6:
            for k, c in zip((9, 10, 11), t["tops"]):
                cols[k] = gba(c)
            for k, c in zip((12, 13, 14, 15), t["accent"]):
                cols[k] = gba(c)
            if t["floor"]:
                for k, c in zip((6, 7, 8), t["floor"]):
                    cols[k] = gba(c)
                f0, f2 = t["floor"][0], t["floor"][2]
                cols[3] = gba(tuple(int(v * 0.86) for v in f0))              # grout, dark
                cols[5] = gba(tuple(min(255, int(v + (255 - v) * 0.5)) for v in f2))  # grout, light
        if i == 7:
            for k, c in zip((12, 13, 14, 15), t["face"]):
                cols[k] = gba(c)
        write_pal(os.path.join(dst, "palettes", f"{i:02d}.pal"), cols)
    # the torch metatiles for the arena scripts (build_maps.py lights them with setmetatile)
    torches = {("lit" if lit else "cold") + ("_left" if tx < CX else "_right"): ids[("torch", tx, lit)]
               for tx, _ in TORCHES for lit in (False, True)}
    with open(os.path.join(dst, "torches.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(torches, f, indent=1)
        f.write("\n")
    return ids


def torch_metatiles(P):
    """{'cold_left': [top, bottom], 'lit_left': ..., ...} of an arena (written by build_tileset)"""
    p = os.path.join(SEC, "haluna_arena_" + PLANS[P]["key"], "torches.json")
    return json.load(open(p, encoding="utf-8"))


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
    # the tiki torches at the dais (lower half) light up with A once the king / queen is beaten
    room["bg"] = [b for b in room.get("bg", []) if "_EventScript_Torch" not in b.get("script", "")]
    for (tx, ty), side in zip(TORCHES, ("Left", "Right")):
        room["bg"].append({"type": "sign", "x": tx, "y": ty + 1, "elevation": 0,
                           "player_facing_dir": "BG_EVENT_PLAYER_FACING_NORTH",
                           "script": f"{P}_EventScript_Torch{side}"})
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
        ids = build_tileset(cfg)
        register_tileset(cfg)
        write_layout(P, cfg, build_layout(P, cfg, ids))
    preview(os.path.join(ROOT, "docs", "haluna_arenen.png"))
    print("island_arenas: 8 arena tilesets and layouts, preview docs/haluna_arenen.png")


if __name__ == "__main__":
    main()
