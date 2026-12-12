"""Paint and encode the 8-bit title screen and its small type layer."""

from math import cos, pi, sin
from random import Random

from font import letter
from menu import Page
from pixels import Pixels, colors, mix, palette

# Each letter is designed on a seven by nine grid. The logo has three
# lighting bands and a stepped shadow cut in from its lower edges.
LOGO = {
    "C": [
        ".#####.",
        "#######",
        "##...##",
        "##.....",
        "##.....",
        "##.....",
        "##...##",
        "#######",
        ".#####.",
    ],
    "A": [
        "..###..",
        ".#####.",
        "##...##",
        "##...##",
        "#######",
        "#######",
        "##...##",
        "##...##",
        "##...##",
    ],
    "I": ["####", "####", ".##.", ".##.", ".##.", ".##.", ".##.", "####", "####"],
    "R": [
        "######.",
        "#######",
        "##...##",
        "##...##",
        "######.",
        "#####..",
        "##.###.",
        "##..###",
        "##...##",
    ],
    "N": [
        "##...##",
        "###..##",
        "####.##",
        "####.##",
        "##.####",
        "##.####",
        "##..###",
        "##...##",
        "##...##",
    ],
    "L": [
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##.....",
        "##...##",
        "#######",
        "#######",
    ],
    "G": [
        ".######",
        "#######",
        "##.....",
        "##.....",
        "##.####",
        "##..###",
        "##...##",
        "#######",
        ".#####.",
    ],
    "H": [
        "##...##",
        "##...##",
        "##...##",
        "#######",
        "#######",
        "##...##",
        "##...##",
        "##...##",
        "##...##",
    ],
    "T": [
        "########",
        "########",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
    ],
}


