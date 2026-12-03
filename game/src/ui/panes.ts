// Drawer tabs: one function per tab. A new tab = a function here + an entry in TABS (ui/shared.ts).
import { Game, OfflineReport } from '../core/game';
import { rowOf } from '../core/formation';
import { GLIMPSE, KEEPSAKES } from '../content/keepsakes';
import { keepsakeValue } from '../core/glimpses';
import { GameState } from '../core/state';
import { Scene } from '../render/scene';
import { Assets } from '../render/assets';
import { SEAL_PACK } from '../core/relief';
import { UNITS, UNIT, STRUCTS, STRUCT, RESEARCH, RELICS, RELIC, SLOTS, EXPEDITIONS, EXP, SIGILS, SPELLS, PRODUCTS, REGIONS, ENEMIES, BOSSES, ENEMY,
  RARITY_COLOR, Cost, Res, SpellId, Slot, WAVES_PER_REGION, AdPlacement } from '../core/content';
import { lvlCost, summonCost, structCost, canAfford, unitStats, unitCap, usedCap, awayCount, sigilsForSuccession, sigilNodeCost, relicValue, gwOf } from '../core/mods';
import { fmt, fmtTime } from '../core/format';
import { providers, AdMobAds } from '../platform/monetization';
import { audio } from '../platform/audio';
import { native } from '../platform/native';
import { cloud, CLOUD_CONFIG } from '../platform/cloud';
import { SAVE_NS } from '../core/save';
import { track } from '../platform/telemetry';
import type { UI } from './ui';
import { objReward, objText } from '../content/objectives';
import { $, RES_ICON, TABS } from './shared';
import type { Tab } from './shared';
import { necroRow } from './talents';
import { FORM_STATS, formDef } from '../content/forms';
import { formOf, tombOpen } from '../core/catacombs';
import { UNLOCK, isOpen } from '../core/unlocks';
import { TRAIT_INFO } from '../content/traits';
import { DOMINION_GATE, DOCTRINES, DOCTRINE_MAX, DOCTRINE_GROW, EDICTS, CORONATION, doctrineRankCost } from '../content/dominion';
import { CHALLENGE, CONTRACTS, CONTRACT, MUT, TIERS, CHALLENGES_FROM_GW, challengeGw, challengeReward } from '../content/challenges';

/** the Catacombs' entry in the legion tab: keys to spend and tombs waiting for a pick */
function cataRow(ui: UI) {
  const st = ui.g.st; if (!isOpen(st, 'catacombs')) return '';
  const waiting = Object.keys(FORM_STATS).filter(id => tombOpen(st, id) && !formOf(st, id)).length;
  return `<div class="row"><div class="mid"><span class="nm">the catacombs</span><span class="mute">${st.cata.keys} tomb key${st.cata.keys === 1 ? '' : 's'}${waiting ? ` · ${waiting} form${waiting > 1 ? 's' : ''} to choose` : ''}</span></div>
    <button class="cta ${st.cata.keys > 0 || waiting ? 'amb ok' : ''}" data-a="cata"><span class="l">enter</span></button></div>`;
}

