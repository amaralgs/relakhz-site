// Campo de partículas do hero: calmo, na paleta do objetivo, segue o ponteiro/dedo e "respira" com o som.
// Sem DOM no import. Limites: <= 30 quadros/s, poucas partículas, para ao esconder a aba.
import { chooseParticleCount, shouldAnimate, shouldReseed } from './logic.js';

const FRAME_MS = 1000 / 30;

function hexToRgb(hex) {
  const m = /^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec((hex || '').trim());
  return m ? [parseInt(m[1], 16), parseInt(m[2], 16), parseInt(m[3], 16)] : [150, 185, 230];
}

export function startField(canvas, { palette, getLevel, reducedMotion }) {
  const g = canvas.getContext('2d');
  let w = 0;
  let h = 0;
  let colors = { wave: hexToRgb(palette.wave), glow: hexToRgb(palette.glow), top: hexToRgb(palette.top) };
  let particles = [];
  let raf = 0;
  let last = 0;
  const pointer = { x: -9999, y: -9999 };
  let intersecting = true;

  function seed() {
    const n = chooseParticleCount(w, reducedMotion);
    particles = Array.from({ length: n }, () => ({
      x: Math.random() * w, y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.25, vy: (Math.random() - 0.5) * 0.25,
      r: 1 + Math.random() * 2.2, ph: Math.random() * Math.PI * 2,
    }));
  }

  function resize() {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const prevW = w;
    w = rect.width;
    h = rect.height;
    canvas.width = Math.max(1, Math.round(w * dpr));
    canvas.height = Math.max(1, Math.round(h * dpr));
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (shouldReseed(prevW, w)) seed();
    draw(performance.now(), 0.35);
  }

  function draw(t, level) {
    g.clearRect(0, 0, w, h);
    const [gr, gg, gb] = colors.glow;
    const rad = Math.max(w, h) * (0.45 + 0.25 * level);
    const grad = g.createRadialGradient(w * 0.5, h * 0.55, 0, w * 0.5, h * 0.55, rad);
    grad.addColorStop(0, `rgba(${gr},${gg},${gb},${0.55 + 0.3 * level})`);
    grad.addColorStop(1, `rgba(${gr},${gg},${gb},0)`);
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
    const [r, gc, b] = colors.wave;
    for (const p of particles) {
      const a = 0.25 + 0.5 * (0.5 + 0.5 * Math.sin(t / 1800 + p.ph)) * (0.6 + 0.6 * level);
      g.beginPath();
      g.fillStyle = `rgba(${r},${gc},${b},${Math.min(a, 0.85)})`;
      g.arc(p.x, p.y, p.r * (1 + 0.5 * level), 0, Math.PI * 2);
      g.fill();
    }
  }

  function step(t) {
    raf = requestAnimationFrame(step);
    if (t - last < FRAME_MS) return;
    last = t;
    const measured = getLevel();
    const level = measured == null ? 0.5 + 0.5 * Math.sin(t / 2600) : measured;   // pulso suave sem analisador
    for (const p of particles) {
      const dx = pointer.x - p.x;
      const dy = pointer.y - p.y;
      const d = Math.hypot(dx, dy);
      if (d < 180 && d > 1) {
        const f = (1 - d / 180) * 0.03;
        p.vx += (dx / d) * f;
        p.vy += (dy / d) * f;
      }
      p.vx *= 0.985;
      p.vy *= 0.985;
      p.x += p.vx;
      p.y += p.vy;
      if (p.x < -10) p.x = w + 10;
      if (p.x > w + 10) p.x = -10;
      if (p.y < -10) p.y = h + 10;
      if (p.y > h + 10) p.y = -10;
    }
    draw(t, level);
  }

  function run() {
    if (!shouldAnimate({ hidden: document.hidden, intersecting, reducedMotion }) || raf) return;
    raf = requestAnimationFrame(step);
  }

  function halt() {
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
  }

  function sync() {
    if (shouldAnimate({ hidden: document.hidden, intersecting, reducedMotion })) run();
    else halt();
  }

  // Hero fora da tela (ex.: a pessoa rolou até o player durante uma sessão longa): sem animação, menos bateria.
  const observer = 'IntersectionObserver' in window
    ? new IntersectionObserver((entries) => { intersecting = entries[entries.length - 1].isIntersecting; sync(); })
    : null;
  if (observer) observer.observe(canvas);

  function onPointer(e) {
    const rect = canvas.getBoundingClientRect();
    pointer.x = e.clientX - rect.left;
    pointer.y = e.clientY - rect.top;
  }

  window.addEventListener('resize', resize);
  window.addEventListener('pointermove', onPointer, { passive: true });
  window.addEventListener('pointerdown', onPointer, { passive: true });
  document.addEventListener('visibilitychange', sync);
  resize();
  run();

  return {
    setPalette(p) {
      colors = { wave: hexToRgb(p.wave), glow: hexToRgb(p.glow), top: hexToRgb(p.top) };
      if (reducedMotion || !raf) draw(performance.now(), 0.35);
    },
    stop() {
      halt();
      if (observer) observer.disconnect();
      window.removeEventListener('resize', resize);
      window.removeEventListener('pointermove', onPointer);
      window.removeEventListener('pointerdown', onPointer);
      document.removeEventListener('visibilitychange', sync);
    },
  };
}
