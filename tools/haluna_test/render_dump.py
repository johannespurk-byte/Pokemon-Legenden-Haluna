#!/usr/bin/env python3
"""
Render the screen dumps of a headless test log (tools/haluna_test/screendump.h) to PNGs.

Supports what the Haluna screens use: video modes 0-2, text and affine backgrounds (4bpp and 8bpp,
all screen sizes, scrolling), sprites in 1D mapping (normal and affine, 4bpp and 8bpp) and
priorities. Blending and windows are ignored.

Usage:  python3 tools/haluna_test/render_dump.py build/haluna_opening_test.log outdir [--scale 2] [--no-fog]
"""
import os
import re
import sys

from PIL import Image

W, H = 240, 160
OBJ_SIZES = {(0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64),
             (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32),
             (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64)}


def parse(log):
    dumps, order = {}, []
    for m in re.finditer(r"DUMP (\S+) (\S+) ([0-9a-f]+) ([0-9a-f]+)", open(log, errors="replace").read()):
        tag, region, off, data = m.group(1), m.group(2), int(m.group(3), 16), bytes.fromhex(m.group(4))
        if tag not in dumps:
            dumps[tag] = {}
            order.append(tag)
        buf = dumps[tag].setdefault(region, bytearray())
        if len(buf) < off + len(data):
            buf.extend(b"\0" * (off + len(data) - len(buf)))
        buf[off:off + len(data)] = data
    return [(t, dumps[t]) for t in order]


def u16(b, o):
    return b[o] | b[o + 1] << 8


def color(pal, i):
    c = u16(pal, i * 2)
    r, g, b = c & 31, (c >> 5) & 31, (c >> 10) & 31
    return (r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2)


def tile_pixel(vram, base, tile, x, y, bpp8):
    if bpp8:
        return vram[base + tile * 64 + y * 8 + x] if base + tile * 64 + y * 8 + x < len(vram) else 0
    a = base + tile * 32 + y * 4 + x // 2
    if a >= len(vram):
        return 0
    v = vram[a]
    return (v >> 4) if x & 1 else (v & 15)