export function paneLegion(ui: UI) {
    const g = ui.g, st = g.st, m = g.m; const bm = st.settings.buyMult;
    let h = necroRow(ui) + cataRow(ui) + `<div class="ph"><span>legion ${usedCap(st, m)}/${m.cap}</span><span class="opts">${[1, 10, 0].map(v => `<button data-a="mult:${v}" class="${bm === v ? 'on' : 'mute'}">${v ? 'x' + v : 'max'}</button>`).join('')}</span></div>`;
    if (st.tut.done) h += `<div class="note" title="formation and dual splits">presets ${st.presets.map((p, i) => `<button class="chip" data-a="psave:${i}">save ${i + 1}</button><button class="chip ${p ? '' : 'mute'}" data-a="pload:${i}">load ${i + 1}</button>`).join('')}</div>`;
    for (const u of UNITS) {
      const us = st.units[u.id]; const unl = g.unitUnlocked(u.id);
      if (!unl) {
        h += `<div class="row locked">${ui.portrait(u.sprite)}<div class="mid"><span class="nm">${u.name}</span><span class="mute">${u.unique ? UNLOCK[u.unique].tease : `reach wave ${(u.unlockGw % 30) + 1} of ${REGIONS[Math.floor(u.unlockGw / 30)].name}`}</span></div><div class="cta"><span class="l">locked</span></div></div>`;
        continue;
      }
      const fu = formDef(u, formOf(st, u.id)); const s = unitStats(st, m, fu); const lu = g.levelUpCount(u.id); const sc = summonCost(st, m, u);
      const capOk = g.capFree() >= unitCap(m, u); const away = awayCount(st, u.id);
      const statTxt = u.role === 'support' ? `heal ${fmt(u.heal! * s.hp / u.hp)}` : `dps ${fmt(s.dps)}`;
      const exp = ui.expanded === u.id;
      h += `<div class="row">${ui.portrait(u.sprite)}<div class="mid" data-a="expand:${u.id}"><span class="nm">${fu.name} <span class="mute">×${us.n}${away ? ` (${away} away)` : ''}</span></span>
        <span class="st"><span class="jade">lv ${us.lvl}</span><span class="mute">${statTxt}</span><span class="mute">hp ${fmt(s.hp)}</span></span>
        <div class="pb"><i style="width:${(us.lvl % 25) / 25 * 100}%"></i></div>${exp ? `<span class="ds">${u.desc} cap ${unitCap(m, u)} · ${u.family} · ${u.role}. next milestone lv ${Math.ceil((us.lvl + 1) / 25) * 25} (x1.35).</span><button class="chip" data-a="row:${u.id}">formation: ${rowOf(st, u.id, u.role)} row</button>` : ''}</div>
        <div class="side">${us.n > 0 ? `<button class="cta ${lu.ok ? 'ok' : ''}" data-a="lvl:${u.id}" data-hold="1"><span class="l">level up${lu.n > 1 ? ' x' + lu.n : ''}</span><span class="c">${ui.ico('soul')}${fmt(lu.cost)}</span></button>` : `<div class="cta"><span class="l mute">raise one first</span><span class="c mute">joins at lv ${g.joinLevel(u.id)}</span></div>`}
        <button class="cta sm ${canAfford(st, sc) && capOk ? 'ok' : ''}" data-a="raise:${u.id}"><span>${capOk ? 'raise +1' : 'no cap'}</span>${ui.costs(sc)}</button></div></div>`;
    }
    return h;
}

export function paneCrypt(ui: UI) {
    const g = ui.g, st = g.st;
    let h = `<div class="ph"><span>crypt structures</span><span class="mute">crypt hp ${fmt(g.battle.crypt.max)}</span></div>`;
    for (const s of STRUCTS) {
      const l = st.structs[s.id] ?? 0; const unl = g.structUnlocked(s.id);
      if (!unl) { h += `<div class="row locked"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico(s.icon)}</div><div class="mid"><span class="nm">${s.name}</span><span class="mute">${s.id === 'throne' ? (g.st.codex.bosses.lantern ? 'complete the rite of succession (research)' : 'defeat the lantern priest') : s.id === 'library' ? UNLOCK.research.tease : 'reach wave ' + ((s.unlockGw % 30) + 1) + ' of ' + REGIONS[Math.floor(s.unlockGw / 30)].name}</span></div><div class="cta"><span class="l">locked</span></div></div>`; continue; }
      const c = structCost(s.id, l); const max = l >= s.max;
      h += `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico(s.icon)}</div><div class="mid"><span class="nm">${s.name} <span class="jade">lv ${l}</span></span>
        <span class="mute">${l ? s.effect(l) : s.desc}</span>${s.id === 'well' && l ? `<span data-a="refine" class="${st.refine ? 'jade' : 'mute'}">[${st.refine ? 'x' : ' '}] refine 30% of souls into essence</span>` : ''}</div>
        <button class="cta ${!max && canAfford(st, c) ? 'ok' : ''}" data-a="build:${s.id}" data-hold="1"><span class="l">${max ? 'max' : l ? 'upgrade' : 'build'}</span>${max ? '' : `<span class="c">${ui.costs(c)}</span>`}</button></div>`;
    }
    return h;
}

