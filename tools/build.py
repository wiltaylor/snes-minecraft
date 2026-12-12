"""Build Cairnlight with cc65. All data needed at run time lives in the ROM."""

import os
import shutil
import subprocess
from pathlib import Path
from struct import pack_into

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
ROM = ROOT / "dist/cairnlight.sfc"
SIZE = 4 << 20


def compile_rom():
    subprocess.run(
        [
            "ca65",
            "--cpu",
            "65816",
            "-g",
            "-I",
            "src",
            "-I",
            "build",
            "--bin-include-dir",
            "build",
            "src/main.s",
            "-o",
            "build/cairnlight.o",
            "-l",
            "build/cairnlight.lst",
        ],
        check=True,
    )
    subprocess.run(
        [
            "ld65",
            "-C",
            "src/cart.cfg",
            "build/cairnlight.o",
            "-o",
            "build/code.bin",
            "-m",
            "build/cairnlight.map",
            "-Ln",
            "build/cairnlight.lbl",
        ],
        check=True,
    )


def main():
    os.chdir(ROOT)
    for binary in ("ca65", "ld65"):
        if not shutil.which(binary):
            raise SystemExit(f"Missing {binary}. Install cc65 to build the cartridge.")
    BUILD.mkdir(exist_ok=True)
    ROM.parent.mkdir(exist_ok=True)
    import assets
    import content

    content.emit(BUILD / "items.inc")
    content.recipes_file(BUILD / "recipes.inc")
    banks = assets.generate()
    compile_rom()
    data = (BUILD / "code.bin").read_bytes()
    assert len(data) % 65536 == 0
    image = bytearray(data.ljust(SIZE, b"\xff"))
    used = set(range(len(data) // 65536))
    for bank, blob in banks.items():
        assert bank not in used and len(blob) <= 65536 and bank * 65536 < SIZE
        used.add(bank)
        image[bank * 65536 : bank * 65536 + len(blob)] = blob
    assert len(image) == SIZE
    pack_into("<HH", image, 0x7FDC, 65535, 0)
    checksum = sum(image) & 0xFFFF
    pack_into("<HH", image, 0x7FDC, 65535 - checksum, checksum)
    # A failed build leaves the previous playable cartridge intact.
    temporary = BUILD / "cartridge.tmp"
    temporary.write_bytes(image)
    temporary.replace(ROM)
    print(f"{ROM.relative_to(ROOT)}  {len(image) // 1024} KiB  checksum {checksum:04X}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from error
