// Greedy auto-player used by the balance script, test-profile generator and the dev menu's "bot" toggle. Dev only.
const TALENT_ORDER = ['warhost', 'reaping', 'bulwark_t', 'gravedigger', 'honed', 'marrowed', 'drill', 'warbanner', 'quickening', 'dreamer', 'channel', 'plunder', 'muster', 'endless', 'bounty', 'sinew', 'maw', 'ether_t', 'charnel', 'ossuary', 'sepulchre'];
import { Game } from '../core/game';
import { UNITS, STRUCTS, RESEARCH } from '../core/content';
import { lvlCost, summonCost, structCost, canAfford, unitStats, unitCap } from '../core/mods';
import { reliefTargets, nextArrival, sealed, canSeal, SEAL_SECS } from '../core/relief';

export function bot(g: Game, opts: { succeedAt?: number; log?: (s: string) => void } = {}) {
  const st = g.st, m = g.m;
  // relief: the free 6 h seal goes on the unsealed region whose relief army arrives soonest (if within 6 h)
  if (st.relief && st.relief.free >= 1) {
    let bi = -1, bt = Infinity;
    for (const { r, i } of reliefTargets(st)) { if (sealed(st, r.id)) continue; const t = nextArrival(st, i); if (t < bt) { bt = t; bi = i; } }
    if (bi >= 0 && bt <= SEAL_SECS.free && canSeal(st, bi, 'free')) g.seal(bi, 'free');
  }
  // research
  for (const r of RESEARCH) if (g.researchAvailable(r.id) && canAfford(st, r.cost) && st.research.active.length < m.desks) g.startResearch(r.id);
  // structures: cheap relative to gold income
  for (const s of STRUCTS) { if (!g.structUnlocked(s.id)) continue; const c = structCost(s.id, st.structs[s.id] ?? 0); if (canAfford(st, c)) g.upgradeStruct(s.id); }
  // summon best dps-per-cap unit we can afford
  for (let k = 0; k < 3; k++) {
    let best = '', bv = 0;
    for (const u of UNITS) {
      if (!g.unitUnlocked(u.id) || g.capFree() < unitCap(m, u)) continue;
      const c = summonCost(st, m, u); if (!canAfford(st, c)) continue;
      const v = unitStats(st, m, u).dps / unitCap(m, u) + unitStats(st, m, u).hp / 60;
      if (v > bv) { bv = v; best = u.id; }
    }
    if (best) g.summon(best); else break;
  }
  // level ups: cheapest first, keep spending
  for (let k = 0; k < 40; k++) {
    let best = '', bc = 1e300;
    for (const u of UNITS) { if (st.units[u.id].n <= 0) continue; const c = lvlCost(u, st.units[u.id].lvl); if (c < bc) { bc = c; best = u.id; } }
    if (best && st.res.souls >= bc) { st.settings.buyMult = 1; g.levelUp(best); } else break;
  }
  if ((st.structs.well ?? 0) >= 3) st.refine = true;
  // expeditions / relics
  for (const e of ['barrows', 'chapel', 'crows', 'fcrypts']) g.sendExpedition(e);
  for (let i = st.exps.length - 1; i >= 0; i--) g.claimExpedition(i);
  for (const id of Object.keys(st.relics.owned)) g.equipRelic(id);
  for (const id of Object.keys(st.relics.owned)) g.upgradeRelic(id);
  if (st.farming && g.battle.time % 60 < 2) g.advance();
  if (opts.succeedAt && g.canSucceed() && st.maxGw >= opts.succeedAt) { const s = g.succession(); opts.log?.(`  >>> SUCCESSION +${s} sigils at ${(st.clock / 60).toFixed(0)}m`); g.battle.headless = true; g.st.spellAuto = true; }
  // dominion: ascend as soon as it opens, adopt the legion doctrine, spend shards on edicts then ranks
  if (g.canAscend()) { const n = g.ascend(); opts.log?.(`  >>> DOMINION +${n} shards`); g.battle.headless = true; g.st.spellAuto = true; }
  if (g.st.dominion.count) { g.chooseDoctrine('legion'); for (let k = 0; k < 4; k++) for (const id of ['dread', 'iron', 'tithe', 'muster', 'throne']) g.buyEdict(id); g.rankDoctrine('legion'); }
  // orders and decrees
  g.checkObjectives(); for (const s of [...st.obj.daily, ...st.obj.weekly]) if (s.done && !s.claimed) g.claimObjective(s.id);
  g.claimBonus(false); g.claimBonus(true);
  // challenges: try the lowest open tier of this week's board, one at a time
  if (g.challengesOpen() && !st.challenge && (g as any).__chalDay !== g.today()) for (const id of g.challengeBoard()) { const t = st.chal.done[id] ?? 0; if (t < 1 && g.startChallenge(id, t)) { (g as any).__chalDay = g.today(); break; } }
  // talents: a balanced build, command and harvest first, then whatever opens
  for (let k = 0; k < 3; k++) for (const id of TALENT_ORDER) if (g.learnTalent(id)) break;
  for (const id of ['majesty', 'legion', 'graves', 'hoard', 'rites', 'kings']) g.buySigil(id);
}
