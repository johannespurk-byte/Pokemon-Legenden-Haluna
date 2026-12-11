#!/usr/bin/env python3
"""
Mega Evolution, Z-Moves and Terastallization in the Haluna-Archipel: who gives what, and where
the stones, crystals and shards lie.

Story (the island seals, build_maps.trial_scripts adds the gifts after the TM):
  seal 1  Z-Power Ring + Waterium Z (+ the partner's own Z-Crystal: Alola starters, Pikachu, Eevee)
  seal 2-8  the Z-Crystal of the island's type
  seal 4  Mega Ring (+ the partner's Mega Stone, if its line has one)
  seal 7  Tera Orb (charged; it refills whenever the party is healed)
Field (items.py places these as extra item balls / hidden items):
  Mega Stones lie where their Pokemon lives, mostly from tier 3 on (after the Mega Ring);
  the other type Z-Crystals and the species Z-Crystals lie on themed routes and caves;
  one Tera Shard per type is hidden somewhere fitting, the Stellar Shard in the Guardian Shrine.
A Tera Shard is used from the bag on a Pokemon and changes its Tera Type (src/party_menu.c).
"""

# arena -> list of gifts: (item, text label suffix, English text)
ARENA_GIFTS = {
    "HalunaPalmenhain_Arena": [
        ("Z_POWER_RING", "GiftZRing",
         "This Z-RING is a gift from the island\n"
         "elders to every trial goer.\\p"
         "When your Pokémon holds a Z-CRYSTAL,\n"
         "it can unleash a Z-MOVE once a battle!"),
        ("WATERIUM_Z", "GiftZ",
         "And this WATERIUM Z is proof that you\n"
         "passed my grand trial.\\p"
         "Give it to a Pokémon that knows a\n"
         "Water-type move!"),
        ("PARTNER_Z", "", ""),
    ],
    "HalunaAschental_Arena": [
        ("GROUNDIUM_Z", "GiftZ",
         "Take this GROUNDIUM Z as well.\\p"
         "It turns a Ground-type move into\n"
         "a mighty Z-MOVE!"),
    ],
    "HalunaThermalstadt_Arena": [
        ("FIRIUM_Z", "GiftZ",
         "Here, the FIRIUM Z! Let the flames\n"
         "of a Fire-type move blaze as a Z-MOVE!"),
    ],
    "HalunaFallhoehe_Arena": [
        ("FLYINIUM_Z", "GiftZ",
         "This FLYINIUM Z belongs to you now.\n"
         "It lifts a Flying-type move skyward!"),
        ("MEGA_RING", "GiftMegaRing",
         "One more thing. This MEGA RING was\n"
         "found in old ruins on the islands.\\p"
         "If a Pokémon holds its MEGA STONE,\n"
         "it can Mega Evolve once a battle.\\p"
         "MEGA STONES are hidden all over\n"
         "the islands, often near the Pokémon\\l"
         "they belong to. Keep your eyes open!"),
        ("PARTNER_MEGA", "", ""),
    ],
    "HalunaLianendorf_Arena": [
        ("GRASSIUM_Z", "GiftZ",
         "Take the GRASSIUM Z too. Grass-type\n"
         "moves will bloom into Z-MOVES!"),
    ],
    "HalunaDuenenposten_Arena": [
        ("ROCKIUM_Z", "GiftZ",
         "This ROCKIUM Z is hard as stone.\n"
         "It powers up a Rock-type move!"),
    ],
    "HalunaSternhafen_Arena": [
        ("PSYCHIUM_Z", "GiftZ",
         "The stars wanted you to have this\n"
         "PSYCHIUM Z for Psychic-type moves.\\p"),
        ("TERA_ORB", "GiftTeraOrb",
         "And this TERA ORB fell from the sky\n"
         "over Star Harbor long ago.\\p"
         "With it, one Pokémon per battle can\n"
         "Terastallize and take on its TERA TYPE.\\p"
         "The orb recharges whenever your\n"
         "Pokémon are fully healed.\\p"
         "TERA SHARDS from the islands can\n"
         "change a Pokémon's TERA TYPE."),
    ],
    "HalunaPerlendorf_Arena": [
        ("FAIRIUM_Z", "GiftZ",
         "Last, the FAIRIUM Z. May it make your\n"
         "Fairy-type moves shine!"),
    ],
}

