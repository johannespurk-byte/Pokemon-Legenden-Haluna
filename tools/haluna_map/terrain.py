"""
Cliffs, lake shores and trees of the Haluna maps with complete edges.

build_maps.learn_walls() copies what vanilla maps happen to do. Where vanilla never has a certain
corner, a plain block or a piece with the wrong ground behind it (grass slivers in the desert) came
out. The sets below are complete and name the ground they stand on.
"""

# nine pieces (NW N NE / W centre E / SW S SE), then the corners where only one diagonal
# neighbour is open: (north-west, north-east, south-west, south-east)
CLIFFS = {
    "grass": ((0x068, 0x069, 0x06A, 0x070, 0x071, 0x072, 0x078, 0x079, 0x07A), (0x071, 0x071, 0x089, 0x074)),
    "sand": ((0x080, 0x081, 0x082, 0x088, 0x071, 0x08A, 0x090, 0x079, 0x092), (0x071, 0x071, 0x089, 0x074)),
    "water": ((0x172, 0x173, 0x174, 0x17A, 0x071, 0x17C, 0x17D, 0x079, 0x17E), (0x071, 0x071, 0x089, 0x074)),
    "cave": ((0x208, 0x209, 0x20A, 0x210, 0x211, 0x212, 0x218, 0x219, 0x21A), (0x211, 0x211, 0x21C, 0x21B)),
    "lava": ((0x30A, 0x30C, 0x30B, 0x306, 0x271, 0x307, 0x30E, 0x274, 0x30F), (0x271, 0x271, 0x27C, 0x27B)),
"magma": ((0x274, 0x274, 0x274, 0x270, 0x271, 0x272, 0x274, 0x274, 0x274), (0x271, 0x271, 0x271, 0x271)),   # inside a pool
    "magma": ((0x213, 0x214, 0x215, 0x270, 0x271, 0x272, 0x21B, 0x274, 0x21D), (0x271, 0x271, 0x27C, 0x27B)),
    "magma": ((0x213, 0x214, 0x215, 0x270, 0x271, 0x272, 0x21B, 0x274, 0x21D), (0x271, 0x271, 0x27C, 0x27B)),
    "trench": ((0x27D, 0x27C, 0x27E, 0x28E, 0x213, 0x28D, 0x285, 0x284, 0x286), (0x213, 0x213, 0x207, 0x206)),   # seabed
    "hole": ((0x20A, 0x20B, 0x20C, 0x212, 0x213, 0x214, 0x21A, 0x21B, 0x21C), (0x213, 0x213, 0x207, 0x206)),
    "ash": ((0x201, 0x202, 0x203, 0x209, 0x071, 0x20B, 0x211, 0x079, 0x213), (0x071, 0x071, 0x089, 0x074)),
}
DIRS = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
# lakes with a rocky rim: NW N NE W E, then the corners with only one diagonal neighbour on land
SHORE = ((0x180, 0x189, 0x181, 0x190, 0x192), (0x198, 0x19A))


def rock(mt):
    return mt | 1 << 10


def piece(ground, n, w, e, s, diag):
    nine, corners = CLIFFS[ground]
    if n and s:        # a wall only one block high: its front counts
        n = False
    if w and e:
        w = e = False
    if n or w or e or s:
        return nine[(0 if n else 6 if s else 3) + (0 if w else 2 if e else 1)]
    for k, open_ in enumerate(diag):
        if open_:
            return corners[k]
    return nine[4]


def cliffs(c, cells, ground):
    """Turn every cell of `cells` into a cliff block. ground(x, y): the set the open cell belongs to
    ("grass", "sand", ...), or None if that cell is no open ground."""
    for (x, y) in cells:
        nb = [None if (x + dx, y + dy) in cells or not (0 <= x + dx < c.w and 0 <= y + dy < c.h)
              else ground(x + dx, y + dy) for dx, dy in DIRS]
        kinds = [nb[i] for i in (6, 3, 4, 1, 5, 7, 0, 2) if nb[i]]     # the front decides, then the sides
        kind = kinds[0] if kinds else ground(None, None)
        if "magma" in nb and any(k and k != "magma" for k in nb):     # the outside of the ring around a pool counts
            nb = [k if k != "magma" else None for k in nb]
            kind = next(k for k in kinds if k != "magma")
        c.set(x, y, rock(piece(kind, bool(nb[1]), bool(nb[3]), bool(nb[4]), bool(nb[6]),
                               (nb[0], nb[2], nb[5], nb[7]))))


def lake(c, water, plain):
    """rocky shore around the water cells; the bank south of it is up to the map"""
    rim, corners = SHORE
    for (x, y) in water:
        nw, n, ne, w, e = ((x + dx, y + dy) not in water and 0 <= x + dx < c.w and 0 <= y + dy < c.h
                           for dx, dy in DIRS[:5])
        mt = None
        if n:
            mt = rim[0] if w else rim[2] if e else rim[1]
        elif w or e:
            mt = rim[3] if w else rim[4]
        elif nw or ne:
            mt = corners[0] if nw else corners[1]
        c.set(x, y, plain if mt is None else (plain & 0xFC00) | mt)


TREE = {0x1D4: (0, 0), 0x1D5: (1, 0), 0x1E4: (0, 1), 0x1E5: (1, 1)}


def whole_trees(c, soft, keep=()):
    """The dense forest is made of trees of 2x2 blocks. Where a clearing cuts one in half, the tree is
    completed over plain ground (soft blocks), or cleared away if something else stands there."""
    todo = []
    for y in range(0, c.h, 2):
        for x in range(0, c.w, 2):
            cells = [(x + dx, y + dy) for dy in (0, 1) for dx in (0, 1) if x + dx < c.w and y + dy < c.h]
            trees = [q for q in cells if c.g[q[1]][q[0]] & 0x3FF in TREE]
            rest = [q for q in cells if q not in trees]
            if not trees or not rest:
                continue
            if all(c.g[b][a] in soft and (a, b) not in keep for a, b in rest):
                for a, b in rest:
                    c.set(a, b, rock((0x1D4 if b % 2 == 0 else 0x1E4) + a % 2))
            else:
                todo.append((trees, rest))
    return todo
