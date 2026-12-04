#!/usr/bin/env python3
"""
Battle pictures for the characters of tools/haluna_characters/paperdoll.py.

Each figure uses the trainer pic of a builder template and is recoloured with the same
colours as its overworld sprite. The colour role of every palette entry
(skin / hair / hat / top / bottom + shade) comes from Gangster Outbreak's character builder
(paperdoll_parts/pics/pics.json, frontRoles/backRoles), so the recolouring matches the
builder exactly: role = value >> 2 (1 skin, 2 hair, 3 hat, 4 top, 5 bottom), shade = value & 3.

Writes the front pics (and the player's back pics, 5 frames) into the Hoenn slots that the
Haluna characters use, and docs/haluna_battle_pics.png.

Run from the repository root:  python3 tools/haluna_characters/battle_pics.py
"""
import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from paperdoll import CHARACTERS, shades  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PICS = os.path.join(os.path.dirname(__file__), "paperdoll_parts", "pics")
ROLES = json.load(open(os.path.join(PICS, "pics.json")))
ROLE_NAMES = {1: ("skin", 2), 2: ("hair", 3), 3: ("hat", 2), 4: ("top", 3), 5: ("bottom", 2)}

# character -> (template whose roles are used, front pic file, own .pal file or None)
FRONT = {
    "player_m": ("elio", "elio.png", None),
    "player_f": ("selene", "selene.png", None),
    "rival": ("nate", "nate.png", None),
    "ebbe_m": ("rocket_m", "rocket_grunt_m_frlg.png", "rocket_grunt_m_frlg.pal"),
    "ebbe_f": ("rocket_f", "rocket_grunt_f_frlg.png", "rocket_grunt_f_frlg.pal"),
    "marina": ("aqua_f", "aqua_grunt_f.png", None),
    "grauwal": ("giovanni", "leader_giovanni_frlg.png", "leader_giovanni_frlg.pal"),
    "professor": ("giovanni", "leader_giovanni_frlg.png", "leader_giovanni_frlg.pal"),
    "koralia": ("serena", "serena.png", None),
    "sandro": ("lucas", "lucas.png", None),
    "helios": ("magma_oras", "magma_grunt_m.png", None),
    "falko": ("hilbert", "hilbert.png", None),
    "flora": ("leaf", "leaf.png", None),
    "rocco": ("cyrus", "cyrus.png", None),
    "selene": ("hilda", "hilda.png", None),
    "perla": ("dawn", "dawn.png", None),
    "nox": ("piers", "piers.png", None),
    "mara": ("magma_f", "magma_grunt_f.png", None),
    "borea": ("rosa", "rosa.png", None),
    "draco": ("maxie", "magma_leader_maxie.png", None),
    "aurelia": ("gloria", "gloria.png", None),
}
BACK = {
    "player_m": ("elio", "elio_back.png"),
    "player_f": ("selene", "selene_back.png"),
}
# where the pictures go: front pic file, separate palette file (or None = palette in the png)
TARGET_FRONT = {
    "player_m": ("brendan", "graphics/trainers/palettes/brendan.pal"),
    "player_f": ("may", "graphics/trainers/palettes/may.pal"),
    "rival": ("brendan_rs", "graphics/trainers/palettes/brendan_rs.pal"),
    "ebbe_m": ("aqua_grunt_m", None),
    "ebbe_f": ("aqua_grunt_f", None),
    "marina": ("aqua_admin_f", None),
    "grauwal": ("aqua_leader_archie", None),
    "professor": ("graphics/birch_speech/birch.png", None),   # the new-game speech picture
    "koralia": ("leader_roxanne", None),
    "sandro": ("leader_brawly", None),
    "helios": ("leader_flannery", None),
    "falko": ("leader_winona", None),
    "flora": ("leader_wattson", None),
    "rocco": ("leader_norman", None),
    "selene": ("leader_tate_and_liza", None),
    "perla": ("leader_juan", None),
    "nox": ("elite_four_sidney", None),
    "mara": ("elite_four_phoebe", None),
    "borea": ("elite_four_glacia", None),
    "draco": ("elite_four_drake", None),
    "aurelia": ("champion_wallace", None),
}
TARGET_BACK = {"player_m": "brendan", "player_f": "may"}
# hand fixes: palette index -> role value (role << 2 | shade)
ROLE_FIX = {
    "elio": {4: 3 << 2, 2: (3 << 2) | 1},                         # cap
    "rocket_m": {8: (4 << 2) | 2, 9: (4 << 2) | 1, 10: 4 << 2},   # no Rocket logo on the jacket
    "rocket_f": {8: (4 << 2) | 2},
    "giovanni": {9: (2 << 2) | 1},                                 # hair
}