# the partner (build_maps.STARTER_GROUPS order: region, slot) -> items
PARTNER_Z = {
    (0, 0): ["DECIDIUM_Z"], (0, 1): ["INCINIUM_Z"], (0, 2): ["PRIMARIUM_Z"],
    (9, 0): ["PIKANIUM_Z"], (9, 1): ["EEVIUM_Z"],
}
PARTNER_MEGA = {
    (1, 0): ["VENUSAURITE"], (1, 1): ["CHARIZARDITE_X", "CHARIZARDITE_Y"], (1, 2): ["BLASTOISINITE"],
    (2, 0): ["MEGANIUMITE"], (2, 2): ["FERALIGITE"],
    (3, 0): ["SCEPTILITE"], (3, 1): ["BLAZIKENITE"], (3, 2): ["SWAMPERTITE"],
    (5, 1): ["EMBOARITE"],
    (6, 0): ["CHESNAUGHTITE"], (6, 1): ["DELPHOXITE"], (6, 2): ["GRENINJITE"],
    (9, 0): ["RAICHUNITE_X", "RAICHUNITE_Y"],
}
PARTNER_TEXT = {
    "PARTNER_Z": ("GiftPartnerZ",
                  "Oh, and your partner should have its\n"
                  "very own Z-CRYSTAL. Here you go!"),
    "PARTNER_MEGA": ("GiftPartnerMega",
                     "Your partner's line can Mega Evolve!\n"
                     "Its MEGA STONE is yours, too."),
}

# map -> item balls (placed at remote spots, after the regular items)
FIELD = {
    "MAP_HALUNA_ROUTE_1": ["NORMALIUM_Z"],
    "MAP_HALUNA_ROUTE_2": ["EEVIUM_Z"],
    "MAP_HALUNA_KORALLENRIFF": ["FIGHTINIUM_Z", "TATSUGIRINITE"],
    "MAP_HALUNA_ROUTE_4": ["POISONIUM_Z"],
    "MAP_HALUNA_ROUTE_5": ["BUGINIUM_Z"],
    "MAP_HALUNA_MONDGROTTE": ["DARKINIUM_Z", "SABLENITE", "CLEFABLITE"],
    "MAP_HALUNA_ROUTE_7": ["LYCANIUM_Z", "SCOVILLAINITE"],
    "MAP_HALUNA_ROUTE_8": ["ALORAICHIUM_Z"],
    "MAP_HALUNA_DSCHUNGELRUINEN": ["GHOSTIUM_Z", "MIMIKIUM_Z", "GOLURKITE"],
    "MAP_HALUNA_ROUTE_9": ["SHARPEDONITE"],
    "MAP_HALUNA_STURMFELS": ["ELECTRIUM_Z", "EELEKTROSSITE"],
    "MAP_HALUNA_SALZHOEHLE": ["CRABOMINITE"],
    "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER": ["ICIUM_Z", "GLIMMORANITE", "GLALITITE", "FROSLASSITE"],
    "MAP_HALUNA_ROUTE_10": ["BARBARACITE", "DRAGALGITE"],
    "MAP_HALUNA_GLASSTRAND": ["STEELIUM_Z", "PYROARITE", "GOLISOPITE"],
    "MAP_HALUNA_HIMMELSPFAD": ["KOMMONIUM_Z", "GYARADOSITE", "TYRANITARITE", "SALAMENCITE", "METAGROSSITE", "BAXCALIBRITE"],
    "MAP_HALUNA_URZEITWALD": ["DRAGONIUM_Z", "DRAGONINITE", "GARCHOMPITE"],
    # new items only at the end of the last map: item flags are handed out in order, so an item
    # added anywhere else would move the flags (and the picked-up state in saves) of later items
    "MAP_HALUNA_WAECHTERSCHREIN": ["TAPUNIUM_Z", "DRAMPANITE", "GARCHOMPITE_Z"],
}

