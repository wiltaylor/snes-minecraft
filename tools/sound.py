"""Synthesize original BRR instruments, effects, and three short scores.

DSP packets are lists of (register,value) pairs ending in $ff. The small
resident SPC program accepts their addresses from the main CPU.
"""

from math import ceil, exp, log2, pi, sin
from pathlib import Path
from random import Random
from struct import pack_into

START = 0x200
DIRECTORY = 0x300


def driver():
    code = bytearray()

    def mov(dst, imm):
        code.extend((0x8F, imm, dst))  # MOV dp,#imm

    def dsp(reg, value):
        mov(0xF2, reg)
        mov(0xF3, value)

    code.append(0x20)  # CLRP
    mov(0xF1, 0)
    dsp(0x6C, 0x60)  # silent while setting up
    dsp(0x5C, 0xFF)  # key off
    for reg in (0x2D, 0x3D, 0x4D, 0x2C, 0x3C, 0x0D, 0x7D):
        dsp(reg, 0)
    dsp(0x5D, DIRECTORY >> 8)
    dsp(0x0C, 95)
    dsp(0x1C, 95)
    dsp(0x5C, 0)
    dsp(0x6C, 0x20)  # echo writes off
    code.extend((0xE4, 0xF4, 0xC4, 2, 0xC4, 0xF4))  # remember and echo token
    mov(0xF5, 0x43)
    mov(0xF6, 0x4C)
    poll = len(code)
    code.extend((0xE4, 0xF4, 0x64, 2, 0xF0, 0xFA))  # MOV A,F4 / CMP A,2 / BEQ poll
    code.extend((0xC4, 2, 0xBA, 0xF5, 0xDA, 0, 0x8D, 0))  # token, MOVW pointer, Y=0
    event = len(code)
    code.extend((0xF7, 0, 0x68, 0xFF, 0xF0, 10))  # MOV A,[0]+Y / end?
    code.extend((0xC4, 0xF2, 0xFC))  # DSP register, INC Y
    code.extend((0xF7, 0, 0xC4, 0xF3, 0xFC))  # DSP data, INC Y
    code.extend((0x2F, (event - len(code) - 2) & 255))  # BRA event
    code.extend((0xE4, 2, 0xC4, 0xF4))  # acknowledge
    code.extend((0x2F, (poll - len(code) - 2) & 255))
    assert len(code) < 256
    return code


def brr(wave, loop=False):
    # Independent filter-0 blocks work at arbitrary pitch and loop points.
    raw = bytearray()
    assert len(wave) % 16 == 0
    for start in range(0, len(wave), 16):
        source = wave[start : start + 16]
        shift = max(0, min(12, ceil(log2(max(1, max(map(abs, source)) * 3000)))))
        n = [max(-8, min(7, round(x * 21000 / (1 << shift)))) & 15 for x in source]
        end = start + 16 == len(wave)
        raw.append((shift << 4) | (3 if loop and end else int(end)))
        raw.extend(n[i] * 16 + n[i + 1] for i in range(0, 16, 2))
    return raw


def instruments():
    for harmonics in (
        (0.92, 0.05, 0.08),
        (0.75, 0.24, 0.12, 0.05),
        (0.60, 0.23, 0.11, 0.02, 0.09),
        (0.72, 0, 0.22, 0, 0.06),
    ):
        yield brr(
            [
                sum(a * sin(2 * pi * t * (j + 1) / 64) for j, a in enumerate(harmonics))
                for t in range(64)
            ],
            True,
        )
    rng = Random(86)
    for mode in range(6):
        wave = []
        low = 0
        for t in range([512, 720, 480, 800, 944, 784][mode]):
            n = rng.uniform(-1, 1)
            low = 0.74 * low + 0.26 * n
            if mode == 0:  # stone chips
                v = (n * 0.7 + sin(t * 1.55) * 0.36) * exp(-t / 92)
            if mode == 1:  # wood knock
                v = (sin(t * 0.31) * 0.65 + sin(t * 0.45) * 0.20 + low) * exp(-t / 137)
            if mode == 2:  # soft earth
                v = (low * 1.8 + n * 0.17) * exp(-t / 134)
            if mode == 3:  # leap
                v = sin(t * (0.093 + 0.00019 * t)) * 0.70 * sin(t * pi / 800) ** 2
            if mode == 4:  # landing / hurt
                v = (low + sin(t * (0.22 - 0.000109 * t)) * 0.73) * exp(-t / 240)
            if mode == 5:  # splash
                v = (low * 1.6 + 0.3 * n) * sin(t * pi / 784) ** 1.5
            wave.append(v)
        yield brr(wave)