export function paneResearch(ui: UI) {
    const g = ui.g, st = g.st;
    if ((st.structs.library ?? 0) < 1) return `<div class="note">build the library of ash in the crypt tab to begin research.</div>`;
    let h = `<div class="ph"><span>research</span><span class="mute">${st.research.active.length}/${g.m.desks} desks · speed x${g.m.research.toFixed(2)}</span></div>`;
    for (const a of st.research.active) {
      const d = RESEARCH.find(r => r.id === a.id)!;
      h += `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('scroll')}</div><div class="mid"><span class="nm">${d.name}</span><span class="mute">${d.desc}</span><div class="pb"><i style="width:${(1 - a.left / a.total) * 100}%"></i></div></div><div class="cta"><span class="l jade">${fmtTime(a.left / g.m.research)}</span></div></div>`;
    }
    const avail = RESEARCH.filter(r => g.researchAvailable(r.id));
    const locked = RESEARCH.filter(r => !st.research.done[r.id] && !st.research.active.some(a => a.id === r.id) && !g.researchAvailable(r.id));
    if (avail.length) h += `<div class="sec"><span>available</span></div>`;
    for (const r of avail) {
      const ok = canAfford(st, r.cost) && st.research.active.length < g.m.desks;
      h += `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('scroll')}</div><div class="mid"><span class="nm">${r.name} <span class="mute">${r.branch}</span></span><span class="mute">${r.desc}</span></div>
        <button class="cta ${ok ? 'ok' : ''}" data-a="study:${r.id}"><span class="l">study ${fmtTime(r.time / g.m.research)}</span><span class="c">${ui.costs(r.cost)}</span></button></div>`;
    }
    if (locked.length) h += `<div class="sec"><span>sealed</span></div>` + locked.map(r => `<div class="row locked"><div class="mid"><span class="nm">${r.name}</span><span class="mute">${r.req?.length ? 'needs ' + r.req.map(x => RESEARCH.find(y => y.id === x)!.name).join(', ') : ''}${r.gw ? ' · wave ' + ((r.gw % 30) + 1) + ' of ' + REGIONS[Math.floor(r.gw / 30)].name : ''}</span></div></div>`).join('');
    const done = RESEARCH.filter(r => st.research.done[r.id]);
    if (done.length) h += `<div class="sec"><span>known</span></div><div class="note">${done.map(r => r.name + (r.permanent ? ' ✦' : '')).join(' · ')}</div>`;
    return h;
}

export function paneRelics(ui: UI) {
    const g = ui.g, st = g.st, m = g.m;
    if (!Object.keys(st.relics.owned).length) return `<div class="note">no relics yet. elites and bosses carry them, and expeditions dig them up. your first relic opens a slot.</div>${ui.relicList(false)}`;
    let h = `<div class="ph"><span>relics</span><span>${ui.ico('relic')}${fmt(st.res.shards)} shards</span></div><div class="slots">`;
    const used = Object.values(st.relics.equipped).filter(Boolean).length;
    for (const s of SLOTS) {
      const id = st.relics.equipped[s]; const lock = !id && used >= m.slots;
      h += `<button class="slot ${lock ? 'lock' : ''}" ${id ? `data-a="unequip:${s}"` : ''}>${id ? ui.ico('relic') : ''}<span class="${id ? '' : 'mute'}" style="font-size:calc(var(--p)*8)">${id ? 'lv ' + st.relics.owned[id] : s}</span></button>`;
    }
    h += `</div><div class="note">${used}/${m.slots} slots in use. tap an equipped slot to remove it.${(st.structs.reliquary ?? 0) < 1 ? ' build the reliquary in the crypt tab for more slots.' : ''}</div>` + ui.relicList(true);
    return h;
}

export function relicList(ui: UI, can: boolean) {
    const g = ui.g, st = g.st;
    const owned = RELICS.filter(r => st.relics.owned[r.id]);
    if (!owned.length) return `<div class="note">no relics yet. bosses carry them, and expeditions dig them up.</div>`;
    return owned.map(r => {
      const lvl = st.relics.owned[r.id]; const eq = st.relics.equipped[r.slot] === r.id; const v = relicValue(st, r.id, g.m);
      const desc = r.desc.replace('{v}', (v * 100).toFixed(0)).replace('{v2}', ((lvl - 1) * 5).toFixed(0));
      const uc = g.relicUpCost(r.id);
      return `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('relic')}</div><div class="mid"><span class="nm" style="color:${RARITY_COLOR[r.rarity]}">${r.name}</span><span class="mute">${r.slot} · ${r.rarity} · lv ${lvl}</span><span class="ds">${desc}</span></div>
        <div class="side">${can ? `<button class="cta sm ${eq ? '' : 'ok'}" data-a="equip:${r.id}"><span>${eq ? 'equipped' : 'equip'}</span></button>` : ''}<button class="cta sm ${st.res.shards >= uc ? 'ok' : ''}" data-a="relicup:${r.id}">${ui.ico('relic')}<span>${uc}</span></button></div></div>`;
    }).join('');
}

