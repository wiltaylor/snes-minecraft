"""Static Mode 1 pages. Runtime quantities and the chart are drawn on SNES."""

import textwrap

from content import DESCRIPTIONS, ITEMS, PACK, RECIPES, SPECIAL
from font import letter
from pixels import Pixels, colors, palette
from sprites import OBJECT_PAL, infinity, item_icon

PAPER, EARTH, GREEN, METAL, GOLD, SEA, QUIET, FOCUS = range(8)
# Ink, accent, rule, shadow and fill are separate indices so a menu can
# be selected by changing one palette field in the name table.
INKS = {
    PAPER: "101b32 101b32 fff5d6 24374d 3c5361 16283d 304257 6a8792 101b32",
    GOLD: "101b32 152437 ffcd67 ab6939 ebaa4d 243047 995a37 916047 101b32",
    SEA: "101b32 14253d 78ebcf 23626a 52ada7 163d4c 428889 87b6ba 101b32",
    QUIET: "101b32 152437 9eb6bf 25374b 3b566b 1c3044 42586a 638597 101b32",
    FOCUS: "101b32 db963e 18283e ffc963 ffee93 f6c357 e6a04a fff499 f6c357",
}
LINE = 96
BASE = 128
MAPBASE = 320
ALPH = "".join(chr(i) for i in range(32, 96))


