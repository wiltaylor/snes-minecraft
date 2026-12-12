"""Five-wide capital alphabet for the field guide, cartridge menus and HUD."""

from pixels import Pixels

# Five low bits of each hex pair are a row, top first.
ALPHABET = {
    "A": "0e11111f111111",
    "B": "1e11111e11111e",
    "C": "0f10101010100f",
    "D": "1e11111111111e",
    "E": "1f10101e10101f",
    "F": "1f10101e101010",
    "G": "0f10101311110e",
    "H": "1111111f111111",
    "I": "0e04040404040e",
    "J": "0702020212120c",
    "K": "11121418141211",
    "L": "1010101010101f",
    "M": "111b1515111111",
    "N": "11191513111111",
    "O": "0e11111111110e",
    "P": "1e11111e101010",
    "Q": "0e11111115120d",
    "R": "1e11111e141211",
    "S": "0f10100e01011e",
    "T": "1f040404040404",
    "U": "1111111111110e",
    "V": "111111110a0a04",
    "W": "11111115151b11",
    "X": "11110a040a1111",
    "Y": "11110a04040404",
    "Z": "1f01020408101f",
    "0": "0e11111315110e",
    "1": "040c040404040e",
    "2": "0e11010204081f",
    "3": "1e01010601011e",
    "4": "02060a121f0202",
    "5": "1f10101e01011e",
    "6": "0e10101e11110e",
    "7": "1f010204080808",
    "8": "0e11110e11110e",
    "9": "0e11110f01010e",
    ".": "00000000000c0c",
    ",": "00000000060604",
    "!": "04040404040004",
    "?": "0e110102040004",
    "-": "0000000e000000",
    "/": "01010204081010",
    "+": "0004041f040400",
    "'": "04040800000000",
    ":": "00040400040400",
    " ": "00000000000000",
    "<": "02040810080402",
    ">": "08040201020408",
    "=": "00001f001f0000",
    "*": "00150e1f0e1500",
    "(": "02040808080402",
    ")": "08040202020408",
    "#": "0a0a1f0a1f0a0a",
    "%": "18190102040b03",
    "^": "040a1111000000",
    "_": "0000000000001f",
}


def letter(symbol, ink=2, shadow=1, compact=False):
    p = Pixels(8, 8)
    bits = bytes.fromhex(ALPHABET.get(symbol.upper(), ALPHABET[" "]))
    if compact:
        bits = bits[0:2] + bits[3:]
    for y, row in enumerate(bits):
        for x in range(5):
            if row & (16 >> x):
                p.dot(x + 1, y + int(compact), ink)
    if shadow:
        if compact:
            p.outline(shadow)
        else:
            for y in reversed(range(7)):
                for x in range(7):
                    if p.get(x, y) == ink and not p.get(x + 1, y + 1):
                        p.dot(x + 1, y + 1, shadow)
    return p


def text(p, x, y, s, c, shadow=0, scale=1, compact=False):
    for ch in s:
        p.paste(letter(ch, c, shadow, compact), x, y, scale)
        x += 6 * scale