export function paneRites(ui: UI) {
    const g = ui.g, st = g.st;
    let h = `<div class="ph"><span>expeditions</span><span class="mute">${st.exps.length}/${g.m.expSlots} parties out</span></div>`;
    if (!isOpen(st, 'expeditions')) h += `<div class="note">${UNLOCK.expeditions.tease} to send your dead on expeditions. they come back later with spoils.</div>`;
    else {
    st.exps.forEach((e, i) => {
      const d = EXP[e.id]; const left = e.end - st.clock; const done = left <= 0;
      const sq = Object.entries(e.squad).map(([k, n]) => `${n} ${UNIT[k].name}`).join(', ');
      h += `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('map')}</div><div class="mid"><span class="nm">${d.name}</span><span class="mute">${sq}</span><div class="pb"><i style="width:${Math.min(100, (st.clock - e.start) / (e.end - e.start) * 100)}%"></i></div></div>
        <div class="side">${done ? `<button class="cta ok" data-a="claim:${i}"><span class="l">claim</span></button>` : `<div class="cta"><span class="l jade">${fmtTime(left)}</span></div>${ui.adButton('hasten', `hasten:${i}`, 'hasten 50%')}`}</div></div>`;
    });
    for (const d of EXPEDITIONS) {
      if (st.exps.some(e => e.id === d.id)) continue;
      const unl = st.maxGw >= d.gw; const q = g.squadFor(d.id); const rw = g.expRewards(d.id);
      const ok = unl && q.ok && st.exps.length < g.m.expSlots;
      h += `<div class="row ${unl ? '' : 'locked'}"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('map')}</div><div class="mid"><span class="nm">${d.name} <span class="mute">${fmtTime(d.time / g.m.expSpeed)}</span></span>
        <span class="mute">${unl ? d.desc : 'reach wave ' + ((d.gw % 30) + 1) + ' of ' + REGIONS[Math.floor(d.gw / 30)].name}</span>
        ${unl ? `<span>${ui.costs(rw as Cost).replace(/class="red"/g, '')}${d.reward.relic ? ` <span class="amber">${d.reward.relic >= 1 ? 'relic' : Math.round(d.reward.relic * 100) + '% relic'}</span>` : ''}</span>` : ''}</div>
        <button class="cta ${ok ? 'ok' : ''}" data-a="send:${d.id}"><span class="l">send</span><span class="c mute" style="color:inherit">${d.cap} cap squad</span></button></div>`;
    }
    }
    h += `<div class="note">the squad leaves the battlefield until it returns. parties never die; they just take their time.</div>`;
    return h + challengesSection(ui) + contractsSection(ui);
}

/** this week's three challenges, each with bronze, silver and gold */
function challengesSection(ui: UI) {
    const g = ui.g, st = g.st, best = st.prestige.best;
    let h = `<div class="ph"><span>challenges</span><span class="mute">new on monday</span></div>`;
    if (!isOpen(st, 'weekly')) return h + `<div class="note">the challenge board ${UNLOCK.weekly.tease}.</div>`;
    if (!g.challengesOpen()) return h + `<div class="note">win the first region (wave ${CHALLENGES_FROM_GW}) to open the challenge board: short battles under strange rules, for shards, essence and experience.</div>`;
    for (const id of g.challengeBoard()) {
      const d = CHALLENGE[id], won = st.chal.done[id] ?? 0;
      h += `<div class="row chal"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('sword')}</div><div class="mid"><span class="nm">${d.name} <span class="mute">${d.waves} waves</span></span>
        <span class="mute">${d.desc}</span><span class="amber">${d.muts.map(m => MUT[m].name).join(' · ')}</span><span class="dim">${d.muts.map(m => MUT[m].desc).join(' ')}</span>
        <div class="tiers">${TIERS.map((t, i) => { const r = challengeReward(best, i), done = won > i, open = won >= i && !st.challenge;
          return `<button class="tier ${done ? 'done' : open ? 'ok' : ''}" data-a="chal:${id}.${i}"><b>${done ? `${t.name} ✓` : t.name}</b><span>wave ${challengeGw(best, i) + 1}</span><span>${ui.ico('relic')}${fmt(r.shards)}</span></button>`; }).join('')}</div></div></div>`;
    }
    return h + `<div class="note">your legion fights as it stands; your place in the campaign is kept. a retreat just ends the attempt. win a tier to open the next.</div>`;
}

