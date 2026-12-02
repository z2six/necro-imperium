import { FORMS } from '../content/forms';
import { ENEMIES, BOSSES } from '../content/enemies';
import { StageFx, loadStageFx } from './stagefx';
export interface SpriteMeta { x: number; y: number; w: number; h: number; anim: string; legs: number; foot: number; cx: number; enemy: boolean; frames?: number }
/** a point light baked into a backdrop, replayed live: x, y (world), radius, colour, strength, 'fire' flickers / 'lamp' breathes */
export interface KeyLight { type: 'dir' | 'point'; x: number; y: number; dx?: number; dy?: number; back?: number; color: string; strength?: number; rim?: number }
export type BgLight = [number, number, number, string, number, string];
/** backdrops may be wider than the 520-unit battle world: a wider one extends BG_MARGIN units past the left edge
 *  (so the whole crypt shows: art plan 1040 wide, world x 0 at pixel 260) and the rest past the right (the gate the living pour out of). Height stays 480. */
export const BG_MARGIN = 260;
export interface Assets {
  atlas: HTMLImageElement; atlasE: HTMLImageElement; white: HTMLCanvasElement; dim: HTMLCanvasElement;
  meta: Record<string, SpriteMeta>;
  bg: Record<string, { col: HTMLImageElement; em: HTMLImageElement; lights: BgLight[];
    /** optional, from the 3D pipeline: the moon (backdrop pixels) for a live glow; the crypt's moon shadow and jade ground light (full frame) */
    moon: { x: number; y: number; r: number; glow: string } | null;
    /** key lights for rims (art pipeline bg_<id>.key.json): 'dir' = distant (moon, sun, eclipse) with a screen unit vector toward it, 'point' = local source at x,y */
    key: KeyLight[] | null; fx: StageFx | null; cshadow: HTMLImageElement | null; cglow: HTMLImageElement | null }>;
  /** the rendered crypt (3D pipeline) with its door portal strip; null falls back to the atlas crypt */
  crypt: { img: HTMLImageElement; em: HTMLImageElement; x: number; top: number; portal: HTMLImageElement | null; portalE: HTMLImageElement | null;
    pf: { frames: number; fps: number; w: number; h: number; x: number; y: number } | null } | null;
  fgPine: HTMLImageElement;
  /** per-state animated sprites (one row per state): today the necromancer; null falls back to the atlas entry */
  hero: Anim | null;
  /** the undead units' animated forms by form name (content/forms.ts), and their projectiles by '<sprite>_<name>' */
  units: Record<string, Anim>;
  /** the living (enemies and bosses) by sprite key, where the art pipeline has delivered a sheet; others use the atlas */
  foes: Record<string, Anim>;
  proj: Record<string, Anim & { pivot: [number, number] }>;
}
export interface AnimState { row: number; frames: number; fps: number; loop: boolean; hit?: number; emit?: [number, number]; hold?: boolean; projectile?: string }
export interface Anim { img: HTMLImageElement; em: HTMLImageElement; w: number; h: number; cx: number; foot: number; states: Record<string, AnimState> }

function opt(src: string) { return img(src).catch(() => null); }
function optJson(src: string) { return fetch(src).then(r => r.ok ? r.json() : null).catch(() => null); }
function img(src: string) {
  return new Promise<HTMLImageElement>((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('asset ' + src)); i.src = src; });
}
function tinted(a: HTMLImageElement, mode: 'white' | 'dim') {
  const c = document.createElement('canvas'); c.width = a.width; c.height = a.height;
  const x = c.getContext('2d')!; x.drawImage(a, 0, 0);
  if (mode === 'white') { x.globalCompositeOperation = 'source-in'; x.fillStyle = '#ffffff'; x.fillRect(0, 0, c.width, c.height); }
  else {
    const d = x.getImageData(0, 0, c.width, c.height); const p = d.data;
    for (let i = 0; i < p.length; i += 4) { const l = (p[i] * .3 + p[i + 1] * .59 + p[i + 2] * .11); p[i] = l * .42 + p[i] * .18; p[i + 1] = l * .44 + p[i + 1] * .18; p[i + 2] = l * .5 + p[i + 2] * .18; }
    x.putImageData(d, 0, 0);
  }
  return c;
}

