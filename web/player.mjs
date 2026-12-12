import { loadCartridge } from './cartridge.mjs';
import { connectInput } from './input.mjs';
import { soundOutput } from './audio.mjs';
import { manageSaves } from './saves.mjs';
import { paintSky } from './sky.mjs';

const $ = id => document.getElementById(id);
const screen = $('game');
const context = screen.getContext('2d', { alpha: false });
const root = document.documentElement;
let game, saves, image;
let paused = false;
let expanded = false;
let noticeTimer;

function notify(message) {
  clearTimeout(noticeTimer);
  $('notice').textContent = message;
  $('notice').hidden = false;
  noticeTimer = setTimeout(() => { $('notice').hidden = true; }, 6000);
}

const sound = soundOutput($('audio'), notify);
const active = () => game && !paused && !document.hidden && !$('help').open && !$('storage').open;
const input = connectInput({
  active,
  interact: sound.start,
  shortcut(event) {
    if (event.key === '?') $('controls').click();
    else if (event.code === 'KeyF') $('full').click();
    else if (event.code === 'KeyM') sound.toggle();
    else if (event.code === 'KeyP' || (event.key === 'Enter' && paused)) $('pause').click();
    else if (event.key === 'Escape' && expanded) $('full').click();
    else return false;
    return true;
  },
});

const touch = matchMedia('(pointer: coarse)');
let lastScene, lastOption;
function showHints() {
  if (!game) return;
  const scene = lastScene = game.scene();
  const option = lastOption = game.titleOption();
  screen.dataset.scene = scene;
  const mobile = touch.matches;
  const a = mobile ? 'A' : 'S', b = mobile ? 'B' : 'A', y = mobile ? 'Y' : 'Z';
  const direction = mobile ? 'D-pad' : '↑ ↓';
  const shoulders = mobile ? 'L R' : 'Q W';
  let items;
  if (paused) {
    items = [[mobile ? '▶' : 'P', 'Resume emulator']];
  } else if (scene === 6) {
    const play = [mobile ? 'A' : 'Enter', option === 0 ? 'Continue' : 'Play'];
    items = [[direction, 'Choose mode'], ['X', 'Random seed'], play];
    if (option === 0) items = [[direction, 'Choose mode'], play];
    if (option === 2) items = [[direction, 'Choose mode'], [y, 'Cabin'], play];
    if (option === 3) items = [[a, 'Replace island'], [b, 'Cancel']];
  } else if (scene === 0) {
    items = [[shoulders, 'Look'], [y, 'Mine'], [a, 'Place'], [b, 'Jump'], ['X', 'Belt']];
  } else if (scene === 5) {
    items = [[direction, 'Choose'], [a, 'Confirm'], [b, 'Resume']];
  } else if (scene === 7) {
    items = [[a, 'Keep building']];
  } else if (scene === 8) {
    items = [[a, 'Store'], [y, 'Take'], ['X', 'Amount'], [b, 'Back']];
  } else {
    const action = [null, 'Equip', 'Craft', null, 'Next page'][scene];
    items = [[shoulders, 'Change tab'], [b, 'Back']];
    if (action) items.splice(1, 0, [a, action]);
  }
  $('hint').replaceChildren(...items.map(([keys, action]) => {
    const span = document.createElement('span');
    for (const key of keys.split(' ')) {
      const kbd = document.createElement('kbd');
      kbd.textContent = key;
      if ('↑↓'.includes(key)) kbd.classList.add('arrow');
      span.append(kbd);
    }
    span.append(action);
    return span;
  }));
}
touch.addEventListener('change', showHints);

function freeze() {
  input.clear();
  sound.flush();
  saves?.checkpoint();
}

function icon(id, name, label, shortcut) {
  const control = $(id);
  control.querySelector('use').setAttribute('href', '#i-' + name);
  control.setAttribute('aria-label', label);
  control.title = label + ' (' + shortcut + ')';
}

