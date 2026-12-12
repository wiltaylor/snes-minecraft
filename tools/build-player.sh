#!/usr/bin/env bash
# Rebuild the bundled emulator. See docs/browser.md for toolchain setup.
set -euo pipefail
cd "$(dirname "$0")/.."
revision=f79edacc82d318420d463403b02bd7f4c2582566
core=build/browser/snes9x
out=web/vendor
sdk=$(em-config EMSCRIPTEN_ROOT)

if [[ ! -d $core/.git ]]; then
    git init -q "$core"
    git -C "$core" fetch --depth 1 https://github.com/libretro/snes9x.git "$revision"
    git -C "$core" checkout --detach FETCH_HEAD
fi
if [[ $(git -C "$core" rev-parse HEAD) != "$revision" || -n $(git -C "$core" status --porcelain --untracked-files=no) ]]; then
    echo "Expected a clean checkout of libretro/snes9x at $revision under $core" >&2
    exit 1
fi
# Build the upstream archive with its bundled libretro-common VFS.
make -C "$core/libretro" -j"${JOBS:-8}" platform=emscripten CC=emcc CXX=em++ \
    AR=emar STATIC_LINKING=0 CPPFLAGS="-O3 -flto"
mkdir -p "$out"
# The upstream .bc is an archive. Give the linker an unambiguous suffix.
cp "$core/libretro/snes9x_libretro_emscripten.bc" build/browser/snes9x.a
em++ -I"$core/libretro" tools/player.cpp build/browser/snes9x.a \
    -O3 -flto --no-entry -sMODULARIZE -sEXPORT_ES6 -sENVIRONMENT=web \
    -sFILESYSTEM=0 -sINITIAL_MEMORY=64MB -sSTACK_SIZE=1MB \
    -sEXPORTED_RUNTIME_METHODS=HEAPU8 -o "$out/snes9x.mjs"
chmod 644 "$out/snes9x.wasm"

# Distribute the notices with the compiled code, including in the Pages artifact.
{
    echo "Snes9x libretro • https://github.com/libretro/snes9x/tree/$revision"
    cat "$core/LICENSE"
    echo
    echo "libretro API and libretro-common • Copyright (C) 2010-2026 The RetroArch team"
    sed -n '/^ \* Permission is hereby granted/,/^ \*\//p' "$core/libretro/libretro.h" | sed 's/^ \* *//; /^\/$/d'
    echo
    echo "snes_ntsc"
    cat "$core/filter/snes_ntsc-license.txt"
    echo
    cat "$sdk/LICENSE" "$sdk/system/lib/libc/musl/COPYRIGHT" "$sdk/system/lib/libcxx/LICENSE.TXT"
} | sed 's/[[:space:]]*$//' > "$out/NOTICE.txt"
