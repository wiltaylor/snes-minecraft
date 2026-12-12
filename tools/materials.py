"""Cairnlight surface art. Texture columns run top to bottom in ROM."""

from random import Random

from pixels import Pixels, colors, mix, nearest

# Each ramp runs from sunlight to shade. The last two ramps are sea mist.
RAMP = [
    "7ccdf1 edeada ced0cb abb5bb 848fa2 626d87 444c68 292e4b",
    "ebf593 cce969 a2d755 82c44c 64a84c 428a49 2b7045 20503f",
    "b1e96f 82d35d 5cc058 38a45b 23855b 18684f 175147 153645",
    "ffd48d eaa55c d18b47 b16a3b 8c4f35 6c3b33 542f32 402534",
    "f2bc7d d89862 bc784f 9f6149 875046 703f43 553342 43283b",
    "fff7c0 fde499 f1c481 dba574 ca865a ab6351 83434a 542f40",
    "cbf8eb 93efdd 4bdcd2 23c5cb 1aa2bd 127ca6 195887 143c72",
    "ffd3b1 ff917a f6595f e63e54 b52d53 92254a 682140 481f3e",
    "ffffd2 fff48b ffd455 fba733 e6742d b4502a 8f392d 6a2c37",
    "d5d8f9 aba8d0 8f8ebb 716f9e 605782 49436c 333459 20243d",
    "ecfff7 c6fff0 76ebcf 30ceb8 20aba9 208997 246681 184261",
    "ffebff e6ceff c496fe 9b77e2 815cc1 6f43a0 573274 3c275c",
    "fffef4 dcf3f5 b6dbe6 92bdcf 649fb5 437f9e 356787 274e71",
    "ffbb8c f18967 d05c47 b64341 963642 762b3b 542336 3b2034",
    "d4ece5 bce6d8 a8dacb 92cbbe 80bcb0 6caca7 609b9f 54889b",
    "d4e3e9 c1d5de abbfcb 9aa9c1 859cb9 788cb0 657ba9 526b94",
]
WORLD_PAL = colors(" ".join(RAMP))
MIST = (172, 218, 221)


def mat(ramp, tone):
    return max(1, 8 * ramp + max(0, min(7, tone)))


