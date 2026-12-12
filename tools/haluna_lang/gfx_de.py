#!/usr/bin/env python3
"""
Pokemon Legenden Haluna - German versions of graphics with English lettering.

Some labels are drawn into the graphics themselves (summary headers, type icons, trainer card,
money label, ...). This tool copies those PNGs to graphics/haluna_de/<same path> and redraws
each label in German with the game's small font (bold, with the usual shadow), keeping the
palette. The game loads the German file when the language option is German (see
include/haluna_lang.h: HALUNA_GFX).

    python3 tools/haluna_lang/gfx_de.py          # writes graphics/haluna_de/...

Each label: (x, y, w, h) = the box the English text sits in. The tool removes the old text
(pixels in the label's text and shadow colours are replaced by the row's background colour)
and centres the German text where the old text was.
"""
import os
import sys
from collections import Counter

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "graphics", "haluna_de")
sys.path.insert(0, os.path.dirname(__file__))
import lang  # noqa: E402

FONT = Image.open(os.path.join(ROOT, "graphics", "fonts", "latin_small.png"))
UMLAUT_BASE = {"Ä": "A", "Ö": "O", "Ü": "U"}

# file -> [(x, y, w, h, German text)]
TYPES = ["normal", "fight", "flying", "poison", "ground", "rock", "bug", "ghost", "steel", "mystery",
         "fire", "water", "grass", "electric", "psychic", "ice", "dragon", "dark", "fairy", "stellar", "none"]
TYPE_DE = {"normal": "NORMAL", "fight": "KAMPF", "flying": "FLUG", "poison": "GIFT", "ground": "BODEN",
           "rock": "GESTEIN", "bug": "KÄFER", "ghost": "GEIST", "steel": "STAHL", "fire": "FEUER",
           "water": "WASSER", "grass": "PFLANZE", "electric": "ELEKTRO", "psychic": "PSYCHO", "ice": "EIS",
           "dragon": "DRACHE", "dark": "UNLICHT", "fairy": "FEE", "stellar": "STELLAR"}

