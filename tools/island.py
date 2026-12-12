"""Island building blocks.

The ROM holds a small landing cove, three sanctuary sites, smooth noise,
coastal masks and geological profiles. The console combines them from the
player's seed. The profiles are vertical runs, not complete saved worlds.
"""

from math import atan2, cos, hypot, pi, sin
from random import Random

from content import ITEMS

ID = {it.symbol: i for i, it in enumerate(ITEMS)}
SHRINES = [(42, 31), (13, 14), (21, 51)]
SEA = 5


def field():
    rng = Random(19527)

    def layer(scale):
        n = 256 // scale
        samples = [[rng.uniform(-1, 1) for _ in range(n)] for _ in range(n)]

        def sample(x, y):
            i, j = x // scale, y // scale
            a, b = x % scale / scale, y % scale / scale
            a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)

            def interp(row):
                return samples[row][i] * (1 - a) + samples[row][(i + 1) % n] * a

            return interp(j) * (1 - b) + interp((j + 1) % n) * b

        return sample

    coarse, detail, cave, worm = map(layer, (8, 4, 4, 8))
    data = bytearray()
    for y in range(256):
        for x in range(256):
            level = max(0, min(4, round(2 + coarse(x, y) * 1.9 + detail(x, y) * 0.9)))
            hollow = abs(cave(x, y) + worm(x, y) * 0.7) < 0.37
            data.append(level | int(hollow) << 3 | rng.randrange(16) << 4)
    return data


def masks():
    data = bytearray()
    for island in range(16):
        rng = Random(32861 + island)
        phase = rng.random() * pi * 2
        mountains = [
            (rng.randrange(6, 58), rng.randrange(6, 58), rng.randrange(5, 13), rng.randrange(2, 6))
            for _ in range(10)
        ]
        lagoons = [
            (rng.randrange(6, 58), rng.randrange(6, 58), rng.randrange(4, 11)) for _ in range(4)
        ]
        for y in range(64):
            for x in range(64):
                r, a = hypot(x - 32, y - 32), atan2(y - 32, x - 32)
                coast = 29 + 2 * sin(a * 3 + phase) + 3 * cos(a * 5 - phase)
                coast = min(coast, r + min(x, y, 63 - x, 63 - y) - 3)
                h = 6.45 + sin(a * 4 + phase) * 0.6
                for u, v, s, d in mountains:
                    h += max(0, 1 - hypot(x - u, y - v) / s) * d
                for u, v, s in lagoons:
                    h -= max(0, 1 - hypot(x - u, y - v) / s) * 5
                for u, v in SHRINES:
                    k = max(0, min(1, (8 - hypot(x - u, y - v)) / 4))
                    h = h * (1 - k) + 7 * k
                h = min(h, 5 + (coast - r) * 0.62)
                biome = (int((a + pi + phase / 2) * 2 / pi)) % 4
                data.append(max(0, min(9, round(h) - 2)) | (biome << 5))
    return data


def strata():
    raw = bytearray()
    for style in range(256):
        for h in range(16):
            seed = style & 15
            biome = (style >> 4) & 3
            cave = style & 64
            plant = style & 128
            rng = Random(style * 127 + h)
            h = max(2, min(12, h))
            coast = h <= SEA
            exposed = h >= 9
            sand = coast or biome == 2 and h <= 8
            top = "SAND" if sand else "GRASS"
            soil = "SAND" if sand else "SOIL"
            if exposed:
                top = "CHALK" if h >= 10 or biome == 1 else "STONE"
                soil = "STONE"
            column = [ID["CORE"]] + [0] * 15
            for z in range(1, h):
                column[z] = ID["STONE" if z > 1 else "BASALT"]
            ore = rng.randint(1, max(1, h - 3))
            if seed < 3:
                column[min(2, ore)] = ID["AMBER"]
            elif seed < 6:
                column[ore] = ID["SALT"]
            elif seed < 13:
                column[ore] = ID["ORE"]
            if h >= 4:
                column[h - 2] = ID[soil]
            column[h - 1] = ID[top]
            if exposed and seed in (2, 4, 6, 8):
                column[h - 2] = ID["ORE" if seed < 8 else "SALT"]
            if cave and h >= 6:
                column[2] = column[3] = 0
                if h >= 7:
                    column[4] = 0
                if h >= 9 and seed < 6:
                    column[5] = 0
                if seed < 4:
                    column[1] = ID["AMBER" if seed == 1 else "SALT"]
                elif seed < 10:
                    column[1] = ID["ORE"]
            for z in range(h, SEA):
                column[z] = ID["WATER"]
            if h <= SEA - 2 and plant and seed < 9:
                column[h] = ID[("CORAL", "KELP", "PEARL")[seed % 3]]
            if plant and top == "GRASS":
                if seed < 5:
                    column[h] = ID["BUSH"]
                elif seed < 8:
                    column[h] = ID["BLOOM"]
                elif seed == 9:
                    column[h] = ID["SAPLING"]
            raw.extend(column)
    return raw