/** one dark pact per reign, signed in the first region */
function contractsSection(ui: UI) {
    const g = ui.g, st = g.st;
    let h = `<div class="ph"><span>dark contracts</span><span class="mute">one per reign</span></div>`;
    if (!isOpen(st, 'darkknow')) return h + `<div class="note">dark contracts open when you ${UNLOCK.darkknow.tease}: a harder reign for a richer prize.</div>`;
    if (st.prestige.count < 1) return h + `<div class="note">after your first succession you may sign a dark contract at the start of each reign: a harder reign for a richer one.</div>`;
    if (st.contract) {
      const c = CONTRACT[st.contract];
      return h + `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('scroll')}</div><div class="mid"><span class="nm amber">${c.name}</span><span class="mute">${c.desc}</span><span class="jade">${c.reward}</span></div>
        <button class="cta sm" data-a="unpact"><span class="l">break</span></button></div>`;
    }
    const can = g.canSignContract();
    for (const c of CONTRACTS) h += `<div class="row ${can ? '' : 'locked'}"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('scroll')}</div><div class="mid"><span class="nm">${c.name}</span><span class="mute">${c.desc}</span><span class="jade">${c.reward}</span></div>
      <button class="cta sm ${can ? 'amb ok' : ''}" data-a="pact:${c.id}"><span class="l">sign</span></button></div>`;
    return h + (can ? '' : `<div class="note">contracts are signed while your reign is still in its first region.</div>`);
}

export function paneThrone(ui: UI) {
    const g = ui.g, st = g.st, m = g.m;
    const gain = sigilsForSuccession(st, m); const built = (st.structs.throne ?? 0) > 0;
    let h = `<div class="ph"><span>throne succession</span><span>${ui.ico('crown')}${fmt(st.res.sigils)} sigils</span></div>
      <div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('crown')}</div><div class="mid"><span class="nm">seal your power into the throne</span>
      <span class="mute">${built ? `furthest wave this reign: ${st.maxGw}. succession now grants <span class="jade">${gain} sigils</span>.` : !st.codex.bosses.lantern ? 'defeat the lantern priest (ashen hamlet, wave 30), then perform the rite of succession and build the throne of night.' : !st.research.done.rite ? 'perform the rite of succession in the research tab (16 hours, runs while you are away), then build the throne of night.' : 'build the throne of night in the crypt tab.'}</span>
      <span class="ds">resets gold, souls, corpses, bones, essence, legion, structures, regions and non-permanent research. keeps sigils, relics, shards, permanent research, codex and purchases.</span></div>
      <button class="cta amb ${g.canSucceed() ? 'ok' : ''}" data-a="succeed"><span class="l">succeed</span><span class="c">+${gain}</span></button></div>
      <div class="sec"><span>sigil tree</span><span>reigns: ${st.prestige.count}</span></div>`;
    for (const s of SIGILS) {
      const l = st.prestige.nodes[s.id] ?? 0; const max = l >= s.max; const c = sigilNodeCost(s.id, l);
      h += `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('crown')}</div><div class="mid"><span class="nm">${s.name} <span class="jade">${l}/${s.max}</span></span><span class="mute">${s.desc}</span></div>
        <button class="cta amb ${!max && st.res.sigils >= c ? 'ok' : ''}" data-a="sigil:${s.id}"><span class="l">${max ? 'max' : 'empower'}</span>${max ? '' : `<span class="c">${ui.ico('crown')}${c}</span>`}</button></div>`;
    }
    return h + dominionSection(ui);
}

