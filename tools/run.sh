#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
rom="$PWD/dist/cairnlight.sfc"

# The included cartridge runs without a compiler. Rebuild automatically
# during development when any assembly or asset source has changed.
for source in src/* tools/*.py; do
    if [[ ! -s "$rom" || "$source" -nt "$rom" ]]; then
        if command -v python3 >/dev/null && command -v ca65 >/dev/null && command -v ld65 >/dev/null; then
            python3 tools/build.py
        elif [[ ! -s "$rom" ]]; then
            echo 'The ROM is missing. Install Python 3 and cc65 and run just build.' >&2
            exit 1
        else
            echo 'Using the included ROM. Install Python 3 and cc65 to rebuild from source.' >&2
        fi
        break
    fi
done

if [[ -n ${SNES_EMULATOR:-} ]]; then
    exec "$SNES_EMULATOR" "$rom"
fi
for executable in Mesen mesen mesen2 snes9x-gtk snes9x bsnes ares; do
    if command -v "$executable" >/dev/null; then
        exec "$executable" "$rom"
    fi
done
if [[ -n ${SNES_CORE:-} ]] && command -v retroarch >/dev/null; then
    exec retroarch -L "$SNES_CORE" "$rom"
fi
echo 'Install Mesen, Snes9x or bsnes, or set SNES_EMULATOR to an emulator executable.' >&2
exit 1
