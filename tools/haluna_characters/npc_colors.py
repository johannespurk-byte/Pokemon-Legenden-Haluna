#!/usr/bin/env python3
"""
Haluna island colours for the ordinary people of the overworld (hikers, swimmers, fishermen, ...).

The four shared Hoenn NPC palettes (npc_1..npc_4) each hold a skin ramp (1-4) and three clothing
ramps of three shades (5-7, 8-10, 11-13). The people get their own copies with island colours:
lagoon turquoise, hibiscus coral, mango, palm green, sand and deep ocean blue, plus a light tan.
Rocks, boulders, cuttable trees, dolls and old Pokemon sprites share those palettes too, so they
keep the Hoenn tags; only sprites from graphics/object_events/pics/people/ move to the new tags.

Re-running is safe: the new palettes are always made from the untouched npc_N.pal files.
Run from the repository root:  python3 tools/haluna_characters/npc_colors.py
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PAL_DIR = os.path.join(ROOT, "graphics", "object_events", "palettes")


def C(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# light sun tan for everybody (index 4 is also the dark skin outline)
TAN = {1: C("fad2ac"), 2: C("eeb486"), 3: C("cc8a5e"), 4: C("7a4234")}

# palette -> index -> colour; indices not listed stay as they are
HALUNA = {
    1: {  # pink: hibiscus coral; light blue: lagoon turquoise; khaki: straw and sand
        5: C("ffa08c"), 6: C("e6585a"), 7: C("8e2c3c"),
        8: C("7ee6d6"), 9: C("26aeb0"), 10: C("0c4e5a"),
        11: C("e8c47a"), 12: C("b08440"), 13: C("5e4220"),
    },
    2: {  # yellow: mango; red: hibiscus red (brown hair 11-13 stays)
        5: C("ffd248"), 6: C("f39a28"), 7: C("8a4810"),
        8: C("ff6e66"), 9: C("d8284a"), 10: C("701428"),
    },
    3: {  # lavender (grey hair, lab coats): warm shell white; green: palm green; red-brown: coral brown
        5: C("eeeae0"), 6: C("bcb4a8"), 7: C("625a58"),
        8: C("62d27a"), 9: C("1e965a"), 10: C("0a4630"),
        11: C("e0704e"), 12: C("a8402e"), 13: C("561808"),
    },
    4: {  # navy: deep ocean blue (dark hair stays dark); magenta: plumeria pink (greys stay)
        5: C("5e8eaa"), 6: C("2e4864"), 7: C("081020"),
        8: C("f47cb4"), 9: C("c4447e"), 10: C("641e44"),
    },
}
TAG_BASE = 0x11B0


def read_jasc(path):
    lines = open(path).read().split("\n")[3:19]
    return [tuple(int(v) for v in l.split()[:3]) for l in lines if l.strip()]


def write_jasc(path, cols):
    with open(path, "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n16\n" + "".join(f"{r} {g} {b}\n" for r, g, b in cols))


def write_palettes():
    for n, ramps in HALUNA.items():
        pal = read_jasc(os.path.join(PAL_DIR, f"npc_{n}.pal"))
        for i, c in {**TAN, **ramps}.items():
            pal[i] = c
        write_jasc(os.path.join(PAL_DIR, f"haluna_npc_{n}.pal"), pal)


def register():
    ev = os.path.join(ROOT, "include", "constants", "event_objects.h")
    gfx = os.path.join(ROOT, "src", "data", "object_events", "object_event_graphics.h")
    mov = os.path.join(ROOT, "src", "event_object_movement.c")
    info = os.path.join(ROOT, "src", "data", "object_events", "object_event_graphics_info.h")
    tables = os.path.join(ROOT, "src", "data", "object_events", "object_event_pic_tables.h")
    t_ev, t_gfx, t_mov, t_info, t_tab = (open(p, encoding="utf-8").read() for p in (ev, gfx, mov, info, tables))

    for n in HALUNA:
        tag = f"OBJ_EVENT_PAL_TAG_HALUNA_NPC_{n}"
        arr = f"gObjectEventPal_HalunaNpc{n}"
        if tag not in t_ev:
            anchor = "#define OBJ_EVENT_PAL_TAG_NONE"
            t_ev = t_ev.replace(anchor, f"#define {tag:<41} 0x{TAG_BASE + n - 1:X}\n" + anchor, 1)
        if arr not in t_gfx:
            anchor = "const u16 gObjectEventPal_Npc1[]"
            t_gfx = t_gfx.replace(anchor, f'const u16 {arr}[] = INCGFX_U16("graphics/object_events/palettes/haluna_npc_{n}.pal", ".gbapal");\n' + anchor, 1)
        if f"{{{arr}," not in t_mov:
            anchor = "    {gObjectEventPal_Npc1,                  OBJ_EVENT_PAL_TAG_NPC_1},"
            assert anchor in t_mov
            t_mov = t_mov.replace(anchor, f"    {{{arr}, {tag}}},\n" + anchor, 1)

    # which graphics are people: pic table -> first pic -> file under pics/people/
    pic_file = dict(re.findall(r"const u32 (gObjectEventPic_\w+)\[\] = INC\w+\(\"([^\"]+)\"", t_gfx))
    table_pic = {}
    for m in re.finditer(r"static const struct SpriteFrameImage (sPicTable_\w+)\[\] = \{(.*?)\};", t_tab, re.S):
        p = re.search(r"(gObjectEventPic_\w+)", m.group(2))
        if p:
            table_pic[m.group(1)] = p.group(1)
    moved = []

    def repl(m):
        body = m.group(2)
        t = re.search(r"\.paletteTag = OBJ_EVENT_PAL_TAG_NPC_(\d)\b", body)
        imgs = re.search(r"\.images = (sPicTable_\w+)", body)
        if not t or not imgs:
            return m.group(0)
        f = pic_file.get(table_pic.get(imgs.group(1), ""), "")
        if "/pics/people/" not in f:
            return m.group(0)
        moved.append(m.group(1))
        body = body[:t.start()] + f".paletteTag = OBJ_EVENT_PAL_TAG_HALUNA_NPC_{t.group(1)}" + body[t.end():]
        return f"const struct ObjectEventGraphicsInfo {m.group(1)} = {{{body}\n}};"

    t_info = re.sub(r"const struct ObjectEventGraphicsInfo (gObjectEventGraphicsInfo_\w+) = \{(.*?)\n\};", repl, t_info, flags=re.S)
    for p, t in ((ev, t_ev), (gfx, t_gfx), (mov, t_mov), (info, t_info)):
        with open(p, "w", encoding="utf-8") as f:
            f.write(t)
    return moved


def main():
    write_palettes()
    moved = register()
    print(f"npc colours: 4 island palettes, {len(moved)} people moved to them")


if __name__ == "__main__":
    main()
