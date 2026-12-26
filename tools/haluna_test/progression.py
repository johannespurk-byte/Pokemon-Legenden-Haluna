#!/usr/bin/env python3
"""
Playthrough checker for Pokemon Legenden Haluna: plays the game "on paper" from the bed to the
Hall of Fame and reports every place where a player would get stuck.

It reads the real game data:
  - maps (data/maps/*/map.json): warps, map connections, people, coord triggers,
  - layouts (map.bin) and tileset metatile behaviors: walls, elevations, water, ledges,
  - all event scripts (*.inc): what talking to someone or stepping on a trigger does.

Then it repeats until nothing changes:
  1. walk everywhere that is reachable now (on foot, surfing, smashing rocks, flying),
  2. run the scripts of everyone reachable and of every reachable trigger with a small
     interpreter (flags, vars, items, trainer battles - the player always wins; unknown
     conditions such as menu choices follow every branch).
Story blockers work by themselves: a trigger whose condition still holds after its script ran
pushes the player back, so its tile stays blocked; a guard disappears once his flag is set.

Run from the repository root:  python3 tools/haluna_test/progression.py [--verbose]
Exit code 0 = the game can be finished (all checks passed), 1 = something is unreachable.
"""
import collections
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
VERBOSE = "--verbose" in sys.argv
START = ("MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F", 1, 4)


def p(*a):
    return os.path.join(ROOT, *a)


# ------------------------------------------------------------------ metatile behaviors
def behavior_ids():
    src = open(p("include/constants/metatile_behaviors.h")).read()
    body = src[src.index("enum {") + 6:src.index("};", src.index("enum {"))]
    names = [re.sub(r"\s*=.*", "", n.split("//")[0]).strip() for n in body.split(",")]
    ids, i = {}, 0
    for line in body.split("\n"):
        line = line.split("//")[0].strip().rstrip(",")
        if not line:
            continue
        m = re.match(r"(\w+)\s*=\s*(\w+)", line)
        if m:
            i = int(m.group(2), 0)
            ids[m.group(1)] = i
        else:
            ids[line] = i
        i += 1
    return ids


MB = behavior_ids()
SURF = {MB[n] for n in ("MB_POND_WATER", "MB_INTERIOR_DEEP_WATER", "MB_DEEP_WATER", "MB_SOOTOPOLIS_DEEP_WATER",
                        "MB_OCEAN_WATER", "MB_NO_SURFACING", "MB_SEAWEED", "MB_EASTWARD_CURRENT",
                        "MB_WESTWARD_CURRENT", "MB_NORTHWARD_CURRENT", "MB_SOUTHWARD_CURRENT")
        if n in MB}
WATERFALL = MB["MB_WATERFALL"]
DIVEABLE = {MB[n] for n in ("MB_INTERIOR_DEEP_WATER", "MB_DEEP_WATER", "MB_SOOTOPOLIS_DEEP_WATER")}
NO_SURFACING = {MB[n] for n in ("MB_NO_SURFACING", "MB_SEAWEED_NO_SURFACING")}
SKY = [("MAP_HALUNA_WOLKENINSELN", 23, 39), ("MAP_HALUNA_HIMMELSPFAD", 16, 3)]   # data/scripts/haluna_pad.inc
JUMP = {MB["MB_JUMP_EAST"]: (1, 0), MB["MB_JUMP_WEST"]: (-1, 0), MB["MB_JUMP_NORTH"]: (0, -1),
        MB["MB_JUMP_SOUTH"]: (0, 1)}
# forced movement (src/field_player_avatar.c): walk/slide push in their own direction, ice keeps the
# direction of the move, spin keeps going over any tile until a stop tile; a collision ends all of them
_D = {"EAST": (1, 0), "WEST": (-1, 0), "NORTH": (0, -1), "SOUTH": (0, 1),
      "RIGHT": (1, 0), "LEFT": (-1, 0), "UP": (0, -1), "DOWN": (0, 1)}
PUSH = {MB[f"MB_{k}_{d}"]: _D[d] for k in ("WALK", "SLIDE") for d in ("EAST", "WEST", "NORTH", "SOUTH")
        if f"MB_{k}_{d}" in MB}
SPIN = {MB[f"MB_SPIN_{d}"]: _D[d] for d in ("RIGHT", "LEFT", "UP", "DOWN") if f"MB_SPIN_{d}" in MB}
ICE = MB.get("MB_ICE")
STOP_SPIN = MB.get("MB_STOP_SPINNING")

TILESET_ATTR = {}
for m in re.finditer(r"const u16 (gMetatileAttributes_\w+)\[\] = INCBIN_U16\(\"([^\"]+)\"\)",
                     open(p("src/data/tilesets/metatiles.h")).read()):
    TILESET_ATTR[m.group(1)] = m.group(2)
TILESET_HDR = {}
hdr = open(p("src/data/tilesets/headers.h")).read()
for m in re.finditer(r"const struct Tileset (gTileset_\w+) =\s*\{(.*?)\};", hdr, re.S):
    a = re.search(r"\.metatileAttributes = (\w+)", m.group(2))
    if a:
        TILESET_HDR[m.group(1)] = TILESET_ATTR.get(a.group(1))


