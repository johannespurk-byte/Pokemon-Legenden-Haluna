#!/usr/bin/env python3
"""
Pokemon Legenden Haluna - the item ball you find on the routes, in island style:
a coconut-shell ball with a hibiscus flower (OBJ_EVENT_GFX_HALUNA_ITEM, own palette).

Writes graphics/object_events/pics/misc/haluna_item.png (16x32, one frame, the ball in the
lower half like ball_poke.png) and registers the object graphics in the C sources (idempotent).
tools/haluna_map/items.py uses this graphics id for every item ball.

Run from the repository root:  python3 tools/haluna_ui/item_gfx.py
"""
import math
import os
import re

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PNG = "graphics/object_events/pics/misc/haluna_item.png"

PAL = [
    (115, 197, 164),   # 0 transparent
    (58, 34, 26),      # 1 outline
    (104, 62, 36),     # 2 coconut dark
    (146, 94, 52),     # 3 coconut
    (192, 140, 84),    # 4 coconut fibre / light
    (44, 32, 30),      # 5 band
    (244, 232, 198),   # 6 cream
    (208, 188, 144),   # 7 cream shade
    (255, 255, 255),   # 8 white
    (242, 84, 124),    # 9 hibiscus
    (186, 40, 82),     # 10 hibiscus dark
    (255, 214, 80),    # 11 pollen
    (78, 168, 72),     # 12 leaf
    (40, 112, 52),     # 13 leaf dark
    (172, 172, 168),   # 14 button grey
    (0, 0, 0),         # 15 unused
]


def p(*a):
    return os.path.join(ROOT, *a)


def draw():
    px = [[0] * 16 for _ in range(32)]
    cx, cy, r = 7.5, 25.5, 5.2
    for y in range(32):
        for x in range(16):
            d = math.hypot(x + 0.5 - cx - 0.5, y + 0.5 - cy - 0.5)
            if d > r:
                continue
            if d > r - 1.0:
                px[y][x] = 1                       # outline
            elif y < 25:                           # coconut shell, light from the top left
                light = (x - cx) + (y - cy) * 1.2
                c = 4 if light < -5.5 else (3 if light < -1 else 2)
                if (x * 3 + y * 5) % 7 == 0 and c != 4:
                    c = 4 if c == 3 else 3         # fibre strokes
                px[y][x] = c
            elif y == 25:
                px[y][x] = 5                       # band
            else:
                px[y][x] = 6 if (x - cx) + (y - cy) < 3 else 7
    # button on the band
    for (x, y, c) in ((7, 24, 1), (8, 24, 1), (6, 25, 1), (9, 25, 1), (7, 25, 8), (8, 25, 14),
                      (7, 26, 1), (8, 26, 1)):
        px[y][x] = c
    # leaf and hibiscus on the top right of the shell
    for (x, y, c) in ((9, 19, 13), (10, 19, 12), (11, 18, 12), (12, 18, 13), (12, 17, 13)):
        px[y][x] = c
    flower = {(10, 20): 9, (11, 20): 9, (12, 20): 10, (10, 21): 9, (11, 21): 11, (12, 21): 9,
              (10, 22): 10, (11, 22): 9, (12, 22): 9, (9, 21): 9, (13, 21): 10, (11, 19): 9}
    for (x, y), c in flower.items():
        px[y][x] = c
    im = Image.new("P", (16, 32), 0)
    im.putpalette([v for c in PAL for v in c] + [0] * (768 - 48))
    im.putdata([v for row in px for v in row])
    return im