def landmarks():
    raw = bytearray(65536)

    def loc(x, y, z):
        assert 0 <= x < 64 and 0 <= y < 64 and 0 <= z < 16
        return (y * 64 + x) * 16 + z

    def setat(x, y, z, kind):
        raw[loc(x, y, z)] = ID[kind]

    def fill(x, y, h, top="GRASS"):
        base = loc(x, y, 0)
        raw[base : base + 16] = bytes(16)
        setat(x, y, 0, "CORE")
        for z in range(1, h):
            kind = "BASALT" if z == 1 else "STONE"
            r = (x * 3 + y * 7 + z * 11) % 23
            if r < 4:
                kind = "SALT" if r == 0 else "ORE"
            if z == 1 and r % 4 == 0:
                kind = "AMBER"
            if z >= h - 2:
                kind = "SOIL" if top == "GRASS" else top
            setat(x, y, z, kind if z < h - 1 else top)
        for z in range(h, SEA):
            setat(x, y, z, "WATER")

    def tree(x, y, h, n):
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                for z in range(h + n - 1, h + n + 1):
                    setat(x + dx, y + dy, z, "LEAF")
                if abs(dx) + abs(dy) < 2:
                    setat(x + dx, y + dy, h + n + 1, "LEAF")
        for z in range(h, h + n):
            setat(x, y, z, "LOG")

    # A hand-shaped bay to teach the first handful of actions.
    for x in range(26, 48):
        for y in range(23, 43):
            h, kind = 6, "GRASS"
            if y < 29 and x >= 36:
                h = 7
            if y < 28 and x >= 38:
                h = 8
            if y < 27 and x >= 40:
                h = 9 + (y < 25)
            if y >= 33:
                d = hypot(x - 43, (y - 37) * 1.35)
                if d < 8.8:
                    h, kind = 5, "SAND"
                if d < 7.6:
                    h, kind = 3, "SAND"
            if x >= 39 and y == 32:
                h, kind = 5, "SAND"
            if x >= 39 and 28 <= y <= 31:
                h = 6 + (x >= 40)
            fill(x, y, h, kind)
    for x, y, h, n in [
        (36, 29, 6, 4),
        (29, 34, 6, 3),
        (31, 27, 6, 3),
        (39, 25, 8, 3),
        (33, 38, 6, 4),
        (28, 40, 6, 3),
        (45, 27, 8, 3),
    ]:
        tree(x, y, h, n)
    for x, y, z, kind in (
        (34, 29, 6, "BUSH"),
        (39, 29, 6, "BLOOM"),
        (30, 36, 6, "BUSH"),
        (29, 31, 6, "LOG"),
        (28, 31, 6, "LOG"),
        (35, 34, 6, "BLOOM"),
        (37, 28, 6, "ORE"),
        (38, 28, 6, "STONE"),
        (37, 27, 6, "ORE"),
        (39, 27, 7, "ORE"),
        (40, 26, 7, "SALT"),
        (42, 27, 7, "ORE"),
        (31, 25, 6, "BLOOM"),
        (27, 39, 6, "BUSH"),
        (32, 39, 6, "SAPLING"),
        (36, 33, 5, "CACHE"),
        (30, 28, 6, "SAND"),
        (30, 29, 6, "SAND"),
    ):
        setat(x, y, z, kind)

    # The tide hides a small reef and the last loose crate in the bay.
    for x, y, kind in (
        (40, 36, "KELP"),
        (41, 37, "CORAL"),
        (42, 37, "PEARL"),
        (42, 39, "CACHE"),
        (44, 39, "KELP"),
        (41, 41, "KELP"),
        (42, 41, "CORAL"),
        (43, 41, "CORAL"),
        (45, 36, "CORAL"),
        (45, 37, "PEARL"),
        (46, 40, "KELP"),
        (39, 35, "PEARL"),
    ):
        assert raw[loc(x, y, 3)] == ID["WATER"]
        setat(x, y, 3, kind)

    # Sloping entrance and two connected chambers west of camp.
    for x in range(21, 31):
        for y in range(25, 34):
            if not raw[loc(x, y, 0)]:
                fill(x, y, 7, "STONE" if x < 23 else "GRASS")
            if (x - 24) ** 2 + (y - 29) ** 2 <= 13 or (y in (29, 30) and 24 <= x <= 29):
                for z in range(2, 5):
                    setat(x, y, z, "AIR")
    for x in range(26, 30):
        for y in (29, 30):
            floor_z = 2 + (x - 26)
            for z in range(2, 9):
                setat(x, y, z, "AIR" if z >= floor_z else "STONE")
    for x, y, z, kind in (
        (25, 30, 1, "AMBER"),
        (24, 31, 1, "AMBER"),
        (24, 28, 1, "AMBER"),
        (22, 29, 1, "AMBER"),
        (23, 27, 1, "SALT"),
        (24, 27, 2, "SALT"),
        (25, 28, 2, "ORE"),
        (25, 27, 2, "ORE"),
        (23, 30, 2, "CACHE"),
        (26, 31, 2, "ORE"),
        (26, 29, 5, "LAMP"),
        (28, 28, 6, "LAMP"),
    ):
        setat(x, y, z, kind)

    for i, (u, v) in enumerate(SHRINES):
        if i:
            for x in range(u - 4, u + 5):
                for y in range(v - 4, v + 5):
                    fill(
                        x,
                        y,
                        7 if max(abs(x - u), abs(y - v)) < 4 else 6,
                        "CHALK" if i == 1 else "GRASS",
                    )
            tree(u + 3, v + 2, 7, 3)
            setat(u - 2, v + 2, 7, "CACHE")
            setat(u - 2, v - 1, 7, "BUSH")
        for x in range(u - 1, u + 2):
            for y in range(v - 1, v + 2):
                fill(x, y, 7, "MARBLE")
        setat(u, v, 7, "BRICK")
        setat(u, v, 8, "SHRINE")
        for dy in (-1, 1):
            for z in range(7, 10):
                setat(u + 1, v + dy, z, "BRICK")
            setat(u + 1, v + dy, 10, "GILT")
            setat(u + 1, v + dy, 11, "MARBLE")
        setat(u + 1, v, 10, "MARBLE")
        setat(u + 1, v, 11, "GILT")
    return raw


