"""Small pixel-art engine for the Haluna Pokémon.

A sprite is a list of primitives (ellipses, polygons, lines, pixels) painted with *regions*.
The engine paints them onto a label map and then adds the GBA look by itself:
  - a dark outline around the whole sprite,
  - a darker line where a part lies on top of another part,
  - a shadow band along the lower right edge and a light band along the upper left edge
    of every region (light comes from the upper left).
Corners of polygons and joints of thick lines are rounded (smooth / spline), the shapes are painted
four times larger and scaled down, and every part is shaded like a soft, rounded body.
"""
import math

from PIL import Image, ImageDraw


class Region:
    def __init__(self, base, shade=None, light=None, line=None, flat=False, tex=None, detail=False):
        """tex: 'plates' (segment lines across a belly) or 'spots' (round spots in the shade color),
        drawn in the coordinates of each part, so they move with it in the animation.
        detail: painted on top after shading, only inside the sprite and only on parts of the same
        group (markings that never change the outline or the shading of the parts below)."""
        self.base, self.shade, self.light, self.line, self.flat, self.tex = base, shade, light, line, flat, tex
        self.detail = detail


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


EYE_REGIONS = ('eyew', 'iris', 'pupil', 'shine', 'dark')
VOLUME = True   # spherical shading for ellipses


