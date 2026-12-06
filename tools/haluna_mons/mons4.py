"""The third stages of the 28 Haluna families (read by draw.py and gen_species.py).

Every final stage grows out of its second stage: the same body, new colours and new parts on top
(crowns, horns, armour, flames, extra wings ...). The new parts use the groups 'x<group>', which move
like the groups of the second stage in the animation; the hand-placed details of details.py stay
on the old parts and do not paint over the new ones.
"""
import colorsys
from engine import Region, E, P, L, X, mirror
from mons import Mon, leaf, frond, coral
import mons
import mons2
import mons3
import details  # noqa: F401  (second stages with their details)
from mons2 import flower, crystal, bolt
from mons3 import flame

BG = (152, 208, 160)
BASE = {m.name: m for m in mons.MONS + mons2.MONS2 + mons3.MONS3}


def H(s):
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def hue_shift(pal, deg):
    out = list(pal[:2])
    for c in pal[2:]:
        h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
        if s > 0.18 and 0.08 < l < 0.95:
            h = (h + deg / 360) % 1.0
        out.append(tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, l, s)))
    return out


def sym(prims, axis=32):
    return prims + mirror(prims, axis)


def x(g):
    return 'x' + g


def evolve(name, base, over, shiny_deg, regions, front_x, back_x):
    b = BASE[base]
    m = Mon()
    m.name = name
    m.palette = list(b.palette)
    for i, c in over.items():
        m.palette[i] = H(c)
    m.shiny = hue_shift(m.palette, shiny_deg)
    m.regions = dict(b.regions)
    m.regions.update(regions)
    bf, bb = b.views['front'], b.views['back']

    def front(f):
        return bf(f) + front_x(f)

    def back(f):
        return bb(f) + back_x(f)
    m.views = {'front': front, 'back': back, 'side': front}
    m.shift = {k: dict(list(v.items()) + [('x' + g, d) for g, d in v.items()]) for k, v in b.shift.items()}
    m.base = base
    return m


def spike(x0, y0, x1, y1, w, reg, g):
    """A pointed triangle from the base line (x0, y0) +- w to the tip (x1, y1)."""
    return [P([(x0 - w, y0), (x1, y1), (x0 + w, y0)], reg, g)]


def crown(cx, y, w, h, reg, g):
    return [P([(cx - w, y), (cx - w * 0.75, y - h * 0.7), (cx - w * 0.35, y - h * 0.35), (cx, y - h),
               (cx + w * 0.35, y - h * 0.35), (cx + w * 0.75, y - h * 0.7), (cx + w, y)], reg, g)]


MONS4 = []


def add(m):
    MONS4.append(m)
    return m


# ------------------------------------------------------------------------------------- starters
add(evolve('Tropidrak', 'Palmagon',
           {2: '3c8c50', 3: '24643a', 4: '6cc07a', 5: '144028', 6: 'e8c890', 7: 'b08850', 8: 'a86030', 9: '6c3818',
            10: 'c8e040', 11: '78a020'}, 150, {},
           lambda f: (frond(33, 12, 6, 8, 4, 'xhead') + frond(34, 12, 60, 8, 4, 'xhead') + frond(58, 36, 46, 26, 3.5, 'xtail')
                      + [E(18, 34, 4, 4, 'nut', 'xarms'), E(45, 34, 4, 4, 'nut', 'xarms'),
                         P([(26, 40), (30, 36), (34, 40), (30, 44)], 'nut', 'xtorso')]),
           lambda f: (frond(33, 12, 4, 10, 4, 'xhead') + frond(33, 12, 62, 10, 4, 'xhead')
                      + [E(14, 36, 4, 4, 'nut', 'xarms'), E(52, 36, 4, 4, 'nut', 'xarms')])))

