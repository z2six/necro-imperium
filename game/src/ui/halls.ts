// The crypt halls: every menu-only system lives in a hall of its own, never on the battlefield (owner rule
// 2026-12-06: only what affects the battle stays in the battle scene). One full-screen layer above the game
// with two views: the hub (a tile per hall) and a hall (its art at the top, its building and content below).
//
// A new menu feature = one entry in HALLS below (and its art in assets/halls/ when Art delivers it).
// Entry points: the "halls" chip in the HUD, the "halls" button at the end of the drawer's tabs, and deep
// links (ui.openHall(id)) from toasts, unlocks and cards. Android back: hall -> hub -> battle.
import { STRUCT, RESEARCH, SLOTS } from '../core/content';
import { canAfford, structCost, sigilsForSuccession } from '../core/mods';
import { fmt, fmtTime } from '../core/format';
import { FORM_STATS } from '../content/forms';
import { formOf, tombOpen } from '../core/catacombs';
import { UNLOCK, isOpen } from '../core/unlocks';
import { RES_ICON } from './shared';
import * as P from './panes';
import { cataBody } from './catacombs';
import type { UI } from './ui';

export interface HallDef {
  id: string;
  name: string;
  /** atlas icon (i_<icon>) for the placeholder art and the hall's header */
  icon: string;
  /** the hall's light: tints its placeholder art and its tile border */
  col: string;
  /** what the hall is for, one line under its name */
  blurb: string;
  /** the structure built and upgraded at the top of the hall, if it has one */
  struct?: string;
  /** resources shown in the hall's header */
  res: string[];
  /** Art's renders in assets/halls/: <id>_tile.png (hub tile) and <id>.png (the hall backdrop); placeholder art until then */
  art?: boolean;
  open: (ui: UI) => boolean;
  /** shown on the sealed tile: how the player opens it */
  tease: (ui: UI) => string;
  /** one live line on the tile */
  status: (ui: UI) => string;
  /** something waits for the player here: a dot on the tile, the chip and the drawer button */
  dot: (ui: UI) => boolean;
  body: (ui: UI) => string;
}

const lv = (ui: UI, id: string) => ui.g.st.structs[id] ?? 0;
const canBuild = (ui: UI, id: string) => ui.g.structUnlocked(id) && lv(ui, id) < STRUCT[id].max && canAfford(ui.g.st, structCost(id, lv(ui, id)));
const relicsWorn = (ui: UI) => Object.values(ui.g.st.relics.equipped).filter(Boolean).length;
const formsWaiting = (ui: UI) => Object.keys(FORM_STATS).filter(id => tombOpen(ui.g.st, id) && !formOf(ui.g.st, id)).length;
const plural = (n: number, w: string) => `${n} ${w}${n === 1 ? '' : 's'}`;

