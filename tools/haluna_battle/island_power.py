"""Haluna style for the island power activation animation.

    python3 tools/haluna_battle/island_power.py [preview.png]

Writes the art of gBattleAnimGeneral_IslandPowerActivate (Z-Moves keep the engine's own art):
  graphics/battle_anims/backgrounds/island_power.{png,pal,bin}  - a sunset sunburst over the sea
  graphics/battle_anims/sprites/island_power_symbol.png            - a glowing hibiscus blossom
"""
import math
import os
import struct
import sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BG = os.path.join(ROOT, 'graphics', 'battle_anims', 'backgrounds', 'island_power')
SYM = os.path.join(ROOT, 'graphics', 'battle_anims', 'sprites', 'island_power_symbol.png')

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

# background palette: index 0 unused (transparent), 1..15 the scene
BG_PAL = [(0, 0, 0),
          (88, 24, 96), (136, 40, 112), (192, 64, 112), (232, 104, 96), (248, 152, 88),   # sky, dark -> light
          (255, 200, 104), (255, 232, 160), (255, 252, 224),                               # sun glow
          (24, 40, 96), (40, 72, 136), (72, 112, 176), (248, 176, 120),                     # sea, glitter
          (32, 16, 40), (64, 32, 64), (160, 56, 104)]                                        # silhouettes, ray


def bg_scene():
    W, H = 256, 112
    px = [[1] * W for _ in range(H)]
    cx, cy = 128, 70
    horizon = 76
    sky = [1, 2, 3, 4, 5, 6]
    for y in range(H):
        for x in range(W):
            if y < horizon:
                # sunset gradient, rays turn around the sun
                t = y / horizon
                a = math.atan2(y - cy, x - cx)
                ray = (int((a + math.pi) / (2 * math.pi) * 24)) % 2
                v = t * (len(sky) - 1) + (0.6 if ray else 0) + BAYER[y % 4][x % 4] / 16 - 0.5
                px[y][x] = sky[max(0, min(len(sky) - 1, int(round(v))))]
                d = math.hypot(x - cx, (y - cy) * 1.1)
                if d < 34:
                    px[y][x] = 6 if d > 28 + BAYER[y % 4][x % 4] / 4 else (7 if d > 22 else 8)
            else:
                # sea with a sun road of glitter
                t = (y - horizon) / (H - horizon)
                v = 9 + (1 - t) * 2 + BAYER[y % 4][x % 4] / 16 - 0.5
                c = max(9, min(11, int(round(v))))
                road = abs(x - cx) < 10 + (y - horizon) * 0.9
                if road and (x * 7 + y * 13) % 5 == 0:
                    c = 12 if (x + y) % 3 else 7
                elif (x * 3 + y * 11) % 23 == 0:
                    c = 12
                px[y][x] = c
    # palm silhouettes on both sides
    def palm(bx, by, h, lean, flip):
        top = None
        for i in range(h):
            fx = bx + lean * (i / h) ** 1.6
            for dx in range(-2, 3):
                x = int(fx) + dx
                if 0 <= x < W and 0 <= by - i < H:
                    px[by - i][x] = 13 if abs(dx) < 2 else 14
            top = (int(fx), by - h)
        tx, ty = top
        for k in range(6):
            ang = math.pi * (0.95 + k * 0.22) if not flip else math.pi * (0.05 - k * 0.22)
            for j in range(26):
                x = tx + int(math.cos(ang) * j * (1 if not flip else 1))
                y = ty + int(math.sin(ang) * j * 0.5 + (j / 26) ** 2 * 10) - 2
                for w in range(-1, 2 if j < 18 else 1):
                    if 0 <= x < W and 0 <= y + w < H:
                        px[y + w][x] = 13
    palm(14, 111, 92, 20, False)
    palm(244, 111, 84, -22, True)
    # leafy ground in the corners
    for y in range(96, H):
        for x in range(W):
            e = min(x, W - 1 - x)
            if e < 44 - (y - 96) * -1.5 and (y - 96) > 8 * math.sin(x * 0.4) + 6 - (44 - e) * 0.3:
                px[y][x] = 13
    return px