def surface(kind, top):
    # 16 by 16 painted motifs. Keep broad shapes legible in the distance.
    rng = Random(81 * kind + int(top))
    p = Pixels(16, 16)

    def fill(r, v):
        p.box(0, 0, 15, 15, mat(r, v))

    def fleck(n, r, shade, sz=1):
        for _ in range(n):
            x, y = rng.randrange(16), rng.randrange(16)
            p.box(x, y, x + rng.randrange(sz + 1), y, mat(r, rng.choice(shade)))

    def stone(r, base):
        fill(r, base)
        for i in range(15):
            x, y = rng.randrange(16), rng.randrange(16)
            c = mat(r, base + rng.choice([-1, 1, 1]))
            p.box(x, y, x + rng.randrange(3), y + rng.randrange(2), c)
        fleck(4, r, [base + 2], 1)

    if kind == 1 and top:
        fill(1, 2)
        fleck(24, 1, [1, 2, 3], 2)
        for x, y in ((2, 3), (7, 11), (12, 5), (13, 14)):
            p.line(x, y, x + 2, y + 1, mat(1, 3))
            p.dot(x + 1, y - 1, mat(1, 0))
        fleck(4, 1, [0], 0)
    elif kind in (1, 2):
        stone(4, 2)
        if kind == 1:
            for x, v in enumerate([4, 5, 5, 4, 3, 3, 5, 6, 4, 3, 4, 5, 4, 3, 4, 4]):
                p.box(x, 0, x, v + 1, mat(4, 4))
                p.box(x, 0, x, v, mat(1, 4))
                p.box(x, 0, x, v - 2, mat(1, 2))
                p.dot(x, 0, mat(1, 1))
                if x % 3 == 1:
                    p.dot(x, v - 1, mat(1, 3))
    elif kind in (3, 8, 9, 11, 12, 13, 14, 29):
        stone(
            {11: 12, 12: 9, 13: 9, 14: 9, 29: 12}.get(kind, 0),
            {3: 2, 8: 3, 9: 4, 11: 1, 12: 4, 13: 4, 14: 5, 29: 1}[kind],
        )
        if kind in (8, 9, 13):
            r = {8: 3, 9: 8, 13: 10}[kind]
            for x, y in [(2, 2), (10, 3), (6, 7), (1, 12), (12, 11)]:
                p.box(x, y, x + 2, y + 2, mat(9, 6))
                p.box(x, y, x + 2, y + 1, mat(r, 2))
                p.box(x, y, x + 1, y, mat(r, 1))
                p.dot(x, y, mat(r, 0))
                if kind != 8:
                    p.dot(x + 1, y - 1, mat(r, 1))
        if kind == 29:
            for i in (-5, 7, 16):
                p.line(0, i, 15, i + 10, mat(12, 2))
                p.line(4, i + 2, 8, i + 1, mat(12, 2))
    elif kind == 4:
        fill(6, 3)
        for x, y, w in ((1, 1, 3), (10, 4, 4), (4, 9, 6), (1, 10, 2), (11, 14, 5), (10, 8, 2)):
            p.line(x, y, x + w, y, mat(6, 2))
            p.dot(x, y, mat(6, 1))
            p.dot(x + 1, y + 1, mat(6, 2))
        fleck(5, 6, [2, 4], 3)
    elif kind == 5:
        if top:
            for i, v in enumerate((5, 3, 0, 1, 2, 1, 2, 3)):
                p.box(i, i, 15 - i, 15 - i, mat(3, v))
            p.line(8, 1, 8, 4, mat(3, 4))
            p.line(12, 11, 14, 11, mat(3, 4))
        else:
            fill(3, 3)
            for x in (0, 4, 7, 12, 15):
                p.line(x, 0, x, 15, mat(3, 4))
                p.line(x - 1, 0, x - 1, rng.randint(4, 14), mat(3, 2))
                i = rng.randrange(11)
                p.line(x + 1, i, x + 1, i + 4, mat(3, 4))
            p.box(8, 7, 11, 10, mat(3, 3))
            p.box(8, 8, 10, 9, mat(3, 5))
            p.line(9, 7, 10, 7, mat(3, 2))
    elif kind in (6, 10, 24, 25, 31):
        fill(2, 3)
        for y in (1, 5, 9, 13, 17):
            for x in range(y % 3 - 3, 17, 5):
                u = x + rng.randrange(3)
                p.box(u - 2, y - 1, u + 1, y, mat(2, 5))
                p.box(u - 2, y - 3, u + 2, y - 2, mat(2, 2))
                p.box(u - 1, y - 3, u + 1, y - 3, mat(2, 1))
                p.dot(u, y - 1, mat(2, 3))
        if kind in (10, 31):
            for x, y in ((3, 3), (11, 4), (8, 9), (12, 14), (2, 12)):
                r = 7 if kind == 10 else 11
                p.box(x - 1, y - 1, x + 1, y + 1, mat(r, 4))
                p.box(x - 1, y - 1, x + 1, y, mat(r, 2))
                p.dot(x - 1, y - 1, mat(r, 0))
                if kind == 31:
                    p.dot(x, y, mat(8, 1))
        if kind in (24, 25):
            p.box(0, 7, 15, 15, mat(4, 2))
            p.line(0, 7, 15, 7, mat(1, 2))
            p.box(6, 4, 9, 11, mat(2, 3))
            p.line(6, 3, 6, 10, mat(1, 1))
            fleck(7, 1, [1, 2], 1)
    elif kind == 7:
        fill(5, 1)
        fleck(24, 5, [0, 2], 2)
        fleck(5, 5, [3], 0)
    elif kind in (15, 16, 20, 47):
        glow = kind in (16, 20)
        fill(9, 5)
        for i, c in enumerate((7, 4, 5, 3)):
            p.box(i, i, 15 - i, 15 - i, mat(9, c))
        for i in (0, 13):
            p.box(0, i, 15, i + 2, mat(8, 4 if glow else 6))
            p.line(0, i, 15, i, mat(8, 1 if glow else 3))
        if kind in (20, 47):
            p.box(3, 3, 12, 12, mat(8, 2) if glow else mat(9, 7))
            p.box(4, 3, 11, 11, mat(8, 1) if glow else mat(9, 5))
            p.box(6, 4, 9, 10, mat(8, 0) if glow else mat(9, 4))
        else:
            for d in range(6):
                for y in range(2):
                    p.line(
                        7 - d, d + 2 + y, 8 + d, d + 2 + y, mat(8 if glow else 10, 1 if glow else 5)
                    )
                    p.line(
                        7 - d,
                        13 - d - y,
                        8 + d,
                        13 - d - y,
                        mat(8 if glow else 10, 2 if glow else 5),
                    )
            p.poly([(7, 4), (11, 8), (8, 11), (4, 8)], mat(8 if glow else 9, 0 if glow else 6))
            p.box(7, 6, 8, 9, mat(8 if glow else 10, 0 if glow else 3))
    elif kind in (17, 21, 27):
        fill(3, 1)
        for i in range(0, 16, 4):
            p.line(0, i, 15, i, mat(3, 4))
            p.line(0, i + 1, 15, i + 1, mat(3, 0))
            p.line(i + 2, i, i + 2, i + 3, mat(3, 3))
            p.dot(i + 1, i + 2, mat(3, 4))
        if kind == 21:
            p.box(0, 0, 15, 3, mat(3, 3))
            for x in (0, 13):
                p.box(x, 0, x + 2, 15, mat(3, 4))
                p.dot(x + 1, 2, mat(8, 2))
            if top:
                p.box(3, 3, 12, 12, mat(12, 1))
                for i in range(4):
                    p.line(4 + i * 2, 4, 4 + i * 2, 6, mat(9, 3))
            else:
                p.box(6, 6, 8, 14, mat(3, 4))
                p.box(4, 5, 11, 7, mat(9, 4))
                p.line(4, 5, 11, 5, mat(12, 1))
        if kind == 27:
            for x in (1, 12):
                p.box(x, 0, x + 2, 15, mat(9, 4))
                p.line(x, 0, x, 15, mat(9, 2))
            p.box(0, 5, 15, 6, mat(3, 5))
            p.box(6, 4, 9, 9, mat(8, 2))
            p.box(7, 5, 8, 7, mat(8, 6))
    elif kind in (18, 22, 26, 30, 48):
        r = {18: 0, 22: 9, 26: 13, 30: 8, 48: 8}[kind]
        fill(r, 5)
        for y in range(0, 16, 4):
            for x in range(-4 if y % 8 == 0 else 0, 16, 8):
                p.box(x, y, x + 6, y + 2, mat(r, 2))
                p.line(x, y, x + 6, y, mat(r, 1))
                p.dot(x, y + 2, mat(r, 3))
        if kind == 22:
            p.box(3, 5, 12, 12, mat(9, 7))
            p.box(4, 10, 11, 12, mat(8, 3))
            p.box(6, 8, 9, 11, mat(8, 2))
            p.box(6, 10, 8, 12, mat(8, 0))
        if kind in (30, 48):
            trace = mat(8, 4) if kind == 30 else mat(10, 2)
            hub = mat(8, 1) if kind == 30 else mat(10, 0)
            p.box(6, 0, 9, 15, mat(8, 6))
            p.box(0, 6, 15, 9, mat(8, 6))
            p.box(7, 0, 8, 15, trace)
            p.box(0, 7, 15, 8, trace)
            p.box(4, 4, 11, 11, mat(9, 6))
            p.box(5, 5, 10, 10, trace)
            p.box(6, 6, 9, 9, hub)
    elif kind == 19:
        fill(10, 3)
        p.box(1, 1, 14, 14, mat(10, 1))
        p.box(2, 2, 13, 13, mat(10, 2))
        p.line(2, 8, 8, 2, mat(10, 0))
        p.line(4, 9, 9, 4, mat(10, 1))
        p.line(9, 13, 13, 9, mat(10, 1))
    elif kind == 23:
        fill(7, 3)
        for i in (1, 5, 9, 13):
            p.line(i, 0, i, 15, mat(7, 2))
        if not top:
            p.poly([(8, 1), (0, 15), (15, 15)], mat(5, 1))
            p.poly([(8, 4), (3, 15), (13, 15)], mat(9, 6))
            p.line(7, 5, 5, 15, mat(3, 3))
    elif kind == 28:
        fill(3, 5)
        for i in (2, 12):
            p.box(i, 0, i + 1, 15, mat(5, 1))
        for i in (0, 5, 10, 15):
            p.box(1, i, 14, i + 1, mat(3, 2))
            p.line(1, i, 14, i, mat(3, 0))
    elif kind in (35, 41, 42, 43):
        # The two moving panels meet below the fixed roller housing.
        fill(3, 4)
        for x in range(0, 16, 4):
            p.line(x, 0, x, 15, mat(3, 6))
            p.line(x + 1, 0, x + 1, 15, mat(3, 2))
        if kind >= 42 or top:
            p.box(0, 0, 15, 15, mat(9, 4))
            for y in (0, 12):
                p.box(0, y, 15, y + 3, mat(9, 6))
                p.line(0, y, 15, y, mat(12, 2))
                for x in (1, 13):
                    p.dot(x, y + 2, mat(8, 2))
            c = mat(10, 2) if kind == 43 else mat(8, 2)
            for y in (4, 7):
                off = 3 if kind == 43 else 0
                p.line(3, y + off, 7, y + 3 - off, c)
                p.line(8, y + 3 - off, 12, y + off, c)
        else:
            for x in (0, 13):
                p.box(x, 0, x + 2, 15, mat(3, 6))
                p.line(x + 1, 0, x + 1, 15, mat(8, 3))
            for y in (2, 12):
                p.box(0, y, 15, y + 1, mat(9, 6))
                p.line(0, y, 15, y, mat(9, 2))
            if kind == 41:
                p.box(4, 4, 11, 10, mat(3, 7))
                p.box(5, 5, 10, 9, mat(10, 3))
                p.line(5, 7, 10, 7, mat(9, 5))
                p.line(7, 5, 7, 9, mat(9, 5))
                p.dot(5, 5, mat(10, 0))
            else:
                p.line(3, 10, 12, 4, mat(3, 6))
                p.line(3, 11, 12, 5, mat(3, 1))
                p.box(9, 6, 11, 8, mat(8, 3))
                p.dot(10, 6, mat(8, 0))
    elif kind == 36:
        fill(9, 6)
        if top:
            p.box(1, 1, 14, 14, mat(10, 5))
            p.box(2, 2, 13, 13, mat(10, 4))
            for y in (4, 8):
                p.line(3, y + 3, 7, y, mat(10, 0))
                p.line(8, y, 12, y + 3, mat(10, 0))
        else:
            for y in (0, 12):
                p.box(0, y, 15, y + 3, mat(10, 5))
                p.line(0, y, 15, y, mat(10, 2))
            for y in (5, 8, 11):
                p.line(3, y, 12, y - 1, mat(12, 2))
        for x in (1, 13):
            for y in (1, 13):
                p.box(x, y, x + 1, y + 1, mat(8, 2))
    elif kind == 37:
        stone(9, 5)
        for y in (0, 14):
            p.line(0, y, 15, y, mat(9, 2))
            p.line(0, y + 1, 15, y + 1, mat(9, 7))
        p.poly([(1, 7), (7, 1), (14, 8), (8, 14)], mat(11, 4))
        p.poly([(3, 7), (7, 3), (12, 8), (8, 12)], mat(9, 7))
        p.poly([(5, 7), (7, 4), (10, 8), (8, 11)], mat(10, 2))
        p.line(7, 5, 7, 8, mat(10, 0))
        p.line(1, 7, 4, 7, mat(8, 1))
        p.line(11, 8, 14, 8, mat(8, 1))
    elif kind == 38:
        fill(3, 5)
        for y in (0, 4, 8, 12):
            p.line(0, y, 15, y, mat(3, 2))
            p.line(0, y + 3, 15, y + 3, mat(3, 6))
        for x in (0, 13):
            p.box(x, 0, x + 2, 15, mat(10, 5))
            p.line(x, 0, x, 15, mat(10, 2))
            for y in (1, 14):
                p.dot(x + 1, y, mat(8, 2))
        p.box(3, 5, 12, 6, mat(3, 7))
        p.box(5, 4, 10, 9, mat(9, 7))
        p.box(6, 4, 9, 8, mat(8, 2))
        p.line(7, 6, 7, 7, mat(3, 7))
    elif kind == 39:
        stone(12, 2)
        p.ellipse(7, 7, 7, 7, mat(8, 3))
        p.ellipse(7, 7, 6, 6, mat(9, 6))
        for x, y in ((3, 4), (7, 2), (11, 4), (12, 7), (11, 10), (7, 12), (3, 10), (2, 7)):
            p.dot(x, y, mat(8, 0))
        p.line(7, 7, 10, 5, mat(8, 2))
        p.line(7, 7, 6, 10, mat(8, 2))
        p.box(6, 6, 8, 8, mat(8, 1))
    elif kind in (44, 45, 46):
        if kind == 44:
            stone(7, 3)
            for x, y in ((4, 5), (10, 3), (12, 9), (6, 12)):
                p.ellipse(x, y, 3, 3, mat(7, 2))
                p.ellipse(x, y, 2, 2, mat(7, 0))
                p.ellipse(x, y, 1, 1, mat(7, 5))
        elif kind == 45:
            fill(10, 6)
            for x in (1, 5, 9, 13):
                y = rng.randrange(7)
                p.line(x, 15, x + 1, y + 1, mat(2, 2))
                for k in range(y, 14, 4):
                    p.line(x + 1, k + 3, x - 1, k, mat(2, 1))
                    p.line(x + 1, k + 4, x + 3, k + 2, mat(1, 3))
        else:
            stone(9, 4)
            p.ellipse(7, 8, 7, 5, mat(11, 4))
            p.ellipse(7, 9, 6, 3, mat(11, 2))
            p.ellipse(8, 7, 4, 4, mat(10, 2))
            p.ellipse(8, 6, 3, 3, mat(8, 1))
            p.dot(7, 5, mat(8, 0))
    elif kind == 40:
        fill(12, 1)
        for x in (0, 8):
            for y in (0, 8):
                p.box(x, y, x + 6, y + 6, mat(6, 6))
                p.box(x + 1, y + 1, x + 5, y + 5, mat(6, 4))
                p.poly([(x + 1, y + 3), (x + 3, y + 1), (x + 5, y + 3), (x + 3, y + 5)], mat(6, 2))
                p.dot(x + 3, y + 3, mat(10, 0))
    else:
        fill(9, 6)
    return p


