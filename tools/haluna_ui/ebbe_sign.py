#!/usr/bin/env python3
"""
The sign of Team Ebbe: a crescent moon that pulls the sea away, with two waves running out in it.
Together they read as an "E" (Ebbe / Ebb).

Writes
  graphics/battle_transitions/team_aqua.png, .bin and team_ebbe.pal - battle transition (160x160)
  graphics/haluna_title/ebbe_sign.png    - 64x64, behind the crew in the opening (haluna_opening.c)
  graphics/object_events/pics/misc/ebbe_flag.png - 16x32 banner for their camps (palette of the grunt)
  docs/haluna_ebbe_zeichen.png           - sheet for the docs
The small signs on hats and clothes are drawn in tools/haluna_characters/ebbe.py: run that first.

Run from the repository root:  python3 tools/haluna_ui/ebbe_sign.py
"""
import math
import os
import struct

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AMBER = [(252, 216, 120), (238, 170, 60), (190, 112, 36)]
PETROL = [(58, 110, 124), (34, 72, 88), (12, 26, 38)]


def p(*a):
    return os.path.join(ROOT, *a)


def moon(x, y):
    return math.hypot(x, y) < .94 and math.hypot(x - .30, y + .02) > .70


def wave(x, y, y0, x1, th, amp):
    x0 = -.62
    if x < x0 or x > x1:
        return False
    t = (x - x0) / (x1 - x0)
    c = y0 - amp * math.sin(t * math.pi * 2) * (.35 + .65 * t)
    h = th * (1 - t ** 2.2)
    return c - h <= y <= c + h * .9


def sign(x, y):
    return moon(x, y) or wave(x, y, -.10, 1.0, .135, .13) or wave(x, y, .27, .52, .11, .09)


