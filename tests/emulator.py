"""Small headless libretro frontend for frame-accurate cartridge tests."""

import ctypes as c
import os
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
BUTTONS = ("B", "Y", "SELECT", "START", "UP", "DOWN", "LEFT", "RIGHT", "A", "X", "L", "R")
void = c.c_void_p
uint = c.c_uint
size = c.c_size_t


class Game(c.Structure):
    _fields_ = [("path", c.c_char_p), ("data", void), ("size", size), ("meta", c.c_char_p)]


class Emulator:
    def __init__(self, core=None, rom=ROOT / "dist/cairnlight.sfc"):
        test_dir = ROOT / "build/test"
        test_dir.mkdir(parents=True, exist_ok=True)
        core = core or os.environ.get("SNES_CORE", test_dir / "snes9x_libretro.so")
        try:
            self.core = c.CDLL(str(core))
        except OSError as error:
            raise SystemExit(
                f"{error}\nSet SNES_CORE to the path of a Snes9x libretro core."
            ) from error
        # Never load or replace the player's emulator save in a test.
        self.save_dir = TemporaryDirectory(dir=test_dir)
        self.path = os.fsencode(self.save_dir.name)
        self.core.retro_load_game.argtypes = [c.POINTER(Game)]
        self.core.retro_get_memory_size.argtypes = [uint]
        self.core.retro_get_memory_data.argtypes = [uint]
        self.core.retro_load_game.restype = c.c_bool
        self.core.retro_get_memory_size.restype = size
        self.core.retro_get_memory_data.restype = void
        self.callbacks = []
        self.buttons = self.frames = self.format = 0
        self.video = None
        self.audio = bytearray()
        self.collect_audio = False

        def bind(name, ret, *args):
            def wrap(func):
                cb = c.CFUNCTYPE(ret, *args)(func)
                self.callbacks.append(cb)
                getattr(self.core, "retro_set_" + name)(cb)
                return func

            return wrap

        @bind("environment", c.c_bool, uint, void)
        def environment(cmd, ptr):
            if cmd in (9, 30, 31):  # save and system directories
                c.cast(ptr, c.POINTER(c.c_char_p))[0] = self.path
                return True
            if cmd == 10:
                self.format = c.c_int.from_address(ptr).value
                return True
            if cmd == 3:
                c.c_bool.from_address(ptr).value = False
                return True
            if cmd == 15:  # use core defaults
                c.cast(ptr, c.POINTER(c.c_char_p))[1] = None
                return False
            return False

        @bind("video_refresh", None, void, uint, uint, size)
        def video(ptr, w, h, pitch):
            if ptr:
                self.video = (c.string_at(ptr, h * pitch), w, h, pitch)

        @bind("audio_sample", None, c.c_int16, c.c_int16)
        def audio_sample(l, r):
            if self.collect_audio:
                self.audio += struct.pack("<hh", l, r)

        @bind("audio_sample_batch", size, void, size)
        def audio_batch(data, count):
            if self.collect_audio:
                self.audio.extend(c.string_at(data, 4 * count))
            return count

        @bind("input_poll", None)
        def poll():
            pass

        @bind("input_state", c.c_int16, uint, uint, uint, uint)
        def state(port, device, index, button):
            if port == 0 and device == 1:
                return self.buttons if button == 256 else (self.buttons >> button) & 1
            return 0

        self.core.retro_init()
        self.blob = rom.read_bytes()
        private_rom = Path(self.save_dir.name) / rom.name
        private_rom.write_bytes(self.blob)
        self.game = Game(
            os.fsencode(private_rom), c.cast(c.c_char_p(self.blob), void), len(self.blob), None
        )
        assert self.core.retro_load_game(c.byref(self.game)), "core did not accept ROM"
        self.sram = self.get_memory(0)
        self.ram = self.get_memory(2)
        self.vram = self.get_memory(3)

    def get_memory(self, kind):
        n = self.core.retro_get_memory_size(kind)
        ptr = self.core.retro_get_memory_data(kind)
        if n and ptr:
            return (c.c_uint8 * n).from_address(ptr)
        return b""

    def run(self, count, buttons=""):
        self.buttons = sum(1 << BUTTONS.index(b) for b in set(buttons.upper().split()))
        for _ in range(count):
            self.core.retro_run()
            self.frames += 1

    def word(self, address):
        return self.ram[address] + 256 * self.ram[address + 1]

    def screenshot(self, path, scale=2):
        from PIL import Image

        data, w, h, pitch = self.video
        raw = {0: "BGR;15", 2: "BGR;16", 1: "BGRX"}[self.format]
        im = Image.frombytes("RGB", (w, h), data, "raw", raw, pitch, 1)
        im.resize((w * scale, h * scale), Image.Resampling.NEAREST).save(path)

    def close(self):
        self.core.retro_unload_game()
        self.core.retro_deinit()
        self.save_dir.cleanup()


if __name__ == "__main__":
    emu = Emulator()
    print("sram/wram/vram", len(emu.sram), len(emu.ram), len(emu.vram))
    for arg in sys.argv[1:] or ["90"]:
        n, _, buttons = arg.partition(":")
        emu.run(int(n), buttons.replace("+", " "))
        print(emu.frames, bytes(emu.ram[:64]).hex(" ", 2), "video", emu.video[1:], emu.format)
        emu.screenshot(f"build/test/frame{emu.frames}.png")
    emu.close()
