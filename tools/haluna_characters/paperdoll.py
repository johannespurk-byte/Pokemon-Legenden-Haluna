#!/usr/bin/env python3
"""
Haluna characters built with the character builder ("paper doll") from Pokemon Gangster Outbreak.

Every figure is a head template + an outfit template + own colours:
rows above the neck line come from the head, rows below from the outfit, then the
standard palette roles are recoloured. The parts in tools/haluna_characters/paperdoll_parts/
are the standardised sheets of Gangster Outbreak's tools/paperdoll/generate.py
(18 frames: 9 walking + 9 running, standard palette):

  0 transparent | 1 outline | 2-3 skin | 4-6 hair | 7-8 hat | 9 accent | 10-12 top | 13-14 bottom | 15 white

Outputs:
  - NPC sheets (9 frames) for Jonah, Professor Marino, the Team Ebbe grunts, Marina, Grauwal
    and the island kings / queens
  - the player (Brendan/May slots): walking, running, bike, surf, fishing and field-move sheets
    from the builder; acro bike, underwater, watering and decorating keep their shapes and are
    re-indexed to the new palette
  - docs/haluna_paperdoll.png preview

Run from the repository root:  python3 tools/haluna_characters/paperdoll.py
"""
import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PARTS = os.path.join(os.path.dirname(__file__), "paperdoll_parts")
PEOPLE = os.path.join(ROOT, "graphics", "object_events", "pics", "people")
OBJ_PALS = os.path.join(ROOT, "graphics", "object_events", "palettes")

ROLE_SLOTS = {"skin": (2, 2), "hair": (4, 3), "hat": (7, 2), "accent": (9, 1), "top": (10, 3), "bottom": (13, 2)}