function togglePause() {
  if (!game) return;
  paused = !paused;
  if (paused) freeze();
  root.dataset.state = paused ? 'paused' : 'ready';
  $('cover').hidden = !paused;
  $('resume').hidden = !paused;
  $('status').textContent = 'Paused';
  icon('pause', paused ? 'play' : 'pause', paused ? 'Resume emulator' : 'Pause emulator', 'P');
  showHints();
  screen.focus({ preventScroll: true });
}
$('pause').addEventListener('click', togglePause);
$('resume').addEventListener('click', togglePause);
$('retry').addEventListener('click', () => location.reload());

function expand(value) {
  expanded = value;
  root.classList.toggle('expanded', value);
  icon('full', value ? 'exit' : 'full', value ? 'Exit fullscreen' : 'Fullscreen', 'F');
}
$('full').addEventListener('click', async () => {
  expand(!expanded);
  try {
    if (expanded) await root.requestFullscreen?.();
    else if (document.fullscreenElement) await document.exitFullscreen();
  } catch {
    // CSS still fills the viewport when native fullscreen isn't available.
  }
});
document.addEventListener('fullscreenchange', () => expand(!!document.fullscreenElement));

$('controls').addEventListener('click', () => {
  freeze();
  input.describe();
  $('help').showModal();
});
$('saves').disabled = true;
$('saves').addEventListener('click', () => {
  freeze();
  saves.refresh();
  $('storage').showModal();
});
for (const dialog of document.querySelectorAll('dialog')) {
  dialog.querySelector('.close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
  dialog.addEventListener('close', () => screen.focus({ preventScroll: true }));
}
// A pointer click on the toolbar should not make Enter repeat that action.
document.querySelector('nav').addEventListener('click', event => {
  if (event.detail && !document.querySelector('dialog[open]')) screen.focus({ preventScroll: true });
});
window.addEventListener('pagehide', freeze);
document.addEventListener('visibilitychange', () => {
  if (document.hidden) freeze();
});

let then = 0, accumulated = 0, lastSave = 0;
function animate(now) {
  if (active()) {
    // Keep the SNES clock independent of the display's refresh rate. Bound
    // catch-up after a stalled tab so gameplay never jumps several seconds.
    accumulated = Math.min(4, accumulated + Math.max(0, now - then) * game.fps / 1000);
    if (accumulated >= 1) {
      while (accumulated >= 1) {
        const count = game.frame(input.read());
        sound.write(game.stereo, count, game.sampleRate);
        accumulated -= 1;
      }
      context.putImageData(image, 0, 0);
      if (lastScene !== game.scene() || (lastScene === 6 && lastOption !== game.titleOption())) showHints();
      if (now - lastSave > 500) {
        saves.checkpoint();
        lastSave = now;
      }
    }
  }
  then = now;
  requestAnimationFrame(animate);
}

async function start() {
  paintSky($('sky'));
  const [core, response] = await Promise.all([
    import('./vendor/snes9x.mjs').then(module => module.default({ print: () => {} })),
    fetch('./cairnlight.sfc'),
  ]);
  if (!response.ok) throw new Error('Cartridge download failed (' + response.status + ')');
  game = loadCartridge(core, new Uint8Array(await response.arrayBuffer()));
  saves = manageSaves(game, notify);
  image = new ImageData(game.pixels, 256, 224);
  for (let i = 0; i < 50; i++) game.frame(0);
  context.putImageData(image, 0, 0);
  $('cover').hidden = true;
  $('pause').disabled = $('saves').disabled = false;
  root.dataset.state = 'ready';
  showHints();
  then = performance.now();
  requestAnimationFrame(animate);
}

start().catch(error => {
  console.error(error);
  root.dataset.state = 'error';
  $('status').textContent = 'The cartridge could not load. Check your connection and try again.';
  $('retry').hidden = false;
});
