"""Sky panorama and scanline colour scripts for the island clock."""

from math import atan, cos, pi, sin
from random import Random

from materials import WORLD_PAL
from pixels import Pixels, bgr15, colors, mix, palette
from tables import words

# Keys are times in a 32-step day. Each is zenith, upper sky, horizon,
# sunlit cloud, shadowed cloud, two ridge colours and the far sea.
SKIES = {
    0: "111436 192553 454977 646695 33365f 323f62 27335b 233c69",
    5: "20234f 373572 935588 ab87b5 574884 5a507b 383864 473e73",
    7: "544e8e af7faf ffbb8b ffe3b3 e29396 b78d9c 776184 8e7991",
    9: "477fcb 88c9ed f8eab9 fff3cf c4dced 97b8cf 74a6be 72cbd2",
    12: "357dce 6cbdea c2f0ef fffef2 b5dced 91bfdb 6da7c9 5bc3cd",
    18: "3274cb 68bdea beeaf2 fffdf0 c6e1f2 96bcdc 75a5cb 62bed3",
    21: "435aa6 9d9adb ffd29f ffefc3 f6989a c499a9 8c7fa2 8eaec1",
    23: "443578 965780 ff875d ffd690 c26a77 965f84 654674 884e71",
    25: "242051 433c7c 904c7f b17eaa 53457c 634676 443766 4d4978",
    28: "141938 202a5d 434978 63669a 343863 373d69 2b345e 263b68",
    32: "111436 192553 454977 646695 33365f 323f62 27335b 233c69",
}


def interpolate(phase):
    a = max(k for k in SKIES if k <= phase)
    b = min(k for k in SKIES if k > phase)
    return [mix(x, y, (phase - a) / (b - a)) for x, y in zip(colors(SKIES[a]), colors(SKIES[b]))]


def light(c, sun, warm):
    r, g, b = c
    cool = (r * 0.27 + 7, g * 0.36 + 9, b * 0.53 + 22)
    result = mix(cool, c, sun)
    return mix(result, (min(255, r * 1.15 + 12), g * 0.75, b * 0.67), warm)


def times():
    bank = bytearray(65536)
    for i in range(32):
        base = 2048 * i
        zenith, mid, horizon, high, low, hills, cliff, sea = interpolate(i)
        sun = min(1, max(0, (i - 5) / 4), max(0, (26 - i) / 5))
        warm = max(0, 1 - min(abs(i - 7), abs(i - 23)) / 3) * 0.6
        p = []
        for j, c in enumerate(WORLD_PAL):
            lit = light(c, sun, warm)
            if j // 8 == 8 and j % 8 < 3:
                lit = c
            if j >= 112:
                lit = mix(lit, hills, 0.3)
            p.append(lit)
        bank[base : base + 256] = palette(p)
        # CGRAM 208..223 belongs exclusively to the panorama.
        sky_colors = [
            high,
            high,
            mix(high, low, 0.35),
            mix(high, low, 0.65),
            low,
            mix(mid, low, 0.47),
            mix(hills, horizon, 0.45),
            hills,
            mix(hills, cliff, 0.6),
            cliff,
            sea,
            mix(sea, high, 0.5),
            mix(sea, high, 0.22),
            mix(sea, cliff, 0.35),
            mix(mid, (255, 255, 255), 1 - sun),
            mix(zenith, (255, 255, 225), 1 - sun),
        ]
        bank[base + 256 : base + 288] = palette(sky_colors)
        out = base + 512
        for y in range(-320, 384, 4):
            if y >= 0:
                c = sea
            elif y >= -80:
                c = mix(mid, horizon, (y + 80) / 80)
            else:
                c = mix(zenith, mid, max(0, (y + 230) / 150))
            # HDMA mode 3 writes two $2121 bytes, then a BGR15 pair.
            bank[out : out + 5] = bytes([4, 0, 0]) + bgr15(c)
            out += 5
        # Reflections on the tide use the tail of this time-of-day bank.
        # The base colour stays put as glints travel along the wavelets.
        assert out < base + 1536
        for frame in range(16):
            wave = p[48:56]
            for j, t, a, b, strength in (
                (1, 0, 2, 0, 0.8),
                (2, 3, 2, 1, 0.45),
                (4, 9, 4, 2, 0.55),
            ):
                glint = (0.5 + 0.5 * cos((frame - t) * pi / 8)) ** 2
                wave[j] = mix(p[48 + a], p[48 + b], glint * strength)
            address = base + 1536 + 16 * frame
            bank[address : address + 16] = palette(wave)
    return bank