/** prestige II: seal the throne itself for dominion shards; doctrines and edicts; prestige III shown sealed */
function dominionSection(ui: UI) {
    const g = ui.g, st = g.st, D = st.dominion;
    const ROW = (ico: string, mid: string, side = '', cls = '') => `<div class="row ${cls}"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico(ico)}</div><div class="mid">${mid}</div>${side}</div>`;
    let h = `<div class="ph"><span>dominion</span><span>${ui.ico('relic')}${fmt(D.shards)} dominion shards</span></div>`;
    const gate = REGIONS.find(r => r.id === DOMINION_GATE.region)!; const reign = st.prestige.count + 1;
    const gain = g.dominionGain(), can = g.canAscend();
    const why = reign < DOMINION_GATE.reigns ? `reach your ${DOMINION_GATE.reigns}th reign (this is reign ${reign}), then conquer ${gate.name}.`
      : !st.realm.held[gate.id] ? `conquer ${gate.name} in this reign.` : gain <= 0 ? 'your throne has not yet gathered enough sigils (40 this dominion).' : `ascending now grants <span class="jade">${gain} dominion shards</span> (${fmt(g.dominionSigils())} sigils this dominion).`;
    h += ROW('crown', `<span class="nm">dominion ascension${D.count ? ` <span class="jade">×${D.count}</span>` : ''}</span><span class="mute">${why}</span>
            <span class="ds">a succession that also seals your sigils and the sigil tree.</span>`,
      `<button class="cta amb ${can ? 'ok' : ''}" data-a="ascend"><span class="l">ascend</span><span class="c">+${gain}</span></button>`, can ? '' : 'locked');
    if (!D.count) return h + `<div class="note">dominion is the second throne: doctrines that reshape your legion and edicts that last forever. it opens with your first ascension.</div>` + coronation(ui, ROW);
    h += `<div class="sec"><span>doctrine</span><span class="mute">${D.doctrine ? 'until your next ascension' : 'choose one, free'}</span></div>`;
    for (const d of DOCTRINES) {
      const on = D.doctrine === d.id, r = D.ranks[d.id] ?? 0, c = doctrineRankCost(r);
      const side = on ? (r >= DOCTRINE_MAX ? `<div class="cta sm"><span class="jade">rank ${r}</span></div>` : `<button class="cta amb ${D.shards >= c ? 'ok' : ''}" data-a="drank:${d.id}"><span class="l">deepen</span><span class="c">${ui.ico('relic')}${c}</span></button>`)
        : D.doctrine ? '' : `<button class="cta ok" data-a="doctrine:${d.id}"><span class="l">adopt</span></button>`;
      h += ROW('scroll', `<span class="nm ${on ? 'amber' : ''}">${d.name}${r ? ` <span class="jade">${r}/${DOCTRINE_MAX}</span>` : ''}</span><span class="mute">${d.desc}</span><span class="red">${d.drawback}</span>`, side, D.doctrine && !on ? 'locked' : '');
    }
    h += `<div class="note">ranks deepen a doctrine's strengths (+${Math.round(DOCTRINE_GROW * 100)}% each) and are kept if you return to it later.</div>`;
    h += `<div class="sec"><span>edicts</span><span class="mute">permanent</span></div>`;
    for (const e of EDICTS) {
      const l = D.edicts[e.id] ?? 0, max = l >= e.max, c = e.cost(l);
      h += ROW('crown', `<span class="nm">${e.name} <span class="jade">${l}/${e.max}</span></span><span class="mute">${e.desc}</span>`,
        `<button class="cta amb ${!max && D.shards >= c ? 'ok' : ''}" data-a="edict:${e.id}"><span class="l">${max ? 'max' : 'decree'}</span>${max ? '' : `<span class="c">${ui.ico('relic')}${c}</span>`}</button>`);
    }
    return h + coronation(ui, ROW);
}

function coronation(ui: UI, ROW: (ico: string, mid: string, side?: string, cls?: string) => string) {
    return ROW('crown', `<span class="nm">eternal coronation</span><span class="mute">sealed. after ${CORONATION.dominions} dominions and the fall of the king in aurelgard, death itself can be crowned.</span>`, '', 'locked');
}

