#!/usr/bin/env python3
"""
The two player figures, with one outfit in every state (walking, running, both bikes, surfing,
fishing, field moves, watering, decorating):

  boy   teal cap with goggles, coral shirt, navy shorts   (like his battle pictures)
  girl  coral sun hat with a flower, yellow top, teal shorts

The bodies are the base game's (original_player/), recoloured; the heads are drawn below and stamped
where the old head sits in each frame.  Run from the repository root:
python3 tools/haluna_characters/player.py
"""
import os

from PIL import Image

from paperdoll import reflection, write_jasc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PEOPLE = os.path.join(ROOT, "graphics", "object_events", "pics", "people")
PALS = os.path.join(ROOT, "graphics", "object_events", "palettes")
SHEETS = {"walking": 16, "running": 16, "decorating": 16, "mach_bike": 32, "acro_bike": 32, "surfing": 32,
          "fishing": 32, "field_move": 32, "watering": 32}
HEADS = {
    "brendan": (10, {
        "d": """....88888888.... ...89AAA99998... ..89AAA9999998.. ..8FEAFFFFEAF8.. ..8FAAF99FAAF8.. ..888888888888..
                ..BB1BB11BB1BB.. ..BB11111111BB.. .42B11111111B24. .42411F11F11424. ..4332F22F2334.. ...4333223334...""",
        "u": """....88888888.... ...89AA999998... ..89AA99999998.. ..89A999999998.. ..8FFFFFFFFFF8.. ..899999999998..
                ..888888888888.. ..BBBBBBBBBBBB.. .43BBBBBBBBBB34. .43BBBBBBBBBB34. ..4BBBBBBBBBB4.. ...4BBBBBBBB4...""",
        "l": """.....888888..... ...889AA9998.... ..89AAA9999998.. ..8FFFF9999998.. ..FEAF888888998. .8FFFF999999998.
                88888888888888.. ..B1BBBBBBBBBB.. ..B1111BBBBBBB.. ..411F13BBBBBB.. ..411F23B23BB... ...433333234B..."""}),
    "may": (9, {
        "d": """.....BBBBBB..... ....BAA9999B.... ...BAAA99999B... ...BCCCCCCECB... ..BA9999999ECEB. .BBBBBBBBBBBEBB.
                ..878778877878.. ..877877887778.. .F727827828727F. .F478114811874F. .84881811818848. .88432811823488.
                .F.F43322334F.F.""",
        "u": """.....BBBBBB..... ....BAA9999B.... ...BAAA99999B... ...BCCCCCCCCB... ..BA9999999999B. .BBBBBBBBBBBBBB.
                ..877777777778.. ..877877778778.. .F777777777777F. .F447777777744F. .84844777744848. .88484444448488.
                .F.F38844883F.F.""",
        "l": """......BBBBBB.... .....BAA9999B... ....BAAA99999B.. ....BCCCCCECCB.. ..BAAA9999ECE9B. .BBBBBBBBBBEBBB.
                ..878777777778.. ..877777887778.. ..77887777777F.. ..48118772727F.. ..41182877777F.. ..4118284774F...
                ...433338444F..."""}),
}
BODY = {   # old colour number -> new one; gloves become hands
    "brendan": {5: 5, 6: 6, 7: 7, 8: 13, 9: 14, 10: 9, 11: 8, 12: 2, 13: 3},
    "may": {9: 14, 10: 9, 11: 11},
}
COLOURS = {
    "brendan": [(115, 197, 164), (255, 214, 172), (240, 184, 136), (196, 132, 96), (112, 64, 50), (92, 132, 204),
                (48, 82, 152), (28, 48, 96), (24, 92, 102), (47, 181, 176), (140, 234, 220), (74, 46, 38),
                (255, 178, 158), (255, 122, 98), (255, 255, 255), (16, 12, 24)],
    "may": [(115, 197, 164), (255, 222, 190), (242, 184, 148), (200, 130, 104), (110, 66, 54), (70, 204, 196),
            (30, 112, 120), (134, 86, 58), (70, 42, 34), (255, 116, 130), (255, 180, 184), (160, 60, 84),
            (255, 236, 150), (250, 194, 60), (255, 255, 255), (16, 12, 24)],
}


def load(who, state):
    im = Image.open(os.path.join(HERE, "original_player", f"{who}_{state}.png"))
    return im.size, [[im.getpixel((x, y)) % 16 for x in range(im.width)] for y in range(im.height)]


def find_head(tmpl, frame, n):
    """view and offset of the old head: best match of the hat rows (d, u, l of the walking sheet)"""
    best = None
    for vi, v in enumerate("dul"):
        t = [(x, y, tmpl[y][vi * 16 + x]) for x in range(16) for y in range(10, 18) if tmpl[y][vi * 16 + x]]
        for dx in range(-3, n - 12):
            for dy in range(-9, 11):
                bad = sum((frame[y + dy][x + dx] if 0 <= x + dx < n and 0 <= y + dy < 32 else 0) != c for x, y, c in t)
                bad = bad / len(t)
                if best is None or bad < best[0]:
                    best = (bad, v, dx, dy)
    return best


