#!/usr/bin/env python3
"""
The 24 trainers of the island trials: every arena dresses its trainers in its own colours.

Each trainer keeps the pose of the class and gets the arena colours, the arena motif (shell, stone,
flame, feather, hibiscus, crystal, star, pearl), a flower lei in those colours and a matching overworld
sheet. The other trainers of the same class elsewhere in Haluna are not changed.

  pictures  graphics/trainers/front_pics/gym_<name>.png     TRAINER_PIC_GYM_<NAME>
  sheets    graphics/object_events/pics/people/gym_crew/    OBJ_EVENT_GFX_GYM_<NAME>
  palettes  one per arena                                   OBJ_EVENT_PAL_TAG_HALUNA_GYM_<n>

The script also writes the C tables and the arena maps; running it again changes nothing.
Run from the repository root:  python3 tools/haluna_characters/gym_crew.py
"""
import os
import re

from PIL import Image

from royals import PEOPLE, ROOT, TAN, Pic, VIEWS, rgba
from trainer_colors import LEIS, ORIG

FRONT = os.path.join(ROOT, "graphics", "trainers", "front_pics")
OW_ORIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "original_people")

# ramps (light, mid, dark): P main colour, S second colour, H hair
ARENAS = [
    ("Palmenhain", ((120, 228, 228), (44, 172, 196), (22, 92, 134)), ((255, 180, 150), (240, 112, 98), (164, 56, 66)),
     ((150, 96, 64), (104, 62, 46), (58, 36, 36)), ".www. wSwSw wSwSw .wSw. ..w..", "wSw SwS .w."),
    ("Aschental", ((236, 156, 102), (194, 98, 62), (112, 50, 44)), ((190, 180, 182), (126, 114, 124), (66, 56, 68)),
     ((104, 84, 82), (70, 54, 58), (38, 30, 36)), ".www. wSSsw SSsss Sssds .ddd.", "wS. Sss .s."),
    ("Thermalstadt", ((255, 182, 84), (236, 104, 44), (154, 44, 36)), ((255, 232, 124), (242, 184, 62), (170, 104, 40)),
     ((146, 74, 52), (104, 48, 42), (58, 30, 34)), "..S.. .SSs. SSwSs SwwwS .SwS.", ".S. SwS .S."),
    ("Fallhoehe", ((180, 226, 252), (98, 170, 232), (44, 92, 160)), ((255, 242, 186), (236, 196, 96), (166, 116, 54)),
     ((170, 138, 112), (122, 92, 78), (70, 50, 50)), "...ww ..wSw .wSw. wSw.. s....", ".ww wS. s.."),
    ("Lianendorf", ((184, 230, 116), (90, 172, 82), (36, 98, 58)), ((255, 182, 210), (240, 106, 158), (158, 48, 100)),
     ((156, 98, 60), (108, 64, 46), (62, 38, 36)), ".S.S. SSsSS .sws. SSsSS .S.S.", "S.S .w. S.S"),
    ("Duenenposten", ((252, 218, 142), (220, 166, 84), (140, 90, 50)), ((146, 226, 210), (62, 168, 162), (28, 92, 102)),
     ((122, 88, 66), (82, 56, 48), (46, 32, 34)), "..w.. .wSs. wSSsd .Ssd. ..d..", ".w. wSs .d."),
    ("Sternhafen", ((190, 164, 250), (122, 92, 208), (62, 44, 124)), ((255, 238, 144), (242, 198, 74), (168, 112, 44)),
     ((92, 92, 168), (56, 54, 122), (28, 26, 72)), "..S.. .SSS. SSwSS .SsS. .s.s.", ".S. SwS .S."),
    ("Perlendorf", ((255, 208, 228), (244, 150, 190), (172, 80, 130)), ((244, 238, 254), (200, 188, 230), (126, 108, 164)),
     ((214, 150, 176), (160, 100, 136), (92, 54, 84)), ".sss. sSwws sSSws sSSSs .sss.", "sSs SwS sSs"),
]

# class -> colour number -> ramp and shade (0 light, 1 mid, 2 dark), motif places

