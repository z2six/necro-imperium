export interface SpriteMeta { x: number; y: number; w: number; h: number; anim: string; legs: number; foot: number; cx: number; enemy: boolean; frames?: number }
export interface Assets {
  atlas: HTMLImageElement; atlasE: HTMLImageElement; white: HTMLCanvasElement; dim: HTMLCanvasElement;
  meta: Record<string, SpriteMeta>;
  bg: Record<string, { col: HTMLImageElement; em: HTMLImageElement }>;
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
  for (const b of BGS) bg[b] = { col: L[`bg_${b}.png`], em: L[`bg_${b}_e.png`] };
  return { atlas: L['atlas.png'], atlasE: L['atlas_e.png'], white: tinted(L['atlas.png'], 'white'), dim: tinted(L['atlas.png'], 'dim'), meta, bg, fgPine: L['fg_pine.png'] };
}
