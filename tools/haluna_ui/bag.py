#!/usr/bin/env python3
"""
Haluna: the bags of the two player characters and the colours of the bag screen.

The boy has a navy backpack with a coral flap (his shirt), the girl a brown shoulder bag with a
cream flap and a hibiscus, like on their trainer pictures. Nine frames of 64x64 per bag: closed,
items (left pocket), key items (flap up), balls (front pocket), TMs (right pocket, below),
berries (right pocket, above), evolution items (left), Mega Stones (front), Z-Crystals (right). Both stay clear of the item icon and the pocket name.

Usage (from the repository root):  python3 tools/haluna_ui/bag.py [preview.png]
"""
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from uicommon import p, read_pal, write_pal, gba  # noqa: E402

FRAMES = 9
S = 4      # drawn four times as large, every pixel gets the most frequent colour below it


def h(x):
    return gba(tuple(int(x[i:i + 2], 16) for i in (0, 2, 4)))


BOY = dict(bg=(115, 197, 164), line=h('182038'), hi=h('7098e0'), mid=h('4068b8'), lo=h('284890'), deep=h('202858'),
           flap=h('f89878'), flap_lo=h('d86858'), trim=h('f8f8f8'), trim_lo=h('b8c8e0'), teal=h('40c0b8'), teal_lo=h('208890'),
           gold=h('f8d058'), gold_lo=h('c89030'), red=h('e84848'), soft=h('f8c0a8'))
GIRL = dict(bg=(115, 197, 164), line=h('301c20'), hi=h('d09860'), mid=h('a06c40'), lo=h('784c30'), deep=h('502c28'),
            flap=h('f8f0d8'), flap_lo=h('e0c8a0'), trim=h('f8f8f8'), trim_lo=h('c8c0c0'), teal=h('40c0b8'), teal_lo=h('208890'),
            gold=h('f8d058'), gold_lo=h('c89030'), red=h('f06880'), soft=h('c03860'))
KEYS = list(BOY)


class Pic:
    def __init__(self):
        self.im = Image.new('L', (64 * S, 64 * S), 0)

    def mask(self, kind, *a, **k):
        m = Image.new('L', self.im.size, 0)
        d = ImageDraw.Draw(m)
        if kind == 'rect':
            x0, y0, x1, y1, r = a
            d.rounded_rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], r * S, fill=255)
        elif kind == 'ell':
            d.ellipse([v * S for v in a], fill=255)
        elif kind == 'poly':
            d.polygon([(x * S, y * S) for x, y in a[0]], fill=255)
        elif kind == 'line':
            pts = [(x * S, y * S) for x, y in a[0]]
            d.line(pts, fill=255, width=round(a[1] * S), joint='curve')
            for x, y in pts:
                r = a[1] * S / 2
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return m

    def fill(self, m, col):
        self.im.paste(KEYS.index(col), mask=m)

    def part(self, m, hi, mid, lo, w=2, w_lo=None, line=True):
        """A shape lit from the top left; its outline is drawn outside of it."""
        if line:
            big = m
            for dx, dy in ((-S, 0), (S, 0), (0, -S), (0, S)):
                big = ImageChops.lighter(big, ImageChops.offset(m, dx, dy))
            self.fill(big, 'line')
        w_lo = w if w_lo is None else w_lo
        self.fill(m, mid)
        self.fill(ImageChops.subtract(m, ImageChops.offset(m, -round(w_lo * S), -round(w_lo * S))), lo)
        self.fill(ImageChops.subtract(m, ImageChops.offset(m, round(w * S), round(w * S))), hi)

    def small(self):
        out = Image.new('P', (64, 64))
        src, dst = self.im.load(), out.load()
        for y in range(64):
            for x in range(64):
                c = [src[x * S + i, y * S + j] for j in range(S) for i in range(S)]
                dst[x, y] = max(set(c), key=lambda v: (c.count(v), v))
        return out


# the things that look out of an open pocket
def potion(q, x, y):
    q.part(q.mask('rect', x - 3, y - 5, x + 3, y + 4, 1.5), 'trim', 'teal', 'teal_lo', 1)
    q.part(q.mask('rect', x - 1.5, y - 8, x + 1.5, y - 5, 0.5), 'trim', 'trim', 'trim_lo', 1)


