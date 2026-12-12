#!/usr/bin/env python3
"""
In-game sprites for the Haluna story characters, drawn from the concept data in
design_sheet.py:
  - battle front pic (64x64, own 16-colour palette)
  - overworld sheet (16x32 frames, 3 or 9 frames, own 16-colour palette)

They replace the graphics of Hoenn slots that Haluna does not use any more
(Roxanne, Sidney, ...). Each overworld slot gets its own palette tag so the colours
of the concept are kept. Re-running is safe.

Run from the repository root:  python3 tools/haluna_characters/sprites.py
"""
import os
import re
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
from design_sheet import CHARACTERS, draw_figure, shade, C  # noqa: E402
from portrait import Painter, portrait  # noqa: E402
from paperdoll import NPC_SHEETS as PAPERDOLL_NPCS  # noqa: E402
from battle_pics import FRONT as PAPERDOLL_PICS  # noqa: E402
from royals import PICS as ROYALS  # noqa: E402
from townsfolk import CAPTAINS as TOWNSFOLK  # noqa: E402

# key -> (front pic file, overworld file, graphics info name)
SLOTS = {
    "koralia": ("leader_roxanne", "gym_leaders/roxanne", "Roxanne"),
    "sandro": ("leader_brawly", "gym_leaders/brawly", "Brawly"),
    "helios": ("leader_flannery", "gym_leaders/flannery", "Flannery"),
    "falko": ("leader_winona", "gym_leaders/winona", "Winona"),
    "flora": ("leader_wattson", "gym_leaders/wattson", "Wattson"),
    "rocco": ("leader_norman", "gym_leaders/norman", "Norman"),
    "selene": ("leader_tate_and_liza", "gym_leaders/tate", "Tate"),
    "perla": ("leader_juan", "gym_leaders/juan", "Juan"),
    "nox": ("elite_four_sidney", "elite_four/sidney", "Sidney"),
    "mara": ("elite_four_phoebe", "elite_four/phoebe", "Phoebe"),
    "borea": ("elite_four_glacia", "elite_four/glacia", "Glacia"),
    "draco": ("elite_four_drake", "elite_four/drake", "Drake"),
    "aurelia": ("champion_wallace", "wallace", "Wallace"),
    "rival": ("brendan_rs", "wally", "Wally"),
    "ebbe_m": ("aqua_grunt_m", "team_aqua/aqua_member_m", "AquaMemberM"),
    "ebbe_f": ("aqua_grunt_f", "team_aqua/aqua_member_f", "AquaMemberF"),
    "marina": ("aqua_admin_f", "team_magma/magma_member_f", "MagmaMemberF"),
    "grauwal": ("aqua_leader_archie", "team_aqua/archie", "Archie"),
    "professor": (None, "prof_birch", "ProfBirch"),
    # trial captains (overworld only, built in paperdoll.py)
    "marlin": (None, "frontier_brains/tucker", "Tucker"),
    "baldur": (None, "frontier_brains/brandon", "Brandon"),
    "kiana": (None, "frontier_brains/anabel", "Anabel"),
    "auro": (None, "frontier_brains/spenser", "Spenser"),
    "maile": (None, "frontier_brains/greta", "Greta"),
    "koa": (None, "frontier_brains/noland", "Noland"),
    "noa": (None, "frontier_brains/lucy", "Lucy"),
    "lani": (None, "scott", "Scott"),
}

# Front pics whose palette lives in a separate .pal file (not in the png)
PAL_FILES = {"brendan_rs": "graphics/trainers/palettes/brendan_rs.pal"}

