// Queue short, contiguous stereo buffers. Each SNES frame has a slightly
// different number of samples, so schedule by the actual count, not by FPS.
export function soundOutput(control, notify) {
  let context;
  let output;
  let next = 0;
  let muted = false;

  function update() {
    const on = context && !muted;
    const label = on ? 'Mute sound' : 'Turn sound on';
    control.querySelector('use').setAttribute('href', on ? '#i-on' : '#i-mute');
    control.setAttribute('aria-label', label);
    control.title = label + ' (M)';
  }

  function flush() {
    output?.disconnect();
    output = null;
    next = 0;
  }

  function start() {
    if (muted) return;
    try {
      context ??= new AudioContext({ latencyHint: 'interactive', sampleRate: 44100 });
      if (context.state !== 'running') context.resume().catch(() => {});
    } catch {
      muted = true;
      notify('Audio is unavailable in this browser.');
    }
    update();
  }

  function toggle() {
    muted = Boolean(context && !muted);
    if (muted) {
      flush();
      update();
    } else {
      start();
    }
  }

  function write(stereo, count, rate) {
    if (muted || !count || context?.state !== 'running') return;
    if (!output) {
      output = context.createGain();
      output.connect(context.destination);
    }
    const now = context.currentTime;
    if (next < now) next = now + 0.055;
    if (next > now + 0.15) return;
    const buffer = context.createBuffer(2, count, rate);
    for (let channel = 0; channel < 2; channel++) {
      const samples = buffer.getChannelData(channel);
      for (let i = 0; i < count; i++) samples[i] = stereo[2 * i + channel] / 32768;
    }
    const source = context.createBufferSource();
    source.buffer = buffer;
    source.connect(output);
    source.start(next);
    next += buffer.duration;
  }

  control.addEventListener('click', toggle);
  return { start, toggle, write, flush };
}
