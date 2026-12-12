"""Small indexed-pixel drawing primitives and SNES character encoding."""

from math import ceil, floor
from struct import pack


def colors(hexes):
    return [tuple(bytes.fromhex(s)) for s in hexes.split()]


def bgr15(c):
    r, g, b = (max(0, min(31, round(x / 8))) for x in c)
    return pack("<H", r | g << 5 | b << 10)


def palette(entries):
    return b"".join(map(bgr15, entries))


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def nearest(c, pal, first=1):
    return min(range(first, len(pal)), key=lambda i: sum((x - y) ** 2 for x, y in zip(c, pal[i])))


class Pixels:
    def __init__(self, width, height, fill=0):
        self.w = width
        self.h = height
        self.data = [bytearray([fill] * width) for _ in range(height)]

    def get(self, x, y):
        return self.data[y][x] if 0 <= x < self.w and 0 <= y < self.h else 0

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.data[y][x] = c

    def box(self, x0, y0, x1, y1, c):
        lo, hi = max(0, x0), min(self.w, x1 + 1)
        if hi > lo:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.data[y][lo:hi] = bytes([c]) * (hi - lo)

    def line(self, x, y, u, v, c):
        dx, dy = u - x, v - y
        steps = max(1, abs(dx), abs(dy))
        for i in range(steps + 1):
            self.dot(x + round(dx * i / steps), y + round(dy * i / steps), c)

    def poly(self, points, color):
        for y in range(min(p[1] for p in points), max(p[1] for p in points) + 1):
            ends = []
            for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
                if min(ay, by) <= y < max(ay, by):
                    ends.append(ax + (y - ay) * (bx - ax) / (by - ay))
            ends.sort()
            for a, b in zip(ends[::2], ends[1::2]):
                self.box(ceil(a), y, floor(b), y, color)
        for a, b in zip(points, points[1:] + points[:1]):
            self.line(*a, *b, color)

    def ellipse(self, x, y, rx, ry, c):
        for j in range(-ry, ry + 1):
            d = round(rx * (1 - (j / max(1, ry)) ** 2) ** 0.5)
            self.box(x - d, y + j, x + d, y + j, c)

    def paste(self, other, x, y, scale=1, opaque=False):
        for j, row in enumerate(other.data):
            for i, c in enumerate(row):
                if c or opaque:
                    self.box(
                        x + i * scale,
                        y + j * scale,
                        x + (i + 1) * scale - 1,
                        y + (j + 1) * scale - 1,
                        c,
                    )

    def outline(self, c=1):
        edge = set()
        for y, row in enumerate(self.data):
            for x, v in enumerate(row):
                if v:
                    for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                        if not self.get(x + a, y + b):
                            edge.add((x + a, y + b))
        for x, y in edge:
            self.dot(x, y, c)

    def tile(self, col, row):
        raw = bytearray(32)
        for y in range(8):
            for x in range(8):
                c = self.get(col * 8 + x, row * 8 + y)
                for bit in range(4):
                    raw[16 * (bit // 2) + y * 2 + (bit & 1)] |= ((c >> bit) & 1) << (7 - x)
        return raw

    def chr(self):
        return b"".join(
            self.tile(col, row) for row in range(self.h // 8) for col in range(self.w // 8)
        )