def ball(q, x, y):
    q.part(q.mask('ell', x - 5, y - 5, x + 5, y + 5), 'red', 'red', 'red', 1)
    q.fill(ImageChops.multiply(q.mask('ell', x - 5, y - 5, x + 5, y + 5), q.mask('rect', x - 6, y, x + 6, y + 6, 0)), 'trim')
    q.fill(q.mask('rect', x - 5, y - 0.5, x + 5, y + 0.6, 0), 'line')
    q.fill(q.mask('ell', x - 1.6, y - 1.6, x + 1.6, y + 1.6), 'line')
    q.fill(q.mask('rect', x - 3, y - 3.4, x - 1.6, y - 2, 0), 'trim')


def disc(q, x, y):
    q.part(q.mask('ell', x - 5.5, y - 5.5, x + 5.5, y + 5.5), 'trim', 'gold', 'gold_lo', 1)
    q.part(q.mask('ell', x - 1.3, y - 1.3, x + 1.3, y + 1.3), 'trim', 'trim', 'trim_lo', 1)


def berry(q, x, y):
    q.part(q.mask('ell', x - 4, y - 4, x + 4, y + 4), 'trim', 'teal', 'teal_lo', 1)
    q.part(q.mask('poly', [(x, y - 4), (x + 5, y - 8), (x + 4, y - 4)]), 'gold', 'gold', 'gold_lo', 1)


def stone(q, x, y):      # evolution stone with a flame
    q.part(q.mask('poly', [(x - 4, y + 4), (x - 5, y - 2), (x - 1, y - 7), (x + 4, y - 4), (x + 5, y + 4)]), 'trim', 'gold', 'gold_lo', 1)
    q.fill(q.mask('poly', [(x - 2, y + 3), (x - 2, y - 1), (x + 1, y - 4), (x + 2, y + 3)]), 'red')


def mega(q, x, y):       # Mega Stone: a ball with two swirls
    q.part(q.mask('ell', x - 5.5, y - 5.5, x + 5.5, y + 5.5), 'trim', 'teal', 'teal_lo', 1)
    q.fill(q.mask('line', [(x - 2, y + 3), (x - 2, y), (x + 2, y - 1), (x + 2, y - 4)], 1.8), 'red')
    q.fill(q.mask('line', [(x + 0.5, y + 3), (x + 1, y + 1.5), (x + 3.5, y + 0.5)], 1.4), 'gold')


def crystal(q, x, y):    # Z-Crystal
    q.part(q.mask('poly', [(x, y - 8), (x + 5, y - 2), (x + 3, y + 5), (x - 3, y + 5), (x - 5, y - 2)]), 'trim', 'gold', 'gold_lo', 1)
    q.fill(q.mask('line', [(x - 2, y - 2.5), (x + 2, y - 2.5), (x - 2, y + 1.5), (x + 2, y + 1.5)], 1.2), 'line')