CLASSES = {
    "sailor": ("P:B6-7 S:CD", [(33, 2)]),
    "tuber_f": ("P:ACD S:BB H:567", [(31, 40)]),
    "fisherman": ("P:CDA S:78", [(47, 12)]),
    "hiker": ("P:56 S:78B", [(33, 30)]),
    "picnicker": ("P:568 H:AB9 S:CD", [(29, 12)]),
    "camper": ("P:568 H:AB9 S:CD", [(30, 20)]),
    "kindler": ("P:9AB S:678", [(29, 7), (30, 42)]),
    "beauty": ("P:59A S:BCD H:678", [(33, 4)]),
    "bird_keeper": ("P:CDA H:678", [(36, 30)]),
    "parasol_lady": ("P:A89 S:CD H:567", [(19, 10), (24, 25), (34, 34)]),
    "bug_maniac": ("P:C56 S:89B", [(37, 25)]),
    "aroma_lady": ("S:568 P:CD", [(32, 41), (29, 7)]),
    "pokemon_ranger_m": ("P:BCD H:678", [(30, 9)]),
    "ruin_maniac": ("P:678 S:4B", [(35, 41)]),
    "psychic_m": ("P:568 H:9AB S:C7", [(36, 35)]),
    "psychic_f": ("P:568 H:9AB S:C7", [(30, 37)]),
    "hex_maniac": ("P:568 H:BDC", [(32, 8)]),
    "lass": ("H:568 P:CD S:AB", [(37, 28), (40, 10)]),
}

# name, trainer, arena, class, overworld template, families of head and body (colours 5-7, 8-A, B-D)
CREW = [
    ("Jannik", "JOSH", 0, "sailor", "sailor", "SPH", "SPH"), ("Lotta", "TOMMY", 0, "tuber_f", "tuber_f", "PSH", "PSH"),
    ("Bernd", "MARC", 0, "fisherman", "fisherman", "SPH", "SPH"),
    ("Hugo", "TAKAO", 1, "hiker", "hiker", "SPH", "SPH"), ("Ella", "JOCELYN", 1, "picnicker", "picnicker", "SPH", "SPH"),
    ("Tim", "LAURA", 1, "camper", "camper", "SPH", "SPH"),
    ("Finn", "COLE", 2, "kindler", "man_3", "HPH", "SPH"), ("Lena", "GERALD", 2, "beauty", "beauty", "SHP", "PHS"),
    ("Karl", "AXLE", 2, "hiker", "hiker", "SPH", "SPH"),
    ("Paul", "JARED", 3, "bird_keeper", "man_5", "HPH", "SHP"), ("Tobi", "FLINT", 3, "camper", "camper", "SPH", "SPH"),
    ("Mira", "ASHLEY", 3, "parasol_lady", "woman_5", "SPH", "SPH"),
    ("Jonas", "SHAWN", 4, "bug_maniac", "maniac", "PSH", "PSP"), ("Rosa", "VIVIAN", 4, "aroma_lady", "woman_2", "SPH", "SPH"),
    ("Lukas", "BEN", 4, "pokemon_ranger_m", "youngster", "SPH", "SPH"),
    ("Oda", "RANDALL", 5, "hiker", "hiker", "SPH", "SPH"), ("Greta", "MARY", 5, "picnicker", "picnicker", "SPH", "SPH"),
    ("Emil", "PARKER", 5, "ruin_maniac", "hiker", "PSH", "SPH"),
    ("Viktor", "PRESTON", 6, "psychic_m", "psychic_m", "PHS", "PSP"), ("Luna", "MAURA", 6, "psychic_f", "woman_5", "SPH", "SPH"),
    ("Iris", "SAMANTHA", 6, "hex_maniac", "hex_maniac", "PSH", "SPH"),
    ("Amelie", "ANDREA", 7, "beauty", "beauty", "SHP", "PHS"), ("Bella", "CRISSY", 7, "lass", "lass", "HPH", "PSH"),
    ("Clara", "BRIANNA", 7, "parasol_lady", "woman_5", "SPH", "SPH"),
]
BASE = {"P": 5, "S": 8, "H": 11}


