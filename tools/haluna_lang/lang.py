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

ASM_SOURCES = ["data/maps/Haluna*/scripts.inc", 
               # the Summit League still uses the Hoenn league maps
               "data/maps/EverGrandeCity_*Room/scripts.inc", "data/maps/EverGrandeCity_HallOfFame/scripts.inc",
               "data/scripts/haluna*.inc", "data/text/surf.inc",
               "data/text/birch_speech.inc",
               # shared game texts the Haluna maps use: nurse, items, PC, saving, field moves, berry trees
               "data/event_scripts.s", "data/text/obtain_item.inc", "data/text/pc.inc",
               "data/text/pkmn_center_nurse.inc", "data/text/save.inc", "data/text/move_relearner.inc",
               "data/scripts/field_move_scripts.inc", "data/scripts/repel.inc",
               "data/scripts/berry_tree.inc", "data/scripts/apricorn_tree.inc", "data/scripts/mart_clerk.inc",
               "data/scripts/dexnav.inc"]
C_SOURCES = ["src/haluna_*.c", "src/data/credits.h", "src/data/haluna_quests.h","src/strings.c", "src/battle_message.c", "src/battle_z_move.c", "src/main_menu.c", "src/option_menu.c",
             "src/start_menu.c", "src/item_use.c", "src/party_menu.c", "src/pokemon_summary_screen.c", "src/pokemon_storage_system.c", "src/dexnav.c", "src/field_region_map.c", "src/naming_screen.c", "src/pokedex.c", "src/pokedex_area_screen.c", "src/data/items.h", "src/data/moves_info.h", "src/data/abilities.h",
             "src/data/region_map/region_map_entries.h", "src/data/pokemon/species_info/gen_*_families.h",
             "src/data/pokemon/species_info/haluna_families.h",
             "src/data/pokemon/species_info/haluna_wild_families.h",
             "src/data/pokemon/species_info/shared_dex_text.h"]

PLACEHOLDER_WIDTH = {"PLAYER": 42, "RIVAL": 42, "STR_VAR_1": 54, "STR_VAR_2": 54, "STR_VAR_3": 54,
                     "KUN": 0, "PKMN": 18}


def p(*a):
    return os.path.join(ROOT, *a)


# --------------------------------------------------------------------------------------------
# English sources
# --------------------------------------------------------------------------------------------
ASM_LABELS = set()   # labels that come from the script sources (message box texts)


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
                    ASM_LABELS.add(m.group(1))
                    i = j
                    continue
                i += 1
    for pat in C_SOURCES:
        for f in sorted(glob.glob(p(pat))):
            src = open(f, encoding="utf-8").read()
            for m in re.finditer(r'\b([A-Za-z0-9_]+)\s*\[\s*\]\s*=\s*_\(((?:\s*"(?:[^"\\]|\\.)*")+)\s*\)', src):
                s = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2)))
                if texts.get(m.group(1), s) != s:   # same name, other text (local statics): key it by text
                    texts.setdefault("=" + s, s)
                texts.setdefault(m.group(1), s)
            # battle strings: [STRINGID_X] = COMPOUND_STRING("...") is keyed by the string id
            for m in re.finditer(r'\[(STRINGID_[A-Z0-9_]+)\]\s*=\s*COMPOUND_STRING\(((?:\s*"(?:[^"\\]|\\.)*")+)\s*\)', src):
                s = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2)))
                texts.setdefault(m.group(1), s)
            # other COMPOUND_STRINGs inside tables have no stable name, so the text itself is the key
            for m in re.finditer(r'COMPOUND_STRING\(((?:\s*"(?:[^"\\]|\\.)*")+)\s*\)', src):
                s = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1)))
                texts.setdefault("=" + s, s)
    for key in keyed_descriptions().values():
        texts.setdefault(key, key[1:])
    for keys in _variants.values():   # the #else text of descriptions with #if inside
        for key in keys:
            texts.setdefault(key, key[1:])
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
_keyed = None
_variants = {}   # ITEM_X / MOVE_X -> every "=English" variant of a description with #if inside


def _compiled_strings():
    """item.c and move.c run through the preprocessor with the game's configs, adjacent string
    literals joined: tells which #if branch of a description is really built."""
    out = []
    for c in ("src/item.c", "src/move.c"):
        r = subprocess.run(["arm-none-eabi-gcc", "-E", "-P", "-iquote", "include", "-I", "tools/agbcc/include",
                            "-DMODERN=1", "-DTESTING=0", "-DEMERALD", "-std=gnu17", c],
                           cwd=ROOT, capture_output=True, text=True)
        out.append(re.sub(r'"\s*"', "", r.stdout))
    return "\n".join(out)