def attrs(tileset):
    path = TILESET_HDR.get(tileset)
    if not path or not os.path.exists(p(path)):
        return []
    b = open(p(path), "rb").read()
    return [b[i] | b[i + 1] << 8 for i in range(0, len(b), 2)]


# ------------------------------------------------------------------ maps
LAYOUTS = {l["id"]: l for l in json.load(open(p("data/layouts/layouts.json")))["layouts"] if "id" in l}
MAPS = {}
for f in glob.glob(p("data/maps/*/map.json")):
    m = json.load(open(f, encoding="utf-8"))
    MAPS[m["id"]] = m


class Grid:
    def __init__(self, layout_id):
        l = LAYOUTS[layout_id]
        self.w, self.h = l["width"], l["height"]
        b = open(p(l["blockdata_filepath"]), "rb").read()
        self.cells = [b[i] | b[i + 1] << 8 for i in range(0, len(b), 2)]
        pri, sec = attrs(l["primary_tileset"]), attrs(l["secondary_tileset"])
        self.beh = []
        for v in self.cells:
            mt = v & 0x3FF
            a = pri[mt] if mt < 512 and mt < len(pri) else (sec[mt - 512] if 0 <= mt - 512 < len(sec) else 0)
            self.beh.append(a & 0xFF)

    def at(self, x, y):
        v = self.cells[y * self.w + x]
        return (v >> 10) & 3, v >> 12, self.beh[y * self.w + x]


GRIDS = {}


def grid(map_id):
    if map_id not in GRIDS:
        GRIDS[map_id] = Grid(MAPS[map_id]["layout"])
    return GRIDS[map_id]


# ------------------------------------------------------------------ scripts
SCRIPTS = {}
for f in glob.glob(p("data/maps/*/scripts.inc")) + glob.glob(p("data/scripts/*.inc")):
    label = None
    for line in open(f, encoding="utf-8", errors="replace"):
        line = line.split("@")[0].rstrip()
        m = re.match(r"^(\w+):{1,2}\s*$", line)
        if m:
            label = m.group(1)
            SCRIPTS.setdefault(label, [])
            prev = label
            continue
        if label and line.strip() and not line.strip().startswith(".string"):
            parts = line.strip().split(None, 1)
            args = [a.strip() for a in parts[1].split(",")] if len(parts) > 1 else []
            SCRIPTS[label].append((parts[0], args))
# labels fall through into the next label in the same file: link them
ORDER = []
for f in glob.glob(p("data/maps/*/scripts.inc")) + glob.glob(p("data/scripts/*.inc")):
    labs = re.findall(r"^(\w+):{1,2}\s*$", open(f, encoding="utf-8", errors="replace").read(), re.M)
    for a, b in zip(labs, labs[1:]):
        SCRIPTS[a].append(("__fallthrough", [b]))

# map scripts: on transition / on frame tables
def map_scripts(map_name):
    lab = map_name + "_MapScripts"
    on_trans, on_frame = [], []
    for cmd, args in SCRIPTS.get(lab, []):
        if cmd == "map_script" and args[0] == "MAP_SCRIPT_ON_TRANSITION":
            on_trans.append(args[1])
        if cmd == "map_script" and args[0] == "MAP_SCRIPT_ON_FRAME_TABLE":
            for c2, a2 in SCRIPTS.get(args[1], []):
                if c2 == "map_script_2":
                    on_frame.append((a2[0], a2[1], a2[2]))
    return on_trans, on_frame


def num(v):
    try:
        return int(v, 0)
    except ValueError:
        return None


class State:
    def __init__(self):
        self.flags, self.vars, self.items, self.beaten = set(), {}, set(), set()
        self.log = []

    def key(self):
        return (frozenset(self.flags), frozenset(self.vars.items()), frozenset(self.items), frozenset(self.beaten))

    def lasting_key(self):
        """key() without VAR_TEMP_*: the game clears those on every map change"""
        return (frozenset(self.flags), frozenset((k, v) for k, v in self.vars.items() if not k.startswith("VAR_TEMP_")),
                frozenset(self.items), frozenset(self.beaten))

    def copy(self):
        s = State()
        s.flags, s.vars, s.items, s.beaten = set(self.flags), dict(self.vars), set(self.items), set(self.beaten)
        return s

    def var(self, v):
        return self.vars.get(v, 0)


COND = {"eq": lambda a, b: a == b, "ne": lambda a, b: a != b, "lt": lambda a, b: a < b,
        "ge": lambda a, b: a >= b, "le": lambda a, b: a <= b, "gt": lambda a, b: a > b}
UNKNOWN_VARS = {"VAR_RESULT", "VAR_0x8004", "VAR_0x8005", "VAR_0x8006", "VAR_FACING",
                # Battle Tree counters (tools/haluna_tree/tree.py): no progression, and unbounded
                "VAR_HALUNA_TREE_STREAK", "VAR_HALUNA_TREE_BEST", "VAR_HALUNA_TREE_BP"}
IGNORED_VARS = UNKNOWN_VARS   # every test on them follows both ways, so storing them only splits states