def backpack(frame):
    q = Pic()
    navy = ('hi', 'mid', 'lo')
    q.part(q.mask('line', [(27, 15), (28, 9), (36, 9), (37, 15)], 2.2), *navy, 1)                # handle
    if frame == 1:
        potion(q, 9.5, 38)
    if frame == 6:
        stone(q, 9.5, 38)
    if frame == 8:
        crystal(q, 54.5, 38)
    if frame == 4:
        disc(q, 54.5, 42)
    if frame == 5:
        berry(q, 54.5, 38)
    if frame == 2:       # the flap stands up, the bag is open
        q.part(q.mask('poly', [(17, 26), (19, 11), (25, 5), (39, 5), (45, 11), (47, 26)]), 'soft', 'flap_lo', 'flap_lo', 1)
        q.part(q.mask('line', [(27, 9), (37, 9)], 1.6), 'trim', 'trim', 'trim_lo', 1)
    body = q.mask('poly', [(16, 26), (18, 18), (23, 14), (41, 14), (46, 18), (48, 26), (51, 48), (50, 55), (46, 58), (18, 58), (14, 55), (13, 48)])
    if frame == 2:
        body = ImageChops.multiply(body, q.mask('rect', 0, 24, 64, 64, 0))
    q.part(body, *navy, 2, 4)
    q.fill(ImageChops.multiply(body, q.mask('rect', 0, 54.5, 64, 64, 0)), 'deep')                # bottom
    for x0, x1, opened in ((7, 14, frame in (1, 6)), (50, 57, frame in (4, 5, 8))):                      # side pockets
        q.part(q.mask('rect', x0, 42, x1, 55, 2.5), 'hi', 'mid', 'lo', 1)
        q.part(q.mask('rect', x0 - 0.5, 41 + opened, x1 + 0.5, 44 + opened, 1), 'teal', 'teal', 'teal_lo', 1, line=True)
    if frame == 2:
        q.part(q.mask('ell', 17, 20, 47, 30), 'deep', 'deep', 'line', 1)
        potion(q, 26, 24)
        q.part(q.mask('line', [(35, 25), (39, 16)], 3), 'gold', 'gold', 'gold_lo', 1)
        q.fill(q.mask('poly', [(15, 27), (49, 27), (49, 31), (15, 31)]), 'mid')
        q.fill(q.mask('rect', 16, 27, 48, 28, 0), 'hi')
        q.fill(q.mask('rect', 16, 26, 48, 27, 0), 'line')
    else:
        flap = q.mask('poly', [(16, 27), (18, 18), (23, 14), (41, 14), (46, 18), (48, 27), (46, 33), (38, 36), (26, 36), (18, 33)])
        q.part(flap, 'soft', 'flap', 'flap_lo', 1.4, 2)
        q.fill(ImageChops.multiply(flap, q.mask('rect', 0, 22, 64, 25, 0)), 'trim')                  # stripe of the shirt
        q.fill(ImageChops.multiply(flap, q.mask('rect', 42, 22, 64, 25, 0)), 'trim_lo')
        q.fill(q.mask('rect', 30.5, 31, 33.5, 41, 0), 'line')
        q.part(q.mask('rect', 29, 31, 35, 36, 1.2), 'trim', 'gold', 'gold_lo', 1)                     # buckle
    if frame in (3, 7):
        q.part(q.mask('rect', 20, 41, 44, 48, 2), 'deep', 'deep', 'deep', 1)
        (ball if frame == 3 else mega)(q, 32, 43)
        q.part(q.mask('rect', 20, 46, 44, 56, 2.5), 'hi', 'mid', 'lo', 1)
        q.fill(q.mask('rect', 21, 47, 43, 48.2, 0), 'teal')
    else:
        q.part(q.mask('rect', 20, 41, 44, 56, 3), 'hi', 'mid', 'lo', 1)
        q.fill(q.mask('rect', 21, 44, 43, 45.2, 0), 'teal')
        q.fill(q.mask('rect', 38, 44, 40, 48, 0), 'trim')
    # a wave on the pocket
    pts = [(24 + i * 0.5, 51.5 + math.sin(i / 16 * 2 * math.pi * 1.5) * 1.3) for i in range(33)]
    q.fill(q.mask('line', pts, 1.2), 'trim')
    return q.small()


def flower(q, x, y):
    petals = Image.new('L', q.im.size, 0)
    for i in range(5):
        a = math.radians(i * 72 - 90)
        cx, cy = x + math.cos(a) * 3.4, y + math.sin(a) * 3.2
        petals = ImageChops.lighter(petals, q.mask('ell', cx - 2.5, cy - 2.5, cx + 2.5, cy + 2.5))
    q.part(petals, 'red', 'red', 'soft', 1, 1.2)
    q.fill(q.mask('ell', x - 1.6, y - 1.6, x + 1.6, y + 1.6), 'gold')