export function paneCodex(ui: UI) {
    const g = ui.g, st = g.st; g.rollObjectives();
    let h = orders(ui, false) + orders(ui, true) + `<div class="ph"><span>bestiary</span><span class="mute">${Object.keys(st.codex.kills).length}/${ENEMIES.length + BOSSES.length} discovered</span></div>`;
    for (const [ri, r] of REGIONS.entries()) {
      h += `<div class="sec"><span>${r.name}</span></div>`;
      for (const e of [...ENEMIES, ...BOSSES].filter(x => x.region === ri)) {
        const k = st.codex.kills[e.id] ?? 0; const seen = k > 0;
        h += `<div class="row ${seen ? '' : 'locked'}">${seen ? ui.portrait(e.sprite) : '<div class="pt"></div>'}<div class="mid"><span class="nm ${e.boss ? 'amber' : ''}">${seen ? e.name : '???'}${e.boss && seen ? ', ' + e.title : ''}</span><span class="mute">${seen ? e.desc : 'not yet slain'}</span><span class="mute">${seen ? `slain ${fmt(k)} · ${e.kind}${e.trait ? ` · <span style="color:${TRAIT_INFO[e.trait].col}">${e.trait}</span> (counter: ${TRAIT_INFO[e.trait].counter})` : ''}${e.armor ? ' · armor ' + Math.round(e.armor * 100) + '%' : ''}${e.holy ? ' · holy' : ''}` : ''}</span></div></div>`;
      }
    }
    h += keepsakeShelf(ui);
    return h + `<div class="sec"><span>chronicle</span></div><div class="note">kills ${fmt(st.stats.kills)} · spells ${fmt(st.stats.spells)} · raised ${fmt(st.stats.raised)} · retreats ${st.stats.retreats} · played ${fmtTime(st.stats.play)} · best wave ${st.prestige.best}</div>`;
}

/** the Keepsake shelf and the Glimpses page (MGDD §18b): nothing is named before it is first caught */
function keepsakeShelf(ui: UI) {
    const st = ui.g.st, G = st.glim;
    let h = `<div class="ph"><span>keepsakes</span><span class="mute">${Object.keys(G.keep).length}/${KEEPSAKES.length} found</span></div>`;
    for (const k of KEEPSAKES) { const r = G.keep[k.id] ?? 0;
      h += `<div class="row ${r ? '' : 'locked'}"><div class="pt"></div><div class="mid"><span class="nm ${r ? 'amber' : ''}">${r ? `${k.name} <span class="mute">${r}/${k.cap}</span>` : '???'}</span><span class="mute">${r ? k.desc.replace('{v}', String(Math.round(keepsakeValue(k.id, r) * 100))) : 'something in the backdrops is watching you back.'}</span></div></div>`; }
    h += `<div class="sec"><span>glimpses</span></div>`;
    for (const r of REGIONS) { const d = G.drawn[r.id]; if (!d) continue; const g = GLIMPSE[d.id], known = (G.keep[g.keepsake] ?? 0) > 0;
      h += `<div class="note">${r.name}: ${G.caught[r.id] ? `caught this dominion (${g.name})` : known ? `${g.name} lingers here again` : 'something stirs here. watch closely.'}</div>`; }
    return h;
}

/** daily orders and weekly decrees, with their set bonus */
function orders(ui: UI, weekly: boolean) {
    const g = ui.g, o = g.st.obj, list = weekly ? o.weekly : o.daily, best = g.st.prestige.best;
    if (!g.objOpen(weekly)) return `<div class="ph"><span>${weekly ? 'weekly decrees' : 'daily orders'}</span><span class="mute">locked</span></div><div class="note">${UNLOCK[weekly ? 'weekly' : 'orders'].tease}.</div>`;
    const rw = objReward(weekly, best);
    let h = `<div class="ph"><span>${weekly ? 'weekly decrees' : 'daily orders'}</span><span class="mute">${list.filter(s => s.claimed).length}/${list.length} · ${weekly ? 'new on monday' : 'new at midnight'}</span></div>`;
    for (const s of list) {
      const p = g.objProgress(s), f = Math.max(0, Math.min(1, p / s.target));
      h += `<div class="row ${s.claimed ? 'locked' : ''}"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico(weekly ? 'crown' : 'relic')}</div><div class="mid"><span class="nm">${objText(s.id, s.target)}</span>
        <div class="obar"><i style="width:${(f * 100).toFixed(1)}%"></i></div><span class="mute">${fmt(Math.max(0, p))} / ${fmt(s.target)} · ${ui.costs(rw as Cost).replace(/class="red"/g, '')}</span></div>
        <div class="side">${s.claimed ? '<div class="cta sm"><span class="jade">claimed</span></div>' : s.done ? `<button class="cta ok" data-a="oclaim:${s.id}"><span class="l">claim</span></button>` : '<div class="cta sm"><span class="mute">in progress</span></div>'}</div></div>`;
    }
    const done = weekly ? o.weeklyBonus : o.dailyBonus;
    h += `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('chest')}</div><div class="mid"><span class="nm ${weekly ? 'amber' : ''}">${weekly ? 'all three decrees: 3 dark chests' : 'all three orders: a dark chest'}</span><span class="mute">claim every ${weekly ? 'decree' : 'order'} first</span></div>
      <div class="side">${done ? '<div class="cta sm"><span class="jade">claimed</span></div>' : g.bonusReady(weekly) ? `<button class="cta amb ok" data-a="obonus:${weekly ? 'w' : 'd'}"><span class="l">open</span></button>` : '<div class="cta sm"><span class="mute">locked</span></div>'}</div></div>`;
    return h;
}

