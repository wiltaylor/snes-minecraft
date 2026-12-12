// Exercise the very same WebAssembly module that GitHub Pages serves.
// Only SNES input and the battery save file cross the cartridge boundary.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import snes9x from '../web/vendor/snes9x.mjs';
import { button, loadCartridge, profile, saveSize } from '../web/cartridge.mjs';

const binary = await readFile(new URL('../web/vendor/snes9x.wasm', import.meta.url));
const rom = await readFile(new URL('../dist/cairnlight.sfc', import.meta.url));
const scenes = { play: 0, pack: 1, craft: 2, pause: 5, title: 6 };
async function boot(battery) {
  const core = await snes9x({ wasmBinary: binary, print() {} });
  const game = loadCartridge(core, rom);
  if (battery) game.ram.set(battery);
  assert.ok(game.fps > 60 && game.fps < 61);
  const run = (count, bits = 0) => {
    let samples = 0;
    for (let i = 0; i < count; i++) samples += game.frame(bits);
    return samples;
  };
  const tap = bits => { run(1, bits); run(5); };
  const samples = run(60);
  assert.equal(game.scene(), scenes.title);
  assert.ok(Math.abs(samples - game.sampleRate) < 1500, 'stereo stream runs at cartridge speed');
  assert.ok(game.stereo.some(sample => Math.abs(sample) > 500), 'title music');
  const screen = new Uint32Array(game.pixels.buffer, game.pixels.byteOffset, 256 * 224);
  assert.ok(new Set(screen).size > 100, 'title art');
  return { game, run, tap };
}

const { game, tap, run } = await boot();
assert.equal(game.ram.byteLength, saveSize);
assert.equal(game.titleOption(), 1);
assert.equal(profile(game.ram), null);
tap(button.Start);
run(130);
assert.equal(game.scene(), scenes.play);
assert.deepEqual(profile(game.ram), { mode: 'Voyage', seed: '5CA7', day: 1, sequence: 1 });
const landing = game.pixels.slice();
run(30, button.Up | button.Right);
run(150);
assert.ok(game.pixels.some((channel, i) => landing[i] !== channel), 'movement changes the screen');
tap(button.Select);
assert.equal(game.scene(), scenes.pack);
tap(button.R);
assert.equal(game.scene(), scenes.craft);
tap(button.B);
tap(button.Start);
assert.equal(game.scene(), scenes.pause);
tap(button.Down);
tap(button.Down);
tap(button.A); // Save Island
run(10);
assert.equal(game.scene(), scenes.play);
const saved = game.ram.slice();
const record = profile(saved);
assert.ok(record.sequence >= 2);

// Check fallback to the older record and rejection of damaged imports.
const damaged = saved.slice();
damaged[0x1e000 + (record.sequence % 2) * 0x200 + 8] ^= 1;
assert.equal(profile(damaged).sequence, record.sequence - 1);
damaged[0x1e000] = damaged[0x1e200] = 0;
assert.equal(profile(damaged), null);
assert.equal(profile(saved.slice(1)), null);

const restored = await boot(saved);
assert.equal(restored.game.titleOption(), 0);
restored.tap(button.A); // Continue
restored.run(120);
assert.equal(restored.game.scene(), scenes.play);
assert.deepEqual(profile(restored.game.ram), record);
assert.deepEqual(restored.game.ram.slice(0, 65536), saved.slice(0, 65536));

game.restart();
run(60);
assert.equal(game.scene(), scenes.title);
tap(button.Up); // Free Build, wrapping from Continue
assert.equal(game.titleOption(), 2);
tap(button.Right);
tap(button.Y); // Cabin
assert.equal(game.scene(), scenes.title, 'starting over requires confirmation');
assert.equal(game.titleOption(), 3);
assert.deepEqual(profile(game.ram), record);
tap(button.A);
run(140);
assert.equal(game.scene(), scenes.play);
assert.equal(profile(game.ram).mode, 'Free Build');
assert.equal(profile(game.ram).seed, '5CA8');
console.log('OK  Snes9x WebAssembly, video, music, joypad, field book, saves, Continue and Free Build');