def tiles_of(px, pal_bank):
    tiles, index, tmap = [[0] * 64], {}, []
    index[tuple(tiles[0])] = 0
    for ty in range(14):
        for tx in range(32):
            t = tuple(px[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))
            if t not in index:
                index[t] = len(tiles)
                tiles.append(list(t))
            tmap.append(index[t] | (pal_bank << 12))
    return tiles, tmap


def write_jasc(path, pal):
    with open(path, 'w') as f:
        f.write('JASC-PAL\n0100\n16\n')
        for c in pal:
            f.write('%d %d %d\n' % c)


def to_png(path, tiles, pal, per_row=16):
    rows = (len(tiles) + per_row - 1) // per_row
    im = Image.new('P', (per_row * 8, rows * 8), 0)
    im.putpalette([v for c in pal for v in c] + [0] * (768 - len(pal) * 3))
    d = im.load()
    for i, t in enumerate(tiles):
        for k, v in enumerate(t):
            d[(i % per_row) * 8 + k % 8, (i // per_row) * 8 + k // 8] = v
    im.save(path)


# symbol palette: 0 transparent
SYM_PAL = [(0, 248, 0), (255, 255, 255), (255, 236, 236), (255, 176, 184), (248, 96, 120),
           (224, 40, 72), (168, 16, 56), (104, 8, 40), (255, 240, 120), (248, 200, 40),
           (200, 136, 16), (255, 252, 208), (64, 168, 88), (32, 112, 64), (48, 24, 40), (255, 210, 220)]


def symbol():
    S = 64
    px = [[0] * S for _ in range(S)]
    c = 31.5
    for y in range(S):
        for x in range(S):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx) + math.pi / 2
            # five rounded petals
            R = 24 * (0.62 + 0.38 * abs(math.cos(2.5 * a)))
            if r <= R + 3:
                if r > R:
                    px[y][x] = 1 if r <= R + 1.5 else 2        # glowing rim
                elif r > R - 1.5:
                    px[y][x] = 7
                else:
                    t = r / R
                    vein = abs(math.sin(5 * a * 2)) < 0.12 and r > 8
                    v = 3 + t * 3 + BAYER[y % 4][x % 4] / 16 - 0.5
                    px[y][x] = 6 if vein else max(3, min(6, int(round(v))))
                if r < 9:
                    px[y][x] = 7 if r > 7.5 else (5 if r > 5 else 6)
    # stamen: a curved column up and right with a yellow tip
    for i in range(18):
        x = int(c + i * 0.7)
        y = int(c - i * 0.9)
        for w in (0, 1):
            px[y][x + w] = 9 if i < 14 else 8
    for (sx, sy) in [(42, 13), (45, 15), (40, 11), (44, 11), (47, 13)]:
        for ox in (0, 1):
            for oy in (0, 1):
                px[sy + oy][sx + ox] = 8 if ox == 0 else 10
    return px


def main():
    preview = sys.argv[1] if len(sys.argv) > 1 else None
    scene = bg_scene()
    tiles, tmap = tiles_of(scene, 2)
    to_png(BG + '.png', tiles, BG_PAL)
    write_jasc(BG + '.pal', BG_PAL)
    with open(BG + '.bin', 'wb') as f:
        f.write(struct.pack('<%dH' % len(tmap), *tmap))
    print('background: %d tiles' % len(tiles))
    sym = symbol()
    im = Image.new('P', (64, 64), 0)
    im.putpalette([v for c in SYM_PAL for v in c] + [0] * (768 - 48))
    for y in range(64):
        for x in range(64):
            im.putpixel((x, y), sym[y][x])
    im.save(SYM)
    if preview:
        out = Image.new('RGB', (256 + 72, 112), (30, 30, 30))
        for y in range(112):
            for x in range(256):
                out.putpixel((x, y), BG_PAL[scene[y][x]])
        out.paste(im.convert('RGB'), (260, 24))
        out.resize((out.width * 3, out.height * 3), Image.NEAREST).save(preview)


if __name__ == '__main__':
    main()