def banks():
    return {7: landmarks(), 22: field(), 23: strata(), 24: masks()}


def cottage():
    """Optional Free Build example, expressed entirely as ordinary, editable blocks."""
    result = {}
    for x in range(41, 46):
        for y in range(35, 40):
            side = x in (41, 45)
            end = y in (35, 39)
            result[x, y, 5] = "BRICK" if side or end else "BOARD"
            if side or end:
                for z in (6, 7, 8):
                    kind = "BOARD"
                    if side and end:
                        kind = "LOG"
                    elif z == 7 and (end or y in (36, 38)):
                        kind = "GLASS"
                    result[x, y, z] = kind
            result[x, y, 9] = "ROOF" if side or end else "BOARD"
            if not side:
                result[x, y, 10] = "ROOF"
            if x == 43:
                result[x, y, 11] = "ROOF"
    result[41, 38, 10] = result[41, 38, 11] = "STONE"
    result[43, 35, 10] = "LAMP"
    for x, kind in enumerate(("BENCH", "LAMP", "LOCKER"), 42):
        result[x, 38, 6] = kind
    for z, kind in enumerate(("GATE", "PANEL", "CASE"), 6):
        result[43, 35, z] = kind
    # A short boardwalk connects the front door to the beach.
    for x in range(40, 44):
        result[x, 33, 5] = "BOARD"
    for x in range(41, 46):
        result[x, 34, 5] = "BOARD"
    for x in (41, 45):
        result[x, 34, 6] = "LAMP"
    return {coord: ID[kind] for coord, kind in result.items()}
