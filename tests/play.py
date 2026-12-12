"""Shared gamepad driver for Snes9x libretro integration tests.

No writes to the emulated CPU or game memory. The helpers use the game's
actual camera, input and collision code. RAM reads provide assertions and
let the driver turn to face a coordinate without relying on wall time.
"""

import os
from math import atan2, hypot, pi
from pathlib import Path

from emulator import Emulator

EAST, SOUTH, WEST, NORTH = 0, 64, 128, 192
PLAY, PACK, CRAFT, CHART, NOTES, PAUSE, TITLE, WIN, LOCKER = range(9)


def voxel(x, y, z):
    return (y * 64 + x) * 16 + z


def unpack(addr):
    return ((addr >> 4) & 63, addr >> 10, addr & 15)


class Player:
    def __init__(self):
        self.emu = Emulator()
        self.run = self.emu.run
        self.w = self.emu.word
        self.sram = self.emu.sram
        if len(self.emu.ram) < 131072 or len(self.sram) < 131072:
            raise SystemExit("These tests require a Snes9x core exposing WRAM and cartridge RAM.")

    def tap(self, *keys):
        for key in keys:
            self.run(1, key)
            self.run(5)

    @property
    def pos(self):
        return tuple(self.w(a) / 256 for a in (0x20, 0x22, 0x36))

    @property
    def pitch(self):
        return ((self.w(0x28) + 32768) & 65535) - 32768

    @property
    def scene(self):
        return self.w(0xAA)

    @property
    def target(self):
        return self.w(0x76)

    def count(self, item):
        return self.w(0x200 + 2 * item)

    def info(self):
        return (
            f"frame={self.emu.frames} scene={self.scene} position={self.pos} "
            f"yaw={self.w(0x26)} pitch={self.pitch} target={self.target} "
            f"at={unpack(self.w(0x74))} health={self.w(0x8C)}"
        )

    def snapshot(self, name):
        self.run(30)
        directory = os.environ.get("CAPTURES")
        if directory:
            dest = Path(directory)
            dest.mkdir(exist_ok=True, parents=True)
            self.emu.screenshot(dest / (name + ".png"))

    def start(self, creative=False):
        self.run(50)
        assert self.scene == TITLE and self.w(0x106) == 0
        if creative:
            self.tap("down")
        self.tap("start")
        self.run(110)
        assert self.pos == (32.5, 32.5, 6) and self.w(0x8A) == int(creative), self.info()
        assert self.scene == PLAY and self.w(0x2E) == 1

    def resume(self):
        self.emu.core.retro_reset()
        self.run(80)
        assert self.scene == TITLE and self.w(0x106) == 1 and self.w(0x10A) == 0
        self.tap("start")
        self.run(120)
        assert self.scene == PLAY

    def face(self, yaw, pitch):
        turn = (yaw - self.w(0x26) + 128) % 256 - 128
        tilt = pitch - self.pitch
        self.run(abs(turn), "left" if turn < 0 else "right")
        self.run(abs(tilt), "r" if tilt < 0 else "l")
        self.run(3)
        assert self.w(0x26) == yaw % 256 and self.pitch == pitch, self.info()

    def walk(self, yaw, distance):
        self.face(yaw, 0)
        self.run(round(abs(distance) * 16), "up" if distance > 0 else "down")
        self.run(15)

    def travel(self, *, x=None, y=None):
        # Follow one cardinal line, jumping at one-block steps.
        assert (x is None) != (y is None)
        axis = 0x20 if y is None else 0x22
        goal = int((x if y is None else y) * 256)
        sign = 1 if self.w(axis) < goal else -1
        yaw = EAST if y is None else SOUTH
        self.face(yaw if sign > 0 else yaw + 128, 0)
        stuck = 0
        for _ in range(1200):
            before = self.w(axis)
            if sign * (goal - before) < 8:
                break
            jump = stuck and self.w(0x38) and not self.w(4) & 0x8000
            self.run(1, "up b" if jump else "up")
            stuck = stuck + 1 if self.w(axis) == before else 0
            assert stuck < 50, self.info()
        self.run(50)
        assert abs(self.w(axis) - goal) <= 12, self.info()

    def aim(self, x, y, z, top=True):
        px, py, _ = self.pos
        dx, dy = x + 0.5 - px, y + 0.5 - py
        yaw = round(128 * atan2(dy, dx) / pi) % 256
        pitch = round((z + (1 if top else 0.5) - self.w(0x24) / 256) * 56 / hypot(dx, dy))
        self.face(yaw, max(-96, min(pitch, 76)))
        assert self.w(0x74) == voxel(x, y, z) and self.target, self.info()

    def use(self, item):
        assert self.target == item, self.info()
        self.tap("a")
        self.run(15)

    def mine(self, item):
        assert self.target == item, self.info()
        addr = self.w(0x74)
        for _ in range(160):
            self.run(1, "y")
            if not self.sram[addr]:
                break
        self.run(12)
        assert not self.sram[addr], self.info()

    def craft(self, i, count=1):
        if self.scene == PLAY:
            self.tap("select", "r")
        assert self.scene == CRAFT
        delta = (i - self.w(0xB0) + 15) % 30 - 15
        while abs(delta) >= 4:
            self.tap("left" if delta < 0 else "right")
            delta += 6 if delta < 0 else -6
        self.tap(*(["up" if delta < 0 else "down"] * abs(delta)))
        assert self.w(0xB0) == i
        self.tap(*(["a"] * count))
        if i == 17:
            assert self.scene == PLAY
        else:
            assert self.w(0xC4) == 4, (i, self.w(0xC4), self.info())

    def choose(self, slot):
        assert self.scene in (PACK, LOCKER)
        delta = (slot - self.w(0xAE) + 18) % 36 - 18
        while abs(delta) >= 4:
            self.tap("up" if delta < 0 else "down")
            delta += 6 if delta < 0 else -6
        self.tap(*(["left" if delta < 0 else "right"] * abs(delta)))
        assert self.w(0xAE) == slot

    def equip(self, slot):
        self.tap("select")
        self.choose(slot)
        self.tap("a")
        assert self.scene == PLAY, self.info()