def run(label, state, warps):
    """interpret a script; returns the list of possible end states"""
    results, seen = [], set()
    stack = [(label, 0, state.copy(), ())]
    steps = 0
    while stack:
        lab, i, st, calls = stack.pop()
        if steps > 20000:
            break
        while True:
            steps += 1   # counts commands, so branchy vanilla scripts (Elite Four) stay cheap
            if steps > 20000:
                break
            body = SCRIPTS.get(lab)
            if body is None or i >= len(body):
                if calls:
                    lab, i = calls[-1]
                    calls = calls[:-1]
                    continue
                results.append(st)
                break
            k = (lab, i, st.key(), calls)
            if k in seen:
                break
            seen.add(k)
            cmd, a = body[i]
            i += 1
            if cmd in ("end", "releaseall_end"):
                results.append(st)
                break
            if cmd == "return":
                if calls:
                    lab, i = calls[-1]
                    calls = calls[:-1]
                    continue
                results.append(st)
                break
            if cmd in ("goto", "__fallthrough"):
                lab, i = a[0], 0
                continue
            if cmd == "call":
                calls = calls + ((lab, i),)
                lab, i = a[0], 0
                continue
            m = re.match(r"(goto|call)_if_(set|unset)$", cmd)
            if m:
                take = (a[0] in st.flags) == (m.group(2) == "set")
                if take:
                    if m.group(1) == "call":
                        calls = calls + ((lab, i),)
                    lab, i = a[1], 0
                continue
            m = re.match(r"(goto|call)_if_(eq|ne|lt|ge|le|gt)$", cmd)
            if m:
                v, val, dest = a[0], num(a[1]), a[2]
                if v in UNKNOWN_VARS or val is None or not v.startswith("VAR_"):
                    # unknown: follow both
                    alt_calls = calls + ((lab, i),) if m.group(1) == "call" else calls
                    stack.append((dest, 0, st.copy(), alt_calls))
                    continue
                if COND[m.group(2)](st.var(v), val):
                    if m.group(1) == "call":
                        calls = calls + ((lab, i),)
                    lab, i = dest, 0
                continue
            m = re.match(r"(goto|call)_if_(defeated|not_defeated)$", cmd)
            if m:
                take = (a[0] in st.beaten) == (m.group(2) == "defeated")
                if take:
                    if m.group(1) == "call":
                        calls = calls + ((lab, i),)
                    lab, i = a[1], 0
                continue
            if cmd == "switch":
                sw_var = a[0]
                cases = []
                j = i
                while j < len(body) and body[j][0] == "case":
                    cases.append((num(body[j][1][0]), body[j][1][1]))
                    j += 1
                if sw_var in UNKNOWN_VARS:
                    for _, dest in cases:
                        stack.append((dest, 0, st.copy(), calls))
                    i = j
                else:
                    dest = next((d for v, d in cases if v == st.var(sw_var)), None)
                    if dest:
                        lab, i = dest, 0
                    else:
                        i = j
                continue
            if cmd.startswith("goto_if") or cmd.startswith("call_if"):
                dest = a[-1]
                if dest in SCRIPTS:   # unknown condition macro: both ways
                    alt_calls = calls + ((lab, i),) if cmd.startswith("call") else calls
                    stack.append((dest, 0, st.copy(), alt_calls))
                continue
            # the task of an island trial: the captain and the totem pole tell the rule once the crew is
            # beaten; from then on it can be solved (checked by ritual_sites.py and the trial autotest)
            done = lab.split("_EventScript_")[0] + "_EventScript_RiteDone"
            if cmd == "special" and a == ["HalunaRite_BufferLimit"] and done in SCRIPTS:
                stack.append((done, 0, st.copy(), ()))
                continue
            if cmd == "setflag":
                st.flags.add(a[0])
            elif cmd == "clearflag":
                st.flags.discard(a[0])
            elif cmd in ("setvar", "addvar", "subvar") and a[0] in IGNORED_VARS:
                pass
            elif cmd == "setvar" and num(a[1]) is not None:
                st.vars[a[0]] = num(a[1])
            elif cmd == "addvar" and num(a[1]) is not None:
                st.vars[a[0]] = st.var(a[0]) + num(a[1])
            elif cmd == "subvar" and num(a[1]) is not None:
                st.vars[a[0]] = st.var(a[0]) - num(a[1])
            elif cmd == "cleartrainerflag":
                st.beaten.discard(a[0])
            elif cmd in ("giveitem", "additem", "finditem"):
                st.items.add(a[0])
            elif cmd in ("givemon", "giveegg"):
                st.flags.add("__HAS_POKEMON")
            elif cmd.startswith("trainerbattle"):
                tr = next((x for x in a if x.startswith("TRAINER_")), None)
                if tr:
                    st.beaten.add(tr)
                if cmd in ("trainerbattle_single", "trainerbattle_double") and False:
                    pass
            elif cmd in ("warp", "warpsilent", "warpdoor", "warphole", "warpteleport", "warpspinenter",
                         "warpmossdeepgym", "warpwhitefade") and a and a[0].startswith("MAP_"):
                if len(a) >= 3 and num(a[-2]) is not None and num(a[-1]) is not None:
                    warps.add((a[0], num(a[-2]), num(a[-1])))
                elif len(a) >= 2 and num(a[1]) is not None and len(MAPS.get(a[0], {}).get("warp_events", [])) > num(a[1]):
                    w = MAPS[a[0]]["warp_events"][num(a[1])]
                    warps.add((a[0], w["x"], w["y"]))
    return results


