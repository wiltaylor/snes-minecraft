# Playing Cairnlight on the web

[Launch the game](https://wiltaylor.github.io/snes-minecraft/). The page runs the same SA-1 cartridge as `just run`. It serves the game, emulator, fonts and controls from the same site.

- **Keyboard** — Press Enter to start. The [key map](../README.md#controls) matches Mesen's Arrow Keys profile. Press ? for help, M for sound, P to pause the emulator and F for fullscreen.
- **Touch** — Press the SNES buttons on the console. Slide your thumb on the D-pad to change direction. In landscape, the controls move to either side of the screen.
- **Gamepad** — Connect a standard controller and press a button. The south button is SNES B, east is A, west is Y and north is X. The left stick works like the D-pad. Browsers may need a click or keypress to allow sound.

## Moving an island

Choose **Start → Save Island** in the game to checkpoint your progress. Open **Saves → Export save** on the page. Copy the 128 KiB `cairnlight.srm` to the other device. To resume in another browser, use **Saves → Import save** and confirm the replacement. The console restarts at **Continue**.

For a desktop emulator, close the emulator first and back up its save. Put the file in its battery save directory using the same name as the ROM with the emulator's save extension. The browser can import either a raw `.srm` or `.sav` with at least one intact Cairnlight profile. An emulator save state uses a different format.

The player checks for cartridge RAM changes every half second, on pause and when leaving the page. It keeps one island in local storage. The live site and a local server have separate storage. Browser privacy settings can prevent persistence. Use Export save before leaving a private browsing session.

## Running the site locally

With Python 3 and just installed, run `just web` and visit [the local player](http://127.0.0.1:8000/). Use `just web 8080` to choose a different port. To serve the game without just, run these commands from the repository root.

```sh
python3 tools/pages.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory build/pages
```

The staging step copies [web/](../web) and [dist/cairnlight.sfc](../dist/cairnlight.sfc) into `build/pages`. Run it again after edits. Use HTTP because the browser fetches the cartridge and WebAssembly module at runtime.

## Publishing

The [Pages workflow](../.github/workflows/pages.yml) tests the committed ROM and WebAssembly build, then uploads only `build/pages`. Changes to the player or ROM on `main` trigger a deployment. To publish a fork, select **GitHub Actions** under **Settings → Pages** and run **Publish Cairnlight** from the Actions tab. The player's asset URLs are relative so it can run under a project subdirectory.

## Rebuilding the emulator

The prebuilt Snes9x files are included in [web/vendor](../web/vendor). To reproduce them, use Git, GNU Make, Bash and Emscripten 4.0.23. These commands set up a local SDK from the repository root.

```sh
git clone --depth 1 https://github.com/emscripten-core/emsdk.git build/browser/emsdk
build/browser/emsdk/emsdk install 4.0.23
build/browser/emsdk/emsdk activate 4.0.23
source build/browser/emsdk/emsdk_env.sh
just build-player
just test-web
```

[tools/build-player.sh](../tools/build-player.sh) fetches [the pinned libretro Snes9x revision](https://github.com/libretro/snes9x/tree/f79edacc82d318420d463403b02bd7f4c2582566) and links [the C++ frontend](../tools/player.cpp). It builds a single-threaded core with fixed memory for the 256 × 224 screen, stereo audio and cartridge RAM. The frontend reads menu state for the keyboard hints. The game handles world generation, rendering, controls and saves.

The [browser core test](../tests/browser.mjs) needs a recent Node.js release and no npm packages. It boots the bundled WebAssembly, checks video and audio, plays through both game modes, exercises the field book and loads saved RAM into a fresh emulator.

## Included software

Snes9x is distributed under its [non-commercial license](../web/vendor/NOTICE.txt). The same file includes notices for the libretro API, snes_ntsc, Emscripten and runtime libraries. The fonts [Nunito](../web/fonts/nunito.txt) and [Silkscreen](../web/fonts/silkscreen.txt) use the SIL Open Font License.
