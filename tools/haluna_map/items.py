#!/usr/bin/env python3
"""
Items on the Haluna routes and caves: visible item balls and hidden items.

Runs after build_maps.py has written the maps (build_maps calls place_all() at the end; it can
also be run on its own). For every map in TIERS it picks spots automatically:
  - only tiles the player can really reach (tools/haluna_test/progression.py, end-game state),
    on land, walkable, away from warps, people, signs, triggers and map edges;
  - visible balls preferably in dead ends and corners (exploring pays off) and never where the
    ball would cut a path in two (connectivity check);
  - hidden items (DexNav / Dowsing) in quiet spots, a few tiles away from the balls.
Items get stronger with the story; spots and items are fixed per map (seeded by the map id).
Flags: unused vanilla Hoenn FLAG_ITEM_* / FLAG_HIDDEN_ITEM_* (the Hoenn maps are not in the game).
"""
import collections
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gimmicks   # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# map -> tier (story order)
TIERS = {
    "MAP_HALUNA_ROUTE_1": 1, "MAP_HALUNA_ROUTE_2": 1, "MAP_HALUNA_KORALLENRIFF": 1,
    "MAP_HALUNA_ROUTE_3": 2, "MAP_HALUNA_ROUTE_4": 2, "MAP_HALUNA_GLUTKRATER": 2,
    "MAP_HALUNA_ROUTE_5": 2, "MAP_HALUNA_MONDGROTTE": 2,
    "MAP_HALUNA_ROUTE_6": 3, "MAP_HALUNA_ROUTE_7": 3, "MAP_HALUNA_ROUTE_8": 3,
    "MAP_HALUNA_DSCHUNGELRUINEN": 3, "MAP_HALUNA_ROUTE_9": 3, "MAP_HALUNA_STURMFELS": 3,
    "MAP_HALUNA_SALZHOEHLE": 3, "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER": 3,
    "MAP_HALUNA_ROUTE_10": 4, "MAP_HALUNA_ROUTE_11": 4, "MAP_HALUNA_ROUTE_12": 4,
    "MAP_HALUNA_GLASSTRAND": 4, "MAP_HALUNA_HIMMELSPFAD": 4,
    "MAP_HALUNA_URZEITWALD": 5, "MAP_HALUNA_WAECHTERSCHREIN": 5,
    # tier 6 comes last, so the flags of all older items stay the same
    "MAP_HALUNA_UNTERWASSER_KORALLENRIFF": 6, "MAP_HALUNA_UNTERWASSER_ROUTE_8": 6, "MAP_HALUNA_UNTERWASSER_ROUTE_9": 6,
    "MAP_HALUNA_UNTERWASSER_ROUTE_12": 6, "MAP_HALUNA_QUELLGROTTE": 6, "MAP_HALUNA_TIEFENTEMPEL": 6,
    "MAP_HALUNA_WOLKENINSELN": 6,
}