def merge(states):
    s = states[0].copy()
    for o in states[1:]:
        s.flags |= o.flags
        s.items |= o.items
        s.beaten |= o.beaten
        for k, v in o.vars.items():
            s.vars[k] = max(s.var(k), v)
    return s


# ------------------------------------------------------------------ walking
DIRS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


def can(st, move):
    if move == "surf":
        return "ITEM_ISLAND_PAD" in st.items and "FLAG_RECEIVED_HM_SURF" in st.flags and "FLAG_BADGE01_GET" in st.flags
    if move == "rocksmash":
        return "ITEM_ISLAND_PAD" in st.items and "FLAG_RECEIVED_HM_ROCK_SMASH" in st.flags and "FLAG_BADGE02_GET" in st.flags
    if move == "fly":
        return "ITEM_ISLAND_PAD" in st.items and "FLAG_RECEIVED_HM_FLY" in st.flags and "FLAG_BADGE03_GET" in st.flags
    if move == "dive":
        return "ITEM_ISLAND_PAD" in st.items and "FLAG_RECEIVED_HM_DIVE" in st.flags and "FLAG_BADGE07_GET" in st.flags
    if move == "waterfall":
        return "ITEM_ISLAND_PAD" in st.items and "FLAG_RECEIVED_HM_WATERFALL" in st.flags and "FLAG_BADGE08_GET" in st.flags
    return False


def emerald_gfx():
    """Object graphics that exist in Emerald builds (entries outside the FRLG-only block of the
    pointer table); an FRLG-only id has a NULL pointer there and crashes as soon as it animates."""
    src = open(p("src/data/object_events/object_event_graphics_info_pointers.h"), encoding="utf-8").read()
    body = src[src.index("gObjectEventGraphicsInfoPointers[NUM_OBJ_EVENT_GFX]"):]
    body = body[:body.index("\n};")]
    ok, frlg = set(), False
    for line in body.split("\n"):
        s = line.strip()
        if s.startswith("#if IS_FRLG"):
            frlg = True
        elif s.startswith("#endif") and frlg:
            frlg = False
        else:
            m = re.match(r"\[(OBJ_EVENT_GFX_\w+)\]", s)
            if m and not frlg:
                ok.add(m.group(1))
    return ok


def missing_gfx():
    ok, bad = emerald_gfx(), []
    for f in sorted(glob.glob(p("data/maps/Haluna*/map.json"))):
        for o in json.load(open(f, encoding="utf-8"))["object_events"]:
            g = o.get("graphics_id", "")
            if g.startswith("OBJ_EVENT_GFX_") and g not in ok and "SPECIES" not in g and "VAR_" not in g:
                bad.append(f"{os.path.basename(os.path.dirname(f))} {o['x']},{o['y']}: {g}")
    return bad


def visible(o, st, temp=frozenset()):
    f = o.get("flag", "0")
    return f in ("0", "") or (f not in st.flags and f not in temp)


def temp_flags(map_id, st):
    """FLAG_TEMP_* the map's on-transition scripts set for this state (the game clears them on every map
    change, so they never stay in the state; they only hide people while the player is on that map)"""
    out = None
    for lab in map_scripts(MAPS[map_id]["name"])[0]:
        if lab not in SCRIPTS:
            continue
        for r in run(lab, st, set()) or []:
            t = {f for f in r.flags if f.startswith("FLAG_TEMP_")}
            out = t if out is None else out & t   # only what every branch sets
    out = set(out or ())
    torches = [b["script"] for b in MAPS[map_id].get("bg_events", [])
               if b.get("type") == "sign" and ("_EventScript_Torch" in b.get("script", "")
                                                or "_Ritual_EventScript_Pole" in b.get("script", "")
                                                or "_Call" in b.get("script", ""))]
    if torches:      # arena tiki torches (build_maps.trial_scripts), guardian call stones (story.py)
        cur = st.copy()
        cur.flags |= out
        for lab in torches:
            res = run(lab, cur, set()) if lab in SCRIPTS else None
            if res:   # the player can bring the right Pokemon / come at the right time
                cur = min(res, key=lambda r: len({f for f in r.flags if f.startswith("FLAG_TEMP_")}))
        out = {f for f in cur.flags if f.startswith("FLAG_TEMP_")}
    return frozenset(out)


def heal_spots():
    out = []
    for h in json.load(open(p("src/data/heal_locations.json")))["heal_locations"]:
        if h["id"].startswith("HEAL_LOCATION_HALUNA_"):
            out.append(("FLAG_VISITED_" + h["id"][len("HEAL_LOCATION_"):], h["map"], h["x"], h["y"]))
    return out


HEAL = heal_spots()


LEAGUE_ROOMS = {"MAP_EVER_GRANDE_CITY_" + r for r in
                ("HALL1", "HALL2", "HALL3", "HALL4", "HALL5", "SIDNEYS_ROOM", "PHOEBES_ROOM",
                 "GLACIAS_ROOM", "DRAKES_ROOM", "CHAMPIONS_ROOM", "HALL_OF_FAME")}