def read_jasc(path):
    v = list(map(int, open(path).read().split()[3:3 + 48]))
    return [tuple(v[i:i + 3]) for i in range(0, 48, 3)]


def write_jasc(path, cols):
    with open(path, "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n16\n" + "".join(f"{r} {g} {b}\n" for r, g, b in cols))


def load_pic(name, pal_file):
    im = Image.open(os.path.join(PICS, name))
    if pal_file:
        pal = read_jasc(os.path.join(PICS, pal_file))
    else:
        p = im.getpalette()[:48]
        pal = [tuple(p[i:i + 3]) for i in range(0, 48, 3)]
    return im, pal


def recolour(pal, roles, colours):
    out = list(pal)
    for i, r in enumerate(roles):
        if not r:
            continue
        role, n = ROLE_NAMES[r >> 2]
        if role in colours:
            out[i] = shades(colours[role], n)[min(n - 1, r & 3)]
    return out


def with_palette(im, pal):
    out = im.copy()
    out.putpalette([v for c in pal for v in c] + [0] * (768 - 48))
    return out


def build(key, template=None):
    colours = CHARACTERS[key][2]
    tpl, fname, palf = FRONT[key] if template is None else template
    im, pal = load_pic(fname, palf)
    roles = list(ROLES[tpl]["frontRoles"])
    for i, r in ROLE_FIX.get(tpl, {}).items():
        roles[i] = r
    front = with_palette(im, recolour(pal, roles, colours))
    back = None
    if key in BACK:
        btpl, bname = BACK[key]
        bim, bpal = load_pic(bname, None)
        back = with_palette(bim, recolour(bpal, ROLES[btpl]["backRoles"], colours))
    return front, back


def rgba(im):
    out = im.convert("RGBA")
    px, src = out.load(), im.load()
    for y in range(im.height):
        for x in range(im.width):
            if not src[x, y]:
                px[x, y] = (0, 0, 0, 0)
    return out


def main():
    preview = []
    for key in FRONT:
        front, back = build(key)
        name, palpath = TARGET_FRONT[key]
        dst = (os.path.join(ROOT, name) if "/" in name
               else os.path.join(ROOT, "graphics", "trainers", "front_pics", name + ".png"))
        if "/" in name:   # direct sprite graphics: 16-colour palette in the png
            front.save(dst, bits=4)
        elif palpath:
            front.save(dst)
            pal = front.getpalette()[:48]
            write_jasc(os.path.join(ROOT, palpath), [tuple(pal[i:i + 3]) for i in range(0, 48, 3)])
        elif not "/" in name:
            front.save(dst)
        if back is not None:
            back.save(os.path.join(ROOT, "graphics", "trainers", "back_pics", TARGET_BACK[key] + ".png"))
        preview.append((key, front, back))
    names = {"player_m": "Spieler", "player_f": "Spielerin", "rival": "Jonah", "ebbe_m": "Ebbe-Ruepel",
             "ebbe_f": "Ebbe-Ruepelin", "marina": "Marina", "grauwal": "Grauwal", "professor": "Marino", "koralia": "Koralia",
             "sandro": "Sandro", "helios": "Helios", "falko": "Falko", "flora": "Flora", "rocco": "Rocco",
             "selene": "Selene", "perla": "Perla", "nox": "Nox", "mara": "Mara", "borea": "Borea",
             "draco": "Draco", "aurelia": "Aurelia"}
    per_row = 8
    rows = (len(preview) + per_row - 1) // per_row
    sheet = Image.new("RGB", (per_row * 136 + 8, rows * (2 * 136 + 24)), (34, 40, 52))
    d = ImageDraw.Draw(sheet)
    for i, (key, front, back) in enumerate(preview):
        x, y = 8 + (i % per_row) * 136, (i // per_row) * (2 * 136 + 24)
        f = rgba(front).resize((128, 128), Image.NEAREST)
        sheet.paste(f, (x, y + 8), f)
        if back is not None:
            b = rgba(back.crop((0, 0, 64, 64))).resize((128, 128), Image.NEAREST)
            sheet.paste(b, (x, y + 140), b)
        d.text((x, y + 274), names[key], fill=(240, 240, 240))
    sheet.save(os.path.join(ROOT, "docs", "haluna_battle_pics.png"))
    print("battle pics:", len(preview))


if __name__ == "__main__":
    main()