def keyed_descriptions():
    """ITEM_X / MOVE_X -> the "=English" key of its description (COMPOUND_STRING inside the table entry).
    Descriptions with #if/#else inside use the #if branch (the current-generation text the configs pick)."""
    global _keyed
    if _keyed is not None:
        return _keyed
    keys, multi = {}, {}
    for path in ("src/data/items.h", "src/data/moves_info.h"):
        src = open(p(path), encoding="utf-8").read()
        macros = {}   # string macros used inside descriptions (first definition = the #if branch)
        for mm in re.finditer(r'^\s*#define\s+([A-Z_][A-Z0-9_]*)\s+"((?:[^"\\]|\\.)*)"\s*$', src, re.M):
            macros.setdefault(mm.group(1), mm.group(2))
        starts = list(re.finditer(r'\[((?:ITEM|MOVE)_[A-Z0-9_]+)\]\s*=\s*\{', src))
        for i, m in enumerate(starts):
            body = src[m.end():starts[i + 1].start() if i + 1 < len(starts) else len(src)]
            d = re.search(r'\.description\s*=\s*COMPOUND_STRING\(', body)
            if not d or m.group(1) in keys or m.group(1) in multi:
                continue
            variants = [[], []]   # [#if branch, #else branch]
            state, closed = None, [False, False]
            for line in body[d.end():].split("\n"):
                t = line.strip()
                if t.startswith("#if"):
                    state = 0
                elif t.startswith("#el"):
                    state = 1
                elif t.startswith("#endif"):
                    state = None
                    if all(closed):
                        break
                else:
                    if macros:
                        t = re.sub(r'\b([A-Z_][A-Z0-9_]*)\b(?=(?:[^"]*"[^"]*")*[^"]*$)',
                                   lambda x: '"%s"' % macros[x.group(1)] if x.group(1) in macros else x.group(0), t)
                    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', t)
                    rest = re.sub(r'"((?:[^"\\]|\\.)*)"', "", t)
                    for v in (0, 1):
                        if (state is None or state == v) and not closed[v]:
                            variants[v].extend(parts)
                            if ")" in rest:
                                closed[v] = True
                    if all(closed) and state is None:
                        break
            texts = list(dict.fromkeys("".join(v) for v in variants))
            if len(texts) == 1:
                keys[m.group(1)] = "=" + texts[0]
            else:
                multi[m.group(1)] = texts
    blob = _compiled_strings() if multi else ""
    for n, texts in multi.items():
        built = [t for t in texts if t in blob]   # the variant the configs really compile
        keys[n] = "=" + texts[0]
        _variants[n] = ["=" + (built[0] if built else texts[0])]
    # abilities: the preprocessed table in pokemon.c already holds just the configured variant
    r = subprocess.run(["arm-none-eabi-gcc", "-E", "-P", "-iquote", "include", "-I", "tools/agbcc/include",
                        "-DMODERN=1", "-DTESTING=0", "-DEMERALD", "-std=gnu17", "src/pokemon.c"],
                       cwd=ROOT, capture_output=True, text=True)
    for m in re.finditer(r'\[(ABILITY_[A-Z0-9_]+)\]\s*=\s*\{\s*\.name\s*=\s*_\("(?:[^"\\]|\\.)*"\),\s*'
                         r'\.description\s*=\s*COMPOUND_STRING\(((?:\s*"(?:[^"\\]|\\.)*")+)\s*\)', r.stdout):
        keys.setdefault(m.group(1), "=" + "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2))))
    _keyed = keys
    return keys


# English text<TAB>German text, without labels. names_messages.tsv holds whole message box texts and is
# wrapped like the *.txt files, the others are used exactly as written.
NAME_FILES = ("names.tsv", "names_extra.tsv", "names_categories.tsv", "names_mons.tsv", "names_game.tsv",
              "names_messages.tsv")


def name_pairs():
    for tsv in NAME_FILES:
        for line in open(os.path.join(DE_DIR, tsv), encoding="utf-8"):
            if not line.startswith("#") and "\t" in line:
                e, g = line.rstrip("\n").split("\t")
                yield tsv, e, g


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
    # item and move descriptions are written as ITEM_X / MOVE_X and stand for their English text
    keyed = keyed_descriptions()
    for label in [l for l in de if l.startswith(("ITEM_", "MOVE_", "ABILITY_"))]:
        if label not in keyed:
            raise SystemExit(f"lang: {label} has no COMPOUND_STRING description")
        key = _variants.get(label, [keyed[label]])[0]   # descriptions with #if: the compiled variant
        de[key] = de.pop(label)
        if label in raw:
            raw.discard(label)
            raw.add(key)
    return de, raw


DEX_WIDTH = 228     # Pokedex entry window (see tools/haluna_lang/dex.py)
MSGBOX_WIDTH = 208  # field / bag / party message box

# Windows narrower than the message box, by label (checked in the code / emulator)
NARROW = {
    # bag: item description window
    "gText_TossHowManyVar1s": 108, "gText_Var1IsSelected": 108, "gText_ThrewAwayVar2Var1s": 108,
    "gText_MoveVar1Where": 108,
    # party menu: one-line prompt window at the bottom
    "gText_ChoosePokemon": 168, "gText_ChoosePokemonCancel": 168, "gText_ChoosePokemonConfirm": 168,
    "gText_MoveToWhere": 168, "gText_TeachWhichPokemon": 168, "gText_TeachWhichPokemon2": 168,
    "gText_GiveToWhichPokemon": 168, "gText_RestoreWhichMove": 168, "gText_MoveItemWhere": 168,
    "gText_DoWhatWithPokemon": 168, "gText_DoWhatWithItem": 168, "gText_DoWhatWithMail": 168,
    "gText_UseOnWhichPokemon": 168, "gText_BoostPp": 168, "gText_RestoreWhichMove": 168,
}
# Short labels whose width was checked by hand (menus that size themselves, roomy screens, ...)
WIDTH_OK_FILE = os.path.join(ROOT, "tools", "haluna_lang", "width_ok.txt")


def is_sentence(en):
    """English text printed as a message (not a menu label)."""
    return bool(re.search(r"\\[nlp]|PAUSE|[.!?…]$|[.!?]\}?$", en)) or (" " in en and en[:1].isupper() and en[1:2].islower())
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
    for tsv, e, g in name_pairs():
        en["~" + e] = e
        de["~" + e] = g
        if tsv != "names_messages.tsv":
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
        lines.append(f"static const u8 sLangDe_{n}[] = _(\"{t}\");   // {l[:60].rstrip(chr(92))}")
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
    for l in list(de):
        if l not in en and "STRINGID_" + l in en:
            de["STRINGID_" + l] = de.pop(l)
    done = {en[l] for l in de if l in en} | {e for _, e, _ in name_pairs()}   # the same English text under another label is covered too
    seen = set()
    with open(path, "w", encoding="utf-8") as f:
        for l, s in en.items():
            if l in de or s in done or s in seen or not s.strip():
                continue
            seen.add(s)
            if prefixes and not any(l.startswith(x) for x in prefixes):
                continue
            f.write(f"{l}\n{s}\n\n")


def check(prefixes=None, slack=4):
    """Raw translations whose lines are wider than the widest line of the English original."""
    en = extract()
    de, raw = load_de()
    for l in list(de):
        if l not in en and "STRINGID_" + l in en:
            de["STRINGID_" + l] = de.pop(l)
            raw.add("STRINGID_" + l)
    bad = 0
    dex_keys = set()
    if os.path.exists(os.path.join(DE_DIR, "pokedex.tsv")):
        dex_keys = {x.split("\t", 1)[0] for x in open(os.path.join(DE_DIR, "pokedex.tsv"), encoding="utf-8") if "\t" in x}
    battle_keys = set()   # texts printed through BattleStringExpandPlaceholders (auto-wrapped)
    for f in glob.glob(os.path.join(DE_DIR, "battle_*.tsv")) + [os.path.join(DE_DIR, "system.tsv")]:
        for x in open(f, encoding="utf-8"):
            if "\t" in x and not x.startswith("#"):
                k = x.split("\t", 1)[0]
                if f.endswith("system.tsv") and not (k.startswith("sText_") and "Link" in k):
                    continue   # system.tsv: only the link battle messages
                battle_keys |= {k, "STRINGID_" + k}
    battle_keys |= {l for l in de if l.startswith("STRINGID_")}
    pc_keys = set()   # PC box messages: 144 px window
    if os.path.exists(os.path.join(DE_DIR, "pc.tsv")):
        pc_keys = {x.split("\t", 1)[0] for x in open(os.path.join(DE_DIR, "pc.tsv"), encoding="utf-8")
                   if x.startswith("=") and "\t" in x}
    width_ok = set()
    if os.path.exists(WIDTH_OK_FILE):
        width_ok = {x.split("#")[0].strip() for x in open(WIDTH_OK_FILE, encoding="utf-8")} - {""}
    for l, t in de.items():
        if l not in raw or l not in en or (prefixes and not any(l.startswith(x) for x in prefixes)):
            continue
        lines = lambda x: [y for y in re.split(r"\\[nlp]", x)]
        limit = max(width(y) for y in lines(en[l]))
        if l in battle_keys and not re.search(r"\\[nl]", t):
            continue   # battle messages without manual breaks: BreakStringAutomatic wraps them in the game
        if l in dex_keys:   # Pokedex entries use the whole 4-line window (wrapped by dex.py)
            limit = max(limit, DEX_WIDTH - slack)
        elif l in width_ok:
            continue
        elif l in NARROW:
            limit = NARROW[l] - slack
        elif l in pc_keys and is_sentence(en[l]):
            limit = max(limit, 144 - slack)
        elif l in ASM_LABELS or is_sentence(en[l]):
            limit = max(limit, MSGBOX_WIDTH - slack)
        for y in lines(t):
            if width(y) > max(limit + slack, 40):
                bad += 1
                print(f"{l[:60]}: {width(y)}px > {limit}px  | {y}")
    print(f"{bad} lines too wide")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    elif cmd == "check":
        check(sys.argv[2:] or None)
    elif cmd == "todo":
        todo(sys.argv[2], sys.argv[3:] or None)