// in the order the player usually opens them (ECONOMY §13): first relic (wave 10), research (Brann), succession (day 3),
// the Plague Lab (day 4), the Mausoleum (day 7), the Catacombs (sealed door day 1, open day 9)
export const HALLS: HallDef[] = [
  { id: 'reliquary', name: 'reliquary', icon: 'relic', col: '#ffbe6e', blurb: 'wear the relics you take from elites and bosses', struct: 'reliquary', res: ['shards', 'gold', 'bones', 'essence'],
    open: ui => Object.keys(ui.g.st.relics.owned).length > 0 || ui.g.structUnlocked('reliquary'),
    tease: () => 'take your first relic from an elite',
    status: ui => `${relicsWorn(ui)}/${ui.g.m.slots} slots worn · ${plural(Object.keys(ui.g.st.relics.owned).length, 'relic')}`,
    dot: ui => (relicsWorn(ui) < ui.g.m.slots && Object.keys(ui.g.st.relics.owned).length > relicsWorn(ui)),
    body: ui => P.paneRelics(ui) },
  { id: 'library', name: 'library of ash', icon: 'scroll', col: '#6effcd', blurb: 'research that strengthens the legion and opens new rites', struct: 'library', res: ['gold', 'bones', 'essence'],
    open: ui => ui.g.structUnlocked('library'),
    tease: () => UNLOCK.research.tease,
    status: ui => { const st = ui.g.st, a = st.research.active[0]; if (!lv(ui, 'library')) return 'ready to build';
      return a ? `studying ${RESEARCH.find(r => r.id === a.id)!.name} · ${fmtTime(a.left / ui.g.m.research)}` : `${plural(ui.g.m.desks, 'desk')} free`; },
    dot: ui => { const g = ui.g, st = g.st; return !lv(ui, 'library') ? canBuild(ui, 'library')
      : st.research.active.length < g.m.desks && RESEARCH.some(r => g.researchAvailable(r.id) && canAfford(st, r.cost)); },
    body: ui => P.paneResearch(ui) },
  { id: 'throne', name: 'throne of night', icon: 'crown', col: '#c08cff', blurb: 'seal your power and begin a stronger reign', struct: 'throne', res: ['sigils', 'gold', 'bones', 'essence'],
    open: ui => ui.g.structUnlocked('throne') || ui.g.st.prestige.count > 0 || lv(ui, 'throne') > 0,
    tease: ui => ui.g.st.codex.bosses.lantern ? 'perform the rite of succession in the library of ash' : 'defeat the lantern priest, then perform the rite of succession',
    status: ui => lv(ui, 'throne') ? `succession now grants ${fmt(sigilsForSuccession(ui.g.st, ui.g.m))} sigils` : 'ready to build',
    dot: ui => ui.g.canSucceed() || (!lv(ui, 'throne') && canBuild(ui, 'throne')),
    body: ui => P.paneThrone(ui) },
  { id: 'plague', name: 'plague lab', icon: 'flask', col: '#a8d84a', blurb: 'toxins, flesh horrors and the plague, paid in blood vials', res: ['vials'],
    open: () => false,   // MGDD §10, ALPHA_SYSTEMS: not built yet; its hall shows once the system exists
    tease: ui => isOpen(ui.g.st, 'blood') ? 'the alchemists are still at work' : UNLOCK.blood.tease,
    status: () => '', dot: () => false, body: () => '' },
  { id: 'mausoleum', name: 'mausoleum', icon: 'skull', col: '#8fb4ff', blurb: 'your raised champions, best relics and conquests on show', res: [],
    open: () => false,   // MGDD §10 and §24 Mausoleum Hall: not built yet; Art is drawing the hall
    tease: () => 'raise your first champion',
    status: () => '', dot: () => false, body: () => '' },
  { id: 'catacombs', name: 'the catacombs', icon: 'portal', col: '#d8c8a0', blurb: 'open tombs beneath the crypt and choose each unit\'s form', res: ['keys'],
    open: ui => isOpen(ui.g.st, 'catacombs'),
    tease: () => UNLOCK.catacombs.tease,
    status: ui => { const w = formsWaiting(ui); return `${plural(ui.g.st.cata.keys, 'tomb key')}${w ? ` · ${plural(w, 'form')} to choose` : ''}`; },
    dot: ui => ui.g.st.cata.keys > 0 || formsWaiting(ui) > 0,
    body: ui => cataBody(ui, (ui as any).cataSel) },
];
export const HALL = Object.fromEntries(HALLS.map(h => [h.id, h])) as Record<string, HallDef>;

/** the halls layer's state; lives on the UI */
export interface HallsView { shown: boolean; id: string | null; t: number; seen: Set<string> | null; last: string }

export const anyHallOpen = (ui: UI) => HALLS.some(h => h.open(ui));
export const anyHallDot = (ui: UI) => HALLS.some(h => h.open(ui) && h.dot(ui));

function layer() {
  let el = document.getElementById('halls');
  if (!el) { el = document.createElement('div'); el.id = 'halls'; document.getElementById('app')!.appendChild(el); }
  return el;
}

/** a big pixel icon for placeholder art (atlas icons are 16 px; scaled whole so they stay crisp) */
function bigIcon(ui: UI, name: string, scale: number) {
  return `<span class="hl-ico" style="transform:scale(${scale})">${ui.ico(name)}</span>`;
}
function art(ui: UI, h: HallDef, kind: 'tile' | 'hero') {
  if (h.art) return `<img class="hl-img" src="assets/halls/${h.id}${kind === 'tile' ? '_tile' : ''}.png" alt="">`;
  return `<div class="hl-ph">${bigIcon(ui, h.icon, kind === 'tile' ? 3 : 5)}</div>`;
}
function resLine(ui: UI, keys: string[]) {
  const st = ui.g.st;
  return keys.map(k => k === 'keys' ? `<span>${fmt(st.cata.keys)} keys</span>`
    : `<span>${fmt((st.res as any)[k] ?? 0)}${ui.ico(RES_ICON[k] ?? k)}</span>`).join('');
}