# per tier: pool of visible items, pool of hidden items, a TM / special for the best spot
VISIBLE = {
    1: ["POTION", "POKE_BALL", "ANTIDOTE", "PARALYZE_HEAL", "ORAN_BERRY", "POKE_BALL", "REPEL"],
    2: ["SUPER_POTION", "GREAT_BALL", "BURN_HEAL", "ETHER", "REPEL", "X_ATTACK", "QUICK_BALL",
        "AWAKENING", "ESCAPE_ROPE"],
    3: ["HYPER_POTION", "ULTRA_BALL", "REVIVE", "SUPER_REPEL", "FULL_HEAL", "ETHER", "X_DEFENSE",
        "QUICK_BALL", "DUSK_BALL", "MAX_ETHER"],
    4: ["MAX_POTION", "ULTRA_BALL", "REVIVE", "MAX_REPEL", "FULL_HEAL", "MAX_ETHER", "ELIXIR",
        "TIMER_BALL"],
    5: ["FULL_RESTORE", "MAX_REVIVE", "ULTRA_BALL", "MAX_ELIXIR", "PP_UP", "RARE_CANDY"],
    6: ["BIG_PEARL", "FULL_RESTORE", "RARE_CANDY", "DIVE_BALL", "PEARL_STRING", "PP_UP", "MAX_REVIVE"],
}
HIDDEN = {
    1: ["POTION", "ORAN_BERRY", "PECHA_BERRY", "POKE_BALL", "HEART_SCALE"],
    2: ["SUPER_POTION", "CHERI_BERRY", "RAWST_BERRY", "GREAT_BALL", "STARDUST", "HEART_SCALE"],
    3: ["HYPER_POTION", "SITRUS_BERRY", "NUGGET", "PEARL", "STARDUST", "HEART_SCALE", "REVIVE"],
    4: ["MAX_POTION", "LUM_BERRY", "BIG_PEARL", "STAR_PIECE", "NUGGET", "PP_UP"],
    5: ["RARE_CANDY", "BIG_NUGGET", "PP_MAX", "STAR_PIECE", "MAX_REVIVE"],
    6: ["BIG_PEARL", "COMET_SHARD", "PEARL_STRING", "RARE_CANDY", "HEART_SCALE", "BOTTLE_CAP"],
}
SPECIAL = {   # one per map at the most remote spot
    1: ["TM_PROTECT", "TM_REST", "TM_BULLET_SEED"],
    2: ["TM_DIG", "TM_SHOCK_WAVE", "FIRE_STONE", "THUNDER_STONE", "TM_BULK_UP", "TM_TAUNT"],
    3: ["WATER_STONE", "LEAF_STONE", "TM_SHADOW_BALL", "TM_GIGA_DRAIN", "TM_SLUDGE_BOMB", "RARE_CANDY",
        "TM_BRICK_BREAK", "MOON_STONE", "TM_IRON_TAIL"],
    4: ["TM_EARTHQUAKE", "TM_ICE_BEAM", "TM_THUNDERBOLT", "TM_FLAMETHROWER", "SUN_STONE",
        "RARE_CANDY", "DUSK_STONE"],
    5: ["TM_HYPER_BEAM", "TM_FIRE_BLAST", "TM_BLIZZARD", "RARE_CANDY", "SHINY_STONE"],
    6: ["PRISM_SCALE", "DEEP_SEA_TOOTH", "DRAGON_SCALE", "ABILITY_CAPSULE", "WATER_STONE", "PP_MAX", "BOTTLE_CAP"],
}
BALL_GFX = "OBJ_EVENT_GFX_HALUNA_ITEM"   # coconut ball, tools/haluna_ui/item_gfx.py
COUNTS = {1: (2, 1), 2: (3, 2), 3: (3, 2), 4: (3, 2), 5: (3, 2), 6: (3, 2)}   # (visible incl. special, hidden)


def p(*a):
    return os.path.join(ROOT, *a)


def defined(prefix, header):
    return set(re.findall(r"#define (" + prefix + r"\w+)\s", open(p(header)).read()))


def free_flags():
    fl = open(p("include/constants/flags.h")).read()
    # skip the FRLG names that are only defined as 0 in Emerald builds
    items = [n for n, v in re.findall(r"#define (FLAG_ITEM_\w+)\s+(\S+)", fl) if v != "0"]
    hidden = [n for n, v in re.findall(r"#define (FLAG_HIDDEN_ITEM_\w+)\s+(\S+)", fl) if v != "0"]
    used = set()
    for path_ in ([os.path.join(p("data/maps"), d, f) for d in os.listdir(p("data/maps")) if d.startswith("Haluna")
                   for f in ("scripts.inc",)]
                  + [os.path.join(p("src"), f) for f in os.listdir(p("src")) if f.endswith(".c")]
                  + [os.path.join(p("data/scripts"), f) for f in os.listdir(p("data/scripts")) if f.startswith("haluna")]):
        if os.path.exists(path_):
            used |= set(re.findall(r"FLAG_(?:HIDDEN_)?ITEM_\w+", open(path_, errors="replace").read()))
    return [f for f in items if f not in used], [f for f in hidden if f not in used]


