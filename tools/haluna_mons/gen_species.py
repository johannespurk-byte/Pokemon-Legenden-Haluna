"""Writes the game data of the Haluna Pokémon from species2.py (the wild ones of mons2.py / mons3.py).

    python3 tools/haluna_mons/gen_species.py

  src/data/pokemon/haluna_mons2.h                          graphics and level-up learnsets
  src/data/pokemon/species_info/haluna_wild_families.h     species info
  include/constants/species.h, include/constants/pokedex.h species, national dex and Haluna dex order
  src/data/pokemon/pokedex_orders.h                        alphabetical / weight / height orders
  src/data/pokemon/all_learnables.json                     teachable moves (from model species)
  tools/haluna_lang/de/haluna_mons.tsv, names_mons.tsv     German dex texts and categories
Safe to run again: everything it adds is replaced, not doubled.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import render, bbox  # noqa: E402
import mons2  # noqa: E402
import mons3  # noqa: E402
import details  # noqa: E402,F401  (hand-placed details change a few picture sizes)
import mons4  # noqa: E402
import mons5  # noqa: E402
import mons6  # noqa: E402
import mons7  # noqa: E402
from species2 import SPECIES, STARTER_EVOS  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MONS = {m.name: m for m in mons2.MONS2 + mons3.MONS3 + mons4.MONS4 + mons5.MONS5 + mons6.MONS6 + mons7.MONS7}
LAST_OLD = 'KORALLON'

# moves by type, from the first moves to the strongest
TYPE_MOVES = {
    'NORMAL': ['TACKLE', 'QUICK_ATTACK', 'HEADBUTT', 'WORK_UP', 'BODY_SLAM', 'DOUBLE_EDGE'],
    'FIGHTING': ['ROCK_SMASH', 'LOW_KICK', 'BRICK_BREAK', 'BULK_UP', 'DRAIN_PUNCH', 'CLOSE_COMBAT'],
    'POISON': ['POISON_STING', 'ACID', 'VENOSHOCK', 'TOXIC', 'POISON_JAB', 'GUNK_SHOT'],
    'GHOST': ['ASTONISH', 'SHADOW_SNEAK', 'HEX', 'CONFUSE_RAY', 'SHADOW_BALL', 'PHANTOM_FORCE'],
    'PSYCHIC': ['CONFUSION', 'PSYBEAM', 'PSYSHOCK', 'CALM_MIND', 'PSYCHIC', 'FUTURE_SIGHT'],
    'STEEL': ['METAL_CLAW', 'BULLET_PUNCH', 'IRON_HEAD', 'IRON_DEFENSE', 'FLASH_CANNON', 'HEAVY_SLAM'],
    'DARK': ['BITE', 'FEINT_ATTACK', 'SUCKER_PUNCH', 'NASTY_PLOT', 'CRUNCH', 'DARK_PULSE'],
    'DRAGON': ['DRAGON_BREATH', 'TWISTER', 'DRAGON_TAIL', 'DRAGON_DANCE', 'DRAGON_CLAW', 'DRAGON_PULSE'],
    'FIRE': ['EMBER', 'FLAME_WHEEL', 'FIRE_FANG', 'WILL_O_WISP', 'FLAMETHROWER', 'FLARE_BLITZ'],
    'WATER': ['WATER_GUN', 'AQUA_JET', 'BUBBLE_BEAM', 'RAIN_DANCE', 'WATER_PULSE', 'HYDRO_PUMP'],
    'GRASS': ['ABSORB', 'RAZOR_LEAF', 'MEGA_DRAIN', 'LEECH_SEED', 'SEED_BOMB', 'ENERGY_BALL'],
    'ELECTRIC': ['THUNDER_SHOCK', 'SPARK', 'SHOCK_WAVE', 'THUNDER_WAVE', 'DISCHARGE', 'THUNDERBOLT'],
    'ICE': ['POWDER_SNOW', 'ICE_SHARD', 'ICY_WIND', 'MIST', 'AURORA_BEAM', 'ICE_BEAM'],
    'GROUND': ['MUD_SLAP', 'SAND_ATTACK', 'BULLDOZE', 'DIG', 'EARTH_POWER', 'EARTHQUAKE'],
    'ROCK': ['ROCK_THROW', 'ROCK_TOMB', 'ANCIENT_POWER', 'STEALTH_ROCK', 'ROCK_SLIDE', 'STONE_EDGE'],
    'BUG': ['STRUGGLE_BUG', 'BUG_BITE', 'SILVER_WIND', 'U_TURN', 'X_SCISSOR', 'BUG_BUZZ'],
    'FLYING': ['GUST', 'PECK', 'WING_ATTACK', 'ROOST', 'AIR_SLASH', 'BRAVE_BIRD'],
    'FAIRY': ['FAIRY_WIND', 'DISARMING_VOICE', 'SWEET_KISS', 'DRAINING_KISS', 'DAZZLING_GLEAM', 'MOONBLAST'],
}
STATUS_FIRST = {'NORMAL': 'GROWL', 'FIGHTING': 'LEER', 'POISON': 'POISON_GAS', 'GHOST': 'LICK', 'PSYCHIC': 'DISABLE',
                'STEEL': 'HARDEN', 'DARK': 'LEER', 'DRAGON': 'LEER', 'FIRE': 'GROWL', 'WATER': 'WITHDRAW',
                'GRASS': 'GROWTH', 'ELECTRIC': 'CHARGE', 'ICE': 'HAZE', 'GROUND': 'SAND_ATTACK', 'ROCK': 'HARDEN',
                'BUG': 'STRING_SHOT', 'FLYING': 'SAND_ATTACK', 'FAIRY': 'BABY_DOLL_EYES'}


def C(name):
    return name.upper()


def camel(name):
    return name[0].upper() + name[1:].lower()


def family_root():
    roots = dict(STARTER_EVOS)
    for s in SPECIES:
        if s['evo']:
            roots[s['evo'][1]] = s['name'].upper()
        if s.get('base'):
            roots[s['name'].upper()] = s['base']
    return roots


def base_learnset(s):
    """New evolutions (mons7.py): the moves of the first stage, one when it evolves and the extra ones."""
    t = open(os.path.join(ROOT, 'src/data/pokemon/level_up_learnsets/gen_9.h')).read()
    body = re.search(r's%sLevelUpLearnset\[\] = \{(.*?)LEVEL_UP_END' % camel(s['base']), t, re.S).group(1)
    out = [(int(lv), mv) for lv, mv in re.findall(r'LEVEL_UP_MOVE\(\s*(\d+), MOVE_(\w+)\)', body)]
    out += [(lv, mv) for lv, mv in s['extra'] if mv not in [m for _, m in out]]
    return [(0, s['evo_move'])] + sorted(((lv, mv) for lv, mv in out if mv != s['evo_move']), key=lambda x: x[0])


def learnset(s, evolved):
    if s.get('base'):
        return base_learnset(s)
    a, b = s['types']
    la, lb = TYPE_MOVES[a], TYPE_MOVES[b if b != a else 'NORMAL']
    pool = []
    for i in range(6):
        for mv in (la[i], lb[i]):
            if mv not in pool:
                pool.append(mv)
    first = ['TACKLE' if 'TACKLE' not in pool[:1] else 'SCRATCH', STATUS_FIRST[a]]
    moves = []
    for mv in first + pool:
        if mv not in [m for _, m in moves]:
            moves.append((None, mv))
    out = []
    if evolved:
        lv = [1, 1, 1, 4, 8, 12, 16, 20, 25, 30, 35, 40, 45, 50, 55]
        out.append((0, pool[len(pool) // 2 + 1]))     # learnt when it evolves
    else:
        lv = [1, 1, 4, 7, 10, 13, 16, 20, 24, 28, 32, 36, 40, 44, 48]
    for i, (_, mv) in enumerate(moves):
        if not any(m == mv for _, m in out):
            out.append((lv[min(i, len(lv) - 1)], mv))
    out += [(lv2, mv) for lv2, mv in s['extra'] if mv not in [m for _, m in out]]
    return out


def ceil8(v):
    return (v + 7) // 8 * 8


def pic_sizes(m):
    s = getattr(m, 'battle_scale', 1.0)
    org = (32 * (1 - s), 64 * (1 - s))
    f0 = render(m.views['front'](0), m.regions, 64, scale=s, origin=org, shift=m.shift.get(0))
    bk = render(m.views['back'](0), m.regions, 64, scale=min(1.0, s + 0.1), origin=(32 * (0.9 - s), 64 * (0.9 - s)) if s < 1 else (0, 0))
    fb, bb = bbox(f0), bbox(bk)
    return (min(64, ceil8(fb[2] - fb[0] + 1)), min(64, ceil8(fb[3] - fb[1] + 1)), 63 - fb[3],
            min(64, ceil8(bb[2] - bb[0] + 1)), min(64, ceil8(bb[3] - bb[1] + 1)), 63 - bb[3])


# ---------------------------------------------------------------------------------- C files
def gfx_block(n):
    c, low = camel(n), n.lower()
    return f'''const u32 gMonFrontPic_{c}[] = INCGFX_U32("graphics/pokemon/{low}/anim_front.png", ".4bpp.smol");
const u16 gMonPalette_{c}[] = INCGFX_U16("graphics/pokemon/{low}/normal.pal", ".gbapal");
const u32 gMonBackPic_{c}[] = INCGFX_U32("graphics/pokemon/{low}/back.png", ".4bpp.smol");
const u16 gMonShinyPalette_{c}[] = INCGFX_U16("graphics/pokemon/{low}/shiny.pal", ".gbapal");
const u8 gMonIcon_{c}[] = INCGFX_U8("graphics/pokemon/{low}/icon.png", ".4bpp");
#if P_FOOTPRINTS
const u8 gMonFootprint_{c}[] = INCGFX_U8("graphics/pokemon/{low}/footprint.png", ".1bpp");
#endif //P_FOOTPRINTS
#if OW_POKEMON_OBJECT_EVENTS
const u32 gObjectEventPic_{c}[] = INCGFX_COMP("graphics/pokemon/{low}/overworld.png", ".4bpp", "-mwidth 4 -mheight 4");
#if OW_PKMN_OBJECTS_SHARE_PALETTES == FALSE
const u16 gOverworldPalette_{c}[] = INCGFX_U16("graphics/pokemon/{low}/overworld_normal.pal", ".gbapal");
const u16 gShinyOverworldPalette_{c}[] = INCGFX_U16("graphics/pokemon/{low}/overworld_shiny.pal", ".gbapal");
#endif //OW_PKMN_OBJECTS_SHARE_PALETTES
static const struct SpriteFrameImage sPicTable_{c}[] = {{
    overworld_ascending_frames(gObjectEventPic_{c}, 4, 4),
}};
#endif //OW_POKEMON_OBJECT_EVENTS
'''


def write_mons_h(evolved_set):
    out = ['// Haluna: graphics and level-up learnsets of the wild Haluna Pokémon (generated by',
           '// tools/haluna_mons/gen_species.py from species2.py, art from tools/haluna_mons/draw.py).', '']
    for s in SPECIES:
        out.append(gfx_block(s['name']))
    for s in SPECIES:
        c = camel(s['name'])
        out.append(f'static const struct LevelUpMove s{c}LevelUpLearnset[] = {{')
        for lv, mv in learnset(s, s['name'].upper() in evolved_set or s['legend']):
            out.append(f'    LEVEL_UP_MOVE({lv:2d}, MOVE_{mv}),')
        out.append('    LEVEL_UP_END')
        out.append('};')
    open(os.path.join(ROOT, 'src/data/pokemon/haluna_mons2.h'), 'w').write('\n'.join(out) + '\n')


def lines_c(lines):
    return '\n'.join('            "%s%s"' % (l.replace('"', '\\"'), '\\n' if i < len(lines) - 1 else '') for i, l in enumerate(lines))


def write_families(sizes, evolved_set):
    out = ['// Haluna: the wild Pokémon of the Haluna region (generated by tools/haluna_mons/gen_species.py',
           '// from species2.py; graphics and learnsets in src/data/pokemon/haluna_mons2.h).', '']
    for s in SPECIES:
        n, c = s['name'].upper(), camel(s['name'])
        hp, at, de, sp, sa, sd = s['stats']
        a, b = s['types']
        types = f'MON_TYPES(TYPE_{a})' if a == b else f'MON_TYPES(TYPE_{a}, TYPE_{b})'
        total = sum(s['stats'])
        evolved = n in evolved_set or s['legend']
        exp = round(total * (0.5 if s['evo'] or not evolved else 0.48)) if not evolved else round(total * 0.48)
        ev = max(range(6), key=lambda i: s['stats'][i])
        ev_name = ['HP', 'Attack', 'Defense', 'Speed', 'SpAttack', 'SpDefense'][ev]
        eg1, eg2 = s['eggs']
        eggs = f'MON_EGG_GROUPS(EGG_GROUP_{eg1})' if eg1 == eg2 else f'MON_EGG_GROUPS(EGG_GROUP_{eg1}, EGG_GROUP_{eg2})'
        fw, fh, fy, bw, bh, by = sizes[s['name']]
        evo = f"        .evolutions = EVOLUTION({{EVO_LEVEL, {s['evo'][0]}, SPECIES_{s['evo'][1]}}}),\n" if s['evo'] else ''
        gender = 'MON_GENDERLESS' if s['female'] is None else 'PERCENT_FEMALE(%s)' % ('%g' % s['female'])
        legend = ('        .isSubLegendary = TRUE,\n        .perfectIVCount = 3,\n' if s['legend'] else '')
        elev = ('        .enemyMonElevation = %d,\n' % s['elevation']) if s['elevation'] else ''
        if s['legend']:
            exp = round(total * 0.5)
        small = (fw <= 40 and fh <= 40)
        out.append(f'''    [SPECIES_{n}] =
    {{
        .baseHP        = {hp},
        .baseAttack    = {at},
        .baseDefense   = {de},
        .baseSpeed     = {sp},
        .baseSpAttack  = {sa},
        .baseSpDefense = {sd},
        .types = {types},
        .catchRate = {s['catch']},
        .expYield = {exp},
        .evYield_{ev_name} = {3 if s['legend'] else 2 if evolved else 1},
        .genderRatio = {gender},
        .eggCycles = {120 if s['legend'] else 20},
        .friendship = {0 if s['legend'] else 'STANDARD_FRIENDSHIP'},
        .growthRate = GROWTH_{s['growth']},
        .eggGroups = {eggs},
        .abilities = {{ ABILITY_{s['abil'][0]}, ABILITY_{s['abil'][1]}, ABILITY_{s['abil'][2]} }},
        .bodyColor = BODY_COLOR_{s['color']},
        .speciesName = _("{s['name']}"),
        .cryId = CRY_{s['cry']},
        .natDexNum = NATIONAL_DEX_{n},
        .categoryName = _("{s['cat']}"),
        .height = {s['h']},
        .weight = {s['w']},
        .description = COMPOUND_STRING(
{lines_c(s['en'])}),
        .pokemonScale = {470 if small else 256},
        .pokemonOffset = {12 if small else 0},
        .trainerScale = 256,
        .trainerOffset = 0,
        .frontPic = gMonFrontPic_{c},
        .frontPicSize = MON_COORDS_SIZE({fw}, {fh}),
        .frontPicYOffset = {fy},
        .frontAnimFrames = ANIM_FRAMES(
            ANIMCMD_FRAME(0, 15),
            ANIMCMD_FRAME(1, 15),
            ANIMCMD_FRAME(0, 15),
            ANIMCMD_FRAME(1, 15),
        ),
        .frontAnimId = {'ANIM_V_SQUISH_AND_BOUNCE' if not evolved else 'ANIM_GROW_VIBRATE'},
        .backPic = gMonBackPic_{c},
        .backPicSize = MON_COORDS_SIZE({bw}, {bh}),
        .backPicYOffset = {by},
        .backAnimId = BACK_ANIM_CONCAVE_ARC_SMALL,
        .palette = gMonPalette_{c},
        .shinyPalette = gMonShinyPalette_{c},
        .iconSprite = gMonIcon_{c},
        .iconPalIndex = {ICONS[s['name']]},
        .pokemonJumpType = PKMN_JUMP_TYPE_NORMAL,
        SHADOW(0, 0, {'SHADOW_SIZE_S' if small else 'SHADOW_SIZE_M'})
        FOOTPRINT({c})
        OVERWORLD(
            sPicTable_{c},
            SIZE_32x32,
            SHADOW_SIZE_M,
            TRACKS_FOOT,
            sAnimTable_Following,
            gOverworldPalette_{c},
            gShinyOverworldPalette_{c}
        )
        .levelUpLearnset = s{c}LevelUpLearnset,
        .teachableLearnset = s{c}TeachableLearnset,
{evo}{legend}{elev}    }},
''')
    open(os.path.join(ROOT, 'src/data/pokemon/species_info/haluna_wild_families.h'), 'w').write('\n'.join(out))


# ---------------------------------------------------------------------------------- constants
BEGIN, END = '    // Haluna wild (gen_species.py) begin\n', '    // Haluna wild (gen_species.py) end\n'


def replace_block(text, after_line, block_lines, indent='    '):
    text = re.sub(re.escape(BEGIN) + '.*?' + re.escape(END), '', text, flags=re.S)
    i = text.index(after_line) + len(after_line)
    return text[:i] + BEGIN + ''.join(block_lines) + END + text[i:]


def patch_constants():
    names = [s['name'].upper() for s in SPECIES]
    p = os.path.join(ROOT, 'include/constants/species.h')
    t = open(p).read()
    t = replace_block(t, '    SPECIES_%s,\n' % LAST_OLD, ['    SPECIES_%s,\n' % n for n in names])
    open(p, 'w').write(t)

    p = os.path.join(ROOT, 'include/constants/pokedex.h')
    t = open(p).read()
    t = replace_block(t, '    NATIONAL_DEX_%s,\n' % LAST_OLD, ['    NATIONAL_DEX_%s,\n' % n for n in names])
    t = re.sub(r'#define NATIONAL_DEX_COUNT  NATIONAL_DEX_\w+   // Haluna',
               '#define NATIONAL_DEX_COUNT  NATIONAL_DEX_%s   // Haluna' % names[-1], t)
    # the first stages of the new evolutions also stand in the Haluna dex
    bases = {s['name'].upper(): s['base'] for s in SPECIES if s.get('base')}
    k = t.index('#define FOREACH_SPECIES_IN_HOENN_DEX_ORDER')
    e = t.index('enum HoennDexOrder', k)
    t = t[:k] + re.sub(r'    F\((%s)\) \\\n' % '|'.join(bases.values()), '', t[k:e]) + t[e:]
    # Haluna (regional) dex in family order: every third stage right after its second stage
    t = re.sub(r'    F\((%s)\) \\\n' % '|'.join(names), '', t)
    nxt = {pre: n for n, pre in family_root().items()}
    for n, pre in STARTER_EVOS.items():
        anchor = '    F(%s) \\\n' % pre
        i = t.index(anchor) + len(anchor)
        t = t[:i] + '    F(%s) \\\n' % n + t[i:]
    final = []
    for n in [n for n in names if n not in STARTER_EVOS]:
        if n in final:
            continue
        final.append(n)
        k = n
        while k in nxt and nxt[k] in names and nxt[k] not in final:
            final.append(nxt[k])
            k = nxt[k]
    last = next((n for n, pre in STARTER_EVOS.items() if pre == LAST_OLD), LAST_OLD)   # after Korallina
    i = t.index('    F(%s) \\\n' % last) + len('    F(%s) \\\n' % last)
    t = t[:i] + ''.join(('    F(%s) \\\n' % bases[n] if n in bases else '') + '    F(%s) \\\n' % n for n in final) + t[i:]
    open(p, 'w').write(t)


def patch_first_stages():
    """Adds the evolution to the species info of the first stage (Lapras -> Laprarche ...)."""
    import glob
    mark = '   // Haluna evolution (gen_species.py)\n'
    files = {p: open(p).read() for p in sorted(glob.glob(os.path.join(ROOT, 'src/data/pokemon/species_info/gen_*_families.h')))}
    for p, t in files.items():
        new = re.sub(r'        \.evolutions = [^\n]*' + re.escape(mark), '', t)
        for s in SPECIES:
            head = '    [SPECIES_%s] =\n' % s.get('base')
            if not s.get('base') or head not in new:
                continue
            i = new.index('        .levelUpLearnset = s%sLevelUpLearnset,\n' % camel(s['base']), new.index(head))
            how, what = s['how']
            new = new[:i] + '        .evolutions = EVOLUTION({%s, %s, SPECIES_%s}),' % (how, what, s['name'].upper()) + mark + new[i:]
        if new != t:
            open(p, 'w').write(new)


def patch_orders():
    p = os.path.join(ROOT, 'src/data/pokemon/pokedex_orders.h')
    t = open(p).read()
    names = [s['name'].upper() for s in SPECIES]
    for n in names:
        t = t.replace('    NATIONAL_DEX_%s,\n' % n, '')
    # alphabetical
    a0 = t.index('gPokedexOrder_Alphabetical[]')
    a1 = t.index('};', a0)
    block = t[a0:a1]
    for n in sorted(names):
        entries = [(m.start(), m.group(1)) for m in re.finditer(r'    NATIONAL_DEX_(\w+),', block)]
        pos = None
        for st, nm in entries:
            if nm > n:
                pos = st
                break
        if pos is None:
            pos = entries[-1][0] + len('    NATIONAL_DEX_%s,\n' % entries[-1][1])
        block = block[:pos] + '    NATIONAL_DEX_%s,\n' % n + block[pos:]
    t = t[:a0] + block + t[a1:]
    # weight and height: next to the old Haluna Pokémon of similar size
    for arr, key, light, heavy, limit in (('gPokedexOrder_Weight[]', 'w', 'FUNKINI', 'MAGMAROK', 200),
                                          ('gPokedexOrder_Height[]', 'h', 'FUNKINI', 'PALMAGON', 9)):
        a0 = t.index(arr)
        a1 = t.index('};', a0)
        block = t[a0:a1]
        for s in SPECIES:
            anchor = '    NATIONAL_DEX_%s,\n' % (light if s[key] <= limit else heavy)
            i = block.index(anchor) + len(anchor)
            block = block[:i] + '    NATIONAL_DEX_%s,\n' % s['name'].upper() + block[i:]
        t = t[:a0] + block + t[a1:]
    open(p, 'w').write(t)


def patch_learnables():
    p = os.path.join(ROOT, 'src/data/pokemon/all_learnables.json')
    d = json.load(open(p))
    evolved_set = set(family_root())
    for s in SPECIES:
        moves = set()
        for m in s['models']:
            moves |= set(d[m])
        moves |= {'MOVE_' + mv for _, mv in learnset(s, s['name'].upper() in evolved_set or s['legend'])}
        d[s['name'].upper()] = sorted(moves)
    with open(p, 'w') as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
        f.write('\n')


def patch_tsv():
    p = os.path.join(ROOT, 'tools/haluna_lang/de/haluna_mons.tsv')
    lines = open(p).read().split('\n')
    marker = '# wild Haluna Pokémon (gen_species.py)'
    if marker in lines:
        lines = lines[:lines.index(marker)]
    while lines and lines[-1] == '':
        lines.pop()
    lines.append(marker)
    for s in SPECIES:
        lines.append('=' + '\\n'.join(s['en']) + '\t' + '\\n'.join(s['de']))
    open(p, 'w').write('\n'.join(lines) + '\n')

    # an own file: names_extra.tsv is written by hand and must never be cut off here
    with open(os.path.join(ROOT, 'tools/haluna_lang/de/names_mons.tsv'), 'w', encoding='utf-8') as f:
        f.write('# generated by tools/haluna_mons/gen_species.py - do not edit\n')
        for s in SPECIES:
            f.write('%s POKéMON\t%s-Pokémon\n' % (s['cat'], s['cat_de']))


ICONS = {}


def main():
    sys.argv = [sys.argv[0]]
    import draw
    for s in SPECIES:
        ICONS[s['name']] = draw.icon_pal_of(MONS[s['name']])
    sizes = {s['name']: pic_sizes(MONS[s['name']]) for s in SPECIES}
    evolved_set = set(family_root())
    write_mons_h(evolved_set)
    write_families(sizes, evolved_set)
    patch_constants()
    patch_first_stages()
    patch_orders()
    patch_learnables()
    patch_tsv()
    print('%d species written' % len(SPECIES))


if __name__ == '__main__':
    main()
