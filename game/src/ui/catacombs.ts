// The Catacombs screen (MGDD §07b): a map of the maze, the door you selected, and the unit tombs with their B/C picks.
// Basic alpha look: coloured cells on a grid; the art pipeline's passage, door and key-turn art replace it later.
import { DOORS, DOOR, DOOR_INFO, CATA_ROOT } from '../content/catacombs';
import { FORM_STATS, formDef } from '../content/forms';
import { UNIT, REGIONS } from '../core/content';
import { doorBlock, doorOpen, doorCost, tombOpen, formOf, canExhume, dualSlots, wingOpen } from '../core/catacombs';
import type { UI } from './ui';

const ROWS = Math.max(...DOORS.map(d => d.y));
const COLS = Math.max(...DOORS.map(d => d.x)) + 1;

/** the Catacombs in a modal card (kept for callers outside the halls) */
export function cataCard(ui: UI, sel?: string) {
  ui.modalCard(`<h2>the catacombs</h2>${cataBody(ui, sel)}
    <div class="btns"><button class="cta ok" data-a="close"><span class="l">close</span></button></div>`);
}
/** the Catacombs' content, shown in its hall (ui/halls.ts) */
export function cataBody(ui: UI, sel?: string) {
  const g = ui.g, st = g.st, c = st.cata; const cur = sel ?? (ui as any).cataSel ?? ''; (ui as any).cataSel = cur;
  // the map: wings are columns (one per region), passages run downward from the spine at the top
  let cells = `<div style="display:grid;grid-template-columns:repeat(${COLS},1fr);gap:3px;margin:6px 0">`;
  for (let x = 0; x < COLS; x++) cells += `<div class="dim" style="font-size:9px;text-align:center;overflow:hidden;white-space:nowrap">${wingOpen(st, x) ? (REGIONS[x]?.name.split(' ')[0] ?? '') : '?'}</div>`;
  for (let y = 1; y <= ROWS; y++) for (let x = 0; x < COLS; x++) {
    const d = DOORS.find(o => o.x === x && o.y === y);
    if (!d) { cells += '<div></div>'; continue; }
    const inf = DOOR_INFO[d.type], open = doorOpen(st, d.id), can = !doorBlock(st, d.id), wing = wingOpen(st, d.wing);
    const bg = open ? inf.col : 'transparent', bd = can ? '#6effcd' : wing ? inf.col : '#3c424c';
    cells += `<button data-a="door:${d.id}" style="height:30px;border:1px solid ${bd};background:${bg};opacity:${wing ? 1 : .35};border-radius:4px;color:${open ? '#111' : inf.col};font-size:10px;${cur === d.id ? 'outline:2px solid #fff;' : ''}">${d.type === 'tomb' ? '⚱' : d.type === 'spell' ? '✶' : d.type === 'vault' ? '▣' : d.type === 'shrine' ? '◆' : '•'}</button>`;
  }
  cells += '</div>';
  // the selected door
  let info = `<div class="mute">tap a door. a door opens only next to one already open, and only once its wing is open: each region you conquer for the first time opens a wing.</div>`;
  const d = DOOR[cur];
  if (d) {
    const inf = DOOR_INFO[d.type], open = doorOpen(st, d.id), why = doorBlock(st, d.id);
    const what = d.type === 'tomb' ? `opens the ${UNIT[d.unit!].name}'s b and c forms` : d.type === 'spell' ? 'grants a new spell' : effText(d.eff);
    info = `<div class="row"><div class="mid"><span class="nm" style="color:${inf.col}">${d.name}</span><span class="mute">${inf.name} · ${what}</span></div>
      ${open ? '<span class="jade">open</span>' : `<button class="cta ${why ? '' : 'ok'}" data-a="dooropen:${d.id}"><span class="l">open</span><span class="c">${doorCost(d.id)} key${doorCost(d.id) > 1 ? 's' : ''}</span></button>`}</div>
      ${!open && why ? `<div class="dim">${why}</div>` : ''}`;
  }
  // unit tombs: pick a form, or exhume, or set a dual split
  let tombs = '';
  for (const id of Object.keys(FORM_STATS)) {
    if (!tombOpen(st, id)) continue;
    const u = UNIT[id], f = formOf(st, id), dual = c.dual[id];
    const opt = (k: 1 | 2) => { const fd = FORM_STATS[id][k - 1]; return `<button class="cta ${f === k ? 'ok' : f ? 'mute' : 'amb ok'}" data-a="pick:${id}:${k}"><span class="l">${'abc'[k]}: ${fd.name}</span><span class="c">${fd.role}</span></button>`; };
    tombs += `<div class="row"><div class="mid"><span class="nm">${u.name}${f ? ` <span class="jade">(${FORM_STATS[id][f - 1].name})</span>` : ''}</span>
      <span class="mute">${f ? formDef(u, f).desc : 'choose its form. the choice holds until you exhume it or your dominion ends.'}</span>
      ${dual !== undefined ? `<span class="amber">twin graves: ${dual}% b / ${100 - dual}% c</span>` : ''}</div></div>
      <div class="btns">${opt(1)}${opt(2)}${f ? `<button class="cta ${canExhume(st, id) ? '' : 'mute'}" data-a="exhume:${id}"><span class="l">exhume</span><span class="c">${c.freeUsed ? `writ (${c.writs})` : 'first one free'}</span></button>` : ''}
      ${dualSlots(st) ? `<button class="cta" data-a="dual:${id}:${dual === undefined ? 50 : dual >= 100 ? 'off' : dual + 25}"><span class="l">twin</span><span class="c">${dual === undefined ? 'set 50/50' : dual >= 100 ? 'off' : `${Math.min(100, dual + 25)}% b`}</span></button>` : ''}</div>`;
  }
  const dualUsed = Object.keys(c.dual).length;
  return `<div class="mute"><span class="amber">${c.keys} tomb key${c.keys === 1 ? '' : 's'}</span> · ${c.writs} exhumation writ${c.writs === 1 ? '' : 's'}${dualSlots(st) ? ` · twin graves ${dualUsed}/${dualSlots(st)}` : ''}</div>
    ${cells}${info}${tombs ? `<h3>unit tombs</h3>${tombs}` : ''}
    <div class="dim">keys come from first conquests, first boss kills and dominions, and are never lost. doors and form picks reset when your dominion ends.</div>`;
}
function effText(e?: import('../content/catacombs').CataEff) {
  if (!e) return '';
  const p = (v: number) => `+${Math.round(v * 100)}%`;
  const out: string[] = [];
  if (e.dmgAll) out.push(`legion damage ${p(e.dmgAll)}`); if (e.hpAll) out.push(`legion health ${p(e.hpAll)}`);
  if (e.fam) { if (e.fam.dmg) out.push(`${e.fam.f} damage ${p(e.fam.dmg)}`); if (e.fam.hp) out.push(`${e.fam.f} health ${p(e.fam.hp)}`); }
  if (e.cap) out.push(`capacity +${e.cap}`); if (e.respawn) out.push(`respawn ${Math.round(e.respawn * 100)}% faster`);
  if (e.summonDiscount) out.push(`summons ${Math.round(e.summonDiscount * 100)}% cheaper`); if (e.skelDiscount) out.push(`skeletons ${Math.round(e.skelDiscount * 100)}% cheaper`);
  return out.join(', ');
}
export { CATA_ROOT };
