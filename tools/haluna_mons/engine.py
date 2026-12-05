"""Small pixel-art engine for the Haluna Pokémon.

A sprite is a list of primitives (ellipses, polygons, lines, pixels) painted with *regions*.
The engine paints them onto a label map and then adds the GBA look by itself:
  - a dark outline around the whole sprite,
  - a darker line where a part lies on top of another part,
  - a shadow band along the lower right edge and a light band along the upper left edge
    of every region (light comes from the upper left).
"""
from PIL import Image, ImageDraw


class Region:
    def __init__(self, base, shade=None, light=None, line=None, flat=False):
        self.base, self.shade, self.light, self.line, self.flat = base, shade, light, line, flat


# primitives: (kind, data, region, group)
def E(cx, cy, rx, ry, reg, g=None):
    return ('ell', (cx, cy, rx, ry), reg, g)


def P(pts, reg, g=None):
    return ('poly', tuple(pts), reg, g)


def L(pts, w, reg, g=None):
    return ('line', (tuple(pts), w), reg, g)


def X(x, y, reg, g=None):
    return ('px', (x, y), reg, g)


def mirror(prims, axis):
    """Mirror primitives at the vertical line x = axis (for symmetric parts)."""
    out = []
    for kind, d, reg, g in prims:
        if kind == 'ell':
            cx, cy, rx, ry = d
            out.append((kind, (2 * axis - cx, cy, rx, ry), reg, g))
        elif kind == 'poly':
            out.append((kind, tuple((2 * axis - x, y) for x, y in d), reg, g))
        elif kind == 'line':
            pts, w = d
            out.append((kind, (tuple((2 * axis - x, y) for x, y in pts), w), reg, g))
        else:
            out.append((kind, (2 * axis - d[0], d[1]), reg, g))
    return out


def render(prims, regions, size, scale=1.0, origin=(0, 0), shift=None, flip=False, outline=1):
    """Returns a size x size list of palette indices (0 = transparent)."""
    shift = shift or {}
    W = H = size
    ox, oy = origin
    names = []
    lab = Image.new('L', (W, H), 0)     # region number + 1
    zmap = Image.new('L', (W, H), 0)    # primitive number + 1
    dl, dz = ImageDraw.Draw(lab), ImageDraw.Draw(zmap)

    def tr(x, y, g):
        dx, dy = shift.get(g, (0, 0))
        return (ox + (x + dx) * scale, oy + (y + dy) * scale)

    for i, (kind, d, reg, g) in enumerate(prims):
        if reg not in names:
            names.append(reg)
        rid = names.index(reg) + 1
        z = i + 1
        if kind == 'ell':
            cx, cy, rx, ry = d
            x0, y0 = tr(cx - rx, cy - ry, g)
            x1, y1 = tr(cx + rx, cy + ry, g)
            box = [round(x0), round(y0), max(round(x0), round(x1) - 1), max(round(y0), round(y1) - 1)]
            dl.ellipse(box, fill=rid)
            dz.ellipse(box, fill=z)
        elif kind == 'poly':
            pts = [tuple(round(v) for v in tr(x, y, g)) for x, y in d]
            dl.polygon(pts, fill=rid)
            dz.polygon(pts, fill=z)
        elif kind == 'line':
            pts, w = d
            pts = [tuple(round(v) for v in tr(x, y, g)) for x, y in pts]
            ww = max(1, round(w * scale))
            dl.line(pts, fill=rid, width=ww)
            dz.line(pts, fill=z, width=ww)
        else:
            x, y = tr(d[0], d[1], g)
            dl.point((int(x), int(y)), fill=rid)
            dz.point((int(x), int(y)), fill=z)

    la, za = lab.load(), zmap.load()
    lbl = [[la[x, y] for x in range(W)] for y in range(H)]
    zz = [[za[x, y] for x in range(W)] for y in range(H)]
    grp = [p[3] for p in prims]
    out = [[0] * W for _ in range(H)]

    # bounding boxes of the primitives for the size of the shading bands
    ext = {}
    for y in range(H):
        for x in range(W):
            z = zz[y][x]
            if z:
                b = ext.setdefault(z, [x, y, x, y])
                b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)

    def same_part(x, y, nx, ny):
        """False when (nx,ny) is empty or a part that lies below the part at (x,y)."""
        if not (0 <= nx < W and 0 <= ny < H) or not lbl[ny][nx]:
            return False
        z, nz = zz[y][x], zz[ny][nx]
        if nz >= z:
            return True    # same primitive, or one lying on top of it: the part goes on below
        # an earlier primitive: the same part only if region and group match (tail line + tail tip)
        return lbl[ny][nx] == lbl[y][x] and grp[nz - 1] == grp[z - 1] and grp[z - 1] is not None

    for y in range(H):
        for x in range(W):
            r = lbl[y][x]
            if not r:
                continue
            reg = regions[names[r - 1]]
            col = reg.base
            if not reg.flat:
                b = ext[zz[y][x]]
                small = min(b[2] - b[0], b[3] - b[1]) + 1
                d = max(1, min(4, round(small * 0.16)))
                if reg.shade is not None and (not same_part(x, y, x + d, y + d) or not same_part(x, y, x, y + d + 1)):
                    col = reg.shade
                elif reg.light is not None and small >= 6 and not same_part(x, y, x - 2, y - 2) and same_part(x, y, x - 1, y - 1):
                    col = reg.light
            # line where this part lies on top of an earlier one
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < W and 0 <= ny < H and lbl[ny][nx] and zz[ny][nx] < zz[y][x] and not same_part(x, y, nx, ny):
                    if lbl[ny][nx] != r and reg.line is not None:
                        col = reg.line
                        break
                    if lbl[ny][nx] == r and reg.shade is not None:
                        col = reg.line if reg.line is not None else reg.shade
                        break
            out[y][x] = col

    if outline:
        res = [row[:] for row in out]
        for y in range(H):
            for x in range(W):
                if out[y][x]:
                    continue
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < W and 0 <= ny < H and out[ny][nx]:
                        res[y][x] = outline
                        break
        out = res
    if flip:
        out = [row[::-1] for row in out]
    return out


def paste(dst, src, x0, y0):
    for y, row in enumerate(src):
        for x, c in enumerate(row):
            if c and 0 <= y0 + y < len(dst) and 0 <= x0 + x < len(dst[0]):
                dst[y0 + y][x0 + x] = c


def blank(w, h):
    return [[0] * w for _ in range(h)]


def bbox(px):
    xs = [x for row in px for x, c in enumerate(row) if c]
    ys = [y for y, row in enumerate(px) if any(row)]
    return (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)


def to_image(px, palette):
    h, w = len(px), len(px[0])
    im = Image.new('P', (w, h))
    flat = []
    for c in palette:
        flat += list(c)
    flat += [0] * (768 - len(flat))
    im.putpalette(flat)
    im.putdata([c for row in px for c in row])
    return im


def write_jasc(path, palette):
    with open(path, 'w', newline='\r\n') as f:
        f.write('JASC-PAL\n0100\n16\n')
        for c in list(palette) + [(0, 0, 0)] * (16 - len(palette)):
            f.write('%d %d %d\n' % tuple(c))