class Crew(Pic):
    def __init__(self, path, pad=False):
        src = Image.open(path)
        self.w, self.h = src.width, 32 if pad else src.height
        self.im = Image.new("P", (self.w, self.h), 0)
        self.px = self.im.load()
        sp = src.load()
        for y in range(src.height):
            for x in range(src.width):
                self.px[x, y + self.h - src.height] = sp[x, y]
        self.pal = (src.getpalette() + [0] * 48)[:48]


def front(entry):
    name, _, arena, cls = entry[:4]
    p = Crew(os.path.join(ORIG, cls + ".png"))
    _, main, second, hair, motif, _ = ARENAS[arena]
    ramps = {"P": main, "S": second, "H": hair}
    spec, places = CLASSES[cls]
    num = {}
    for part in spec.split():
        r, idx = part.split(":")
        idx = idx.replace("-", "")
        for k, c in enumerate(idx):
            p.colours({int(c, 16): ramps[r][k]})
            num[r, k] = int(c, 16)
    p.colours(TAN)
    if cls == "fisherman":
        p.colours({4: (70, 46, 50)})
    if cls.startswith("pokemon_ranger"):                         # the open mouth shares the jacket's red
        for x, y in [(x, y) for x in range(29, 37) for y in (range(19, 23) if cls.endswith("_m") else range(15, 19))]:
            if p.px[x, y] in (11, 12, 13):
                p.px[x, y] = 4
    cols = [tuple(p.pal[3 * i:3 * i + 3]) for i in range(16)]

    def near(c):
        return min(range(1, 16), key=lambda i: sum((a - b) ** 2 for a, b in zip(cols[i], c)))
    ink = {"w": near((255, 255, 255)), "S": near(second[0]), "s": near(second[1]), "d": near(second[2])}
    if not any(k[0] == "S" for k in num):                        # no second colour in this picture: take a free one
        used = {p.px[x, y] for x in range(64) for y in range(64)}
        free = [i for i in range(1, 16) if i not in used]
        for key, c in zip("Ss", second):
            if free:
                ink[key] = free.pop()
                p.colours({ink[key]: c})
                cols[ink[key]] = c
        ink["d"] = near(second[2])
    for x0, x1, y0 in LEIS.get(cls, []):                         # lei: blossoms in the arena colour
        mid, half = (x0 + x1) / 2, max(1, (x1 - x0) / 2)
        for x in range(x0, x1 + 1):
            for t in (0, 1):
                y = y0 + round(3 * (1 - ((x - mid) / half) ** 2)) + t
                if p.px[x, y]:
                    p.px[x, y] = ink["w"] if (x // 2) % 2 else ink["S"]
    for x, y in places:
        rows = motif.split()
        for j, row in enumerate(rows):                           # dark rim first, so it reads on light cloth
            for i, c in enumerate(row):
                if c != ".":
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        if p.px[x + i + dx, y + j + dy]:
                            p.px[x + i + dx, y + j + dy] = near(main[2])
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c != ".":
                    p.px[x + i, y + j] = ink[c]
    return p.done()


def sheet(entry):
    name, _, arena, cls, base, head, body = entry
    src = os.path.join(OW_ORIG, base + ".png")
    if not os.path.exists(src):
        src = os.path.join(PEOPLE, base + ".png")
    p = Crew(src, pad=True)
    _, main, second, hair, _, small = ARENAS[arena]
    table = lambda fam: {5 + 3 * k + s: BASE[f] + s for k, f in enumerate(fam) for s in range(3)}
    n = p.w // 16
    for f in range(n):
        w = int(f > 2)
        p.remap((16 * f, 0, 16 * f + 16, 22 + w), table(head))
        p.remap((16 * f, 22 + w, 16 * f + 16, 32), table(body))

    def put(view, x, y, text):
        for f in range(n):
            if VIEWS[f] in view:
                for j, row in enumerate(text.split()):
                    for i, c in enumerate(row):
                        if c != "." and 0 <= x + i < 16:
                            p.px[f * 16 + x + i, y + j + (f > 2)] = \
                                {"w": 14, "S": 8, "s": 9, "d": 10}.get(c) or int(c, 16)
    if cls == "hex_maniac":                                      # pointed hat
        put("du", 1, 5, ".......77..... ......7567.... .....7566...... ....756667.... ....755667.... ...75566667... "
                        "...88888888... .755666666667. 75666666666667 .777777777777.")
        put("l", 1, 5, "........77.... ......7567.... .....7567..... ....756667.... ....755667.... ...75566667... "
                       "...88888888... .755666666667. 75666666666667 .777777777777.")
    elif cls == "parasol_lady":
        put("dul", 1, 4, "......77...... ...77556677... ..7588556886.. .755885566887. 75558855668867 75588555666887 "
                         "77.77.77.77.77")
        put("d", 13, 11, "4 4 4 4 4 4 4 4 4 4 4 4 4")
        put("u", 2, 11, "4 4 4 4 4 4 4 4 4 4 4 4 4")
    if cls == "tuber_f":
        put("d", 9, 16, small)
    elif cls not in ("parasol_lady",):
        y = {"sailor": 11, "hiker": 12, "fisherman": 12, "hex_maniac": 8}.get(cls, 12)
        put("d", 7 if cls in ("camper", "picnicker", "pokemon_ranger_m", "fisherman", "hiker", "sailor", "ruin_maniac",
                              "hex_maniac") else 10, y, small)
        if cls not in ("hex_maniac",):
            put("l", 8, y, small)
    if cls != "tuber_f":                                         # lei
        put("d", 4, 22, "8......8 .E8EE8E.")
        put("l", 5, 22, "8E8")
    c = dict(OW_SKIN)
    for k, r in (("P", main), ("S", second), ("H", hair)):
        c.update({BASE[k] + s: r[s] for s in range(3)})
    p.colours(c).colours({0: (115, 197, 164), 14: (255, 255, 255), 15: (16, 12, 24)})
    return p.done()


OW_SKIN = {1: (255, 218, 178), 2: (240, 186, 140), 3: (206, 142, 104), 4: (116, 68, 56)}


# ---------------------------------------------------------------- tables of the game
def insert(path, marker, line, before=True, last=False):
    p = os.path.join(ROOT, path)
    with open(p, encoding="utf-8", newline="") as f:
        text = f.read()
    if line.strip() in text:
        return
    at = text.rindex(marker) if last else text.index(marker)
    if not before:
        at += len(marker)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text[:at] + line + text[at:])


