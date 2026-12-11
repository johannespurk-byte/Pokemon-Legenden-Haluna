#!/usr/bin/env python3
"""
New shapes for the ordinary people of Haluna (overworld).

1. Young trainers and townsfolk are rebuilt with the character builder (paperdoll.py): new head +
   outfit combinations, sharing three island palettes (YOUTH_A/B/C) so a map needs few palettes.
2. Everybody else keeps the shape that tells what they are (hiker's backpack, fisherman's rod, old
   people), and gets island details drawn on top: a flower lei, Hawaiian-shirt flowers on the top,
   a blossom in the hair. They use the island NPC palettes of npc_colors.py.

The untouched sheets are kept in tools/haluna_characters/original_people/ the first time; later runs
start from those, so re-running is safe. Run npc_colors.py first.
Run from the repository root:  python3 tools/haluna_characters/island_people.py
"""
import os
import re
import shutil
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from paperdoll import H, ROLE_SLOTS, load_part, INFO, shades, write_jasc  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PEOPLE = os.path.join(ROOT, "graphics", "object_events", "pics", "people")
PALS = os.path.join(ROOT, "graphics", "object_events", "palettes")
ORIG = os.path.join(os.path.dirname(__file__), "original_people")
TAG_BASE = 0x11B8

# ---------------------------------------------------------------- 1. builder people
YOUTH_PALETTES = {
    # lagoon: turquoise top, deep ocean shorts, coral cap
    "a": {"hat": H("ff7a64"), "hair": H("5a3424"), "skin": H("e8a878"), "top": H("2fc0b4"),
          "bottom": H("27447e"), "accent": H("ffffff")},
    # jungle scouts: mango top, palm green shorts, straw hat
    "b": {"hat": H("e8c878"), "hair": H("9a6030"), "skin": H("c88a60"), "top": H("ffb030"),
          "bottom": H("2e8a52"), "accent": H("ff6a6a")},
    # hibiscus: coral-pink top, sand skirt / trousers, white hat
    "c": {"hat": H("e8486a"), "hair": H("7a3424"), "skin": H("f0bc90"), "top": H("f2607a"),
          "bottom": H("e8d4a8"), "accent": H("ffd23f")},
}
# overworld sheet -> head, outfit, palette
YOUTH = {
    "youngster": ("lucas", "elio", "a"),
    "lass": ("dawn", "selene", "a"),
    "girl_3": ("rosa", "dawn", "a"),
    "camper": ("lucas", "victor", "b"),
    "picnicker": ("dawn", "leaf", "b"),
    "beauty": ("serena", "gloria", "c"),
    "woman_2": ("leaf", "serena", "c"),
    "man_3": ("hilbert", "lucas", "c"),
}


def youth_palette(key):
    pal = [(0, 0, 0)] * 16
    # outline and white like the builder parts
    base = load_part("calem")[1]
    pal = list(base)
    for role, c in YOUTH_PALETTES[key].items():
        first, n = ROLE_SLOTS[role]
        for k, v in enumerate(shades(c, n)):
            pal[first + k] = v
    pal[0] = (115, 197, 164)
    return pal


def compose(head, outfit, pal):
    him, _ = load_part(head)
    bim, _ = load_part(outfit)
    necks = INFO[outfit]["neck"]
    frames = []
    for k in range(9):
        f = bim.crop((k * 16, 0, k * 16 + 16, 32))
        h = him.crop((k * 16, 0, k * 16 + 16, 32))
        fp, hp = f.load(), h.load()
        for y in range(necks[k]):
            for x in range(16):
                fp[x, y] = hp[x, y]
        frames.append(f)
    sheet = Image.new("P", (16 * 9, 32), 0)
    sheet.putpalette([v for c in pal for v in c] + [0] * (768 - 48))
    for k, f in enumerate(frames):
        sheet.paste(f, (k * 16, 0))
    return sheet