# The player keeps the Brendan/May sprite shapes (walking, bike, surf, fishing, back pic)
# but is recoloured: palette index -> new colour (same index meaning in all those sheets).
PLAYER_RECOLOUR = {
    "brendan": {5: "f2f2ea", 6: "cfcfc4", 7: "9a9a90", 8: "5a5a54",          # top: white tank top
                9: "2fb5b0", 10: "f5f5f0", 11: "b8c0bc",                      # cap turquoise, emblem white
                12: "f08a24", 13: "b85f14"},                                  # shorts orange
    "may": {5: "2fb5b0", 6: "1c6e6b",                                         # skirt turquoise
            9: "e8c870", 10: "ff7b8a", 11: "c8505f",                          # straw hat with coral band
            12: "ffd23f", 13: "c89a20"},                                      # top yellow
}
BG = (115, 197, 164)            # transparent colour (palette index 0)
OUTLINE = (30, 26, 40)


# ------------------------------------------------------------------ helpers
def outline(im, col=OUTLINE):
    w, h = im.size
    src = im.load()
    out = im.copy()
    o = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0 and any(0 <= x + dx < w and 0 <= y + dy < h and src[x + dx, y + dy][3]
                                         for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[x, y] = col + (255,)
    return out


def to_indexed(im, colors=15):
    """RGBA -> 16-colour P image, index 0 = transparent background."""
    rgb = Image.new("RGB", im.size, BG)
    rgb.paste(im, (0, 0), im)
    opaque = [im.getpixel((x, y))[3] > 0 for y in range(im.height) for x in range(im.width)]
    q = rgb.quantize(colors=colors + 1, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:3 * (colors + 1)]
    cols = [tuple(pal[i:i + 3]) for i in range(0, len(pal), 3)]
    # rebuild: index 0 is BG, the rest the quantized colours of opaque pixels
    used = []
    data = list(q.getdata())
    for i, ok in enumerate(opaque):
        if ok and cols[data[i]] not in used:
            used.append(cols[data[i]])
    used = used[:colors]
    out = Image.new("P", im.size, 0)
    flat = list(BG)
    for c in used:
        flat += list(c)
    flat += [0] * (48 - len(flat))
    out.putpalette(flat)
    px = out.load()
    for i, ok in enumerate(opaque):
        if ok:
            c = cols[data[i]]
            j = used.index(c) + 1 if c in used else min(
                range(len(used)), key=lambda k: sum((a - b) ** 2 for a, b in zip(used[k], c))) + 1
            px[i % im.width, i // im.width] = j
    return out


# ------------------------------------------------------------------ battle pic
def front_pic(ch):
    return to_indexed(portrait(ch))


def front_pic_chibi(ch):
    fig = draw_figure(ch)                       # 32x48
    big = fig.resize((64, 96), Image.NEAREST)   # head to hips fit into 64x64
    pic = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    pic.paste(big.crop((0, 0, 64, 62)), (0, 2))
    # soft light from the left: darken the right third of every opaque pixel row
    px = pic.load()
    for y in range(64):
        xs = [x for x in range(64) if px[x, y][3]]
        if not xs:
            continue
        x0, x1 = xs[0], xs[-1]
        for x in xs:
            if x > x0 + (x1 - x0) * 0.68:
                r, g, b, a = px[x, y]
                px[x, y] = shade((r, g, b), 0.82) + (a,)
    return to_indexed(outline(pic))


# ------------------------------------------------------------------ overworld
def small_figure(ch, facing="down", step=0):
    """16x32 overworld frame."""
    P = Painter(16, 32)

    def rect(x0, y0, x1, y1, c, flat=False):
        P.rect(x0, y0, x1, y1, c, flat=flat)

    ex = set(ch["extras"])
    skin, hair, top, bot, shoe, acc = ch["skin"], ch["hair"], ch["top"], ch["bottom"], ch["shoes"], ch["accent"]
    if "cape" in ex and facing != "down":
        rect(3, 13, 12, 26, shade(acc if ch["key"] != "selene" else top, 0.8))
    if "backpack" in ex and facing in ("up", "left"):
        rect(5 if facing == "up" else 9, 13, 10 if facing == "up" else 12, 20, shade(acc, 0.7))
    # legs (walk: one leg forward)
    ll = 1 if step == 1 else 0
    rl = 1 if step == 2 else 0
    legc = skin if ch["bottom_style"] in ("shorts", "skirt") else bot
    if facing == "left":
        rect(6 - ll, 26, 7 - ll, 29, legc)
        rect(8 + rl, 26, 9 + rl, 29, shade(legc, 0.85))
        rect(5 - ll, 30, 7 - ll, 31, shoe)
        rect(8 + rl, 30, 10 + rl, 31, shade(shoe, 0.85))
    else:
        rect(5, 26 - ll, 7, 29 - ll, legc)
        rect(8, 26 - rl, 10, 29 - rl, legc)
        rect(5, 30 - ll, 7, 31, shoe)
        rect(8, 30 - rl, 10, 31, shoe)
    # bottom and body
    if ch["bottom_style"] == "robe":
        rect(4, 20, 11, 29, bot)
    elif ch["bottom_style"] == "skirt":
        rect(4, 20, 11, 25, bot)
    else:
        rect(5, 20, 10, 25 if ch["bottom_style"] == "shorts" else 28, bot)
    rect(4, 13, 11, 20, top)
    armc = top if "coat" in ex else skin
    if facing == "left":
        rect(6, 14, 7, 19, armc)
    else:
        rect(3, 14, 3, 19, armc)
        rect(12, 14, 12, 19, armc)
    if "coat" in ex and ch["key"] == "professor":
        rect(4, 13, 5, 24, C("f5f5f0"))
        rect(10, 13, 11, 24, C("f5f5f0"))
    if "apron" in ex and facing != "up":
        rect(5, 16, 10, 26, C("8a5a30"))
    if "scarf" in ex:
        rect(4, 12, 11, 13, acc)
    if "pearls" in ex and facing == "down":
        rect(6, 14, 9, 14, acc)
    if "lantern" in ex and facing != "up":
        rect(12 if facing == "down" else 3, 18, 13 if facing == "down" else 4, 21, acc)
    # head (big, Pokemon-style proportions)
    rect(3, 4, 12, 12, skin)
    rect(4, 13, 11, 13, skin)
    if "beard" in ex and facing != "up":
        rect(4 if facing == "down" else 3, 10, 11 if facing == "down" else 7, 12, hair)
    hs = ch["hair_style"]
    rect(3, 1, 12, 5, hair)
    if facing == "up":
        rect(3, 1, 12, 12, hair)
    elif facing == "left":
        rect(7, 1, 13, 10, hair)
    else:
        rect(2, 3, 3, 10, hair)
        rect(12, 3, 13, 10, hair)
        rect(5, 5, 6, 6, hair)
        rect(9, 5, 10, 6, hair)
    if hs == "long":
        rect(3, 5, 4 if facing != "up" else 12, 16, hair)
        if facing != "left":
            rect(11, 5, 12, 16, hair)
    elif hs == "spiky":
        for x in (4, 7, 10):
            rect(x, 1, x + 1, 1, hair)
    elif hs == "bun":
        rect(6, 0, 9, 2, hair)
    elif hs == "tied" and facing != "down":
        rect(11 if facing == "up" else 12, 5, 13, 13, hair)
    # face
    if facing == "down":
        rect(5, 7, 6, 10, C("f5f5f5"), flat=True)
        rect(9, 7, 10, 10, C("f5f5f5"), flat=True)
        rect(5, 8, 5, 10, C("1a1a2a"), flat=True)
        rect(10, 8, 10, 10, C("1a1a2a"), flat=True)
        rect(7, 11, 8, 11, shade(skin, 0.8), flat=True)
    elif facing == "left":
        rect(3, 7, 4, 10, C("f5f5f5"), flat=True)
        rect(3, 8, 3, 10, C("1a1a2a"), flat=True)
    if "mask" in ex and facing != "up":
        rect(4, 9, 11 if facing == "down" else 7, 12, C("2a2a2a"))
    if "goggles" in ex:
        rect(4, 3, 11, 4, acc)
    # headwear
    if "cap" in ex:
        rect(4, 1, 11, 4, acc)
        if facing == "down":
            rect(4, 5, 11, 5, shade(acc, 0.8))
        elif facing == "left":
            rect(1, 4, 5, 4, shade(acc, 0.8))
    if "strawhat" in ex:
        rect(1, 3, 14, 4, C("e8c870"))
        rect(4, 0, 11, 3, C("e8c870"))
        rect(4, 2, 11, 2, acc)
    if "headband" in ex:
        rect(4, 4, 11, 4, acc)
    if "helmet" in ex:
        col = C("ffd23f") if ch["key"] == "sandro" else (C("e8dcc0") if ch["key"] == "rocco" else C("8a8a8a"))
        rect(3, 0, 12, 4, col)
        if ch["key"] == "draco":
            rect(2, 0, 2, 2, C("f5f5f0"))
            rect(13, 0, 13, 2, C("f5f5f0"))
    if "hood" in ex:
        rect(3, 1, 12, 5, top)
        if facing == "up":
            rect(3, 1, 12, 12, top)
        else:
            rect(3, 5, 3, 12, top)
            rect(12, 5, 12, 12, top)
    if "crown" in ex:
        rect(4, 1, 11, 1, acc, flat=True)
        rect(5, 0, 5, 0, acc, flat=True)
        rect(10, 0, 10, 0, acc, flat=True)
    if "flowers" in ex:
        for x, c in ((4, acc), (7, C("f5f5f0")), (10, acc)):
            rect(x, 1, x + 1, 2, c)
    if "cape" in ex and facing == "down":
        rect(3, 13, 3, 24, shade(acc if ch["key"] != "selene" else top, 0.8))
        rect(12, 13, 12, 24, shade(acc if ch["key"] != "selene" else top, 0.8))
    return P.render()


def overworld_sheet(ch, frames):
    order = [("down", 0), ("up", 0), ("left", 0), ("down", 1), ("down", 2), ("up", 1), ("up", 2), ("left", 1), ("left", 2)]
    sheet = Image.new("RGBA", (16 * frames, 32), (0, 0, 0, 0))
    for i in range(frames):
        sheet.paste(small_figure(ch, *order[i]), (16 * i, 0))
    return to_indexed(sheet)


# ------------------------------------------------------------------ code hooks
def register_palettes():
    """Own palette tag per overworld slot (loaded dynamically by tag)."""
    ev = os.path.join(ROOT, "include", "constants", "event_objects.h")
    gfx = os.path.join(ROOT, "src", "data", "object_events", "object_event_graphics.h")
    mov = os.path.join(ROOT, "src", "event_object_movement.c")
    info = os.path.join(ROOT, "src", "data", "object_events", "object_event_graphics_info.h")
    t_ev, t_gfx, t_mov, t_info = (open(p, encoding="utf-8").read() for p in (ev, gfx, mov, info))
    base = 0x1180
    for i, (key, (_, ow, gname)) in enumerate(SLOTS.items()):
        tag = f"OBJ_EVENT_PAL_TAG_HALUNA_{key.upper()}"
        arr = f"gObjectEventPal_Haluna{key.title()}"
        if tag not in t_ev:
            anchor = "#define OBJ_EVENT_PAL_TAG_NONE"
            t_ev = t_ev.replace(anchor, f"#define {tag:<41} 0x{base + i:X}\n" + anchor, 1)
        if arr not in t_gfx:
            anchor = "const u16 gObjectEventPal_Npc1[]"
            t_gfx = t_gfx.replace(anchor, f'const u16 {arr}[] = INCGFX_U16("graphics/object_events/pics/people/{ow}.png", ".gbapal");\n' + anchor, 1)
        if f"{{{arr}," not in t_mov:
            anchor = "    {gObjectEventPal_Npc1,                  OBJ_EVENT_PAL_TAG_NPC_1},"
            assert anchor in t_mov
            t_mov = t_mov.replace(anchor, f"    {{{arr}, {tag}}},\n" + anchor, 1)
        m = re.search(rf"(const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_{gname} = {{\n.*?\.paletteTag = )(\w+)", t_info, re.S)
        assert m, gname
        t_info = t_info[:m.start(2)] + tag + t_info[m.end(2):]
    for p, t in ((ev, t_ev), (gfx, t_gfx), (mov, t_mov), (info, t_info)):
        with open(p, "w", encoding="utf-8") as f:
            f.write(t)


def read_jasc(path):
    lines = open(path).read().split("\n")[3:19]
    return [tuple(int(v) for v in l.split()[:3]) for l in lines if l.strip()]


def write_jasc(path, cols):
    cols = list(cols)[:16] + [(0, 0, 0)] * (16 - len(cols))
    with open(path, "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n16\n" + "".join(f"{r} {g} {b}\n" for r, g, b in cols))


def to_palette(im, pal):
    """RGBA -> P image using a fixed 16-colour palette (index 0 transparent)."""
    out = Image.new("P", im.size, 0)
    flat = [v for c in pal for v in c]
    out.putpalette(flat + [0] * (768 - len(flat)))
    src, px = im.load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = src[x, y]
            if a:
                px[x, y] = min(range(1, 16), key=lambda i: (pal[i][0] - r) ** 2 + (pal[i][1] - g) ** 2 + (pal[i][2] - b) ** 2)
    return out


def recolour_player():
    """Haluna colours for the player in every sheet; the trainer-card picture becomes the portrait."""
    by_key = {c["key"]: c for c in CHARACTERS}
    for name, key in (("brendan", "player_m"), ("may", "player_f")):
        # the overworld palettes come from tools/haluna_characters/paperdoll.py now
        for pal_path in (f"graphics/trainers/palettes/{name}.pal",):
            p = os.path.join(ROOT, pal_path)
            pal = read_jasc(p)
            for i, h in PLAYER_RECOLOUR[name].items():
                pal[i] = C(h)
            write_jasc(p, pal)
            if "trainers" in pal_path:
                to_palette(portrait(by_key[key]), pal).save(
                    os.path.join(ROOT, "graphics", "trainers", "front_pics", name + ".png"))


def main():
    by_key = {c["key"]: c for c in CHARACTERS}
    # the player's pictures and palettes come from paperdoll.py / battle_pics.py now
    for key, (front, ow, _) in SLOTS.items():
        if key in ("ebbe_m", "ebbe_f", "marina", "grauwal"):      # drawn by ebbe.py
            continue
        if key in ROYALS or key in TOWNSFOLK:                                          # drawn by royals.py / townsfolk.py
            continue
        if key not in by_key:      # builder-only characters (trial captains)
            continue
        ch = by_key[key]
        if front and key not in PAPERDOLL_PICS:
            img = front_pic(ch)
            img.save(os.path.join(ROOT, "graphics", "trainers", "front_pics", front + ".png"))
            if front in PAL_FILES:
                pal = img.getpalette()[:48]
                write_jasc(os.path.join(ROOT, PAL_FILES[front]), [tuple(pal[i:i + 3]) for i in range(0, 48, 3)])
        ow_path = os.path.join(ROOT, "graphics", "object_events", "pics", "people", ow + ".png")
        if key in PAPERDOLL_NPCS or key == "professor":   # builder (paperdoll.py) / marino.py
            continue
        frames = Image.open(ow_path).width // 16
        overworld_sheet(ch, frames).save(ow_path)
    register_palettes()
    print(len(SLOTS), "characters drawn")


if __name__ == "__main__":
    main()