def texture(reg, x, y, box, inside, col):
    """Gen-3 style markings: clean shapes, no noise. box = bounding box of the part."""
    w, h = box[2] - box[0] + 1, box[3] - box[1] + 1
    lx, ly = x - box[0], y - box[1]
    if reg.tex == 'plates':
        if h >= 10 and w >= 8 and ly % 3 == 0 and 2 <= ly <= h - 3 and inside(-2, 0) and inside(2, 0):
            return reg.line if reg.line is not None else reg.shade
    elif reg.tex == 'spots':
        if w >= 12 and h >= 10:
            # spots on a staggered grid, 2x2 with rounded look, only well inside the part
            cx = (lx + (3 if (ly // 6) % 2 else 0)) % 7
            cy = ly % 6
            if cx in (2, 3) and cy in (2, 3) and inside(-2, -2) and inside(2, 2) and inside(-2, 2) and inside(2, -2):
                return reg.shade
    return col


SS = 4                # shapes are painted this much larger, then scaled down
# parts that are sharp by nature keep (almost) all of their corners
SHARP = ('bolt', 'xbolt', 'star', 'spark', 'tooth', 'teeth', 'fang', 'claw', 'carve', 'glow')
CRYSTAL = ('salt', 'ice', 'gem', 'crystal')


def _angle(a, v, b):
    """Inner angle at v in degrees."""
    ax, ay, bx, by = a[0] - v[0], a[1] - v[1], b[0] - v[0], b[1] - v[1]
    la, lb = math.hypot(ax, ay), math.hypot(bx, by)
    if la < 1e-6 or lb < 1e-6:
        return 180.0
    return math.degrees(math.acos(max(-1.0, min(1.0, (ax * bx + ay * by) / (la * lb)))))


def _toward(v, o, d):
    ln = math.hypot(o[0] - v[0], o[1] - v[1]) or 1
    return (v[0] + (o[0] - v[0]) * d / ln, v[1] + (o[1] - v[1]) * d / ln)


def smooth(pts, reg):
    """Rounds the corners of a polygon: wide corners become full curves, tips stay pointed but soft."""
    if reg in SHARP:
        return list(pts)
    pts = [p for i, p in enumerate(pts) if math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 1e-6]
    n = len(pts)
    if n < 3:
        return list(pts)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    if max(max(xs) - min(xs), max(ys) - min(ys)) < 10 and any(_angle(pts[i - 1], pts[i], pts[(i + 1) % n]) < 60 for i in range(n)) and n > 4:
        return list(pts)        # small signs (bolts, stars) need every corner
    k = 0.35 if reg in CRYSTAL else 1.0
    out = []
    for i, v in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        side = min(math.hypot(a[0] - v[0], a[1] - v[1]), math.hypot(b[0] - v[0], b[1] - v[1]))
        ang = _angle(a, v, b)
        if ang > 165:
            out.append(v)
            continue
        if ang > 115:
            d, push = side * 0.5 * k, 0.4        # the curve bulges back out to where the corner was
        elif ang > 60:
            d, push = min(side * 0.42, 7) * k, 0.15
        else:
            d, push = min(side * 0.2, 2) * k, 0.0
        p, q = _toward(v, a, d), _toward(v, b, d)
        cx = v[0] + (v[0] - (p[0] + q[0]) / 2) * push
        cy = v[1] + (v[1] - (p[1] + q[1]) / 2) * push
        for j in range(7):
            t = j / 6
            out.append(((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * cx + t * t * q[0],
                        (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * cy + t * t * q[1]))
    return out


def spline(pts):
    """A soft curve through the points of a line; zigzag lines (sharp turns) stay as they are."""
    n = len(pts)
    if n < 3 or any(_angle(pts[i - 1], pts[i], pts[i + 1]) < 80 for i in range(1, n - 1)):
        return list(pts)
    out = []
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        for j in range(8):
            t = j / 8
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    return out + [pts[-1]]


NEAR = sorted(((x * x + y * y) ** 0.5, x, y) for x in range(-9, 10) for y in range(-9, 10) if 0 < x * x + y * y <= 81)


def relief(mask, own, W, H):
    """(distance to the edge, direction to it) for every pixel of own inside mask, and the half width."""
    out, top = {}, 1.0
    for x, y in own:
        best, sx, sy = None, 0.0, 0.0
        for d, dx, dy in NEAR:
            if best is not None and d > best + 0.8:
                break
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H) or not mask[nx, ny]:
                best = d if best is None else best
                sx += dx / d
                sy += dy / d
        ln = math.hypot(sx, sy)
        out[x, y] = (best or 9.0, sx / ln if ln > 1e-6 else 0.0, sy / ln if ln > 1e-6 else 0.0)
        top = max(top, best or 9.0)
    return out, top


def render(prims, regions, size, scale=1.0, origin=(0, 0), shift=None, flip=False, outline=1):
    """Returns a size x size list of palette indices (0 = transparent)."""
    shift = shift or {}
    W = H = size
    ox, oy = origin
    details = [p for p in prims if regions[p[2]].detail]
    prims = [p for p in prims if not regions[p[2]].detail]
    names = []
    lab = Image.new('L', (W, H), 0)     # region number + 1
    zmap = Image.new('L', (W, H), 0)    # primitive number + 1
    dl, dz = ImageDraw.Draw(lab), ImageDraw.Draw(zmap)

    def tr(x, y, g):
        dx, dy = shift.get(g, (0, 0))
        return (ox + (x + dx) * scale, oy + (y + dy) * scale)

    ells = {}   # primitive number -> ellipse in pixels (for the shine spot)
    parts = {}  # (region, group) or primitive number -> mask of the whole part, also where it is covered

    def stamp(draw, rid, z, key):
        """Paints one shape in four times the size and scales it down."""
        big = Image.new('L', (W * SS, H * SS), 0)
        draw(ImageDraw.Draw(big))
        m = big.resize((W, H), Image.BOX).point(lambda v: 255 if v >= 122 else 0)
        lab.paste(rid, (0, 0), m)
        zmap.paste(z, (0, 0), m)
        if key not in parts:
            parts[key] = Image.new('L', (W, H), 0)
        parts[key].paste(255, (0, 0), m)

    def up(p):
        return (p[0] * SS, p[1] * SS)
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
            if min(rx, ry) * scale < 3.2 or reg in EYE_REGIONS:   # eyes, cheeks, toes: set pixel by pixel
                # the size is rounded on its own, so both eyes look the same wherever they stand
                w, h = max(1, round(x1 - x0)), max(1, round(y1 - y0))
                if reg == 'dark' and (w, h) == (3, 3):
                    h = 2
                bx, by = math.floor((x0 + x1 - w) / 2 + 0.5), math.floor((y0 + y1 - h) / 2 + 0.5)
                box = [bx, by, bx + w - 1, by + h - 1]
                for dr, v in ((dl, rid), (dz, z)):
                    if max(w, h) <= 3 and (reg in EYE_REGIONS or reg in ('glow', 'white')):     # a 3x3 ellipse would be a cross
                        dr.rectangle(box, fill=v)
                    else:
                        dr.ellipse(box, fill=v)
            else:
                stamp(lambda b: b.ellipse([x0 * SS, y0 * SS, x1 * SS - 1, y1 * SS - 1], fill=255), rid, z, (reg, g) if g else z)
            ells[z] = ((x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) / 2, abs(y1 - y0) / 2)
        elif kind == 'poly':
            pts = [tr(x, y, g) for x, y in smooth(d, reg)]
            # thin parts would lose pixels when scaled down: a fine outline keeps their width
            stamp(lambda b: (b.polygon([up((x + 0.5, y + 0.5)) for x, y in pts], fill=255),
                             b.line([up((x + 0.5, y + 0.5)) for x, y in pts + pts[:1]], fill=255, width=SS)), rid, z, (reg, g) if g else z)
        elif kind == 'line':
            pts, w = d
            pts = [tr(x, y, g) for x, y in spline(pts)]
            ww = w * scale
            if ww < 2:
                pts = [tuple(round(v) for v in p) for p in pts]
                dl.line(pts, fill=rid, width=max(1, round(ww)))
                dz.line(pts, fill=z, width=max(1, round(ww)))
            else:
                def draw(b):      # round ends and joints
                    q = [up((x + 0.5, y + 0.5)) for x, y in pts]
                    b.line(q, fill=255, width=round(ww * SS), joint='curve')
                    for x, y in q:
                        b.ellipse([x - ww * SS / 2, y - ww * SS / 2, x + ww * SS / 2, y + ww * SS / 2], fill=255)
                stamp(draw, rid, z, (reg, g) if g else z)
        else:
            x, y = tr(d[0], d[1], g)
            dl.point((int(x), int(y)), fill=rid)
            dz.point((int(x), int(y)), fill=z)

    la, za = lab.load(), zmap.load()
    lbl = [[la[x, y] for x in range(W)] for y in range(H)]
    zz = [[za[x, y] for x in range(W)] for y in range(H)]
    grp = [p[3] for p in prims]
    out = [[0] * W for _ in range(H)]
    regs = [[None] * W for _ in range(H)]

    # bounding boxes of the primitives for the size of the shading bands
    ext = {}
    for y in range(H):
        for x in range(W):
            z = zz[y][x]
            if z:
                b = ext.setdefault(z, [x, y, x, y])
                b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)

    # soft bodies: how far every pixel of a polygon or thick line is from the edge of its part
    own = {}
    for y in range(H):
        for x in range(W):
            z = zz[y][x]
            if z and z not in ells and not regions[names[lbl[y][x] - 1]].flat:
                own.setdefault(z, []).append((x, y))
    soft = {}
    for z, cells in own.items():
        key = (prims[z - 1][2], grp[z - 1]) if grp[z - 1] else z
        if key in parts:
            soft[z] = relief(parts[key].load(), cells, W, H)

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
            if not reg.flat and zz[y][x] in ells and VOLUME:
                # round parts: shading follows the form like in the GBA sprites
                ecx, ecy, erx, ery = ells[zz[y][x]]
                if erx >= 3 and ery >= 3:
                    u = (x + 0.5 - ecx) / erx
                    v = (y + 0.5 - ecy) / ery
                    edge = min(1.0, u * u + v * v)
                    nz = (1.0 - edge) ** 0.5           # the part as a dome: curved light and shadow
                    lit = -0.45 * u - 0.6 * v + 0.66 * nz   # light from the upper left front
                    if reg.shade is not None and (lit < 0.12 or (edge > 0.8 and lit < 0.35 and not same_part(x, y, x + 1, y + 1))):
                        col = reg.shade
                    elif reg.light is not None and lit > 0.9 and min(erx, ery) >= 4:
                        col = reg.light
                    else:
                        col = reg.base
                    VOL_DONE = True
                else:
                    VOL_DONE = False
            else:
                VOL_DONE = False
            if not reg.flat and not VOL_DONE and zz[y][x] in soft and soft[zz[y][x]][1] >= 2:
                cells, top = soft[zz[y][x]]
                d, dx, dy = cells[x, y]
                tilt = max(0.0, 1.0 - (d - 0.5) / min(top, 7.5))
                lit = -0.45 * dx * tilt - 0.6 * dy * tilt + 0.66 * (1.0 - tilt * tilt) ** 0.5
                if reg.shade is not None and lit < 0.24:
                    col = reg.shade
                elif reg.light is not None and lit > 0.88 and top >= 2.5:
                    col = reg.light
                VOL_DONE = True
            if not reg.flat and not VOL_DONE:
                b = ext[zz[y][x]]
                small = min(b[2] - b[0], b[3] - b[1]) + 1
                d = max(1, min(4, round(small * 0.16)))
                if reg.shade is not None and (not same_part(x, y, x + d, y + d) or not same_part(x, y, x, y + d + 1)):
                    col = reg.shade
                elif reg.light is not None and small >= 6 and not same_part(x, y, x - 2, y - 2) and same_part(x, y, x - 1, y - 1):
                    col = reg.light
                elif reg.light is not None and zz[y][x] in ells:
                    ecx, ecy, erx, ery = ells[zz[y][x]]
                    if erx >= 6 and ery >= 6:   # a shine spot on the upper left of round parts
                        u = (x + 0.5 - (ecx - 0.36 * erx)) / (0.32 * erx)
                        v = (y + 0.5 - (ecy - 0.4 * ery)) / (0.24 * ery)
                        if u * u + v * v <= 1.0:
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
            if reg.tex and col == reg.base:
                col = texture(reg, x, y, ext[zz[y][x]], lambda dx, dy: same_part(x, y, x + dx, y + dy), col)
            out[y][x] = col
            regs[y][x] = reg

    # details: flat markings on top, clipped to the sprite and to their group, never on the eyes
    for kind, d, reg, g in details:
        im = Image.new('L', (W, H), 0)
        di = ImageDraw.Draw(im)
        if kind == 'ell':
            cx, cy, rx, ry = d
            x0, y0 = tr(cx - rx, cy - ry, g)
            x1, y1 = tr(cx + rx, cy + ry, g)
            w, h = max(1, round(x1 - x0)), max(1, round(y1 - y0))
            if (w, h) == (3, 3):
                w = h = 2                    # spots, not crosses
            bx, by = math.floor((x0 + x1 - w) / 2 + 0.5), math.floor((y0 + y1 - h) / 2 + 0.5)
            di.ellipse([bx, by, bx + w - 1, by + h - 1], fill=1)
        elif kind == 'poly':
            di.polygon([tuple(round(v) for v in tr(x, y, g)) for x, y in d], fill=1)
        elif kind == 'line':
            pts, w = d
            di.line([tuple(round(v) for v in tr(x, y, g)) for x, y in pts], fill=1, width=max(1, round(w * scale)))
        else:
            x, y = tr(d[0], d[1], g)
            di.point((int(x), int(y)), fill=1)
        ia = im.load()
        col = regions[reg].base
        for y in range(H):
            for x in range(W):
                if ia[x, y] and lbl[y][x] and names[lbl[y][x] - 1] not in EYE_REGIONS \
                        and (g is None or grp[zz[y][x] - 1] == g):
                    out[y][x] = col

    if outline:
        res = [row[:] for row in out]
        for y in range(H):
            for x in range(W):
                if out[y][x]:
                    continue
                lit = None
                dark = False
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < W and 0 <= ny < H and out[ny][nx]:
                        if (nx > x or ny > y) and lit is None:
                            lit = regs[ny][nx]
                        if nx < x or ny < y:
                            dark = True
                if lit is not None or dark:
                    # selective outline: on the lit upper left side the outline takes the part's own
                    # dark color, on the shadow side it stays the dark outline color
                    if lit is not None and not dark and lit.line is not None:
                        res[y][x] = lit.line
                    else:
                        res[y][x] = outline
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
