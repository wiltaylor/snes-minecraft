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

# Stage the static GitHub Pages site using the bundled ROM and emulator.
pages:
    @python3 tools/pages.py

# Play in a local browser at http://127.0.0.1:8000/
web port="8000": pages
    @python3 -m http.server {{quote(port)}} --bind 127.0.0.1 --directory build/pages

# Test the actual browser emulator and cartridge without a window.
test-web:
    @node tests/browser.mjs

# Rebuild the browser emulator with an activated Emscripten SDK.
build-player:
    @bash tools/build-player.sh