LABELS = {
    "graphics/summary_screen/tiles.png": [
        (0, 64, 72, 8, "PROFIL"), (0, 72, 72, 8, "FÄHIGKEIT"), (0, 88, 72, 8, "STATUS"),
        (0, 96, 72, 8, "ATTACKEN"), (0, 104, 80, 8, "BESCHREIBUNG"), (0, 112, 80, 8, "TRAINER-MEMO"),
        (72, 64, 56, 8, "ITEM"), (72, 72, 56, 8, "BAND"), (72, 80, 56, 8, "WERTE"), (72, 88, 56, 8, "EP"),
        (80, 96, 48, 8, "EFFEKT"),
    ],
    "graphics/interface/menu_info.png": [
        (32, 0, 32, 16, "FEE"),
        (0, 16, 32, 16, "NORMAL"), (32, 16, 32, 16, "FEUER"), (64, 16, 32, 16, "WASSER"), (96, 16, 32, 16, "PFLANZE"),
        (0, 32, 32, 16, "ELEKTRO"), (32, 32, 32, 16, "GESTEIN"), (64, 32, 32, 16, "BODEN"), (96, 32, 32, 16, "EIS"),
        (0, 48, 32, 16, "FLUG"), (32, 48, 32, 16, "KAMPF"), (64, 48, 32, 16, "GEIST"), (96, 48, 32, 16, "KÄFER"),
        (0, 64, 32, 16, "GIFT"), (32, 64, 32, 16, "PSYCHO"), (64, 64, 32, 16, "STAHL"), (96, 64, 32, 16, "UNLICHT"),
        (0, 80, 32, 16, "DRACHE"),
        (64, 80, 40, 16, "#TYP"), (0, 96, 40, 16, "#STÄRKE"), (64, 96, 40, 16, "#GENAU"),
        (0, 112, 40, 16, "#AP"), (64, 112, 40, 16, "#EFFEKT"),
    ],
    "graphics/trainer_card/tiles.png": [
        (48, 0, 48, 8, "ORDEN"), (0, 64, 92, 16, "!TRAINERPASS"),
    ],
    "graphics/naming_screen/back_button.png": [
        (8, 4, 25, 9, "=~LÖSCH"), (4, 17, 33, 5, "=%B-TASTE"),
    ],
    "graphics/naming_screen/page_swap_upper.png": [(0, 0, 24, 8, "=*~ABC")],
    "graphics/naming_screen/page_swap_lower.png": [(0, 0, 24, 8, "=*~abc")],
    "graphics/naming_screen/page_swap_others.png": [(0, 0, 24, 8, "=*~123")],
    # Pokedex: screen select bar, start menu (left-aligned items), search menu
    "graphics/pokedex/menu.png": [
        (16, 20, 24, 10, "=[f,d,c]~KARTE"), (48, 20, 38, 10, "=[f,d,c]~RUF"), (88, 20, 38, 10, "=[f,d,c]~GRÖSSE"),
        (17, 36, 40, 10, "~ZURÜCK"), (62, 36, 41, 10, "=[f,2,b]~ZURÜCK"),
        (0, 50, 72, 11, "<~ZUR LISTE"), (0, 66, 72, 11, "<~LISTENANFANG"), (0, 82, 72, 11, "<~LISTENENDE"),
        (0, 98, 88, 11, "<~ZUM POKéDEX"), (0, 114, 88, 11, "<~SCHLIESSEN"),
    ],
    "graphics/pokedex/interface.png": [   # list screen sprites (32 px wide, so in place)
        (0, 82, 32, 12, "~SUCHE"), (0, 114, 32, 12, "~MENÜ"), (0, 323, 32, 10, "~HALUNA"),
    ],
    "graphics/pokedex/search_menu.png": [
        (5, 20, 31, 8, "~MODUS"), (45, 20, 31, 8, "~FOLGE"), (85, 20, 31, 8, "~NAME"),
        (5, 36, 31, 8, "~FARBE"), (45, 36, 31, 8, "~TYP"), (85, 36, 38, 8, "~ZURÜCK"),
        (45, 52, 31, 8, "~WECHSEL"), (85, 52, 38, 8, "~SUCHEN"),
    ],
    "graphics/shop/money.png": [
        (0, 0, 32, 16, "%GELD"),
    ],
}
# Labels spread over tiles that are not next to each other in the sheet: the tiles (rows of
# tile numbers, 16 tiles per sheet row) are put together, the label is redrawn, the tiles go back.
TILE_LABELS = {
    "graphics/pokemon_storage/menu.png": [
        ([[*range(0x28, 0x30), 0x66], [*range(0x38, 0x40), 0x67]], (2, 2, 68, 12), "~TEAM-POKéMON"),
        ([[0x4c, 0x4d, 0x4e, 0x4f, *range(0x70, 0x75)], [*range(0x5c, 0x60), *range(0x80, 0x85)]],
         (4, 4, 62, 9), "~SCHLIESSEN"),
        ([[*range(0x75, 0x7e)], [*range(0x85, 0x8e)]], (4, 4, 62, 9), "!~SCHLIESSEN"),
        ([[0x49, 0x4a, 0x4b, 0x69], [0x59, 0x5a, 0x5b, 0x6a]], (0, 3, 31, 9), "~ZURÜCK"),
    ],
}

# "PKMN DATA" (PC, top left) has its own big gradient font: "DATA" becomes "INFO"
BIG = {"I": ["##"] * 6,
       "N": ["##..##", "###.##", "######", "##.###", "##..##", "##..##"],
       "F": ["#####", "##...", "####.", "##...", "##...", "##..."],
       "O": [".###.", "##.##", "##.##", "##.##", "##.##", ".###."]}


def pkmn_info(im):
    x0, x1, top = 8 + 33, 8 + 60, 6   # the word DATA (sheet pixels), first letter row
    grad = [im.getpixel((8 + 35, top + r)) for r in range(6)]   # left stroke of the D
    bg, outline = im.getpixel((8 + 33, 4)), im.getpixel((8 + 34, 6))
    for yy in range(5, 14):
        for xx in range(x0, x1):
            im.putpixel((xx, yy), bg)
    mask, cx = {}, 0
    for ch in "INFO":
        for r, line in enumerate(BIG[ch]):
            for gx, v in enumerate(line):
                if v == "#":
                    mask[(cx + gx, r)] = grad[r]
        cx += len(BIG[ch][0]) + 1
    ox = x0 + 2
    for px, py in mask:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                im.putpixel((ox + px + dx, top + py + dy), outline)
    for (px, py), c in mask.items():
        im.putpixel((ox + px, top + py), c)


