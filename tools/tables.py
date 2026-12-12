"""Fixed-point projection tables. No host floating point at game runtime."""

import sys
from array import array
from math import cos, floor, pi, sin

WIDTH, HEIGHT, FOCAL = 112, 96, 56


def words(values):
    result = array("H", (v & 0xFFFF for v in values))
    if sys.byteorder == "big":
        result.byteswap()
    return result.tobytes()


def direction(angle):
    return cos(angle * pi / 128), sin(angle * pi / 128)


def vectors():
    vx, vy = [], []
    for j in range(256):
        ux, uy = direction(j)
        for x in range(-64, 64):
            slope = (x + 0.5) / FOCAL
            vx.append(round(256 * (ux - slope * uy)))
            vy.append(round(256 * (uy + slope * ux)))
    return {3: words(vx), 4: words(vy)}


def projection(base=16, start=8):
    # Two fractional camera heights per bank. The 65816 can add a cell's
    # cached height directly to the eye offset and quantized ray distance.
    for pair in range(8):
        data = []
        for half in (0, 1):
            eye = base + (pair * 2 + half) / 16
            for z in range(32):
                for d in range(512):
                    y = (eye - z) * FOCAL * 32 / max(d, 0.125)
                    data.append(max(-255, min(255, floor(y + 0.5))))
        yield start + pair, words(data)


def floor_depths():
    for part in range(3):
        data = []
        for delta in range(128 * part, 128 * (part + 1)):
            for row in range(256):
                d = delta / 16 * FOCAL / (row + 0.5)
                data.append(min(32767, round(d * 256)))
        yield (16, 17, 46)[part], words(data)


def tables():
    banks = vectors()
    banks.update(projection())
    # The highest towers can lift a camera past the first table.
    banks.update(projection(22, 48))
    banks.update(floor_depths())
    bank = bytearray(65536)
    for off, seq in (
        (0, [round(256 * direction(i)[0]) for i in range(256)]),
        (512, [round(256 * direction(i)[1]) for i in range(256)]),
        (1024, [min(32767, round(65536 / max(1, i))) for i in range(512)]),
        (2048, [(i // 8) * 12 * 64 + (i % 8) * 8 for i in range(112)]),
        (4096, [round(4096 / FOCAL * i / 32) for i in range(512)]),
        (5120, [round((i if i < 128 else i - 256) * 128 / FOCAL) for i in range(256)]),
        (
            5632,
            [
                round(5.5 * 128 / (1 + ((i if i < 128 else i - 256) / FOCAL) ** 2) ** 0.5)
                for i in range(256)
            ],
        ),
    ):
        bank[off : off + len(seq) * 2] = words(seq)
    bank[0x1B00:0x1D00] = words(112 + round((i if i < 128 else i - 256) * 2.56) for i in range(256))
    banks[40] = bytes(
        round(direction(a)[0] * (u if u < 128 else u - 256)) & 255
        for a in range(256)
        for u in range(256)
    )
    banks[5] = bank
    return banks
