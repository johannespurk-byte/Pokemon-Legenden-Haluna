#!/usr/bin/env python3
"""
The tasks of the eight island trials ("rites"): what has to be done at the ritual site before the
totem Pokemon appears. Four are riddles with tiki torches, four are something else:

  1 Palmenhain    ORDER     four torches, the wave on the totem pole tells the order
  2 Aschental     TIMER     five torches all over the glade, the falling ash puts them out
  3 Thermalstadt  RING      five torches in a ring, each one also switches its two neighbours
  4 Fallhoehe     WIND      six torches, a gust puts out the neighbour and turns every time
  5 Lianendorf    SCENT     three drops of nectar hidden in the flowers, the scent leads the way
  6 Duenenposten  BOULDERS  three boulders onto three stone plates
  7 Sternhafen    STARS     step on every star exactly once, three constellations
  8 Perlendorf    PAIRS     four pairs of Pokemon in eight pearl stones, few mistakes allowed

This file holds the places and the texts. ritual_sites.py puts them on the maps; write() makes
src/data/haluna_rites.h, the scripts of the sites and the German texts. The rules themselves are in
src/haluna_rites.c, the common scripts in data/scripts/haluna_rites.inc.

Run from the repository root (build_maps.py calls it, too):  python3 tools/haluna_map/rites.py
"""
import os
import re

import ritual_art

ROOT = ritual_art.ROOT
DEFAULT_TORCHES = [(6, 8), (14, 8)]
STAR_FIELD = (8, 12)                     # 5 x 5 cells
STAR_PATTERNS = [0x11bd29c, 0x7fcebc, 0xffcdff]

RITES = {
    "HalunaPalmenhain": dict(kind="ORDER", torches=[(6, 4), (14, 4), (6, 8), (14, 8)], order=[2, 1, 3, 0]),
    "HalunaAschental": dict(kind="TIMER", torches=[(6, 8), (14, 8), (3, 13), (17, 14), (13, 20)], slack=1.55),
    "HalunaThermalstadt": dict(kind="RING", torches=[(6, 4), (14, 4), (14, 8), (10, 9), (6, 8)]),
    "HalunaFallhoehe": dict(kind="WIND", torches=[(6, 3), (6, 6), (6, 9), (14, 3), (14, 6), (14, 9)]),
    "HalunaLianendorf": dict(kind="SCENT", torches=DEFAULT_TORCHES,
                             spots=[(3, 2), (17, 2), (3, 6), (17, 6), (8, 11), (12, 11), (3, 13), (17, 14), (6, 15), (12, 15),
                                    (2, 18), (4, 22), (14, 20), (16, 22), (4, 25), (16, 25)]),
    "HalunaDuenenposten": dict(kind="BOULDERS", torches=DEFAULT_TORCHES, spots=[(6, 14), (9, 18), (10, 15)],
                               boulders=[(12, 13), (12, 10), (4, 15)], stones=[(5, 17), (8, 13)]),
    "HalunaSternhafen": dict(kind="STARS", torches=DEFAULT_TORCHES, spots=[STAR_FIELD]),
    "HalunaPerlendorf": dict(kind="PAIRS", torches=DEFAULT_TORCHES,
                             spots=[(3, 5), (17, 5), (3, 9), (17, 9), (8, 11), (4, 14), (14, 14), (17, 15)]),
}

