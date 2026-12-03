import { Anim, Assets, BG_MARGIN, SpriteMeta, bgFor } from './assets';
import { FORMS } from '../content/forms';
import { StageFxRunner } from './stagefx';
import { activeGlimpse } from '../core/glimpses';
import { Game } from '../core/game';
import { Ent, F, Ev, FOE_GONE } from '../core/battle';
import { REGIONS, ENEMY } from '../core/content';
import { fmt } from '../core/format';
/** elite wave leaders (UNLOCK_PLAN v3): placeholder tint until Art 2 sets one */
import { TRAIT_INFO } from '../content/traits';
const ELITE_TINT = 'sepia(.6) saturate(2.2) hue-rotate(-28deg) brightness(1.05)';

export const BW = 520, BH = 480, HZ = 330;
/** seconds the camera holds after a pan, and after a zoom (Balance 2026-12-03, owner-approved split timers, MGDD §18b) */
export const PAN_HOLD = 3.5, ZOOM_HOLD = 12;
/** the crypt's foot line: set back from the front edge so it stands mid-row in the built stages */
export const CRYPT_BASE = 470;   // owner 2026-11-30: keep the original placement
/** perspective gimmick: sprites grow a little the lower (nearer) they stand. Mild on purpose: far units stay readable */
export const DEPTH_FAR = 360, DEPTH_NEAR = 470, SCALE_FAR = .9, SCALE_NEAR = 1.08;
export const depthScale = (y: number) => SCALE_FAR + (SCALE_NEAR - SCALE_FAR) * Math.max(0, Math.min(1, (y - DEPTH_FAR) / (DEPTH_NEAR - DEPTH_FAR)));
interface P { x: number; y: number; vx: number; vy: number; life: number; max: number; col: string; size: number; em: number; kind: string; tx?: number; ty?: number; ax?: number }
interface FText { x: number; y: number; t: number; s: string; col: string; big: boolean }
interface Fx { kind: string; x: number; y: number; t: number; max: number; r: number; col: string; done?: boolean; seed?: number }

const JADE = '#6effcd', JADE_DIM = '#2be0a6', AMBER = '#ffbe6e', INK = '#e8ecf0';