add(evolve('Eruptor', 'Magmarok',
           {2: 'b83828', 3: '802018', 4: 'e86848', 5: '581410', 8: '4c4858', 9: '302c3c', 10: '78748c', 15: '1c1824',
            11: 'f87818', 12: 'fff070'}, 200, {},
           lambda f: ([P([(29, 15), (32, 6 - f), (36, 11), (39, 1 + f), (42, 10), (45, 4 - f), (47, 15)], 'lava', 'xshell'),
                       P([(33, 14), (37, 7 + f), (41, 14)], 'glow', 'xshell'),
                       E(53, 30, 3, 2, 'lava', 'xshell'), L([(53, 31), (55, 40)], 2, 'lava', 'xshell'),
                       L([(23, 25), (21, 33), (24, 41)], 2, 'lava', 'xshell')]
                      + spike(11, 36, 9, 28, 2.5, 'rock', 'xhead') + spike(25, 35, 27, 27, 2.5, 'rock', 'xhead')),
           lambda f: ([P([(23, 8), (27, 0), (31, 5), (34, 0), (37, 5), (41, 0), (45, 8)], 'lava', 'xshell'),
                       P([(28, 8), (34, 2), (40, 8)], 'glow', 'xshell'),
                       E(14, 30, 3, 2, 'lava', 'xshell'), L([(14, 31), (12, 42)], 2, 'lava', 'xshell'),
                       E(52, 26, 3, 2, 'lava', 'xshell'), L([(52, 27), (54, 38)], 2, 'lava', 'xshell')])))

add(evolve('Korallina', 'Korallon',
           {2: 'c8c8f8', 3: '9090d8', 4: 'f0f0ff', 5: '5858a8', 8: 'f86098', 9: 'c03070', 10: 'ffb0d0', 11: '801850',
            14: 'fff4d8'}, 160, {},
           lambda f: (coral(32, 19, [(0, 0), (0, -11)], 2, 'xhead') + coral(32, 12, [(0, 0), (-4, -6)], 1.5, 'xhead')
                      + coral(32, 12, [(0, 0), (4, -6)], 1.5, 'xhead')
                      + [E(xx, 42, 1.6, 1.6, 'pearl', 'xtorso') for xx in (22, 26, 30, 34, 38)]
                      + coral(14, 50, [(0, 0), (-4, -5)], 1.5, 'xarms') + coral(48, 52, [(0, 0), (4, -5)], 1.5, 'xarms')
                      + coral(58, 55, [(0, 0), (3, -7)], 1.5, 'xtail')),
           lambda f: (coral(34, 19, [(0, 0), (0, -13)], 2, 'xhead') + coral(34, 10, [(0, 0), (-4, -6)], 1.5, 'xhead')
                      + coral(34, 10, [(0, 0), (4, -6)], 1.5, 'xhead')
                      + [E(xx, 42, 1.6, 1.6, 'pearl', 'xtorso') for xx in (24, 29, 34, 39, 44)]
                      + coral(6, 52, [(0, 0), (-3, -7)], 1.5, 'xtail'))))


# ------------------------------------------------------------------------------------- mons2 lines
add(evolve('Lualani', 'Hulala',
           {6: 'c058e0', 7: '8030b0', 8: 'f0a0ff', 9: 'f8d040', 10: 'c89820'}, 140,
           {'xflower': Region(9, 10), 'xmid': Region(4, flat=True)},
           lambda f: (sym([P([(10, 43), (3, 57), (15, 47)], 'wing', 'xwings')])
                      + flower(25, 14, 2, 'xflower', 'xmid', 'xhead') + flower(32, 12, 2.2, 'xflower', 'xmid', 'xhead')
                      + flower(39, 14, 2, 'xflower', 'xmid', 'xhead')),
           lambda f: (sym([P([(9, 46), (3, 59), (15, 48)], 'wing', 'xwings')])
                      + flower(26, 12, 2, 'xflower', 'xmid', 'xhead') + flower(32, 10, 2.2, 'xflower', 'xmid', 'xhead')
                      + flower(38, 12, 2, 'xflower', 'xmid', 'xhead'))))

add(evolve('Sturmador', 'Brandor',
           {6: '404868', 7: '282c48', 8: '7880a8', 9: 'd8e0f8', 10: 'f8d840', 11: 'c89820'}, 180,
           {'xbolt': Region(10, 11)},
           lambda f: ([E(36, 6, 5, 3, 'foam', 'xhead'), E(41, 9, 4, 3, 'foam', 'xhead'), E(31, 8, 3.5, 2.5, 'foam', 'xhead')]
                      + bolt(9, 17, 3, 'xbolt', 'xwings') + bolt(53, 17, 3, 'xbolt', 'xwings') + bolt(30, 36, 4, 'xbolt', 'xtorso')),
           lambda f: ([E(36, 8, 5, 3, 'foam', 'xhead'), E(41, 11, 4, 3, 'foam', 'xhead'), E(31, 10, 3.5, 2.5, 'foam', 'xhead')]
                      + bolt(9, 17, 3, 'xbolt', 'xwings') + bolt(53, 17, 3, 'xbolt', 'xwings'))))

