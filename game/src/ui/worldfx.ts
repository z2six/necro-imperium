// Live layer over the painted world map: biome particles, flickering lights and drifting fog, drawn on one canvas
// that covers the map image. Only the part of the map in view is simulated. Reduce motion turns it off; the low
// quality setting halves it.
import { WORLDMAP } from '../content/worldmap';

type P = { x: number; y: number; vx: number; vy: number; life: number; max: number; s: number; c: string; k: string; ph: number };
const KIND: Record<string, { n: number; cols: string[]; glow: boolean }> = {
  souls: { n: 10, cols: ['#6effcd', '#2be0a6'], glow: true },
  snow: { n: 60, cols: ['#ffffff', '#dfe8f2', '#c8d4e2'], glow: false },
  embers: { n: 34, cols: ['#ffb050', '#ff7a2a', '#ffe09a'], glow: true },
  ash: { n: 30, cols: ['#8a7a7a', '#5a4a4c', '#ff6a4a'], glow: false },
  fireflies: { n: 26, cols: ['#c8ff8a', '#9aff6a', '#6effcd'], glow: true },
  motes: { n: 28, cols: ['#fff0c0', '#ffd27a'], glow: true },
  sparks: { n: 30, cols: ['#ffb050', '#ffe09a', '#ff7a2a'], glow: true },
  dust: { n: 24, cols: ['#fff6e0', '#ffe0a0'], glow: true },
  lanterns: { n: 14, cols: ['#ffcf7a', '#ffb050'], glow: true },
};