def hook_tables():
    ow = "src/data/object_events/"
    names = [c[0] for c in CREW]
    insert("include/constants/event_objects.h", "    NUM_OBJ_EVENT_GFX,",
           "".join(f"    OBJ_EVENT_GFX_GYM_{n.upper()},\n" for n in names))
    insert("include/constants/event_objects.h", "#define OBJ_EVENT_PAL_TAG_HALUNA_YOUTH_A",
           "".join("%-50s0x%04X\n" % (f"#define OBJ_EVENT_PAL_TAG_HALUNA_GYM_{i + 1}", 0x11C0 + i) for i in range(8)))
    first = [next(c[0] for c in CREW if c[2] == i) for i in range(8)]
    insert("src/event_object_movement.c", "    {gObjectEventPal_HalunaVendor,",
           "".join(f"    {{gObjectEventPal_HalunaGym{i + 1}, OBJ_EVENT_PAL_TAG_HALUNA_GYM_{i + 1}}},\n" for i in range(8)))
    d = "graphics/object_events/pics/people/gym_crew/"
    insert(ow + "object_event_graphics.h", "const u32 gObjectEventPic_HalunaVendor[]",
           "".join(f"const u32 gObjectEventPic_Gym{n}[] = INCGFX_U32(\"{d}{n.lower()}.png\", \".4bpp\", "
                   f"\"-mwidth 2 -mheight 4\");\n" for n in names)
           + "".join(f"const u16 gObjectEventPal_HalunaGym{i + 1}[] = INCGFX_U16(\"{d}{n.lower()}.png\", \".gbapal\");\n"
                     for i, n in enumerate(first)))
    insert(ow + "object_event_pic_tables.h", "static const struct SpriteFrameImage sPicTable_HalunaVendor[]",
           "".join(f"static const struct SpriteFrameImage sPicTable_Gym{n}[] = {{\n"
                   f"    overworld_ascending_frames(gObjectEventPic_Gym{n}, 2, 4),\n}};\n\n" for n in names))
    insert(ow + "object_event_graphics_info_pointers.h",
           "extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_HalunaVendor;",
           "".join(f"extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_Gym{n};\n" for n in names))
    insert(ow + "object_event_graphics_info_pointers.h", "    [OBJ_EVENT_GFX_HALUNA_VENDOR]",
           "".join(f"    [OBJ_EVENT_GFX_GYM_{n.upper()}] = &gObjectEventGraphicsInfo_Gym{n},\n" for n in names))
    info = ("const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_Gym%s = {\n    .tileTag = TAG_NONE,\n"
            "    .paletteTag = OBJ_EVENT_PAL_TAG_HALUNA_GYM_%d,\n    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_NONE,\n"
            "    .size = 256,\n    .width = 16,\n    .height = 32,\n    .paletteSlot = PALSLOT_NPC_2,\n"
            "    .shadowSize = SHADOW_SIZE_M,\n    .inanimate = FALSE,\n    .compressed = FALSE,\n"
            "    .tracks = TRACKS_FOOT,\n    .oam = &gObjectEventBaseOam_16x32,\n"
            "    .subspriteTables = sOamTables_16x32,\n    .anims = sAnimTable_Standard,\n"
            "    .images = sPicTable_Gym%s,\n};\n\n")
    insert(ow + "object_event_graphics_info.h",
           "const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_HalunaVendor = {",
           "".join(info % (c[0], c[2] + 1, c[0]) for c in CREW))
    insert("include/constants/trainers.h", "    TRAINER_PIC_COUNT,",
           "".join(f"    TRAINER_PIC_GYM_{n.upper()},\n" for n in names))
    g = "src/data/graphics/trainers.h"
    insert(g, "const u32 gTrainerFrontPic_Sailor[]",
           "".join(f"const u32 gTrainerFrontPic_Gym{n}[] = INCGFX_U32(\"graphics/trainers/front_pics/gym_{n.lower()}.png\", "
                   f"\".4bpp.smol\");\nconst u16 gTrainerPalette_Gym{n}[] = "
                   f"INCGFX_U16(\"graphics/trainers/front_pics/gym_{n.lower()}.png\", \".gbapal\");\n" for n in names))
    insert(g, "    [TRAINER_PIC_SAILOR] =",
           "".join(f"    [TRAINER_PIC_GYM_{n.upper()}] =\n    {{\n        .frontPic = TRAINER_FRONT_PIC("
                   f"gTrainerFrontPic_Gym{n}, gTrainerPalette_Gym{n}),\n    }},\n" for n in names))