def affine_bg(d, bg, put):
    io, pal, vram = d["io"], d["pal"], d["vram"]
    s16 = lambda o: (u16(io, o) ^ 0x8000) - 0x8000
    s28 = lambda o: (((u16(io, o) | u16(io, o + 2) << 16) & 0xFFFFFFF) ^ 0x8000000) - 0x8000000
    cnt, r = u16(io, 8 + bg * 2), 0x20 + (bg - 2) * 0x10
    pa, pb, pc, pd, rx, ry = s16(r), s16(r + 2), s16(r + 4), s16(r + 6), s28(r + 8), s28(r + 12)
    char, screen, n = ((cnt >> 2) & 3) * 0x4000, ((cnt >> 8) & 31) * 0x800, 128 << (cnt >> 14)
    for y in range(H):
        for x in range(W):
            sx, sy = (rx + pa * x + pb * y) >> 8, (ry + pc * x + pd * y) >> 8
            if cnt & 0x2000:
                sx, sy = sx % n, sy % n
            elif not (0 <= sx < n and 0 <= sy < n):
                continue
            v = vram[char + vram[screen + sy // 8 * (n // 8) + sx // 8] * 64 + sy % 8 * 8 + sx % 8]
            if v:
                put(x, y, (cnt & 3) * 2 + 1 - 0.01 * (3 - bg), color(pal, v))


def render(d):
    io, pal, oam, vram = d["io"], d["pal"], d["oam"], d["vram"]
    reg = lambda off: u16(io, off)
    dispcnt = reg(0)
    # layers: list of (priority, order, pixel function)
    out = [[None] * W for _ in range(H)]
    prio = [[9] * W for _ in range(H)]
    backdrop = color(pal, 0)

    def put(x, y, p, c):
        if p < prio[y][x]:
            prio[y][x] = p
            out[y][x] = c

    # backgrounds, drawn from highest bg number so ties go to the lower number
    for bg in (3, 2, 1, 0):
        if not dispcnt & (0x100 << bg):
            continue
        mode = dispcnt & 7
        if (mode == 1 and bg == 3) or (mode == 2 and bg < 2):
            continue
        if (mode == 1 and bg == 2) or mode == 2:
            affine_bg(d, bg, put)
            continue
        cnt = reg(8 + bg * 2)
        hofs, vofs = reg(0x10 + bg * 4) & 0x1FF, reg(0x12 + bg * 4) & 0x1FF
        p = cnt & 3
        char = ((cnt >> 2) & 3) * 0x4000
        bpp8 = bool(cnt & 0x80)
        screen = ((cnt >> 8) & 31) * 0x800
        size = cnt >> 14
        mw, mh = (256, 512)[size & 1], (256, 512)[size >> 1]
        for y in range(H):
            if bg == 3 and "bg3h" in d:   # one offset per line (haluna_battle_scene.c)
                hofs = u16(d["bg3h"], y * 2) & 0x1FF
            for x in range(W):
                sx, sy = (x + hofs) % mw, (y + vofs) % mh
                block = (sx // 256) + (sy // 256) * (2 if mw == 512 else 1)
                e = u16(vram, screen + block * 0x800 + ((sy % 256) // 8) * 64 + ((sx % 256) // 8) * 2)
                tile, hf, vf, palno = e & 0x3FF, e & 0x400, e & 0x800, e >> 12
                tx, ty = sx % 8, sy % 8
                if hf:
                    tx = 7 - tx
                if vf:
                    ty = 7 - ty
                v = tile_pixel(vram, char, tile, tx, ty, bpp8)
                if v:
                    c = color(pal, v if bpp8 else palno * 16 + v)
                    put(x, y, p * 2 + 1 - 0.01 * (3 - bg), c)

    # sprites: lower OAM index wins on the same priority
    if dispcnt & 0x1000:
        for i in range(127, -1, -1):
            a0, a1, a2 = u16(oam, i * 8), u16(oam, i * 8 + 2), u16(oam, i * 8 + 4)
            affine, double = a0 & 0x100, a0 & 0x200
            if not affine and double:
                continue   # hidden
            if "--no-fog" in sys.argv and (a0 >> 10) & 3 == 1:
                continue   # semi-transparent: fog, clouds
            shape, size = a0 >> 14, a1 >> 14
            if (shape, size) not in OBJ_SIZES:
                continue
            w, h = OBJ_SIZES[(shape, size)]
            y0, x0 = a0 & 0xFF, a1 & 0x1FF
            if y0 >= 160:
                y0 -= 256
            if x0 >= 240:
                x0 -= 512
            bpp8 = bool(a0 & 0x2000)
            tile, p, palno = a2 & 0x3FF, (a2 >> 10) & 3, a2 >> 12
            bw, bh = (w * 2, h * 2) if (affine and double) else (w, h)
            if affine:
                m = (a1 >> 9) & 31
                pa, pb, pc, pd = [u16(oam, (m * 4 + k) * 8 + 6) for k in range(4)]
                pa, pb, pc, pd = [v - 0x10000 if v & 0x8000 else v for v in (pa, pb, pc, pd)]
            for yy in range(bh):
                y = y0 + yy
                if not 0 <= y < H:
                    continue
                for xx in range(bw):
                    x = x0 + xx
                    if not 0 <= x < W:
                        continue
                    if affine:
                        dx, dy = xx - bw // 2, yy - bh // 2
                        sx = (pa * dx + pb * dy) // 256 + w // 2
                        sy = (pc * dx + pd * dy) // 256 + h // 2
                        if not (0 <= sx < w and 0 <= sy < h):
                            continue
                    else:
                        sx, sy = xx, yy
                        if a1 & 0x1000:
                            sx = w - 1 - sx
                        if a1 & 0x2000:
                            sy = h - 1 - sy
                    tpr = w // 8 * (2 if bpp8 else 1)
                    t = tile + (sy // 8) * tpr + (sx // 8) * (2 if bpp8 else 1)
                    v = tile_pixel(vram, 0x10000, t, sx % 8, sy % 8, bpp8)
                    if v:
                        c = color(pal, 256 + (v if bpp8 else palno * 16 + v))
                        put(x, y, p * 2 + 0.5 + i * 0.0001, c)   # lower OAM index = smaller value = in front

    pix = [[out[y][x] or backdrop for x in range(W)] for y in range(H)]
    if "win" in d:
        apply_windows(d, pix, reg, backdrop)
    im = Image.new("RGB", (W, H))
    im.putdata([pix[y][x] for y in range(H) for x in range(W)])
    return im


def apply_windows(d, pix, reg, backdrop):
    """Windows from a "win" dump (WIN0H, WIN1H per scanline, as the Haluna transitions set them).
    Simplified: a window either shows the layers or only the backdrop, and its colour effect
    (lighten/darken by BLDY) is applied to the whole pixel."""
    win, dispcnt, winin, winout = d["win"], reg(0), reg(0x48), reg(0x4A)
    bldcnt, bldy = reg(0x50), min(16, reg(0x54) & 31)
    effect = (bldcnt >> 6) & 3
    for y in range(H):
        spans = []
        for k in range(2):
            if dispcnt & (0x2000 << k):
                h = u16(win, (y * 2 + k) * 2)
                spans.append((h >> 8, h & 0xFF, (winin >> (8 * k)) & 0x3F))
            else:
                spans.append(None)
        for x in range(W):
            mask = winout & 0x3F
            for sp in spans:
                if sp and sp[0] <= x < sp[1]:
                    mask = sp[2]
                    break
            if not mask & 0x1F:
                pix[y][x] = backdrop
            if mask & 0x20 and effect in (2, 3):
                r, g, b = pix[y][x]
                if effect == 2:
                    pix[y][x] = tuple(c + (255 - c) * bldy // 16 for c in (r, g, b))
                else:
                    pix[y][x] = tuple(c - c * bldy // 16 for c in (r, g, b))


def main():
    log, outdir = sys.argv[1], sys.argv[2]
    scale = int(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 1
    os.makedirs(outdir, exist_ok=True)
    for tag, d in parse(log):
        if not all(k in d for k in ("io", "pal", "oam", "vram")):
            continue
        im = render(d)
        if scale > 1:
            im = im.resize((W * scale, H * scale), Image.NEAREST)
        path = os.path.join(outdir, tag + ".png")
        im.save(path)
        print(path)


if __name__ == "__main__":
    main()
