"""Native-resolution 4-bit object sheet, including the prospector's mallet."""

from functools import cache
from math import cos, pi, sin

from font import letter
from materials import WORLD_PAL, surface
from pixels import Pixels, colors, nearest, palette

# Palette 0 is UI. 1..3 are item art. 4 is the hand, 5 the sky.
PALS = [
    "000000 142238 fffbe0 f8cd5d d68142 303855 59617a 8fadc0 61ead4 299a9d ff8491 f44860 b6264f 662940 b3ea5b 46975b",
    "000000 142238 fffbe0 33364e 664337 94513a c67b47 eca75e ffd186 af881d 6cae48 9fd954 fde85a c94447 ff8174 909eab",
    "000000 142238 fffbe0 33364e 235649 218353 51ac51 88d74b ccec73 e0bc6f 975534 e04355 ff8274 42bdae 92efbe 86529c",
    "000000 142238 fffbe0 33364e 4b516d 737a96 a3a8c3 d6dce8 9c663b eca756 ffe463 248398 54d5c2 a1fff3 d580ef cf5453",
    "000000 142238 fffad6 253750 335575 5883a0 90c4c6 d1edef 733a35 a55838 d38342 f8b450 ffdf79 12818d 28b6ad 79e7c3",
    "000000 294679 fffff2 fff9b4 ffd65a f49043 fbf1db d6eaf2 b8dfec 88ccdf 61afcf b5a6d4 ffae81 eb796c 74a0cc 532d63",
    "000000 17223e fffce8 eac996 d39051 9d5033 ff6676 d73864 733764 503966 5c719a 84c1de 59dcca 198282 5aa240 b2db5f",
    "000000 1b213d fff4e0 f7c254 dd7f3f a03e42 5c2542 ff6b65 da3a57 8f4395 58407d 9f74ce 74cecd 37759c 574571 37324d",
]
OBJECT_PAL = [colors(p) for p in PALS]


@cache
def item_icon(item, framed=True):
    pal = 1
    if item in (1, 6, 10, 24, 25, 31, 32):
        pal = 2
    if item in (
        3,
        4,
        8,
        9,
        11,
        12,
        13,
        14,
        15,
        16,
        18,
        19,
        20,
        22,
        28,
        29,
        30,
        33,
        34,
        36,
        37,
        39,
        40,
    ):
        pal = 3
    p = Pixels(16, 16)
    if framed:
        p.box(1, 0, 14, 15, 1)
        p.box(0, 1, 15, 14, 1)
        p.box(1, 1, 14, 14, 3)
    if item in (32, 33, 34, 24, 25):
        if item == 32:
            for x, y in ((5, 9), (10, 9), (8, 11)):
                p.ellipse(x, y, 3, 3, 1)
                p.ellipse(x, y - 1, 2, 2, 11)
                p.dot(x - 1, y - 2, 12)
                p.dot(x, y - 2, 2)
            p.line(8, 7, 8, 2, 7)
            p.ellipse(5, 3, 2, 1, 6)
            p.ellipse(11, 4, 2, 1, 7)
        if item == 33:
            p.poly([(1, 9), (3, 6), (10, 4), (14, 6), (14, 9), (6, 12)], 8)
            p.poly([(2, 7), (10, 4), (13, 6), (6, 9)], 9)
            p.line(2, 7, 5, 8, 10)
            p.line(5, 9, 5, 11, 9)
        if item == 34:
            p.ellipse(7, 7, 6, 6, 8)
            p.ellipse(7, 7, 5, 5, 10)
            p.ellipse(7, 7, 4, 4, 11)
            p.ellipse(7, 6, 3, 3, 12)
            p.ellipse(6, 5, 1, 1, 2)
        if item in (24, 25):
            p.box(7, 6, 8, 12, 10)
            for x, y in ((4, 6), (10, 5)):
                p.ellipse(x, y, 3, 2, 5)
                p.line(x - 1, y - 1, x + 2, y, 7)
            p.line(5, 12, 10, 12, 9)
            if item == 25:
                p.ellipse(6, 11, 2, 2, 9)
                p.ellipse(10, 10, 2, 2, 10)
                p.dot(6, 10, 2)
    elif item:
        top, side = surface(item, True), surface(item, False)
        lookup = [nearest(c, OBJECT_PAL[pal], 4) for c in WORLD_PAL]

        def color(index, shade=0):
            return lookup[(index & ~7) + min(7, (index & 7) + shade)]

        for x in range(12):
            y0 = 2 + int(abs(5.5 - x) * 0.5)
            y1 = 7 - int(abs(5.5 - x) * 0.5)
            for y in range(y0, y1 + 1):
                p.dot(x + 2, y, color(top.get((x - 2 * y + 12) % 16, (x + 2 * y) % 16)))
            for v in range(6):
                p.dot(x + 2, y1 + 1 + v, color(side.get((x % 6) * 3, v * 3), 1 if x < 6 else 3))
    return p, pal