add(evolve('Mantodon', 'Rochvolt',
           {2: '382858', 3: '201838', 4: '6050a0', 12: '100c20', 8: '60f0f8', 9: '20b0d0', 10: 'd0ffff', 11: 'f8f068'}, 120, {},
           lambda f: ([P(leaf(22, 24, 13, 3, 3), 'bolt', 'xhead'), P(leaf(42, 24, 51, 3, 3), 'bolt', 'xhead')]
                      + sym([L([(4, 36), (20, 30)], 1, 'spark', 'xwings')])
                      + [P([(35, 58), (40, 49), (45, 58)], 'bolt', 'xtail')]),
           lambda f: ([P(leaf(23, 20, 13, 0, 3), 'bolt', 'xhead'), P(leaf(41, 20, 51, 0, 3), 'bolt', 'xhead')]
                      + sym([L([(4, 36), (20, 26)], 1, 'spark', 'xwings')])
                      + [E(32, yy, 1, 1, 'spark', 'xwings') for yy in (26, 32, 38, 44)])))

add(evolve('Burgkrab', 'Duenkrab',
           {2: 'd8c090', 3: 'a89060', 4: 'f0e0b8', 5: '786040', 6: 'c04838', 7: '882820', 8: 'e87858'}, 150,
           {'xflag': Region(6, 7)},
           lambda f: ([P([(xx, 7), (xx, 1), (xx + 5, 1), (xx + 5, 7)], 'stone', 'xshell') for xx in (17, 27, 38, 48)]
                      + [L([(50, 2), (50, 0)], 1, 'carve', 'xshell'), P([(51, 0), (57, 1), (51, 3)], 'xflag', 'xshell'),
                         L([(19, 13), (19, 19)], 2, 'carve', 'xshell'), L([(51, 13), (51, 19)], 2, 'carve', 'xshell')]),
           lambda f: ([P([(xx, 8), (xx, 2), (xx + 6, 2), (xx + 6, 8)], 'stone', 'xshell') for xx in (11, 22, 34, 45)]
                      + [E(32, 47, 5, 4, 'carve', 'xshell'), P([(27, 47), (37, 47), (37, 56), (27, 56)], 'carve', 'xshell')])))

add(evolve('Totemkoloss', 'Totemoa',
           {2: 'b06848', 3: '804030', 4: 'd89070', 5: '502818', 6: '48a8a0', 7: '287870', 8: '80d8c8',
            9: 'f8d048', 10: 'fff0a0', 12: '2858c8'}, 120, {},
           lambda f: sym([P([(19, 15), (2, 6 + f), (6, 14), (1, 18 + f), (6, 21), (19, 25)], 'leaf', 'xhead')]),
           lambda f: sym([P([(18, 13), (1, 4 + f), (5, 12), (0, 16 + f), (5, 19), (18, 23)], 'leaf', 'xhead')])))

add(evolve('Blitzadler', 'Donnerfalk',
           {2: '283868', 3: '182448', 4: '4868a8', 5: '101830', 8: 'f8d030'}, 160,
           {'xedge': Region(8, flat=True)},
           lambda f: ([P(leaf(30, 18, 23, 5, 2), 'bolt', 'xhead'), P(leaf(34, 18, 41, 5, 2), 'bolt', 'xhead'),
                       P(leaf(32, 17, 32, 3, 2), 'bolt', 'xhead')]
                      + sym([L([(3, 9), (22, 27)], 1, 'xedge', 'xwings'), P([(27, 56), (23, 63), (31, 59)], 'body', 'xtail')])),
           lambda f: ([P(leaf(30, 17, 23, 3, 2), 'bolt', 'xhead'), P(leaf(34, 17, 41, 3, 2), 'bolt', 'xhead')]
                      + sym([L([(3, 7), (22, 27)], 1, 'xedge', 'xwings'), P([(26, 60), (22, 64), (30, 62)], 'body', 'xtail')]))))