# the task in the words of the totem pole and the captain: English pages (| = new line), German
RULES = {
    "HalunaPalmenhain": (
        ["The pole shows a wave and four|torches:",
         "“It rises at the front left and|breaks at the back right.”",
         "“Then it turns around: from the|front right it rolls to the back left.”",
         "One wrong torch, and the water puts|out all of them!"],
        "Der Pfahl zeigt eine Welle und vier Fackeln:\\p“Sie steigt vorn links auf und bricht hinten rechts.”\\p"
        "“Dann kehrt sie um: Von vorn rechts rollt sie nach hinten links.”\\pEine falsche Fackel, und das Wasser löscht alle!"),
    "HalunaAschental": (
        ["Five torches stand all over this|glade.", "The falling ash smothers every flame|after a while.",
         "Once the first one burns, you only|have {STR_VAR_1} steps for the others.", "Plan your way before you start!"],
        "Auf dieser Lichtung stehen fünf Fackeln verteilt.\\pDie fallende Asche erstickt jede Flamme nach einer Weile.\\p"
        "Sobald die erste brennt, hast du nur {STR_VAR_1} Schritte für die anderen.\\pPlane deinen Weg, bevor du anfängst!"),
    "HalunaThermalstadt": (
        ["Five torches in a ring, and the same|lava feeds them all.", "Touch one, and its two neighbours|change as well:",
         "What burns goes out, what is cold|starts to burn.", "All five must burn at once!"],
        "Fünf Fackeln im Ring, und dieselbe Lava nährt sie alle.\\pBerührst du eine, ändern sich auch ihre beiden Nachbarn:\\p"
        "Was brennt, geht aus. Was kalt ist, fängt Feuer.\\pAlle fünf müssen zugleich brennen!"),
    "HalunaFallhoehe": (
        ["Six torches stand in the wind.", "Light one, and the gust puts out the|torch next to it on that side.",
         "Then the wind turns: east, south,|west, north, and east again.", "The first gust blows to the east.|All six must burn!"],
        "Sechs Fackeln stehen im Wind.\\pEntzündest du eine, löscht die Böe die nächste Fackel auf dieser Seite.\\p"
        "Dann dreht der Wind: Osten, Süden, Westen, Norden und wieder Osten.\\p"
        "Die erste Böe weht nach Osten. Alle sechs müssen brennen!"),
    "HalunaLianendorf": (
        ["The TOTEM loves the rare SUN NECTAR.", "Three flowers on this glade hide a|drop of it.", "Smell the flowers: the closer you|are, the stronger the scent.",
         "But after {STR_VAR_1} wrong flowers the wind|carries it somewhere else!"],
        "Das TOTEM liebt den seltenen SONNENNEKTAR.\\pIn drei Blumen dieser Lichtung steckt ein Tropfen davon.\\p"
        "Riech an den Blumen: Je näher du bist, desto stärker ist der Duft.\\pNach {STR_VAR_1} falschen Blumen trägt der Wind ihn aber woandershin!"),
    "HalunaDuenenposten": (
        ["Three stone plates lie in the sand,|and three boulders wait for them.", "Push every boulder onto a plate.|It doesn't matter which one.",
         "You can only push, never pull. If you|get stuck, touch the totem pole."],
        "Drei Steinplatten liegen im Sand, und drei Felsen warten auf sie.\\pSchieb jeden Felsen auf eine Platte. Welcher wohin kommt, ist egal.\\p"
        "Du kannst nur schieben, nicht ziehen. Wenn nichts mehr geht, berühre den Totempfahl."),
    "HalunaSternhafen": (
        ["Stars have fallen between the two|ponds.", "Step on every star exactly once|until the whole constellation shines.", "Leave it too early or step on a star|twice, and it goes dark.",
         "There are three constellations!"],
        "Zwischen den beiden Teichen liegen Sterne am Boden.\\pBetritt jeden Stern genau einmal, bis das ganze Sternbild leuchtet.\\p"
        "Verlässt du es zu früh oder betrittst einen Stern doppelt, wird es dunkel.\\pEs gibt drei Sternbilder!"),
    "HalunaPerlendorf": (
        ["Eight pearl stones stand in this|grotto. Each one shows a POKéMON.", "Every POKéMON is there twice.|Find the four pairs!", "After {STR_VAR_1} mistakes the pearls cloud|over, and all of them change places."],
        "Acht Perlensteine stehen in dieser Grotte. Jeder zeigt ein POKéMON.\\pJedes POKéMON gibt es zweimal. Finde die vier Paare!\\p"
        "Nach {STR_VAR_1} Fehlern trüben sich die Perlen, und alle tauschen die Plätze."),
}


# ------------------------------------------------------------------ on the map ----
def patch_canvas(B, key, ids, c, solid, free):
    r = RITES[key]
    if r["kind"] == "BOULDERS":
        for x, y in r["spots"]:
            c.set(x, y, free(ids["plate"]))
    if r["kind"] == "STARS":                       # no stones and flowers on the field, the stars come from the script
        for y in range(5):
            for x in range(5):
                c.set(STAR_FIELD[0] + x, STAR_FIELD[1] + y, B.GRASS)
    for x, y in r["torches"]:
        t = ids[f"{TORCH_SET[variant(x, y)]}_cold"]
        c.set(x, y - 1, solid(t[0]))
        c.set(x, y, solid(t[1]))


