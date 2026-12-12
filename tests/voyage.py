"""Play the default island through the end screen using only the joypad."""

from play import CHART, EAST, NORTH, WEST, WIN, Player, voxel


def voyage(p):
    p.start()
    p.snapshot("landing")
    p.walk(EAST, 3)
    p.aim(36, 33, 5)
    p.use(27)  # lost cargo
    p.aim(37, 33, 4)
    p.mine(7)
    p.walk(EAST, 3)
    for x, z in ((39, 4), (40, 4), (40, 3)):
        p.aim(x, 32, z)
        p.mine(7)
    assert p.count(7) == 4

    # Follow the stairs into the chamber and set up both stations.
    p.walk(EAST, -6)
    p.walk(NORTH, 2)
    p.walk(WEST, 8)
    p.aim(23, 30, 2, False)
    p.snapshot("cargo")
    p.use(27)
    assert p.pos == (24.5, 30.5, 2)
    for recipe, x, y in ((1, 23, 30), (2, 23, 29)):
        p.craft(recipe)
        p.tap("b")
        p.aim(x, y, 1)
        p.use(12)
    p.craft(6, 3)
    p.craft(7)
    assert p.w(0x88) == 1
    p.craft(8, 2)
    p.tap("b")
    for x, y in ((24, 28), (26, 29), (26, 30), (25, 30), (25, 31), (24, 31)):
        p.aim(x, y, 1)
        p.mine(9)
    assert p.count(9) == 6
    p.craft(9, 3)
    assert p.count(34) == 3
    p.snapshot("workshop")
    p.craft(17)  # recall
    assert p.pos == (32.5, 32.5, 6)

    def restore(x, y, n):
        p.aim(x, y, 8, False)
        if n == 1:
            p.snapshot("beacon")
        p.use(15)
        assert p.sram[voxel(x, y, 8)] == 16
        assert p.w(0xD4) == n and p.count(34) == 3 - n
        p.snapshot("beacon-" + str(n))

    p.walk(EAST, 6)
    restore(42, 31, 1)
    p.travel(x=32.5)
    p.travel(y=23.5)
    p.travel(x=13.5)
    p.travel(y=17.5)
    restore(13, 14, 2)
    p.travel(x=11.5)
    p.travel(y=23.5)
    p.travel(x=32.5)
    p.travel(y=51.5)
    p.travel(x=24.5)
    restore(21, 51, 3)
    assert p.scene == WIN

    # Keep playing in the restored world, then save and reload in flight.
    p.tap("a")
    p.run(100)
    p.tap("b", "b")
    p.run(36, "b")
    p.snapshot("flight")
    assert p.w(0xD8) == 1 and p.pos[2] > 9
    p.tap("start", "down", "down", "a")
    p.run(40)
    pos = p.pos
    world = bytes(p.sram[:65536])
    inventory = bytes(p.emu.ram[0x200:0x26C])
    p.resume()
    assert p.w(0xD8) == 1 and p.w(0xD4) == 3 and pos == p.pos
    assert bytes(p.sram[:65536]) == world
    assert bytes(p.emu.ram[0x200:0x26C]) == inventory
    p.tap("select", "r", "r")
    assert p.scene == CHART
    p.snapshot("chart")
    print(f"OK  Voyage completed, flight unlocked, SRAM restored in {p.emu.frames} frames")


if __name__ == "__main__":
    player = Player()
    try:
        voyage(player)
    finally:
        player.emu.close()
