// A small pixel landscape for the space around the console. Repaint only on
// resize, using the same islands and stars each time.
export function paintSky(canvas) {
  function draw() {
    const scale = Math.max(2, Math.round(innerHeight / 335));
    const width = canvas.width = Math.ceil(innerWidth / scale);
    const height = canvas.height = Math.ceil(innerHeight / scale);
    const ctx = canvas.getContext('2d');
    let seed = 0x5ca7;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    function box(x, y, w, h, color) {
      ctx.fillStyle = color;
      ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
    }
    function wash(top, bottom, colors) {
      const paint = ctx.createLinearGradient(0, top, 0, bottom);
      colors.forEach((color, i) => paint.addColorStop(i / (colors.length - 1), color));
      box(0, top, width, bottom - top, paint);
    }

    const sea = Math.round(height * 0.72);
    wash(0, sea, ['#0a132b', '#162348', '#2d3e6d', '#585785', '#be7886']);
    for (let i = 0; i < width * height / 540; i++) {
      const x = random() * width, y = random() * sea * 0.77;
      const bright = random();
      box(x, y, 1, 1, bright > 0.91 ? '#fff1bc' : bright > 0.5 ? '#9cb8de99' : '#848ed755');
      if (bright > 0.97) {
        box(x - 1, y, 3, 1, '#ffedd435');
        box(x, y - 1, 1, 3, '#ffedd435');
      }
    }
    for (let i = 0; i < 22; i++) {
      const x = random() * width, y = (0.45 + random() * 0.5) * sea;
      for (let j = 0; j < 7; j++) {
        box(x + random() * 33, y + random() * 7, 6 + random() * 23, 1 + random() * 2, '#ff9e9714');
      }
    }
    wash(sea, height, ['#565883', '#29395c', '#0a132a', '#060d20']);
    for (let i = 0; i < width; i++) {
      box(random() * width, sea + random() * height * 0.14, 1 + 9 * random(), 1, '#f4af9e28');
    }
    function pine(x, y, size, color) {
      box(x, y - size, 1, size, color);
      for (let row = 3; row < size * 0.89; row++) {
        const side = Math.floor(0.21 * row * (0.5 + (row % 7) / 10));
        box(x - side, y - size + row, side * 2 + 1, 1, color);
      }
    }
    // Break up each ridge with stone ledges, gaps and spruce silhouettes.
    for (const side of [-1, 1]) {
      const left = side < 0;
      for (let layer = 0; layer < 3; layer++) {
        const color = ['#454973', '#263656', '#101e39'][layer];
        const reach = width * (0.44 - 0.095 * layer);
        let offset = 0;
        for (let i = 0; i < reach; i += 2) {
          const x = left ? i : width - 2 - i;
          if (random() < 0.36) offset = offset * 0.8 + (random() - 0.5) * 8;
          const top = sea - height * (0.18 - layer * 0.03) * (1 - i / reach);
          const ledge = top + layer * 4 + 7 * Math.sin(i * 0.07 + layer * 3 + side) + offset;
          box(x, ledge, 2, Math.max(0, sea + layer * 4 + 1 - ledge), color);
          if (random() < 0.35) pine(x, ledge + 2, 5 + random() * (7 + layer * 5), color);
        }
      }
      const edge = Math.floor(width * 0.26);
      for (let i = 0; i < edge; i += 3) {
        const x = left ? i : width - 3 - i;
        const y = height * (0.79 + 0.22 * i / edge) + Math.sin(i * 0.09) * 5 + random() * 4;
        box(x, y, 3, height - y, '#09132a');
        if (random() < 0.28) pine(x, y + 3, 6 + random() * 25, '#09132a');
      }
      for (let i = 0; i < 6; i++) {
        const x = random() * Math.min(48, width * 0.13);
        pine(left ? x : width - x, height * 0.9, height * (0.3 + random() * 0.22 - x * 0.003), '#09132a');
      }
    }
    wash(Math.round(height * 0.77), height, ['#080f2100', '#060f24dd', '#060e20']);
  }

  draw();
  window.addEventListener('resize', draw);
}
