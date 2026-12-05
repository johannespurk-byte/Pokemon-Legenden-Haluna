#!/usr/bin/env python3
"""
Pokemon Legenden Haluna - second language (German) for the English game.

The game text stays English in the sources. Translations live in tools/haluna_lang/de/*.txt,
keyed by the label of the English text:

    HalunaMuschelbucht_Text_Woman
    Was für ein schöner Tag am Strand!\\pDie Wilden Pokémon schlafen heute im Schatten.

    sText_Something    [raw]
    Exakt so übernehmen,\\nohne Umbruch.

Blocks are separated by blank lines; the first line is the label (optionally followed by
"[raw]" = keep the line breaks as written), the remaining lines are joined with spaces.
Without [raw] the text is wrapped for the message box: \\p starts a new box, lines are
broken at WRAP pixels with \\n for the second line and \\l for every further line.

`build` encodes every English text exactly like the game does (tools/preproc), hashes the
bytes (FNV-1a, up to EOS) and writes src/data/haluna_lang_de.h: a table sorted by hash that
src/haluna_lang.c searches at runtime when the language option is German. The hooks sit in
AddTextPrinter, StringExpandPlaceholders and GetStringWidth, so any text that is printed
unchanged from its English source is shown in German.

    python3 tools/haluna_lang/lang.py build      generate the table (done by `make` prerequisites too)
    python3 tools/haluna_lang/lang.py todo OUT   list English texts that still have no translation
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DE_DIR = os.path.join(ROOT, "tools", "haluna_lang", "de")
OUT = os.path.join(ROOT, "src", "data", "haluna_lang_de.h")
WRAP = 208

ASM_SOURCES = ["data/maps/Haluna*/scripts.inc", "data/scripts/haluna*.inc", "data/text/surf.inc",
               "data/text/birch_speech.inc"]
C_SOURCES = ["src/haluna_*.c", "src/strings.c", "src/battle_message.c", "src/battle_z_move.c", "src/main_menu.c", "src/option_menu.c",
             "src/start_menu.c", "src/item_use.c", "src/data/items.h",
             "src/data/region_map/region_map_entries.h"]

PLACEHOLDER_WIDTH = {"PLAYER": 42, "RIVAL": 42, "STR_VAR_1": 54, "STR_VAR_2": 54, "STR_VAR_3": 54,
                     "KUN": 0, "PKMN": 18}


def p(*a):
    return os.path.join(ROOT, *a)


# --------------------------------------------------------------------------------------------
# English sources
# --------------------------------------------------------------------------------------------
def extract():
    """label -> raw English string (as written in the source, escapes kept)."""
    texts = {}
    for pat in ASM_SOURCES:
        for f in sorted(glob.glob(p(pat))):
            lines = open(f, encoding="utf-8").read().split("\n")
            i = 0
            while i < len(lines):
                m = re.match(r"^([A-Za-z0-9_]+)::?\s*$", lines[i])
                if m and i + 1 < len(lines) and lines[i + 1].strip().startswith(".string"):
                    parts = []
                    j = i + 1
                    while j < len(lines) and lines[j].strip().startswith(".string"):
                        sm = re.match(r'\s*\.string\s+"(.*)"\s*$', lines[j])
                        parts.append(sm.group(1))
                        j += 1
                    s = "".join(parts)
                    if s.endswith("$"):
                        s = s[:-1]
                    texts.setdefault(m.group(1), s)
                    i = j
                    continue
                i += 1
    for pat in C_SOURCES:
        for f in sorted(glob.glob(p(pat))):
            src = open(f, encoding="utf-8").read()
            for m in re.finditer(r'\b([A-Za-z0-9_]+)\s*\[\s*\]\s*=\s*_\(((?:\s*"(?:[^"\\]|\\.)*")+)\s*\)', src):
                s = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2)))
                texts.setdefault(m.group(1), s)
            # battle strings: [STRINGID_X] = COMPOUND_STRING("...") is keyed by the string id
            for m in re.finditer(r'\[(STRINGID_[A-Z0-9_]+)\]\s*=\s*COMPOUND_STRING\(((?:\s*"(?:[^"\\]|\\.)*")+)\s*\)', src):
                s = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2)))
                texts.setdefault(m.group(1), s)
            # other COMPOUND_STRINGs inside tables have no stable name, so the text itself is the key
            for m in re.finditer(r'COMPOUND_STRING\(((?:\s*"(?:[^"\\]|\\.)*")+)\s*\)', src):
                s = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1)))
                texts.setdefault("=" + s, s)
    return texts


def encode(strings):
    """Encode raw strings with tools/preproc exactly like the build does; returns byte lists."""
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "t.c")
        with open(src, "w", encoding="utf-8") as f:
            for i, s in enumerate(strings):
                f.write(f'const u8 s{i}[] = _("{s}");\n')
        out = subprocess.run([p("tools", "preproc", "preproc"), src, p("charmap.txt")],
                             capture_output=True, text=True, check=True).stdout
    res = []
    for line in out.split("\n"):
        m = re.match(r"const u8 s(\d+)\[\] = \{(.*)\};", line)
        if m:
            res.append([int(x, 16) for x in m.group(2).split(",") if x.strip()])
    assert len(res) == len(strings), (len(res), len(strings))
    return res


def fnv(b):
    h = 0x811C9DC5
    for c in b:
        if c == 0xFF:
            break
        h ^= c
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


# --------------------------------------------------------------------------------------------
# German
# --------------------------------------------------------------------------------------------
def load_de():
    de = {}
    raw = set()
    for f in sorted(glob.glob(os.path.join(DE_DIR, "*.txt"))):
        for block in re.split(r"\n\s*\n", open(f, encoding="utf-8").read()):
            lines = [l.rstrip() for l in block.strip().split("\n") if l.strip() and not l.startswith("#")]
            if not lines:
                continue
            head = lines[0].strip()
            israw = head.endswith(" [raw]")
            ispad = head.endswith(" [pad]")
            label = head[:-6] if (israw or ispad) else head
            if label in de:
                raise SystemExit(f"lang: {label} translated twice ({f})")
            de[label] = " ".join(l.strip() for l in lines[1:])
            if israw:
                raw.add(label)
            if ispad:
                PAD.add(label)
    # label<TAB>German tables (kept exactly as written, e.g. battle texts that the game wraps itself)
    for f in sorted(glob.glob(os.path.join(DE_DIR, "*.tsv"))):
        if os.path.basename(f).startswith("names"):
            continue
        for line in open(f, encoding="utf-8"):
            line = line.rstrip("\n")
            if not line or line.startswith("#") or "\t" not in line:
                continue
            label, text = line.split("\t", 1)
            if label in de:
                raise SystemExit(f"lang: {label} translated twice ({f})")
            de[label] = text
            raw.add(label)
    return de, raw


PAD = set()          # Island Pad speech bubble: narrow font, PAD_WRAP pixels, at most two lines
PAD_WRAP = 172
_widths = {}
_charmap = None
_font = ["Normal"]


def char_width(ch):
    global _charmap
    if _font[0] not in _widths:
        src = open(p("src", "fonts.c"), encoding="utf-8").read()
        m = re.search(r"gFont%sLatinGlyphWidths\[\] = \{(.*?)\};" % _font[0], src, re.S)
        _widths[_font[0]] = [int(x) for x in re.findall(r"\d+", m.group(1))]
    if _charmap is None:
        _charmap = {}
        for line in open(p("charmap.txt"), encoding="utf-8"):
            m = re.match(r"^'(.+)'\s*=\s*([0-9A-Fa-f]{2})\s*$", line)
            if m and len(m.group(1)) == 1:
                _charmap.setdefault(m.group(1), int(m.group(2), 16))
    b = _charmap.get(ch)
    w = _widths[_font[0]]
    return w[b] if b is not None and b < len(w) else 6


def tokens(s):
    """Split a raw string into (text, width) tokens; braces and escapes are single tokens."""
    out = []
    i = 0
    while i < len(s):
        if s[i] == "{":
            j = s.index("}", i)
            name = s[i + 1:j].split()[0]
            out.append((s[i:j + 1], PLACEHOLDER_WIDTH.get(name, 0)))
            i = j + 1
        elif s[i] == "\\":
            out.append((s[i:i + 2], 0))
            i += 2
        else:
            out.append((s[i], char_width(s[i])))
            i += 1
    return out


def width(s):
    return sum(w for _, w in tokens(s))


def wrap(text, limit=WRAP):
    boxes = []
    for para in text.split("\\p"):
        lines = []
        for hard in para.split("\\n"):
            words = hard.split(" ")
            line = ""
            for w in words:
                if not w:
                    continue
                cand = (line + " " + w) if line else w
                if width(cand) <= limit or not line:
                    line = cand
                else:
                    lines.append(line)
                    line = w
            lines.append(line)
        out = lines[0]
        for k, l in enumerate(lines[1:]):
            out += ("\\n" if k == 0 else "\\l") + l
        boxes.append(out)
    return "\\p".join(boxes)


def too_wide(text, limit=WRAP):
    bad = []
    for piece in re.split(r"\\[npl]", text):
        if width(piece) > limit:
            bad.append(piece)
    return bad


# --------------------------------------------------------------------------------------------
def build(verbose=True):
    en = extract()
    de, raw = load_de()
    for l in list(de):   # battle string ids may be written without the STRINGID_ prefix
        if l not in en and "STRINGID_" + l in en:
            de["STRINGID_" + l] = de.pop(l)
            if l in raw:
                raw.add("STRINGID_" + l)
    missing = [l for l in de if l not in en]
    if missing:
        raise SystemExit("lang: translations for unknown labels: " + ", ".join(missing[:20]))
    # names (Pokemon, moves, items, ...): plain English -> German pairs from names*.tsv
    for tsv in ("names.tsv", "names_extra.tsv"):
        path = os.path.join(DE_DIR, tsv)
        if not os.path.exists(path):
            continue
        for line in open(path, encoding="utf-8"):
            if line.startswith("#") or "\t" not in line:
                continue
            e, g = line.rstrip("\n").split("\t")
            en["~" + e] = e
            de["~" + e] = g
            raw.add("~" + e)
    labels = sorted(de)
    final = {}
    warn = []
    for l in labels:
        if l in PAD:
            _font[0] = "Narrow"
            t = wrap(de[l], PAD_WRAP).replace("\\l", "\\n")
            warn += [(l, b) for b in too_wide(t, PAD_WRAP)]
            if t.count("\\n") > 1 or "\\p" in t:
                warn.append((l, "more than two lines: " + t))
            _font[0] = "Normal"
        elif l in raw:
            t = de[l]
        else:
            t = wrap(de[l])
            warn += [(l, b) for b in too_wide(t)]
        final[l] = t
    enc = encode([en[l] for l in labels])
    by_hash = {}
    for l, b in zip(labels, enc):
        h = fnv(b)
        if h in by_hash and en[by_hash[h]] != en[l]:
            raise SystemExit(f"lang: hash collision {by_hash[h]} / {l}")
        if h in by_hash and final[by_hash[h]] != final[l] and verbose and not l.startswith("~"):
            print(f"lang: note - {by_hash[h]} and {l} have the same English text, using the first")
        by_hash.setdefault(h, l)
    lines = ["// Generated by tools/haluna_lang/lang.py from tools/haluna_lang/de/*.txt - do not edit.", ""]
    names = {}
    for n, (h, l) in enumerate(sorted(by_hash.items())):
        names[h] = f"sLangDe_{n}"
        t = final[l].replace('"', '\\"') if '\\"' not in final[l] else final[l]
        lines.append(f"static const u8 sLangDe_{n}[] = _(\"{t}\");   // {l[:60]}")
    lines += ["", "static const struct HalunaLangEntry sLangDe[] = {"]
    for h in sorted(by_hash):
        lines.append(f"    {{0x{h:08X}, {names[h]}}},")
    lines += ["};", ""]
    data = "\n".join(lines)
    old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else None
    if old != data:
        open(OUT, "w", encoding="utf-8").write(data)
    if verbose:
        print(f"lang: {len(by_hash)} German texts ({len(en)} English texts found)")
        for l, b in warn:
            print(f"lang: too wide in {l}: {b[:60]}")
    return warn


def todo(path, prefixes=None):
    en = extract()
    de, _ = load_de()
    with open(path, "w", encoding="utf-8") as f:
        for l, s in en.items():
            if l in de:
                continue
            if prefixes and not any(l.startswith(x) for x in prefixes):
                continue
            f.write(f"{l}\n{s}\n\n")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    elif cmd == "todo":
        todo(sys.argv[2], sys.argv[3:] or None)
