"""Writes the graphics of the Haluna Pokémon to graphics/pokemon/<name>/.

    python3 tools/haluna_mons/draw.py [preview.png]

Front (2 frames), back, palettes, icon (in one of the shared icon palettes), footprint and the
6 overworld frames. Prints the picture sizes and offsets for src/data/pokemon/species_info/haluna_families.h.
"""
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import render, to_image, write_jasc, blank, paste, bbox  # noqa: E402
import mons  # noqa: E402
import mons2  # noqa: E402
import mons3  # noqa: E402
import details  # noqa: E402,F401  (hand-placed details on top of mons2/mons3)
import mons4  # noqa: E402  (third stages)
import mons5  # noqa: E402  (legendary guardians)
import mons6  # noqa: E402  (the four shrine guardians)
import mons7  # noqa: E402  (new evolutions for Pokémon that had none)

ALL = mons.MONS + mons2.MONS2 + mons3.MONS3 + mons4.MONS4 + mons5.MONS5 + mons6.MONS6 + mons7.MONS7

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GFX = os.path.join(ROOT, 'graphics', 'pokemon')

# Overworld size as a share of the full 32x32 frame. The whole frame made every Haluna
# Pokemon look too big next to the player, so it now grows with the evolution stage.
OW_FIRST, OW_SECOND, OW_THIRD, OW_LEGEND = 0.65, 0.78, 0.9, 0.95


def ow_factor(m):
    if m in mons5.MONS5 + mons6.MONS6:
        return OW_LEGEND
    if m in mons4.MONS4 + mons7.MONS7:
        return OW_THIRD
    if getattr(m, 'battle_scale', 1.0) < 1.0:
        return OW_FIRST
    return OW_SECOND


ICON_PAL = {'Kokolu': 5, 'Palmagon': 5, 'Funkini': 0, 'Magmarok': 0, 'Muschli': 2, 'Korallon': 3}


def read_jasc(path):
    lines = open(path).read().split()
    return [tuple(int(v) for v in lines[3 + i * 3:6 + i * 3]) for i in range(16)]


def nearest(c, pal):
    best, bi = None, 1
    for i, p in enumerate(pal[1:], 1):
        d = (c[0] - p[0]) ** 2 * 3 + (c[1] - p[1]) ** 2 * 4 + (c[2] - p[2]) ** 2 * 2
        if best is None or d < best:
            best, bi = d, i
    return bi


def icon_pal_of(m):
    """The shared icon palette that fits the colours of a Pokémon best."""
    if m.name in ICON_PAL:
        return ICON_PAL[m.name]
    best, bi = None, 0
    for i in range(6):
        ipal = read_jasc(os.path.join(GFX, 'icon_palettes', 'pal%d.pal' % i))
        cost = 0
        for c in m.palette[2:13]:
            p = ipal[nearest(c, ipal)]
            cost += (c[0] - p[0]) ** 2 + (c[1] - p[1]) ** 2 + (c[2] - p[2]) ** 2
        if best is None or cost < best:
            best, bi = cost, i
    return bi


def remap(px, src_pal, dst_pal, outline_idx):
    table = {0: 0}
    for i, c in enumerate(src_pal[1:], 1):
        table[i] = nearest(c, dst_pal)
    table[1] = outline_idx
    return [[table[c] for c in row] for row in px]


def footprint(name):
    """16x16, two colours: a small paw (three toes and a pad), webbed for the water line."""
    fp = Image.new('P', (16, 16), 0)
    fp.putpalette([255, 255, 255, 0, 0, 0] + [0] * 762)
    d = fp.load()
    pads = {'Kokolu': [(3, 3), (7, 2), (11, 3)], 'Palmagon': [(2, 2), (7, 1), (12, 2)],
            'Funkini': [(3, 3), (7, 2), (11, 3)], 'Magmarok': [(2, 3), (7, 2), (12, 3)],
            'Muschli': [(3, 4), (6, 3), (9, 3), (12, 4)], 'Korallon': []}.get(name, [(3, 3), (7, 2), (11, 3)])
    for x in range(16):
        for y in range(16):
            if name == 'Korallon':     # a flipper print
                if ((x - 7.5) / 6.5) ** 2 + ((y - 9) / 6) ** 2 <= 1 and not (y < 6 and abs(x - 7.5) > 3):
                    d[x, y] = 1
                continue
            if ((x - 7.5) / 4.5) ** 2 + ((y - 10.5) / 3.8) ** 2 <= 1:
                d[x, y] = 1
            for px, py in pads:
                if (x - px) ** 2 + (y - py) ** 2 <= 2.3:
                    d[x, y] = 1
    return fp