add(evolve('Salzgigant', 'Kristoll',
           {2: '706070', 3: '504050', 4: '988898', 5: '302838', 6: 'd8d0d0', 8: 'ffe0e8', 9: 'f0b0c0', 10: 'ffffff', 11: 'd08098'},
           200, {},
           lambda f: (crystal(8, 40, 3, 11, 'xarms') + crystal(56, 40, 3, 11, 'xarms') + crystal(32, 21, 2, 8, 'xhead')
                      + crystal(10, 58, 2, 6, 'xarms') + crystal(54, 58, 2, 6, 'xarms')),
           lambda f: crystal(6, 42, 3, 11, 'xarms') + crystal(58, 42, 3, 11, 'xarms')))

add(evolve('Mungmeister', 'Mungard',
           {2: '986840', 3: '684028', 4: 'c09060', 5: '402010', 6: 'f0e0c8', 9: 'f8c830', 10: 'c08818'}, 200, {},
           lambda f: ([P([(20, 44), (44, 44), (44, 48), (20, 48)], 'band', 'xtorso'), E(32, 46, 3, 3, 'band', 'xtorso'),
                       L([(49, 15), (54, 20), (56, 26 + f)], 2, 'band', 'xhead'), L([(49, 16), (52, 23), (52, 29 + f)], 2, 'band', 'xhead')]),
           lambda f: ([P([(18, 46), (48, 46), (48, 50), (18, 50)], 'band', 'xtorso'),
                       L([(45, 22), (50, 27), (52, 33 + f)], 2, 'band', 'xhead'), L([(45, 23), (48, 30), (48, 36 + f)], 2, 'band', 'xhead')])))

add(evolve('Kobrona', 'Skraitor',
           {2: '303040', 3: '1c1c28', 4: '585870', 5: '101018', 6: 'c03048', 7: 'd0a030', 8: '987018', 9: 'f8e080'}, 120,
           {'xcrown': Region(9, 8)},
           lambda f: crown(32, 16, 8, 8, 'xcrown', 'xhead') + sym([E(16, 22, 2, 2, 'band', 'xhead')]),
           lambda f: crown(32, 15, 8, 8, 'xcrown', 'xhead') + sym([E(14, 34, 2, 2, 'band', 'xhead')])))

add(evolve('Sternhonu', 'Honustar',
           {2: '60a8a0', 3: '387870', 4: '98d8d0', 5: '205050', 6: 'e0b840', 7: 'a07c20', 8: 'fff0a0', 9: '182858'}, 150, {},
           lambda f: (sym([P([(9, 39), (1, 42), (9, 45)], 'brass', 'xtorso')]) + [P([(26, 12), (32, 5), (38, 12)], 'brass', 'xhead')]),
           lambda f: (sym([P([(6, 39), (0, 42), (6, 45)], 'brass', 'xtorso')]) + [P([(29, 23), (32, 16), (35, 23)], 'brass', 'xtorso')])))

add(evolve('Mangodrak', 'Drakfru',
           {2: '503060', 3: '342040', 4: '7c5090', 6: 'f89028', 7: 'c86010', 8: 'ffc060', 9: '402850'}, 150, {},
           lambda f: (sym([E(6, 22, 3, 4, 'fruit', 'xwings'), P([(20, 30), (11, 34), (20, 37)], 'mane', 'xhead'),
                           P([(20, 12), (12, 1), (24, 9)], 'horn', 'xhead')])
                      + [P([(37, 61), (43, 55), (46, 62)], 'body', 'xtail')]),
           lambda f: (sym([E(4, 24, 3, 4, 'fruit', 'xwings'), P([(19, 30), (10, 34), (19, 38)], 'mane', 'xhead'),
                           P([(18, 10), (10, 0), (22, 7)], 'horn', 'xhead')])
                      + [P([(14, 60), (8, 55), (8, 63)], 'body', 'xtail')])))