export function startWorldFx(view: HTMLElement, box: HTMLElement, opts: { reduce: boolean; quality: string }) {
  if (opts.reduce) return;
  const cv = document.createElement('canvas'); cv.className = 'wm-fx'; box.insertBefore(cv, box.querySelector('img')?.nextSibling ?? null);
  const ctx = cv.getContext('2d'); if (!ctx) return;
  const dens = opts.quality === 'low' ? .5 : opts.quality === 'med' ? .75 : 1;
  const parts: P[] = [];
  let last = performance.now(), t = 0, raf = 0;
  const fit = () => { const r = box.getBoundingClientRect(); const dpr = Math.min(2, devicePixelRatio || 1); cv.width = Math.round(r.width * dpr); cv.height = Math.round(view.clientHeight * dpr); };
  fit();
  const spawn = (k: string, top: number, bottom: number, Hpx: number, Wpx: number, any: boolean): P => {
    const d = KIND[k], y = (top + Math.random() * (bottom - top)) * Hpx;
    const p: P = { x: Math.random() * Wpx, y, vx: 0, vy: 0, life: 0, max: 3 + Math.random() * 4, s: 1 + Math.random() * 1.5, c: d.cols[(Math.random() * d.cols.length) | 0], k, ph: Math.random() * 6.28 };
    const u = Wpx / WORLDMAP.w;  // one map pixel in css px
    if (k === 'snow') { p.vx = (-4 - Math.random() * 6) * u; p.vy = (8 + Math.random() * 8) * u; p.s = Math.random() < .2 ? 2 : 1; }
    else if (k === 'embers' || k === 'sparks') { p.vx = (Math.random() - .3) * 6 * u; p.vy = (-10 - Math.random() * 12) * u; p.max = 1.5 + Math.random() * 2; }
    else if (k === 'ash') { p.vx = (3 + Math.random() * 4) * u; p.vy = (2 + Math.random() * 3) * u; }
    else if (k === 'fireflies' || k === 'souls') { p.vx = (Math.random() - .5) * 3 * u; p.vy = (Math.random() - .5) * 3 * u; p.max = 4 + Math.random() * 4; }
    else if (k === 'motes' || k === 'dust') { p.vx = (Math.random() - .5) * 2 * u; p.vy = (-1 - Math.random() * 2) * u; p.max = 5 + Math.random() * 4; }
    else if (k === 'lanterns') { p.vx = (Math.random() - .5) * 1.5 * u; p.vy = (-3 - Math.random() * 3) * u; p.max = 6 + Math.random() * 4; p.s = 2; }
    if (!any) p.life = Math.random() * p.max;
    return p;
  };
  const frame = (now: number) => {
    if (!cv.isConnected) { cancelAnimationFrame(raf); return; }
    const dt = Math.min(.05, (now - last) / 1000); last = now; t += dt;
    const Wpx = box.clientWidth, Hpx = box.clientHeight, vt = view.scrollTop, vh = view.clientHeight;
    const dpr = cv.width / Math.max(1, Wpx), u = Wpx / WORLDMAP.w;
    if (Math.abs(cv.height - vh * dpr) > 2) fit();
    cv.style.top = `${vt}px`;
    ctx.setTransform(dpr, 0, 0, dpr, 0, -vt * dpr);
    ctx.clearRect(0, vt, Wpx, vh);
    // keep each visible zone stocked with its particles
    for (const z of WORLDMAP.fx.zones) {
      const top = z.top * Hpx, bot = z.bottom * Hpx;
      if (bot < vt - 40 || top > vt + vh + 40) continue;
      const visFrac = (Math.min(bot, vt + vh) - Math.max(top, vt)) / Math.max(1, vh);
      const want = Math.round(KIND[z.kind].n * dens * Math.max(0, visFrac));
      let have = 0; for (const p of parts) if (p.k === z.kind && p.y >= top && p.y <= bot) have++;
      for (let i = have; i < want; i++) parts.push(spawn(z.kind, Math.max(z.top, vt / Hpx), Math.min(z.bottom, (vt + vh) / Hpx), Hpx, Wpx, false));
    }
    // fog drifting across the borders between regions
    ctx.globalCompositeOperation = 'source-over';
    for (const z of WORLDMAP.fx.zones) {
      const y = z.top * Hpx; if (y < vt - 60 || y > vt + vh + 60) continue;
      for (let i = 0; i < 3; i++) {
        const x = ((t * (4 + i * 2) * u + i * Wpx * .4) % (Wpx * 1.6)) - Wpx * .3, r = Wpx * (.35 + i * .08);
        const g = ctx.createRadialGradient(x, y, 0, x, y, r);
        g.addColorStop(0, 'rgba(180,186,200,.10)'); g.addColorStop(1, 'rgba(180,186,200,0)');
        ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
      }
    }
    // lights breathe and flicker
    ctx.globalCompositeOperation = 'lighter';
    for (const [lx, ly, lr, c] of WORLDMAP.fx.lights) {
      const x = lx * Wpx, y = ly * Hpx; if (y < vt - 40 || y > vt + vh + 40) continue;
      const f = .5 + .25 * Math.sin(t * 7 + lx * 50) + .25 * Math.sin(t * 13.3 + ly * 90);
      const r = Math.max(6 * u, lr * Wpx) * (1.6 + f * .4);
      const g = ctx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, hexA(c, .16 + f * .12)); g.addColorStop(1, hexA(c, 0));
      ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
    // particles
    for (let i = parts.length - 1; i >= 0; i--) {
      const p = parts[i]; p.life += dt;
      if (p.life > p.max || p.y < vt - 60 || p.y > vt + vh + 60) { parts.splice(i, 1); continue; }
      if (p.k === 'fireflies' || p.k === 'souls') { p.vx += Math.sin(t * 2 + p.ph) * u * dt * 4; p.vy += Math.cos(t * 1.7 + p.ph) * u * dt * 4; }
      if (p.k === 'snow') p.x += Math.sin(t * 1.5 + p.ph) * u * dt * 3;
      p.x += p.vx * dt; p.y += p.vy * dt;
      if (p.x < -4) p.x += Wpx + 8; if (p.x > Wpx + 4) p.x -= Wpx + 8;
      const a = Math.min(1, p.life * 2, (p.max - p.life) * 1.5) * (p.k === 'fireflies' ? .5 + .5 * Math.sin(t * 5 + p.ph) : 1);
      const s = Math.max(1, Math.round(p.s * u));
      ctx.globalCompositeOperation = KIND[p.k].glow ? 'lighter' : 'source-over';
      ctx.globalAlpha = Math.max(0, a); ctx.fillStyle = p.c;
      ctx.fillRect(Math.round(p.x / u) * u, Math.round(p.y / u) * u, s, s);
      if (KIND[p.k].glow) { const X = Math.round(p.x / u) * u, Y = Math.round(p.y / u) * u; ctx.globalAlpha = Math.max(0, a) * .3; ctx.fillRect(X - s, Y, s, s); ctx.fillRect(X + s, Y, s, s); ctx.fillRect(X, Y - s, s, s); ctx.fillRect(X, Y + s, s, s); }
      ctx.globalAlpha = 1;
    }
    raf = requestAnimationFrame(frame);
  };
  raf = requestAnimationFrame(frame);
}

function hexA(h: string, a: number) {
  const n = parseInt(h.slice(1), 16);
  return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a.toFixed(3)})`;
}