TORCH_SET = {0: "torch", 1: "torch_ground", 2: "torch_low", 3: "torch_top"}


def variant(x, y):
    """what is behind the torch: the paved plaza, the plain ground, the lower or the upper rim of the plaza"""
    if not (5 <= x <= 15 and 2 <= y <= 9):
        return 1
    return 2 if y == 9 else 3 if y == 3 else 0


def events(B, key, E):
    r, bg, obj = RITES[key], [], []
    for i, (x, y) in enumerate(r["torches"]):
        bg += [B.sign(x, y, f"{E}Torch{i}"), B.sign(x, y - 1, f"{E}Torch{i}")]
    if r["kind"] in ("SCENT", "PAIRS"):
        for i, (x, y) in enumerate(r["spots"]):
            bg.append(B.sign(x, y, f"{E}Spot{i}"))
            if r["kind"] == "PAIRS":
                bg.append(B.sign(x, y - 1, f"{E}Spot{i}"))
    for i, (x, y) in enumerate(r.get("boulders", [])):
        o = B.npc("OBJ_EVENT_GFX_PUSHABLE_BOULDER", x, y, "MOVEMENT_TYPE_NONE", 0, 0, "HalunaRites_EventScript_Boulder")
        o["local_id"] = f"LOCALID_HALUNA_RITE_BOULDER_{i + 1}"
        obj.append(o)
    return bg, obj


def targets(key):
    """everything the player has to reach from some side: (cells, ...)"""
    r = RITES[key]
    out = [[(x, y), (x, y - 1)] for x, y in r["torches"]]
    if r["kind"] in ("SCENT", "PAIRS"):
        out += [[(x, y), (x, y - 1)] if r["kind"] == "PAIRS" else [(x, y)] for x, y in r["spots"]]
    out += [[b] for b in r.get("boulders", [])]
    return out


def budget(key, ok):
    """TIMER: the shortest way around all torches (steps after lighting the first one), with some slack"""
    import itertools
    r = RITES[key]
    sides = []
    for x, y in r["torches"]:
        cells = {(x, y), (x, y - 1)}
        sides.append({(a + dx, b + dy) for a, b in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} & ok)

    def walk(src):
        dist, todo = {src: 0}, [src]
        for p in todo:
            for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)):
                if q in ok and q not in dist:
                    dist[q] = dist[p] + 1
                    todo.append(q)
        return dist
    d = {p: walk(p) for s in sides for p in s}
    best = None
    for o in itertools.permutations(range(len(sides))):
        cost = {p: 0 for p in sides[o[0]]}
        for k in o[1:]:
            cost = {q: min(v + d[p].get(q, 999) for p, v in cost.items()) for q in sides[k]}
        m = min(cost.values())
        if best is None or m < best[0]:
            best = (m, o)
    r["order"], r["shortest"] = list(best[1]), best[0]
    return round(best[0] * r["slack"])


# -------------------------------------------------------------------- files ----
def write_header(sites):
    out = ["// Generated by tools/haluna_map/rites.py - do not edit.", ""]
    for key, cfg in sites.items():
        r, n = RITES[key], cfg["n"]
        ids = ritual_art.load(cfg["tileset"])[cfg["theme"]]
        out.append(f"static const struct RiteSpot sRiteTorches{n}[] = {{" + ", ".join(
            f"{{{x}, {y}, {variant(x, y)}}}" for x, y in r["torches"]) + "};")
        out.append(f"static const struct RiteSpot sRiteSpots{n}[] = {{" + ", ".join(
            f"{{{x}, {y}, 0}}" for x, y in r.get("spots", [(0, 0)])) + "};")
        out.append(f"static const u8 sRiteOrder{n}[] = {{{', '.join(map(str, r.get('order', [0])))}}};")
        r["ids"] = ids
    out += ["", "static const u32 sRiteStars[] = {" + ", ".join(hex(m) for m in STAR_PATTERNS) + "};",
            "", "static const struct HalunaRite sRites[] =", "{"]
    for key, cfg in sites.items():
        r, n, ids = RITES[key], cfg["n"], RITES[key]["ids"]
        cold, lit = ("{" + ", ".join("{%d, %d}" % tuple(ids.get(f"{TORCH_SET[v]}_{w}", [0, 0])) for v in range(4)) + "}"
                     for w in ("cold", "lit"))
        star = ids.get("star", [0, 0, 0])
        script = open(os.path.join(ROOT, "data", "maps", cfg["name"], "scripts.inc"), encoding="utf-8").read()
        crew = re.findall(r"trainerbattle_single (TRAINER_\w+)", script)
        assert len(crew) == 3, key
        out.append(f"    {{RITE_{r['kind']}, {len(r['torches'])}, {len(r.get('spots', []))}, {r.get('steps', 0)}, {cfg['map']}, "
                   f"FLAG_HALUNA_TRIAL_{n}, {{{', '.join(crew)}}},\n     {cold}, "
                   f"{lit}, {{{', '.join(map(str, star))}}},\n"
                   f"     sRiteTorches{n}, sRiteSpots{n}, sRiteOrder{n}, {cfg['name']}_EventScript_RiteDone}},")
    out += ["};", ""]
    save(os.path.join(ROOT, "src", "data", "haluna_rites.h"), "\n".join(out))