def register():
    ev = p("include", "constants", "event_objects.h")
    ptrs = p("src", "data", "object_events", "object_event_graphics_info_pointers.h")
    info = p("src", "data", "object_events", "object_event_graphics_info.h")
    pics = p("src", "data", "object_events", "object_event_pic_tables.h")
    gfx = p("src", "data", "object_events", "object_event_graphics.h")
    mov = p("src", "event_object_movement.c")
    t = {f: open(f, encoding="utf-8").read() for f in (ev, ptrs, info, pics, gfx, mov)}

    def add(f, marker, anchor, text, before=True):
        if marker in t[f]:
            return
        assert anchor in t[f], (f, anchor)
        t[f] = t[f].replace(anchor, (text + anchor) if before else (anchor + text), 1)

    add(ev, "OBJ_EVENT_GFX_HALUNA_ITEM,", "    NUM_OBJ_EVENT_GFX,\n", "    OBJ_EVENT_GFX_HALUNA_ITEM,\n")
    add(ev, "OBJ_EVENT_PAL_TAG_HALUNA_ITEM", "#define OBJ_EVENT_PAL_TAG_NONE",
        "#define OBJ_EVENT_PAL_TAG_HALUNA_ITEM             0x11A0\n")
    # after the FRLG-only block, so the entry exists in Emerald builds too
    add(ptrs, "gObjectEventGraphicsInfo_HalunaItem;", "\nconst struct ObjectEventGraphicsInfo *const gObjectEventGraphicsInfoPointers[",
        "\nextern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_HalunaItem;")
    if "[OBJ_EVENT_GFX_HALUNA_ITEM]" not in t[ptrs]:
        end = "#endif // IS_FRLG\n};"
        assert end in t[ptrs]
        t[ptrs] = t[ptrs].replace(end, "#endif // IS_FRLG\n"
                                  "    [OBJ_EVENT_GFX_HALUNA_ITEM]              = &gObjectEventGraphicsInfo_HalunaItem,\n};", 1)
    add(gfx, "gObjectEventPic_HalunaItem", "const u32 gObjectEventPic_PokeBall[]",
        f'const u32 gObjectEventPic_HalunaItem[] = INCGFX_U32("{PNG}", ".4bpp", "-mwidth 2 -mheight 4");\n'
        f'const u16 gObjectEventPal_HalunaItem[] = INCGFX_U16("{PNG}", ".gbapal");\n')
    add(pics, "sPicTable_HalunaItem", "static const struct SpriteFrameImage sPicTable_PokeBall[] = {",
        "static const struct SpriteFrameImage sPicTable_HalunaItem[] = {   // same frame for the 6 frames of sAnimTable_Following\n"
        + "    overworld_frame(gObjectEventPic_HalunaItem, 2, 4, 0),\n" * 6 + "};\n\n")
    add(info, "gObjectEventGraphicsInfo_HalunaItem", "const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_PokeBall = {",
        "const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_HalunaItem = {\n"
        "    .tileTag = TAG_NONE,\n"
        "    .paletteTag = OBJ_EVENT_PAL_TAG_HALUNA_ITEM,\n"
        "    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_NONE,\n"
        "    .size = 256,\n"
        "    .width = 16,\n"
        "    .height = 32,\n"
        "    .paletteSlot = PALSLOT_NPC_1,\n"
        "    .shadowSize = SHADOW_SIZE_M,\n"
        "    .inanimate = TRUE,\n"
        "    .compressed = FALSE,\n"
        "    .tracks = TRACKS_NONE,\n"
        "    .oam = &gObjectEventBaseOam_16x32,\n"
        "    .subspriteTables = sOamTables_16x32,\n"
        "    .anims = sAnimTable_Following,   // like the Poke Ball: item balls use MOVEMENT_TYPE_LOOK_AROUND\n"
        "    .images = sPicTable_HalunaItem,\n"
        "};\n\n")
    add(mov, "{gObjectEventPal_HalunaItem,", "    {gObjectEventPal_Npc1,                  OBJ_EVENT_PAL_TAG_NPC_1},",
        "    {gObjectEventPal_HalunaItem, OBJ_EVENT_PAL_TAG_HALUNA_ITEM},\n")
    for f, s in t.items():
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(s)


def main():
    im = draw()
    im.save(p(PNG))
    register()
    # preview: the new ball next to the old one, 8x
    old = Image.open(p("graphics/object_events/pics/misc/ball_poke.png")).convert("RGBA").crop((0, 16, 16, 32))
    new = im.convert("RGBA").crop((0, 16, 16, 32))
    prev = Image.new("RGBA", (16 * 2 + 4, 16), PAL[0] + (255,))
    for i, src in enumerate((old, new)):
        bg = Image.new("RGBA", (16, 16), PAL[0] + (255,))
        bg.alpha_composite(src.convert("RGBA").point(lambda v: v))
        prev.paste(src, (i * 20, 0), src)
    prev.resize((prev.width * 8, prev.height * 8), Image.NEAREST).save(p("docs", "haluna_item_ball.png"))
    print("wrote", PNG, "and docs/haluna_item_ball.png")


if __name__ == "__main__":
    main()
