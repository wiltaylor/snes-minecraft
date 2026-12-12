"""Independent cartridge scenarios. Tests use a private libretro save directory."""

import unittest
from array import array

from play import (
    CRAFT,
    EAST,
    LOCKER,
    NORTH,
    NOTES,
    PAUSE,
    PLAY,
    SOUTH,
    TITLE,
    WEST,
    Player,
    voxel,
)


class Cartridge(unittest.TestCase):
    def setUp(self):
        self.p = Player()
        self.addCleanup(self.p.emu.close)

    def assert_terrain(self):
        """Every cached stack and light count must match the persisted voxels."""
        ram = bytes(self.p.sram)
        lights = [0] * 16384
        for i in range(4096):
            stack = ram[i * 16 : i * 16 + 16]
            self.assertEqual(stack[0], 14)
            self.assertLess(max(stack), 49)
            for addr, data in ((0x10000, stack), (0x16000, stack.replace(b"\x04", b"\0"))):
                base = data.find(0)
                if base < 0:
                    base = 16
                pane = data.find(19)
                if pane >= 0:
                    base = min(pane, base)
                expected = base << 10
                z = base
                while z < 16 and not data[z]:
                    z += 1
                if z < 16:
                    expected |= 0x8000 | z
                    while z < 16 and data[z]:
                        z += 1
                    expected |= z << 4
                    if 0 <= pane < z:
                        expected = base << 10 | 0x8200
                    elif any(data[z:]):
                        expected |= 0x200
                offset = addr + 2 * i
                self.assertEqual(
                    int.from_bytes(ram[offset : offset + 2], "little"), expected, (i, stack)
                )
            for z, kind in enumerate(stack):
                if kind not in (16, 20):
                    continue
                band = z // 4
                spill = band + (1 if z & 2 else -1)
                for dy in range(-3, 4):
                    for dx in range(-3, 4):
                        d2 = dx * dx + dy * dy
                        x, y = i % 64 + dx, i // 64 + dy
                        if x < 0 or x >= 64 or y < 0 or y >= 64 or d2 > 12:
                            continue
                        at = y * 64 + x
                        lights[4096 * band + at] += 2 if d2 <= 4 else 1
                        if d2 <= 4 and 0 <= spill < 4:
                            lights[4096 * spill + at] += 1
        self.assertEqual(ram[0x18000:0x1C000], bytes(lights))

    def test_lamp_placement(self):
        p = self.p
        p.start()
        self.assert_terrain()
        p.face(EAST, -35)
        p.tap("x", "x", "a")
        p.run(22)
        self.assertEqual(p.target, 20)
        self.assertEqual(p.count(20), 2)
        self.assert_terrain()
        p.resume()
        self.assert_terrain()
        p.mine(20)
        self.assertEqual(p.count(20), 3)
        self.assert_terrain()

    def test_movement_building_and_collision(self):
        p = self.p
        p.start()
        for key in ("right", "left"):
            p.run(23, key + " x")
            p.run(4)
            if key == "right":
                self.assertGreater(p.pos[1], 34)
        self.assertEqual((p.pos, p.w(0x26), p.w(0x86)), ((32.5, 32.5, 6), 0, 0))
        p.face(EAST, -19)
        p.run(75, "a")
        p.run(24)
        self.assertEqual(p.count(17), 7)
        self.assertTrue(all(p.sram[voxel(x, 32, 6)] == 17 for x in range(33, 37)))
        self.assertEqual(p.sram[voxel(32, 32, 6)], 0)
        p.run(36, "up")
        self.assertLess(p.pos[0], 32.81)
        self.assert_terrain()

    def test_sample_block(self):
        p = self.p
        p.start()
        p.face(EAST, -35)
        p.run(200)
        self.assertEqual(p.target, 1)
        p.snapshot("inspect")
        self.assertEqual(p.w(0x400 + 92 * 4 + 2), 0x30D9)  # Y in the mining hint
        # Empty stock and a staggered key release must not cut the turf.
        p.run(5, "x")
        p.run(20, "x y")
        p.run(12, "x")
        p.run(6)
        self.assertEqual((p.target, p.w(0x260), p.w(0x86), p.w(0x8E)), (1, 17, 0, 4))
        p.mine(1)
        self.assertEqual(p.count(1), 1)
        p.face(EAST, -63)
        self.assertEqual(p.target, 1)
        terrain = bytes(p.sram[:65536])
        p.run(2, "x y")
        p.run(24, "y")
        p.run(6)
        self.assertEqual(bytes(p.sram[:65536]), terrain)
        self.assertEqual((p.w(0x260), p.w(0x86), p.count(1)), (1, 0, 1))
        p.resume()
        self.assertEqual(p.w(0x260), 1)

    def test_sand_settles_after_reset_and_displaces_water(self):
        p = self.p
        p.start(creative=True)
        p.face(EAST, -35)
        p.tap("a")
        p.equip(5)
        p.aim(34, 32, 6)
        p.use(17)
        at = voxel(34, 32, 6)
        self.assertEqual(p.sram[at : at + 2], [17, 7])
        p.aim(34, 32, 6, False)
        p.run(1, "y")
        self.assertEqual(p.sram[at : at + 2], [0, 7])
        self.assertTrue(any(p.sram[0x1F510:0x1F590]))
        p.resume()
        self.assertEqual(p.sram[at : at + 2], [7, 0])
        self.assertFalse(any(p.sram[0x1F510:0x1F590]))
        self.assert_terrain()
        p.mine(7)
        p.face(EAST, -35)
        p.equip(11)
        p.tap("a")
        p.aim(34, 32, 6)
        p.equip(5)
        p.use(4)
        self.assertEqual(p.sram[at : at + 2], [7, 4])
        self.assert_terrain()

    def test_locker_and_crafting(self):
        p = self.p
        p.start()
        p.face(EAST, -35)
        p.tap("select", "r", "right", "a")
        self.assertEqual((p.scene, p.w(0xC4)), (CRAFT, 1))  # no kiln
        p.craft(27)
        p.tap("b", "a", "a")
        self.assertEqual(p.scene, LOCKER)
        p.choose(12)
        p.tap("a", "x", "y")
        self.assertEqual(p.count(17), 1)
        p.snapshot("locker")
        p.tap("b")
        p.run(22, "y")
        self.assertEqual(p.w(0x8E), 48)  # cannot mine nonempty storage
        p.resume()
        self.assertEqual(p.count(17), 1)
        p.tap("a")
        p.choose(12)
        p.tap("y", "b")
        self.assertEqual(p.count(17), 7)
        p.mine(38)
        self.assertEqual(p.count(38), 1)
        self.assertFalse(any(p.sram[0x1E400:0x1F400]))

    def test_station_at_floor_and_flight_ceiling(self):
        p = self.p
        p.start(creative=True)
        p.walk(NORTH, 2)
        p.walk(WEST, 8)
        p.aim(23, 30, 2, False)
        p.use(27)
        p.aim(23, 30, 1)
        p.equip(19)
        p.use(12)
        p.tap("start", "down", "a", "l", "l")
        self.assertEqual((p.scene, p.w(0xC6)), (CRAFT, 1))
        p.craft(17)
        p.tap("b", "b")
        p.run(150, "b")
        p.walk(NORTH, 2)
        p.walk(WEST, 8)
        p.tap("select")
        self.assertGreaterEqual(p.pos[2], 16)
        self.assertEqual(p.w(0xC6), 0)

    def test_gate_checks_both_panels(self):
        p = self.p
        p.start(creative=True)
        p.face(EAST, -35)
        p.equip(30)
        p.tap("a")
        at = voxel(34, 32, 6)
        self.assertEqual(p.sram[at : at + 3], [35, 41, 42])
        p.tap("a")
        self.assertEqual(p.sram[at : at + 3], [0, 0, 43])
        self.assert_terrain()
        p.equip(12)
        p.tap("a")
        p.face(EAST, 24)
        p.use(43)
        self.assertEqual(p.w(0x8E), 45)
        self.assertEqual(p.sram[at : at + 3], [17, 0, 43])
        p.face(EAST, -35)
        p.mine(17)
        p.face(EAST, 24)
        p.use(43)
        self.assertEqual(p.sram[at : at + 3], [35, 41, 42])
        p.mine(42)
        self.assertEqual(p.sram[at : at + 3], [0, 0, 0])
        self.assert_terrain()

    def test_gilt_loop_pad_gate_and_lamp(self):
        p = self.p
        p.start(creative=True)
        loop = [(35, 32), (35, 31), (34, 32), (34, 31)]
        for x, y, slot in [(36, 32, 30), *((x, y, 17) for x, y in loop), (33, 32, 31)]:
            p.equip(slot)
            p.aim(x, y, 5)
            p.tap("x a")
        p.equip(18)
        p.aim(34, 31, 6)
        p.tap("x a")
        gate, lamp = voxel(36, 32, 6), voxel(34, 31, 7)

        def check(pulsed):
            tile, bulb, door = (48, 47, [0, 0, 43]) if pulsed else (30, 20, [35, 41, 42])
            self.assertEqual(p.sram[gate : gate + 3], door)
            self.assertEqual(p.sram[lamp], bulb)
            self.assertTrue(all(p.sram[voxel(x, y, 6)] == tile for x, y in loop))
            self.assert_terrain()

        check(False)
        p.aim(34, 32, 6)
        p.run(1, "a")
        p.run(2)
        self.assertTrue(p.sram[0x1F602] < p.sram[0x1F604])
        # Mid-pulse reset. Both branches reach the same tile, once.
        p.resume()
        check(True)
        p.face(EAST, 0)
        p.run(16, "up b")
        p.run(40)
        self.assertEqual(p.w(0x1C4), voxel(33, 32, 6))
        check(False)
        # Continuing on the pad must not count as stepping on it again.
        p.resume()
        check(False)
        p.aim(34, 31, 7, False)
        p.use(20)
        self.assertEqual(p.sram[lamp], 47)
        self.assert_terrain()
        p.mine(47)
        self.assert_terrain()

    def test_window_transparency_and_collision(self):
        p = self.p
        p.start(creative=True)
        p.face(EAST, -35)
        p.equip(14)
        p.tap("a")
        p.face(EAST, 0)
        p.tap("start", "x")

        def view():
            p.run(45)
            self.assertEqual(p.w(0x2E), 1)
            # Center of the full-resolution picture in Mode 7 tile order.
            return bytes(
                p.sram[0x12000 + (x // 8 * 12 + y // 8) * 64 + (x % 8) * 8 + y % 8]
                for x in range(38, 74)
                for y in range(30, 66)
            )

        before = view()
        p.aim(34, 32, 6)
        p.use(19)
        p.face(EAST, 0)
        after = view()
        p.snapshot("window")
        visible = sum(a == b for a, b in zip(before, after)) / len(before)
        self.assertTrue(0.60 < visible < 0.9, visible)
        self.assert_terrain()
        p.run(45, "up")
        self.assertLess(p.pos[0], 33.81)
        p.run(20, "down")
        p.aim(34, 32, 6, False)
        p.mine(19)
        self.assert_terrain()
        p.face(EAST, 0)
        p.mine(19)
        self.assert_terrain()

    def test_waystones_and_dial(self):
        p = self.p
        p.start(creative=True)
        p.face(EAST, -35)
        p.equip(34)
        p.tap("a")
        for t in (0xB800, 0x0800, 0x4000, 0x7800):
            p.tap("a")
            self.assertEqual(p.w(0xA4) & 0xF800, t)
        p.mine(39)
        p.equip(35)
        p.tap("a")
        p.mine(40)
        p.equip(32)
        p.tap("a", "a")
        self.assertEqual(p.w(0x8E), 51)
        p.face(SOUTH, -35)
        p.tap("a", "a")
        self.assertEqual(p.pos, (34.5, 32.5, 7))
        p.resume()
        p.face(EAST, 70)
        self.assertEqual(p.target, 0)
        p.tap("a")
        self.assertEqual(p.pos, (32.5, 34.5, 7))

    def test_flight_and_spring(self):
        p = self.p
        p.start(creative=True)
        p.face(EAST, -35)
        p.equip(31)
        p.tap("a")
        p.run(32, "up b")
        p.run(28)
        self.assertEqual(p.pos, (34.5, 32.5, 7))
        p.run(28, "b")
        self.assertGreater(p.pos[2], 11)
        p.run(45)
        p.tap("b", "b")
        p.run(140, "b")
        self.assertEqual(p.w(0xD8), 1)
        self.assertGreaterEqual(p.pos[2], 16)
        p.face(SOUTH, -96)
        p.run(40)
        self.assertEqual(p.w(0x2E), 1)
        p.run(40, "x")
        self.assertLess(p.pos[2], 14)
        p.tap("b", "b")
        self.assertFalse(p.w(0xD8))

    def test_sound_and_notes(self):
        p = self.p
        p.emu.collect_audio = True
        p.start()
        self.assertGreater(max(array("h", p.emu.audio)), 200)
        p.tap("start", "down", "down", "down", "a")
        self.assertEqual((p.scene, p.w(0x116)), (PAUSE, 1))
        p.run(90)
        p.emu.audio.clear()
        p.run(20)
        self.assertLess(max(map(abs, array("h", p.emu.audio))), 18)
        p.tap("a")
        p.run(60)
        p.emu.audio.clear()
        p.tap("b", "b")
        p.run(30)
        self.assertLess(max(map(abs, array("h", p.emu.audio))), 18)
        p.tap("select", "l")
        for i in range(11):
            self.assertEqual((p.scene, p.w(0xB2)), (NOTES, i))
            p.snapshot(f"notes-{i}")
            p.tap("right")
        self.assertEqual(p.w(0xB2), 0)
        p.tap("b")
        self.assertEqual(p.scene, PLAY)

    def test_seed_and_confirmation(self):
        p = self.p
        p.start()
        first = bytes(p.sram[:65536])
        p.tap("start", "up", "a")
        p.run(70)
        self.assertEqual(p.scene, TITLE)
        p.tap("down", "right", "a")
        self.assertTrue(p.w(0x10E))
        p.tap("b")
        self.assertFalse(p.w(0x10E))
        self.assertEqual(bytes(p.sram[:65536]), first)
        p.tap("a", "a")
        p.run(120)
        self.assertNotEqual(bytes(p.sram[:65536]), first)
        self.assertEqual(p.w(0x10C), 0x5CA8)
        self.assert_terrain()

        # The low four bits of the seed select a coastline mask.
        worlds = {first, bytes(p.sram[:65536])}
        for i in range(2, 16):
            with self.subTest(seed=hex(0x5CA7 + i)):
                p.tap("start", "up", "a")
                p.run(70)
                self.assertEqual(p.scene, TITLE)
                p.tap("down", "right", "a", "a")
                p.run(125)
                self.assertEqual(p.w(0x10C), 0x5CA7 + i)
                self.assertEqual(p.pos, (32.5, 32.5, 6))
                self.assert_terrain()
                worlds.add(bytes(p.sram[:65536]))
        self.assertEqual(len(worlds), 16)

    def test_alternate_save_record(self):
        p = self.p
        p.start()
        p.run(300)
        previous = (p.w(0x100) - 1) & 65535
        # Simulate interruption of a profile write in this private test copy.
        p.sram[0x1E000 + p.w(0x102) + 10] ^= 1
        p.emu.core.retro_reset()
        p.run(75)
        self.assertEqual(p.scene, TITLE)
        self.assertEqual(p.w(0x100), previous)
        self.assertTrue(p.w(0x106))

    def test_diving_and_salvage(self):
        p = self.p
        p.start()
        p.travel(x=38.5)
        p.travel(y=37.5)
        p.run(64, "up")
        p.run(10)
        self.assertTrue(p.w(0x3A))
        p.run(70, "x")
        p.face(EAST, -14)
        self.assertEqual(p.pos, (38.5, 39.5, 3))
        self.assertTrue(p.w(0x1AC))
        self.assertLess(p.w(0x1AA), 900)
        p.snapshot("reef")
        p.use(27)
        self.assertEqual(p.count(8), 2)
        self.assertEqual(p.sram[voxel(42, 39, 3)], 4)
        self.assert_terrain()
        p.resume()
        self.assertEqual(p.pos, (38.5, 39.5, 3))
        self.assertTrue(p.w(0x1AC))
        p.run(p.w(0x1AA) + 22)
        self.assertEqual(p.w(0x8C), 8)
        p.run(48, "b")
        p.run(40)
        self.assertEqual(p.pos[2], 5)
        self.assertEqual(p.w(0x1AA), 900)
        self.assertFalse(p.w(0x1AC))

    def test_respawn_above_a_built_over_camp(self):
        p = self.p
        p.start()
        p.walk(WEST, 2)
        for z, item in ((5, 1), (6, 17)):
            p.aim(32, 32, z)
            p.use(item)
        self.assertEqual(p.count(17), 10)
        p.travel(y=34.5)
        p.travel(x=33.5)
        p.travel(y=36.5)
        p.travel(x=38.5)
        p.travel(y=37.5)
        p.run(64, "up")
        p.run(70, "x")
        self.assertTrue(p.w(0x1AC))
        p.run(1250)
        self.assertEqual(p.pos, (32.5, 32.5, 8))
        self.assertFalse(p.w(0x1AC))
        self.assertEqual((p.w(0x8C), p.count(17)), (10, 10))
        p.resume()
        self.assertEqual(p.pos, (32.5, 32.5, 8))
        self.assert_terrain()

    def test_harvesting_and_healing(self):
        p = self.p
        p.start()
        p.aim(34, 29, 6, top=False)
        p.use(10)
        self.assertEqual(p.count(32), 5)
        self.assertEqual(p.target, 25)
        p.mine(25)
        self.assertEqual(p.count(25), 1)
        self.assertFalse(any(p.emu.ram[0x1200:0x1300]))
        p.equip(27)
        p.tap("a")
        self.assertEqual(p.count(32), 5)  # no fruit lost at full health
        self.assertEqual(p.w(0x8E), 61)

    def test_garden_and_night(self):
        p = self.p
        p.start()
        p.face(EAST, -35)
        p.equip(24)
        p.tap("a")
        p.craft(13)
        p.tap("b")
        p.face(SOUTH, -35)
        p.tap("a")
        self.assertEqual(p.target, 25)
        p.run(2500)
        self.assertEqual(p.target, 10)
        p.use(10)
        self.assertEqual(p.count(32), 4)
        p.run(1900)
        tree = voxel(34, 32, 6)
        self.assertEqual(p.sram[tree : tree + 6], [5, 5, 5, 6, 6, 6])
        self.assert_terrain()
        p.face(128, -35)
        p.equip(21)
        p.tap("a")
        self.assertEqual(p.target, 23)
        p.run(7900)
        self.assertTrue(p.w(0x162))
        p.run(460)
        self.assertLess(p.w(0x8C), 10)
        p.use(23)
        self.assertEqual(p.w(0x8C), 10)
        self.assertFalse(p.w(0x162))
        self.assertEqual(p.w(0xA4) & 0xF800, 0x5000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