add(evolve('Kanonrimp', 'Panzrimp',
           {6: '687080', 7: '404858', 8: 'a0a8b8', 2: 'c84838', 3: '902818', 4: 'f07858', 5: '601810', 9: 'f8c040', 10: 'c08010'},
           160, {'xbore': Region(1, flat=True)},
           lambda f: [L([(44, 31), (56, 22)], 6, 'steel', 'xarms'), E(57, 21, 2.5, 2.5, 'xbore', 'xarms')],
           lambda f: [L([(56, 32), (62, 21)], 5, 'steel', 'xarms'), E(62, 20, 2, 2, 'xbore', 'xarms')]))

add(evolve('Infernodrak', 'Vulkadrak',
           {2: '383040', 3: '201828', 4: '584860', 5: '100810', 6: 'f8a028', 7: 'c86010', 11: '802018', 12: '501010',
            8: 'f8d030', 9: 'f86818', 10: 'fff8a0'}, 200, {},
           lambda f: (flame(33, 16, 33, 0, 4, 'xhead') + flame(28, 14, 22, 2, 3, 'xhead') + flame(38, 14, 44, 2, 3, 'xhead')
                      + flame(8, 34, 2, 18, 3, 'xwings') + flame(56, 34, 62, 18, 3, 'xwings')),
           lambda f: (flame(33, 18, 33, 2, 4, 'xhead') + flame(28, 16, 22, 4, 3, 'xhead') + flame(38, 16, 44, 4, 3, 'xhead')
                      + flame(8, 36, 2, 18, 3, 'xwings') + flame(56, 36, 62, 18, 3, 'xwings'))))

add(evolve('Fackelwolf', 'Fackelhund',
           {2: 'a0a0b0', 3: '707080', 4: 'd0d0e0', 5: '404050', 6: 'f0f0f8', 7: 'c8c8d8', 11: '303040', 12: '181820'}, 200, {},
           lambda f: (flame(36, 34, 34, 22, 3, 'xtorso') + flame(42, 34, 42, 22, 3, 'xtorso') + flame(48, 36, 50, 26, 3, 'xtorso')
                      + flame(58, 24, 62, 8, 4, 'xtail')),
           lambda f: (flame(26, 37, 22, 24, 3, 'xtorso') + flame(33, 36, 33, 22, 3, 'xtorso') + flame(40, 37, 44, 24, 3, 'xtorso')
                      + flame(9, 22, 4, 6, 4, 'xtail'))))

add(evolve('Tausendor', 'Tausendra',
           {2: 'a02838', 3: '701828', 4: 'd05860', 5: '401018', 10: 'f8d040', 8: '303030', 9: '181818', 11: 'f8d040', 12: 'c09020'},
           150, {},
           lambda f: (sym([P([(25, 30), (21, 38), (28, 33)], 'horn', 'xhead')])
                      + sum((spike(xx, yy, xx, yy - 5, 2, 'horn', 'xtorso') for xx, yy in
                             ((26, 32), (22, 40), (24, 48), (32, 54), (42, 56), (52, 56))), [])),
           lambda f: sum((spike(xx, yy, xx, yy - 5, 2, 'horn', 'xtorso') for xx, yy in
                          ((40, 29), (44, 39), (40, 49), (30, 55), (18, 57), (8, 55))), [])))

add(evolve('Hornkoloss', 'Hornkaefer',
           {2: '806028', 3: '584018', 4: 'b08838', 5: '302008', 10: 'f84830', 11: 'e0c060', 12: 'a08030'}, 160, {},
           lambda f: ([P(leaf(32, 7, 21, 0, 2), 'horn', 'xhead'), P(leaf(34, 7, 46, 0, 2), 'horn', 'xhead')]
                      + sym([P([(13, 43), (5, 46), (13, 49)], 'horn', 'xtorso')])),
           lambda f: ([P(leaf(32, 6, 21, 0, 2), 'horn', 'xhead'), P(leaf(34, 6, 46, 0, 2), 'horn', 'xhead')]
                      + sym([P([(11, 43), (3, 46), (11, 49)], 'horn', 'xtorso')]))))