def in_game_world(map_id):
    """Haluna plus the reused Elite Four rooms; the rest of Hoenn is not part of the game."""
    return map_id.startswith("MAP_HALUNA_") or map_id in LEAGUE_ROOMS


def explore(st, extra_starts):
    """BFS over (map, x, y, elevation, surfing). Returns reached tiles, talkable objects, triggers hit."""
    starts = [(START[0], START[1], START[2], None, False)] + [(m, x, y, None, False) for m, x, y in extra_starts]
    if can(st, "fly"):
        starts += [(m, x, y, None, False) for flag, m, x, y in HEAL if flag in st.flags]
    if "FLAG_HALUNA_RIDE_RAYQUAZA" in st.flags:   # the only way into the sky: Rayquaza in the pad
        starts += [(m, x, y, None, False) for m, x, y in SKY]
    seen = set()
    q = collections.deque()
    for s in starts:
        if s[0] in MAPS:
            q.append(s)
    reached_maps = set()
    talk = {}      # (map, obj index) -> object
    trig = {}      # (map, x, y) -> coord event
    blocked_by_trigger = set()
    entered = set()

    obj_at_cache = {}

    def objs_at(map_id):
        if map_id not in obj_at_cache:
            d = {}
            temp = temp_flags(map_id, st)
            for i, o in enumerate(MAPS[map_id].get("object_events", [])):
                if visible(o, st, temp):
                    d[(o["x"], o["y"])] = (i, o)
            obj_at_cache[map_id] = d
        return obj_at_cache[map_id]

    def trig_at(map_id, x, y):
        out = []
        for c in MAPS[map_id].get("coord_events", []):
            if c.get("type") == "trigger" and c["x"] == x and c["y"] == y:
                if st.var(c["var"]) == (num(c["var_value"]) or 0):
                    out.append(c)
        return out

    warp_into = collections.defaultdict(list)
    for mid, m in MAPS.items():
        for w in m.get("warp_events", []):
            warp_into[w["dest_map"]].append((mid, w["x"], w["y"]))

    while q:
        cur = q.popleft()
        if cur[3] is None:   # arrival by warp / fly: the game takes the elevation of the tile
            tel = grid(cur[0]).at(cur[1], cur[2])[1]
            cur = (cur[0], cur[1], cur[2], 0 if tel == 15 else tel, cur[4])
        if cur in seen or not in_game_world(cur[0]):
            continue
        seen.add(cur)
        mid, x, y, el, surfing = cur
        reached_maps.add(mid)
        m = MAPS[mid]
        g = grid(mid)
        # warp on this tile
        for wi, w in enumerate(m.get("warp_events", [])):
            if (w["x"], w["y"]) == (x, y) and w["dest_map"] in MAPS:
                dm, did = w["dest_map"], w["dest_warp_id"]
                if num(str(did)) is not None:
                    dws = MAPS[dm].get("warp_events", [])
                    if num(str(did)) < len(dws):
                        dw = dws[num(str(did))]
                        q.append((dm, dw["x"], dw["y"], None, False))
                elif did == "WARP_ID_DYNAMIC":
                    for sm, sx, sy in warp_into.get(mid, []):
                        q.append((sm, sx, sy, None, False))
        for c in m.get("connections", []) or []:      # dive and surface keep the coordinates
            if c["direction"] == "dive" and surfing and g.at(x, y)[2] in DIVEABLE and can(st, "dive"):
                q.append((c["map"], x, y, None, False))
            if c["direction"] == "emerge" and g.at(x, y)[2] not in NO_SURFACING:
                q.append((c["map"], x, y, None, True))
        for dname, (dx, dy) in DIRS.items():
            nx, ny = x + dx, y + dy
            # map connection
            if not (0 <= nx < g.w and 0 <= ny < g.h):
                for c in m.get("connections", []) or []:
                    if c["direction"] != dname or c["map"] not in MAPS:
                        continue
                    tg = grid(c["map"])
                    off = c["offset"]
                    if dname == "up":
                        tx, ty = nx - off, tg.h - 1
                    elif dname == "down":
                        tx, ty = nx - off, 0
                    elif dname == "left":
                        tx, ty = tg.w - 1, ny - off
                    else:
                        tx, ty = 0, ny - off
                    if 0 <= tx < tg.w and 0 <= ty < tg.h:
                        step(q, st, c["map"], tx, ty, el, surfing, objs_at, trig_at, talk, trig, blocked_by_trigger, dname)
                continue
            step(q, st, mid, nx, ny, el, surfing, objs_at, trig_at, talk, trig, blocked_by_trigger, dname)
    return reached_maps, talk, trig, seen