def art():
    p = Pixels(256, 224)
    rng = Random(8069)
    pal = [(0, 0, 0)] * 256
    pal[:16] = colors(
        "0e1629 151e33 fff9e9 73473c f1b150 1b2941 4e3950 5f6580 163958 12203d 3a4755 f9db75 46557b e1874a 0b162f 344256"
    )
    for i, c in enumerate(colors("ffc767 8cdacb e99754")):
        pal[16 * (i + 1) : 16 * (i + 2)] = pal[:16]
        pal[16 * (i + 1) + 2] = c
    hues = colors("""
    0d172d 13203c 192847 25365a 334977 486394 677bae 8796bc
    48334d 754351 984c49 b85a42 d57d4f f0a260 f9bd6d ffdf8a
    fff3bd fffef1 fcd9ab f3b89c eb9583 d77572 bf6373 925476
    24314c 34465f 435670 5f7285 809199 aab8ad cfd4b2 f1e5bf
    112a3d 173e4b 1b5656 28765b 3b9255 79b955 b8d65a f8e070
    163255 1d4b69 286682 409594 76cbaf a3ead2 b4efdb f2ffe7
    26355c 394574 555487 706398 8b6ea0 b78099 d79194 eaa39c
    11223b 262a4e 224868 877697 a87a94 eb957b e19d6a ec7853
    """)
    pal[64:128] = hues

    def gradient(i, n, stops):
        for j in range(n):
            t = j * (len(stops) - 1) / (n - 1)
            z = min(len(stops) - 2, int(t))
            pal[i + j] = mix(stops[z], stops[z + 1], t - z)

    gradient(128, 56, colors("19264f 444985 95629a e27979 fbb062 ffe898"))
    gradient(184, 35, colors("db8080 945981 464d7e 26395c 152641 101b32 0b1428"))
    gradient(219, 15, colors("fffbc8 ffd66f f59b5f e5775d bd6473"))
    # The last palette ramp is animated by the console.
    pal[240:256] = colors(
        "fffbcc ffe674 ffa552 f07b55 8ac7bd fbf3ce c6ded0 ffdd83 ffffff ffdc8f eb9461 ffbd66 eb8763 d37972 9589ab 6d75ae"
    )
    for y in range(116):
        p.line(0, y, 255, y, 128 + min(55, y // 2))
    for y in range(116, 224):
        p.line(0, y, 255, y, 184 + min(34, int(((y - 116) / 107) ** 0.54 * 34)))
    for _ in range(110):
        x, y = rng.randrange(256), rng.randrange(64)
        p.dot(x, y, rng.choice((70, 71, 254, 255)))
    # Radiant sunset and wind-stretched banks of clouds.
    for x, y, w, h in [
        (0, 60, 62, 13),
        (210, 57, 54, 9),
        (89, 77, 88, 6),
        (18, 88, 35, 5),
        (140, 94, 39, 5),
    ]:
        for i in range(20):
            xx = x + rng.randrange(w)
            r = max(1, int((0.5 + rng.random()) * h * (1 - abs(xx - x - w / 2) * 1.5 / w)))
            p.ellipse(xx, y + h, r * 2, r, 118)
            p.ellipse(xx, y + h + 2, r * 2, r, 117)
        p.box(x - 16, y + h + 2, x + w + 16, y + h + 12, min(183, 128 + (y + h + 6) // 2))
        p.line(x - 6, y + h + 1, x + w + 4, y + h + 1, 85)
        for _ in range(4):
            xx = x + rng.randrange(w)
            p.line(xx, y + h + 3, xx + rng.randrange(12), y + h + 3, 119)
    for r, c in ((25, 232), (22, 225), (20, 223), (18, 221), (17, 80)):
        p.ellipse(76, 94, r, r, c)
    p.ellipse(76, 92, 16, 15, 81)
    for y in (97, 102, 106, 109):
        p.line(52, y, 99, y, 221 if y == 97 else 224)
    # Receding volcanic ridges, islands and distant forests.
    for layer in range(3):
        for x in range(256):
            h = (
                6
                + 6 * sin(x * 0.08 + layer)
                + 5 * cos(x * 0.041 + layer * 0.7)
                + 2 * sin(x * 0.23 + layer)
                + rng.randrange(3)
            )
            h = max(1, round(h * (0.9 if layer == 0 else 0.72)))
            h = round(h * min(1, abs(x - 77) / 50))
            if h:
                p.box(x, 111 + 2 * layer - h, x, 115, 116 - 2 * layer)
                if layer == 2 and x % 5 == 0 and h > 5:
                    p.line(x, 114 - h, x, 110 - h, 112)
    for x, y in ((117, 73), (127, 68), (131, 76), (99, 89), (53, 77)):
        p.line(x - 2, y - 1, x, y, 66)
        p.line(x, y, x + 2, y - 2, 66)
    for _ in range(580):
        y = rng.randrange(116, 191)
        x = rng.randrange(256)
        c = 184 + min(34, int(((y - 116) / 107) ** 0.54 * 34))
        p.line(x, y, x + rng.randint(1, 12), y, max(184, c - rng.randrange(4)))
    for j in range(24):
        w = 3 + (j % 6) * 3 + int(7 * abs(sin(j)))
        x = 76 + rng.randint(-9, 9)
        c = 219 + min(14, j // 2) if j % 4 else 248 + j % 8
        if j < 17 or j % 3 == 0:
            p.line(x - w, j + 116, x + w, j + 116, c)

    # Foreground block ledges, deep shade at the water line.
    def ledge(x, y, w, h, bright=False):
        p.box(x, y, x + w - 1, y + h, 88)
        p.box(x, y, x + w - 4, y + h - 3, 89)
        for i in range(30):
            u, v = rng.randrange(x, x + w - 2), rng.randrange(y, y + h - 3)
            p.box(u, v, u + rng.randrange(3), v + rng.randrange(2), rng.choice([88, 90, 89]))
        p.box(x, y, x + w - 1, y + 3, 99)
        p.line(x, y, x + w - 1, y, 102 if bright else 101)
        p.line(x, y + 1, x + w - 3, y + 1, 101 if bright else 100)
        for i in range(6):
            u = rng.randrange(x, x + w - 1)
            p.box(u, y + 3, u + 1, y + rng.randrange(4, 7), 98)
        for i in range(h // 8):
            p.box(x + w - 3, y + 5 + i * 8, x + w - 1, y + 9 + i * 8, 65)
        for i in range(5):
            u = rng.randrange(x, x + w - 2)
            p.line(u, y - 1, u + 1, y - rng.randrange(2, 4), 100)

    def fir(x, y, h):
        p.box(x - 1, y - h + 1, x + 1, y, 64)
        for f, w in ((0.45, 0.27), (0.65, 0.22), (0.82, 0.18), (0.95, 0.12)):
            yy = y - round(h * f)
            w = max(1, round(h * w))
            p.poly([(x, yy - 4), (x - w, yy + 5), (x + w, yy + 5)], 96)
            p.poly([(x, yy - 4), (x - w, yy + 3), (x, yy + 2)], 98)
            p.line(x, yy - 4, x - w, yy + 3, 99)

    for x, y, w, h in (
        (135, 120, 30, 11),
        (155, 110, 28, 22),
        (174, 101, 82, 34),
        (227, 89, 35, 48),
    ):
        ledge(x, y, w, h, True)
    for x, y, h in ((163, 109, 15), (175, 101, 25), (235, 89, 18), (248, 89, 32), (226, 100, 24)):
        fir(x, y, h)
    # A stepped shrine with a pendant of sun amber, fluted cap and
    # glimmering diamond. The same silhouette appears in the world.
    p.box(184, 97, 217, 100, 88)
    p.line(184, 97, 217, 97, 94)
    for i in (187, 207):
        p.box(i, 70, i + 6, 96, 89)
        for j in range(6):
            p.box(i, 71 + j * 4, i + 4, 73 + j * 4, 91)
            p.line(i, 71 + j * 4, i, 73 + j * 4, 95)
            p.line(i + 1, 71 + j * 4, i + 4, 71 + j * 4, 92)
        p.box(i - 1, 91, i + 7, 96, 88)
        p.box(i, 92, i + 5, 95, 90)
        p.line(i - 1, 91, i + 7, 91, 78)
    p.box(184, 66, 216, 72, 88)
    p.box(184, 66, 216, 68, 93)
    p.line(183, 66, 217, 66, 80)
    p.box(190, 62, 210, 65, 89)
    p.line(189, 62, 211, 62, 78)
    for x0, y0 in ((196, 58), (200, 54), (204, 58)):
        p.box(x0 - 1, y0, x0 + 1, 61, 90)
        p.line(x0 - 1, y0, x0 - 1, 61, 95)
    p.box(196, 92, 204, 96, 91)
    p.line(195, 92, 205, 92, 79)
    p.poly([(200, 73), (206, 82), (200, 91), (194, 82)], 75)
    p.poly([(200, 75), (205, 82), (200, 89), (195, 82)], 241)
    p.poly([(200, 76), (200, 83), (196, 82)], 240)
    p.line(199, 81, 200, 79, 81)
    p.line(187, 82, 214, 82, 243)
    p.line(197, 82, 203, 82, 240)
    for j in range(36):
        x = rng.randrange(134, 256)
        y = rng.randrange(131, 143)
        p.line(x, y, x + rng.randrange(2, 13), y, 112 if j % 3 else 115)
    for i in range(3):
        x = 25 - i * 17
        ledge(x, 129 - i * 10, 23, 24)
        fir(x + 10, 128 - i * 10, 14 + i * 8)
    for x, y, w, h in (
        (-9, 138, 38, 65),
        (24, 152, 18, 55),
        (41, 162, 26, 60),
        (202, 161, 32, 58),
        (221, 144, 40, 67),
    ):
        ledge(x, y, w, h)
    for x, y, h in (
        (13, 137, 29),
        (26, 147, 19),
        (232, 144, 34),
        (214, 161, 22),
        (254, 145, 52),
        (57, 161, 14),
    ):
        fir(x, y, h)
    for _ in range(125):
        x = rng.randrange(256)
        ymin = 159 + round(min(1, min(x, 255 - x) / 68) * 60)
        if ymin < 222:
            p.box(x, ymin + rng.randrange(4), x + rng.randint(2, 8), 223, 64)
    for _ in range(52):
        x = rng.choice((rng.randrange(70), rng.randrange(197, 256)))
        y = rng.randrange(128, 210)
        p.dot(x, y, rng.randrange(240, 247))
    # Keep the navigation out of the sun path, even with three choices.
    p.box(66, 135, 179, 141, 201)
    p.box(70, 142, 178, 155, 204)
    for _ in range(33):
        xx, yy = rng.randint(62, 177), rng.randint(134, 155)
        p.line(xx, yy, xx + 8, yy, 203 if yy > 142 else 201)
    logo(p)
    return p, pal


def logo(p):
    rows = [LOGO[ch] for ch in "CAIRNLIGHT"]
    width = (sum(len(l[0]) + 1 for l in rows) - 1) * 3
    mask = Pixels(256, 64)
    x = (256 - width) // 2
    top = 22
    for glyph in rows:
        for j, row in enumerate(glyph):
            for i, c in enumerate(row):
                if c == "#":
                    mask.box(x + i * 3, top + j * 3, x + i * 3 + 2, top + j * 3 + 2, 1)
        x += (len(row) + 1) * 3
    for off in reversed(range(8)):
        for y in range(top, top + 27):
            for x, c in enumerate(mask.data[y]):
                if not c:
                    continue
                p.box(x - 2, y - 2 + off, x + 2, y + 2 + off, 64)
    for off in reversed(range(1, 7)):
        for y in range(top, top + 27):
            for x, c in enumerate(mask.data[y]):
                if c:
                    p.dot(x, y + off, 104 if off == 6 else 106 if mask.get(x - 1, y) else 108)
    for y in range(top, top + 27):
        for x, c in enumerate(mask.data[y]):
            if not c:
                continue
            color = [80, 80, 79, 79, 78, 77, 78][(y - top) // 4]
            if not mask.get(x, y - 1) or not mask.get(x - 1, y):
                color = 81
            elif not mask.get(x + 1, y) or not mask.get(x, y + 1):
                color = 75
            elif not mask.get(x, y + 2):
                color = 76
            p.dot(x, y, color)
    for x, y in ((34, 22), (171, 27), (230, 46), (128, 10)):
        p.line(x - 5, y, x + 5, y, 241)
        p.line(x, y - 5, x, y + 5, 241)
        p.ellipse(x, y, 1, 1, 240)
    for d in (-1, 1):
        p.line(128 + d * 10, 10, 128 + d * 36, 10, 78)
        p.dot(128 + d * 40, 10, 79)


def encode8(p):
    buf = bytearray(0xE000)
    for y, row in enumerate(p.data):
        for x, c in enumerate(row):
            base = ((y // 8) * 32 + x // 8) * 64 + (y % 8) * 2
            for i in range(8):
                buf[base + (i // 2) * 16 + i % 2] |= ((c >> i) & 1) << (7 - x % 8)
    return buf


def menu(row, save, confirm):
    p = Page()
    if confirm:
        p.center(17, "REPLACE SAVED ISLAND?", 1)
        p.center(20, "A   REPLACE", 0)
        p.center(22, "B   CANCEL ", 2)
    else:
        for j, option in enumerate(("CONTINUE", "NEW VOYAGE", "FREE BUILD")):
            if not save and j == 0:
                continue
            y = (17 if save else 16) + j * 2
            p.center(y, ("> " + option + " <") if j == row else option, 1 if j == row else 0)
        if row != 0:
            p.center(24, "< SEED 0000 >", 2)
            p.center(26, "A PLAY   X RANDOM" if row == 1 else "A OPEN COVE   Y CABIN", 0)
        else:
            p.center(24, "A OR START", 2)
    return b"".join((v | 0x2000).to_bytes(2, "little") for v in p.grid)


def arrival(message):
    p = Page()
    p.center(18, message, 1)
    p.center(21, "<---------------->", 2)
    p.center(24, "  SEED 0000  ", 2)
    return b"".join((v | 0x2000).to_bytes(2, "little") for v in p.grid)


def generate(data):
    p, pal = art()
    bank = bytearray(65536)
    bank[:0xE000] = encode8(p)
    for i in range(64):
        bank[0xE000 + i * 32 : 0xE020 + i * 32] = letter(chr(i + 32)).tile(0, 0)
    bank[0xE800:0xF000] = b"".join((i % 896).to_bytes(2, "little") for i in range(1024))
    bank[0xF000:0xF200] = palette(pal)
    for i in range(16):
        shimmer = []
        for j, c in enumerate(pal[240:]):
            k = (0.5 + 0.5 * cos((i + j * 3) * pi / 8)) ** 3
            shimmer.append(mix(c, (255, 255, 238), k * 0.6))
        bank[0xF200 + i * 32 : 0xF220 + i * 32] = palette(shimmer)
    data[35] = bank
    data[36] = b"".join(menu(i % 3, i >= 3, i == 6) for i in range(7))
    data[36] += arrival("CHARTING THE ISLAND") + arrival("RETURNING TO SHORE")