def main():
    preview = sys.argv[1] if len(sys.argv) > 1 else None
    sheet_rows = []
    only = sys.argv[2:]
    for m in ALL:
        if only and m.name not in only:
            continue
        out = os.path.join(GFX, m.name.lower())
        os.makedirs(out, exist_ok=True)

        mons.SMALL = False
        s = getattr(m, 'battle_scale', 1.0)     # first stages are smaller than their evolutions
        org = (32 * (1 - s), 64 * (1 - s))
        f0 = render(m.views['front'](0), m.regions, 64, scale=s, origin=org, shift=m.shift.get(0))
        f1 = render(m.views['front'](1), m.regions, 64, scale=s, origin=org, shift=m.shift.get(1))
        bk = render(m.views['back'](0), m.regions, 64, scale=min(1.0, s + 0.1), origin=(32 * (0.9 - s), 64 * (0.9 - s)) if s < 1 else (0, 0))
        front = blank(64, 128)
        paste(front, f0, 0, 0)
        paste(front, f1, 0, 64)
        to_image(front, m.palette).save(os.path.join(out, 'anim_front.png'))
        to_image(bk, m.palette).save(os.path.join(out, 'back.png'))
        write_jasc(os.path.join(out, 'normal.pal'), m.palette)
        write_jasc(os.path.join(out, 'shiny.pal'), m.shiny)

        mons.SMALL = True
        # overworld: down, down, up, up, left, left (32x32 each, feet at the bottom, centred)
        ow = blank(192, 32)
        f = ow_factor(m)
        frames = [('front', 0, m.shift), ('front', 1, m.shift), ('back', 0, m.shift), ('back', 1, m.shift),
                  ('side', 0, mons.WALK), ('side', 1, mons.WALK)]
        for i, (view, fr, sh) in enumerate(frames):
            px = render(m.views[view](fr), m.regions, 32, scale=0.5 * f, origin=(16 * (1 - f), 32 * (1 - f)),
                        shift=sh.get(fr))
            paste(ow, px, i * 32, 0)
        to_image(ow, m.palette).save(os.path.join(out, 'overworld.png'))
        write_jasc(os.path.join(out, 'overworld_normal.pal'), m.palette)
        write_jasc(os.path.join(out, 'overworld_shiny.pal'), m.shiny)

        # icon: two frames, the second one hops up a pixel; colours from a shared icon palette
        ipal = read_jasc(os.path.join(GFX, 'icon_palettes', 'pal%d.pal' % icon_pal_of(m)))
        icon = blank(32, 64)
        ic = render(m.views['front'](0), m.regions, 32, scale=0.45, origin=(1, 3))
        ic = remap(ic, m.palette, ipal, 15)
        paste(icon, ic, 0, 0)
        paste(icon, ic, 0, 31)
        to_image(icon, ipal).save(os.path.join(out, 'icon.png'))
        footprint(m.name).save(os.path.join(out, 'footprint.png'))
        mons.SMALL = False

        fb, bb = bbox(f0), bbox(bk)
        print('%-9s front size (%d, %d) yoff %d | back size (%d, %d) yoff %d | icon pal %d' % (
            m.name, fb[2] - fb[0] + 1, fb[3] - fb[1] + 1, 63 - fb[3], bb[2] - bb[0] + 1, bb[3] - bb[1] + 1,
            63 - bb[3], icon_pal_of(m)))

        if preview:
            tiles = [to_image(front, m.palette), to_image(front, m.shiny), to_image(bk, m.palette),
                     Image.open(os.path.join(out, 'icon.png')), to_image(ow, m.palette)]
            sheet_rows.append([t.convert('RGB') for t in tiles])

    if preview:
        Z = 3
        W = 64 * 3 + 32 + 192 + 5 * 8
        sheet = Image.new('RGB', (W, 128 * len(sheet_rows)), (48, 48, 56))
        for j, row in enumerate(sheet_rows):
            x = 0
            for t in row:
                sheet.paste(t, (x, j * 128))
                x += t.width + 8
        sheet.resize((sheet.width * Z, sheet.height * Z), Image.NEAREST).save(preview)


if __name__ == '__main__':
    main()