def forced(mid, x, y, d, el, objs_at):
    """where the player comes to rest after stepping onto (x, y) moving in direction d"""
    g = grid(mid)
    spin, seen = None, set()
    while True:
        if (x, y, d, spin) in seen:
            return None                      # endless loop: the engine would spin forever
        seen.add((x, y, d, spin))
        beh = g.at(x, y)[2]
        if beh == STOP_SPIN:
            return x, y, el
        if beh in SPIN:
            spin = SPIN[beh]
        if spin:
            nd = spin
        elif beh in PUSH:
            nd = PUSH[beh]
        elif beh == ICE:
            nd = d
        else:
            return x, y, el
        nx, ny = x + nd[0], y + nd[1]
        if not (0 <= nx < g.w and 0 <= ny < g.h):
            return x, y, el
        col, tel, nbeh = g.at(nx, ny)
        if nbeh in JUMP and JUMP[nbeh] == nd and not spin:
            lx, ly = nx + nd[0], ny + nd[1]
            if not (0 <= lx < g.w and 0 <= ly < g.h) or g.at(lx, ly)[0] != 0 or (lx, ly) in objs_at(mid):
                return x, y, el
            x, y, d, el = lx, ly, nd, newel(g.at(lx, ly)[1], el)
            continue
        if col != 0 or (nx, ny) in objs_at(mid):
            return x, y, el
        if el not in (0,) and tel not in (0, 15) and tel != el:
            return x, y, el
        x, y, d, el = nx, ny, nd, newel(tel, el)


def newel(tel, el):
    """ObjectEventUpdateElevation: the object takes the tile's elevation, except on 15 (bridges);
    on 0 it becomes 0 and may then step onto any height."""
    return el if tel == 15 else tel


def step(q, st, mid, nx, ny, el, surfing, objs_at, trig_at, talk, trig, blocked, dname):
    g = grid(mid)
    col, tel, beh = g.at(nx, ny)
    o = objs_at(mid).get((nx, ny))
    if o:
        idx, ob = o
        talk[(mid, idx)] = ob
        if ob["graphics_id"] == "OBJ_EVENT_GFX_BREAKABLE_ROCK" and can(st, "rocksmash"):
            pass   # smashed
        else:
            return
    for c in trig_at(mid, nx, ny):
        trig[(mid, nx, ny)] = c
        if (mid, nx, ny) in blocked:
            return
    # warps are entered even on "wall" tiles (doors, stairs)
    is_warp = any((w["x"], w["y"]) == (nx, ny) for w in MAPS[mid].get("warp_events", []))
    if beh in JUMP and not surfing:
        jx, jy = JUMP[beh]
        if (jx, jy) == DIRS[dname]:
            lx, ly = nx + jx, ny + jy
            if 0 <= lx < g.w and 0 <= ly < g.h and g.at(lx, ly)[0] == 0:
                r = forced(mid, lx, ly, (jx, jy), newel(g.at(lx, ly)[1], el), objs_at)
                if r:
                    q.append((mid, r[0], r[1], r[2], False))
        return
    water = beh in SURF
    if beh == WATERFALL:
        if surfing and can(st, "waterfall"):
            q.append((mid, nx, ny, el, True))
        return
    if col != 0 and not is_warp:
        return
    if water:
        if surfing:
            q.append((mid, nx, ny, newel(tel, el), True))
        elif can(st, "surf"):
            q.append((mid, nx, ny, newel(tel, el), True))
        return
    if surfing:   # getting off the water
        q.append((mid, nx, ny, newel(tel, el), False))
        return
    if el not in (0,) and tel not in (0, 15) and tel != el and not is_warp:
        return
    r = forced(mid, nx, ny, DIRS[dname], newel(tel, el), objs_at)
    if r:
        q.append((mid, r[0], r[1], r[2], False))


# ------------------------------------------------------------------ main loop
def initial_state():
    st = State()
    for lab in ("EventScript_ResetAllMapFlags",):
        if lab in SCRIPTS:
            st = merge(run(lab, st, set()))
    return st


def main():
    st = initial_state()
    script_warps = set()
    done_scripts = {}
    rounds = 0
    order = []
    while True:
        rounds += 1
        if rounds > 80:
            print("WARNING: no fixpoint after 80 rounds; last changes:")
            for o in order[-6:]:
                print("   ", o)
            break
        maps, talk, trig, seen = explore(st, script_warps)
        before = (st.lasting_key(), frozenset(script_warps))
        new_warps = set()
        # map scripts of every reached map
        jobs = []
        for mid in sorted(maps):
            name = MAPS[mid]["name"]
            on_trans, on_frame = map_scripts(name)
            jobs += [(mid, s) for s in on_trans]
            jobs += [(mid, s) for var, val, s in on_frame if st.var(var) == (num(val) or 0)]
        jobs += [(mid, o["script"]) for (mid, i), o in sorted(talk.items(), key=lambda t: (t[0][0], t[0][1]))
                 if o.get("script") and o["script"] != "0x0"]
        jobs += [(mid, c["script"]) for (mid, x, y), c in sorted(trig.items())]
        near = {(k[0], k[1] + dx, k[2] + dy) for k in seen for dx, dy in DIRS.values()}
        jobs += [(mid, b["script"]) for mid in sorted(maps) for b in MAPS[mid].get("bg_events", [])
                 if b.get("type") == "sign" and b.get("script", "").startswith("HalunaDeep_") and (mid, b["x"], b["y"]) in near]
        for mid, s in jobs:
            if s not in SCRIPTS:
                continue
            res = run(s, st, new_warps)
            if not res:
                continue
            ns = merge(res)
            ns.flags = {f for f in ns.flags if not f.startswith("FLAG_TEMP_")}   # cleared on every map change
            ns.vars = {k: v for k, v in ns.vars.items() if not k.startswith("VAR_TEMP_")}   # likewise
            if ns.key() != st.key():
                gained = sorted((ns.flags - st.flags)) + sorted(ns.items - st.items) + sorted(ns.beaten - st.beaten) + \
                    [f"{k}={v}" for k, v in sorted(ns.vars.items()) if st.var(k) != v]
                order.append((mid, s, gained))
                st = ns
        script_warps |= new_warps
        # triggers that still hold after their script stay blocked (handled in explore via trig_at)
        if (st.lasting_key(), frozenset(script_warps)) == before:
            break
    return st, maps, order, seen


