import { button } from './cartridge.mjs';

const keys = {
  ArrowUp: 'Up', ArrowDown: 'Down', ArrowLeft: 'Left', ArrowRight: 'Right',
  KeyQ: 'L', KeyW: 'R', KeyA: 'B', KeyS: 'A', KeyX: 'X', KeyZ: 'Y',
  KeyE: 'Select', KeyD: 'Start', Enter: 'Start', NumpadEnter: 'Start',
};

// The standard Gamepad API describes positions, independent of the letters
// on a particular controller. Its south button is SNES B, east is SNES A.
const layout = [
  'B', 'A', 'Y', 'X', 'L', 'R', null, null, 'Select', 'Start', null, null,
  'Up', 'Down', 'Left', 'Right',
];

function gamepads() {
  try {
    return Array.from(navigator.getGamepads?.() ?? []).filter(p => p?.mapping === 'standard');
  } catch {
    return []; // A browser can withhold gamepad access.
  }
}

function readPad(pad) {
  let bits = 0;
  layout.forEach((name, index) => {
    if (name && pad.buttons[index]?.pressed) bits |= button[name];
  });
  if (pad.axes[0] < -0.5) bits |= button.Left;
  if (pad.axes[0] > 0.5) bits |= button.Right;
  if (pad.axes[1] < -0.5) bits |= button.Up;
  if (pad.axes[1] > 0.5) bits |= button.Down;
  return bits;
}

export function connectInput({ active, interact, shortcut }) {
  const controls = [...document.querySelectorAll('[data-pad]')];
  const dpad = document.querySelector('.dpad');
  const sources = new Map();
  // A quick tap may begin and end between animation frames. Deliver it once.
  let pending = 0;
  let displayed = 0;
  let previousPad = 0;

  function press(id, bits) {
    pending |= bits & ~(sources.get(id) ?? 0);
    sources.set(id, bits);
  }

  function display(bits) {
    if (bits === displayed) return;
    displayed = bits;
    for (const control of controls) {
      control.classList.toggle('held', Boolean(bits & button[control.dataset.pad]));
    }
  }

  function clear() {
    sources.clear();
    pending = 0;
    previousPad = 0;
    display(0);
  }

  window.addEventListener('keydown', event => {
    if (event.altKey || event.ctrlKey || event.metaKey || document.querySelector('dialog[open]')) return;
    if (event.key === 'Enter' && event.target.closest?.('button, a')) return;
    if (event.repeat) {
      if (keys[event.code]) event.preventDefault();
      return;
    }
    if (shortcut(event)) {
      event.preventDefault();
      return;
    }
    if (!active() || !keys[event.code]) return;
    event.preventDefault();
    interact();
    press(event.code, button[keys[event.code]]);
  });
  window.addEventListener('keyup', event => sources.delete(event.code));
  window.addEventListener('blur', clear);

  for (const control of controls) {
    const bits = button[control.dataset.pad];
    control.addEventListener('pointerdown', event => {
      if (event.button !== 0 || !active()) return;
      event.preventDefault();
      control.setPointerCapture(event.pointerId);
      interact();
      press(event.pointerId, bits);
    });
    const release = event => sources.delete(event.pointerId);
    for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) {
      control.addEventListener(type, release);
    }
    control.addEventListener('contextmenu', event => event.preventDefault());
    control.addEventListener('click', event => {
      // Enter, Space or assistive technology. Pointer taps are handled above.
      if (!event.detail && active()) {
        interact();
        pending |= bits;
      }
    });
  }
  dpad.addEventListener('pointermove', event => {
    if (!sources.has(event.pointerId)) return;
    const box = dpad.getBoundingClientRect();
    const x = (event.clientX - box.left) / box.width - 0.5;
    const y = (event.clientY - box.top) / box.height - 0.5;
    // Slide a thumb through the cross, including the two-axis diagonals.
    let bits = 0;
    if (Math.abs(x) > 0.12) bits |= x > 0 ? button.Right : button.Left;
    if (Math.abs(y) > 0.12) bits |= y > 0 ? button.Down : button.Up;
    press(event.pointerId, bits);
  });

  function read() {
    let pad = 0;
    for (const device of gamepads()) pad |= readPad(device);
    if (pad && !previousPad) interact();
    previousPad = pad;
    let bits = pending | pad;
    pending = 0;
    for (const source of sources.values()) bits |= source;
    display(bits);
    return bits;
  }

  function describe() {
    const pad = gamepads()[0];
    document.getElementById('pad-info').textContent = pad
      ? 'Gamepad connected · ' + pad.id
      : 'Connect a gamepad and press any button to use it.';
  }
  window.addEventListener('gamepadconnected', describe);
  window.addEventListener('gamepaddisconnected', describe);
  return { read, clear, describe };
}