def note(channel, sample, pitch, volume, pan=0, adsr=(0x8E, 0xF1)):
    base = channel * 16
    regs = (volume - pan, volume + pan, pitch & 255, pitch >> 8, sample, *adsr, 0x7F)
    return bytes(v for j, n in enumerate(regs) for v in (base + j, n))


def tone(ch, sample, midi, volume, pan=0, rate=0xF1):
    pitch = round(4096 * 440 * 2 ** ((midi - 69) / 12) / 500)
    return note(ch, sample, pitch, volume, pan, (0x8D if sample == 0 else 0x8F, rate))


def sound_effects():
    # IDs are consumed by the named constants in src/audio.s.
    yield b""
    yield tone(7, 1, 76, 46, 0, 0xF9)  # UI
    yield tone(7, 2, 81, 48, 0, 0xF7)  # choice
    for sample, pitch, vol in [
        (4, 1730, 69),
        (5, 1490, 64),
        (6, 1760, 78),
        (7, 1340, 47),
        (8, 1280, 68),
        (9, 1550, 47),
        (5, 910, 63),
        (6, 970, 37),
    ]:
        yield note(7, sample, pitch, vol, 0, (0, 0))
    yield tone(7, 1, 86, 49, 0, 0xF5) + tone(6, 2, 79, 33, 4, 0xF4)
    yield tone(7, 2, 76, 52, 0, 0xF4) + tone(6, 1, 71, 42, -5, 0xF3)
    yield tone(7, 1, 74, 54, 0, 0xEF) + tone(6, 1, 81, 47, 9, 0xEF) + tone(5, 1, 90, 38, -9, 0xEF)
    yield tone(7, 3, 43, 40, 0, 0xF6)
    yield tone(7, 2, 67, 36, 0, 0xF5)
    yield note(7, 8, 2100, 55, 0, (0, 0))
    yield bytes((0x5C, 0xFF))  # mute
    yield bytes((0x5C, 0x00))  # release


# D major / B minor. A bar holds sixteen sixteenth notes. Melody values
# are semitone offsets from middle C. -1 is a rest.
CHORDS = {
    "D": (38, 57, 62, 66, 69),
    "A": (33, 57, 61, 64, 71),
    "B": (35, 54, 59, 62, 66),
    "G": (31, 55, 59, 62, 69),
    "E": (40, 55, 59, 64, 66),
    "F": (42, 57, 61, 66, 69),
    "C": (36, 55, 60, 64, 67),
}
THEMES = [
    (
        "DGBAEGBADGFAEGAD",
        [
            (9, 14, 16, 18, 21, -1, 18, 16),
            (14, -1, 11, 9, 7, 9, 11, -1),
            (6, 11, 14, 18, 16, 14, 11, -1),
            (9, -1, 4, 6, 9, 11, 13, -1),
            (4, 7, 11, 14, 16, -1, 14, 11),
            (7, 11, 14, 19, 18, 14, 11, -1),
            (11, 14, 18, 21, 23, -1, 21, 18),
            (16, -1, 13, -1, 9, -1, -1, -1),
            (18, 16, 14, 9, 6, 9, 14, -1),
            (19, 18, 14, 11, 7, 11, 16, -1),
            (21, 18, 16, 13, 9, 13, 16, 18),
            (16, -1, 13, 9, 4, 9, 11, 13),
            (14, 11, 7, 4, -1, 7, 11, 14),
            (19, -1, 16, 14, 11, 9, 7, -1),
            (9, 13, 16, 21, 16, 13, 11, 9),
            (14, -1, -1, -1, -1, -1, -1, -1),
        ],
    ),
    (
        "DGBAGDAEBGDAEAGD",
        [
            (6, -1, 9, -1, 14, -1, 16, -1),
            (11, -1, -1, -1, 9, 7, -1, -1),
            (6, -1, 2, 6, 9, -1, 11, -1),
            (4, -1, -1, -1, -1, -1, -1, -1),
            (7, -1, 11, -1, 14, 11, 9, -1),
            (6, -1, -1, -1, 2, -1, 4, -1),
            (9, -1, 4, -1, 1, 4, 9, -1),
            (11, -1, -1, -1, -1, -1, -1, -1),
            (-1, 6, -1, 9, -1, 14, 11, -1),
            (-1, 7, 11, -1, 9, 7, -1, -1),
            (2, -1, 6, -1, 9, 14, 18, -1),
            (16, -1, 13, -1, 9, -1, 4, -1),
            (7, -1, 4, -1, -1, 7, 11, -1),
            (9, 4, 9, -1, 13, -1, 16, -1),
            (14, -1, 11, -1, 7, -1, 9, -1),
            (6, -1, 2, -1, -1, -1, -1, -1),
        ],
    ),
    (
        "BGEFBGDA",
        [
            (11, -1, -1, -1, 6, -1, -1, -1),
            (7, -1, 11, -1, -1, -1, -1, -1),
            (4, -1, -1, -1, 11, -1, 14, -1),
            (13, -1, -1, -1, -1, -1, -1, -1),
            (6, -1, 9, -1, 11, -1, -1, -1),
            (14, -1, -1, -1, 11, -1, 7, -1),
            (6, -1, -1, -1, 2, -1, -1, -1),
            (4, -1, -1, -1, -1, -1, -1, -1),
        ],
    ),
]