def shoulder_bag(frame):
    q = Pic()
    strap = [(12, 32)] + [(32 - math.cos(math.radians(a)) * 19, 32 - math.sin(math.radians(a)) * 24) for a in range(10, 171, 10)] + [(52, 32)]
    q.part(q.mask('line', strap, 2.6), 'hi', 'lo', 'deep', 1)
    if frame == 1:
        potion(q, 9, 37)
    if frame == 6:
        stone(q, 8.5, 37)
    if frame == 8:
        crystal(q, 55.5, 37)
    if frame == 4:
        disc(q, 55, 40)
    if frame == 5:
        berry(q, 55, 37)
    for x0, x1, opened in ((6, 13, frame in (1, 6)), (51, 58, frame in (4, 5, 8))):
        q.part(q.mask('rect', x0, 39, x1, 53, 2.5), 'hi', 'mid', 'lo', 1)
        q.part(q.mask('rect', x0 - 0.5, 39 + opened * 1.5, x1 + 0.5, 42 + opened * 1.5, 1), 'teal', 'teal', 'teal_lo', 1)
    if frame == 2:
        q.part(q.mask('poly', [(13, 33), (15, 21), (20, 17), (44, 17), (49, 21), (51, 33)]), 'flap_lo', 'flap_lo', 'gold_lo', 1)
    q.part(q.mask('rect', 12, 29, 52, 57, 6), 'hi', 'mid', 'lo', 2, 3.5)
    if frame == 2:
        q.part(q.mask('ell', 14, 27, 50, 36), 'deep', 'deep', 'line', 1)
        potion(q, 24, 30)
        q.part(q.mask('line', [(35, 31), (40, 22)], 3), 'gold', 'gold', 'gold_lo', 1)
        q.fill(q.mask('rect', 13, 33, 51, 39, 0), 'mid')
        q.fill(q.mask('rect', 13, 33, 51, 34.2, 0), 'hi')
        q.fill(q.mask('rect', 13, 32, 51, 33, 0), 'line')
    if frame in (3, 7):
        q.part(q.mask('rect', 21, 39, 43, 50, 2), 'deep', 'deep', 'deep', 1)
        (ball if frame == 3 else mega)(q, 32, 45)
    q.part(q.mask('rect', 20, 48 if frame in (3, 7) else 42, 44, 55, 2.5), 'hi', 'mid', 'lo', 1)
    q.fill(q.mask('rect', 22, 52.5, 42, 53.5, 0), 'hi')
    if frame != 2:
        edge = 38 if frame in (3, 7) else 43
        flap = q.mask('rect', 12, 28, 52, edge - 3, 5)
        for i in range(5):       # scalloped edge
            flap = ImageChops.lighter(flap, q.mask('ell', 12 + i * 8, edge - 8, 20 + i * 8, edge))
        q.part(flap, 'trim', 'flap', 'flap_lo', 1, 1.6)
        for i in range(8):       # seam
            q.fill(q.mask('rect', 15 + i * 4.5, 31, 17 + i * 4.5, 32, 0), 'gold_lo')
        flower(q, 32, 33 if frame in (3, 7) else 36)
    return q.small()


# colours of the screen (index in menu_*.pal): frame, panels, stripes; text colours stay
SCREEN = {
    'menu_male': {7: '30789c', 8: '1c5078', 9: 'f8f8d8', 10: 'f8e0a0', 12: '78d8d0', 13: '58c8c8',
                  25: 'e8d090', 26: 'f8f8d8', 28: '78d8d0', 29: '58c8c8'},
    'menu_female': {7: 'c05868', 8: '883850', 9: 'f8f8d8', 10: 'f8e0a0', 12: 'f8c8b0', 13: 'f8b0a0',
                    25: 'e8d090', 26: 'f8f8d8', 28: 'f8c8b0', 29: 'f8b0a0'},
}


def main():
    sheets = []
    for name, draw, pal in (('bag_male', backpack, BOY), ('bag_female', shoulder_bag, GIRL)):
        sheet = Image.new('P', (64, 64 * FRAMES))
        for f in range(FRAMES):
            sheet.paste(draw(f), (0, 64 * f))
        sheet.putpalette([v for k in KEYS for v in pal[k]])
        sheet.save(p('graphics', 'bag', name + '.png'), bits=4)
        sheets.append(sheet.convert('RGB'))
        with open(p('graphics', 'bag', name + '.pal'), 'w', newline='\r\n') as f:
            f.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % pal[k] for k in KEYS))
    for name, changes in SCREEN.items():
        path = p('graphics', 'bag', name + '.pal')
        cols = read_pal(path)
        for i, c in changes.items():
            cols[i] = h(c)
        write_pal(path, cols)
    if len(sys.argv) > 1:
        out = Image.new('RGB', (64 * FRAMES, 128))
        for r, s in enumerate(sheets):
            for f in range(FRAMES):
                out.paste(s.crop((0, f * 64, 64, f * 64 + 64)), (f * 64, r * 64))
        out.resize((out.width * 4, out.height * 4), Image.NEAREST).save(sys.argv[1])


if __name__ == '__main__':
    main()
