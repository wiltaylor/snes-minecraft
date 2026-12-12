"""Build the whole Free Build example from scratch with controller input."""

import sys
from pathlib import Path

from play import PLAY, TITLE, Player, unpack, voxel

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from content import PACK
from island import cottage


def build(p):
    blocks = cottage()

    def fly(x=None, y=None):
        for i, coord in enumerate((x, y)):
            if coord is None:
                continue
            delta = round((coord - p.pos[i]) * 16)
            if not delta:
                continue
            yaw = 64 * i
            if abs((p.w(0x26) - yaw + 128) % 256 - 128) > 64:
                yaw += 128
                delta = -delta
            p.face(yaw, p.pitch)
            p.run(abs(delta), "up" if delta > 0 else "down")
            p.run(4)
            assert p.pos[i] == coord, p.info()

    def height(z):
        # Flight moves 24/256 of a block per tick. Stay slightly above a
        # completed course to clear it while moving to the next position.
        n = round((z + 0.07 - p.pos[2]) * 256 / 24)
        if n > 0:
            if p.w(0xDA):
                p.run(18)
            p.run(n, "b")
        elif n < 0:
            p.run(8 - n, "x")
        p.run(4)
        assert p.w(0xD8) and 0 < p.pos[2] - z < 0.15, p.info()

    def place(x, y, z, side=False):
        item = blocks[x, y, z]
        if p.w(0x260) != item:
            p.equip(PACK.index(item))
        if side:
            p.aim(x, y + 1, z, top=False)
        else:
            p.aim(x, y, z - 1)
        assert p.w(0x7A) == voxel(x, y, z), (x, y, z, unpack(p.w(0x7A)), p.info())
        p.tap("x a")  # build against interactive faces without using them
        assert p.sram[voxel(x, y, z)] == item, p.info()

    p.start(creative=True)
    p.tap("b", "b")
    height(13)
    fly(43.5, 38.5)
    height(5)
    order = (41, 42, 45, 44, 43)
    for z in range(5, 12):
        if z > 5:
            height(z)
            fly(y=38.5)
        for y in range(39, 34, -1):
            fly(y=y - 0.5)
            for x in order:
                if (x, y, z) not in blocks:
                    continue
                if (x, y) == (43, 35) and 6 <= z <= 8:
                    continue  # the retractable gate installs as one unit
                span = z == 9 and 41 < x < 45 and 35 < y < 39
                place(x, y, z, side=span)
        if z == 5:
            fly(y=33.5)
            for x in order:
                place(x, 34, 5)
            fly(x=39.5)
            for x in range(43, 39, -1):
                place(x, 33, 5)
            height(6)
            fly(x=43.5)
            place(41, 34, 6)
            place(45, 34, 6)
        if z == 8:
            height(6)
            place(43, 35, 6)
    assert all(p.sram[voxel(*xyz)] == kind for xyz, kind in blocks.items())
    built = bytes(p.sram[:65536])

    # Check the title shortcut, the overwrite prompt, and the exact same
    # terrain produced by the in-game starter cottage.
    p.tap("start", "up", "a")
    p.run(70)
    assert p.scene == TITLE
    p.tap("up", "y")
    assert p.w(0x10E) and bytes(p.sram[:65536]) == built
    p.tap("a")
    p.run(115)
    assert p.scene == PLAY and p.w(0x8A)
    assert bytes(p.sram[:65536]) == built
    p.tap("start", "x")
    p.run(60)
    assert p.w(0x1A4) == 1
    p.snapshot("cottage")
    p.tap("start", "b")
    assert p.w(0x1A4) == 0
    p.aim(41, 34, 6, top=False)
    p.mine(20)
    p.resume()
    assert p.sram[voxel(41, 34, 6)] == 0
    print(f"OK  Built the {len(blocks)}-block cottage from scratch and verified the title shortcut")


if __name__ == "__main__":
    player = Player()
    try:
        build(player)
    finally:
        player.emu.close()
