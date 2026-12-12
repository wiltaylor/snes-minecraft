from island import banks as land_banks
from island import cottage
from tables import tables


def generate():
    bank = bytearray(65536)
    for y in range(14):
        for x in range(12):
            tile = y * 12 + x
            for page in range(2):
                bank[(y + 16 * page) * 128 + x] = tile + page * 88 if tile < 88 else tile + 88
    from materials import WORLD_PAL, color_tables
    from pixels import colors, palette

    bank[0x4000:0x4100] = palette(WORLD_PAL)
    from sprites import OBJECT_PAL, sheet

    obj, obj_pal, icons = sheet()
    from content import hud_data

    hud_data(bank)
    bank[0x4100:0x4200] = obj_pal
    bank[0x4200 : 0x4200 + len(icons)] = icons
    bank[0x8000:0xC000] = obj
    for n, metal in enumerate(
        (
            OBJECT_PAL[4][4:8],
            colors("8f3c36 ce6244 f09658 ffd787"),
            colors("af6b34 e59f2a ffcb43 fff5a4"),
        )
    ):
        hand = OBJECT_PAL[4].copy()
        hand[4:8] = metal
        bank[0x4D00 + n * 32 : 0x4D20 + n * 32] = palette(hand)
    for age in range(12):
        for j in range(4):
            direction = (1, -1)[j % 2]
            x = 124 + direction * (7 + round((age + 1) * (1.8 if j < 2 else 1.15)))
            y = 108 - round((3.6 if j < 2 else 2.1) * age - 0.24 * age * age)
            off = 0x4E00 + (12 - age) * 8 + j * 2
            bank[off : off + 2] = bytes([x, y + j % 2 * 3])
    off = 0x6800
    for (x, y, z), kind in cottage().items():
        address = (y * 64 + x) * 16 + z
        bank[off : off + 3] = bytes([address & 255, address >> 8, kind])
        off += 3
    bank[off : off + 2] = b"\xff\xff"
    assert off + 2 <= 0x8000
    data = {2: bank, **land_banks(), **tables(), **color_tables()}
    from sky import generate as sky

    sky(data)
    import menu

    menu.generate(data)
    import title

    title.generate(data)
    import sound

    sound.generate(data)
    return data