def backdrop():
    rng = Random(2357)
    p = Pixels(512, 256)

    def cloud(x, y, w, h):
        q = Pixels(w, h)
        for _ in range(14):
            xx = rng.randint(4, w - 4)
            r = max(
                1, round((0.6 + 0.4 * rng.random()) * (1 - abs(xx - w * 0.5) / w * 1.8) * (h - 2))
            )
            q.ellipse(xx, h - 3, r + 1, r, 209)
            q.ellipse(xx, h - 1, r + 1, r - 1, 210)
        q.box(3, h - 4, w - 5, h - 2, 210)
        q.line(4, h - 1, w - 5, h - 1, 212)
        q.line(0, h - 2, w, h - 2, 211)
        q.line(1, h - 3, w - 4, h - 3, 209)
        for dx in (x, x - 512):
            p.paste(q, dx, y)
            p.line(dx + 4, y + h + 2, dx + 11, y + h + 2, 211)

    for x, y, w, h in (
        (5, 98, 25, 8),
        (20, 81, 32, 10),
        (467, 77, 32, 13),
        (438, 104, 45, 11),
        (421, 81, 19, 6),
        (58, 102, 42, 9),
    ):
        cloud(x, y, w, h)
    for i in range(8):
        x = 100 + i * 44 - 1
        cloud(x, 76 + rng.randint(-5, 8), rng.randint(23, 40), rng.randint(7, 14))
        cloud(
            x + rng.randrange(10), 105 + rng.randint(-4, 4), rng.randint(14, 35), rng.randint(5, 10)
        )
    for x in range(0, 512, 38):
        cloud(x, rng.randrange(42, 54), rng.randrange(18, 32), rng.randrange(6, 13))
    for _ in range(290):
        x, y = rng.randrange(512), rng.randrange(110)
        if not p.get(x, y):
            p.dot(x, y, 222 if y >= 75 else 223)
    # Silhouettes of other islands in the mist across the channel.
    for x in range(512):
        a = x * pi * 2 / 512
        h = round(4 + 4 * sin(a * 9) + 2 * sin(a * 21) + 1.3 * cos(a * 53) + rng.uniform(-0.4, 0.4))
        h = max(0, h)
        p.box(x, 128 - h, x, 127, 214)
        if h > 3:
            p.box(x, 131 - h, x, 127, 215)
        h2 = round(2.6 * sin(15 * a) + 2 * sin(5 * a) + 1.8 * cos(a * 35))
        if h2 > 0:
            p.box(x, 128 - h2, x, 127, 217)
            p.dot(x, 128 - h2, 216)
            if x % 4 == 0:
                p.line(x, 127 - h2, x, 125 - h2, 216)
        p.box(x, 128, x, 255, 218)
        if x % 7 < 4:
            p.dot(x, 128, 219)
    for _ in range(100):
        x, y = rng.randrange(512), rng.randrange(129, 142)
        p.line(x, y, x + rng.randrange(1, 7), y, 220)
    return bytes(p.get(x, y) for x in range(512) for y in range(256))


def generate(data):
    data[25] = times()
    seabed = below_surface()
    data[56], data[57] = seabed[:65536], seabed[65536:]
    data[58] = underwater_colors()
    horizon = backdrop()
    data[26], data[27] = horizon[:65536], horizon[65536:]
    data[5][0x1800:0x18E0] = words(round(atan((x - 55.5) / 56) * 256 / pi) for x in range(112))
    data[5][0x1900:0x1B00] = words(
        512 + (52 - round((x if x < 128 else x - 256) * 0.64)) * 5 for x in range(256)
    )


def below_surface():
    """Soft light shafts, ripples and silt over a blue-green water column."""
    rng = Random(9471)
    p = Pixels(512, 256)
    for y in range(256):
        for x in range(512):
            a = x * 2 * pi / 512
            glint = sin(a * 19 + y * 0.029) + sin(a * 44 - y * 0.012) * 0.6 + sin(a * 8 + y * 0.009)
            shaft = round(max(0, glint * 0.7) * (1 - min(1, y / 220)))
            color = max(0, min(15, round(3 + y / 18) - shaft))
            p.dot(x, y, 208 + color)
    for i in range(1150):
        x, y = rng.randrange(512), rng.randrange(110)
        p.line(x, y, x + rng.randint(1, 8), y, 208 + rng.randrange(5))
    for i in range(970):
        x, y = rng.randrange(512), rng.randrange(256)
        p.dot(x, y, max(208, p.get(x, y) - 3))
    for i in range(36):
        x, y = rng.randrange(512), rng.randrange(96, 158)
        p.ellipse(x, y, 3, 1, 219)
        p.dot(x - 4, y, 219)
        p.dot(x - 5, y - 1, 219)
        p.dot(x - 5, y + 1, 219)
    return bytes(p.get(x, y) for x in range(512) for y in range(256))


def underwater_colors():
    water = colors(
        "cefff5 a4f9f0 87ece8 62dede 50d0d6 3fc0ca 34b2c0 2da4b7 2395a9 20869f 1c7794 1c698a 1c5a80 204f73 204463 203357"
    )
    pal = [mix((r * 0.8, g, b * 1.05), (10, 128, 140), 0.38) for r, g, b in WORLD_PAL]
    pal[64:67] = WORLD_PAL[64:67]
    return palette(pal + water)