def tiles():
    sheet = Pixels(128, 192)

    def put(i, p):
        sheet.paste(p, (i % 16) * 8, (i // 16) * 8)

    for i, ch in enumerate(ALPH):
        put(i, letter(ch, 2, 1))
    for i, c in enumerate([3, 4, 5, 7, 1, 6, 2]):
        p = Pixels(8, 8, c)
        put(64 + i, p)
    for i in range(16):
        p = Pixels(8, 8)
        for j in range(4):
            if i & (1 << j):
                p.box(4 * (j % 2), 4 * (j // 2), 4 * (j % 2) + 3, 4 * (j // 2) + 3, 4)
        put(72 + i, p)
    p = Pixels(8, 8)
    p.line(0, 3, 7, 3, 4)
    p.line(0, 4, 7, 4, 1)
    put(LINE, p)
    p = Pixels(8, 8)
    p.line(3, 0, 3, 7, 4)
    p.line(4, 0, 4, 7, 1)
    put(LINE + 1, p)
    for i in range(4):
        p = Pixels(8, 8)
        x = 7 * (i % 2)
        y = 7 * (i // 2)
        p.line(3, y, 3, 3, 4)
        p.line(x, 3, 3, 3, 4)
        p.box(2, 2, 4, 4, 2)
        put(LINE + 2 + i, p)
    put(108, infinity())
    # Marker pips for the island chart.
    for i in range(4):
        p = Pixels(8, 8, 5)
        p.box(2, 2, 5, 5, 2)
        if i == 1:
            p.line(0, 3, 7, 3, 2)
            p.line(3, 0, 3, 7, 2)
        put(104 + i, p)
    for item in range(len(ITEMS)):
        p, _ = item_icon(item, framed=False)
        for j in range(4):
            x, y = j % 2, j // 2
            t = Pixels(8, 8)
            t.paste(p, -8 * x, -8 * y)
            put(BASE + 4 * item + j, t)
    # Terrain atlas. A map cell is a 4 by 4 sample of the island.
    for i in range(16):
        p = Pixels(8, 8, 3)
        if i == 4:
            p.box(0, 0, 7, 7, 11)
            p.line(0, 2, 3, 2, 12)
            p.line(5, 6, 7, 6, 12)
        elif i in (5, 7):
            p.box(0, 0, 7, 7, 10)
            p.dot(4, 3, 9)
            p.dot(2, 6, 9)
        elif i in (8, 9, 10, 11, 12, 13, 14, 15):
            p.box(0, 0, 7, 7, 6 if i < 10 else 7)
            p.poly([(1, 6), (4, 1), (7, 6)], 5)
            p.line(3, 3, 4, 1, 2)
            p.dot(5, 3, 2)
        else:
            p.box(0, 0, 7, 7, 6)
            p.line(2, 3, 4, 3, 7)
            if i == 2:
                p.poly([(1, 6), (4, 1), (7, 6)], 4)
                p.line(4, 2, 6, 5, 5)
        put(MAPBASE + i, p)
    pals = []
    for i in range(8):
        if i in INKS:
            pal = colors(INKS[i])
            pals += pal + [pal[0]] * (16 - len(pal))
        else:
            pals += OBJECT_PAL[i]
    return sheet.chr(), palette(pals)


class Page:
    def __init__(self):
        self.grid = [0] * 1024

    def at(self, x, y, t, pal=PAPER):
        assert 0 <= x < 32 and 0 <= y < 28, (x, y, t)
        self.grid[y * 32 + x] = t + pal * 1024

    def say(self, x, y, s, pal=PAPER):
        assert len(s) + x <= 32, (x, y, s)
        for i, c in enumerate(s.upper()):
            self.at(x + i, y, ord(c) - 32, pal)

    def center(self, y, s, pal=PAPER, left=0, width=32):
        self.say(left + (width - len(s)) // 2, y, s, pal)

    def rule(self, y, left=1, right=30, pal=QUIET):
        for x in range(left, right + 1):
            self.at(x, y, LINE, pal)

    def box(self, x, y, w, h, pal=SEA):
        self.rule(y, x, x + w - 1, pal)
        self.rule(y + h - 1, x, x + w - 1, pal)
        for j in range(1, h - 1):
            self.at(x, y + j, LINE + 1, pal)
            self.at(x + w - 1, y + j, LINE + 1, pal)
        for i in range(4):
            self.at(x + (1 - i % 2) * (w - 1), y + (1 - i // 2) * (h - 1), LINE + 2 + i, pal)

    def wrap(self, x, y, s, w, pal=PAPER, spacing=1):
        for line in textwrap.wrap(s, w):
            self.say(x, y, line, pal)
            y += spacing
        return y

    def item(self, x, y, item):
        for i in range(4):
            self.at(x + i % 2, y + i // 2, BASE + item * 4 + i, item_icon(item)[1])

    def tabs(self, active):
        self.say(1, 1, "L", GOLD)
        self.say(30, 1, "R", GOLD)
        for i, (x, s) in enumerate(((3, "PACK"), (9, "CRAFT"), (16, "CHART"), (23, "NOTES"))):
            self.say(x, 1, s, GOLD if active == i else QUIET)
            if active == i:
                self.rule(2, x, x + len(s) - 1, GOLD)
        self.rule(24)

    def raw(self):
        return b"".join(i.to_bytes(2, "little") for i in self.grid)


def pack_page(n, locker=False):
    p = Page()
    if locker:
        p.center(1, "STORAGE LOCKER", GOLD)
        p.rule(2)
        p.rule(24)
    else:
        p.tabs(0)
    for i, item in enumerate(PACK):
        p.item(2 + 3 * (i % 6), 4 + 3 * (i // 6), item)
    p.box(19, 3, 13, 21)
    item = PACK[n]
    p.center(5, ITEMS[item].name, GOLD, 20, 11)
    p.center(7, "IN BAG  00", PAPER, 20, 11)
    if locker:
        p.center(9, "STORED  00", SEA, 20, 11)
        p.item(24, 12, item)
        p.rule(15, 20, 30)
        p.center(17, "TRANSFER", QUIET, 20, 11)
        p.center(20, "ALL", GOLD, 20, 11)
        p.center(26, "A PUT  Y TAKE  X MODE  B EXIT", SEA)
        return p.raw()
    for i, line in enumerate(textwrap.wrap(DESCRIPTIONS[item], 10)):
        p.center(10 + i, line, SEA, 20, 11)
    p.rule(14, 20, 30)
    p.center(16, "BELT  1", QUIET, 20, 11)
    p.item(24, 18, item)
    p.center(21, "A EQUIP", GOLD, 20, 11)
    p.center(26, "A EQUIP   X SLOT   B CLOSE", SEA)
    return p.raw()


def craft_page(n):
    p = Page()
    p.tabs(1)
    p.say(2, 3, ["SUPPLIES", "FOUNDRY", "FIELD KIT", "BUILDING", "DEVICES"][n // 6], SEA)
    p.say(14, 3, str(1 + n // 6) + "/5", QUIET)
    p.box(17, 4, 15, 15)
    for j in range(6):
        i = n // 6 * 6 + j
        r = RECIPES[i]
        pal = GOLD if n == i else PAPER
        if n == i:
            p.say(0, 5 + j * 2, ">", GOLD)
        icon = r.output if r.output < 64 else {64: 33, 65: 9, 66: 12, 67: 6, 68: 13}[r.output]
        p.item(1, 5 + j * 2, icon)
        name = ITEMS[r.output].name if r.output < 64 else SPECIAL[r.output]
        p.say(4, 5 + j * 2, "Ladder" if r.output == 28 else name, pal)
        if r.count > 1:
            p.say(14, 5 + j * 2, "+" + str(r.count), pal)
    r = RECIPES[n]
    p.center(5, ["BY HAND", "WORKBENCH", "KILN"][r.station], GOLD, 18, 13)
    p.say(19, 7, "HAVE / NEED", QUIET)
    for j, (item, cost) in enumerate(r.cost):
        p.say(19, 9 + j * 3, ITEMS[item].name)
        p.say(19, 10 + j * 3, "00 / " + str(cost), SEA)
    p.say(2, 18, "< PAGE >", QUIET)
    p.rule(19)
    p.wrap(2, 20, r.effect, 28)
    p.center(26, "A CRAFT   L/R TABS   B BACK", SEA)
    return p.raw()


def chart():
    p = Page()
    p.tabs(2)
    p.box(1, 4, 18, 18)
    p.say(3, 3, "ISLAND CHART", GOLD)
    p.say(20, 5, "BEACONS", GOLD)
    p.say(20, 7, "LIT  0/3")
    p.say(20, 9, "+ YOU", SEA)
    p.say(20, 11, "* UNLIT", GOLD)
    p.say(20, 13, "* LIT", SEA)
    p.say(20, 15, "^ CAMP")
    p.say(20, 17, "SEED", QUIET)
    p.say(20, 19, "0000")
    p.say(2, 22, "E 00   S 00   HEIGHT 00", QUIET)
    p.center(26, "NORTH IS UP   B CLOSE", SEA)
    return p.raw()


GUIDE = [
    (
        "On the tide",
        [
            "Wake three lost beacons. Fit a sun lens to each with A.",
            "Cedar grows to the left of the landing beach. Hold Y to gather its trunk.",
            "Craft boards and a bench. Place the bench and build a kiln for copper and glass.",
        ],
    ),
    (
        "Controls",
        [
            "Up / down    Walk",
            "Left / right Turn",
            "L / R        Look up / down",
            "Both         Level view",
            "B            Jump / climb",
            "Y            Mine / fend off",
            "A            Place / use",
            "X            Cycle belt",
            "Select       Field book",
            "Start        Pause / save",
        ],
    ),
    (
        "On the move",
        [
            "Tap X to cycle. Hold X and move to run or sidestep. Hold A to keep building.",
            "X and A build against a door or bench. X and Y equip the block in sight if available.",
            "L and R together level your view. A gold outline marks the block in reach.",
        ],
    ),
    (
        "The workshop",
        [
            "In PACK choose a material, X to pick a belt slot, then A to equip. B closes the book.",
            "In CRAFT use up and down for recipes. Left and right skip a page. A makes one batch.",
            "Work within three blocks of the right station. Aim at it and tap A for quick access.",
        ],
    ),
    (
        "Below the cove",
        [
            "Look west of the landing for the lamp. Steps below lead to a seam of amber.",
            "A copper pick breaks amber and basalt. A lens takes sea glass, sun amber and glow salt.",
            "Set rope ladders and hold B to climb. Recall returns you home for one glow salt.",
        ],
    ),
    (
        "Life outside",
        [
            "Sleep in a tent with A to set camp and skip the night. Dusk brings hungry gloomwings.",
            "Pick a bush for berries. Equip fruit and tap A to heal. Sow seeds in meadow or soil.",
            "Leave room for saplings to grow. Use lamps to light up dark stone.",
        ],
    ),
    (
        "Workshop devices",
        [
            "Use a locker to store items. A puts in a stack. Y takes one out. X swaps all or one.",
            "Fit a lift gate in a gap three blocks tall. Tap A on the overhead rail to shut it.",
            "Leap from a spring pad with B. Land on one to break a long fall.",
        ],
    ),
    (
        "Light and travel",
        [
            "A jumps to the next waystone. To return from on top, look at the sky and press A.",
            "A sun dial changes the sky. Place lamps to keep night creatures away.",
            "Feed a sunfinch a berry for glow salt. Hold Y to fend off gloomwings.",
        ],
    ),
    (
        "Under the tide",
        [
            "Hold X on water to dive. Use B to rise. Watch the bubbles for air.",
            "Search below the cove for lost cargo. Glow shells give salt, coral gives chalk.",
            "Equip sea glass and hold Y on a water block to scoop it for building.",
        ],
    ),
    (
        "Free build",
        [
            "Free Build gives unlimited blocks. A starts fresh. Y starts beside a cabin.",
            "Tap B twice to fly. B rises. Hold X to descend. Tap B twice again to land.",
            "In pause, X hides the display. Start brings it back.",
        ],
    ),
    (
        "Gilt circuits",
        [
            "Run gilt tiles from a spring pad to a lamp or a lift gate. Let their faces touch.",
            "Step on the pad or tap A on a tile. Each pulse switches the lamps and gates it reaches.",
            "Hold X with A to extend the line. A pulse visits up to 128 blocks, once each.",
        ],
    ),
]


def notes(n):
    p = Page()
    p.tabs(3)
    title, paras = GUIDE[n]
    heading = 3 if n == 1 else 4
    p.say(2, heading, title, GOLD)
    p.say(25, heading, f"{n + 1}/{len(GUIDE)}", QUIET)
    y = heading + 2
    for para in paras:
        if n == 1:
            p.say(2, y, para[:13], SEA)
            p.say(15, y, para[13:])
            y += 2
        else:
            y = p.wrap(2, y, para, 28, PAPER) + 2
    assert y <= 26, (n, y)
    p.center(26, "< PREV     NEXT >   B CLOSE", SEA)
    return p.raw()


def generate(data):
    tileset, pal = tiles()
    data[2][0xC000:0xF000] = tileset
    data[2][0xF000:0xF100] = pal
    for a, b, locker in ((32, 44, False), (45, 47, True)):
        pages = b"".join(pack_page(i, locker) for i in range(len(PACK)))
        data[a], data[b] = pages[:65536], pages[65536:]
    data[33] = b"".join(craft_page(i) for i in range(len(RECIPES)))
    data[34] = chart() + b"".join(notes(i) for i in range(len(GUIDE)))
    data[37] = b"".join(pause_page(i) for i in range(5)) + sunrise()


def pause_page(selection):
    p = Page()
    p.center(2, "C A I R N L I G H T", GOLD)
    p.center(4, "VOYAGE PAUSED", SEA)
    p.box(4, 6, 24, 13)
    for i, s in enumerate(("RESUME", "FIELD NOTES", "SAVE ISLAND", "SOUND", "SAVE AND TITLE")):
        y = 8 + i * 2
        if selection == i:
            p.say(6, y, ">", GOLD)
        p.say(8, y, s, GOLD if selection == i else PAPER)
    p.say(5, 20, "DAY 01     BEACONS 0/3", QUIET)
    p.say(5, 22, "PICK", QUIET)
    p.rule(24)
    p.center(26, "A CHOOSE   X HIDE HUD   B BACK", SEA)
    return p.raw()


def sunrise():
    p = Page()
    p.box(1, 1, 30, 26, GOLD)
    p.center(4, "*  *  *", GOLD)
    p.center(7, "THE ISLAND IS AWAKE", GOLD)
    p.center(10, "All three beacons shine.")
    p.center(12, "The gloomwings have fled.")
    p.center(15, "The wind lifts you now.", SEA)
    p.center(18, "Tap B twice to fly.")
    p.center(20, "B rises. Hold X to dive.")
    p.center(24, "A  KEEP EXPLORING", GOLD)
    return p.raw()
