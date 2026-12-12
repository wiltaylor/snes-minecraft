"""Check the cartridge and data formats without a host emulator."""

import sys
from pathlib import Path
from struct import unpack_from

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import menu
from content import ITEMS, MESSAGES, PACK, RECIPES, SPECIAL
from island import SHRINES


def verify():
    rom = (ROOT / "dist/cairnlight.sfc").read_bytes()
    assert len(rom) == 4 * 1024 * 1024
    assert rom[0x7FC0:0x7FD5].rstrip() == b"CAIRNLIGHT"
    assert rom[0x7FD5:0x7FDA] == bytes([0x23, 0x35, 12, 7, 1])
    complement, checksum = unpack_from("<HH", rom, 0x7FDC)
    assert checksum + complement == 65535 and checksum == sum(rom) & 65535
    reset = unpack_from("<H", rom, 0x7FFC)[0]
    assert 0x8000 <= reset < 0xFFB0
    assert rom[reset - 0x8000] == 0x78  # SEI
    assert unpack_from("<H", rom, 0x7FEA)[0] > reset  # native NMI vector
    assert len(PACK) == len(set(PACK)) == 36
    assert len(RECIPES) == 30
    # Item labels stop at 0x4780. The belt stores only carried material IDs.
    assert len(ITEMS) <= 56 and max(PACK) <= 40
    assert len(MESSAGES) <= 64 and max(map(len, MESSAGES)) <= 24
    for i, item in enumerate(ITEMS):
        assert 0 <= item.time <= 255 and len(item.name) <= 15
        if item.time:
            assert (i if item.drop < 0 else item.drop) in PACK or item.symbol == "CACHE"
        if i and i not in (32, 33, 34):
            for face in range(4):
                start = 0x60000 + 0x4000 * face + i * 256
                texels = rom[start : start + 256]
                assert any(texels) and (0 in texels) == (item.symbol == "GLASS"), (item.name, face)
    for recipe in RECIPES:
        assert recipe.output in PACK or recipe.output in SPECIAL
        assert 1 <= len(recipe.cost) <= 3
        assert len({i for i, n in recipe.cost}) == len(recipe.cost)
        assert all(i in PACK and 0 < n <= 99 for i, n in recipe.cost)
    for x, y in SHRINES:
        assert rom[0x70000 + (y * 64 + x) * 16 + 8] == 15
    # Two tilemaps share the trailing 80 tiles. No tile indices may wrap.
    for page in range(2):
        ids = [rom[0x20000 + (y + page * 16) * 128 + x] for y in range(14) for x in range(12)]
        assert ids[:88] == list(range(88 * page, 88 * (page + 1)))
        assert ids[88:] == list(range(176, 256))
    for i in range(len(PACK)):
        for locker, a, b in ((False, 32, 44), (True, 45, 47)):
            addr = (a if i < 32 else b) * 65536 + i % 32 * 2048
            assert rom[addr : addr + 2048] == menu.pack_page(i, locker)
    print(
        f"OK  4 MiB SA-1 ROM, checksum {checksum:04X}, {len(PACK)} pack slots, {len(RECIPES)} recipes"
    )


if __name__ == "__main__":
    verify()
