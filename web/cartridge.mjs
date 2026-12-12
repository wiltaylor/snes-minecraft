// These bit positions are the libretro joypad IDs, including Start and Select.
export const button = Object.fromEntries(
  ['B', 'Y', 'Select', 'Start', 'Up', 'Down', 'Left', 'Right', 'A', 'X', 'L', 'R']
    .map((name, id) => [name, 1 << id])
);

export const saveSize = 128 * 1024;

// Match the two alternating, checksummed records in src/save.s. The 65816
// shifts the high bit into carry before ADC. Ignore an interrupted record.
export function profile(bytes) {
  if (bytes.byteLength !== saveSize) return null;
  const data = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let latest = null;
  for (const base of [0x1e000, 0x1e200]) {
    const word = offset => data.getUint16(base + offset, true);
    if (word(0) !== 0x4c43 || word(6) !== 1) continue;
    let hash = 0x7a31;
    for (let i = 0x1be; i >= 6; i -= 2) {
      hash = ((hash * 2 + 0x3d09 + (hash >>> 15)) ^ word(i)) & 0xffff;
    }
    if (word(2) !== hash) continue;
    if (latest && ((word(4) - latest.sequence) & 0x8000)) continue;
    latest = {
      sequence: word(4),
      seed: word(18).toString(16).toUpperCase().padStart(4, '0'),
      mode: word(28) ? 'Free Build' : 'Voyage',
      day: word(22) + 1,
    };
  }
  return latest;
}

export function loadCartridge(core, rom) {
  if (rom.byteLength !== 4194304) throw new Error('Incomplete cartridge download');
  core.HEAPU8.set(rom, core._cartridge());
  if (!core._boot()) throw new Error('Snes9x could not load the cartridge');
  const memory = core.HEAPU8.buffer;
  return {
    ram: new Uint8Array(memory, core._battery(), saveSize),
    pixels: new Uint8ClampedArray(memory, core._screen(), 256 * 224 * 4),
    stereo: new Int16Array(memory, core._sound(), 4096),
    fps: core._fps(),
    sampleRate: core._rate(),
    scene: core._scene,
    titleOption: core._titleOption,
    frame: core._frame,
    restart: core._restart,
  };
}
