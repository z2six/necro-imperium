export interface SpriteMeta { x: number; y: number; w: number; h: number; anim: string; legs: number; foot: number; cx: number; enemy: boolean; frames?: number }
/** a point light baked into a backdrop, replayed live: x, y (world), radius, colour, strength, 'fire' flickers / 'lamp' breathes */
export type BgLight = [number, number, number, string, number, string];
/** backdrops may be wider than the 520-unit battle world: a wider one extends BG_MARGIN units past the left edge
 *  (so the whole crypt shows: art plan 1040 wide, world x 0 at pixel 260) and the rest past the right (the gate the living pour out of). Height stays 480. */
export const BG_MARGIN = 260;
export interface Assets {
  atlas: HTMLImageElement; atlasE: HTMLImageElement; white: HTMLCanvasElement; dim: HTMLCanvasElement;
  meta: Record<string, SpriteMeta>;
  bg: Record<string, { col: HTMLImageElement; em: HTMLImageElement; lights: BgLight[] }>;
  fgPine: HTMLImageElement;
}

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
  const lights = await Promise.all(BGS.map(b => fetch(base + `bg_${b}.lights.json`).then(r => r.ok ? r.json() : []).catch(() => [])));
  BGS.forEach((b, i) => bg[b] = { col: L[`bg_${b}.png`], em: L[`bg_${b}_e.png`], lights: lights[i] as BgLight[] });
  return { atlas: L['atlas.png'], atlasE: L['atlas_e.png'], white: tinted(L['atlas.png'], 'white'), dim: tinted(L['atlas.png'], 'dim'), meta, bg, fgPine: L['fg_pine.png'] };
}