def heart(level):
    p = Pixels(16, 16)
    for y, row in enumerate(
        [
            "..ooo..ooo..",
            ".oooooOoooo.",
            "oooooooooooo",
            "oooooooooooo",
            "oooooooooooo",
            ".oooooooooo.",
            "..oooooooo..",
            "...oooooo...",
            "....oooo....",
            ".....oo.....",
        ]
    ):
        for x, c in enumerate(row):
            if c != ".":
                value = 6 if y == 0 else 5
                if x < level * 6:
                    value = 10 if y < 2 else 11 if y < 6 else 12
                    if x in (2, 3) and y in (1, 2):
                        value = 2
                p.dot(x + 2, y + 3, value)
    p.outline()
    return p


def reticle(active):
    p = Pixels(16, 16)
    c = 3 if active else 2
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p.line(7 + a * 3, 7 + b * 3, 7 + a * 5, 7 + b * 5, c)
    p.dot(7, 7, 2)
    p.outline()
    return p


def hand(strike=False):
    # Original 2x pixel art. A bronze rock hammer with a cloth grip.
    p = Pixels(32, 32)
    p.poly([(22, 21), (31, 25), (31, 31), (18, 31), (15, 26)], 3)
    p.poly([(23, 24), (31, 28), (31, 31), (21, 31), (17, 29)], 4)
    p.poly([(15, 24), (21, 20), (29, 24), (22, 30), (15, 29)], 13)
    p.line(18, 26, 24, 22, 15)
    p.line(22, 28, 27, 24, 14)
    p.poly([(14, 20), (16, 17), (21, 17), (24, 20), (23, 24), (17, 27), (13, 25)], 8)
    p.poly([(15, 19), (18, 18), (21, 20), (20, 24), (16, 24), (14, 22)], 10)
    if not strike:
        p.poly([(11, 5), (13, 4), (21, 23), (18, 24)], 8)
        p.line(12, 5, 19, 21, 11)
        p.line(11, 4, 18, 21, 10)
        p.line(15, 16, 18, 15, 12)
        p.line(16, 17, 19, 16, 9)
        p.poly(
            [(2, 9), (6, 6), (12, 4), (19, 2), (23, 3), (24, 7), (19, 8), (14, 8), (7, 9), (2, 12)],
            3,
        )
        p.poly([(2, 10), (6, 7), (12, 5), (11, 7), (6, 8)], 6)
        p.poly([(14, 5), (19, 3), (22, 3), (22, 6), (16, 6)], 5)
        p.line(16, 4, 21, 3, 7)
        p.line(22, 4, 23, 6, 4)
        p.line(4, 9, 7, 7, 2)
        p.poly([(10, 4), (14, 3), (16, 8), (11, 10)], 9)
        p.line(10, 4, 14, 3, 12)
        p.line(11, 5, 12, 8, 11)
        p.dot(13, 6, 2)
        p.line(13, 10, 16, 9, 15)
        p.line(14, 11, 16, 10, 13)
    else:
        p.poly([(3, 15), (4, 12), (20, 20), (18, 23)], 8)
        p.line(5, 14, 19, 21, 11)
        p.line(7, 16, 19, 22, 9)
        p.poly(
            [
                (0, 19),
                (1, 14),
                (4, 10),
                (7, 6),
                (10, 5),
                (13, 8),
                (10, 12),
                (8, 14),
                (4, 17),
                (1, 22),
            ],
            3,
        )
        p.poly([(2, 15), (6, 10), (9, 7), (11, 8), (5, 14), (2, 19)], 5)
        p.line(1, 17, 4, 12, 7)
        p.line(6, 9, 9, 6, 2)
        p.poly([(3, 12), (6, 10), (9, 13), (6, 17), (2, 15)], 9)
        p.line(3, 12, 6, 10, 12)
        p.line(3, 13, 6, 15, 11)
        p.line(9, 14, 7, 17, 15)
        p.dot(5, 13, 2)
    # Segmented leather fingers, jacquard cuff and reflected edge.
    for i in range(3):
        x, y = 13 + i, 20 + 2 * i
        p.box(x, y, x + 4, y + 1, 8)
        p.line(x, y, x + 3, y - 1, 11)
    p.poly([(18, 19), (19, 17), (21, 18), (23, 21), (22, 23), (20, 22)], 9)
    p.line(19, 18, 21, 19, 12)
    p.line(19, 26, 24, 22, 11)
    p.line(20, 27, 25, 23, 9)
    p.line(23, 30, 28, 26, 14)
    p.outline()
    result = Pixels(64, 64)
    result.paste(p, 0, 0, 2)
    return result


