// The necromancer: level, experience and the six talent branches.
import { BRANCHES, TALENTS, TIER_GATE, LEVEL_MAX, respecCost } from '../content/talents';
import { necroLevel, pointsFree, spentIn, rank, canLearn } from '../core/necro';
import { fmt } from '../core/format';
import type { UI } from './ui';

/** the row at the top of the legion tab */
export function necroRow(ui: UI) {
  const st = ui.g.st, L = necroLevel(st.necro.xp), free = pointsFree(st);
  const f = L.need ? L.into / L.need : 1;
  return `<div class="row nrow">${ui.portrait('necromancer')}<div class="mid"><span class="nm">necromancer <span class="jade">lv ${L.lvl}${L.lvl >= LEVEL_MAX ? ' max' : ''}</span></span>
    <div class="obar"><i style="width:${(f * 100).toFixed(1)}%"></i></div><span class="mute">${L.need ? `${fmt(L.into)} / ${fmt(L.need)} experience · from waves, bosses, conquest, research and orders` : 'the dark has nothing left to teach'}</span></div>
    <button class="cta ${free > 0 ? 'amb ok' : ''}" data-a="talents"><span class="l">grimoire</span><span class="c">${free > 0 ? `${free} to spend` : `${spentIn(st)} spent`}</span></button></div>`;
}

export function talentCard(ui: UI, branch?: string) {
  const g = ui.g, st = g.st, free = pointsFree(st), sel = (branch ?? (ui as any).talBranch ?? 'harvest'); (ui as any).talBranch = sel;
  const tabs = BRANCHES.map(b => `<button class="${b.id === sel ? 'on' : 'mute'}" data-a="talb:${b.id}">${b.name}<i>${spentIn(st, b.id) || ''}</i></button>`).join('');
  const b = BRANCHES.find(x => x.id === sel)!, inB = spentIn(st, b.id);
  let rows = '';
  for (let tier = 0; tier < 4; tier++) {
    const open = inB >= TIER_GATE[tier];
    rows += `<div class="sec"><span>${tier === 3 ? 'mastery' : 'tier ' + (tier + 1)}</span><span class="mute">${open ? '' : `spend ${TIER_GATE[tier] - inB} more in ${b.name}`}</span></div>`;
    for (const t of TALENTS.filter(x => x.branch === b.id && x.tier === tier)) {
      const r = rank(st, t.id), max = r >= t.max, ok = canLearn(st, t.id);
      rows += `<div class="row ${open ? '' : 'locked'}"><div class="mid"><span class="nm ${tier === 3 ? 'amber' : ''}">${t.name} <span class="jade">${r}/${t.max}</span></span><span class="mute">${t.desc}</span></div>
        <button class="cta sm ${ok ? 'ok' : ''}" data-a="learn:${t.id}"><span class="l">${max ? 'max' : 'learn'}</span></button></div>`;
    }
  }
  const spent = spentIn(st), rc = respecCost(spent);
  ui.modalCard(`<h2>the grimoire</h2><div class="mute">level ${necroLevel(st.necro.xp).lvl} · <span class="${free > 0 ? 'amber' : ''}">${free} point${free === 1 ? '' : 's'} to spend</span> · one point per level, kept forever</div>
    <div class="opts tal">${tabs}</div><div class="mute">${b.desc}</div><div class="tlist">${rows}</div>
    <div class="btns">${spent ? `<button class="cta sm" data-a="respec"><span class="l">unbind all</span><span class="c">${rc ? `${ui.ico('relic')}${rc}` : 'free'}</span></button>` : ''}<button class="cta ok" data-a="close"><span class="l">close</span></button></div>`);
}