def color_tables():
    from functools import lru_cache

    from content import ITEMS
    from sprites import OBJECT_PAL

    # A Mode 7 texel can address the fixed sprite palettes. The tool
    # and sky slots change during play, so leave both out of this set.
    fixed = [128 + 16 * i + j for i in (0, 1, 2, 3, 6, 7) for j in range(1, 16)]
    lamp_colors = [OBJECT_PAL[(k - 128) // 16][k % 16] for k in fixed]

    @lru_cache(None)
    def convert(index, light, depth):
        r, v = divmod(index, 8)
        shaded = mat(r, v + (0, 1, 2, 3)[light])
        if r == 8 and v <= 1:
            shaded = index
        if depth == 0:
            return shaded
        if depth == 1:
            return nearest(mix(WORLD_PAL[shaded], MIST, 0.29), WORLD_PAL)
        if depth == 2:
            return nearest(mix(WORLD_PAL[shaded], MIST, 0.57), WORLD_PAL)
        if depth == 3:
            return mat(r, v + (2, 3, 4, 4)[light]) if r != 8 else shaded
        if depth >= 5:
            red, green, blue = WORLD_PAL[shaded]
            if depth == 5:
                rgb = (red * 0.74 + 12, green * 0.65 + 9, blue * 0.6 + 15)
            else:
                rgb = (red * 1.08 + 17, green * 0.86 + 10, blue * 0.64 + 8)
            if r == 8 and v <= 2:
                rgb = WORLD_PAL[index]
            return fixed[nearest(rgb, lamp_colors)]
        return shaded

    banks = {}
    for depth, bank in enumerate((6, 18, 19, 20, 21, 41, 42, 43)):
        tex = bytearray(65536)
        for kind in range(1, len(ITEMS)):
            for light in range(4):
                p = surface(kind, light == 0)
                for x in range(16):
                    for y in range(16):
                        c = convert(p.get(x, y), light, depth)
                        if kind == 19 and 0 < x < 15 and 0 < y < 15:
                            # The renderer keeps the scenery behind the pane.
                            # Leave two diagonal reflections and the teal rim.
                            if not (x + y == 10 and 2 <= x <= 8 or x + y == 22 and 9 <= x <= 13):
                                c = 0
                            else:
                                c = convert(mat(10, 0), light, depth)
                        if depth in (4, 7) and (x in (0, 15) or y in (0, 15)):
                            c = 65
                        tex[light * 16384 + kind * 256 + x * 16 + y] = c
        banks[bank] = tex
    return banks