def infinity(col=2):
    p = Pixels(16, 8, 1)
    for x, y in [
        (2, 3),
        (3, 2),
        (4, 1),
        (5, 1),
        (6, 2),
        (7, 3),
        (8, 4),
        (9, 5),
        (10, 6),
        (11, 6),
        (12, 5),
        (13, 4),
    ]:
        p.dot(x, y, col)
        p.dot(x, 7 - y, col)
    return p


def sheet():
    s = Pixels(128, 256)

    def add(tile, p):
        s.paste(p, (tile % 16) * 8, (tile // 16) * 8)

    items = []
    for i in range(41):
        p, pal = item_icon(i)
        tile = (i // 8) * 32 + (i % 8) * 2 if i < 40 else 456 + 2 * (i - 40)
        add(tile, p)
        items.extend((tile & 255, 0x30 + 2 * pal + (tile >> 8)))
    for i in range(3):
        add(160 + i * 2, heart(i))
    for i in range(2):
        add(166 + i * 2, reticle(i))
    # Cursor is four reflected corners around the active slot.
    p = Pixels(16, 16)
    p.box(2, 0, 11, 2, 1)
    p.box(0, 2, 2, 11, 1)
    p.box(1, 1, 2, 2, 1)
    p.line(2, 1, 10, 1, 3)
    p.line(1, 2, 1, 10, 3)
    p.line(2, 2, 5, 2, 2)
    p.line(2, 2, 2, 5, 2)
    add(170, p)
    p = Pixels(16, 16)
    p.box(0, 0, 2, 11, 1)
    p.line(1, 0, 6, 0, 3)
    p.line(1, 0, 1, 10, 3)
    p.line(2, 1, 4, 1, 2)
    add(480, p)
    for i in (0, 1):
        p = Pixels(16, 16)
        p.ellipse(7, 7, 4, 4, 9 if not i else 5)
        p.ellipse(7, 7, 3, 3, 8 if not i else 6)
        p.ellipse(7, 7, 2, 2, 0)
        p.dot(5, 5, 2)
        p.dot(6, 4, 2)
        p.outline()
        add(482 + 2 * i, p)
        p = Pixels(16, 16)
        p.poly([(5, 7), (1, 4 + i), (1, 11 - i)], 4)
        p.poly([(6, 6), (7, 3), (10, 5)], 5)
        p.ellipse(9, 7, 4, 3, 4)
        p.line(6, 5, 11, 5, 3)
        p.line(7, 6, 7, 9, 2)
        p.line(9, 6, 9, 9, 6)
        p.dot(11, 7, 1)
        p.line(9, 10, 11, 10, 2)
        p.outline()
        add(486 + 2 * i, p)
    for n, c in enumerate((7, 4, 14, 3)):
        p = Pixels(8, 8)
        p.box(2, 2, 4, 4, c)
        p.dot(1, 3, c)
        p.line(2, 2, 3, 2, 2)
        p.outline()
        add(236 + n, p)
    for i in range(2):
        p = Pixels(16, 16)
        if not i:
            p.ellipse(7, 7, 5, 5, 3)
            p.ellipse(7, 7, 4, 4, 2)
            for j in range(8):
                p.dot(7 + round(7 * cos(j * pi / 4)), 7 + round(7 * sin(j * pi / 4)), 3)
        else:
            p.ellipse(7, 7, 6, 6, 7)
            p.ellipse(7, 6, 5, 5, 2)
            p.ellipse(10, 5, 4, 4, 0)
        p.outline()
        add(172 + i * 2, p)
    for i, ch in enumerate(" ABCDEFGHIJKLMNOPQRSTUVWXYZ-+?!/0123456789"):
        add(192 + i, letter(ch, 2, 1, True))
    for i in range(10):
        p = Pixels(8, 8, 1)
        p.paste(letter(str(i), 2, 0, True), 1, 0)
        add(240 + i, p)
    add(234, infinity(8))
    add(250, Pixels(8, 8, 1))
    for i in range(5):
        p = Pixels(8, 8)
        p.box(0, 2, 7, 6, 1)
        p.box(0, 3, 7, 5, 5)
        if i:
            p.box(0, 3, i * 2 - 1, 5, 3)
            p.box(0, 3, i * 2 - 1, 3, 2)
        add(251 + i, p)
    add(256, hand())
    add(264, hand(True))
    for i in range(4):
        critter = flyer(i >= 2, i % 2)
        add(448 + i * 2, critter)
        large = Pixels(32, 32)
        large.paste(critter, 0, 0, 2)
        add(384 + i * 4, large)
    return s.chr(), palette([c for row in OBJECT_PAL for c in row]), bytes(items)


def flyer(night, flap):
    """A sunfinch by day, a four-eyed, violet-winged moth after dusk."""
    p = Pixels(16, 16)
    if night:
        wing = (
            [(0, 2), (5, 4), (7, 9), (3, 8), (2, 10), (1, 6)]
            if not flap
            else [(0, 8), (6, 6), (5, 11), (2, 13), (2, 11)]
        )
        for flip in (False, True):
            points = [(15 - x if flip else x, y) for x, y in wing]
            p.poly(points, 10)
            p.line(*points[0], *points[1], 11)
            p.line(*points[0], *points[3], 9)
        p.box(5, 5, 10, 11, 14)
        p.box(6, 4, 9, 12, 10)
        p.line(6, 5, 4, 2, 14)
        p.line(9, 5, 11, 2, 14)
        p.box(5, 6, 10, 9, 1)
        p.box(5, 7, 6, 8, 7)
        p.box(9, 7, 10, 8, 7)
        p.dot(6, 7, 2)
        p.dot(9, 7, 2)
        p.line(7, 10, 8, 10, 3)
        p.line(7, 12, 8, 12, 12)
    else:
        for d in (1, -1):
            x = 7 if d < 0 else 8
            tip = (x + d * 6, 3 if flap else 10)
            p.poly([(x, 7), tip, (x + d * 6, tip[1] + 2), (x + d * 3, 10), (x, 10)], 11)
            p.line(x, 7, *tip, 2)
        p.ellipse(7, 8, 4, 4, 4)
        p.box(5, 4, 10, 11, 4)
        p.box(4, 6, 11, 9, 3)
        p.line(5, 4, 9, 4, 3)
        p.line(6, 3, 8, 3, 4)
        p.box(6, 8, 9, 11, 2)
        p.box(7, 8, 8, 9, 6)
        p.box(5, 6, 5, 7, 1)
        p.box(10, 6, 10, 7, 1)
        p.dot(6, 12, 5)
        p.dot(9, 12, 5)
    p.outline()
    return p