def behaviors():
    out, val = {}, 0
    src = open(p("include/constants/metatile_behaviors.h")).read()
    for name, v in re.findall(r"^\s*(MB_\w+)\s*(?:=\s*(\w+))?,", src, re.M):
        if v:
            val = int(v, 0)
        out[name] = val
        val += 1
    return out


def place_all(verbose=True):
    sys.path.insert(0, p("tools", "haluna_test"))
    import progression as P   # reads the freshly written maps

    known = set(re.findall(r"\b(ITEM_\w+)\s*=", open(p("include/constants/items.h")).read()))
    known |= {"ITEM_TM_" + mv for mv in re.findall(r"F\((\w+)\)", open(p("include/constants/tms_hms.h")).read())}
    for pool in list(VISIBLE.values()) + list(HIDDEN.values()) + list(SPECIAL.values()):
        for it in pool:
            assert "ITEM_" + it in known, "unknown item " + it

    # strip earlier item events (this script owns every item ball / hidden item on these maps)
    for mid in TIERS:
        m = P.MAPS[mid]
        m["object_events"] = [o for o in m.get("object_events", [])
                            if o["graphics_id"] not in ("OBJ_EVENT_GFX_ITEM_BALL", BALL_GFX)
                            and not o.get("script", "").startswith("HalunaSide_")]   # sidequests.py adds them again
        m["bg_events"] = [b for b in m.get("bg_events", []) if b["type"] != "hidden_item"]

    st, maps, order, seen = P.main()
    reach = collections.defaultdict(dict)      # map -> (x, y) -> elevation (on land)
    for (mid, x, y, el, surf) in sorted(seen, key=repr):   # sorted: set order depends on the hash seed
        if mid in TIERS and not surf:
            reach[mid][(x, y)] = el

    mb = behaviors()
    FLOOR = {mb[n] for n in ("MB_NORMAL", "MB_TALL_GRASS", "MB_LONG_GRASS", "MB_SAND", "MB_DEEP_SAND",
                             "MB_ASHGRASS", "MB_CAVE", "MB_NO_SURFACING", "MB_FOOTPRINTS", "MB_SHORT_GRASS") if n in mb}
    vis_flags, hid_flags = free_flags()
    vis_flags.reverse()
    hid_flags.reverse()
    report = []
    missing = []
    for mid in sorted(TIERS, key=lambda k: (TIERS[k], k)):
        tier = TIERS[mid]
        m = P.MAPS[mid]
        g = P.grid(mid)
        tiles = reach.get(mid, {})
        rng = random.Random(mid)
        busy = set()
        for o in m.get("object_events", []):
            busy.add((o["x"], o["y"]))
        for b in m.get("bg_events", []):
            busy.add((b["x"], b["y"]))
        for c in m.get("coord_events", []):
            busy.add((c["x"], c["y"]))
        warps = {(w["x"], w["y"]) for w in m.get("warp_events", [])}

        def ok(x, y):
            if (x, y) not in tiles or (x, y) in busy:
                return False
            col, el, beh = g.at(x, y)
            if col != 0 or beh not in FLOOR:
                return False
            if x < 2 or y < 2 or x >= g.w - 2 or y >= g.h - 2:
                return False
            for wx, wy in warps:
                if abs(wx - x) + abs(wy - y) <= 2:
                    return False
            for bx, by in busy:
                if abs(bx - x) + abs(by - y) <= 1:
                    return False
            return True

        def blocked(x, y):
            return (x, y) not in tiles

        def components(removed):
            left = set(tiles) - removed
            n = 0
            while left:
                n += 1
                q = [left.pop()]
                while q:
                    x, y = q.pop()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        t = (x + dx, y + dy)
                        if t in left:
                            left.remove(t)
                            q.append(t)
            return n

        base = components(set())
        cands = sorted(t for t in tiles if ok(*t))
        # dead-end score: walls around (more = more hidden), plus distance from the map's paths
        def score(t):
            x, y = t
            walls = sum(blocked(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            return walls * 10 + rng.random() * 9
        cands.sort(key=score, reverse=True)

        n_vis, n_hid = COUNTS[tier]
        placed = []
        balls = set()
        for t in cands:
            if len(placed) >= n_vis:
                break
            if any(abs(t[0] - b[0]) + abs(t[1] - b[1]) < 6 for b in balls):
                continue
            if components(balls | {t}) > base:
                continue   # would cut a path
            balls.add(t)
            placed.append(t)
        objs = m.setdefault("object_events", [])
        pool = VISIBLE[tier][:]
        rng.shuffle(pool)
        for i, (x, y) in enumerate(placed):
            item = rng.choice(SPECIAL[tier]) if i == 0 else pool[i % len(pool)]
            objs.append({
                "graphics_id": BALL_GFX, "x": x, "y": y, "elevation": max(1, tiles[(x, y)] or 3),
                "movement_type": "MOVEMENT_TYPE_LOOK_AROUND", "movement_range_x": 0, "movement_range_y": 0,
                "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": "ITEM_" + item,
                "script": "Common_EventScript_FindItem", "flag": vis_flags.pop(),
            })
            report.append(f"  {mid[9:]:28s} ball   {x:2d},{y:2d}  {item}")

        hid = []
        hpool = HIDDEN[tier][:]
        rng.shuffle(hpool)
        rest = [t for t in cands if t not in balls]
        rng.shuffle(rest)
        for t in rest:
            if len(hid) >= n_hid:
                break
            if any(abs(t[0] - b[0]) + abs(t[1] - b[1]) < 5 for b in list(balls) + hid):
                continue
            hid.append(t)
        bgs = m.setdefault("bg_events", [])
        for i, (x, y) in enumerate(hid):
            item = hpool[i % len(hpool)]
            bgs.append({"type": "hidden_item", "x": x, "y": y, "elevation": 3, "item": "ITEM_" + item,
                        "flag": hid_flags.pop()})
            report.append(f"  {mid[9:]:28s} hidden {x:2d},{y:2d}  {item}")

        # Mega Stones / Z-Crystals as extra balls, Tera Shards as extra hidden items (gimmicks.py);
        # placed last so the regular items keep their spots
        taken = list(balls) + hid
        for want, kind in ((gimmicks.field_items(mid), "ball"), (gimmicks.shard_items(mid), "hidden")):
            for item in want:
                assert item in known, "unknown item " + item
                spot = None
                for gap in (6, 4, 3, 2):
                    for t in cands:
                        if t in taken or any(abs(t[0] - b[0]) + abs(t[1] - b[1]) < gap for b in taken):
                            continue
                        if kind == "ball" and components(balls | {t}) > base:
                            continue
                        spot = t
                        break
                    if spot:
                        break
                if not spot:
                    missing.append(f"{item} on {mid} ({len(cands)} candidates, {len(taken)} taken)")
                    continue
                taken.append(spot)
                x, y = spot
                if kind == "ball":
                    balls.add(spot)
                    objs.append({
                        "graphics_id": BALL_GFX, "x": x, "y": y, "elevation": max(1, tiles[(x, y)] or 3),
                        "movement_type": "MOVEMENT_TYPE_LOOK_AROUND", "movement_range_x": 0, "movement_range_y": 0,
                        "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": item,
                        "script": "Common_EventScript_FindItem", "flag": vis_flags.pop(0)   # other end: regular flags stay,
                    })
                else:
                    bgs.append({"type": "hidden_item", "x": x, "y": y, "elevation": 3, "item": item,
                                "flag": hid_flags.pop(0)})
                report.append(f"  {mid[9:]:28s} {kind:6s} {x:2d},{y:2d}  {item[5:]}")

        path_ = p("data", "maps", m["name"], "map.json")
        with open(path_, "w", encoding="utf-8") as f:
            json.dump(m, f, indent=2, ensure_ascii=False)
            f.write("\n")
    assert not missing, "no spot for " + "; ".join(missing)
    if verbose:
        print("\n".join(report))
        print(f"items: {sum(' ball ' in r for r in report)} balls, {sum(' hidden ' in r for r in report)} hidden")
    return report


if __name__ == "__main__":
    place_all()
