#!/usr/bin/env python3
"""
Haluna island colours for the battle pictures of the ordinary trainer classes (swimmers, hikers,
campers, ...), matching the island palettes of the overworld people (npc_colors.py).

Every front pic has its own 16-colour palette inside the PNG. Each clothing colour is moved by hue:
blue -> lagoon turquoise, pink -> hibiscus coral, khaki/olive -> sand, yellow -> mango,
red -> hibiscus red, green -> palm green, purple -> plumeria pink, lavender -> shell white.
Lightness stays, so shading keeps working. Skin gets a light tan; greys, black, white and dark
hair browns stay. The story characters have their own pictures and are not touched.

The untouched pictures are kept in tools/haluna_characters/original_front_pics/ the first time;
later runs start from those, so re-running is safe.
Run from the repository root:  python3 tools/haluna_characters/trainer_colors.py
"""
import colorsys
import os
import shutil

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PICS = os.path.join(ROOT, "graphics", "trainers", "front_pics")
ORIG = os.path.join(os.path.dirname(__file__), "original_front_pics")

CLASSES = [
    "swimmer_m", "swimmer_f", "hiker", "picnicker", "cooltrainer_f", "cooltrainer_m", "hex_maniac",
    "camper", "ruin_maniac", "fisherman", "psychic_m", "psychic_f", "kindler", "beauty",
    "dragon_tamer", "bird_keeper", "parasol_lady", "pokemon_ranger_m", "pokemon_ranger_f", "lass",
    "bug_catcher", "bug_maniac", "youngster", "sailor", "tuber_f", "tuber_m", "expert_m", "expert_f",
    "ninja_boy", "aroma_lady", "black_belt", "pokemon_breeder_f", "pokemon_breeder_m", "gentleman",
    "swimming_triathlete_m", "swimming_triathlete_f", "battle_girl", "guitarist", "twins",
]

TURQUOISE, OCEAN, CORAL, HIBISCUS, SAND, MANGO, PALM, PLUMERIA = 176, 196, 8, 352, 38, 36, 145, 326


def new_hue(h, l, s):
    """target hue (deg) and saturation factor for a clothing colour, or None to keep it"""
    if s < 0.12:
        return None                                   # greys, white, black
    if 190 <= h < 250:
        return (TURQUOISE if l > 0.35 else OCEAN, 1.05)   # blues -> lagoon, dark blue -> ocean
    if 250 <= h < 300:
        if s > 0.25 or l < 0.6:
            return (PLUMERIA if s > 0.3 else 285, 1.0 if s > 0.3 else 1.4)   # purple -> plumeria, dull purple -> orchid
        return (40, 0.25)                                # light lavender -> shell white
    if 300 <= h < 340:
        if s < 0.4:
            return (295, 1.4)                          # dull mauve robes -> orchid
        return (CORAL if l > 0.55 else HIBISCUS, 1.0)    # pink / magenta
    if h >= 340 or h < 6:
        return (HIBISCUS, 1.0)                         # reds
    if 45 <= h < 70:
        return (SAND, 1.0) if s < 0.55 else (MANGO, 1.05)   # khaki -> sand, yellow -> mango
    if 70 <= h < 170:
        return (PALM, 1.0)                             # greens -> palm green
    if 170 <= h < 190:
        return None                                    # already turquoise
    return None                                        # oranges, browns, skin


def is_skin(h, l, s):
    return 8 <= h < 40 and l > 0.55 and s > 0.35


def tan(c):
    r, g, b = c
    return (max(0, int(r * 0.97)), max(0, int(g * 0.92)), max(0, int(b * 0.86)))


def recolour(c, keep_index0):
    if keep_index0:
        return c
    r, g, b = (v / 255 for v in c)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    h *= 360
    if is_skin(h, l, s):
        return tan(c)
    t = new_hue(h, l, s)
    if t is None:
        return c
    nh, sf = t
    r, g, b = colorsys.hls_to_rgb(nh / 360, l, min(1.0, s * sf))
    return tuple(int(round(v * 255)) for v in (r, g, b))