def draw(n, scale, outline, colours, ss=4):
    """n x n picture; colours = (light, mid, dark, outline) palette indices"""
    cover = [[0] * n for _ in range(n)]
    for j in range(n):
        for i in range(n):
            c = 0
            for a in range(ss):
                for b in range(ss):
                    c += sign(((i + (a + .5) / ss) / n * 2 - 1) * scale - .03, ((j + (b + .5) / ss) / n * 2 - 1) * scale)
            cover[j][i] = c * 2 > ss * ss
    out = [[0] * n for _ in range(n)]
    r = int(math.ceil(outline))
    ring = [(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1) if a * a + b * b <= outline * outline]
    d = max(1, n // 40)

    def on(i, j):
        return 0 <= i < n and 0 <= j < n and cover[j][i]

    for j in range(n):
        for i in range(n):
            if cover[j][i]:
                if not on(i - d, j - d):
                    v = colours[0]                       # light from the top left
                elif not on(i + d, j + d):
                    v = colours[2]
                else:
                    v = colours[1]
                out[j][i] = v
            elif any(on(i + a, j + b) for a, b in ring):
                out[j][i] = colours[3]
    return out


def save(path, px, pal):
    im = Image.new("P", (len(px[0]), len(px)))
    im.putpalette([v for c in pal for v in c] + [0] * (768 - 3 * len(pal)))
    im.putdata([v for row in px for v in row])
    im.save(p(path), bits=4)
    return im


def transition():
    px = draw(160, 1.12, 4, (1, 2, 3, 4))
    pal = [(0, 0, 0)] + AMBER + [PETROL[2]] + [(0, 0, 0)] * 11
    tiles, index, entries = [(0,) * 64], {(0,) * 64: 0}, [0] * 1024
    for ty in range(20):
        for tx in range(20):
            t = tuple(px[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))
            if t not in index:
                index[t] = len(tiles)
                tiles.append(t)
            entries[ty * 32 + tx + 5] = index[t]
    while len(tiles) % 16:
        tiles.append((0,) * 64)
    sheet = [[0] * 128 for _ in range(len(tiles) // 16 * 8)]
    for k, t in enumerate(tiles):
        for y in range(8):
            sheet[k // 16 * 8 + y][k % 16 * 8:k % 16 * 8 + 8] = t[y * 8:y * 8 + 8]
    save("graphics/battle_transitions/team_aqua.png", sheet, pal)
    with open(p("graphics/battle_transitions/team_aqua.bin"), "wb") as f:
        f.write(b"".join(struct.pack("<H", 0xF000 | e) for e in entries))
    with open(p("graphics/battle_transitions/team_ebbe.pal"), "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n16\n" + "".join("%d %d %d\n" % c for c in pal))
    print("transition:", len(tiles), "tiles")
    return px, pal


def flag():
    """a cloth pennant on a pole; indices of the grunt's palette: 5-7 petrol, 8-A amber, F black"""
    px = [[0] * 16 for _ in range(32)]
    for y in range(5, 31):                                    # pole behind the cloth
        px[y][7], px[y][8] = 12, 13
        px[y][6] = px[y][9] = 15 if y > 22 else 0
    for x in range(1, 15):                                    # cross bar
        px[5][x], px[6][x], px[4][x] = 12, 13, 15
    px[5][0] = px[5][15] = px[6][0] = px[6][15] = 15
    px[3][7] = px[3][8] = 9
    px[2][7] = px[2][8] = 8
    for y in range(7, 25):                                    # cloth, cut to a point
        w = 6 if y < 18 else 6 - (y - 17)
        if w < 0:
            break
        for x in range(8 - w - 1, 8 + w + 1):
            edge = x in (8 - w - 1, 8 + w) or (y >= 18 and x in (8 - w, 7 + w))
            px[y][x] = 15 if edge else 7 if x > 11 or (x + y) % 7 == 0 and y > 16 else 6
    rows = [".8888.", "889..8", "89....", "899888", "899...", "8998..", "899..9", ".9999."]
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".":
                px[9 + y][5 + x] = int(c, 16)
    grunt = Image.open(p("graphics/object_events/pics/people/team_aqua/aqua_member_m.png"))
    pal = grunt.getpalette()[:48]
    return save("graphics/object_events/pics/misc/ebbe_flag.png", px, [tuple(pal[i:i + 3]) for i in range(0, 48, 3)])


def opening():
    pal = [(0, 0, 0)] + AMBER + [PETROL[2]]
    return save("graphics/haluna_title/ebbe_sign.png", draw(64, 1.08, 1.5, (1, 2, 3, 4)), pal + [(0, 0, 0)] * 11)


def mask(im):
    m = Image.new("L", im.size)
    m.putdata([255 * (v > 0) for v in im.get_flattened_data()])
    return m


def sheet(big, pal, flagpic):
    o = Image.new("RGB", (900, 360), (122, 176, 166))
    b = Image.new("RGB", (160, 160), (122, 176, 166))
    for y in range(160):
        for x in range(160):
            if big[y][x]:
                b.putpixel((x, y), pal[big[y][x]])
    o.paste(b.resize((320, 320), 0), (10, 20))
    o.paste(flagpic.convert("RGB").resize((128, 256), 0), (350, 50), mask(flagpic).resize((128, 256), 0))
    for k, (n, box) in enumerate((("aqua_grunt_m", (14, 0, 46, 32)), ("aqua_grunt_f", (14, 0, 46, 32)),
                                  ("aqua_leader_archie", (10, 0, 42, 32)), ("aqua_admin_f", (20, 2, 52, 34)))):
        i = Image.open(p(f"graphics/trainers/front_pics/{n}.png")).crop(box)
        o.paste(i.convert("RGB").resize((160, 160), 0), (500 + k % 2 * 190, 15 + k // 2 * 170), mask(i).resize((160, 160), 0))
    o.save(p("docs/haluna_ebbe_zeichen.png"))


if __name__ == "__main__":
    b, pl = transition()
    opening()
    sheet(b, pl, flag())
