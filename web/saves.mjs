import { profile, saveSize } from './cartridge.mjs';

const key = 'cairnlight.srm.v1';
const $ = id => document.getElementById(id);

function encode(bytes) {
  if (bytes.toBase64) return bytes.toBase64();
  let data = '';
  for (let i = 0; i < bytes.length; i += 8192) {
    data += String.fromCharCode(...bytes.subarray(i, i + 8192));
  }
  return btoa(data);
}

function describe(record) {
  return [record.mode, 'Seed ' + record.seed, 'Day ' + record.day].join(' · ');
}

export function manageSaves(game, notify) {
  let last = null;
  let previous = null;
  let pending = null;
  let problem = '';

  function warn(text) {
    if (!problem) notify(text);
    problem = text;
    $('save-detail').textContent = text;
  }

  // Restore before the very first emulated frame so the normal title menu
  // offers Continue. Never persist blank SRAM during world generation.
  try {
    previous = localStorage.getItem(key);
    if (previous !== null) {
      const bytes = Uint8Array.from(atob(previous), c => c.charCodeAt(0));
      if (!profile(bytes)) {
        warn('The stored save is invalid. Export your next island before leaving this page.');
      } else {
        game.ram.set(bytes);
        last = bytes;
      }
    }
  } catch {
    warn('Browser storage is unavailable. Export your island before leaving this page.');
  }

  function checkpoint() {
    const bytes = game.ram;
    if (problem || !profile(bytes)) return;
    if (last && !bytes.some((value, i) => value !== last[i])) return;
    try {
      // A stale tab must not silently overwrite an island from another tab.
      if (localStorage.getItem(key) !== previous) {
        warn('A different tab changed the save. Export this island or reload to use the other one.');
        return;
      }
      const value = encode(bytes);
      localStorage.setItem(key, value);
      previous = value;
      last = bytes.slice();
    } catch {
      warn('The save could not be written. Export your island before leaving this page.');
    }
  }

  function refresh() {
    pending = null;
    $('save-actions').hidden = false;
    $('confirm').hidden = true;
    $('feedback').textContent = '';
    const record = profile(game.ram);
    $('save-info').textContent = record ? describe(record) : 'No saved island yet';
    $('export').disabled = !record;
  }

  $('export').addEventListener('click', () => {
    if (!profile(game.ram)) return;
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([game.ram], {type: 'application/octet-stream'}));
    link.download = 'cairnlight.srm';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
  });

  $('import').addEventListener('click', () => $('file').click());
  $('file').addEventListener('change', async () => {
    const [file] = $('file').files;
    if (!file) return;
    $('file').value = '';
    try {
      const bytes = file.size === saveSize ? new Uint8Array(await file.arrayBuffer()) : null;
      const record = bytes && profile(bytes);
      if (!record) {
        $('feedback').textContent = 'Invalid Cairnlight save. Choose a 128 KiB .srm file with a saved island.';
        return;
      }
      pending = bytes;
      $('save-actions').hidden = true;
      $('feedback').textContent = '';
      $('question').textContent = 'Load ' + describe(record) + '? The console will restart and replace the current island.';
      $('confirm').hidden = false;
      $('cancel').focus();
    } catch {
      $('feedback').textContent = 'Unable to read that file.';
    }
  });
  $('cancel').addEventListener('click', refresh);
  $('replace').addEventListener('click', () => {
    if (!pending) return;
    game.ram.set(pending);
    checkpoint();
    game.restart();
    $('storage').close();
    notify(problem || 'Island loaded. Choose Continue to play.');
  });
  return { checkpoint, refresh };
}
