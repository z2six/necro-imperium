// Live stage layers from the art pipeline (art/imported/frostgrave-fx/README.md): animated fire and lamp patches whose
// light power changes per frame, particle emitters (embers, smoke, snow, glints) and the Glimpse at a door.
// All coordinates are backdrop pixels; the scene passes the backdrop's screen offset (bx, by).
import { GLIMPSE_GAP } from '../content/keepsakes';

export interface FirePatch { id: string; kind: string; x: number; y: number; w: number; h: number; frames: number; fps: number; levels: number[]; light: [number, number]; colImg: HTMLImageElement; emImg: HTMLImageElement }
type Ramp = [number, string, number][];
export interface Emitter { id: string; kind: string; x?: number; y?: number; w?: number; h?: number; rate: number; life: [number, number]; vx?: [number, number]; vy?: [number, number];
  gravity?: number; sway?: [number, number]; ramp: Ramp; size: number | [number, number]; em: number; sort_y: number; cross?: number; mask?: string; pts?: Int16Array }
interface Glimpse { peek: GStrip & { clickable: number[]; hit_box: number[] }; startle: GStrip; keepsake: { x: number; y: number; img: HTMLImageElement } }
interface GStrip { x: number; y: number; w: number; h: number; frames: number; fps: number; colImg: HTMLImageElement; emImg: HTMLImageElement }
/** drifting mist wisps (bg_<id>.mist.json): sprites move in bands inside box [x0, y0, x1, y1], alpha x the grey mask */
interface MistBand { y: [number, number]; count: number; speed: [number, number]; alpha: number }
export interface Mist { box: [number, number, number, number]; sprites: HTMLImageElement[]; bands: MistBand[]; mask: HTMLCanvasElement }
export interface StageFx { fire: FirePatch[]; emitters: Emitter[]; glimpse: Glimpse | null; mist: Mist | null }

function img(src: string) { return new Promise<HTMLImageElement | null>(res => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = src; }); }
const json = (src: string) => fetch(src).then(r => r.ok ? r.json() : null).catch(() => null);

export async function loadStageFx(base: string, id: string): Promise<StageFx | null> {
  const dir = `${base}fx/${id}/`;
  const [fj, pj, gj, mj] = await Promise.all([json(`${dir}bg_${id}.fire.json`), json(`${dir}bg_${id}.particles.json`), json(`${dir}bg_${id}.glimpse.json`), json(`${dir}bg_${id}.mist.json`)]);
  if (!fj && !pj && !gj && !mj) return null;
  const fire: FirePatch[] = [];
  if (fj) for (const p of fj.patches) { const [c, e] = await Promise.all([img(dir + p.col), img(dir + p.em)]); if (c && e) fire.push({ ...p, colImg: c, emImg: e }); }
  const emitters: Emitter[] = [];
  if (pj) for (const em of pj.emitters as Emitter[]) {
    if (em.mask) {   // glints spawn on the white pixels of a mask
      const m = await img(dir + em.mask); if (!m) continue;
      const c = document.createElement('canvas'); c.width = m.width; c.height = m.height; const k = c.getContext('2d')!; k.drawImage(m, 0, 0);
      const d = k.getImageData(0, 0, m.width, m.height).data, pts: number[] = [];
      for (let i = 0; i < d.length; i += 4) if (d[i] > 200 && d[i + 3] > 200) { const p = i / 4; pts.push(p % m.width, Math.floor(p / m.width)); }
      em.pts = Int16Array.from(pts);
    }
    emitters.push(em);
  }
  let glimpse: Glimpse | null = null;
  if (gj) {
    const [pc, pe, sc, se, ki] = await Promise.all([img(dir + gj.peek.col), img(dir + gj.peek.em), img(dir + gj.startle.col), img(dir + gj.startle.em), img(dir + gj.keepsake.png)]);
    if (pc && pe && sc && se && ki) glimpse = { peek: { ...gj.peek, colImg: pc, emImg: pe }, startle: { ...gj.startle, colImg: sc, emImg: se }, keepsake: { x: gj.keepsake.x, y: gj.keepsake.y, img: ki } };
  }
  let mist: Mist | null = null;
  if (mj) {
    const [m, ...spr] = await Promise.all([img(dir + mj.mask), ...mj.sprites.map((s: { file: string }) => img(dir + s.file))]);
    if (m && spr.every(Boolean)) {
      // the mask's grey becomes alpha, cropped to the box
      const [x0, y0, x1, y1] = mj.box, w = x1 - x0, h = y1 - y0, c = document.createElement('canvas'); c.width = w; c.height = h;
      const k = c.getContext('2d')!; k.drawImage(m, -x0, -y0); const d = k.getImageData(0, 0, w, h);
      for (let i = 0; i < d.data.length; i += 4) { d.data[i + 3] = d.data[i] * d.data[i + 3] / 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = 0; }
      k.putImageData(d, 0, 0);
      mist = { box: mj.box, sprites: spr as HTMLImageElement[], bands: mj.bands, mask: c };
    }
  }
  return { fire, emitters, glimpse, mist };
}

