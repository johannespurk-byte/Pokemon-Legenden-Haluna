"""Writes the graphics of the Haluna Pokémon to graphics/pokemon/<name>/.

    python3 tools/haluna_mons/draw.py [preview.png]

Front (2 frames), back, palettes, icon (in one of the shared icon palettes), footprint and the
6 overworld frames. Prints the picture sizes and offsets for src/data/pokemon/species_info/haluna_families.h.
"""
import os
import re
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import render, to_image, write_jasc, blank, paste, bbox  # noqa: E402
from species2 import SPECIES  # noqa: E402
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

# How large a Pokémon is drawn (longer side in pixels, outline included) follows its dex height in
# decimetres; final stages and legendary Pokémon get a little more. Nothing touches the frame.
SIZE = [(3, 38), (5, 42), (8, 46), (11, 51), (15, 55), (20, 59), (30, 62), (100, 64)]
STARTER_HEIGHT = {'Kokolu': 5, 'Palmagon': 18, 'Funkini': 4, 'Magmarok': 14, 'Muschli': 5, 'Korallon': 15}
HEIGHT = {s['name']: s['h'] for s in SPECIES}
HEIGHT.update(STARTER_HEIGHT)
OW_SIZE = 0.47            # overworld size as a share of the battle picture: the player is about 22 pixels tall


def target(m):
    h = HEIGHT[m.name]
    t = SIZE[0][1]
    for (h0, t0), (h1, t1) in zip(SIZE, SIZE[1:]):
        if h >= h0:
            t = t0 + (t1 - t0) * min(1.0, (h - h0) / (h1 - h0))
    if m in mons5.MONS5 + mons6.MONS6:
        return 64
    return min(64, t + 3) if m in mons4.MONS4 + mons7.MONS7 else t


def place(m, views, size, want, shifts, bottom=0):
    """Scale and origin so that the frames of `views` stand centred on the ground of a size x size
    picture, with the longer side about `want` pixels and nothing cut off."""
    def box(scale):
        bs = [bbox(render(m.views[v](fr), m.regions, 160, scale=scale, origin=(40, 48), shift=shifts.get(fr)))
              for v, fr in views]
        return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)

    b = box(1.0)
    w, h = b[2] - b[0] + 1, b[3] - b[1] + 1
    s = min(1.12, want / max(h, w * 0.94), size / w, (size - bottom) / h)
    while True:
        b = box(s)
        if b[2] - b[0] < size and b[3] - b[1] < size - bottom:
            break
        s -= 0.01
    ox = 40 + (size - (b[2] - b[0] + 1)) // 2 - b[0]
    return s, (ox, 48 + size - 1 - bottom - b[3])


def battle_pics(m):
    """front frame 0, front frame 1, back: also read by gen_species.py for the picture sizes"""
    mons.SMALL = False
    t = target(m)
    s, org = place(m, [('front', 0), ('front', 1)], 64, t, m.shift)
    f0, f1 = (render(m.views['front'](fr), m.regions, 64, scale=s, origin=org, shift=m.shift.get(fr)) for fr in (0, 1))
    s, org = place(m, [('back', 0)], 64, min(64, t + 8), m.shift)
    return f0, f1, render(m.views['back'](0), m.regions, 64, scale=s, origin=org)


def patch_starters():
    """The species info of the six starters is written by hand: only the picture sizes are kept in step."""
    path = os.path.join(ROOT, 'src/data/pokemon/species_info/haluna_families.h')
    t = open(path).read()
    for m in mons.MONS:
        f0, _, bk = battle_pics(m)
        for kind, px in (('front', f0), ('back', bk)):
            w, h, off = pic_size(px)
            cap = kind.capitalize()
            t, n = re.subn(r'(\.%sPic = gMon%sPic_%s,\s+\.%sPicSize = MON_COORDS_SIZE\()\d+, \d+(\),\s+\.%sPicYOffset = )\d+'
                           % (kind, cap, m.name, kind, kind), r'\g<1>%d, %d\g<2>%d' % (w, h, off), t)
            assert n == 1, m.name
    open(path, 'w').write(t)


def pic_size(px):
    """width and height rounded up to whole tiles, free rows below the picture"""
    b = bbox(px)
    return min(64, (b[2] - b[0] + 8) // 8 * 8), min(64, (b[3] - b[1] + 8) // 8 * 8), 63 - b[3]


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

        f0, f1, bk = battle_pics(m)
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
        frames = [('front', 0, m.shift), ('front', 1, m.shift), ('back', 0, m.shift), ('back', 1, m.shift),
                  ('side', 0, mons.WALK), ('side', 1, mons.WALK)]
        for i, (view, fr, sh) in enumerate(frames):
            sc, org = place(m, [(view, 0), (view, 1)], 32, target(m) * OW_SIZE, sh)
            px = render(m.views[view](fr), m.regions, 32, scale=sc, origin=org, shift=sh.get(fr))
            paste(ow, px, i * 32, 0)
        to_image(ow, m.palette).save(os.path.join(out, 'overworld.png'))
        write_jasc(os.path.join(out, 'overworld_normal.pal'), m.palette)
        write_jasc(os.path.join(out, 'overworld_shiny.pal'), m.shiny)

        # icon: two frames, the second one hops up a pixel; colours from a shared icon palette
        ipal = read_jasc(os.path.join(GFX, 'icon_palettes', 'pal%d.pal' % icon_pal_of(m)))
        icon = blank(32, 64)
        sc, org = place(m, [('front', 0)], 32, 22 + (target(m) - 38) * 0.3, m.shift, bottom=1)
        ic = render(m.views['front'](0), m.regions, 32, scale=sc, origin=org)
        ic = remap(ic, m.palette, ipal, 15)
        paste(icon, ic, 0, 0)
        paste(icon, ic[1:], 0, 32)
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

    patch_starters()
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