export function adButton(ui: UI, p: AdPlacement, action: string, label: string) {
    const g = ui.g; const left = g.adLeft(p); const prem = !!g.st.ent.patronage;
    if (!prem && !providers.ads.ready(p)) return '';
    if (left <= 0) return `<div class="cta sm"><span>${label} · tomorrow</span></div>`;
    return `<button class="cta sm ok" data-a="ad:${p}:${action}">${prem ? '' : ui.ico('ad')}<span>${label}</span><span class="mute" style="color:inherit">${left}</span></button>`;
}

export function paneShop(ui: UI) {
    const g = ui.g, st = g.st; const bill = providers.billing;
    const chest = g.chestReward();
    let h = `<div class="ph"><span>daily</span><span class="mute">streak ${st.daily.streak}</span></div>
      <div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('chest')}</div><div class="mid"><span class="nm">dark chest</span><span>${ui.costs(chest as Cost).replace(/class="red"/g, '')}</span></div>
      <div class="side">${st.daily.claimed ? `<div class="cta sm"><span>claimed</span></div>${ui.adButton('chest', 'chest2', 'open another')}` : `<button class="cta ok" data-a="chest"><span class="l">open</span></button>`}</div></div>
      <div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('soul')}</div><div class="mid"><span class="nm">soul surge</span><span class="mute">double souls for 30 minutes. stacks.</span></div><div class="side">${ui.adButton('surge', 'surge', 'surge') || '<div class="cta sm"><span class="mute">no ads available</span></div>'}</div></div>
      <div class="sec"><span>store</span><span>${bill.available() ? '' : 'opens at launch'}</span></div>`;
    for (const p of PRODUCTS) {
      const owned = !!st.ent[p.id]; const price = bill.price(p.sku);
      h += `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico(p.kind === 'supporter' ? 'crown' : p.kind === 'bundle' ? 'chest' : 'gear')}</div><div class="mid"><span class="nm ${p.kind === 'supporter' ? 'amber' : ''}">${p.name}</span><span class="mute">${p.desc}</span><span class="ds">${p.perks.join(' · ')}</span></div>
        <div class="side">${owned ? (p.kind === 'cosmetic' ? `<button class="cta sm ok" data-a="cosmetic:${p.id}"><span>${(st.cosmetic.crypt === p.id || st.cosmetic.vfx === p.id) ? 'using' : 'use'}</span></button>` : '<div class="cta sm"><span class="jade">owned</span></div>') :
        `<button class="cta ${price ? 'ok' : ''}" data-a="buy:${p.id}"><span class="l">${price ?? p.price}</span>${price ? '' : '<span class="c mute">not yet</span>'}</button>`}</div></div>`;
    }
    { const price = bill.price(SEAL_PACK.sku);
      h += `<div class="row"><div class="pt" style="display:flex;align-items:center;justify-content:center">${ui.ico('crown')}</div><div class="mid"><span class="nm">${SEAL_PACK.name}</span><span class="mute">stops a relief army at one region for 12 hours. buy more to stack: 24, 36 hours and on. you have ${st.relief.bought} kept${st.relief.free >= 1 ? ' and your free seal' : ''}.</span><span class="ds">the free seal comes back every 24 hours and holds for 6 hours</span></div>
        <div class="side"><button class="cta ${price ? 'ok' : ''}" data-a="sealpack"><span class="l">${price ?? SEAL_PACK.price}</span>${price ? '' : '<span class="c mute">not yet</span>'}</button></div></div>`; }
    if (bill.available()) h += `<div class="btns"><button class="cta sm" data-a="restore"><span>restore purchases</span></button></div>`;
    return h + `<div class="note">no forced ads, no energy, no paid random loot. rewarded videos are optional; patronage claims them without a video. billing: ${bill.name}. ads: ${providers.ads.name}.</div>`;
}