# Labels on a screen made of a tile sheet and a tilemap (32x32 entries) that reuses tiles in
# many places: the screen is put together, the labels are redrawn on it, and it is cut back
# into tiles. Tiles that changed are added to the end of the sheet and the German tilemap
# points to them (graphics/haluna_de/<same paths>). (x, y, w, h) are screen pixels.
SCREEN_LABELS = {
    ("graphics/dexnav/gui_tiles.png", "graphics/dexnav/gui_tilemap.bin"): [
        (9, 13, 44, 9, "<~WASSER"), (34, 119, 80, 9, "<~VERSTECKT"), (168, 19, 50, 8, "=SUCHEN"),
        (162, 37, 74, 8, "<~POKéMON"), (162, 61, 74, 8, "<~TYP"), (162, 85, 74, 8, "<~SUCHSTUFE"),
        (162, 109, 74, 8, "<~VERST. FÄHIGKEIT"), (162, 133, 74, 8, "<~AKTUELLE KETTE"),
    ],
}


def screen_labels(tiles_path, map_path, labels):
    import struct
    sheet = Image.open(os.path.join(ROOT, tiles_path))
    raw = open(os.path.join(ROOT, map_path), "rb").read()
    entries = list(struct.unpack("<%dH" % (len(raw) // 2), raw))
    per_row = sheet.width // 8
    count = per_row * (sheet.height // 8)

    def get_tile(i):
        return sheet.crop(((i % per_row) * 8, (i // per_row) * 8, (i % per_row) * 8 + 8, (i // per_row) * 8 + 8))

    screen = Image.new("P", (256, 8 * (len(entries) // 32)))
    screen.putpalette(sheet.getpalette())
    for k, v in enumerate(entries):
        t = get_tile(v & 0x3FF)
        if v & 0x400:
            t = t.transpose(Image.FLIP_LEFT_RIGHT)
        if v & 0x800:
            t = t.transpose(Image.FLIP_TOP_BOTTOM)
        screen.paste(t, ((k % 32) * 8, (k // 32) * 8))
    before = screen.copy()
    for x, y, w, h, text in labels:
        redraw(screen, x, y, w, h, text)
    new_tiles = []
    known = {get_tile(i).tobytes(): i for i in range(count)}
    for k, v in enumerate(entries):
        box = ((k % 32) * 8, (k // 32) * 8, (k % 32) * 8 + 8, (k // 32) * 8 + 8)
        t = screen.crop(box)
        if t.tobytes() == before.crop(box).tobytes():
            continue
        if t.tobytes() not in known:
            known[t.tobytes()] = count + len(new_tiles)
            new_tiles.append(t)
        entries[k] = (v & 0xF000) | known[t.tobytes()]
    rows = (count + len(new_tiles) + per_row - 1) // per_row
    out = Image.new("P", (sheet.width, rows * 8))
    out.putpalette(sheet.getpalette())
    out.paste(sheet, (0, 0))
    for n, t in enumerate(new_tiles):
        i = count + n
        out.paste(t, ((i % per_row) * 8, (i // per_row) * 8))
    save(out, tiles_path)
    path = os.path.join(OUT, os.path.relpath(map_path, "graphics"))
    open(path, "wb").write(struct.pack("<%dH" % len(entries), *entries))
    print("gfx_de:", os.path.relpath(path, ROOT), f"({len(new_tiles)} new tiles)")


# Labels inside sprites whose tiles are stored one after the other (1D) in a sheet that is
# narrower than the sprite: (sheet, first tile, sprite width and height in tiles, (x, y, w, h)
# inside the sprite, text). Sprites as wide as the sheet are simply in LABELS.
# area screen: three 32x32 sprites stacked in a 32 px wide sheet, shown side by side
AREA_UNKNOWN_GRID = [[(4 * i + r) * 4 + c for i in range(3) for c in range(4)] for r in range(4)]
TILE_LABELS["graphics/pokedex/area_unknown.png"] = [(AREA_UNKNOWN_GRID, (6, 10, 76, 11), "=[1,2,a]~GEBIET UNBEKANNT")]

SPRITE_LABELS = {
    "graphics/pokedex/interface.png": [
        (64, 8, 4, (0, 0, 64, 16), "~GESEHEN"), (96, 8, 4, (0, 0, 64, 16), "~GEFANGEN"),
    ],
}


def sprite_label(im, first, wt, ht, box, text):
    per_row = im.width // 8
    pos = lambda t: ((t % per_row) * 8, (t // per_row) * 8)
    part = Image.new("P", (wt * 8, ht * 8))
    part.putpalette(im.getpalette())
    for k in range(wt * ht):
        x0, y0 = pos(first + k)
        part.paste(im.crop((x0, y0, x0 + 8, y0 + 8)), ((k % wt) * 8, (k // wt) * 8))
    redraw(part, *box, text)
    for k in range(wt * ht):
        im.paste(part.crop(((k % wt) * 8, (k // wt) * 8, (k % wt) * 8 + 8, (k // wt) * 8 + 8)), pos(first + k))


def tile_label(im, grid, box, text):
    w, h = len(grid[0]) * 8, len(grid) * 8
    part = Image.new("P", (w, h))
    part.putpalette(im.getpalette())
    per_row = im.width // 8
    pos = lambda t: ((t % per_row) * 8, (t // per_row) * 8)
    for r, row in enumerate(grid):
        for k, t in enumerate(row):
            part.paste(im.crop((*pos(t), pos(t)[0] + 8, pos(t)[1] + 8)), (k * 8, r * 8))
    redraw(part, *box, text)
    for r, row in enumerate(grid):
        for k, t in enumerate(row):
            im.paste(part.crop((k * 8, r * 8, k * 8 + 8, r * 8 + 8)), pos(t))


for t in TYPES:
    if t in TYPE_DE:
        LABELS[f"graphics/types/{t}.png"] = [(0, 0, 32, 16, TYPE_DE[t])]


def glyph(ch):
    """7-row mask (list of strings of 0/1) of a capital letter of the small font; umlauts squeezed
    into the same height (dots on top, one row of the letter dropped)."""
    base = UMLAUT_BASE.get(ch, ch)
    lang.char_width("a")
    b = lang._charmap[base]
    gx, gy = (b % 16) * 16, (b // 16) * 16
    w = 8
    rows = [[1 if FONT.getpixel((gx + x, gy + y)) == 1 else 0 for x in range(w)] for y in range(4, 11)]
    if ch in UMLAUT_BASE:
        cols = [x for x in range(w) if any(r[x] for r in rows)]
        left, right = min(cols), max(cols)
        dots = [0] * w
        dots[left] = dots[right] = 1
        rows = [dots, [0] * w] + [rows[i] for i in (0, 1, 3, 5, 6)]   # dots, gap, a 5-row letter
    xs = [x for x in range(w) if any(r[x] for r in rows)]
    if not xs:   # space
        return [[0, 0, 0]] * 7
    return [r[min(xs):max(xs) + 1] for r in rows]


def render(text, bold=True, gap=1):
    """Returns (width, mask, shadow) for the text: mask/shadow are sets of (x, y)."""
    x = 0
    mask = set()
    for ch in text:
        if ch == " ":
            x += 3
            continue
        g = glyph(ch)
        gw = len(g[0])
        for y, row in enumerate(g):
            for gx, v in enumerate(row):
                if v:
                    mask.add((x + gx, y))
                    if bold:
                        mask.add((x + gx + 1, y))
        x += gw + (1 if bold else 0) + gap
    w = x - gap
    shadow = {(px + 1, py + 1) for px, py in mask} - mask
    return w, mask, shadow


def label_colours(im, x, y, w, h, dark_text=False):
    """(fg, shadow) palette indices of the old text. fg: the brightest colour (darkest with
    dark_text); shadow: the colour most often found one pixel down-right of an fg pixel."""
    pal = im.getpalette()
    lum = lambda i: pal[3 * i] * 3 + pal[3 * i + 1] * 6 + pal[3 * i + 2]
    cnt = Counter(im.getpixel((xx, yy)) for xx in range(x, x + w) for yy in range(y, y + h))
    pick = min if dark_text else max
    fg = pick((i for i in cnt if cnt[i] > 3), key=lum)
    near = Counter()
    for xx in range(x, x + w - 1):
        for yy in range(y, y + h - 1):
            if im.getpixel((xx, yy)) == fg and im.getpixel((xx + 1, yy + 1)) != fg:
                near[im.getpixel((xx + 1, yy + 1))] += 1
    sh = near.most_common(1)[0][0]
    return fg, sh


def redraw_pill(im, x, y, w, h, text):
    """Labels on a dark bar (move info: TYPE, POWER, ...): thin white letters with a dark
    outline sitting on the bar. The bar is redrawn clean, then the text goes on top."""
    rows = {yy: [xx for xx in range(x, x + w) if im.getpixel((xx, yy)) != 0]
            for yy in range(y, y + h)}
    bar = [yy for yy in rows if im.getpixel((x + 1, yy)) != 0]   # rows the bar reaches the left end
    col = im.getpixel((x + 1, bar[len(bar) // 2]))
    fg = Counter(im.getpixel((xx, yy)) for yy in rows for xx in rows[yy]
                 if im.getpixel((xx, yy)) != col).most_common(1)[0][0]
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            im.putpixel((xx, yy), 0)
    for yy in bar:   # bar shape: rounded ends on the first and last row
        lo, hi = (x + 1, x + w - 2) if yy in (bar[0], bar[-1]) else (x, x + w - 1)
        for xx in range(lo, hi + 1):
            im.putpixel((xx, yy), col)
    tw, mask, _ = render(text, bold=False)
    if tw > w - 4:
        tw, mask, _ = render(text, bold=False, gap=0)
    if tw > w - 2:
        raise SystemExit(f"gfx_de: '{text}' is {tw} px, the label has {w}")
    ox, oy = x + (w - tw) // 2, bar[0] - 1
    outline = {(px + dx, py + dy) for px, py in mask for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - mask
    for px, py in outline:
        im.putpixel((ox + px, oy + py), col)
    for px, py in mask:
        im.putpixel((ox + px, oy + py), fg)


# 5-row letters for the shop's money label (the original uses its own tiny gradient font)
TINY = {"G": [".###", "#...", "#.##", "#..#", ".###"], "E": ["###", "#..", "###", "#..", "###"],
        "L": ["#..", "#..", "#..", "#..", "###"], "D": ["###.", "#..#", "#..#", "#..#", "###."],
        "B": ["##.", "#.#", "##.", "#.#", "##."], "T": ["###", ".#.", ".#.", ".#.", ".#."],
        "A": [".#.", "#.#", "###", "#.#", "#.#"], "S": [".##", "#..", ".#.", "..#", "##."],
        "-": ["..", "..", "##", "..", ".."]}


def redraw_tiny(im, x, y, w, h, text):
    """Money label: 5-row letters with a colour gradient (taken row by row from the old text)
    and a one-pixel outline."""
    rows = [yy for yy in range(y, y + h) if any(im.getpixel((xx, yy)) for xx in range(x, x + w))]
    top = rows[0] + 1   # first letter row (rows[0] is the outline)
    outline_col = im.getpixel((x + 3, rows[0]))
    grad = [Counter(im.getpixel((xx, top + r)) for xx in range(x, x + w)
                    if im.getpixel((xx, top + r)) not in (0, outline_col)).most_common(1)[0][0] for r in range(5)]
    mask, cx = {}, 0
    for ch in text:
        for r, line in enumerate(TINY[ch]):
            for gx, v in enumerate(line):
                if v == "#":
                    mask[(cx + gx, r)] = grad[r]
        cx += len(TINY[ch][0]) + 1
    tw = cx - 1
    ox = x + (w - tw) // 2
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            im.putpixel((xx, yy), 0)
    for px, py in mask:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                im.putpixel((ox + px + dx, top + py + dy), outline_col)
    for (px, py), c in mask.items():
        im.putpixel((ox + px, top + py), c)


def redraw(im, x, y, w, h, text, small=False):
    if text.startswith("="):   # "=": plain label: clear the box (each row in its left pixel's colour)
        text = text[1:]   # then "*": one background colour (the commonest), "~": thin letters,
        fg, sh = label_colours(im, x, y, w, h)   # "%": the tiny 5-row font
        explicit = None
        if text.startswith("["):   # "[fg,shadow,background]" palette indices (hex), when guessing fails
            spec, text = text[1:].split("]", 1)
            explicit = [int(v, 16) for v in spec.split(",")]
            fg, sh = explicit[0], explicit[1]
        flat = text.startswith("*") or explicit is not None
        text = text.lstrip("*")
        common = Counter(im.getpixel((xx, yy)) for xx in range(x, x + w) for yy in range(y, y + h)
                         if im.getpixel((xx, yy)) not in (fg, sh)).most_common(1)
        common = common[0][0] if common else im.getpixel((x, y))
        if explicit:
            common = explicit[2]
        for yy in range(y, y + h):
            c = common if flat else im.getpixel((x, yy))
            for xx in range(x, x + w):
                im.putpixel((xx, yy), c)
        if text.startswith("%"):
            mask, cx = set(), 0
            for ch in text[1:]:
                for r, line in enumerate(TINY[ch]):
                    mask |= {(cx + gx, r) for gx, v in enumerate(line) if v == "#"}
                cx += len(TINY[ch][0]) + 1
            tw = cx - 1
        elif text.startswith("~"):
            tw, mask, _ = render(text[1:], bold=False)
            if tw > w:
                tw, mask, _ = render(text[1:], bold=False, gap=0)
        else:
            tw, mask, _ = render(text, bold=True)
        if tw > w:
            raise SystemExit(f"gfx_de: '{text}' is {tw} px, the label has {w}")
        ox, oy = x + (w - tw) // 2, y
        if flat:   # with the shadow one pixel down-right, like the original
            for px, py in {(px + 1, py + 1) for px, py in mask} - mask:
                if ox + px < x + w and oy + py < y + h:
                    im.putpixel((ox + px, oy + py), sh)
        for px, py in mask:
            im.putpixel((ox + px, oy + py), fg)
        return True
    if text.startswith("%"):   # "%": the tiny gradient font of the money label
        return redraw_tiny(im, x, y, w, h, text[1:])
    if text.startswith("#"):   # "#": thin letters with an outline on a dark bar
        return redraw_pill(im, x, y, w, h, text[1:])
    left = "<" in text[:3]   # "<": left-aligned at the old text's left edge
    text = text.replace("<", "", 1) if left else text
    dark = text.startswith("!")   # "!": dark letters on a light label (trainer card)
    small = small or "~" in text[:2]   # "~": thin letters
    text = text.lstrip("!~")
    fg, sh = label_colours(im, x, y, w, h, dark)
    old = [(xx, yy) for xx in range(x, x + w) for yy in range(y, y + h) if im.getpixel((xx, yy)) == fg]
    top = min(yy for _, yy in old) if old else y
    oldleft = min(xx for xx, _ in old) if old else x
    # text colours: fg, its shadow, and outline colours that only occur right next to fg pixels
    oldset = set(old)
    textcols = {fg, sh}
    cnt = Counter(im.getpixel((xx, yy)) for xx in range(x, x + w) for yy in range(y, y + h))
    for c in cnt:
        if c in textcols:
            continue
        pix = [(xx, yy) for xx in range(x, x + w) for yy in range(y, y + h) if im.getpixel((xx, yy)) == c]
        near = sum(1 for px, py in pix if any((px + dx, py + dy) in oldset for dx in (-1, 0, 1) for dy in (-1, 0, 1)))
        if near >= 0.9 * len(pix) and len(pix) < 4 * len(old):
            textcols.add(c)
    # remove the old text: each text pixel takes the colour of the nearest non-text pixel in its row
    istext = lambda xx, yy: im.getpixel((xx, yy)) in textcols and \
        any((xx + dx, yy + dy) in oldset for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2))
    mark = {(xx, yy) for xx in range(x, x + w) for yy in range(y, y + h) if istext(xx, yy)}
    fill = {}
    for xx, yy in mark:
        for d in list(range(2, w, 2)) + list(range(1, w, 2)):   # even first: keeps checker patterns
            for nx in (xx - d, xx + d):
                if x <= nx < x + w and (nx, yy) not in mark:
                    fill[(xx, yy)] = im.getpixel((nx, yy))
                    break
            if (xx, yy) in fill:
                break
    for (xx, yy), c in fill.items():
        im.putpixel((xx, yy), c)
    bold = not small
    tw, mask, shadow = render(text, bold)
    if tw > w - 2 and bold:
        tw, mask, shadow = render(text, bold=False)
        bold = False
    if tw > w - 2:   # last resort: letters one pixel closer
        tw, mask, shadow = render(text, bold=False, gap=0)
    if tw > w:
        raise SystemExit(f"gfx_de: '{text}' is {tw} px, the label has {w}")
    ox = oldleft if left else x + (w - tw) // 2
    oy = min(top, y + h - 8)
    for px, py in shadow:
        if x <= ox + px < x + w and y <= oy + py < y + h:
            im.putpixel((ox + px, oy + py), sh)
    for px, py in mask:
        if x <= ox + px < x + w and y <= oy + py < y + h:
            im.putpixel((ox + px, oy + py), fg)
    return bold


def berry_flavors():
    """Berry tag: the five flavor words. Their tiles 0x27-0x3F stand side by side on the screen (from x = 32)."""
    path = "graphics/bag/check_berry.png"
    im = Image.open(os.path.join(ROOT, path))
    per_row = im.width // 8
    place = lambda n: (n % per_row * 8, n // per_row * 8)
    strip = Image.new("P", (25 * 8, 8))
    strip.putpalette(im.getpalette())
    for n in range(25):
        x, y = place(0x27 + n)
        strip.paste(im.crop((x, y, x + 8, y + 8)), (n * 8, 0))
    fg, sh = label_colours(strip, 2, 0, 36, 8, dark_text=True)
    bg = Counter(strip.getdata()).most_common(1)[0][0]
    strip.paste(bg, (0, 0, 200, 8))
    for centre, text in ((52, "SCHARF"), (92, "TROCKEN"), (132, "SÜSS"), (172, "BITTER"), (212, "SAUER")):
        tw, mask, shadow = render(text, bold=False)
        if tw > 36:
            tw, mask, shadow = render(text, bold=False, gap=0)
        ox = centre - 32 - tw // 2
        for pixels, c in ((shadow, sh), (mask, fg)):
            for px, py in pixels:
                if 0 <= py < 8:
                    strip.putpixel((ox + px, py), c)
    for n in range(25):
        im.paste(strip.crop((n * 8, 0, n * 8 + 8, 8)), place(0x27 + n))
    save(im, path)


def main():
    import shutil
    berry_flavors()
    for t in TYPES:   # untranslated type icons too, the German icon sheet needs all of them
        if t not in TYPE_DE:
            os.makedirs(os.path.join(OUT, "types"), exist_ok=True)
            shutil.copy(os.path.join(ROOT, "graphics", "types", t + ".png"), os.path.join(OUT, "types", t + ".png"))
    for path, labels in LABELS.items():
        im = Image.open(os.path.join(ROOT, path))
        assert im.mode == "P", path
        for x, y, w, h, text in labels:
            redraw(im, x, y, w, h, text, small=(w <= 32 and h == 16))   # type icons: thin letters like the originals
        save(im, path)
    for path, labels in TILE_LABELS.items():
        im = Image.open(os.path.join(ROOT, path))
        for grid, box, text in labels:
            tile_label(im, grid, box, text)
        if path.endswith("pokemon_storage/menu.png"):
            pkmn_info(im)
        save(im, path)
    for path, labels in SPRITE_LABELS.items():
        im = Image.open(os.path.join(ROOT, os.path.join(OUT, os.path.relpath(path, "graphics"))
                                     if path in LABELS else path))
        for first, wt, ht, box, text in labels:
            sprite_label(im, first, wt, ht, box, text)
        save(im, path)
    for (tiles_path, map_path), labels in SCREEN_LABELS.items():
        screen_labels(tiles_path, map_path, labels)


def save(im, path):
    out = os.path.join(OUT, os.path.relpath(path, "graphics"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, transparency=im.info.get("transparency"))
    print("gfx_de:", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
