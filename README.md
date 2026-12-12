# Cairnlight

**[Play in your browser](https://wiltaylor.github.io/snes-minecraft/)** · [Download the SNES ROM](https://wiltaylor.github.io/snes-minecraft/cairnlight.sfc) · [Field guide](docs/field-guide.md)

A first-person block-building game for the Super Nintendo. Sail to a seeded island, dig beneath the cove, raise a home and bring three old beacons back to life. The game, art and music are original. The entire game runs from a [4 MiB SNES cartridge image](dist/cairnlight.sfc).

| Title | Landing cove |
| --- | --- |
| ![Island at sunset on the title screen](docs/images/title.png) | ![The first view across the cove](docs/images/landing.png) |

## Play

### In a browser

[Open the game](https://wiltaylor.github.io/snes-minecraft/), choose a mode with the arrows and press **Enter**. On a touchscreen, use the D-pad and tap **A**. Standard gamepads work too. For a furnished cabin, choose Free Build and press **Z** on the keyboard or **Y** on the console.

Use **Controls** for the key map. **M** toggles sound, **P** pauses the emulator and **F** toggles fullscreen. **Saves** lets you export or import your island as a `cairnlight.srm` file. Saves stay in this browser on this device. Export a copy before clearing site data.

### In a desktop emulator

From this directory, run

```sh
just run
```

The launcher uses Mesen when available. It also looks for Snes9x, bsnes and ares. You need `just`, Bash and an emulator with **SA-1** support. To pick a specific executable, run `SNES_EMULATOR=/path/to/emulator just run`. You can also open `dist/cairnlight.sfc` directly in your emulator.

**First minute in Mesen** — With its Arrow Keys controller profile, press **D** to start a voyage. Use the arrows to walk and turn. Hold **W** to look down until a block gets a gold outline. Hold **Z** to mine it. Press **S** to place a board. Press **E** for your pack, then **W** to see recipes.

## Choose a world

- **New Voyage** starts you with a flint pick, supplies and five hearts. Find lost cargo, make tools and craft sun lenses to restore the beacons. You can keep building after the ending.
- **Free Build** gives you unlimited supplies, instant mining, flight and protection from damage. Choose it with **A** for open land or **Y** to start beside a furnished shore cabin. On the first boot in Mesen, press **Down**, then **Z** for the cabin.
- **Continue** returns to the saved island. The two modes share **one save slot**. Starting over asks for confirmation when a save exists. Press **A** to replace it or **B** to cancel.

Use Up and Down to choose a mode and A or Start to play. Left and Right adjust the four-digit hexadecimal seed. L and R change it in steps of 256. X rolls a new seed. The default is `5CA7`.

| A cabin you can dismantle or extend | Salvage below the reef |
| --- | --- |
| ![A cedar cabin with lamps and a boardwalk](docs/images/cottage.png) | ![Searching a sunken cargo box while diving](docs/images/reef.png) |

## Controls

The browser and Mesen's Arrow Keys profile share the middle column. The browser also accepts **Enter** for Start. Other controller profiles and emulators may map the buttons differently.

| SNES | Keyboard | Action |
| --- | --- | --- |
| Up / Down | ↑ / ↓ | Walk forward or backward |
| Left / Right | ← / → | Turn |
| L / R | Q / W | Look up or down. Press both to level the view |
| B | A | Jump. Hold beside a rope ladder to climb or in water to rise |
| Y | Z | Hold to mine a block or fend off a gloomwing |
| A | S | Place a block, activate a device, harvest, eat or open cargo. Hold to build repeatedly |
| Tap X | X | Cycle the six belt slots |
| X + D-pad | X + arrows | Run on foot. Left and Right become sidesteps |
| X + A | X + S | Build against an interactive block without activating it |
| X + Y | X + Z | While still, equip the material you are aiming at if available |
| Select | E | Open the field book |
| Start | D | Pause, save, adjust sound or return to the title |

**Flight** — In Free Build or after restoring all three beacons, double-tap B to take off. Hold B to rise and X to descend. Double-tap B to land.

**Diving** — Walk onto water, hold X to dive and hold B to surface. Watch the bubbles in Voyage. To collect water, equip sea glass and mine the surface with Y.

**Photos** — Press Start and then X to hide the display. Start brings it back.

## The field book

Press Select. Use L and R to flip tabs and B to close.

- **Pack** has 36 item types. Move the cursor with the D-pad. X chooses a belt slot and A equips the highlighted item there.
- **Craft** shows the cost, required station and effect of each of the 30 recipes. Up and Down select a recipe. Left and Right skip a page. A makes one batch. Place a station and work within three blocks of it. You can also aim at the station and press A.
- **Chart** shows your position, camp, beacon sites, seed and elevation. North is up. East increases to the right and south increases downward.
- **Notes** contains eleven pages of instructions. Use Left and Right to turn pages.

| Making a sun lens | The first beacon |
| --- | --- |
| ![The foundry recipe list](docs/images/workshop.png) | ![A restored beacon shining above the shore](docs/images/beacon.png) |

## Your first night

Tap X three times from the first belt slot to select your tent. Press A to place it. Stand in a safe spot, aim at the tent and press A again to set camp, heal and advance to morning. Select a lamp to carry light underground. Place lamps around your home to keep gloomwings away. If you run out of hearts you return to camp with your pack.

Look for a cargo box on the beach and a lamp above the steps west of the landing. The [field guide](docs/field-guide.md) covers the workshop, gardening, [remote gate and lamp controls](docs/field-guide.md#build-a-circuit) and an optional route to all three beacons.

## Saving

The cartridge autosaves to battery-backed RAM. For a deliberate checkpoint use **Start → Save Island** or **Start → Save and Title**. Exit the emulator normally so it can write the save to disk. Back up its `cairnlight.srm` or equivalent save file before replacing your island. Loading an old emulator save state can also roll back your island.

## Build and test

The included ROM is playable without a compiler. Rebuilding requires Python 3.10+ and the `ca65` and `ld65` tools from cc65. Asset generation uses the Python standard library. With those tools installed, `just run` rebuilds when a source file changes.

| Command | Result |
| --- | --- |
| `just build` | Generate assets, assemble and link `dist/cairnlight.sfc` |
| `just verify` | Rebuild and check the header, checksum, cartridge layout and content |
| `just test` | Verify, finish a voyage using the controller, test game systems and build the cabin one block at a time |
| `just web` | Serve the bundled game and emulator at [localhost](http://127.0.0.1:8000/) using Python |
| `just test-web` | Exercise the browser's Snes9x WebAssembly build using Node.js |
| `just pages` | Stage the static site in `build/pages` |

The gameplay tests require a Snes9x libretro core. Put it at `build/test/snes9x_libretro.so` or run `SNES_CORE=/path/to/snes9x_libretro.so just test`. Each test uses a private copy of the cartridge and its own save directory. Add `CAPTURES=build/test/screens` to save screenshots with Pillow installed.

## Scope

This is a single-player game on a finite **64 × 64 × 16** island. The foundation and beacon cores are protected. Water is made of editable blocks with limited refill behavior. The 3D view uses fewer rays while moving and sharpens when you stop. The ROM has been exercised in Mesen, Snes9x and bsnes. Physical SNES hardware remains untested.

See the [engine notes](docs/engine.md) for the two processors, renderer, save layout and source map. The [browser player notes](docs/browser.md) cover GitHub Pages, emulator builds and third-party licenses.
