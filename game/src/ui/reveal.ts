// The Keepsake reveal (owner 2026-12-03): its own layer above the game and every UI (the toast sits above it).
// A breathing item sprite in front of two counter-rotating sets of multicolour rays, a pulsing glow, a shine sweep,
// item-specific particles, the name in the pixel font and a smaller flavour line. Tap to close.
import { KeepsakeDef, REVEAL_LOOK, RevealLook } from '../content/keepsakes';

/** placeholder pixel art until Art 2 delivers Keepsake sprites: one string per row, '.' = empty, letters index PAL */
const PLACEHOLDER: Record<string, { rows: string[]; pal: Record<string, string> }> = {
  chamberstick: {
    pal: { f: '#fff3b0', F: '#ffb43c', r: '#ff6a2a', w: '#2a1c18', c: '#f4ead2', C: '#c9bc9c', b: '#f6d27a', B: '#c8963c', d: '#7a5426', k: '#4a3018' },
    rows: [
      '.......f........',
      '......fFf.......',
      '......FrF.......',
      '......fFf.......',
      '.......w........',
      '......cCc.......',
      '......cCc.......',
      '......cCc.......',
      '......cCc.......',
      '......cCc.......',
      '.....bBBBd......',
      '.....kddddk.....',
      '..bbbbBBBBBdd...',
      '.bBBBBBBBBBBdd.b',
      'bBBBBBBBBBBBBdBd',
      '.dddddddddddd.dd',
      '..kkkkkkkkkk....',
    ],
  },
};
function placeholderSprite(id: string) {
  const P = PLACEHOLDER[id] ?? PLACEHOLDER.chamberstick, h = P.rows.length, w = P.rows[0].length;
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d')!;
  P.rows.forEach((row, y) => [...row].forEach((ch, i) => { const col = P.pal[ch]; if (col) { x.fillStyle = col; x.fillRect(i, y, 1, 1); } }));
  return c;
}

interface Mote { x: number; y: number; vx: number; vy: number; t: number; life: number; col: string; s: number; kind: 'sq' | 'star' }
const ease = (t: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3);
const back = (t: number) => { t = Math.min(1, Math.max(0, t)); const c = 2.2; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };

/** Art's sprite for a Keepsake (assets/keepsakes/<id>.png, MADD 2.7b), else the code placeholder */
function loadSprite(id: string): Promise<HTMLCanvasElement | HTMLImageElement> {
  return new Promise(res => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(placeholderSprite(id)); i.src = `./assets/keepsakes/${id}.png`; });
}
/** shows the reveal; resolves when the player closes it. One effect for every Keepsake: only REVEAL_LOOK, the sprite and the texts differ */
export async function revealKeepsake(k: KeepsakeDef, info: { rank: number; up: boolean; effect: string }, reduce: boolean): Promise<void> {
  const spr = await loadSprite(k.id);
  const look: RevealLook = REVEAL_LOOK[k.id] ?? REVEAL_LOOK.default;
  const host = document.getElementById('app')!;
  const el = document.createElement('div'); el.id = 'reveal';
  el.innerHTML = `<canvas></canvas><div class="rv-txt"><div class="rv-kick">${info.rank > 1 ? (info.up ? 'keepsake ranked up' : 'keepsake at its highest rank') : 'keepsake found'}</div>
    <div class="rv-name">${k.name}</div><div class="rv-pips">${Array.from({ length: k.cap }, (_, i) => `<i class="${i < info.rank ? 'on' : ''}"></i>`).join('')}</div>
    <div class="rv-eff">${info.effect}</div>${k.flavor ? `<div class="rv-flav">${k.flavor}</div>` : ''}</div><div class="rv-tap">tap to continue</div>`;
  host.appendChild(el);
  const cv = el.querySelector('canvas')!, x = cv.getContext('2d')!;
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  let W = 0, H = 0;
  const size = () => { W = window.innerWidth; H = window.innerHeight; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); cv.style.width = W + 'px'; cv.style.height = H + 'px'; };
  size(); window.addEventListener('resize', size);
  // the sprite's own silhouette in white, for the shine sweep and the pop flash
  const white = document.createElement('canvas'); white.width = spr.width; white.height = spr.height;
  { const w = white.getContext('2d')!; w.drawImage(spr, 0, 0); w.globalCompositeOperation = 'source-in'; w.fillStyle = '#fff'; w.fillRect(0, 0, spr.width, spr.height); }
  const shine = document.createElement('canvas'); shine.width = spr.width; shine.height = spr.height; const sx = shine.getContext('2d')!;
  // two ray sets: a slow wide back set and a quicker narrow front set turning the other way; lengths vary, each its own colour pair
  const mkRays = (n: number, w0: number, w1: number, l0: number, l1: number) => Array.from({ length: n }, (_, i) => ({
    a: (i / n) * Math.PI * 2 + (Math.random() - .5) * .18, w: w0 + Math.random() * (w1 - w0), len: l0 + Math.random() * (l1 - l0),
    ph: Math.random() * 6.28, c0: look.rays[i % look.rays.length], c1: look.rays[(i + 2) % look.rays.length] }));
  const backRays = mkRays(14, .16, .26, .82, 1), frontRays = mkRays(22, .05, .1, .55, .8);
  const motes: Mote[] = []; let acc = 0;
  const t0 = performance.now(); let closing = -1, raf = 0, last = t0;
  const spawn = (burst: boolean) => {
    const a = Math.random() * Math.PI * 2, r = burst ? 4 : 10 + Math.random() * 40, col = look.motes[Math.floor(Math.random() * look.motes.length)];
    const sp = burst ? 120 + Math.random() * 220 : 8 + Math.random() * 18;
    const m: Mote = { x: Math.cos(a) * r, y: Math.sin(a) * r, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, t: 0, life: burst ? .7 + Math.random() * .6 : 1.6 + Math.random() * 1.6, col, s: Math.random() < .3 ? 3 : 2, kind: Math.random() < (burst ? .35 : .25) ? 'star' : 'sq' };
    if (!burst && look.drift === 'rise') { m.vx = (Math.random() - .5) * 14; m.vy = -18 - Math.random() * 26; m.x = (Math.random() - .5) * 70; m.y = 10 + Math.random() * 30; }
    if (!burst && look.drift === 'fall') { m.vx = (Math.random() - .5) * 10; m.vy = 14 + Math.random() * 18; m.x = (Math.random() - .5) * 160; m.y = -90 - Math.random() * 40; }
    motes.push(m);
  };
  if (!reduce) for (let i = 0; i < 46; i++) spawn(true);
  const frame = (now: number) => {
    const t = (now - t0) / 1000, dt = Math.min(.05, (now - last) / 1000); last = now;
    const out = closing < 0 ? 1 : Math.max(0, 1 - (now - closing) / 280);
    x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, W, H);
    const cx = W / 2, cy = H * .4, R = Math.min(W, H) * .62, pop = reduce ? 1 : ease(t / .55), sc = reduce ? 1 : back(t / .5);
    x.globalAlpha = out;
    // dim the world behind, darker at the edges
    const vg = x.createRadialGradient(cx, cy, R * .1, cx, cy, Math.max(W, H) * .8);
    vg.addColorStop(0, `rgba(10,8,14,${.55 * pop})`); vg.addColorStop(1, `rgba(2,2,4,${.88 * pop})`); x.fillStyle = vg; x.fillRect(0, 0, W, H);
    x.globalCompositeOperation = 'lighter';
    const rays = (list: typeof backRays, spin: number, alpha: number) => {
      for (const r of list) {
        const a = r.a + spin, len = R * r.len * pop * (1 + (reduce ? 0 : Math.sin(t * 1.7 + r.ph) * .07)), hw = r.w / 2 * (1 + Math.sin(t * 1.1 + r.ph * 2) * .15);
        const g = x.createLinearGradient(cx, cy, cx + Math.cos(a) * len, cy + Math.sin(a) * len);
        g.addColorStop(0, r.c0); g.addColorStop(.45, r.c1); g.addColorStop(1, 'rgba(0,0,0,0)');
        x.globalAlpha = out * alpha * (.75 + .25 * Math.sin(t * 2.3 + r.ph));
        x.fillStyle = g; x.beginPath(); x.moveTo(cx, cy);
        x.lineTo(cx + Math.cos(a - hw) * len, cy + Math.sin(a - hw) * len);
        x.quadraticCurveTo(cx + Math.cos(a) * len * 1.04, cy + Math.sin(a) * len * 1.04, cx + Math.cos(a + hw) * len, cy + Math.sin(a + hw) * len);
        x.closePath(); x.fill();
      }
    };
    rays(backRays, reduce ? 0 : t * .16, .42); rays(frontRays, reduce ? 0 : -t * .34, .5);
    // the glow: a breathing core and a wide soft halo
    const br = 1 + (reduce ? 0 : Math.sin(t * 2.2) * .08);
    for (const [rr, a] of [[R * .22 * br, .95], [R * .55 * br, .45]] as [number, number][]) {
      const g = x.createRadialGradient(cx, cy, 0, cx, cy, rr * pop); g.addColorStop(0, look.glow); g.addColorStop(1, 'rgba(0,0,0,0)');
      x.globalAlpha = out * a; x.fillStyle = g; x.fillRect(cx - rr, cy - rr, rr * 2, rr * 2);
    }
    // the pop flash
    if (t < .5 && !reduce) { const f = 1 - t / .5; x.globalAlpha = out * f * .9; const g = x.createRadialGradient(cx, cy, 0, cx, cy, R * (.3 + t)); g.addColorStop(0, '#ffffff'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H); }
    // shock rings: one wide ring at the pop, then a soft small one with every breath
    if (!reduce) {
      const ring = (k: number, rmax: number, a: number, lw: number) => { if (k <= 0 || k >= 1) return; x.globalAlpha = out * a * (1 - k); x.strokeStyle = look.glow; x.lineWidth = lw * (1 - k * .6); x.beginPath(); x.arc(cx, cy, rmax * ease(k), 0, Math.PI * 2); x.stroke(); };
      ring(t / .8, R * .95, .9, 6); ring(((t - .9) % 2.8) / 1.4, R * .42, .35, 3);
    }
    // particles: the burst, then the item's own drift (embers rise, snow falls, motes orbit)
    if (!reduce && closing < 0) { acc += dt * look.rate; while (acc >= 1) { acc--; spawn(false); } }
    for (const m of motes) { m.t += dt; m.x += m.vx * dt; m.y += m.vy * dt; if (m.life < 1.4) { m.vx *= 1 - dt * 2.6; m.vy *= 1 - dt * 2.6; } }
    for (let i = motes.length - 1; i >= 0; i--) if (motes[i].t >= motes[i].life) motes.splice(i, 1);
    const px = Math.max(2, Math.round(Math.min(W, H) / 140));
    for (const m of motes) {
      const k = m.t / m.life, a = k < .15 ? k / .15 : 1 - (k - .15) / .85; x.globalAlpha = out * Math.max(0, a); x.fillStyle = m.col;
      const mx = Math.round(cx + m.x), my = Math.round(cy + m.y), s = m.s * px / 2;
      if (m.kind === 'star') { const l = s * (1.5 + Math.sin(m.t * 9) * .8); x.fillRect(mx - l, my - px / 4, l * 2, px / 2); x.fillRect(mx - px / 4, my - l, px / 2, l * 2); }
      else x.fillRect(mx - s / 2, my - s / 2, s, s);
    }
    x.globalCompositeOperation = 'source-over';
    // the item: whole pixels, a gentle breath (scale and bob) and a slight sway; a shine sweeps across it now and then
    const S = Math.max(4, Math.floor(Math.min(W, H) * .3 / Math.max(spr.width, spr.height)));
    const bs = sc * (1 + (reduce ? 0 : Math.sin(t * 2.2) * .035)), bob = reduce ? 0 : Math.sin(t * 1.6) * S * .35, rot = reduce ? 0 : Math.sin(t * 1.1) * .035;
    x.save(); x.translate(cx, cy + bob); x.rotate(rot); x.scale(bs, bs); x.imageSmoothingEnabled = false; x.globalAlpha = out;
    const dw = spr.width * S, dh = spr.height * S;
    x.globalAlpha = out * .35; x.filter = `blur(${S}px)`; x.drawImage(white, -dw / 2, -dh / 2, dw, dh); x.filter = 'none';   // a soft white rim behind it
    x.globalAlpha = out; x.drawImage(spr, -dw / 2, -dh / 2, dw, dh);
    const sw = ((t + 1.6) % 2.6) / .7;
    if (!reduce && sw < 1) {   // the shine: a slanted band, cut to the sprite's shape
      sx.globalCompositeOperation = 'source-over'; sx.clearRect(0, 0, shine.width, shine.height); sx.drawImage(white, 0, 0);
      sx.globalCompositeOperation = 'source-in'; const bx = -6 + sw * (shine.width + 12);
      const g = sx.createLinearGradient(bx - 3, 1.5, bx + 3, -1.5);   // a short, nearly horizontal axis: a narrow slanted band g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.9)'); g.addColorStop(1, 'rgba(255,255,255,0)');
      sx.fillStyle = g; sx.fillRect(0, 0, shine.width, shine.height); x.drawImage(shine, -dw / 2, -dh / 2, dw, dh);
    }
    if (t < .35 && !reduce) { x.globalAlpha = out * (1 - t / .35); x.drawImage(white, -dw / 2, -dh / 2, dw, dh); }
    x.restore();
    if (out > 0) raf = requestAnimationFrame(frame);
  };
  raf = requestAnimationFrame(frame);
  // text under the sprite sits at 64% of the screen
  el.style.setProperty('--rvy', '59%');
  return new Promise(res => {
    const close = () => {
      if (closing >= 0 || performance.now() - t0 < 700) return;
      closing = performance.now(); el.classList.add('out');
      setTimeout(() => { cancelAnimationFrame(raf); window.removeEventListener('resize', size); el.remove(); res(); }, 300);
    };
    el.addEventListener('pointerup', close);
    setTimeout(close, 12000);
  });
}