interface Wisp { s: HTMLImageElement; x: number; y: number; v: number; a: number }
const WISP_FADE = 2;   // seconds of fade in and out at the wrap

interface Pt { e: Emitter; x: number; y: number; vx: number; vy: number; t: number; life: number; ph: number; cross: boolean }
const rnd = (r: [number, number] | undefined, d = 0) => r ? r[0] + Math.random() * (r[1] - r[0]) : d;
function rampAt(r: Ramp, k: number): [string, number] { let c = r[0]; for (const s of r) if (s[0] <= k) c = s; return [c[1], c[2]]; }

/** runs one stage's live layers; reset when the backdrop changes */
export class StageFxRunner {
  pf: { f: number; t: number; hold: number }[];
  pts: Pt[] = []; acc: number[];
  g = { mode: 'idle' as 'idle' | 'peek' | 'startle' | 'done', t: 0, next: rnd(GLIMPSE_GAP) * .5 };
  wisps: Wisp[] = []; mc: HTMLCanvasElement | null = null;
  constructor(public fx: StageFx) {
    this.pf = fx.fire.map(p => ({ f: Math.floor(Math.random() * p.frames), t: 0, hold: 0 }));
    const M = fx.mist;
    if (M) {
      const W = M.box[2] - M.box[0]; let n = 0;
      for (const b of M.bands) for (let i = 0; i < b.count; i++, n++) {
        const s = M.sprites[Math.floor(Math.random() * M.sprites.length)];
        this.wisps.push({ s, x: -s.width + Math.random() * (W + s.width), y: Math.round(rnd(b.y) - M.box[1] - s.height / 2), v: rnd(b.speed) * (n % 2 ? -1 : 1), a: b.alpha });
      }
      this.mc = document.createElement('canvas'); this.mc.width = W; this.mc.height = M.box[3] - M.box[1];
    }
    this.acc = fx.emitters.map(() => 0);
    // pre-fill the snow so it doesn't start empty
    fx.emitters.forEach(e => { if (e.kind === 'snow') for (let i = 0; i < e.rate * 8; i++) { const p = this.spawn(e); p.t = Math.random() * 8; p.x += p.vx * p.t; p.y += p.vy * p.t; if (p.y < 480) this.pts.push(p); } });
  }
  /** the light power of the patch that drives a lights.json light at world (wx, wy), else 1 */
  level(wx: number, wy: number) {
    for (let i = 0; i < this.fx.fire.length; i++) { const p = this.fx.fire[i]; if (Math.abs(p.light[0] - wx) < 1.5 && Math.abs(p.light[1] - wy) < 1.5) return p.levels[this.pf[i].f] ?? 1; }
    return 1;
  }
  spawn(e: Emitter): Pt {
    let x: number, y: number;
    if (e.pts && e.pts.length) { const i = Math.floor(Math.random() * e.pts.length / 2) * 2; x = e.pts[i]; y = e.pts[i + 1]; }
    else { x = (e.x ?? 0) + Math.random() * (e.w ?? 1); y = (e.y ?? 0) + Math.random() * (e.h ?? 1); }
    return { e, x, y, vx: rnd(e.vx), vy: rnd(e.vy), t: 0, life: rnd(e.life, 1), ph: Math.random() * 6.28, cross: Math.random() < (e.cross ?? 0) };
  }
  step(dt: number, reduce: boolean, quality: string, glimpseOn = false) {
    this.fx.fire.forEach((p, i) => { const s = this.pf[i]; if (reduce) return; s.t += dt; const fd = 1 / p.fps;
      while (s.t >= fd) { s.t -= fd; if (s.hold > 0) { s.hold--; continue; } s.f = (s.f + 1) % p.frames; if (Math.random() < .08) s.hold = 1 + Math.floor(Math.random() * 2); } });
    if (this.fx.mist && !reduce) { const W = this.mc!.width;
      for (const w of this.wisps) { w.x += w.v * dt; if (w.v > 0 && w.x > W) w.x = -w.s.width; else if (w.v < 0 && w.x < -w.s.width) w.x = W; } }
    const k = reduce ? 0 : quality === 'low' ? .35 : quality === 'med' ? .7 : 1;
    this.fx.emitters.forEach((e, i) => { this.acc[i] += e.rate * k * dt; while (this.acc[i] >= 1) { this.acc[i]--; this.pts.push(this.spawn(e)); } });
    for (const p of this.pts) { p.t += dt; p.vy += (p.e.gravity ?? 0) * dt; p.x += p.vx * dt; p.y += p.vy * dt; }
    this.pts = this.pts.filter(p => p.t < p.life && p.y < 482 && p.y > -20);
    if (this.pts.length > 1400) this.pts.splice(0, this.pts.length - 1400);
    // the Glimpse (MGDD §18b): the peek plays often while it is drawn here and not caught; a zoomed-in tap startles it
    const g = this.g, G = this.fx.glimpse; g.t += dt; if (!G) return;
    if (g.mode === 'idle' && g.t >= g.next && !reduce && glimpseOn) { g.mode = 'peek'; g.t = 0; }
    else if (g.mode === 'peek' && g.t >= G.peek.frames / G.peek.fps) { g.mode = 'idle'; g.t = 0; g.next = rnd(GLIMPSE_GAP); }
    else if (g.mode === 'startle' && g.t >= G.startle.frames / G.startle.fps) { g.mode = 'done'; g.t = 0; }
    else if (g.mode === 'done' && g.t >= 6) { g.mode = 'idle'; g.t = 0; g.next = rnd(GLIMPSE_GAP); }
  }
  /** a tap at backdrop pixel (px, py): true when it catches the peeking Glimpse (a clickable frame, inside its hit box) */
  tap(px: number, py: number) {
    const G = this.fx.glimpse, g = this.g; if (!G || g.mode !== 'peek') return false;
    const f = Math.floor(g.t * G.peek.fps), [hx, hy, hw, hh] = G.peek.hit_box, pad = 4;
    if (!G.peek.clickable.includes(f) || px < hx - pad || px > hx + hw + pad || py < hy - pad || py > hy + hh + pad) return false;
    g.mode = 'startle'; g.t = 0; return true;
  }
  /** fire patches and the Glimpse: right after the backdrop */
  drawUnder(x: CanvasRenderingContext2D, e: CanvasRenderingContext2D, bx: number, by: number) {
    this.fx.fire.forEach((p, i) => { const f = this.pf[i].f;
      x.drawImage(p.colImg, f * p.w, 0, p.w, p.h, bx + p.x, by + p.y, p.w, p.h); e.drawImage(p.emImg, f * p.w, 0, p.w, p.h, bx + p.x, by + p.y, p.w, p.h); });
    // mist wisps: drawn into the box, cut by the mask, then laid over the backdrop (behind the lane)
    const M = this.fx.mist, mc = this.mc;
    if (M && mc) {
      const k = mc.getContext('2d')!, W = mc.width; k.imageSmoothingEnabled = false;
      k.globalCompositeOperation = 'source-over'; k.clearRect(0, 0, W, mc.height);
      for (const w of this.wisps) { const span = Math.abs(w.v) * WISP_FADE;
        k.globalAlpha = w.a * Math.max(0, Math.min(1, (w.x + w.s.width) / span, (W - w.x) / span)); k.drawImage(w.s, Math.round(w.x), w.y); }
      k.globalAlpha = 1; k.globalCompositeOperation = 'destination-in'; k.drawImage(M.mask, 0, 0); k.globalCompositeOperation = 'source-over';
      x.drawImage(mc, bx + M.box[0], by + M.box[1]);
    }
    const G = this.fx.glimpse, g = this.g; if (!G) return;
    const strip = g.mode === 'peek' ? G.peek : g.mode === 'startle' || g.mode === 'done' ? G.startle : null;
    if (strip) { const f = Math.min(strip.frames - 1, Math.floor(g.t * strip.fps));
      x.drawImage(strip.colImg, f * strip.w, 0, strip.w, strip.h, bx + strip.x, by + strip.y, strip.w, strip.h);
      e.drawImage(strip.emImg, f * strip.w, 0, strip.w, strip.h, bx + strip.x, by + strip.y, strip.w, strip.h); }
    // 'done' holds startle's last frame: the door shut and the chamberstick in the snow until it is collected
  }
  /** particles behind (front=false) or in front of (front=true) the fighters, split at row 470 */
  drawParticles(x: CanvasRenderingContext2D, e: CanvasRenderingContext2D, bx: number, by: number, front: boolean) {
    for (const p of this.pts) {
      if ((p.e.sort_y >= 470) !== front) continue;
      const k = p.t / p.life, [col, a] = rampAt(p.e.ramp, k); if (a <= 0) continue;
      const sz = Array.isArray(p.e.size) ? Math.round(p.e.size[0] + (p.e.size[1] - p.e.size[0]) * k) : p.e.size;
      const sw = p.e.sway ? Math.sin(p.t * p.e.sway[1] * 6.283 + p.ph) * p.e.sway[0] : 0;
      const px = Math.round(bx + p.x + sw), py = Math.round(by + p.y);
      x.globalAlpha = a; x.fillStyle = col; x.fillRect(px, py, sz, sz);
      const plus = p.cross && k > .25 && k < .55;
      if (plus) { x.fillRect(px - 1, py, 3, 1); x.fillRect(px, py - 1, 1, 3); }
      if (p.e.em > 0) { e.globalAlpha = a * p.e.em; e.fillStyle = col; e.fillRect(px, py, sz, sz); if (plus) { e.fillRect(px - 1, py, 3, 1); e.fillRect(px, py - 1, 1, 3); } }
    }
    x.globalAlpha = 1; e.globalAlpha = 1;
  }
}