def H(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# name -> head, outfit, colours (base colour per role; shades are derived like in Gangster Outbreak)
CHARACTERS = {
    "player_m": ("calem", "elio", {"hat": H("2fb5b0"), "hair": H("4a3020"), "skin": H("f0b888"),
                                   "top": H("ff8a6a"), "bottom": H("2a4a8a"), "accent": H("ffffff")}),
    "player_f": ("rosa", "selene", {"hat": H("ff7b8a"), "hair": H("5a3424"), "skin": H("f6c49a"),
                                    "top": H("ffd23f"), "bottom": H("2fb5b0"), "accent": H("ffffff")}),
    "rival": ("hilbert", "nate", {"hat": H("f08a24"), "hair": H("e8c060"), "skin": H("f0b888"),
                                  "top": H("1c8a8a"), "bottom": H("c8b48a"), "accent": H("ffffff")}),
    # island professor: straw hat, lab coat over a hibiscus shirt, sand trousers
    "professor": ("calem", "giovanni", {"hat": H("e8c878"), "hair": H("8a7a6a"), "skin": H("e0a07a"),
                                        "top": H("f4f4ee"), "bottom": H("c8a878"), "accent": H("ff6a5a")}),
    # Team Ebbe: low-tide colours, dark petrol like wet mud flats with amber like the dry sand;
    # the grunts wear beanies
    "ebbe_m": ("skull", "rocket_m", {"hat": H("2e3a46"), "hair": H("3a3030"), "skin": H("d89a70"),
                                     "top": H("2c4a56"), "bottom": H("1c2630"), "accent": H("e8a838")}),
    "ebbe_f": ("skull", "rocket_f", {"hat": H("2e3a46"), "hair": H("3a3a44"), "skin": H("f0b890"),
                                     "top": H("2c4a56"), "bottom": H("1c2630"), "accent": H("e8a838")}),
    "marina": ("galactic_b", "archer", {"hair": H("3cb4a0"), "skin": H("f0c0a0"),
                                        "top": H("2c4a56"), "bottom": H("1c2630"), "accent": H("e8a838")}),
    "grauwal": ("archie", "archer", {"hat": H("1e2a34"), "hair": H("b0b4b8"), "skin": H("c88a60"),
                                     "top": H("2a3e4c"), "bottom": H("182028"), "accent": H("e8b040")}),
    # island queens and kings (grand trials)
    "koralia": ("dawn", "serena", {"hat": H("f4f0e4"), "hair": H("e8645a"), "skin": H("d89a70"),
                                   "top": H("2aa8c8"), "bottom": H("1a4f8a"), "accent": H("ff8a7a")}),
    "sandro": ("hilbert", "lucas", {"hat": H("c89a50"), "hair": H("3a2a20"), "skin": H("c88a60"), "top": H("a8743c"), "bottom": H("4a3a2a"), "accent": H("e8c040")}),
    "helios": ("guzma", "magma_oras", {"hat": H("e84020"), "hair": H("d83a1a"), "skin": H("d89a70"), "top": H("e86a20"), "bottom": H("3a2a2a"), "accent": H("ffd040")}),
    "falko": ("calem", "hilbert", {"hat": H("f4f4f0"), "hair": H("e8e8f0"), "skin": H("f0b888"), "top": H("4aa0e0"), "bottom": H("2a4a8a"), "accent": H("ffffff")}),
    "flora": ("hilda", "leaf", {"hat": H("f0d060"), "hair": H("3a7a3a"), "skin": H("e8b088"), "top": H("58a848"), "bottom": H("2a5a2a"), "accent": H("f070a0")}),
    "rocco": ("maxie", "cyrus", {"hat": H("808890"), "hair": H("5a5a60"), "skin": H("c89070"), "top": H("7a7066"), "bottom": H("3a3634"), "accent": H("d0a040")}),
    "selene": ("hilda", "hilda", {"hat": H("7a4ab0"), "hair": H("2a2050"), "skin": H("f0c0a0"), "top": H("8a5ac8"), "bottom": H("2a2050"), "accent": H("f0d060")}),
    "perla": ("leaf", "dawn", {"hat": H("ffffff"), "hair": H("f4c8e0"), "skin": H("f6c8a8"), "top": H("f890c0"), "bottom": H("fbe8f0"), "accent": H("ffffff")}),
    # Gipfelliga: Top Vier and champion
    "nox": ("guzma", "piers", {"hat": H("2a2a34"), "hair": H("e8e8f0"), "skin": H("c8a080"), "top": H("34303c"), "bottom": H("1a1a22"), "accent": H("c83040")}),
    "mara": ("yell_f", "magma_f", {"hat": H("5a3a7a"), "hair": H("8a6ab8"), "skin": H("e8d8e8"), "top": H("3a2a4a"), "bottom": H("2a1a3a"), "accent": H("70e0c0")}),
    "borea": ("leaf", "rosa", {"hat": H("e8f4ff"), "hair": H("a8d8f0"), "skin": H("f4dcd0"), "top": H("f4f8ff"), "bottom": H("6ab0e0"), "accent": H("40a0d0")}),
    "draco": ("lysandre", "maxie", {"hat": H("2a5a4a"), "hair": H("6a2a8a"), "skin": H("d8a078"), "top": H("2a6a5a"), "bottom": H("20302a"), "accent": H("e0b030")}),
    "aurelia": ("gloria", "gloria", {"hat": H("f8f4e8"), "hair": H("7a4a30"), "skin": H("e8b088"), "top": H("f8f4e8"), "bottom": H("2fb5b0"), "accent": H("e8c040")}),
    # trial captains (overworld only)
    "marlin": ("victor", "elio", {"hat": H("2a8ac8"), "hair": H("2a2a3a"), "skin": H("c88a60"), "top": H("8ad8f0"), "bottom": H("1a4a7a"), "accent": H("ffffff")}),
    "baldur": ("nate", "hilbert", {"hat": H("8a5a2a"), "hair": H("2a1a10"), "skin": H("b07850"), "top": H("c8904a"), "bottom": H("5a4030"), "accent": H("8a5a2a")}),
    "kiana": ("hilda", "selene", {"hat": H("ffd040"), "hair": H("d83020"), "skin": H("d89a70"), "top": H("ff8a40"), "bottom": H("5a2a2a"), "accent": H("ffffff")}),
    "auro": ("lucas", "nate", {"hat": H("f4f4f0"), "hair": H("d8c070"), "skin": H("f0b888"), "top": H("70c0f0"), "bottom": H("f4f4f0"), "accent": H("2a6ab0")}),
    "maile": ("rosa", "gloria", {"hat": H("f070a0"), "hair": H("2a6a3a"), "skin": H("c88a60"), "top": H("a8e070"), "bottom": H("3a7a3a"), "accent": H("ffffff")}),
    "koa": ("calem", "victor", {"hat": H("e0b030"), "hair": H("3a3a3a"), "skin": H("b07850"), "top": H("b0a090"), "bottom": H("4a4440"), "accent": H("d0a040")}),
    "noa": ("serena", "hilda", {"hat": H("f0a0d0"), "hair": H("b070e0"), "skin": H("f4d0b8"), "top": H("d090f0"), "bottom": H("4a2a6a"), "accent": H("ffffff")}),
    "lani": ("dawn", "leaf", {"hat": H("ffffff"), "hair": H("f8b0c8"), "skin": H("d89a70"), "top": H("fff0f8"), "bottom": H("f080b0"), "accent": H("ffd0e0")}),
    # Pokemon Center and Mart staff
    "nurse": ("serena", "leaf", {"hat": H("f8f8f0"), "hair": H("f490b8"), "skin": H("f6c49a"),
                                 "top": H("f8f8f0"), "bottom": H("f4a0c0"), "accent": H("f05090")}),
    "clerk": ("calem", "elio", {"hat": H("e8c070"), "hair": H("3a2a20"), "skin": H("c88a60"),
                                "top": H("2fb5b0"), "bottom": H("f0e8d0"), "accent": H("ffffff")}),
    "barista": ("hilda", "rosa", {"hat": H("e85a48"), "hair": H("6a3a2a"), "skin": H("f0b888"),
                                  "top": H("f4f0e4"), "bottom": H("6a4a34"), "accent": H("2fb5b0")}),
    "vendor": ("victor", "hilbert", {"hat": H("e8c070"), "hair": H("2a2a2a"), "skin": H("b07850"),
                                     "top": H("ff8a6a"), "bottom": H("c8b48a"), "accent": H("ffd040")}),
}

# target sheets of the NPCs (9 frames, 16x32)
NPC_SHEETS = {
    "rival": "wally",
    "koralia": "gym_leaders/roxanne",
    "sandro": "gym_leaders/brawly",
    "helios": "gym_leaders/flannery",
    "falko": "gym_leaders/winona",
    "flora": "gym_leaders/wattson",
    "rocco": "gym_leaders/norman",
    "selene": "gym_leaders/tate",
    "perla": "gym_leaders/juan",
    "nox": "elite_four/sidney",
    "mara": "elite_four/phoebe",
    "borea": "elite_four/glacia",
    "draco": "elite_four/drake",
    "aurelia": "wallace",
    "marlin": "frontier_brains/tucker",
    "baldur": "frontier_brains/brandon",
    "kiana": "frontier_brains/anabel",
    "auro": "frontier_brains/spenser",
    "maile": "frontier_brains/greta",
    "koa": "frontier_brains/noland",
    "noa": "frontier_brains/lucy",
    "lani": "scott",
    "nurse": "nurse",
    "clerk": "mart_employee",
    "barista": "haluna_barista",
    "vendor": "haluna_vendor",
}
# sheets whose graphics info only uses the three standing frames (all others: 9 frames)
NPC_FRAMES = {"gym_leaders/" + n: 3 for n in ("roxanne", "brawly", "flannery", "winona", "wattson", "tate")}
NPC_FRAMES.update({"elite_four/" + n: 3 for n in ("sidney", "phoebe", "glacia", "drake")})

# the player: builder states (from the head template) -> Emerald sheet name
STATE_SHEETS = [("bike", "mach_bike"), ("surf", "surfing"), ("fish", "fishing"), ("fieldmove", "field_move")]
KEEP_SHEETS = ["acro_bike", "underwater", "watering", "decorating"]
# old Brendan/May palette index -> standard slot (for the sheets that keep their shapes)
OLD_TO_STD = {
    "brendan": {15: 1, 1: 2, 2: 2, 3: 3, 4: 6, 5: 10, 6: 11, 7: 11, 8: 12, 9: 7, 10: 9, 11: 8, 12: 13, 13: 14, 14: 15},
    "may": {15: 1, 1: 2, 2: 2, 3: 3, 4: 6, 5: 13, 6: 14, 7: 4, 8: 6, 9: 7, 10: 9, 11: 8, 12: 10, 13: 12, 14: 15},
}


def shades(c, n):
    """same shade steps as ApplyColorPreset() in Gangster Outbreak's src/player_custom.c"""
    out = []
    for s in ([35, 0, -40] if n == 3 else [0, -35] if n == 2 else [0]):
        if s > 0:
            out.append(tuple(v + (255 - v) * s // 100 for v in c))
        else:
            out.append(tuple(v * (100 + s) // 100 for v in c))
    return out


def load_part(name):
    im = Image.open(os.path.join(PARTS, name + ".png"))
    pal = im.getpalette()[:48]
    return im, [tuple(pal[i:i + 3]) for i in range(0, 48, 3)]


INFO = json.load(open(os.path.join(PARTS, "parts.json")))


def compose(key):
    head, outfit, colours = CHARACTERS[key]
    him, hpal = load_part(head)
    bim, bpal = load_part(outfit)
    necks = INFO[outfit]["neck"]
    # head colours (outline, skin, hair, hat, white) from the head, the rest from the outfit
    pal = [hpal[i] if (i in (1, 15) or 2 <= i < 9) else bpal[i] for i in range(16)]
    for role, c in colours.items():
        first, n = ROLE_SLOTS[role]
        for k, v in enumerate(shades(c, n)):
            pal[first + k] = v
    pal[0] = (115, 197, 164)
    frames = []
    for k in range(18):
        f = bim.crop((k * 16, 0, k * 16 + 16, 32))
        h = him.crop((k * 16, 0, k * 16 + 16, 32))
        fp, hp = f.load(), h.load()
        for y in range(necks[k]):
            for x in range(16):
                fp[x, y] = hp[x, y]
        frames.append(f)
    return frames, pal


def bow(frame):
    """the nurse's bow: the upper body moves two pixels down"""
    f = frame.copy()
    src, dst = frame.load(), f.load()
    for y in range(31, -1, -1):
        for x in range(16):
            if y < 22:
                dst[x, y] = src[x, y - 2] if y >= 2 else 0
    return f


def save_sheet(frames, pal, path):
    w = sum(f.width for f in frames)
    sheet = Image.new("P", (w, 32), 0)
    sheet.putpalette([v for c in pal for v in c] + [0] * (768 - 48))
    x = 0
    for f in frames:
        sheet.paste(f, (x, 0))
        x += f.width
    sheet.save(path)


def write_jasc(path, cols):
    with open(path, "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n16\n" + "".join(f"{r} {g} {b}\n" for r, g, b in cols))


def reflection(pal):
    """water reflection: colours blended towards the sea blue"""
    sea = (74, 115, 172)
    return [pal[0]] + [tuple((a * 5 + b * 3) // 8 for a, b in zip(c, sea)) for c in pal[1:]]


def build_player(key, slot):
    frames, pal = compose(key)
    d = os.path.join(PEOPLE, slot)
    save_sheet(frames[:9], pal, os.path.join(d, "walking.png"))
    save_sheet(frames[9:], pal, os.path.join(d, "running.png"))
    head = CHARACTERS[key][0]
    state_head = INFO[head]["stateHead"]
    for short, sheet in STATE_SHEETS:
        im = Image.open(os.path.join(PARTS, "states", f"{state_head}_{short}.png"))
        im2 = im.copy()
        im2.putpalette([v for c in pal for v in c] + [0] * (768 - 48))
        im2.save(os.path.join(d, sheet + ".png"))
    for sheet in KEEP_SHEETS:
        p = os.path.join(d, sheet + ".png")
        im = Image.open(os.path.join(PARTS, "emerald_player", slot, sheet + ".png"))   # untouched Emerald sheet
        px = im.load()
        out = Image.new("P", im.size, 0)
        op = out.load()
        for y in range(im.height):
            for x in range(im.width):
                v = px[x, y]
                if v:
                    op[x, y] = OLD_TO_STD[slot].get(v, 1)
        out.putpalette([v for c in pal for v in c] + [0] * (768 - 48))
        out.save(p)
    write_jasc(os.path.join(OBJ_PALS, slot + ".pal"), pal)
    write_jasc(os.path.join(OBJ_PALS, slot + "_reflection.pal"), reflection(pal))
    return frames, pal


def main():
    preview = []
    for key, slot in (("player_m", "brendan"), ("player_f", "may")):
        frames, pal = build_player(key, slot)
        preview.append((key, frames, pal))
    for key, sheet in NPC_SHEETS.items():
        frames, pal = compose(key)
        out = frames[:NPC_FRAMES.get(sheet, 9)]
        if sheet == "nurse":    # down, up, left + the bow when she heals your team
            out = frames[:3] + [bow(frames[0])]
        save_sheet(out, pal, os.path.join(PEOPLE, sheet + ".png"))
        preview.append((key, frames, pal))
    # preview: front, side, back of every character, 4x
    names = {"player_m": "Spieler", "player_f": "Spielerin", "rival": "Jonah", "professor": "Marino",
             "ebbe_m": "Ebbe-Ruepel", "ebbe_f": "Ebbe-Ruepelin", "marina": "Marina", "grauwal": "Grauwal",
             "koralia": "Koralia", "sandro": "Sandro", "helios": "Helios", "falko": "Falko", "flora": "Flora",
             "rocco": "Rocco", "selene": "Selene", "perla": "Perla", "nox": "Nox", "mara": "Mara",
             "borea": "Borea", "draco": "Draco", "aurelia": "Aurelia",
             "marlin": "Marlin", "baldur": "Baldur", "kiana": "Kiana", "auro": "Auro", "maile": "Maile", "koa": "Koa", "noa": "Noa", "lani": "Lani",
             "nurse": "Schwester", "clerk": "Verkaeufer", "barista": "Barista", "vendor": "Haendler"}
    cell = 3 * 16 * 4 + 16
    rows = (len(preview) + 3) // 4
    sheet = Image.new("RGB", (cell * 4, rows * (32 * 4 + 24)), (34, 40, 52))
    d = ImageDraw.Draw(sheet)
    for i, (key, frames, pal) in enumerate(preview):
        ox, oy = (i % 4) * cell + 8, (i // 4) * (32 * 4 + 24) + 4
        for j, fi in enumerate((0, 2, 1)):
            f = frames[fi].copy()
            f.putpalette([v for c in pal for v in c] + [0] * (768 - 48))
            rgba = f.convert("RGBA")
            px = rgba.load()
            src = frames[fi].load()
            for y in range(32):
                for x in range(16):
                    if not src[x, y]:
                        px[x, y] = (0, 0, 0, 0)
            big = rgba.resize((64, 128), Image.NEAREST)
            sheet.paste(big, (ox + j * 64, oy), big)
        d.text((ox, oy + 130), names[key], fill=(240, 240, 240))
    sheet.save(os.path.join(ROOT, "docs", "haluna_paperdoll.png"))
    print("built", len(preview), "characters")


if __name__ == "__main__":
    main()
