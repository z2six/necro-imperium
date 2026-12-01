// World map (vertical, scrolls up) and the conquest ceremony.
import { REGIONS, ENEMY, WAVES_PER_REGION, CRYPT_MAX, cryptCost, RULES_FROM_REIGN, ETERNAL_AFTER } from '../content';
import { eternalUnlocked } from '../core/mods';
import { reliefTargets, reliefGap, lostWaves, fallen, sealed, nextArrival, canSeal, titheShare, SEAL_PACK, RELIEF_STEP } from '../core/relief';
import { fmtTime } from '../core/format';
import { WORLDMAP } from '../content/worldmap';
import { track } from '../platform/telemetry';
import { startWorldFx } from './worldfx';
import type { UI } from './ui';

const UNCHARTED = ['marsh', 'sunspire', 'iron', 'cathedral'];
const pct = (x: number) => `+${Math.round(x * 100)}%`;

export function worldMap(ui: UI, sel?: number) {
  const g = ui.g, st = g.st, reign = st.prestige.count + 1, cur = st.region * WAVES_PER_REGION + st.wave - 1;
  const rulesOn = reign >= RULES_FROM_REIGN, eternal = eternalUnlocked(st);
  const keep = (document.querySelector('.wmv') as HTMLElement | null)?.scrollTop;
  const pick = sel ?? (ui as any).mapSel ?? st.region; (ui as any).mapSel = pick;
  const at = (x: number, y: number) => `left:${(x * 100).toFixed(2)}%;top:${(y * 100).toFixed(2)}%`;
  let over = '';
  // where the legion stands: the distance along the road between the landmarks of its region
  const youPos = () => {
    const ns = WORLDMAP.nodes[REGIONS[st.region].id]; if (!ns) return null;
    const w = Math.min(st.wave, WAVES_PER_REGION); let a = ns[0], b = ns[1];
    if (w >= 15) { a = ns[1]; b = ns[2]; }
    const t = Math.max(0, Math.min(1, (w - a.w) / Math.max(1, b.w - a.w)));
    const d = a.d + (b.d - a.d) * t;
    return { x: WORLDMAP.road[Math.min(WORLDMAP.road.length - 1, Math.round(d / 4))], y: (WORLDMAP.h - 1 - d) / WORLDMAP.h };
  };
  const youAt = () => youPos()?.y ?? null;
  REGIONS.forEach((r, i) => {
    const ns = WORLDMAP.nodes[r.id], band = WORLDMAP.bands[r.id]; if (!ns || !band) return;
    const held = !!st.realm.held[r.id], rec = st.realm.record[r.id], crypt = st.realm.crypts[r.id] ?? 0, reached = i <= st.regionUnlocked;
    if (!reached && !rec) over += `<div class="wm-fogband" style="top:${band.top * 100}%;height:${(band.bottom - band.top) * 100}%"></div>`;
    ns.forEach(n => {
      const gw = i * WAVES_PER_REGION + n.w - 1;
      const s = st.maxGw > gw ? 'done' : 'lock';
      const label = n.w === 1 ? '' : (s === 'lock' && !rec ? '???' : ENEMY[n.w === 15 ? r.midBoss : r.boss].name);
      over += `<div class="wm-pin s-${s}${n.w === 30 ? ' boss' : ''}" style="${at(n.lx ?? n.x, n.ly ?? n.y)}"><i></i>${label ? `<span>${label}</span>` : ''}</div>`;
    });
    const b = { x: ns[2].lx ?? ns[2].x, y: ns[2].ly ?? ns[2].y };
    const lost = lostWaves(st, r.id), down = fallen(st, r.id);
    if (held && down) over += `<div class="wm-flag faded" style="${at(b.x, b.y)}">${ui.ico('crown')}<span>retaken by the crown</span></div>`;
    else if (held) over += `<div class="wm-flag held" style="${at(b.x, b.y)}">${ui.ico('crown')}<span>${r.title}${lost ? ` · ${lost} waves lost` : ''}</span></div>`;
    else if (rec) over += `<div class="wm-flag faded" style="${at(b.x, b.y)}">${ui.ico('crown')}<span>held in reign ${rec}</span></div>`;
    if (held && reliefGap(i) && !down) {
      const t = nextArrival(st, i), sl = sealed(st, r.id), here = st.region === i;
      over += `<div class="wm-relief ${sl ? 'sealed' : ''}" style="${at(Math.min(.9, b.x + .1), band.top + .02)}"><i></i><span>${here ? 'relief army · held off by your legion' : sl ? `sealed · ${fmtTime(st.relief.regions[r.id].sealTo - st.clock)}` : `relief army · ${fmtTime(t)}`}</span></div>`;
    }
    if (crypt) over += `<div class="wm-crypt" style="${at(b.x, b.y + .012)}">crypt ${crypt}</div>`;
    const lb0 = WORLDMAP.labels[r.id] ?? { x: .3, y: (band.top + band.bottom) / 2 }, yy = youAt();
    const lb = i === st.region && yy !== null && Math.abs(yy - lb0.y) < .022 ? { x: lb0.x, y: yy + .013 } : lb0;   // never under the legion
    over += `<button class="wm-plaque ${i === pick ? 'sel' : ''} ${held ? 'held' : rec ? 'faded' : ''}" style="${at(Math.max(.02, Math.min(.6, lb.x - .19)), lb.y - .008)}" data-a="wmreg:${i}"><b>${reached || rec ? r.name : '???'}</b><span>${held ? (fallen(st, r.id) ? 'retaken' : lostWaves(st, r.id) ? `ruled · ${lostWaves(st, r.id)} lost` : 'ruled') : rec ? `held in reign ${rec}` : reached ? 'unconquered' : 'unexplored'}</span></button>`;
  });
  // the legion: on the road between the landmarks of its region
  const yp = youPos();
  if (yp) {
    over += `<div class="wm-you" style="${at(yp.x, yp.y)}"><i></i><span>your legion · wave ${st.wave}</span></div>`;
  }
  over += `<div class="wm-home" style="${at(WORLDMAP.crypt.x, WORLDMAP.crypt.y - .012)}">your crypt</div>`;
  // the rest of the kingdom, up to the crown city: painted, but under fog until those lands open
  for (const id of UNCHARTED) {
    const band = WORLDMAP.bands[id]; if (!band) continue;
    over += `<div class="wm-fogband far" style="top:${band.top * 100}%;height:${(band.bottom - band.top) * 100}%"></div>`;
    over += `<div class="wm-plaque far" style="${at(.56, (band.top + band.bottom) / 2)}"><b>???</b><span>uncharted</span></div>`;
  }
  const cap = WORLDMAP.bands.capital3;
  if (cap) over += `<div class="wm-plaque crown" style="${at(.06, .006)}"><b>Aurelgard</b><span>the crown city · the king waits</span></div>`;

  // the selected region's card
  const r = REGIONS[pick], i = pick;
  const held = !!st.realm.held[r.id], rec = st.realm.record[r.id], crypt = st.realm.crypts[r.id] ?? 0, reached = i <= st.regionUnlocked;
  const lost = lostWaves(st, r.id), down = fallen(st, r.id), share = titheShare(st, r.id);
  const status = held && down ? `<div class="wm-faded">${ui.ico('crown')} retaken by the crown · your banner fell. clear all ${WAVES_PER_REGION} waves to win it back.</div>`
    : held ? `<div class="jade">${ui.ico('crown')} ruled · ${r.title} · ${pct(r.tithe.held * share)} ${r.tithe.label}${lost ? ` <span class="mute">(of ${pct(r.tithe.held)})</span>` : ''}</div>`
    : rec ? `<div class="wm-faded">${ui.ico('crown')} held in reign ${rec} · the villagers took it back</div>`
    : `<div class="dim">${reached ? 'unconquered' : 'not yet reached'}</div>`;
  const rule = !reached && !rec ? '' : rulesOn ? `<div><span class="amber">${r.rule.name}:</span> <span class="mute">${r.rule.desc}</span></div>`
    : `<div class="dim">from your ${['', 'first', 'second', 'third', 'fourth'][RULES_FROM_REIGN as number]} reign the land fights back: ${r.rule.name}</div>`;
  const crow = eternal && rec ? `<div class="kv"><span>eternal crypt lv ${crypt}/${CRYPT_MAX}${crypt ? ` · ${pct(crypt * r.tithe.perCrypt)} ${r.tithe.label}, every reign` : ''}</span>${crypt < CRYPT_MAX
      ? `<button class="cta sm amb ${st.res.shards >= cryptCost(crypt) ? 'ok' : ''}" data-a="crypt:${r.id}"><span>${crypt ? 'deepen' : 'raise'}</span>${ui.ico('relic')}${cryptCost(crypt)}</button>` : '<span class="jade">max</span>'}</div>`
    : rec && st.prestige.count > 0 ? `<div class="dim">eternal crypts survive succession. they wake after your ${['', 'first', 'second', 'third', 'fourth', 'fifth'][ETERNAL_AFTER as number] ?? ETERNAL_AFTER + 'th'} succession.</div>` : '';
  let relief = '';
  if (held && reliefGap(i)) {
    const t = nextArrival(st, i), sl = sealed(st, r.id), here = st.region === i;
    relief = `<div class="kv"><span>${lost ? `<span class="red">the crown holds waves ${WAVES_PER_REGION - lost + 1}–${WAVES_PER_REGION}</span>` : 'all waves held'}${down ? '' : ` · ${here ? 'your legion holds the relief army off' : sl ? `<span class="jade">sealed ${fmtTime(st.relief.regions[r.id].sealTo - st.clock)}</span>, then ${RELIEF_STEP} waves fall in ${fmtTime(t)}` : `relief army: ${RELIEF_STEP} waves fall in <span class="amber">${fmtTime(t)}</span>`}`}</span>
</div>${down ? '' : `<div class="btns wm-sealbtns"><button class="cta sm ${canSeal(st, i, 'free') ? 'ok' : ''}" data-a="seal:${i}:free"><span>free ${sl ? '+' : ''}6h</span></button><button class="cta sm ${canSeal(st, i, 'bought') ? 'ok' : ''}" data-a="seal:${i}:bought"><span>seal ${sl ? '+' : ''}12h (${st.relief.bought})</span></button></div>`}
      <div class="dim">a full refill takes ${fmtTime(r.relief * 3600)}: ${RELIEF_STEP} waves every ${fmtTime(reliefGap(i))}. free seal 6h, bought seal 12h.</div>`;
  }
  const backTo = !!st.reclaim && st.reclaim.back.region === i;
  const label = backTo ? 'back to the front' : reached && st.region !== i ? (lost ? `reclaim ${lost} waves` : 'march here') : '';
  const go = label ? `<div class="btns"><button class="cta sm ${lost && !backTo ? 'amb ' : ''}ok" data-a="travel:${i}"><span>${label}</span></button></div>` : '';
  const card = `<div class="wm-r ${held ? 'held' : rec ? 'faded' : ''}"><div class="wm-h"><span>${reached || rec ? r.name : '???'}</span></div>
    ${reached || rec ? `<div class="mute">${r.desc}</div>` : ''}${status}${relief}${rule}${crow}${go}</div>`;

  const R = st.relief;
  const sealBar = reliefTargets(st).length || R.bought
    ? `<div class="kv wm-seals"><span>${ui.ico('crown')} seals: ${R.free >= 1 ? '<span class="jade">1 free</span>' : `free seal in ${fmtTime(R.freeAt - st.clock)}`}${R.bought ? ` · ${R.bought} kept` : ''}</span><button class="cta sm" data-a="sealpack"><span>12h seal · ${SEAL_PACK.price}</span></button></div>` : '';
  ui.modalCard(`<h2>the world</h2><div class="mute">reign ${reign} · ${Object.keys(st.realm.held).filter(id => !fallen(st, id)).length} of ${REGIONS.length} regions ruled · tap a region</div>${sealBar}
    <div class="wmv"><div class="wmi" style="aspect-ratio:${WORLDMAP.w}/${WORLDMAP.h}"><img src="assets/worldmap.png" alt="">${over}</div></div>
    ${card}<div class="btns"><button class="cta ok" data-a="close"><span class="l">close</span></button></div>`);
  const v = document.querySelector('.wmv') as HTMLElement | null, box = document.querySelector('.wmi') as HTMLElement | null, you = document.querySelector('.wm-you') as HTMLElement | null;
  if (v) {
    if (keep !== undefined) v.scrollTop = keep;
    else if (you) { const img = v.querySelector('img') as HTMLImageElement; const place = () => { v.scrollTop = you.offsetTop - v.clientHeight / 2; }; if (img.complete) place(); else img.onload = place; }
  }
  if (v && box) startWorldFx(v, box, { reduce: st.settings.reduceMotion, quality: st.settings.quality });
  if (sel === undefined) track('map_open', { reign, gw: cur });
}

export function conquest(ui: UI, i: number) {
  const g = ui.g, st = g.st, r = REGIONS[i], next = REGIONS[i + 1];
  track('region_conquered', { region: r.id, reign: st.prestige.count + 1 });
  ui.modalCard(`<h2 class="amber">${r.name} is yours</h2>
    <div>${ENEMY[r.boss].name} has fallen. you are now <span class="amber">${r.title}</span>.</div>
    <div class="mute">while you hold it: ${pct(r.tithe.held)} ${r.tithe.label}.</div>
    <div class="mute">${next ? `the villagers of ${next.name} are already marching on you.` : 'the kingdom will not stop coming. hold the wall.'}</div>
    <div class="dim">when your reign ends the villagers take it back. your banner stays on the map.</div>
    <div class="btns"><button class="cta amb ok" data-a="raisecrypt:${i}"><span class="l">raise your crypt here</span></button></div>`);
}