export class Scene {
  sc = document.createElement('canvas'); ec = document.createElement('canvas'); lc = document.createElement('canvas'); shc = document.createElement('canvas');
  x: CanvasRenderingContext2D; e: CanvasRenderingContext2D; l: CanvasRenderingContext2D; o: CanvasRenderingContext2D;
  vw = 270; vh = 480; k = 4; camX = 0; camY = 0; time = 0;
  parts: P[] = []; texts: FText[] = []; fx: Fx[] = []; ground: Fx[] = []; weather: P[] = [];
  zoneAge = new WeakMap<object, number>();
  shake = 0; flash = 0; flashC = [1, 1, 1]; reduce = false; quality = 'high'; numbers = true;
  vfxCol = JADE; vfxDim = JADE_DIM;
  constructor(public A: Assets, public g: Game, public overlay: HTMLCanvasElement) {
    this.x = this.sc.getContext('2d')!; this.e = this.ec.getContext('2d')!; this.l = this.lc.getContext('2d')!; this.o = overlay.getContext('2d')!;
  }
  /** pinch-zoom (MGDD 18b, owner 2026-12-03: smooth with the fingers): a view transform on the battle canvases, screen =
   *  box + t + zoom * local (CSS px, origin top-left). main.ts applies it; css is the canvas box set by main.ts */
  zoom = 1; tx = 0; ty = 0; zoomHold = 0; baseK = 4; css = { top: 0, w: 412, h: 915, W: 412, H: 915 };
  static MAX_ZOOM = 3;
  layout(devW: number, devH: number) {
    const portrait = devH >= devW;
    this.baseK = portrait ? Math.max(1, Math.round(devW / 270)) : Math.max(1, Math.round(devH / 270), Math.ceil(devW / BW));
    const k = this.baseK;
    this.k = k; this.vw = Math.ceil(devW / k); this.vh = Math.ceil(devH / k);
    for (const c of [this.sc, this.ec, this.lc, this.shc]) { c.width = this.vw; c.height = this.vh; }
    for (const c of [this.x, this.e, this.l]) c.imageSmoothingEnabled = false;
    this.camX = Math.min(this.camX, this.maxCam); this.camY = BH - this.vh;
    this.weather = [];
  }
  get zoomed() { return this.zoom > 1.01; }
  /** a tap on the battlefield at fraction (fx, fy) of the battle canvas: catches a peeking Glimpse, only while zoomed in (MGDD §18b) */
  glimpseTap(fx: number, fy: number) {
    if (this.zoom < 1.15) return false;
    const reg = REGIONS[this.g.st.region], bgId = bgFor(reg.bg, this.g.st.wave), run = this.fxRun.get(bgId);
    if (!run || !activeGlimpse(this.g.st, reg.id, bgId)) return false;
    return run.tap(this.camX + fx * this.vw - this.bgL, this.camY + fy * this.vh);
  }
  /** set the zoom and offset, clamped so the canvas always covers the screen */
  setView(z: number, tx: number, ty: number) {
    const c = this.css; z = Math.max(1, Math.min(Scene.MAX_ZOOM, z));
    this.zoom = z;
    this.tx = Math.max(c.W - z * c.w, Math.min(0, tx));
    this.ty = Math.max(c.H - c.top - z * c.h, Math.min(-c.top, ty));
    if (z === 1) { this.tx = 0; this.ty = 0; }
  }
  get W() { return this.vw; }
  skies: Record<string, [string, string]> = {};
  /** average colour of the backdrop's top rows, used to extend the sky on tall screens */
  skyCol(id: string, img: HTMLImageElement): [string, string] {
    if (this.skies[id]) return this.skies[id];
    const c = document.createElement('canvas'); c.width = BW; c.height = 4; const x = c.getContext('2d')!; x.drawImage(img, 0, 0);
    const d = x.getImageData(0, 0, BW, 4).data; let r = 0, g = 0, b = 0; const n = d.length / 4;
    for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; }
    r /= n; g /= n; b /= n;
    return this.skies[id] = [`rgb(${r * .7 | 0},${g * .7 | 0},${b * .7 | 0})`, `rgb(${r | 0},${g | 0},${b | 0})`];
  }
  sx(x: number) { return Math.round(x - this.camX); }
  sy(y: number) { return Math.round(y - this.camY); }

  // ------------------------------------------------------------- sprites
  // ---- cast shadows: every sprite throws its own silhouette onto the ground, away from the scene's key light.
  // Parallel moonlight on a ground plane seen in perspective: shadows radiate on screen from the point on the horizon
  // under the moon, so each shadow's lean follows from where the sprite stands. Silhouettes go to one shadow canvas,
  // which is laid down at a single alpha so overlapping shadows don't stack.
  private sils = new Map<CanvasImageSource, HTMLCanvasElement>();
  sil(src: HTMLImageElement | HTMLCanvasElement) {
    let c = this.sils.get(src);
    if (!c) { c = document.createElement('canvas'); c.width = src.width; c.height = src.height; const k = c.getContext('2d')!;
      k.drawImage(src, 0, 0); k.globalCompositeOperation = 'source-in'; k.fillStyle = '#000'; k.fillRect(0, 0, c.width, c.height); this.sils.set(src, c); }
    return c;
  }
  /** screen offset of the shadow per pixel of height for a foot at (fx, fy) on screen: [kx, ky] */
  shadowK(fx: number, fy: number, key: { x: number; y: number; len: number }) {
    // the ground is seen at a low angle, so a shadow's run toward the camera is foreshortened to almost nothing while its
    // sideways run shows in full: shadows fan out left and right from under the light, longer the further off to the side
    const side = Math.max(-1.15, Math.min(1.15, (fx - key.x) / 170));
    return [side * key.len, .26 * key.len] as const;
  }
  /** draw a shear-projected shadow with `draw` (which paints in normal sprite space, foot at fy) */
  /** nearby point lights this frame (screen coords): torches, fires, lamps and braziers, with their live flicker */
  locals: { x: number; y: number; r: number; w: number }[] = [];
  castShadow(fx: number, fy: number, key: { x: number; y: number; len: number }, draw: (c: CanvasRenderingContext2D) => void, flat = 1, local = true) {
    const c = this.shc.getContext('2d')!, [kx, k0] = this.shadowK(fx, fy, key), ky = k0 * flat;
    const shear = (kx: number, ky: number) => { c.save(); c.translate(0, Math.round(fy)); c.transform(1, 0, -kx, -ky, 0, 0); c.translate(0, -Math.round(fy)); draw(c); c.restore(); };
    shear(kx, ky);
    if (!local) return;
    // each nearby fire throws a second, shorter shadow straight away from itself, as strong as the light is where the sprite
    // stands and flickering with the flame; the nearer the fire, the longer the shadow (at most the two strongest lights)
    type S = { kx: number; ky: number; w: number }; let a: S | null = null as S | null, b: S | null = null as S | null;
    for (const L of this.locals) {
      const dx = fx - L.x, dy = fy - L.y, d = Math.hypot(dx, dy * 1.3); if (d > L.r) continue;
      const w = L.w * (1 - d / L.r); if (w < .06) continue;
      const len = Math.min(1.5, .5 + 14 / Math.max(10, d)), n = Math.max(8, Math.hypot(dx, dy));
      const s = { kx: dx / n * len, ky: Math.max(-.15, dy / n * len * .4), w };
      if (!a || w > a.w) { b = a; a = s; } else if (!b || w > b.w) b = s;
    }
    for (const s of [a, b]) if (s) { c.globalAlpha = Math.min(.9, s.w * 1.5); shear(s.kx, s.ky); c.globalAlpha = 1; }
  }
  /** lay the shadow canvas onto the scene and clear it */
  flushShadows(a: number) {
    const c = this.shc.getContext('2d')!;
    this.x.globalAlpha = a; if (this.quality === 'high') this.x.filter = 'blur(.6px)'; this.x.drawImage(this.shc, 0, 0); this.x.filter = 'none'; this.x.globalAlpha = 1; c.clearRect(0, 0, this.vw, this.vh);
  }
  /** the animated necromancer: spawn on arrival, idle, cast (driven by the battle), hurt on crypt hits, death on a breach */
  hero: { s: string; t: number } = { s: 'spawn', t: 0 };
  heroFrame(cast: number): [string, number] {
    const H = this.A.hero!, h = this.hero, st = (n: string) => H.states[n], dur = (n: string) => st(n).frames / st(n).fps;
    if (h.s === 'death' && h.t > dur('death') + 1.2) this.hero = { s: 'spawn', t: 0 };       // he falls, lies a moment, then rises anew
    else if ((h.s === 'spawn' || h.s === 'hurt') && h.t >= dur(h.s)) this.hero = { s: 'idle', t: 0 };
    let s = this.hero.s, t = this.hero.t;
    if ((s === 'idle' || s === 'hurt') && cast > 0) { s = 'cast'; t = .5 - cast; }
    const S = st(s); let f = Math.floor(t * S.fps);
    if (s === 'idle') f = this.reduce ? 0 : Math.floor(this.time * S.fps) % S.frames;
    else f = S.loop ? f % S.frames : Math.min(S.frames - 1, f);
    return [s, f];
  }
  drawHero(ctx: CanvasRenderingContext2D, src: CanvasImageSource, s: string, f: number, fx: number, fy: number) {
    const H = this.A.hero!, S = H.states[s], k = depthScale(fy + this.camY);
    ctx.save(); ctx.translate(Math.round(fx), Math.round(fy)); ctx.scale(k, k);
    ctx.drawImage(src, f * H.w, S.row * H.h, H.w, H.h, -H.cx, -H.foot, H.w, H.h); ctx.restore();
  }
  // ---- animated unit forms (one row per state: idle, walk, attack with its hit frame, death, spawn, heal)
  fxRun = new Map<string, StageFxRunner>();
  formIdx = 0;   // dev preview: 0 = each unit's own form (the Catacombs pick), 1/2 = show every unit as B/C
  formOf(sprite: string, form = 0): Anim | null { const f = FORMS[sprite]; return f ? this.A.units[f[this.formIdx || form]] ?? this.A.units[f[0]] ?? null : null; }
  /** an entity's animation sheet: the undead's chosen form, or the living's own sheet (they face left as drawn) */
  animOf(en: Ent): Anim | null { return en.side === 0 ? this.formOf(en.sprite, en.form ?? 0) : this.A.foes?.[en.sprite] ?? null; }
  private atkSeen = new WeakMap<Ent, { prev: number; at: number; heal: boolean }>();
  /** which row and frame an animated unit shows now; null while hidden */
  unitFrame(en: Ent, an: Anim): [string, number] {
    const S = an.states, fr = (n: string, t: number, loop: boolean) => { const st = S[n]; const f = Math.floor(t * st.fps); return loop ? f % st.frames : Math.min(st.frames - 1, f); };
    if (en.state === 'dead') return ['death', fr('death', en.deadT, false)];
    if (en.rise && en.rise > 0) { const p = 1 - en.rise / (en.riseMax ?? .9); return ['spawn', Math.min(S.spawn.frames - 1, Math.floor(p * S.spawn.frames))]; }
    // the battle lands the blow (or looses the shot) the instant the attack timer is set: line that up with the hit frame
    let w = this.atkSeen.get(en); if (!w) { w = { prev: 0, at: -9, heal: false }; this.atkSeen.set(en, w); }
    if (en.atkT > w.prev + .01) { w.at = this.time; w.heal = !!en.healing; }
    w.prev = en.atkT;
    const row = w.heal && S.heal ? 'heal' : 'attack', A = S[row], hit = A.hit ?? S.attack.hit ?? 3;
    const post = hit + Math.floor((this.time - w.at) * A.fps);
    if (post < A.frames && !this.reduce) return [row, post];
    if (en.state === 'atk' && !this.reduce) { const hitT = hit / S.attack.fps; if (en.t < hitT) return ['attack', Math.max(0, Math.min(hit - 1, Math.floor((hitT - en.t) * S.attack.fps)))]; }
    if (en.state === 'walk') return ['walk', this.reduce ? 0 : fr('walk', en.animT, true)];
    return ['idle', this.reduce ? 0 : fr('idle', this.time + en.id * .37, true)];
  }
  drawAnim(ctx: CanvasRenderingContext2D, an: Anim, src: CanvasImageSource, st: string, f: number, fx: number, fy: number, k = depthScale(fy + this.camY)) {
    const S = an.states[st]; if (!S) return;
    ctx.save(); ctx.translate(Math.round(fx), Math.round(fy)); ctx.scale(k, k);
    ctx.drawImage(src, f * an.w, S.row * an.h, an.w, an.h, -an.cx, -an.foot, an.w, an.h); ctx.restore();
  }
  private whites = new Map<CanvasImageSource, HTMLCanvasElement>();
  whiteOf(src: HTMLImageElement) {
    let c = this.whites.get(src);
    if (!c) { c = document.createElement('canvas'); c.width = src.width; c.height = src.height; const k = c.getContext('2d')!;
      k.drawImage(src, 0, 0); k.globalCompositeOperation = 'source-in'; k.fillStyle = '#fff'; k.fillRect(0, 0, c.width, c.height); this.whites.set(src, c); }
    return c;
  }
  // ---- rim light: a 1-2 px coloured edge on the side of a sprite that faces a light (the scene's key light, from behind
  // and above, and the nearest fire). The edge is the silhouette minus itself shifted toward the light.
  rimC = document.createElement('canvas');
  /** rim style (owner picked 4 'glow only' on 2026-12-01): 0 current inner edge (additive), 1 soft (40%), 2 tinted (screen blend, no bloom),
   *  3 outer edge (a 1 px line just outside the sprite; sprite pixels untouched), 4 glow only (outer edge into bloom, no hard pixels) */
  rimStyle = 4;
  /** dev/comparison: replace the scene's key lights; noFire drops the warm rim from nearby fires */
  rimOverride: { keys: { x: number; y: number; dx?: number; dy?: number; col: string; a: number; w: number }[]; noFire?: boolean } | null = null;
  rim(fx: number, fy: number, hgt: number, keys: { x: number; y: number; dx?: number; dy?: number; col: string; a: number; w: number }[], draw: (c: CanvasRenderingContext2D, lx: number, ly: number) => void) {
    if (this.rimOverride) keys = this.rimOverride.keys;
    if (!keys.length || this.quality === 'low') return;
    const R = this.rimC; if (R.width !== 140) { R.width = 140; R.height = 120; }
    const c = R.getContext('2d')!, lx = 70, ly = 112, st = this.rimStyle, outer = st >= 3;
    const pass = (tx: number, ty: number, col: string, a: number, wpx: number, ux?: number, uy?: number) => {
      let dx = ux ?? tx - fx, dy = uy ?? ty - (fy - hgt * .5); const n = Math.hypot(dx, dy) || 1; dx = Math.round(dx / n * wpx); dy = Math.round(dy / n * wpx);
      if (!dx && !dy) return;
      c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, 140, 120);
      if (outer) { c.save(); c.translate(dx, dy); draw(c, lx, ly); c.restore(); } else draw(c, lx, ly);
      c.globalCompositeOperation = 'source-in'; c.fillStyle = col; c.fillRect(0, 0, 140, 120);
      c.globalCompositeOperation = 'destination-out';
      if (outer) draw(c, lx, ly); else { c.save(); c.translate(-dx, -dy); draw(c, lx, ly); c.restore(); }
      c.globalCompositeOperation = 'source-over';
      const X = Math.round(fx) - lx, Y = Math.round(fy) - ly;
      if (st === 4) { this.e.globalAlpha = Math.min(1, a * 1.3); this.e.drawImage(R, X, Y); this.e.globalAlpha = 1; return; }
      const k = st === 1 ? .4 : st === 2 ? .55 : st === 3 ? .75 : 1;
      this.x.globalCompositeOperation = st === 2 ? 'screen' : 'lighter'; this.x.globalAlpha = a * k; this.x.drawImage(R, X, Y);
      if (st === 0 || st === 3) { this.e.globalAlpha = a * k * .5; this.e.drawImage(R, X, Y); }
      this.x.globalCompositeOperation = 'source-over'; this.x.globalAlpha = 1; this.e.globalAlpha = 1;
    };
    for (const k of keys) if (k.a > .03) pass(k.x, k.y, k.col, k.a, k.w, k.dx, k.dy);
    if (this.rimOverride?.noFire) return;
    // the strongest fire nearby adds a warm rim on its side, fading with distance
    let best: { x: number; y: number; r: number; w: number } | null = null, bw = 0;
    for (const L of this.locals) { const d = Math.hypot(fx - L.x, (fy - L.y) * 1.3); if (d < L.r) { const w = L.w * (1 - d / L.r); if (w > bw) { bw = w; best = L; } } }
    if (best && bw > .08) pass(best.x, best.y - 10, '#ffb070', Math.min(.9, bw * 1.6), 1);
  }
  spr(ctx: CanvasRenderingContext2D, src: CanvasImageSource, m: SpriteMeta, fx: number, fy: number, o: { t?: number; mode?: string; atk?: number; wind?: boolean; alpha?: number; rot?: number; facing?: number; k?: number } = {}) {
    // scale about the foot point so the sprite stays planted where it stands
    const k = o.k ?? depthScale(fy + this.camY);
    if (Math.abs(k - 1) < .01) return this.sprAt(ctx, src, m, fx, fy, o);
    ctx.save(); ctx.translate(Math.round(fx), Math.round(fy)); ctx.scale(k, k); ctx.translate(-Math.round(fx), -Math.round(fy));
    this.sprAt(ctx, src, m, fx, fy, o); ctx.restore();
  }
  private sprAt(ctx: CanvasRenderingContext2D, src: CanvasImageSource, m: SpriteMeta, fx: number, fy: number, o: { t?: number; mode?: string; atk?: number; wind?: boolean; alpha?: number; rot?: number; facing?: number } = {}) {
    const x0 = Math.round(fx - m.cx), y0 = Math.round(fy - m.foot);
    ctx.globalAlpha = o.alpha ?? 1;
    if (o.rot) {
      ctx.save(); ctx.translate(Math.round(fx), Math.round(fy)); ctx.rotate(o.rot);
      ctx.drawImage(src, m.x, m.y, m.w, m.h, -m.cx, -m.foot, m.w, m.h); ctx.restore(); ctx.globalAlpha = 1; return;
    }
    const mode = o.mode ?? 'idle', t = o.t ?? 0, face = o.facing ?? 1;
    if (m.frames) {
      // authored frames: 0-1 idle, 2-5 walk, 6 windup, 7 strike, 8 follow-through, 9 recover
      let f = 0;
      if (o.atk && o.atk > 0) { const p = 1 - o.atk / .25; f = p < .4 ? 7 : p < .75 ? 8 : 9; }
      else if (o.wind) f = 6;
      else if (mode === 'walk') f = 2 + Math.floor(t * (m.anim === 'quad' ? 10 : m.anim === 'float' ? 5 : 8)) % 4;
      else f = Math.floor(t * (m.anim === 'float' ? 2 : 1.6)) % 2;
      if (this.reduce && f >= 2 && f <= 5) f = 0;
      ctx.drawImage(src, m.x + f * m.w, m.y, m.w, m.h, x0, y0, m.w, m.h);
      ctx.globalAlpha = 1; return;
    }
    const lunge = o.atk && o.atk > 0 ? Math.round(Math.sin((1 - o.atk / .25) * Math.PI) * 2) * face : 0;
    if (m.anim === 'float' || m.anim === 'icon' || m.anim === 'static') {
      const bob = m.anim === 'float' ? Math.round(Math.sin(t * 2.4) * 1.6) : 0;
      ctx.drawImage(src, m.x, m.y, m.w, m.h, x0 + lunge, y0 + bob - (m.anim === 'float' ? 3 : 0), m.w, m.h);
      ctx.globalAlpha = 1; return;
    }
    const L = m.legs - 0; const top = L, legsH = m.h - L;
    let bob = 0, sL = 0, sR = 0;
    if (mode === 'walk') {
      const ph = Math.sin(t * (m.anim === 'quad' ? 14 : 10));
      sL = Math.round(ph * 1.2); sR = -sL; bob = Math.abs(ph) > .6 ? -1 : 0;
    } else if (mode === 'idle' || mode === 'atk') bob = (Math.floor(t * 1.6) % 2 === 0) ? 0 : (m.anim === 'blob' ? 1 : 0);
    // upper body (lean into the strike)
    const lean = lunge;
    // when the torso bobs up, extend it downward by the same amount so the hip row fills the gap
    const ext = bob < 0 ? -bob : 0;
    ctx.drawImage(src, m.x, m.y, m.w, top + ext, x0 + lean, y0 + bob, m.w, top + ext);
    if (m.anim === 'quad') {
      const q = Math.max(1, Math.floor(m.w / 4));
      for (let i = 0; i < 4; i++) {
        const s = i % 2 === 0 ? sL : sR;
        const w = i === 3 ? m.w - q * 3 : q;
        ctx.drawImage(src, m.x + i * q, m.y + top, w, legsH, x0 + i * q + Math.round(lunge * .5), y0 + top + Math.min(0, s), w, legsH);
      }
    } else {
      const cx = m.cx;
      ctx.drawImage(src, m.x, m.y + top, cx, legsH, x0 + sL + Math.round(lunge * .5), y0 + top, cx, legsH);
      ctx.drawImage(src, m.x + cx, m.y + top, m.w - cx, legsH, x0 + cx + sR + Math.round(lunge * .5), y0 + top, m.w - cx, legsH);
    }
    ctx.globalAlpha = 1;
  }

  // ------------------------------------------------------------- events -> vfx
  consume(evs: Ev[]) {
    const g = this.g;
    for (const ev of evs) {
      switch (ev.t) {
        case 'hit':
          if (this.numbers && (ev.side === 1 || (ev.v ?? 0) > 0)) this.text(ev.x! + (Math.random() * 8 - 4), ev.y!, fmt(ev.v!), ev.side === 1 ? (ev.crit ? AMBER : INK) : '#ff8a7a', !!ev.crit);
          if (ev.crit) this.burstFx(ev.x!, ev.y! + 4, '#ffffff', 6);
          break;
        case 'swing': this.fx.push({ kind: 'slash', x: ev.x!, y: ev.y!, t: 0, max: .18, r: 9, col: '#bfffe8' }); break;
        case 'eswing': this.fx.push({ kind: 'eslash', x: ev.x!, y: ev.y!, t: 0, max: .18, r: 9, col: '#ffe0b0' }); break;
        case 'impact': this.burstFx(ev.x!, ev.y!, ev.s === 'soul' ? this.vfxCol : ev.s === 'holy' ? AMBER : '#e8ecf0', ev.s === 'soul' ? 5 : 3); break;
        case 'fdeath': {
          const n = Math.min(6, 2 + Math.floor(Math.log10(1 + (ev.v ?? 1))));
          for (let i = 0; i < n; i++) this.parts.push({ x: ev.x! + Math.random() * 8 - 4, y: ev.y! - 14 - Math.random() * 10, vx: (Math.random() - .5) * 40, vy: -30 - Math.random() * 30, life: 0, max: 1.1 + Math.random() * .4, col: this.vfxCol, size: 1, em: 1, kind: 'soul', tx: F.CIRCLE_X + 4, ty: F.CIRCLE_Y - 30 });
          if (this.numbers) this.text(ev.x! + 6, ev.y! - 34, '+' + fmt(ev.v!), JADE, false);
          if (ev.big) { this.shakeIt(6); this.flashIt([1, .95, .85], .35); }
          break;
        }
        case 'udeath': for (let i = 0; i < 6; i++) this.parts.push({ x: ev.x!, y: ev.y! - 10, vx: (Math.random() - .5) * 50, vy: -40 * Math.random(), life: 0, max: .6, col: '#c8ccd4', size: 1, em: 0, kind: 'chip', ax: 160 }); break;
        case 'harvest': this.fx.push({ kind: 'ring', x: ev.x!, y: ev.y!, t: 0, max: .6, r: 9, col: this.vfxCol }); break;
        case 'summon':
          if (ev.big) { this.fx.push({ kind: 'ring', x: ev.x!, y: ev.y! - 8, t: 0, max: .6, r: 7, col: this.vfxCol }); for (let i = 0; i < 6; i++) this.parts.push({ x: ev.x! + Math.random() * 10 - 5, y: ev.y! - Math.random() * 6, vx: 0, vy: -20 - Math.random() * 20, life: 0, max: .7, col: this.vfxCol, size: 1, em: 1, kind: 'spark' }); }
          else {
            this.ground.push({ kind: 'mound', x: ev.x!, y: ev.y!, t: 0, max: 2.2, r: 0, col: '' });
            const dirt = this.dirtCol();
            for (let i = 0; i < 9; i++) this.parts.push({ x: ev.x! + Math.random() * 12 - 6, y: ev.y! - 1, vx: (Math.random() - .5) * 50, vy: -35 - Math.random() * 45, life: 0, max: .5 + Math.random() * .3, col: dirt[i % dirt.length], size: Math.random() < .3 ? 2 : 1, em: 0, kind: 'chip', ax: 220 });
            this.fx.push({ kind: 'ring', x: ev.x!, y: ev.y!, t: 0, max: .5, r: 6, col: this.vfxDim });
          }
          break;
        case 'spell': this.spellFx(ev); break;
        case 'explode': this.burstFx(ev.x!, ev.y! - 8, '#ffc070', 14); this.fx.push({ kind: 'boom', x: ev.x!, y: ev.y!, t: 0, max: .5, r: 26, col: '#ffb060' }); this.shakeIt(4); break;
        case 'crypthit': if (this.hero.s === 'idle' || this.hero.s === 'hurt') this.hero = { s: 'hurt', t: 0 }; if (Math.random() < .5) this.shakeIt(1.5); this.burstFx(ev.x! + 4, ev.y!, '#ffd0a0', 3); break;
        case 'wallhit': this.burstFx(ev.x! + 3, ev.y!, '#e8ecf0', 3); break;
        case 'heal': this.text(ev.x!, ev.y!, '+' + fmt(ev.v!), '#9affdc', false); this.fx.push({ kind: 'ring', x: ev.x!, y: ev.y! + 20, t: 0, max: .4, r: 6, col: '#9affdc' }); break;
        case 'eheal': this.fx.push({ kind: 'ring', x: ev.x!, y: ev.y! + 20, t: 0, max: .5, r: 7, col: AMBER }); break;
        case 'boss': this.flashIt([1, .85, .6], .25); this.shakeIt(3); break;
        case 'enrage': this.flashIt([1, .4, .3], .3); break;
        case 'bosskill': this.flashIt([1, 1, 1], .5); this.shakeIt(8); break;
        case 'region': this.flashIt([0, 0, 0], .8); break;
        case 'retreat': this.hero = { s: 'death', t: 0 }; this.flashIt([.4, 0, 0], .45); this.shakeIt(5); break;
        case 'miss': this.text(ev.x!, ev.y!, 'miss', '#8a96a6', false); break;
        case 'crumble': for (let i = 0; i < 5; i++) this.parts.push({ x: ev.x!, y: ev.y! - 8, vx: (Math.random() - .5) * 30, vy: -20 * Math.random(), life: 0, max: .5, col: '#a0a8b4', size: 1, em: 0, kind: 'chip', ax: 160 }); break;
      }
    }
    void g;
  }
  text(x: number, y: number, s: string, col: string, big: boolean) { if (this.texts.length < 60) this.texts.push({ x, y, s, col, big, t: 0 }); }
  burstFx(x: number, y: number, col: string, n: number) {
    if (this.quality === 'low') n = Math.ceil(n / 2);
    for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, s = 30 + Math.random() * 50; this.parts.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s * .7, life: 0, max: .25 + Math.random() * .2, col, size: 1, em: 1, kind: 'spark' }); }
  }
  shakeIt(v: number) { if (!this.reduce) this.shake = Math.max(this.shake, v); }
  flashIt(c: number[], v: number) { if (this.reduce) v *= .3; this.flashC = c; this.flash = Math.max(this.flash, v * .5); }
  dirtCol() { const r = REGIONS[this.g.st.region].bg; return r === 'frost' ? ['#c8d0da', '#8a94a2', '#5a6270'] : r === 'ash' ? ['#5a4c42', '#3a302a', '#7a6a5a'] : ['#4a3a3a', '#2e2424', '#6a5050']; }
  spellFx(ev: Ev) {
    const col = this.vfxCol;
    if (ev.s === 'burst') {
      const r = ev.r ?? 38;
      this.fx.push({ kind: 'soulburst', x: ev.x!, y: ev.y!, t: 0, max: 1.1, r, col });
      this.ground.push({ kind: 'scorch', x: ev.x!, y: ev.y!, t: 0, max: 3.2, r: r * .55, col, seed: Math.random() * 1000 });
      // souls rush inward before the detonation
      for (let i = 0; i < 22; i++) { const a = Math.random() * 6.283, d = r * (.8 + Math.random() * .5); this.parts.push({ x: ev.x! + Math.cos(a) * d, y: ev.y! - 10 + Math.sin(a) * d * .45, vx: 0, vy: 0, life: 0, max: .16, col, size: 1, em: 1, kind: 'soul', tx: ev.x!, ty: ev.y! - 10 }); }
    } else if (ev.s === 'raise') {
      this.fx.push({ kind: 'circle', x: ev.x!, y: ev.y!, t: 0, max: 1, r: 40, col });
    } else if (ev.s === 'plague') {
      for (let i = 0; i < 10; i++) this.parts.push({ x: ev.x! + Math.random() * 20 - 10, y: ev.y! - 30 - Math.random() * 10, vx: (Math.random() - .5) * 20, vy: 40 + Math.random() * 30, life: 0, max: .4, col: '#7aff9a', size: 2, em: .8, kind: 'spark' });
    } else if (ev.s === 'wall') {
      this.shakeIt(4);
      const dirt = this.dirtCol();
      for (let i = 0; i < 26; i++) this.parts.push({ x: ev.x! + Math.random() * 10 - 5, y: F.Y0 + Math.random() * (F.Y1 - F.Y0), vx: (Math.random() - .5) * 40, vy: -30 - Math.random() * 50, life: 0, max: .6, col: dirt[i % 3], size: Math.random() < .3 ? 2 : 1, em: 0, kind: 'chip', ax: 200 });
    }
  }
  /** pixel ellipse fill (row spans), used for pools, decals and cores */
  oval(ctx: CanvasRenderingContext2D, cx: number, cy: number, rx: number, ry: number) {
    rx = Math.max(.5, rx); ry = Math.max(.5, ry);
    for (let dy = -Math.floor(ry); dy <= Math.floor(ry); dy++) { const w = Math.round(rx * Math.sqrt(Math.max(0, 1 - (dy / ry) ** 2))); if (w > 0) ctx.fillRect(Math.round(cx - w), Math.round(cy + dy), w * 2, 1); }
  }
  drawGround(f: Fx, SX: (v: number) => number, SY: (v: number) => number) {
    const x = this.x, e = this.e, k = f.t / f.max;
    if (f.kind === 'mound') {
      const m = this.A.meta.mound; if (!m) return;
      x.globalAlpha = Math.min(1, (1 - k) * 2.5);
      x.drawImage(this.A.atlas, m.x, m.y, m.w, m.h, SX(f.x - m.w / 2), SY(f.y - m.h + 2), m.w, m.h);
    } else if (f.kind === 'scorch' && f.t > .14) {
      const a = Math.min(1, (1 - k) * 2);
      x.globalAlpha = .55 * a; x.fillStyle = '#05080a'; this.oval(x, SX(f.x), SY(f.y), f.r, f.r * .32);
      x.globalAlpha = .35 * a; this.oval(x, SX(f.x), SY(f.y), f.r * 1.3, f.r * .42);
      // embers flicker in the burnt ground
      for (let i = 0; i < 14; i++) {
        const h = Math.sin((f.seed ?? 0) + i * 12.9898) * 43758.5453, u = h - Math.floor(h), v = (h * 7.13) - Math.floor(h * 7.13);
        const a2 = u * 6.283, d = Math.sqrt(v) * f.r;
        const on = Math.sin(this.time * 9 + i * 3) > .2 - k;
        if (!on) continue;
        e.globalAlpha = a * .9; e.fillStyle = f.col; e.fillRect(SX(f.x + Math.cos(a2) * d), SY(f.y + Math.sin(a2) * d * .32), 1, 1);
        x.globalAlpha = a; x.fillStyle = '#bfffe8'; x.fillRect(SX(f.x + Math.cos(a2) * d), SY(f.y + Math.sin(a2) * d * .32), 1, 1);
      }
    }
    x.globalAlpha = 1; e.globalAlpha = 1;
  }

  // ------------------------------------------------------------- frame
  /** camera: free horizontal pan by drag; after a few idle seconds it eases back to follow the fighting */
  manualT = 0; lastRegion = -1;
  /** the backdrop's extent in world units: 0..520 for a classic one, -BG_MARGIN..(width - BG_MARGIN) for a wide one */
  bgL = 0; bgR = BW;
  get minCam() { return this.bgL; }
  get maxCam() { return Math.max(this.bgL, this.bgR - this.vw); }
  clampCam(v: number) { return Math.max(this.minCam, Math.min(this.maxCam, v)); }
  pan(dx: number) { this.camX = this.clampCam(this.camX + dx); this.manualT = PAN_HOLD; if (this.zoomed) this.zoomHold = ZOOM_HOLD; }
  /** start on the necromancer (owner 2026-11-30); the player drags freely from there */
  home() { this.camX = this.clampCam(F.NECRO_X - this.vw * .4); this.manualT = PAN_HOLD; }
  camTarget() {
    const b = this.g.battle;
    let front = F.HOLD_X; for (const u of b.units) if (u.state !== 'dead' && u.x > front) front = u.x;
    let foe = 1e9; for (const f of b.foes) if (f.state !== 'dead' && f.x < F.MARCH_X + 40 && f.x < foe) foe = f.x;
    const focus = foe < 1e9 ? (Math.max(front, foe - 60) + foe) / 2 : front;
    return this.clampCam(focus - this.vw * .5);
  }
  frame(dt: number, alpha: number) {
    const g = this.g, b = g.battle, A = this.A, x = this.x, e = this.e, l = this.l;
    this.time += dt;
    // camera holds (Balance 2026-12-03): a pan holds PAN_HOLD s; a zoom holds ZOOM_HOLD s (the Glimpse tap window is short),
    // then eases back out; the camera follows the fighting again only when fully zoomed out
    if (this.manualT > 0) this.manualT -= dt;
    if (this.zoom > 1) { this.zoomHold -= dt; if (this.zoomHold <= 0) { const z0 = this.zoom, z = z0 < 1.01 ? 1 : 1 + (z0 - 1) * Math.exp(-dt * 3), f = (z - 1) / (z0 - 1); this.setView(z, this.tx * f, this.ty * f); } }
    if (!this.zoomed && this.manualT <= 0) { const t = this.camTarget(); this.camX += (t - this.camX) * Math.min(1, dt * 1.2); }
    const reg = REGIONS[g.st.region];
    const bgId = bgFor(reg.bg, g.st.wave), bg = A.bg[bgId] ?? A.bg[reg.bg];
    const wide = bg.col.width > BW; this.bgL = wide ? -BG_MARGIN : 0; this.bgR = this.bgL + bg.col.width;
    if (this.lastRegion !== g.st.region) { this.lastRegion = g.st.region; this.home(); this.hero = { s: 'spawn', t: 0 }; }
    this.camX = this.clampCam(this.camX);
    const sh = this.shake > .1 ? (Math.random() - .5) * this.shake : 0, shy = this.shake > .1 ? (Math.random() - .5) * this.shake * .6 : 0;
    this.shake *= Math.pow(.02, dt); this.flash *= Math.pow(.05, dt);
    const camX = this.camX + sh, camY = this.camY + shy;
    // --- background
    x.globalCompositeOperation = 'source-over'; e.globalCompositeOperation = 'source-over';
    x.fillStyle = reg.bg === 'frost' ? '#141820' : reg.bg === 'ash' ? '#100e0e' : '#0e0a0c'; x.fillRect(0, 0, this.vw, this.vh);
    e.fillStyle = '#000'; e.fillRect(0, 0, this.vw, this.vh);
    const by = Math.round(-camY), bx = Math.round(this.bgL - camX);
    x.drawImage(bg.col, bx, by); e.drawImage(bg.em, bx, by);
    // live stage layers: animated fire and lamp pools, the Glimpse at its door
    let run = bg.fx ? this.fxRun.get(bgId) : undefined;
    if (bg.fx && !run) { run = new StageFxRunner(bg.fx); this.fxRun.set(bgId, run); }
    if (run) { run.step(dt, this.reduce, this.quality, !!activeGlimpse(g.st, reg.id, bgId)); run.drawUnder(x, e, bx, by); }
    // tall portrait screens: extend the sky by stretching the top rows of the backdrop upward
    if (by > 0) {
      const top = this.skyCol(bgId, bg.col);
      const gr = x.createLinearGradient(0, 0, 0, by + 1); gr.addColorStop(0, top[0]); gr.addColorStop(1, top[1]);
      x.fillStyle = gr; x.fillRect(0, 0, this.vw, by + 1);
    }
    if (bg.moon) {    // the moon's glow: a smooth breathing halo on the emissive layer (bloomed in post), not pixel art
      const m = bg.moon, mx = bx + m.x, my = by + m.y, br = 1 + (this.reduce ? 0 : Math.sin(this.time * .6) * .06);
      for (const [rr, a] of [[m.r * 1.6, .55], [m.r * 4.5 * br, .28]] as [number, number][]) {
        const gr = e.createRadialGradient(mx, my, m.r * .6, mx, my, rr); gr.addColorStop(0, m.glow); gr.addColorStop(1, 'rgba(0,0,0,0)');
        e.globalCompositeOperation = 'lighter'; e.globalAlpha = a; e.fillStyle = gr; e.fillRect(mx - rr, my - rr, rr * 2, rr * 2);
      }
      e.globalAlpha = 1; e.globalCompositeOperation = 'source-over';
    }
    // light map
    l.globalCompositeOperation = 'source-over'; l.fillStyle = '#000'; l.fillRect(0, 0, this.vw, this.vh);
    l.globalCompositeOperation = 'lighter';
    const light = (wx: number, wy: number, r: number, col: string, a: number) => {
      const px = wx - camX, py = wy - camY; if (px < -r || px > this.vw + r || py < -r || py > this.vh + r) return;
      const gr = l.createRadialGradient(px, py, 0, px, py, r); gr.addColorStop(0, col); gr.addColorStop(1, 'rgba(0,0,0,0)');
      l.globalAlpha = a; l.fillStyle = gr; l.fillRect(px - r, py - r, r * 2, r * 2); l.globalAlpha = 1;
    };
    // the backdrop's own lights, live: fires flicker and swell, lamps breathe slowly (off with reduce motion)
    this.locals.length = 0;
    if (this.quality !== 'low') for (let i = 0; i < bg.lights.length; i++) {
      const [lx, ly, lr, lc, ls, kind] = bg.lights[i]; const t = this.time + i * 1.7;
      const lv = run ? run.level(lx, ly) : 0, f = run && lv !== 1 ? lv * .9 : this.reduce ? .85 : kind === 'fire' ? .78 + Math.sin(t * 9.1) * .08 + Math.sin(t * 13.7 + 1) * .07 + Math.sin(t * 3.3) * .07 : .88 + Math.sin(t * 1.4) * .12;
      if (!this.reduce) light(lx, ly, lr * (kind === 'fire' ? .55 + f * .25 : .6) * (lv && lv !== 1 ? .75 : 1), lc, Math.min(1, ls) * .42 * f);
      // fires and lamps also cast shadows on whatever stands near them
      this.locals.push({ x: lx - camX, y: ly - camY + (kind === 'fire' ? 4 : 10), r: Math.min(130, lr * 1.8), w: Math.min(1, ls) * (kind === 'fire' ? .65 : .4) * f });
    }
    const SX = (v: number) => Math.round(v - camX), SY = (v: number) => Math.round(v - camY);
    // --- crypt & dressing (grows with crypt heart)
    const M = A.meta, heart = g.st.structs.heart ?? 1;
    // key light: the moon if the backdrop has one, else a soft high light over the middle of the stage
    const key = bg.moon ? { x: SX(bg.moon.x + this.bgL), y: SY(140), len: .95 } : { x: SX(130), y: SY(140), len: .7 };
    const shA = this.quality === 'low' ? 0 : bg.moon ? .6 : .34;
    // the rim light: the scene's key light (bg key.json, else the moon, else a soft region default from high behind)
    type RK = { x: number; y: number; dx?: number; dy?: number; col: string; a: number; w: number };
    const rimKey: RK[] = bg.key ? bg.key.map(k => ({ x: SX(k.x + this.bgL), y: SY(k.y), dx: k.type === 'dir' ? k.dx : undefined, dy: k.type === 'dir' ? k.dy : undefined,
        col: k.color, a: (k.strength ?? .7) * (k.back ?? 1), w: k.rim ?? 1 }))
      : bg.moon ? [{ x: SX(bg.moon.x + this.bgL), y: SY(bg.moon.y), col: bg.moon.glow ?? '#b8ccff', a: .6, w: 1 }]
      : [{ x: SX(130), y: SY(40), col: reg.bg === 'ash' ? '#ffb27a' : reg.bg === 'eclipse' ? '#ff6a5a' : '#b8ccff', a: .4, w: 1 }];
    const crypt = M.crypt; const cryptX = -64, cryptBase = CRYPT_BASE;   // set back from the front edge, mid-row (owner 2026-11-30)
    // the crypt's moon shadow and jade ground light (full-frame layers of the backdrop), then the crypt itself
    if (bg.cshadow) x.drawImage(bg.cshadow, bx, by);
    if (bg.cglow) { x.globalCompositeOperation = 'screen'; x.drawImage(bg.cglow, bx, by); x.globalCompositeOperation = 'source-over'; }
    if (g.st.cosmetic.crypt !== 'default') x.filter = g.st.cosmetic.crypt === 'moonlit' ? 'hue-rotate(95deg) saturate(1.3)' : 'hue-rotate(0deg) brightness(1.08)';
    const C3 = A.crypt;
    if (C3) {
      const cx0 = SX(C3.x), cy0 = SY(C3.top);
      if (shA) {   // a building stands on a footprint, not a line: cast from the middle of its depth so the shadow lies beside it, flatter
        const sil = this.sil(C3.img), foot = cy0 + C3.img.height - 50; this.castShadow(SX(57), foot, key, c => c.drawImage(sil, cx0, cy0), .8, false); this.flushShadows(shA);
      }
      if (C3.portal && C3.pf) {      // the door's portal: a looping strip drawn under the crypt
        const f = Math.floor(this.time * C3.pf.fps) % C3.pf.frames, pf = C3.pf;
        x.drawImage(C3.portal, f * pf.w, 0, pf.w, pf.h, cx0 + pf.x, cy0 + pf.y, pf.w, pf.h);
        if (C3.portalE) e.drawImage(C3.portalE, f * pf.w, 0, pf.w, pf.h, cx0 + pf.x, cy0 + pf.y, pf.w, pf.h);
      }
      x.drawImage(C3.img, cx0, cy0); x.filter = 'none';
      e.globalCompositeOperation = 'lighter'; e.drawImage(C3.em, cx0, cy0); e.globalCompositeOperation = 'source-over';
    } else {
      x.drawImage(A.atlas, crypt.x, crypt.y, crypt.w, crypt.h, SX(cryptX), SY(cryptBase - crypt.h), crypt.w, crypt.h);
      x.filter = 'none';
      e.drawImage(A.atlasE, crypt.x, crypt.y, crypt.w, crypt.h, SX(cryptX), SY(cryptBase - crypt.h), crypt.w, crypt.h);
    }
    light(10, CRYPT_BASE - 50, 70, 'rgba(60,255,190,1)', .45 + Math.sin(this.time * 2) * .05);
    const cHp = b.crypt.hp / b.crypt.max;
    if (cHp < .5 && Math.random() < dt * 6) this.parts.push({ x: 20 + Math.random() * 40, y: CRYPT_BASE - 70 + Math.random() * 40, vx: 0, vy: -12, life: 0, max: 1.2, col: '#5a606a', size: 2, em: 0, kind: 'smoke' });
    // circle
    const ci = M.circle; x.globalAlpha = .9;
    x.drawImage(A.atlas, ci.x, ci.y, ci.w, ci.h, SX(F.CIRCLE_X - ci.w / 2), SY(F.CIRCLE_Y - ci.h / 2), ci.w, ci.h); x.globalAlpha = 1;
    e.globalAlpha = .6 + Math.sin(this.time * 3) * .2;
    e.drawImage(A.atlasE, ci.x, ci.y, ci.w, ci.h, SX(F.CIRCLE_X - ci.w / 2), SY(F.CIRCLE_Y - ci.h / 2), ci.w, ci.h); e.globalAlpha = 1;
    light(F.CIRCLE_X, F.CIRCLE_Y - 6, 55, 'rgba(60,255,190,1)', .55);
    // crypt grounds grow with every structure: [sprite, x, baseY, seed]
    const S = g.st.structs, lv = (k: string) => S[k] ?? 0;
    const props: [string, number, number, number][] = [];
    const back: [string, number, number, number][] = [];
    // the rendered crypt on a wide backdrop has its own grounds: braziers flank the door, the yard and well sit in front of
    // its west wall, and the hill buildings and graves go to the graveyard west of it (world x < -140)
    const big = !!C3 && wide;
    const crownAt: [number, number] = C3 ? [-10, 251] : [11, CRYPT_BASE - 132];
    if (big) {
      if (heart >= 3) props.push(['brazier', 26, 474, 0]);
      if (heart >= 6) props.push(['banner', 132, 452, 0]);
      if (heart >= 10) props.push(['brazier', 88, 474, 1]);
      if (heart >= 15) props.push(['palisade', -126, 478, 0]);
      if (lv('yard') >= 1) props.push(['bones', -84, 476, 0]);
      if (lv('yard') >= 5) props.push(['bones', -104, 472, 0]);
      if (lv('yard') >= 10) props.push(['bones', -64, 479, 0]);
      if (lv('well') >= 1) props.push(['well', -34, 477, 0]);
      if (lv('library') >= 1) back.push([lv('library') >= 5 ? 'chapel2' : 'chapel', -214, 416, 0]);
      if (lv('reliquary') >= 1) back.push(['reliq', -176, 424, 0]);
      if (lv('throne') >= 1) back.push(['throne', -238, 432, 0]);
      for (let i = 0; i < Math.min(8, Math.ceil(lv('graveyard') / 2)); i++) back.push(['grave' + (i % 3), -250 + (i % 4) * 26 + (i >= 4 ? 13 : 0), 446 + (i >= 4 ? 20 : 0) + (i % 2) * 3, 0]);
    } else {
      if (heart >= 3) props.push(C3 ? ['brazier', 26, 474, 0] : ['brazier', 80, CRYPT_BASE + 2, 0]);
      if (heart >= 6) props.push(C3 ? ['banner', 132, 452, 0] : ['banner', 88, CRYPT_BASE - 18, 0]);
      if (heart >= 10) props.push(C3 ? ['brazier', 88, 474, 1] : ['brazier', 18, CRYPT_BASE + 8, 1]);
      if (heart >= 15) props.push(['palisade', 34, CRYPT_BASE + 12, 0]);
      if (lv('yard') >= 1) props.push(['bones', 62, CRYPT_BASE + 10, 0]);
      if (lv('yard') >= 5) props.push(['bones', 46, CRYPT_BASE + 6, 0]);
      if (lv('yard') >= 10) props.push(['bones', 74, CRYPT_BASE + 14, 0]);
      if (lv('well') >= 1) props.push(['well', 64, CRYPT_BASE + 10, 0]);
      if (lv('library') >= 1) back.push([lv('library') >= 5 ? 'chapel2' : 'chapel', 132, 360, 0]);
      if (lv('reliquary') >= 1) back.push(['reliq', 160, 362, 0]);
      if (lv('throne') >= 1) back.push(['throne', 104, 358, 0]);
      for (let i = 0; i < Math.min(8, Math.ceil(lv('graveyard') / 2)); i++) back.push(['grave' + (i % 3), 186 + i * 13 + (i % 2) * 4, 352 + (i % 3) * 3, 0]);
    }
    if (lv('circle') >= 5) { props.push(['stone0', 76, 450, 0]); props.push(['stone1', 132, 452, 0]); }
    if (lv('circle') >= 10) { props.push(['stone2', 90, 438, 0]); props.push(['stone1', 120, 438, 0]); }
    const drawProp = ([k, px, py, i]: [string, number, number, number]) => {
      const m = M[k]; if (!m) return;
      x.drawImage(A.atlas, m.x, m.y, m.w, m.h, SX(px - m.w / 2), SY(py - m.h), m.w, m.h);
      e.drawImage(A.atlasE, m.x, m.y, m.w, m.h, SX(px - m.w / 2), SY(py - m.h), m.w, m.h);
      if (k === 'brazier') light(px, py - 22, 50, 'rgba(60,255,190,1)', .7 + Math.sin(this.time * 9 + i) * .08);
      else if (k === 'well') light(px, py - 16, 30 + lv('well'), 'rgba(60,255,190,1)', .35 + Math.min(.4, lv('well') * .03));
      else if (k.startsWith('chapel')) light(px, py - 14, 26, 'rgba(60,255,190,1)', .35);
      else if (k === 'reliq') light(px, py - 18, 22, 'rgba(255,190,110,1)', .4);
      else if (k.startsWith('stone')) light(px, py - 8, 14, 'rgba(60,255,190,1)', .25 + Math.sin(this.time * 2 + px) * .1);
    };
    for (const [k, px, py, i] of props) if (k === 'brazier') this.locals.push({ x: SX(px), y: SY(py - 22) + 6, r: 70, w: .5 * (this.reduce ? .85 : .9 + Math.sin(this.time * 9 + i) * .1) });
    if (shA) {
      const sa = this.sil(A.atlas);
      for (const [k, px, py] of [...back, ...props]) { const m = M[k]; if (!m) continue;
        this.castShadow(SX(px), SY(py), key, c => c.drawImage(sa, m.x, m.y, m.w, m.h, SX(px - m.w / 2), SY(py - m.h), m.w, m.h), 1, k !== 'brazier'); }
      this.flushShadows(shA);
    }
    for (const p of back) drawProp(p);
    if (heart >= 20) { const sc = M.skullcrown, [kx0, ky0] = crownAt; if (sc) { x.drawImage(A.atlas, sc.x, sc.y, sc.w, sc.h, SX(kx0 - sc.w / 2), SY(ky0 - sc.h), sc.w, sc.h); e.drawImage(A.atlasE, sc.x, sc.y, sc.w, sc.h, SX(kx0 - sc.w / 2), SY(ky0 - sc.h), sc.w, sc.h); light(kx0, ky0 - 12, 40, 'rgba(60,255,190,1)', .5); } }
    for (const p of props) drawProp(p);
    // --- ground decals (grave mounds, burst scorch)
    this.ground = this.ground.filter(f => (f.t += dt) < f.max);
    for (const f of this.ground) this.drawGround(f, SX, SY);
    // --- zones: plague pools on the ground; bone wall columns are depth-sorted with the fighters below
    const wallSegs: { x: number; y: number; k: number; rise: number; dmg: number }[] = [];
    for (const z of b.zones) {
      const age = (this.zoneAge.get(z) ?? 0) + dt; this.zoneAge.set(z, age);
      if (z.kind === 'plague') {
        const grow = Math.min(1, age / .45), fade = Math.min(1, z.t / 1.2), R = z.r * grow;
        const cx = SX(z.x), cy = SY(z.y);
        // the pool: dark ooze with a lighter wet rim, several overlapping lobes so it isn't a perfect circle
        const lobes = [[0, 0, 1], [-.45, .1, .55], [.5, -.05, .5], [.2, .25, .45], [-.2, -.25, .4]];
        x.globalAlpha = .75 * fade; x.fillStyle = '#2a4a2c';
        for (const [ox, oy, sc] of lobes) this.oval(x, cx + ox * R, cy + oy * R * .3, R * sc + 2, R * sc * .3 + 1);
        x.globalAlpha = .85 * fade; x.fillStyle = '#16301c';
        for (const [ox, oy, sc] of lobes) this.oval(x, cx + ox * R, cy + oy * R * .3, R * sc, R * sc * .3);
        e.globalAlpha = .22 * fade; e.fillStyle = '#2bd06a';
        for (const [ox, oy, sc] of lobes) this.oval(e, cx + ox * R, cy + oy * R * .3, R * sc * .8, R * sc * .22);
        // bubbles rise from the ooze and pop; slow toxic mist drifts up
        if (Math.random() < dt * 22 * grow) this.parts.push({ x: z.x + (Math.random() - .5) * R * 1.6, y: z.y + (Math.random() - .5) * R * .4, vx: 0, vy: -4 - Math.random() * 4, life: 0, max: .5 + Math.random() * .5, col: '#9affb0', size: Math.random() < .4 ? 2 : 1, em: .8, kind: 'bubble' });
        if (Math.random() < dt * 7 * grow * fade && this.quality !== 'low') this.parts.push({ x: z.x + (Math.random() - .5) * R * 1.4, y: z.y - 2 + (Math.random() - .5) * R * .3, vx: (Math.random() - .5) * 6, vy: -6 - Math.random() * 6, life: 0, max: 1.6 + Math.random(), col: '#6a9a70', size: 3 + Math.floor(Math.random() * 3), em: .15, kind: 'mist' });
        x.globalAlpha = 1; e.globalAlpha = 1;
        light(z.x, z.y - 6, z.r * 1.2, 'rgba(80,255,130,1)', .35 * fade);
      } else if (z.kind === 'wall') {
        const hp = z.hp / z.maxHp;
        const rise = Math.min(1, age / .35) * Math.min(1, z.t / .4);
        for (let i = 0; i < 8; i++) wallSegs.push({ x: z.x + (i % 2) * 4 - 2, y: F.Y0 + 4 + i * 13, k: i % 3, rise, dmg: hp < .35 ? 2 : hp < .7 ? 1 : 0 });
        light(z.x, (F.Y0 + F.Y1) / 2 - 10, 60, 'rgba(60,255,190,1)', .3 * rise);
      }
    }
    // --- corpses
    for (const c of b.corpses) {
      const m = M[c.sprite]; if (!m) continue;
      const a = c.t < 1.6 ? 1 : Math.max(0, 1 - (c.t - 1.6) / .8);
      this.spr(x, A.dim, m, SX(c.x), SY(c.y) - 2, { rot: Math.PI / 2, alpha: a * .85 });
    }
    if (run) run.drawParticles(x, e, bx, by, false);
    // --- entities, depth sorted
    const ents: Ent[] = [...b.units, ...b.foes].sort((p, q) => p.y - q.y);
    const lerp = (p: number, c: number) => p + (c - p) * alpha;
    // --- necromancer before his crypt door, depth-sorted with the fighters (owner 2026-12-03)
    let necroDone = false;
    const drawNecro = () => { if (necroDone) return; necroDone = true;
      const nm = M.necromancer; const nx = F.NECRO_X, ny = F.CIRCLE_Y + 2;
      const casting = b.necroCast > 0;
      if (A.hero) {
        this.hero.t += dt;
        const [hs, hf] = this.heroFrame(b.necroCast), H = A.hero;
        if (shA) { const sh = this.sil(H.img); this.castShadow(SX(nx), SY(ny), key, c => this.drawHero(c, sh, hs, hf, SX(nx), SY(ny))); this.flushShadows(shA); }
        this.drawHero(x, H.img, hs, hf, SX(nx), SY(ny));
        e.globalCompositeOperation = 'lighter'; this.drawHero(e, H.em, hs, hf, SX(nx), SY(ny)); e.globalCompositeOperation = 'source-over';
        { const k = depthScale(SY(ny) + this.camY), si = this.sil(H.img); this.rim(SX(nx), SY(ny), H.foot * k, rimKey, (c, lx, ly) => this.drawAnim(c, H, si, hs, hf, lx, ly, k)); }
        const castLit = hs === 'cast' && hf >= 2 && hf <= 4;
        light(nx + 30, ny - 56, castLit ? 70 : 44, 'rgba(60,255,190,1)', castLit ? 1 : hs === 'spawn' ? .9 : .5);
      } else {
        const no = { t: this.time, mode: casting ? 'atk' : 'idle', atk: casting ? .2 : 0 };
        if (shA) { const sa = this.sil(A.atlas); this.castShadow(SX(nx), SY(ny), key, c => this.spr(c, sa, nm, SX(nx), SY(ny), no)); this.flushShadows(shA); }
        this.spr(x, A.atlas, nm, SX(nx), SY(ny), no);
        e.globalAlpha = casting ? 1 : .7; this.spr(e, A.atlasE, nm, SX(nx), SY(ny), no); e.globalAlpha = 1;
        light(nx + 12, ny - 50, casting ? 70 : 50, 'rgba(60,255,190,1)', casting ? 1 : .6);
      }
    };
    if (shA) {     // the fighters' cast shadows, all on the ground before any of them is drawn
      const sa = this.sil(A.atlas);
      for (const en of ents) {
        const m = M[en.sprite]; if (!m || en.float || en.state === 'dead' || (en.rise && en.rise > 0)) continue;
        const ex = SX(lerp(en.px, en.x)), ey = SY(lerp(en.py, en.y)); if (ex < -80 || ex > this.vw + 80) continue;
        const an = this.animOf(en);
        if (an) { const [st, f] = this.unitFrame(en, an), si = this.sil(an.img); this.castShadow(ex, ey, key, c => this.drawAnim(c, an, si, st, f, ex, ey)); continue; }
        const o = { t: en.animT, mode: en.state === 'walk' ? 'walk' : en.state === 'atk' ? 'atk' : 'idle', atk: en.atkT > 0 ? en.atkT : 0, wind: en.state === 'atk' && en.atkT <= 0 && en.t < .16 };
        this.castShadow(ex, ey, key, c => this.spr(c, sa, m, ex, ey, o));
      }
      this.flushShadows(shA);
    }
    let wi = 0; wallSegs.sort((p, q) => p.y - q.y);
    const drawWall = (upto: number) => {
      for (; wi < wallSegs.length && wallSegs[wi].y <= upto; wi++) {
        const w = wallSegs[wi], m = M['wseg' + w.k]; if (!m) continue;
        const vis = Math.round(m.h * w.rise); if (vis <= 0) continue;
        const src = w.dmg === 2 ? A.dim : A.atlas, tilt = w.dmg ? (wi % 2 ? 1 : -1) * w.dmg : 0;
        x.drawImage(src, m.x, m.y, m.w, vis, SX(w.x - m.w / 2) + tilt, SY(w.y - vis), m.w, vis);
        e.drawImage(A.atlasE, m.x, m.y, m.w, vis, SX(w.x - m.w / 2) + tilt, SY(w.y - vis), m.w, vis);
      }
    };
    for (const en of ents) {
      if (en.y > F.CIRCLE_Y + 2) drawNecro();
      const m = M[en.sprite]; if (!m) continue;
      drawWall(en.y);
      const ex = SX(lerp(en.px, en.x)), ey = SY(lerp(en.py, en.y));
      const an = this.animOf(en);
      if (an) {      // an animated form (undead) or sheet (the living): spawn, idle, walk, attack, heal and death all come from its sheet
        if (ex < -80 || ex > this.vw + 80) continue;
        const [st, f] = this.unitFrame(en, an), dead = en.state === 'dead';
        const dS = an.states.death, fadeAt = en.side === 1 && dS ? Math.max(.62, dS.frames / dS.fps) : .62, fadeLen = en.side === 1 ? (en.boss ? FOE_GONE.boss : FOE_GONE.foe) - fadeAt : .28;
        const enter = en.side === 1 && en.x > F.MARCH_X + 20 ? Math.max(0, Math.min(1, (F.SPAWN_X + 40 - en.x) / 60)) : 1;
        const a = enter * (en.float ? .86 : 1) * (dead ? Math.max(0, 1 - Math.max(0, en.deadT - fadeAt) / Math.max(.1, fadeLen)) : 1);
        if (!dead && !en.float && !(en.rise && en.rise > 0)) { x.fillStyle = 'rgba(6,4,10,.3)'; const w = Math.round(an.w * .2); x.fillRect(ex - w, ey - 1, w * 2, 2); }
        if (en.elite) x.filter = ELITE_TINT;
        x.globalAlpha = a; this.drawAnim(x, an, en.flash > 0 && !dead ? this.whiteOf(an.img) : an.img, st, f, ex, ey); x.globalAlpha = 1;
        if (en.elite) { x.filter = 'none'; if (!dead) light(en.x, en.y - 28, 64, 'rgb(255,90,60)', .6); }
        e.globalAlpha = a; this.drawAnim(e, an, an.em, st, f, ex, ey); e.globalAlpha = 1;
        if (!dead && a > .5) { const k = depthScale(ey + this.camY), si = this.sil(an.img); this.rim(ex, ey, an.foot * k, rimKey, (c, lx, ly) => this.drawAnim(c, an, si, st, f, lx, ly, k)); }
        en.atkT = Math.max(0, en.atkT - dt);
        if (dead) continue;
        if (en.poisonT > 0 && Math.random() < .2) this.parts.push({ x: en.x, y: en.y - 18, vx: 0, vy: -10, life: 0, max: .6, col: '#a8ffb0', size: 1, em: .6, kind: 'spark' });
        if (en.side === 1) { const d = ENEMY[en.key]; if (d?.light) light(en.x, en.y - 28, d.boss ? 60 : 36, `rgb(${d.light.join(',')})`, d.boss ? .55 : .5); }
        else if (en.float) light(en.x, en.y - 18, 26, 'rgba(90,255,210,1)', .35);
        continue;
      }
      if (en.rise && en.rise > 0 && en.state !== 'dead') {
        // climbing out of the grave: reveal from the ground line upward (spirits fade in instead)
        const p = 1 - en.rise / (en.riseMax ?? .9), ease = 1 - (1 - p) * (1 - p);
        const o = { t: en.animT, mode: 'idle', facing: 1 };
        if (en.float) { x.globalAlpha = p * .86; this.spr(x, A.atlas, m, ex, ey - Math.round((1 - ease) * 6), { ...o, alpha: p * .86 }); this.spr(e, A.atlasE, m, ex, ey - Math.round((1 - ease) * 6), { ...o, alpha: p }); continue; }
        const sink = Math.round((1 - ease) * (m.foot - 2));
        const x0 = Math.round(ex - m.cx), y0 = Math.round(ey - m.foot) + sink, vis = m.h - sink - (m.h - m.foot - 1);
        const wob = p < .8 ? (Math.floor(this.time * 14) % 2 ? 1 : -1) : 0;
        if (vis > 0) { x.drawImage(A.atlas, m.x, m.y, m.w, vis, x0 + wob, y0, m.w, vis); e.drawImage(A.atlasE, m.x, m.y, m.w, vis, x0 + wob, y0, m.w, vis); }
        continue;
      }
      if (ex < -60 || ex > this.vw + 60) continue;
      const dead = en.state === 'dead';
      if (!dead && !en.float) { x.fillStyle = 'rgba(6,4,10,.35)'; const w = Math.round(m.w * .32); x.fillRect(ex - w, ey - 1, w * 2, 2); x.fillRect(ex - w + 2, ey - 2, w * 2 - 4, 4); }
      if (dead) {
        const t = Math.min(1, en.deadT / .35), rot = (en.side === 0 ? -1 : 1) * t * 1.45;
        this.spr(x, A.atlas, m, ex, ey, { rot, alpha: 1 - Math.max(0, en.deadT - .4) * 2 });
        continue;
      }
      const o = { t: en.animT, mode: en.state === 'walk' ? 'walk' : en.state === 'atk' ? 'atk' : 'idle', atk: en.atkT > 0 ? en.atkT : 0, wind: en.state === 'atk' && en.atkT <= 0 && en.t < .16, facing: en.side === 0 ? 1 : -1, alpha: en.float ? .86 : 1 };
      en.atkT = Math.max(0, en.atkT - dt);
      if (en.x > F.MARCH_X + 20 && en.side === 1) o.alpha = Math.max(0, Math.min(1, (F.SPAWN_X + 40 - en.x) / 60));
      this.spr(x, en.flash > 0 ? A.white : A.atlas, m, ex, ey, o);
      this.spr(e, A.atlasE, m, ex, ey, o);
      if ((o.alpha ?? 1) > .5) { const k = depthScale(ey + this.camY), sa = this.sil(A.atlas); this.rim(ex, ey, m.foot * k, rimKey, (c, lx, ly) => this.spr(c, sa, m, lx, ly, { ...o, alpha: 1, k })); }
      if (en.poisonT > 0 && Math.random() < .2) this.parts.push({ x: en.x, y: en.y - 18, vx: 0, vy: -10, life: 0, max: .6, col: '#a8ffb0', size: 1, em: .6, kind: 'spark' });
      // lights carried by units
      if (en.side === 1) { const d = ENEMY[en.key]; if (d?.light) light(en.x, en.y - 28, d.boss ? 60 : 36, `rgb(${d.light.join(',')})`, d.boss ? .55 : .5); }
      else if (en.float) light(en.x, en.y - 18, 26, 'rgba(90,255,210,1)', .35);
    }
    drawWall(1e9);
    drawNecro();
    // --- projectiles
    const byId = new Map<number, Ent>(); for (const u of b.units) byId.set(u.id, u); for (const f of b.foes) byId.set(f.id, f);
    for (const p of b.projs) {
      // a lobbed bomb rides a parabola over its straight path: arc is its peak height at launch distance
      let lift = 0, slope = 0;
      if (p.arc && p.d0) { const t0 = byId.get(p.tid); if (t0) { const d = Math.hypot(t0.x - p.x, t0.y - 18 - p.y), f = Math.max(0, Math.min(1, 1 - d / p.d0)); lift = 4 * p.arc * f * (1 - f); slope = 4 * p.arc * (1 - 2 * f) / p.d0; } }
      const px = SX(p.x), py = SY(p.y - lift);
      const src = p.src >= 0 ? byId.get(p.src) : undefined, an = src ? this.animOf(src) : null;
      const pn = an?.states.attack?.projectile, pa = pn ? A.proj[`${src!.sprite}_${pn}`] : undefined;
      if (pa) {     // the unit's own projectile, matching what it holds on its model, flying nose-first at its target
        const t = byId.get(p.tid), dl = t ? Math.hypot(t.x - p.x, t.y - 16 - p.y) || 1 : 1, ang = t ? Math.atan2((t.y - 16 - p.y) / dl - slope, (t.x - p.x) / dl) : 0, S = pa.states.fly, f = Math.floor(this.time * S.fps) % S.frames;
        for (const [c, im] of [[x, pa.img], [e, pa.em]] as const) { c.save(); c.translate(px, py); c.rotate(ang); c.drawImage(im, f * pa.w, S.row * pa.h, pa.w, pa.h, -pa.pivot[0], -pa.pivot[1], pa.w, pa.h); c.restore(); }
        light(p.x, p.y - lift, 20, p.side === 0 ? 'rgba(90,255,210,1)' : p.holy ? 'rgba(255,220,150,1)' : 'rgba(255,170,90,1)', .35);
        continue;
      }
      if (p.kind === 'arrow' || p.kind === 'bolt') {
        x.fillStyle = p.side === 0 ? '#d8dee6' : '#e8d8c0'; x.fillRect(px - 3, py, 5, 1); x.fillStyle = '#ffffff'; x.fillRect(p.side === 0 ? px + 2 : px - 4, py, 1, 1);
      } else {
        const c = p.kind === 'soul' ? this.vfxCol : AMBER;
        x.fillStyle = '#ffffff'; x.fillRect(px - 1, py - 1, 2, 2);
        e.fillStyle = c; e.fillRect(px - 2, py - 1, 4, 3); e.fillRect(px - 1, py - 2, 2, 5);
        for (let i = 1; i < 4; i++) { e.globalAlpha = .5 / i; e.fillRect(px - (p.side === 0 ? 3 * i : -3 * i), py, 2, 1); } e.globalAlpha = 1;
        light(p.x, p.y - lift, 22, c, .5);
      }
    }
    // --- fx
    this.fx = this.fx.filter(f => (f.t += dt) < f.max);
    for (const f of this.fx) this.drawFx(f, SX, SY);
    // --- particles
    this.parts = this.parts.filter(p => (p.life += dt) < p.max);
    if (this.parts.length > 500) this.parts.splice(0, this.parts.length - 500);
    for (const p of this.parts) {
      if (p.kind === 'soul' && p.tx !== undefined) {
        const k = Math.min(1, p.life / p.max); const pull = k * k * 6;
        p.vx += ((p.tx - p.x) * pull - p.vx * .8) * dt * 3; p.vy += ((p.ty! - p.y) * pull - p.vy * .8) * dt * 3;
      }
      if (p.ax) p.vy += p.ax * dt;
      p.x += p.vx * dt; p.y += p.vy * dt;
      const a = 1 - p.life / p.max; const px = SX(p.x), py = SY(p.y);
      if (p.kind === 'mist') {
        const r = p.size * (1 + p.life / p.max), al = Math.sin(Math.PI * p.life / p.max) * .22;
        x.globalAlpha = al; x.fillStyle = p.col; this.oval(x, px, py, r, r * .6);
        e.globalAlpha = al * .5; e.fillStyle = '#2bd06a'; this.oval(e, px, py, r * .6, r * .35);
        continue;
      }
      if (p.kind === 'bubble') {
        const k = p.life / p.max;
        if (k > .82) { x.globalAlpha = 1 - (k - .82) / .18; x.fillStyle = '#c8ffd4'; x.fillRect(px - 1, py, 1, 1); x.fillRect(px + 1, py, 1, 1); x.fillRect(px, py - 1, 1, 1); x.fillRect(px, py + 1, 1, 1); }
        else { x.globalAlpha = .9; x.fillStyle = '#3a7a48'; x.fillRect(px, py, p.size, p.size); x.fillStyle = '#c8ffd4'; x.fillRect(px, py, 1, 1); e.globalAlpha = .6; e.fillStyle = '#2bd06a'; e.fillRect(px, py, p.size, p.size); }
        continue;
      }
      if (p.kind === 'skull') {
        x.globalAlpha = a; x.fillStyle = '#e8fff8'; x.fillRect(px - 1, py - 1, 3, 2); x.fillRect(px, py + 1, 1, 1); x.fillStyle = '#0a1a16'; x.fillRect(px - 1, py, 1, 1); x.fillRect(px + 1, py, 1, 1);
        e.globalAlpha = a; e.fillStyle = p.col; e.fillRect(px - 2, py - 1, 5, 3);
        continue;
      }
      x.globalAlpha = Math.min(1, a * 1.5); x.fillStyle = p.kind === 'soul' ? '#e8fff8' : p.col; x.fillRect(px, py, p.size, p.size);
      if (p.kind === 'smoke') { x.globalAlpha = a * .4; x.fillRect(px - 1, py - 1, 3, 3); }
      if (p.em) { e.globalAlpha = a * p.em; e.fillStyle = p.col; e.fillRect(px - (p.kind === 'soul' ? 1 : 0), py, p.size + (p.kind === 'soul' ? 1 : 0), p.size); }
    }
    x.globalAlpha = 1; e.globalAlpha = 1;
    // --- foreground
    if (reg.bg === 'frost' && !wide) { const fp = A.fgPine; x.filter = 'brightness(.7)'; x.drawImage(fp, SX(BW - 28), SY(BH + 24 - fp.height)); x.filter = 'none'; }
    // --- weather
    if (run) run.drawParticles(x, e, bx, by, true);
    if (!run?.fx.emitters.some(m => m.kind === 'snow')) this.weatherStep(dt, reg.weather);
    // regional ambient light tint
    void JADE;
  }
  drawFx(f: Fx, SX: (v: number) => number, SY: (v: number) => number) {
    const x = this.x, e = this.e; const k = f.t / f.max;
    if (f.kind === 'soulburst') {
      const T0 = .14, cx = SX(f.x), cy = SY(f.y - 10);
      if (f.t < T0) { // gathering: a tightening knot of light
        const g = f.t / T0; x.globalAlpha = g; x.fillStyle = '#ffffff'; this.oval(x, cx, cy, 1 + g * 2, 1 + g * 2);
        e.globalAlpha = g; e.fillStyle = f.col; this.oval(e, cx, cy, 2 + g * 4, 2 + g * 4); x.globalAlpha = 1; e.globalAlpha = 1; return;
      }
      if (!f.done) {
        f.done = true; this.shakeIt(5); this.flashIt([.6, 1, .9], .3);
        for (let i = 0; i < 26; i++) { const a = Math.random() * 6.283, sp = 40 + Math.random() * 90; this.parts.push({ x: f.x, y: f.y - 10, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp * .5 - 20, life: 0, max: .35 + Math.random() * .3, col: f.col, size: 1, em: 1, kind: 'spark' }); }
        for (let i = 0; i < 14; i++) this.parts.push({ x: f.x + (Math.random() - .5) * 10, y: f.y - 4, vx: (Math.random() - .5) * 14, vy: -70 - Math.random() * 90, life: 0, max: .5 + Math.random() * .4, col: f.col, size: Math.random() < .4 ? 2 : 1, em: 1, kind: 'spark' });
        for (let i = 0; i < 6; i++) { const a = -Math.PI * (.15 + .7 * i / 5); this.parts.push({ x: f.x, y: f.y - 12, vx: Math.cos(a) * 60, vy: Math.sin(a) * 50, life: 0, max: .8, col: f.col, size: 1, em: 1, kind: 'skull' }); }
      }
      const q = (f.t - T0) / (f.max - T0);
      // white-hot core that collapses
      if (q < .3) { const c = 1 - q / .3; x.globalAlpha = c; x.fillStyle = '#ffffff'; this.oval(x, cx, cy, 3 + 9 * (1 - c), 3 + 6 * (1 - c)); e.globalAlpha = c; e.fillStyle = '#ffffff'; this.oval(e, cx, cy, 6 + 12 * (1 - c), 5 + 8 * (1 - c)); }
      // shockwave of soul-fire tongues racing outward along the ground
      const R = f.r * (.3 + 1.25 * (1 - (1 - q) * (1 - q))), n = Math.max(18, Math.floor(R * 1.8));
      const al = Math.max(0, 1 - q * 1.15);
      for (let i = 0; i < n; i++) {
        const a = i / n * 6.283, px = SX(f.x + Math.cos(a) * R), py = SY(f.y + Math.sin(a) * R * .32);
        const h = 1 + ((i * 7 + Math.floor(f.t * 30)) % 5) * al * 1.3;
        x.globalAlpha = al; x.fillStyle = '#e8fff8'; x.fillRect(px, py - h, 1, h);
        e.globalAlpha = al; e.fillStyle = f.col; e.fillRect(px, py - h - 1, 1, h + 1);
      }
      x.globalAlpha = 1; e.globalAlpha = 1; return;
    }
    if (f.kind === 'slash' || f.kind === 'eslash') {
      const dir = f.kind === 'slash' ? 1 : -1;
      for (let i = 0; i < 9; i++) {
        const a = -1.6 + i / 8 * 2.2 * Math.min(1, k * 2.5);
        const px = SX(f.x + Math.cos(a) * f.r * dir), py = SY(f.y + Math.sin(a) * f.r);
        x.globalAlpha = 1 - k; x.fillStyle = f.col; x.fillRect(px, py, 1, 2);
        e.globalAlpha = (1 - k) * .7; e.fillStyle = f.col; e.fillRect(px, py, 1, 2);
      }
    } else if (f.kind === 'ring' || f.kind === 'nova' || f.kind === 'circle' || f.kind === 'boom') {
      const r = f.kind === 'ring' ? f.r * (.5 + k * .7) : f.kind === 'circle' ? f.r : f.r * (.2 + k);
      const n = Math.max(12, Math.floor(r * 2.4));
      for (let i = 0; i < n; i++) {
        const a = i / n * 6.283; const px = SX(f.x + Math.cos(a) * r), py = SY(f.y + Math.sin(a) * r * .32);
        const al = f.kind === 'circle' ? (1 - Math.abs(k - .5) * 2) : 1 - k;
        x.globalAlpha = al; x.fillStyle = f.kind === 'nova' ? '#ffffff' : f.col; x.fillRect(px, py, 1, 1);
        e.globalAlpha = al; e.fillStyle = f.col; e.fillRect(px, py, f.kind === 'nova' ? 2 : 1, 1);
      }
      if (f.kind === 'nova') {
        for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283 + f.t; const rr = f.r * k * 1.1; e.globalAlpha = 1 - k; e.fillStyle = '#ffffff'; e.fillRect(SX(f.x + Math.cos(a) * rr), SY(f.y - 10 + Math.sin(a) * rr * .5), 2, 2); }
      }
    }
    x.globalAlpha = 1; e.globalAlpha = 1;
  }
  weatherStep(dt: number, kind: string) {
    const want = this.quality === 'low' ? 40 : this.quality === 'med' ? 90 : 150;
    while (this.weather.length < want) this.weather.push(this.newFlake(kind, true));
    const x = this.x, e = this.e;
    for (const w of this.weather) {
      w.life += dt; w.x += (w.vx + Math.sin(this.time * .7 + w.max) * 4) * dt; w.y += w.vy * dt;
      if (w.y > this.vh + 2 || w.x < -4 || w.x > this.vw + 4 || w.y < -6) Object.assign(w, this.newFlake(kind, false));
      if (kind === 'snow') { x.globalAlpha = .55 + w.size * .2; x.fillStyle = '#eef2f8'; x.fillRect(Math.round(w.x), Math.round(w.y), w.size, w.size); }
      else if (kind === 'ash') {
        const ember = w.em > .5; x.globalAlpha = .6; x.fillStyle = ember ? '#ffb060' : '#8a8078'; x.fillRect(Math.round(w.x), Math.round(w.y), 1, 1);
        if (ember) { e.globalAlpha = .7 * (0.6 + Math.sin(this.time * 6 + w.max * 9) * .4); e.fillStyle = '#ff9040'; e.fillRect(Math.round(w.x), Math.round(w.y), 1, 1); }
      } else {
        x.globalAlpha = .7; x.fillStyle = '#ff8070'; x.fillRect(Math.round(w.x), Math.round(w.y), 1, 1);
        e.globalAlpha = .6; e.fillStyle = '#ff4030'; e.fillRect(Math.round(w.x), Math.round(w.y), 1, 1);
      }
    }
    x.globalAlpha = 1; e.globalAlpha = 1;
  }
  newFlake(kind: string, any: boolean): P {
    const r = Math.random;
    if (kind === 'snow') return { x: r() * this.vw, y: any ? r() * this.vh : -4, vx: -6 - r() * 6, vy: 10 + r() * 16, life: 0, max: r() * 10, col: '', size: r() < .8 ? 1 : 2, em: 0, kind };
    if (kind === 'ash') return { x: r() * this.vw, y: any ? r() * this.vh : -4, vx: -4 - r() * 8, vy: 6 + r() * 10, life: 0, max: r() * 10, col: '', size: 1, em: r() < .25 ? 1 : 0, kind };
    return { x: any ? r() * this.vw : r() * this.vw, y: any ? r() * this.vh : this.vh + 2, vx: -3 + r() * 6, vy: -(6 + r() * 12), life: 0, max: r() * 10, col: '', size: 1, em: 1, kind };
  }

  // ------------------------------------------------------------- hi-res overlay: hp pips + floating numbers
  overlayFrame(dt: number, ox: number, oy: number) {
    const o = this.o, k = this.k, b = this.g.battle;
    o.setTransform(1, 0, 0, 1, 0, 0);
    o.clearRect(0, 0, this.overlay.width, this.overlay.height);
    o.imageSmoothingEnabled = false;
    const X = (v: number) => Math.round(v - this.camX) * k + ox, Y = (v: number) => Math.round(v - this.camY) * k + oy;
    // hp pips
    for (const en of [...b.units, ...b.foes]) {
      if (en.state === 'dead' || en.boss || en.hp >= en.maxHp - 1e-6) continue;
      const m = this.A.meta[en.sprite]; if (!m) continue;
      const px = X(en.x) - 6 * k, py = Y(en.y) - (m.foot - (m.h - m.foot) + 6) * k;
      const top = Y(en.y - m.foot + 2) - 4 * k;
      o.fillStyle = 'rgba(30,34,40,.85)'; o.fillRect(px, top, 12 * k, k);
      o.fillStyle = en.side === 0 ? JADE : AMBER; o.fillRect(px, top, Math.max(k, Math.round(12 * en.hp / en.maxHp) * k), k);
      if (en.side === 1) { const tr = ENEMY[en.key]?.trait; if (tr) { o.fillStyle = TRAIT_INFO[tr].col; o.fillRect(px - 3 * k, top - k, 2 * k, 2 * k); } } // trait pip (placeholder until Art 2's icons)
      void py;
    }
    // floating text
    o.font = `${8 * k}px Vesper`; o.textAlign = 'center'; o.textBaseline = 'alphabetic';
    o.lineJoin = 'miter'; o.lineWidth = k * 2;
    this.texts = this.texts.filter(t => (t.t += dt) < (t.big ? 1.1 : .85));
    for (const t of this.texts) {
      const a = 1 - Math.max(0, (t.t - .5) / .5);
      const yy = t.y - t.t * 18;
      o.globalAlpha = a;
      const sx = X(t.x), sy = Y(yy);
      o.strokeStyle = 'rgba(10,12,16,.9)'; o.strokeText(t.s, sx, sy);
      o.fillStyle = t.col; o.fillText(t.s, sx, sy);
    }
    o.globalAlpha = 1;
  }
}