# ---------------------------------------------------------------- island details
# A flower lei hanging under the chin: (left x, right x, y of the ends), placed by hand on the 64x64
# pictures. It dips in the middle and is two pixels thick, white and a blossom colour of the picture.
LEIS = {
    "swimmer_m": [(26, 38, 30)], "swimmer_f": [(23, 31, 21)], "hiker": [(22, 42, 26)],
    "picnicker": [(28, 37, 29)], "cooltrainer_f": [(29, 37, 19)], "cooltrainer_m": [(23, 32, 22)],
    "hex_maniac": [(28, 40, 25)], "camper": [(27, 37, 31)], "fisherman": [(42, 55, 26)],
    "psychic_m": [(36, 46, 25)], "psychic_f": [(28, 39, 26)], "kindler": [(24, 37, 26)],
    "beauty": [(29, 38, 24)], "dragon_tamer": [(26, 36, 19)], "bird_keeper": [(32, 44, 24)],
    "parasol_lady": [(34, 43, 24)], "pokemon_ranger_m": [(26, 38, 22)], "pokemon_ranger_f": [(31, 41, 19)],
    "lass": [(33, 43, 23)], "bug_catcher": [(22, 32, 27)], "bug_maniac": [(29, 41, 22)],
    "youngster": [(28, 38, 31)], "sailor": [(30, 46, 22)], "expert_m": [(29, 41, 27)],
    "expert_f": [(26, 40, 33)], "aroma_lady": [(29, 38, 24)], "black_belt": [(22, 32, 23)],
    "pokemon_breeder_f": [(30, 39, 24)], "pokemon_breeder_m": [(29, 39, 24)], "gentleman": [(30, 40, 25)],
    "swimming_triathlete_m": [(31, 39, 22)], "swimming_triathlete_f": [(27, 36, 20)],
    "battle_girl": [(26, 33, 20)], "guitarist": [(27, 38, 22)], "twins": [(17, 26, 25), (42, 51, 25)],
}


def hls(c):
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    return h * 360, l, s


def blossom_colours(cols):
    white = max(range(1, 16), key=lambda i: sum(cols[i]))
    warm = [i for i in range(1, 16) if hls(cols[i])[2] > 0.45 and 0.4 < hls(cols[i])[1] < 0.8
            and (hls(cols[i])[0] >= 320 or hls(cols[i])[0] < 55)]
    other = [i for i in range(1, 16) if hls(cols[i])[2] > 0.45 and 0.4 < hls(cols[i])[1] < 0.8]
    pick = (warm or other or [white])
    pick.sort(key=lambda i: -hls(cols[i])[2])
    return white, pick[0]


def detail(im, cols, name):
    px = im.load()
    white, blossom = blossom_colours(cols)
    for x0, x1, y0 in LEIS.get(name, []):
        mid, half = (x0 + x1) / 2, max(1, (x1 - x0) / 2)
        for x in range(x0, x1 + 1):
            dip = round(3 * (1 - ((x - mid) / half) ** 2))
            for t in (0, 1):
                y = y0 + dip + t
                if 0 <= y < 64 and px[x, y] != 0:
                    px[x, y] = white if (x // 2) % 2 else blossom


def main():
    os.makedirs(ORIG, exist_ok=True)
    done = 0
    for name in CLASSES:
        path = os.path.join(PICS, name + ".png")
        if not os.path.exists(path):
            print("trainer colours: no", name)
            continue
        orig = os.path.join(ORIG, name + ".png")
        if not os.path.exists(orig):
            shutil.copy(path, orig)
        im = Image.open(orig)
        assert im.mode == "P", name
        pal = im.getpalette()[:48]
        cols = [tuple(pal[i:i + 3]) for i in range(0, 48, 3)]
        new = [recolour(c, i == 0) for i, c in enumerate(cols)]
        out = im.copy()
        flat = [v for c in new for v in c]
        out.putpalette(flat + im.getpalette()[48:])
        detail(out, new, name)
        out.save(path)
        done += 1
    print(f"trainer colours: {done} battle pictures in island colours")


if __name__ == "__main__":
    main()