def hook_maps():
    """the arena maps use the new sheets (build_maps.py writes the ordinary class sheets)"""
    done = 0
    for n, _, arena, *_ in CREW:
        path = os.path.join(ROOT, "data", "maps", f"Haluna{ARENAS[arena][0]}_Arena", "map.json")
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        pat = re.compile(r'"graphics_id": "\w+"(?=[^{}]*"script": "\w+_EventScript_%s")' % n)
        text, k = pat.subn(f'"graphics_id": "OBJ_EVENT_GFX_GYM_{n.upper()}"', text)
        assert k == 1, (n, k)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        done += 1
    print("gym crew: %d trainers placed" % done)


def main():
    os.makedirs(os.path.join(PEOPLE, "gym_crew"), exist_ok=True)
    prev = Image.new("RGBA", (6 * 205, 4 * 290), (120, 176, 168, 255))
    for k, entry in enumerate(CREW):
        n = entry[0].lower()
        pic, ow = front(entry), sheet(entry)
        pic.save(os.path.join(FRONT, f"gym_{n}.png"), bits=4)
        ow.save(os.path.join(PEOPLE, "gym_crew", n + ".png"), bits=4)
        x, y = k % 6 * 205, k // 6 * 290
        prev.alpha_composite(rgba(pic, 3), (x + 6, y + 4))
        prev.alpha_composite(rgba(ow.crop((0, 3, 48, 32)), 3), (x + 30, y + 198))
    prev.convert("RGB").save(os.path.join(ROOT, "docs", "haluna_gym_crew.png"))
    hook_tables()
    hook_maps()
    print("gym crew: %d pictures and sheets" % len(CREW))


if __name__ == "__main__":
    main()