# map -> hidden Tera Shards (one per type, Stellar in the shrine)
SHARDS = {
    "MAP_HALUNA_ROUTE_1": ["NORMAL"],
    "MAP_HALUNA_KORALLENRIFF": ["WATER", "POISON"],
    "MAP_HALUNA_GLUTKRATER": ["FIRE"],
    "MAP_HALUNA_ROUTE_5": ["BUG"],
    "MAP_HALUNA_MONDGROTTE": ["FAIRY", "DARK"],
    "MAP_HALUNA_ROUTE_7": ["GROUND", "FIGHTING"],
    "MAP_HALUNA_DSCHUNGELRUINEN": ["GHOST"],
    "MAP_HALUNA_STURMFELS": ["ELECTRIC", "FLYING"],
    "MAP_HALUNA_SALZHOEHLE": ["ROCK"],
    "MAP_HALUNA_SALZHOEHLE_KRISTALLKAMMER": ["ICE"],
    "MAP_HALUNA_GLASSTRAND": ["STEEL"],
    "MAP_HALUNA_HIMMELSPFAD": ["DRAGON"],
    "MAP_HALUNA_URZEITWALD": ["GRASS", "DRAGON"],
    "MAP_HALUNA_WAECHTERSCHREIN": ["STELLAR", "PSYCHIC"],
}


def field_items(mid):
    return ["ITEM_" + it for it in FIELD.get(mid, [])]


def shard_items(mid):
    return [f"ITEM_{t}_TERA_SHARD" for t in SHARDS.get(mid, [])]


def _string_lines(english):
    """English text with newline / \\p / \\l markers -> .string lines"""
    parts, cur = [], ""
    i = 0
    while i < len(english):
        c = english[i]
        if c == "\n":
            parts.append(cur + "\\n")
            cur = ""
        elif english.startswith("\\p", i) or english.startswith("\\l", i):
            parts.append(cur + english[i:i + 2])
            cur = ""
            i += 2
            if i < len(english) and english[i] == "\n":
                i += 1
            continue
        else:
            cur += c
        i += 1
    if cur:
        parts.append(cur)
    if parts and parts[-1].endswith("\\p"):
        parts[-1] = parts[-1][:-2]
    parts[-1] += "$"
    return [f'\t.string "{p}"' for p in parts]


def partner_switch(P, kind, table):
    """script lines: give the partner's items (VAR_HALUNA_PARTNER = 1 + region * 3 + slot)"""
    label, text = PARTNER_TEXT[kind]
    lines = [f"\tswitch VAR_HALUNA_PARTNER"]
    for (r, s) in sorted(table):
        lines.append(f"\tcase {1 + r * 3 + s}, {P}_EventScript_{label}_{r}_{s}")
    lines.append(f"\tgoto {P}_EventScript_{label}_Done")
    subs = []
    for (r, s), items in sorted(table.items()):
        subs.append(f"{P}_EventScript_{label}_{r}_{s}::")
        subs.append(f"\tmsgbox {P}_Text_{label}, MSGBOX_DEFAULT")
        for it in items:
            subs.append(f"\tgiveitem ITEM_{it}")
        subs.append(f"\tgoto {P}_EventScript_{label}_Done")
        subs.append("")
    return lines, subs, [f"{P}_EventScript_{label}_Done:"], (label, text)


def inject(P, scripts):
    """adds the arena's gifts right after the TM explanation of {P}_EventScript_GiveTM"""
    gifts = ARENA_GIFTS.get(P)
    if not gifts:
        return scripts
    anchor = f"\tmsgbox {P}_Text_ExplainTM, MSGBOX_DEFAULT\n"
    assert scripts.count(anchor) == 1, P
    body, extra, texts = [], [], []
    for item, label, english in gifts:
        if item in PARTNER_TEXT:
            table = PARTNER_Z if item == "PARTNER_Z" else PARTNER_MEGA
            lines, subs, done, (lab, txt) = partner_switch(P, item, table)
            body += lines + done
            extra += subs
            texts.append((lab, txt))
            continue
        body.append(f"\tmsgbox {P}_Text_{label}, MSGBOX_DEFAULT")
        body.append(f"\tgiveitem ITEM_{item}")
        if item == "TERA_ORB":
            body.append("\tsetflag FLAG_HALUNA_TERA_ORB_CHARGED")
        texts.append((label, english))
    scripts = scripts.replace(anchor, anchor + "\n".join(body) + "\n", 1)
    out = scripts.rstrip("\n") + "\n\n" + "\n".join(extra)
    for label, english in texts:
        out += f"{P}_Text_{label}:\n" + "\n".join(_string_lines(english)) + "\n\n"
    return out


def patch_file(path, P):
    """existing (possibly hand-edited) arena scripts.inc: add the gifts once"""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if f"{P}_Text_Gift" in text:
        return
    with open(path, "w", encoding="utf-8") as f:
        f.write(inject(P, text))