def sheet(who, state):
    n = SHEETS[state]
    (w, h), px = load(who, state)
    _, tmpl = load(who, "walking")
    y0, heads = HEADS[who]
    out = Image.new("P", (w, h), 0)
    out.putpalette([c for rgb in COLOURS[who] for c in rgb] + [0] * 720)
    o = out.load()
    worst = 0
    for k in range(w // n):
        frame = [row[k * n:k * n + n] for row in px]
        bad, v, dx, dy = find_head(tmpl, frame, n)
        worst = max(worst, bad)
        vi = "dul".index(v)
        rows = heads[v].split()
        last = y0 + len(rows) - 1
        table = dict(BODY[who])
        for y in range(h):
            for x in range(n):
                c = frame[y][x]
                inside = c == 15 and all(0 <= y + b < h and 0 <= x + a < n and frame[y + b][x + a]
                                         for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if who == "brendan" and state == "watering" and v == "l" and x < 10 and c in (12, 13):
                    c = {12: 11, 13: 10}[c]                              # the watering can is teal
                c = table.get(c, c)
                if inside and y > last + dy + 1 and state != "surfing":
                    c = 6
                # the old head (with a pixel of tolerance) goes
                tx, ty = x - dx, y - dy
                if ty <= last and any(0 <= tx + a < 16 and 0 <= ty + b < 32 and ty + b <= last and
                                      tmpl[ty + b][vi * 16 + tx + a] for a in (-1, 0, 1) for b in (-1, 0, 1)):
                    c = 0
                o[k * n + x, y] = c
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                x, y = i + dx, y0 + j + dy
                if ch != "." and 0 <= x < n and 0 <= y < h:
                    o[k * n + x, y] = int(ch, 16)
        if n == 16:                                              # crumbs of the old head beside the new one
            for y in range(last + dy + 1):
                for x in range(n):
                    if o[k * n + x, y] == 15 and not any(
                            0 <= x + a < n and 0 <= y + b < h and o[k * n + x + a, y + b] not in (0, 15)
                            for a in (-1, 0, 1) for b in (-1, 0, 1)):
                        o[k * n + x, y] = 0
    out.save(os.path.join(PEOPLE, who, state + ".png"), bits=4)
    print("%s %s: worst head match %.2f" % (who, state, worst))
    return out


def cap():
    """the boy's battle picture wears the teal cap of his other pictures"""
    path = os.path.join(ROOT, "graphics", "trainers", "front_pics", "brendan.png")
    im = Image.open(path)
    pal = im.getpalette()[:48]
    cols = [tuple(pal[3 * i:3 * i + 3]) for i in range(16)]
    near = lambda c: min(range(1, 16), key=lambda i: sum((a - b) ** 2 for a, b in zip(cols[i], c)))
    navy, dark = near((42, 74, 138)), near((27, 48, 89))
    teal, shade = near((47, 181, 176)), near((30, 117, 114))
    px = im.load()
    for y in range(22):
        for x in range(64):
            px[x, y] = {navy: teal, dark: shade}.get(px[x, y], px[x, y])
    im.save(path, bits=4)


def main():
    cap()
    for who in COLOURS:                     # the diving sheets have an own palette: untouched base game sheets
        with open(os.path.join(HERE, "original_player", who + "_underwater.png"), "rb") as a, \
             open(os.path.join(PEOPLE, who, "underwater.png"), "wb") as b:
            b.write(a.read())
    shown = []
    for who, cols in COLOURS.items():
        for state in SHEETS:
            shown.append(sheet(who, state))
        write_jasc(os.path.join(PALS, who + ".pal"), cols)
        write_jasc(os.path.join(PALS, who + "_reflection.pal"),
                   reflection(cols))
    o = Image.new("RGB", (1750, 2000), (120, 176, 168))
    x = y = 4
    for im in shown:
        q = im.convert("RGBA")
        q.putdata([(0, 0, 0, 0) if i == 0 else p for i, p in zip(im.getdata(), q.getdata())])
        n = 16 if im.width in (16, 144) else 32
        for k in range(im.width // n):
            if x + 3 * n > 1746:
                x, y = 4, y + 100
            f = q.crop((k * n, 0, k * n + n, 32)).resize((3 * n, 96), 0)
            o.paste(f, (x, y), f)
            x += 3 * n + 2
    o.crop((0, 0, 1750, y + 102)).save(os.path.join(ROOT, "docs", "haluna_spielfiguren.png"))


if __name__ == "__main__":
    main()
