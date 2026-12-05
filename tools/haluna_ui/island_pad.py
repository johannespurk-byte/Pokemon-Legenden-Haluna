#!/usr/bin/env python3
"""
Pokemon Legenden Haluna - graphics of the ISLAND PAD and the ride Pokemon.

Writes to graphics/haluna_pad/:
  pad_tiles.png + pad.bin + pad.pal   the tablet screen (BG, 4x2 app tiles, Rotom speech bubble)
  cursor.png                          64x64 selection frame around an app tile
  lock.png                            16x16 padlock for apps that are still locked
  surf_wailord.png                    3 frames 64x32 (south, north, west): replaces the surf blob
  fly_salamence.png                   32x32: replaces the Fly bird
and the bag icon graphics/items/icons/island_pad.png + icon_palettes/island_pad.pal.
A preview goes to docs/haluna_island_pad.png.

Run from the repository root:  python3 tools/haluna_ui/island_pad.py
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from title_gfx import Layer, build_tiles, save_tiles, save_map, write_jasc  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "graphics", "haluna_pad")

# the app tiles on the tablet, in tile units (5x5 tiles each); keep in sync with src/haluna_pad.c
APP_COLS = [3, 9, 15, 21]
APP_ROWS = [3, 9]
# kind of each app (row-major): colour of its tile
APP_KIND = ["land", "water", "sky", "land",
            "water", "water", "green", "rotom"]

PAL = [
    (16, 50, 74),     # 0 sea (backdrop)
    (27, 77, 107),    # 1 sea waves
    (34, 37, 46),     # 2 bezel dark
    (58, 63, 76),     # 3 bezel
    (98, 106, 125),   # 4 bezel highlight
    (184, 236, 228),  # 5 screen top (aqua)
    (236, 246, 214),  # 6 screen bottom (sand)
    (31, 111, 120),   # 7 status bar
    (234, 168, 90),   # 8 tile land
    (76, 159, 224),   # 9 tile water
    (240, 140, 174),  # 10 tile sky
    (124, 196, 106),  # 11 tile green
    (240, 112, 79),   # 12 tile rotom
    (148, 156, 168),  # 13 light grey (text shadow / tile shade)
    (45, 58, 72),     # 14 dark (outline, text)
    (255, 255, 255),  # 15 white
]
KIND_COL = {"land": 8, "water": 9, "sky": 10, "green": 11, "rotom": 12}


def p(*a):
    return os.path.join(ROOT, *a)


def rounded(L, x0, y0, x1, y1, r, col):
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = max(x0 + r - x - 0.5, 0, x - (x1 - r) + 0.5)
            dy = max(y0 + r - y - 0.5, 0, y - (y1 - r) + 0.5)
            if dx * dx + dy * dy <= r * r:
                L.set(x, y, col)


def draw_pad():
    L = Layer(240, 160)
    # sea backdrop with soft wave lines
    for y in range(160):
        for x in range(240):
            L.set(x, y, 1 if (y % 12 == 0 and (x // 6 + y // 12) % 3 != 0) else 0)
    # tablet bezel
    rounded(L, 2, 2, 238, 158, 10, 2)
    rounded(L, 3, 3, 237, 157, 9, 3)
    for x in range(14, 226):
        L.set(x, 4, 4)
    # camera dot
    L.set(119, 5, 14); L.set(120, 5, 14)
    # screen: aqua sky fading into sand
    for y in range(8, 152):
        for x in range(8, 232):
            t = (y - 8) / 144
            thr = ((x * 7 + y * 13) % 16) / 16
            L.set(x, y, 6 if t > 0.35 + 0.5 * thr else 5)
    # status bar
    for y in range(8, 22):
        for x in range(8, 232):
            L.set(x, y, 7)
    # app tiles
    for i, kind in enumerate(APP_KIND):
        tx, ty = APP_COLS[i % 4], APP_ROWS[i // 4]
        x0, y0 = tx * 8, ty * 8
        rounded(L, x0 + 1, y0 + 2, x0 + 41, y0 + 42, 7, 14)          # drop shadow
        rounded(L, x0, y0, x0 + 40, y0 + 40, 7, 14)                  # outline
        rounded(L, x0 + 1, y0 + 1, x0 + 39, y0 + 39, 6, KIND_COL[kind])
        for x in range(x0 + 6, x0 + 34):                              # gloss
            L.set(x, y0 + 3, 15)
        for x in range(x0 + 4, x0 + 36):                              # shade at the bottom
            L.set(x, y0 + 37, 13)
    # Rotom's speech bubble (the text window sits on tiles 6..27 x 15..18)
    rounded(L, 44, 116, 228, 154, 6, 14)
    rounded(L, 45, 117, 227, 153, 5, 15)
    for k in range(6):                                                # tail towards Rotom
        for x in range(40 + k, 46):
            L.set(x, 128 + k, 14 if x == 40 + k else 15)
    return L


def draw_cursor():
    im = Image.new("P", (64, 64), 0)
    im.putpalette([v for c in [(0, 0, 0), (255, 225, 74), (242, 154, 46), (255, 255, 255),
                               (138, 143, 153), (59, 63, 71)] for v in c] + [0] * (768 - 18))
    px = im.load()
    x0, y0, x1, y1 = 9, 9, 55, 55          # 46x46 frame around the 40x40 tile
    for y in range(64):
        for x in range(64):
            inside = x0 <= x < x1 and y0 <= y < y1
            if not inside:
                continue
            d = min(x - x0, x1 - 1 - x, y - y0, y1 - 1 - y)
            # rounded corners
            cx = min(x - x0, x1 - 1 - x)
            cy = min(y - y0, y1 - 1 - y)
            if cx < 4 and cy < 4 and (4 - cx) ** 2 + (4 - cy) ** 2 > 18:
                continue
            if d == 0:
                px[x, y] = 2
            elif d == 1:
                px[x, y] = 1
            elif d == 2:
                px[x, y] = 3
    return im


LOCK = [
    "................",
    "......5555......",
    ".....544445.....",
    "....54....45....",
    "....54....45....",
    "....54....45....",
    "...5555555555...",
    "...5111111115...",
    "...5122222215...",
    "...5121551215...",
    "...5121551215...",
    "...5122552215...",
    "...5122222215...",
    "...5111111115...",
    "...5555555555...",
    "................",
]


def draw_lock(cursor_pal):
    im = Image.new("P", (16, 16), 0)
    im.putpalette(cursor_pal)
    for y, row in enumerate(LOCK):
        for x, ch in enumerate(row):
            if ch != ".":
                im.putpixel((x, y), int(ch))
    return im


def ow_frames(species, size):
    im = Image.open(p("graphics", "pokemon", species, "overworld.png"))
    n = im.width // size
    return im, [im.crop((i * size, 0, (i + 1) * size, size)) for i in range(n)]


def bbox_paste(dst, src, cx, cy):
    """Paste src (P image, index 0 transparent) so its content bbox is centred on (cx, cy)."""
    mask = alpha(src)
    bb = mask.getbbox()
    crop = src.crop(bb)
    w, h = crop.size
    ox, oy = cx - w // 2, cy - h // 2
    sp = crop.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y] and 0 <= ox + x < dst.width and 0 <= oy + y < dst.height:
                dst.putpixel((ox + x, oy + y), sp[x, y])


def draw_surf():
    """Wailord under the player: 3 frames of 64x32 stacked vertically (south, north, west)."""
    im, fr = ow_frames("wailord", 64)
    out = Image.new("P", (64, 96), 0)
    out.putpalette(im.getpalette())
    for k, f in enumerate((0, 2, 4)):
        frame = Image.new("P", (64, 32), 0)
        frame.putpalette(im.getpalette())
        bbox_paste(frame, fr[f], 32, 19)
        out.paste(frame, (0, k * 32))
    return out


def draw_fly():
    im, fr = ow_frames("salamence", 32)
    out = Image.new("P", (32, 32), 0)
    out.putpalette(im.getpalette())
    bbox_paste(out, fr[4], 16, 16)
    return out


ICON_PAL = [(255, 255, 255), (34, 37, 46), (58, 63, 76), (98, 106, 125), (184, 236, 228),
            (124, 210, 200), (240, 112, 79), (190, 70, 50), (255, 225, 74), (76, 159, 224),
            (255, 255, 255), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)]
ICON = [
    "........................",
    "........................",
    "........................",
    "..11111111111111111111..",
    ".1222222222222222222221.",
    ".1233333333333333333321.",
    ".1234444444444444444321.",
    ".1234455444444444554321.",
    ".1234444444666644444321.",
    ".1234444446666664444321.",
    ".12344444668A68A6644321.",
    ".12344446661866166644321",
    ".1234444466666666644321.",
    ".1234444446677766444321.",
    ".1234449444666644494321.",
    ".1234499944466444999321.",
    ".1234444444446444444321.",
    ".1234444444444444444321.",
    ".1233333333333333333321.",
    ".1222222222222222222221.",
    "..11111111111111111111..",
    "........................",
    "........................",
    "........................",
]


def draw_icon():
    im = Image.new("P", (24, 24), 0)
    im.putpalette([v for c in ICON_PAL for v in c] + [0] * (768 - 48))
    for y, row in enumerate(ICON):
        for x, ch in enumerate(row[:24]):
            if ch != ".":
                im.putpixel((x, y), int(ch, 16))
    return im


def alpha(img):
    return Image.frombytes("L", img.size, bytes(255 if v else 0 for v in img.getdata()))


def main():
    os.makedirs(OUT, exist_ok=True)
    pad = draw_pad()
    tiles, maps = build_tiles([pad])
    save_tiles(os.path.join(OUT, "pad_tiles.png"), tiles)
    save_map(os.path.join(OUT, "pad.bin"), *maps[0])
    write_jasc(os.path.join(OUT, "pad.pal"), [PAL])
    cur = draw_cursor()
    cur.save(os.path.join(OUT, "cursor.png"), bits=4)
    draw_lock(cur.getpalette()).save(os.path.join(OUT, "lock.png"), bits=4)
    surf = draw_surf()
    surf.save(os.path.join(OUT, "surf_wailord.png"))
    fly = draw_fly()
    fly.save(os.path.join(OUT, "fly_salamence.png"))
    icon = draw_icon()
    icon.save(p("graphics", "items", "icons", "island_pad.png"))
    with open(p("graphics", "items", "icon_palettes", "island_pad.pal"), "w", newline="\r\n") as f:
        f.write("JASC-PAL\n0100\n16\n")
        for c in ICON_PAL:
            f.write("%d %d %d\n" % c)

    # preview: the pad screen with the cursor, the lock, the icon and the two ride sprites
    prev = Image.new("RGB", (240 + 8 + 64, 160), (40, 40, 40))
    scr = Image.new("RGB", (240, 160))
    sp = scr.load()
    for y in range(160):
        for x in range(240):
            sp[x, y] = PAL[pad.px[y][x]]
    c = cur.convert("RGBA")
    c.putalpha(alpha(cur))
    scr.paste(c, (APP_COLS[1] * 8 + 20 - 32, APP_ROWS[0] * 8 + 20 - 32), c)
    lk = draw_lock(cur.getpalette())
    lka = lk.convert("RGBA"); lka.putalpha(alpha(lk))
    scr.paste(lka, (APP_COLS[3] * 8 + 26, APP_ROWS[1] * 8 + 26), lka)
    prev.paste(scr, (0, 0))
    for img, pos in ((surf, (248, 0)), (fly, (248, 100)), (icon, (288, 100))):
        a = img.convert("RGBA"); a.putalpha(alpha(img))
        prev.paste(a, pos, a)
    prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save(p("docs", "haluna_island_pad.png"))
    print("pad tiles:", len(tiles))


if __name__ == "__main__":
    main()