def score(theme):
    chords, melodies = THEMES[theme]
    for bar, (chord, phrase) in enumerate(zip(chords, melodies)):
        bass, *tones = CHORDS[chord]
        for beat in range(16):
            step = b""
            if beat in (0, 8):
                step += tone(0, 0, bass + (12 if beat else 0), 31 if not theme else 23, -1, 0xEF)
            if beat % 2 == 0 and (theme == 0 or beat % 4 == 0):
                n = tones[(0, 2, 1, 3, 2, 1, 0, 2)[beat // 2]]
                step += tone(
                    1 + beat // 2 % 2, 1, n, 22 if not theme else 16, 6 if beat % 4 else -6, 0xF1
                )
            if beat % 2 == 0:
                melody = phrase[beat // 2]
                if melody >= 0:
                    step += tone(
                        3 + beat // 2 % 2,
                        2 if not theme else 1,
                        60 + melody,
                        (33, 24, 21)[theme],
                        2,
                        0xF1 if theme != 2 else 0xEE,
                    )
            if beat == 0 and bar % 2 == 0:
                step += tone(5, 3, tones[1], 11, -4, 0xED)
            yield step


def generate(data):
    ram = bytearray(0x340)
    c = driver()
    ram[START : START + len(c)] = c
    for i, sample in enumerate(instruments()):
        pack_into("<HH", ram, DIRECTORY + i * 4, len(ram), len(ram))
        ram.extend(sample)
    packets = {b"": 0}

    def store(seq):
        if seq not in packets:
            mask = 0
            for i in range(0, len(seq), 2):
                if seq[i] & 15 == 0:
                    mask |= 1 << (seq[i] >> 4)
            packets[seq] = len(ram)
            ram.extend(seq)
            if mask:
                ram.extend((0x4C, mask))
            ram.append(0xFF)
        return packets[seq]

    rom = bytearray(65536)
    for i, s in enumerate(sound_effects()):
        pack_into("<H", rom, 2 * i, store(s))
    for i in range(3):
        seq = list(score(i))
        for j, s in enumerate(seq):
            pack_into("<H", rom, 0x400 + i * 0x400 + j * 2, store(s))
        pack_into("<H", rom, 0x400 + i * 0x400 + len(seq) * 2, 0xFFFF)
    size = ((len(ram) - START + 255) // 256) * 256
    assert size < 0xF000
    Path("build/audio.inc").write_text(f"APU_SIZE = {size}\n")
    data[38] = rom
    data[39] = ram[START:].ljust(size, b"\x00")