# ---------------------------------------------------------------- 2. island details
# palette (HALUNA_NPC_n) -> clothing ramps; the lei uses white + the light shade of another ramp
RAMPS = {1: [(5, 6, 7), (8, 9, 10), (11, 12, 13)], 2: [(5, 6, 7), (8, 9, 10)],
         3: [(5, 6, 7), (8, 9, 10), (11, 12, 13)], 4: [(5, 6, 7), (8, 9, 10)]}
FLOWER = {1: [5, 11, 8], 2: [8, 5], 3: [11, 8], 4: [8, 5]}   # preferred blossom colours
WHITE = 14
# sheet -> palette, details (lei, shirt, flower = blossom in the hair)
DETAILS = {
    "hiker": (1, {"lei"}),
    "sailor": (1, {"lei"}),
    "bug_catcher": (1, {"shirt"}),
    "woman_4": (1, {"shirt", "flower"}),
    "fat_man": (1, {"lei", "shirt"}),
    "scientist_2": (1, {"lei"}),
    "fisherman": (2, {"lei", "shirt"}),
    "woman_5": (2, {"lei", "flower"}),
    "man_5": (2, {"shirt"}),
    "woman_3": (2, {"shirt", "flower"}),
    "old_woman": (3, {"lei", "shirt", "flower"}),
    "scientist_1": (3, {"lei"}),
    "man_1": (3, {"shirt"}),
    "black_belt": (3, {"lei"}),
    "gentleman": (3, {"lei"}),
    "boy_1": (3, {"shirt"}),
    "girl_2": (3, {"flower"}),
    "old_man": (4, {"lei", "shirt"}),
    "hex_maniac": (4, {"lei"}),
    "expert_m": (4, {"lei"}),
    "expert_f": (4, {"lei", "flower"}),
    "maniac": (4, {"shirt"}),
    "psychic_m": (4, {"lei"}),
    "mom": (4, {"shirt", "flower"}),
}
OUTLINE = 15


def top_ramp(frame, pal_n):
    """the clothing ramp that covers most of the upper body"""
    px = frame.load()
    best, cnt = None, 0
    for ramp in RAMPS[pal_n]:
        c = sum(1 for y in range(18, 25) for x in range(16) if px[x, y] in ramp)   # below the hair
        if c > cnt:
            best, cnt = ramp, c
    return best


def collar_row(frame, top):
    px = frame.load()
    for y in range(11, 24):
        if sum(1 for x in range(16) if px[x, y] in top) >= 3:
            return y
    return None


