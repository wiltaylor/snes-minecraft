# How the cartridge works

[Play Cairnlight](../README.md) · [Field guide](field-guide.md)

`just build` creates a headerless 4 MiB NTSC image with an internal SA-1 cartridge header and 128 KiB of battery-backed RAM. Python runs during the build. The game logic, island generator, renderer and sound driver all execute on the emulated console.

## From power-on to the island

[main.s](../src/main.s) declares the vectors and includes the game modules. [console.s](../src/console.s) initializes the system, releases the SA-1, boots sound and opens a Mode 3 title screen. A new game passes a 16-bit seed to [generator.s](../src/generator.s). The low four bits select a coast. Two displacements into a noise field vary the hills, caves, ore and plant placement. Fixed columns guarantee a landing, a route down into the first cave and three beacon sites. [island.py](../tools/island.py) defines the profiles, masks and landmarks.

The SNES CPU owns controller input, physics, editing, the clock, creatures, menus and saves. The SA-1 handles world generation, rebuilding caches on load and rendering the camera. Requests and camera parameters pass through a small mailbox in shared internal RAM. The field book uses Mode 1 at 256 × 224. Gameplay uses Mode 7 for the 3D view and native sprites for the belt, pick, creatures and prompts.

## Rendering a view

1. [render.s](../src/render.s) casts one horizontal ray per strip. A grid traversal visits columns in distance order. The ray directions, height projections and floor distances are built by [tables.py](../tools/tables.py).
2. A cached height gives the opaque base of a column. The renderer clips the next column against the highest covered pixel. Suspended blocks such as branches, bridges and cave roofs are queued and drawn back to front. Columns with several gaps or panes of glass fall back to scanning their material bytes. Windows draw their rims and reflections over the scenery.
3. The SA-1 samples 16 × 16 textures for side, top and underside faces. Local light, distance, cave cover and the selected block choose a shaded texture bank. An underwater view uses a second column cache that omits water. Looking up or down shifts the projection horizon.
4. The SA-1 writes transposed strips into tile order. Mode 7 exchanges the axes on display. Moving uses 56 × 96 samples for a one-blank upload. At rest the view sharpens to 112 × 96 over two uploads. The two tilemaps share 80 tiles, replaced during the final transfer. A short pan inside the margins follows the controller between completed views.

The game requests updates at vertical blank. A 3D picture takes several refreshes, depending on the scene. Controller input, audio and sprite updates can continue during a render. A fresh movement request can cancel the slower high-detail pass. Cycling a small part of the palette animates the water without casting new rays.

## World and saves

The offset of a voxel in the first bank is `(south * 64 + east) * 16 + height`. The game uses 8.8 fixed-point positions. The center ray in [interact.s](../src/interact.s) tracks both the first occupied voxel and the preceding free cell. This identifies a block to mine and the adjacent face to build on. Edits update the column caches and the affected lights.

| Cartridge address | Contents |
| --- | --- |
| `$40:0000` | 65,536 material bytes in 4,096 columns |
| `$41:0000` | Surface run cache, two bytes per column |
| `$41:2000` | Staging buffer for the next picture |
| `$41:6000` | Diving run cache |
| `$41:8000` | Local light counts in four height bands |
| `$41:E000` and `$41:E200` | Alternating player profiles |
| `$41:E400` | 64 locker records |
| `$41:F400` | 128 waystone links |
| `$41:F510` | Up to 64 columns of falling sand |
| `$41:F600` | Circuit state and 128 queued or visited addresses |

[signal.s](../src/signal.s) follows six face neighbours per conductor. It processes one queued address per game tick and retains visited addresses until the pulse is complete. The two gate panels and the overhead rail all resolve to one address, so a device on a loop still switches once. [sand.s](../src/sand.s) scans active columns from the bottom up. This lets a whole stack settle without moving any individual grain twice per step.

[save.s](../src/save.s) writes the next profile with its validity tag last. The profile includes position, belt, inventory, upgrades, plant timers, mode, time and quest progress. A checksum and sequence number allow recovery of the preceding profile if one record is damaged. Both profiles share a single live copy of the terrain, lockers and waystones. For a full backup, copy the emulator's entire battery save after closing the emulator.

## Changing the game

- [content.py](../tools/content.py) defines material IDs, mining times, drops, recipes and descriptions. Existing saves refer to the numeric order of the items.
- [materials.py](../tools/materials.py), [sprites.py](../tools/sprites.py), [sky.py](../tools/sky.py), [title.py](../tools/title.py) and [menu.py](../tools/menu.py) draw the art and generate palettes and screen data.
- [sound.py](../tools/sound.py) generates the SPC700 program, samples, effects and three pieces of music. [audio.s](../src/audio.s) uploads the program and sequences the title, daytime and night music.
- [common.inc](../src/common.inc) defines the memory map. [cart.cfg](../src/cart.cfg) lays out the code. [build.py](../tools/build.py) places data banks and writes the checksum. The assembler listing, linker map and debugger labels appear under `build/`.

## Verification

`just verify` performs static checks. `just test` adds [a complete voyage](../tests/voyage.py), [individual scenarios](../tests/scenarios.py) and [a construction test](../tests/cottage.py). The controller driver can read positions, menus and inventory from memory. It uses joypad input to move and interact. The interrupted-save test deliberately flips a byte in its own copy of the latest profile.

With a Snes9x libretro core and Pillow, this command captures the title, entry to a new island and a view tilted toward the ground.

```sh
python3 tests/emulator.py 70 1:start 160 28:r 30
```

Each argument advances a number of video frames and optionally holds buttons, joined with `+` for chords. The screenshots appear in `build/test/`. Tests never read an existing emulator save.