add(evolve('Sandpharao', 'Staubspuk',
           {2: 'e0b848', 3: 'b08820', 4: 'f8e090', 5: '806010', 11: '3058a8', 12: '203870', 8: '3858b8', 9: '203890', 10: 'f8d870'},
           150, {'xstripe': Region(9, flat=True)},
           lambda f: ([L([(xx, 15), (xx, 21)], 1, 'xstripe', 'xhead') for xx in (20, 26, 32, 38, 44)]
                      + sym([P([(15, 22), (10, 41), (17, 41)], 'body', 'xhead')]) + [E(32, 12, 2, 3, 'glow', 'xhead')]),
           lambda f: ([L([(xx, 15), (xx, 23)], 1, 'xstripe', 'xhead') for xx in (16, 22, 28, 34, 40, 46)]
                      + sym([P([(12, 24), (8, 43), (15, 43)], 'body', 'xhead')]))))

add(evolve('Polarqualle', 'Eisqualle',
           {2: '98e8d0', 3: '58b8a8', 4: 'd0fff0', 5: '308878', 6: 'c0f0ff', 7: '80c8e8', 8: '78d8b8', 9: '40a088',
            10: 'f8f070', 11: 'c8b830'}, 150, {'xaur': Region(10, flat=True)},
           lambda f: ([L([(xx, 42), (xx + 2, 50), (xx - 1, 57), (xx + 1 + f, 63)], 1, 'xaur', 'xtent') for xx in (18, 26, 35, 43)]
                      + sym([P([(11, 25), (4, 18), (13, 21)], 'ice', 'xhead')])),
           lambda f: ([L([(xx, 44), (xx + 2, 52), (xx - 1, 59), (xx + 1 + f, 64)], 1, 'xaur', 'xtent') for xx in (14, 22, 30, 38, 46)]
                      + sym([P([(9, 25), (2, 18), (11, 21)], 'ice', 'xhead')]))))

add(evolve('Parfeia', 'Sirupfee',
           {2: 'f8e8d0', 3: 'e0c8a0', 4: 'fff8f0', 5: 'a08060', 6: '7a4028', 7: '4a2010', 8: 'f878a8', 9: 'c84078',
            10: 'e8b868', 11: 'b07830', 12: 'f8f0e0'}, 120, {'xcherry': Region(8, 9), 'xspr': Region(8, flat=True)},
           lambda f: ([E(32, 11, 3, 3, 'xcherry', 'xhead'), L([(32, 8), (35, 4)], 1, 'syr1', 'xhead')]
                      + [X(xx, yy, 'xspr', 'xhead') for xx, yy in ((24, 18), (28, 20), (36, 18), (40, 20))]),
           lambda f: ([E(32, 11, 3, 3, 'xcherry', 'xhead'), L([(32, 8), (35, 4)], 1, 'syr1', 'xhead')]
                      + [X(xx, yy, 'xspr', 'xhead') for xx, yy in ((22, 19), (28, 17), (36, 18), (42, 20))])))

add(evolve('Wuestenwyrm', 'Duendrache',
           {2: 'b86838', 3: '884820', 4: 'e09858', 5: '582810', 6: 'f8d8a0', 8: 'd84830', 9: '983020', 12: 'f8f0d0'}, 150, {},
           lambda f: ([P([(15, 42), (17, 32), (20, 42)], 'fin', 'xtorso'), P([(36, 44), (39, 34), (41, 44)], 'fin', 'xtorso'),
                       P([(48, 12), (58, 2), (52, 14)], 'horn', 'xhead'), P([(22, 28), (18, 34), (26, 29)], 'horn', 'xhead')]),
           lambda f: ([P([(20, 36), (22, 26), (25, 36)], 'fin', 'xtorso'), P([(42, 40), (45, 30), (48, 40)], 'fin', 'xtorso'),
                       P([(18, 10), (10, 0), (22, 8)], 'horn', 'xhead')])))

add(evolve('Pilzfuerst', 'Moderpilz',
           {2: 'd83838', 3: 'a01820', 4: 'f87868', 5: '601010', 8: 'f8f8f0', 9: 'f8e868', 10: 'fffcc0', 11: '303048', 12: '181828',
            6: 'f0e8d8'}, 120, {'xcrown': Region(9, 10)},
           lambda f: crown(32, 15, 8, 10, 'xcrown', 'xhead') + sym([P([(12, 54), (4, 63), (16, 60)], 'wisp', 'xtail')]),
           lambda f: crown(32, 15, 8, 10, 'xcrown', 'xhead') + sym([P([(10, 56), (2, 64), (14, 62)], 'wisp', 'xtail')])))