GOALS = [
    ("starter Pokemon", lambda s, m: "__HAS_POKEMON" in s.flags),
    ("ISLAND PAD (professor)", lambda s, m: "ITEM_ISLAND_PAD" in s.items),
    ("Wailord: Surf (sailor)", lambda s, m: "FLAG_RECEIVED_HM_SURF" in s.flags),
    ("Donphan: Rock Smash (Sandro)", lambda s, m: "FLAG_RECEIVED_HM_ROCK_SMASH" in s.flags),
    ("Salamence: Fly (Helios)", lambda s, m: "FLAG_RECEIVED_HM_FLY" in s.flags),
] + [(f"seal {i}", (lambda i: lambda s, m: f"FLAG_BADGE0{i}_GET" in s.flags)(i)) for i in range(1, 9)] + [
    ("Team Ebb: Coral Reef cleared", lambda s, m: "FLAG_HALUNA_REEF_CLEARED" in s.flags),
    ("Team Ebb: Ember Crater cleared", lambda s, m: "FLAG_HALUNA_CRATER_CLEARED" in s.flags),
    ("Team Ebb: Jungle Ruins", lambda s, m: "FLAG_HALUNA_RUINS_DONE" in s.flags),
    ("Team Ebb: hideout cleared", lambda s, m: "FLAG_HALUNA_HIDEOUT_DONE" in s.flags),
    ("Summit League reached", lambda s, m: "MAP_HALUNA_GIPFELLIGA" in m),
    ("Elite Four room 1", lambda s, m: "MAP_EVER_GRANDE_CITY_SIDNEYS_ROOM" in m),
    ("Champion's room", lambda s, m: "MAP_EVER_GRANDE_CITY_CHAMPIONS_ROOM" in m),
    ("Hall of Fame", lambda s, m: "MAP_EVER_GRANDE_CITY_HALL_OF_FAME" in m),
    ("Star Atoll (post-game)", lambda s, m: "MAP_HALUNA_STERNENATOLL" in m),
    ("Guardian Shrine (post-game)", lambda s, m: "MAP_HALUNA_WAECHTERSCHREIN" in m),
    ("The Flood 7: Brack beaten at Stormrock", lambda s, m: s.var("VAR_HALUNA_FLOOD") >= 1),
    ("The Flood 8: Moon Grotto cleared", lambda s, m: s.var("VAR_HALUNA_FLOOD") >= 2),
    ("The Flood 9: Brack beaten at Glass Beach", lambda s, m: s.var("VAR_HALUNA_FLOOD") >= 3),
    ("The Flood 9: Blue Orb", lambda s, m: "ITEM_BLUE_ORB" in s.items),
    ("The Flood 9: Kyogre", lambda s, m: "FLAG_HALUNA_MET_KYOGRE" in s.flags),
    ("Rifts: Jonah back in Shellcove", lambda s, m: s.var("VAR_HALUNA_RIFT") >= 1),
    ("Rifts 10: Nova beaten in Bloomgrove", lambda s, m: s.var("VAR_HALUNA_RIFT") >= 2),
    ("Rifts 10: Nihilego", lambda s, m: "FLAG_HALUNA_MET_NIHILEGO" in s.flags),
    ("Rifts 11: Jonah beaten in the Primeval Forest", lambda s, m: s.var("VAR_HALUNA_RIFT") >= 3),
    ("Rifts 11: Buzzwole", lambda s, m: "FLAG_HALUNA_MET_BUZZWOLE" in s.flags),
    ("Rifts 12: Nova beaten on Star Atoll", lambda s, m: s.var("VAR_HALUNA_RIFT") >= 4),
    ("Rifts 12: Celesteela", lambda s, m: "FLAG_HALUNA_MET_CELESTEELA" in s.flags),
    ("Legend 13: Helios beaten in the Ember Crater", lambda s, m: s.var("VAR_HALUNA_LEGEND") >= 1),
    ("Legend 13: Red Orb", lambda s, m: "ITEM_RED_ORB" in s.items),
    ("Legend 13: Groudon", lambda s, m: "FLAG_HALUNA_MET_GROUDON" in s.flags),
    ("Legend 14: Draco beaten on the Sky Path", lambda s, m: s.var("VAR_HALUNA_LEGEND") >= 2),
    ("Legend 14: Rayquaza", lambda s, m: "FLAG_HALUNA_MET_RAYQUAZA" in s.flags),
    ("Legend 15: Aurelia beaten in the Pearl Hall", lambda s, m: s.var("VAR_HALUNA_LEGEND") >= 3),
    ("Treasure: map piece from Marina", lambda s, m: s.var("VAR_HALUNA_TREASURE") >= 1),
    ("Treasure 16: Silas beaten in Dune Post", lambda s, m: s.var("VAR_HALUNA_TREASURE") >= 2),
    ("Treasure 17: Flora beaten in Vineville", lambda s, m: s.var("VAR_HALUNA_TREASURE") >= 3),
    ("Treasure 18: Silas beaten in the Crystal Chamber", lambda s, m: s.var("VAR_HALUNA_TREASURE") >= 4),
    ("Treasure 18: Diancite", lambda s, m: "ITEM_DIANCITE" in s.items),
    ("Treasure 18: Diancie", lambda s, m: "FLAG_HALUNA_MET_DIANCIE" in s.flags),
    ("Tourney 19: Koralia and Sandro beaten in Palmgrove", lambda s, m: s.var("VAR_HALUNA_TOURNEY") >= 1),
    ("Tourney 20: Falko and Rocco beaten in Falltop", lambda s, m: s.var("VAR_HALUNA_TOURNEY") >= 2),
    ("Tourney 21: Selene and Perla beaten in Pearlton", lambda s, m: s.var("VAR_HALUNA_TOURNEY") >= 3),
    ("Tourney 21: Shiny Charm", lambda s, m: "ITEM_SHINY_CHARM" in s.items),
    ("Guardians 22: Gezeitora at the Coral Reef", lambda s, m: "FLAG_HALUNA_MET_GEZEITORA" in s.flags),
    ("Guardians 22: Selenara in Moon Grotto", lambda s, m: "FLAG_HALUNA_MET_SELENARA" in s.flags),
    ("Guardians 22: Solkoa on Route 7", lambda s, m: "FLAG_HALUNA_MET_SOLKOA" in s.flags),
    ("Deep 23: Perla tells about the song", lambda s, m: s.var("VAR_HALUNA_DEPTH") >= 1),
    ("Deep 24: three tide tablets", lambda s, m: s.var("VAR_HALUNA_DEPTH") >= 2),
    ("Deep 25: Murena beaten in the Sunken Temple", lambda s, m: s.var("VAR_HALUNA_DEPTH") >= 3),
    ("Deep 25: Lugia", lambda s, m: "FLAG_HALUNA_MET_LUGIA" in s.flags),
    ("Deep 25: Perla's treasure", lambda s, m: s.var("VAR_HALUNA_DEPTH") >= 4),
    ("Sky 26: Rayquaza in the ISLAND PAD", lambda s, m: "FLAG_HALUNA_RIDE_RAYQUAZA" in s.flags),
    ("Sky 26: Aeria beaten", lambda s, m: s.var("VAR_HALUNA_SKY") >= 1),
    ("Sky 26: Ho-Oh", lambda s, m: "FLAG_HALUNA_MET_HOOH" in s.flags),
    ("Springs 27: Suicune", lambda s, m: "FLAG_HALUNA_MET_SUICUNE" in s.flags),
] + [(f"side quest {k}", (lambda k: lambda s, m: f"FLAG_HALUNA_SIDE_{k}" in s.flags)(k))
     for k in ("NIGHTLIGHT", "HORSEA", "BAIT", "RELICS", "TOGETIC", "SKYLETTER")] + [
    ("Battle Tree: battle room (post-game)", lambda s, m: "MAP_HALUNA_KAMPFBAUM_RAUM" in m),
]