def save(path, text):
    if os.path.exists(path) and open(path, encoding="utf-8").read() == text:
        return
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def patch_scripts(key, cfg, lines):
    """the part of the site's scripts between the way in and the totem battle"""
    S, n, r = cfg["name"], cfg["n"], RITES[key]
    path = os.path.join(ROOT, "data", "maps", S, "scripts.inc")
    s = open(path, encoding="utf-8").read()
    E, T, trial = S + "_EventScript_", S + "_Text_", f"FLAG_HALUNA_TRIAL_{n}"
    todo = re.findall(r"\tgoto_if_not_defeated (\w+), \w+CaptainStart\n", s)
    assert len(todo) == 3, S

    def part(a, b, new):
        nonlocal s
        i = s.index(a)
        j = s.index(b, i)
        s = s[:i] + new + s[j:]

    i = s.index(f"{S}_OnTransition:")
    i = s.rfind("\n\n", 0, i) + 2
    j = s.index(f"{S}_OnWarp:")
    s = s[:i] + f"""@ the totem Pokemon hides until the task of the site is done (tools/haluna_map/rites.py)
{S}_OnTransition:
	setflag FLAG_TEMP_13
	callnative HalunaRite_OnTransition
	end

""" + s[j:]
    part(f"{S}_OnLoad:", "@ ---- the way in", f"{S}_OnLoad:\n\tcallnative HalunaRite_OnLoad\n\tend\n\n")
    checks = "".join(f"\tgoto_if_not_defeated {t}, {{}}\n" for t in todo)
    part(f"{E}Pole::", "@ ---- Captain", f"""{E}Pole::
	goto_if_set {trial}, {E}PoleLook
{checks.format(*[E + 'PoleLook'] * 3)}	lockall
	specialvar VAR_RESULT, HalunaRite_IsSolved
	goto_if_eq VAR_RESULT, TRUE, HalunaRites_EventScript_Waiting
	special HalunaRite_BufferLimit
	msgbox {T}Rule, MSGBOX_DEFAULT
	goto HalunaRites_EventScript_AskReset
	end

{E}PoleLook::
	msgbox {T}Pole, MSGBOX_SIGN
	end

""")
    if f"msgbox {T}Rule, MSGBOX_DEFAULT\n\trelease\n" not in s:
        a = f"\tmsgbox {T}CaptainTorches, MSGBOX_DEFAULT\n"
        assert s.count(a) == 1, S
        s = s.replace(a, f"""	specialvar VAR_RESULT, HalunaRite_IsSolved
	goto_if_eq VAR_RESULT, TRUE, {E}CaptainTotem
{a}	special HalunaRite_BufferLimit
	msgbox {T}Rule, MSGBOX_DEFAULT
	release
	end

{E}CaptainTotem::
	msgbox HalunaRites_Text_Waiting, MSGBOX_DEFAULT
""")
    start = "@ ---- the tiki torches" if "@ ---- the tiki torches" in s else "@ ---- the task"
    body = f"@ ---- the task of this site (src/haluna_rites.c, data/scripts/haluna_rites.inc) ----\n"
    body += "".join(f"{E}Torch{i}::\n\tsetvar VAR_0x8004, {i}\n\tgoto {E}Torch\n\tend\n\n" for i in range(len(r["torches"])))
    body += f"""{E}Torch::
	lockall
	goto_if_set {trial}, HalunaRites_EventScript_Burning
{checks.format(*[E + 'TorchCold'] * 3)}	goto HalunaRites_EventScript_Torch
	end

{E}TorchCold::
	msgbox {T}TorchCold, MSGBOX_DEFAULT
	releaseall
	end

"""
    if r["kind"] in ("SCENT", "PAIRS"):
        what = "Scent" if r["kind"] == "SCENT" else "Pearl"
        body += "".join(f"{E}Spot{i}::\n\tsetvar VAR_0x8004, {i}\n\tgoto {E}Spot\n\tend\n\n" for i in range(len(r["spots"])))
        body += f"""{E}Spot::
	lockall
	goto_if_set {trial}, HalunaRites_EventScript_{what}Look
{checks.format(*[f'HalunaRites_EventScript_{what}Look'] * 3)}	goto HalunaRites_EventScript_{what}
	end

"""
    body += f"""{E}RiteDone::
	lockall
	waitse
	playse SE_M_FLAME_WHEEL
	waitse
	msgbox {T}TotemAwakens, MSGBOX_DEFAULT
	clearflag FLAG_TEMP_13
	addobject {'LOCALID_' + S.upper() + '_TOTEM'}
	playse SE_M_DETECT
	waitse
	releaseall
	end

"""
    part(start, "@ ---- the totem Pokemon", body)
    for lab in ("TorchLit", "TorchBurning", "Rule"):                  # texts that are gone or written anew
        s = re.sub(rf"^{T}{lab}:\n(\t\.string .*\n)+\n?", "", s, flags=re.M)
    a = f"{T}TotemAwakens:"
    assert s.count(a) == 1
    s = s.replace(a, f"{T}Rule:\n{lines(*RULES[key][0])}\n{a}")
    s = s.replace('"Both torches are burning…\\p"', '"All the torches are burning…\\p"')
    old = lines("x", "Then light both tiki torches on the|plaza. Their fire calls the TOTEM!").split("\n", 1)[1]
    new = lines("x", "Then master the task of this place.|Only that calls the TOTEM!").split("\n", 1)[1]
    s = s.replace(old, new)
    s = s.replace(lines("Now light the two tiki torches.|The TOTEM POKéMON will appear|on the mosaic.", "x").rsplit("\t", 1)[0],
                  lines("Now comes the task of this place.|If you master it, the TOTEM POKéMON|will appear on the mosaic.", "x").rsplit("\t", 1)[0])
    assert "two tiki torches" not in s and "both tiki torches" not in s, S
    s = re.sub(r"\n{3,}", "\n\n", s)
    save(path, s)