/** each region has three backdrops: early waves, the mid boss stretch (from wave 13), the boss (from wave 25) */
const BGS = ['frost', 'ash', 'eclipse'].flatMap(b => [b, `${b}_1`, `${b}_2`]);
export const bgFor = (bg: string, wave: number) => wave >= 25 ? `${bg}_2` : wave >= 13 ? `${bg}_1` : bg;

export async function loadAssets(onProgress?: (f: number) => void): Promise<Assets> {
  const base = './assets/';
  const list = ['atlas.png', 'atlas_e.png', 'fg_pine.png', ...BGS.flatMap(b => [`bg_${b}.png`, `bg_${b}_e.png`])];
  let done = 0;
  const loaded = await Promise.all(list.map(f => img(base + f).then(i => { done++; onProgress?.(done / (list.length + 1)); return [f, i] as const; })));
  const L = Object.fromEntries(loaded) as Record<string, HTMLImageElement>;
  const meta = await (await fetch(base + 'atlas.json')).json();
  onProgress?.(1);
  const bg: Assets['bg'] = {};
  await Promise.all(BGS.map(async b => {
    const [lights, moon, key, cshadow, cglow, fx] = await Promise.all([optJson(base + `bg_${b}.lights.json`), optJson(base + `bg_${b}.moon.json`), optJson(base + `bg_${b}.key.json`), opt(base + `bg_${b}_cshadow.png`), opt(base + `bg_${b}_cglow.png`), loadStageFx(base, b)]);
    bg[b] = { col: L[`bg_${b}.png`], em: L[`bg_${b}_e.png`], lights: (lights ?? []) as BgLight[], moon, key: Array.isArray(key) ? key : key ? [key] : null, fx, cshadow, cglow };
  }));
  const [cImg, cEm, cJson, pImg, pEm, pJson] = await Promise.all([opt(base + 'crypt.png'), opt(base + 'crypt_e.png'), optJson(base + 'crypt.json'), opt(base + 'portal.png'), opt(base + 'portal_e.png'), optJson(base + 'portal.json')]);
  const [hImg, hEm, hJson] = await Promise.all([opt(base + 'necromancer_anim.png'), opt(base + 'necromancer_anim_e.png'), optJson(base + 'necromancer_anim.json')]);
  const hero: Anim | null = hImg && hEm && hJson ? { img: hImg, em: hEm, ...hJson } : null;
  const units: Assets['units'] = {}, proj: Assets['proj'] = {};
  const anim = async (path: string) => { const [i, e, j] = await Promise.all([opt(path + '.png'), opt(path + '_e.png'), optJson(path + '.json')]); return i && e && j ? { img: i, em: e, ...j } : null; };
  await Promise.all(Object.values(FORMS).flat().map(async f => { const a = await anim(base + `units/${f}_anim`); if (a) units[f] = a; }));
  const pn = new Set<string>(); for (const [k, fs] of Object.entries(FORMS)) for (const f of fs) { const p = units[f]?.states.attack?.projectile; if (p) pn.add(`${k}_${p}`); }
  const foes: Assets['foes'] = {};
  // keyed by the enemy's atlas sprite; the sheet file may have its own name (anim) where it would clash with an undead form
  const sheet: Record<string, string> = {}; for (const d of [...ENEMIES, ...BOSSES]) sheet[d.sprite] = d.anim ?? d.sprite;
  await Promise.all(Object.entries(sheet).map(async ([s, n]) => { const a = await anim(base + `units/${n}_anim`); if (a) foes[s] = a; }));
  for (const [s, a] of Object.entries(foes)) { const p = a.states.attack?.projectile; if (p) pn.add(`${sheet[s]}_${p}`); }
  await Promise.all([...pn].map(async n => { const a = await anim(base + `units/proj/${n}`); if (a) proj[n] = a; }));
  for (const [s, a] of Object.entries(foes)) { const p = a.states.attack?.projectile, f = proj[`${sheet[s]}_${p}`]; if (p && f) proj[`${s}_${p}`] = f; }
  const crypt = cImg && cEm && cJson ? { img: cImg, em: cEm, x: cJson.x, top: cJson.top, portal: pImg, portalE: pEm, pf: pJson } : null;
  return { atlas: L['atlas.png'], atlasE: L['atlas_e.png'], white: tinted(L['atlas.png'], 'white'), dim: tinted(L['atlas.png'], 'dim'), meta, bg, fgPine: L['fg_pine.png'], crypt, hero, units, foes, proj };
}