function hubHtml(ui: UI) {
  const tiles = HALLS.map(h => {
    const open = h.open(ui), l = h.struct ? lv(ui, h.struct) : 0;
    return `<button class="hl-tile ${open ? '' : 'sealed'}" data-a="hall:${h.id}" style="--hc:${h.col}">
      <div class="hl-art">${art(ui, h, 'tile')}${open ? '' : '<span class="hl-seal">sealed</span>'}</div>
      <div class="hl-cap"><b>${h.name}${open && l ? ` <span class="jade">lv ${l}</span>` : ''}</b><span class="${open ? '' : 'mute'}">${open ? h.status(ui) : h.tease(ui)}</span></div>
      ${open && h.dot(ui) ? '<i class="hl-dot"></i>' : ''}</button>`;
  }).join('');
  return `<div class="hl-top t"><button class="chip" data-a="hallsclose">◂ battle</button><div class="hl-title"><b>the crypt halls</b><span class="mute">everything beyond the battlefield</span></div></div>
    <div class="hl-grid">${tiles}</div>`;
}

function hallHtml(ui: UI, h: HallDef) {
  return `<div class="hl-top t"><button class="chip" data-a="halls">◂ halls</button><div class="hl-title"><b>${h.name}</b></div></div>
    <div class="hl-hero" style="--hc:${h.col}">${art(ui, h, 'hero')}<div class="hl-blurb t">${h.blurb}</div><div class="hl-res t">${resLine(ui, h.res)}</div></div>
    <div class="hl-sheet" id="hallpane"></div>`;
}
function hallBody(ui: UI, h: HallDef) { return (h.struct ? P.structRow(ui, h.struct) : '') + h.body(ui); }

/** draw the layer; force rebuilds it, otherwise only changed parts are replaced (the sheet keeps its scroll) */
export function renderHalls(ui: UI, force = false) {
  const v = ui.halls, el = layer();
  el.classList.toggle('show', v.shown); if (!v.shown) { el.innerHTML = ''; v.last = ''; return; }
  const h = v.id ? HALL[v.id] : null;
  if (!h) { const html = hubHtml(ui); if (force || html !== v.last) { el.innerHTML = html; v.last = html; } return; }
  if (force || !el.querySelector('#hallpane')) { el.innerHTML = hallHtml(ui, h); v.last = ''; }
  const res = el.querySelector('.hl-res') as HTMLElement, rl = resLine(ui, h.res); if (res.innerHTML !== rl) res.innerHTML = rl;
  const body = hallBody(ui, h), pane = el.querySelector('#hallpane') as HTMLElement;
  if (force || body !== v.last) { const sc = pane.scrollTop; pane.innerHTML = body; pane.scrollTop = force ? 0 : sc; v.last = body; }
}

/** open the hub (id null) or one hall; a sealed hall only tells how to open it */
export function openHall(ui: UI, id: string | null) {
  if (id && HALL[id] && !HALL[id].open(ui)) { ui.toast(`${HALL[id].name}: ${HALL[id].tease(ui)}.`); if (!ui.halls.shown) return; id = null; }
  ui.halls.shown = true; ui.halls.id = id; renderHalls(ui, true);
}
export function closeHalls(ui: UI) { ui.halls.shown = false; ui.halls.id = null; renderHalls(ui, true); }
/** android back: hall -> hub -> battle; false when the layer is not shown */
export function hallsBack(ui: UI) { if (!ui.halls.shown) return false; if (ui.halls.id) openHall(ui, null); else closeHalls(ui); return true; }

/** per frame: refresh what is shown, and announce a hall the moment it opens */
export function hallsFrame(ui: UI, dt: number) {
  const v = ui.halls;
  const now = new Set(HALLS.filter(h => h.open(ui)).map(h => h.id));
  if (v.seen) for (const id of now) if (!v.seen.has(id)) ui.toast(`a new hall opens: <span class="jade">${HALL[id].name}</span> · halls`);
  v.seen = now;
  if (v.shown) { v.t += dt; if (v.t > .25) { v.t = 0; renderHalls(ui); } }
}