def patch_german(sites):
    path = os.path.join(ROOT, "tools", "haluna_lang", "de", "rituals.txt")
    s = open(path, encoding="utf-8").read()
    s = s.replace("Entzünde dann die beiden Tiki-Fackeln auf dem Platz. Ihr Feuer ruft das TOTEM!",
                  "Meistere dann die Aufgabe dieses Ortes. Erst das ruft das TOTEM!")
    s = s.replace("Entzünde jetzt die beiden Tiki-Fackeln. Das TOTEM-POKéMON erscheint dann auf dem Mosaik.",
                  "Jetzt kommt die Aufgabe dieses Ortes. Meisterst du sie, erscheint das TOTEM-POKéMON auf dem Mosaik.")
    s = s.replace("Beide Fackeln brennen...", "Alle Fackeln brennen...")
    s = re.sub(r"^\w+_Ritual_Text_(TorchLit|TorchBurning)\n.*\n\n", "", s, flags=re.M)
    save(path, s)
    out = ["# Generated by tools/haluna_map/rites.py: the tasks of the island trials", ""]
    for key, cfg in sites.items():
        out += [f"{cfg['name']}_Text_Rule", RULES[key][1], ""]
    save(os.path.join(ROOT, "tools", "haluna_lang", "de", "rites_rules.txt"), "\n".join(out))


def write(sites, lines):
    write_header(sites)
    for key, cfg in sites.items():
        patch_scripts(key, cfg, lines)
    patch_german(sites)


if __name__ == "__main__":
    import ritual_sites
    ritual_sites.measure_rites()
    write(ritual_sites.SITES, ritual_sites.lines)