def add_lei(frame, top, colours):
    px = frame.load()
    y = collar_row(frame, top)
    if y is None:
        return
    xs = [x for x in range(16) if px[x, y] in top]
    for i, x in enumerate(xs):
        px[x, y] = colours[i % 2]
    # a little drop in the middle of the chest
    mid = xs[len(xs) // 2]
    if px[mid, y + 1] in top:
        px[mid, y + 1] = colours[0]


def add_shirt(frame, top, dot):
    px = frame.load()
    y0 = collar_row(frame, top)
    if y0 is None:
        return
    for y in range(max(y0 + 2, 18), 26):
        for x in range(1, 15):
            if (x + 2 * y) % 5 == 0 and px[x, y] == top[0] or ((x + 2 * y) % 5 == 0 and px[x, y] == top[1]):
                if px[x - 1, y] in top and px[x + 1, y] in top and px[x, y - 1] in top:
                    px[x, y] = dot


def add_flower(frame, flower, k):
    """a blossom on the hair, on the left side of the head (frames facing down/left/right)"""
    px = frame.load()
    hair = [(x, y) for y in range(2, 12) for x in range(16) if px[x, y] not in (0, OUTLINE, 1, 2, 3, WHITE)]
    if not hair:
        return
    top_y = min(y for _, y in hair)
    row = sorted(x for x, y in hair if y == top_y + 2) or sorted(x for x, y in hair if y == top_y + 1)
    if not row:
        return
    x = row[0] + 1 if k % 3 != 2 else row[-1] - 1   # right-facing frames: the other side
    y = top_y + 2
    for dx, dy, c in ((0, 0, WHITE), (1, 0, flower), (0, 1, flower), (-1, 0, flower), (0, -1, flower)):
        if 0 <= x + dx < 16 and px[x + dx, y + dy] not in (0,):
            px[x + dx, y + dy] = c


def detail_sheet(name, pal_n, what):
    im = Image.open(os.path.join(ORIG, name + ".png")).copy()
    n = im.width // 16
    first = im.crop((0, 0, 16, 32))
    top = top_ramp(first, pal_n)
    flowers = [f for f in FLOWER[pal_n] if not top or f not in top]
    blossom = flowers[0]
    for k in range(n):
        f = im.crop((k * 16, 0, k * 16 + 16, 32))
        if top and "lei" in what:
            add_lei(f, top, (WHITE, blossom))
        if top and "shirt" in what:
            add_shirt(f, top, WHITE if "lei" not in what else blossom)
        if "flower" in what and k % 3 != 1:      # not on the back frames
            add_flower(f, blossom, k)
        im.paste(f, (k * 16, 0))
    return im


# ---------------------------------------------------------------- hooks
def register_youth():
    ev = os.path.join(ROOT, "include", "constants", "event_objects.h")
    gfx = os.path.join(ROOT, "src", "data", "object_events", "object_event_graphics.h")
    mov = os.path.join(ROOT, "src", "event_object_movement.c")
    info = os.path.join(ROOT, "src", "data", "object_events", "object_event_graphics_info.h")
    tables = os.path.join(ROOT, "src", "data", "object_events", "object_event_pic_tables.h")
    t_ev, t_gfx, t_mov, t_info, t_tab = (open(p, encoding="utf-8").read() for p in (ev, gfx, mov, info, tables))
    for i, key in enumerate(YOUTH_PALETTES):
        tag = f"OBJ_EVENT_PAL_TAG_HALUNA_YOUTH_{key.upper()}"
        arr = f"gObjectEventPal_HalunaYouth{key.upper()}"
        if tag not in t_ev:
            anchor = "#define OBJ_EVENT_PAL_TAG_NONE"
            t_ev = t_ev.replace(anchor, f"#define {tag:<41} 0x{TAG_BASE + i:X}\n" + anchor, 1)
        if arr not in t_gfx:
            anchor = "const u16 gObjectEventPal_Npc1[]"
            t_gfx = t_gfx.replace(anchor, f'const u16 {arr}[] = INCGFX_U16("graphics/object_events/palettes/haluna_youth_{key}.pal", ".gbapal");\n' + anchor, 1)
        if f"{{{arr}," not in t_mov:
            anchor = "    {gObjectEventPal_Npc1,                  OBJ_EVENT_PAL_TAG_NPC_1},"
            t_mov = t_mov.replace(anchor, f"    {{{arr}, {tag}}},\n" + anchor, 1)
    pic_file = dict(re.findall(r"const u32 (gObjectEventPic_\w+)\[\] = INC\w+\(\"([^\"]+)\"", t_gfx))
    table_pic = {}
    for m in re.finditer(r"static const struct SpriteFrameImage (sPicTable_\w+)\[\] = \{(.*?)\};", t_tab, re.S):
        p = re.search(r"(gObjectEventPic_\w+)", m.group(2))
        if p:
            table_pic[m.group(1)] = p.group(1)
    sheet_of = {f"graphics/object_events/pics/people/{s}.png": s for s in YOUTH}

    def repl(m):
        body = m.group(2)
        imgs = re.search(r"\.images = (sPicTable_\w+)", body)
        f = pic_file.get(table_pic.get(imgs.group(1) if imgs else "", ""), "").replace(".4bpp", ".png")
        if f not in sheet_of:
            return m.group(0)
        key = YOUTH[sheet_of[f]][2].upper()
        body = re.sub(r"\.paletteTag = \w+", f".paletteTag = OBJ_EVENT_PAL_TAG_HALUNA_YOUTH_{key}", body)
        return f"const struct ObjectEventGraphicsInfo {m.group(1)} = {{{body}\n}};"

    t_info = re.sub(r"const struct ObjectEventGraphicsInfo (gObjectEventGraphicsInfo_\w+) = \{(.*?)\n\};", repl, t_info, flags=re.S)
    for p, t in ((ev, t_ev), (gfx, t_gfx), (mov, t_mov), (info, t_info)):
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(t)


def with_pal(im, pal):
    out = im.copy()
    out.putpalette([v for c in pal for v in c] + [0] * (768 - 48))
    return out


def read_jasc(path):
    v = list(map(int, open(path).read().split()[3:3 + 48]))
    return [tuple(v[i:i + 3]) for i in range(0, 48, 3)]


def preview(entries, path):
    """entries: (label, before image, after image); front, back and side frame, 3x"""
    S = 3
    cell = 3 * 16 * S + 8
    per = 4
    rows = (len(entries) + per - 1) // per
    sheet = Image.new("RGB", (per * (2 * cell + 16) + 8, rows * (32 * S + 22) + 8), (34, 40, 52))
    d = ImageDraw.Draw(sheet)
    for i, (label, before, after) in enumerate(entries):
        ox, oy = 8 + (i % per) * (2 * cell + 16), 8 + (i // per) * (32 * S + 22)
        for j, im in enumerate((before, after)):
            n = im.width // 16
            for k, fi in enumerate((0, 1, 2) if n >= 3 else range(n)):
                fr = im.crop((fi * 16, 0, fi * 16 + 16, 32))
                rgb = fr.convert("RGBA")
                px, src = rgb.load(), fr.load()
                for y in range(32):
                    for x in range(16):
                        if not src[x, y]:
                            px[x, y] = (0, 0, 0, 0)
                big = rgb.resize((16 * S, 32 * S), Image.NEAREST)
                sheet.paste(big, (ox + j * cell + k * 16 * S, oy), big)
        d.text((ox, oy + 32 * S + 4), label, fill=(240, 240, 240))
    sheet.save(path)


def main():
    os.makedirs(ORIG, exist_ok=True)
    entries = []
    for name in list(YOUTH) + list(DETAILS):
        p = os.path.join(PEOPLE, name + ".png")
        o = os.path.join(ORIG, name + ".png")
        if not os.path.exists(o):
            shutil.copy(p, o)
    for key in YOUTH_PALETTES:
        write_jasc(os.path.join(PALS, f"haluna_youth_{key}.pal"), youth_palette(key))
    for name, (head, outfit, key) in YOUTH.items():
        pal = youth_palette(key)
        sheet = compose(head, outfit, pal)
        sheet.save(os.path.join(PEOPLE, name + ".png"))
        before = Image.open(os.path.join(ORIG, name + ".png"))
        # the original with the island NPC palette it had, for the preview
        entries.append((name, before, sheet))
    for name, (pal_n, what) in DETAILS.items():
        sheet = detail_sheet(name, pal_n, what)
        pal = read_jasc(os.path.join(PALS, f"haluna_npc_{pal_n}.pal"))
        sheet = with_pal(sheet, pal)
        sheet.save(os.path.join(PEOPLE, name + ".png"))
        before = with_pal(Image.open(os.path.join(ORIG, name + ".png")), pal)
        entries.append((name, before, sheet))
    register_youth()
    preview(entries, sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs", "haluna_island_people.png"))
    print(f"island people: {len(YOUTH)} rebuilt with the builder, {len(DETAILS)} with island details")


if __name__ == "__main__":
    main()
