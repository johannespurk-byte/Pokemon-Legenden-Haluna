#!/usr/bin/env python3
"""
Haluna island colour theme for the Pokedex, party menu, bag and PC boxes.

Colours of each listed palette are hue-shifted from their original hue to a theme hue,
keeping brightness and saturation (so shading, stripes and contrast stay intact).
Greys, white, black and text colours are left alone. Only the listed palette rows
are touched, so things like the HP bar or status colours keep their meaning.

The untouched originals are kept in tools/haluna_ui/original/ the first time the
script runs; later runs always start from those, so the script can be re-run safely.

Usage (from the repository root):  python3 tools/haluna_ui/retheme.py
"""
import colorsys
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
from uicommon import p, read_pal, write_pal, gba  # noqa: E402

ORIG = os.path.join(os.path.dirname(__file__), "original")

TURQUOISE = 175   # lagoon
OCEAN = 200       # open sea
CORAL = 12        # coral reef / sunset
SAND = 42         # beach

# file -> (list of hue moves (source hue, +/- range, target hue), palette rows or None for all)
THEME = {
    # Pokedex: sea-blue stripes with lagoon-turquoise panels
    "graphics/pokedex/bg_hoenn.pal": ([(120, 40, OCEAN + 5), (60, 25, TURQUOISE)], None),
    "graphics/pokedex/bg_national.pal": ([(190, 45, TURQUOISE - 5)], None),
    "graphics/pokedex/search_menu.pal": ([(120, 45, OCEAN)], None),
    # Party menu: open sea background, coral buttons (only the rows used by bg.bin)
    "graphics/party_menu/bg.png": ([(60, 30, OCEAN - 10), (260, 35, CORAL)], [0, 1, 2]),
    # Bag: coral stripes, sandy item panel
    "graphics/bag/menu_male.pal": ([(265, 45, CORAL), (40, 20, SAND)], None),
    "graphics/bag/menu_female.pal": ([(330, 40, CORAL - 15), (265, 45, CORAL - 15), (40, 20, SAND)], None),
    # PC boxes: beach sand background, turquoise interface
    "graphics/pokemon_storage/scrolling_bg.pal": ([(0, 30, SAND)], None),
    "graphics/pokemon_storage/scrolling_bg_move_items.pal": ([(0, 30, SAND), (120, 60, TURQUOISE)], None),
    "graphics/pokemon_storage/interface.pal": ([(200, 45, TURQUOISE)], None),
    "graphics/pokemon_storage/box_selection_popup.pal": ([(30, 30, TURQUOISE)], None),
    "graphics/pokemon_storage/display_menu.pal": ([(80, 45, TURQUOISE)], None),
    # Trainer card: lagoon-turquoise card, coral card for the girl, the star ranks become
    # coral (1 star), sand (2), sea blue (3); gold stays gold
    "graphics/trainer_card/green.pal": ([(120, 50, TURQUOISE)], None),
    "graphics/trainer_card/female_bg.pal": ([(330, 45, CORAL), (120, 50, TURQUOISE)], None),
    "graphics/trainer_card/bronze.pal": ([(25, 30, CORAL), (120, 50, TURQUOISE)], None),
    "graphics/trainer_card/copper.pal": ([(15, 30, SAND), (120, 50, TURQUOISE)], None),
    "graphics/trainer_card/silver.pal": ([(200, 60, OCEAN), (120, 50, TURQUOISE)], None),
    # Pokemon Center: lagoon-turquoise walls, coral counter; Mart: sandy floor, sea-blue fittings
    "data/tilesets/secondary/pokemon_center/palettes/06.pal": ([(25, 22, TURQUOISE), (255, 35, CORAL)], None),
    "data/tilesets/secondary/pokemon_center/palettes/07.pal": ([(25, 22, TURQUOISE), (255, 35, CORAL)], None),
    "data/tilesets/secondary/pokemon_center/palettes/08.pal": ([(25, 22, TURQUOISE), (255, 35, CORAL)], None),
    "data/tilesets/secondary/pokemon_center/palettes/09.pal": ([(25, 22, TURQUOISE), (255, 35, CORAL)], None),
    "data/tilesets/secondary/pokemon_center/palettes/10.pal": ([(25, 22, TURQUOISE), (255, 35, CORAL)], None),
    "data/tilesets/secondary/pokemon_center/palettes/11.pal": ([(25, 22, TURQUOISE), (255, 35, CORAL)], None),
    "data/tilesets/secondary/pokemon_center/palettes/12.pal": ([(25, 22, TURQUOISE), (255, 35, CORAL)], None),
    "data/tilesets/secondary/shop/palettes/06.pal": ([(130, 40, TURQUOISE)], None),
    "data/tilesets/secondary/shop/palettes/07.pal": ([(130, 40, TURQUOISE)], None),
    "data/tilesets/secondary/shop/palettes/08.pal": ([(130, 40, TURQUOISE)], None),
    "data/tilesets/secondary/shop/palettes/09.pal": ([(130, 40, TURQUOISE)], None),
    "data/tilesets/secondary/shop/palettes/10.pal": ([(130, 40, TURQUOISE)], None),
    "data/tilesets/secondary/shop/palettes/11.pal": ([(130, 40, TURQUOISE)], None),
    "data/tilesets/secondary/shop/palettes/12.pal": ([(130, 40, TURQUOISE)], None),
}


def shift(colors, moves, rows):
    out = list(colors)
    for i, c in enumerate(colors):
        if rows is not None and i // 16 not in rows:
            continue
        h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
        if s < 0.18 or v < 0.15:
            continue       # greys, white, black: keep (text and outlines)
        deg = h * 360
        for src, rng, dst in moves:
            d = (deg - src + 180) % 360 - 180
            if abs(d) <= rng:
                r, g, b = colorsys.hsv_to_rgb(((dst % 360) + d) % 360 / 360.0, s, v)
                out[i] = gba((round(r * 255), round(g * 255), round(b * 255)))
                break
    return out


def main():
    os.makedirs(ORIG, exist_ok=True)
    for rel, (moves, rows) in THEME.items():
        src = p(rel)
        keep = os.path.join(ORIG, rel.replace("/", "__"))
        if not os.path.exists(keep):
            shutil.copy(src, keep)
        colors = read_pal(keep)
        write_pal(src, shift(colors, moves, rows))
        print("themed", rel)


if __name__ == "__main__":
    main()