def report():
    st, maps, order, seen = main()
    if VERBOSE:
        print("story log:")
        for mid, s, gained in order:
            print(f"  {mid:45s} {s:55s} {' '.join(gained)[:160]}")
    ok = True
    print("checks:")
    for name, fn in GOALS:
        r = fn(st, maps)
        ok &= r
        print(f"  [{'OK' if r else '--'}] {name}")
    haluna = sorted(m for m in MAPS if m.startswith("MAP_HALUNA_"))
    missing = [m for m in haluna if m not in maps]
    print(f"Haluna maps reached: {len(haluna) - len(missing)}/{len(haluna)}")
    for m in missing:
        print("  not reachable:", m)
    ok &= not missing
    # people nobody can walk up to (e.g. an island without a landing)
    _, talk, _, _ = explore(st, set())
    tiles = {(m, x, y) for (m, x, y, e, f) in seen}
    lonely = []
    for mid in haluna:
        for i, o in enumerate(MAPS[mid].get("object_events", [])):
            if (mid, i) in talk:
                continue
            if not any((mid, o["x"] + dx * k, o["y"] + dy * k) in tiles
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) for k in (1, 2)):
                lonely.append(f"{mid} {o['x']},{o['y']} {o['script']}")
    print(f"people/items out of reach: {len(lonely)}")
    for l in lonely:
        print("  out of reach:", l)
    ok &= not lonely
    bad_gfx = missing_gfx()
    print(f"people with graphics missing in Emerald: {len(bad_gfx)}")
    for l in bad_gfx:
        print("  missing graphics:", l)
    ok &= not bad_gfx
    print("RESULT:", "the game can be finished" if ok else "PROBLEMS FOUND")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(report())