add(evolve('Ammonitor', 'Nautilor',
           {2: 'c8a070', 3: '987040', 4: 'f0d0a0', 5: '604020', 6: '40a0a0', 7: '5888c8', 8: '3860a0', 9: 'a0c8f0', 12: 'd0c060'},
           150, {'xglow': Region(10, flat=True)},
           lambda f: ([P([(52, 18), (60, 11), (56, 22)], 'steel', 'xshell'), P([(56, 32), (63, 30), (57, 38)], 'steel', 'xshell')]
                      + [E(40 + dx, 31 + dy, 1, 1, 'xglow', 'xshell') for dx, dy in ((9, 0), (6, 7), (0, 9), (-7, 6), (-9, 0), (-6, -7), (0, -9), (7, -6))]),
           lambda f: ([P([(54, 20), (62, 13), (58, 24)], 'steel', 'xshell'), P([(58, 34), (63, 34), (58, 40)], 'steel', 'xshell')]
                      + [E(37 + dx, 33 + dy, 1, 1, 'xglow', 'xshell') for dx, dy in ((11, 0), (8, 8), (0, 12), (-8, 8), (-11, 0), (-8, -8), (0, -12), (8, -8))])))

add(evolve('Hahnkrieger', 'Hahnoa',
           {2: 'b84020', 3: '802810', 4: 'e07040', 5: '501808', 6: 'f8d878', 7: 'd0a848', 10: '283880', 11: '182050', 12: '5068c0'},
           150, {},
           lambda f: ([P([(20, 12), (18, 2), (25, 8), (29, 0), (32, 8), (38, 2), (38, 12)], 'comb', 'xhead'),
                       L([(46, 40), (62, 22)], 2, 'tail', 'xtail'), L([(46, 40), (60, 9)], 2, 'tail', 'xtail'),
                       P([(25, 58), (20, 57), (25, 56)], 'beak', 'xlegs'), P([(39, 58), (44, 57), (39, 56)], 'beak', 'xlegs')]),
           lambda f: ([P([(24, 14), (22, 4), (29, 10), (34, 2), (37, 10), (43, 4), (42, 14)], 'comb', 'xhead'),
                       L([(20, 40), (2, 20)], 2, 'tail', 'xtail'), L([(20, 40), (6, 7)], 2, 'tail', 'xtail')])))

add(evolve('Gorillana', 'Banaffe',
           {2: '585058', 3: '383038', 4: '807880', 5: '201820', 6: 'c8b8a8', 7: 'a09080', 8: '48b048', 9: '287828', 12: 'f8c830'},
           120, {},
           lambda f: ([P(leaf(27, 8, 14, 0, 3), 'leaf', 'xhead'), P(leaf(37, 8, 50, 0, 3), 'leaf', 'xhead')]
                      + sym([P(leaf(17, 30, 5, 42, 4), 'leaf', 'xarms')])),
           lambda f: ([P(leaf(27, 8, 14, 0, 3), 'leaf', 'xhead'), P(leaf(37, 8, 50, 0, 3), 'leaf', 'xhead'),
                       E(32, 40, 7, 9, 'face', 'xtorso')]
                      + sym([P(leaf(22, 29, 12, 50, 4), 'leaf', 'xtorso')]))))

add(evolve('Abyssaal', 'Nachtaal',
           {2: '183840', 3: '0c2028', 4: '306068', 5: '081418', 6: 'a0c8c0', 8: '60f8e0', 9: '20b8a0', 10: 'd0fff8',
            11: '206080', 12: '103848'}, 150, {'xlure': Region(10, 9)},
           lambda f: ([L([(22, 13), (18, 4), (12, 2)], 1, 'line', 'xhead'), E(11, 3 + f, 2.5, 2.5, 'xlure', 'xhead'),
                       P([(18, 30), (16, 36), (21, 31)], 'fang', 'xhead')]),
           lambda f: ([L([(27, 10), (21, 2), (15, 1)], 1, 'line', 'xhead'), E(14, 2 + f, 2.5, 2.5, 'xlure', 'xhead'),
                       P([(28, 30), (32, 21), (36, 30)], 'fin', 'xtorso')])))
