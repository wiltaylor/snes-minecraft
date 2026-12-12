set shell := ["bash", "-eu", "-o", "pipefail", "-c"]

# Assemble the cartridge.
default: build

# Create the self-contained .sfc file.
build:
    @python3 tools/build.py

# Launch in Mesen or another installed SNES emulator.
run:
    @bash tools/run.sh

# Check the ROM header, banks and content without an emulator.
verify: build
    @python3 tests/verify.py

# Play through the voyage and run cartridge tests with a Snes9x libretro core.
test: verify
    @python3 tests/voyage.py
    @python3 tests/scenarios.py
    @python3 tests/cottage.py
