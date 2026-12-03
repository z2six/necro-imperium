import { GATES } from '../content/gates';
import { keepsakeMods } from './glimpses';
import { cataMods } from './catacombs';
import { titheShare } from './relief';
import { GameState } from './state';
import { applyTalents } from './necro';
import { CONTRACT } from '../content/challenges';
import { DOCTRINE, DOCTRINE_GROW } from '../content/dominion';
import { UNIT, RELIC, UnitDef, capFromHeart, respawnTime, refineEff, Cost, Res, STRUCT, SIGIL, Family, REGIONS, RegionRule, RULES_FROM_REIGN, ETERNAL_AFTER } from './content';

export const gwOf = (region: number, wave: number) => region * 30 + (wave - 1);
export const enemyHpMult = (gw: number) => Math.pow(1.135, gw) * (1 + gw * 0.02);
export const enemyDmgMult = (gw: number) => Math.pow(1.08, gw);
export const rewardMult = (gw: number) => Math.pow(1.09, gw) * (1 + gw * 0.02);
export const lvlMult = (l: number) => Math.pow(1.078, l - 1) * Math.pow(1.35, Math.floor(l / 25));
export const lvlCost = (u: UnitDef, l: number) => Math.ceil(u.lvlBase * Math.pow(1.1, l - 1));

/** All derived multipliers for the current state. Recomputed whenever something is bought. */
export interface Mods {
  dmg: Record<Family, number>; hp: Record<Family, number>;
  dmgAll: number; hpAll: number; haste: number; evade: Record<Family, number>;
  souls: number; gold: number; corpse: number; corpseChance: number; bonesPerCorpse: number;
  cap: number; respawn: number; summonDiscount: number;
  cryptHp: number; cryptRegen: boolean; spell: number; burst: number; burstR: number; raiseExtra: number;
  wallDur: number; wallHp: number; poison: number; necro: number;
  slow: number; vsBeast: number; vsBoss: number; holyRes: number; spiritSplash: number; fleshSteal: number;
  skeletonCrowding: number; refine: number; research: number; expSpeed: number; expReward: number;
  offlineEff: number; offlineCap: number; shards: number; sigilGain: number; relicPow: number; autoCast: boolean;
  slots: number; desks: number; expSlots: number;
  /** dominion doctrine: extra summon discount for skeletons */
  skelDiscount: number;
}

export function relicValue(st: GameState, id: string, m?: { relicPow: number }) {
  const d = RELIC[id]; const lvl = st.relics.owned[id] ?? 0;
  if (!d || !lvl) return 0;
  const pow = m ? m.relicPow : 1;
  return (d.base + d.per * (lvl - 1)) * pow;
}

export function computeMods(st: GameState): Mods {
  const R = st.research.done; const s = st.structs; const sg = (id: string) => st.prestige.nodes[id] ?? 0;
  const fam = (v: number): Record<Family, number> => ({ skeleton: v, flesh: v, spirit: v, specialist: v, elite: v });
  const m: Mods = {
    dmg: fam(1), hp: fam(1), dmgAll: Math.pow(1.2, sg('majesty')), hpAll: 1, haste: 1, evade: fam(0),
    souls: 1 + (s.well ?? 0) * .12, gold: 1, corpse: 1 + sg('graves') * .15, corpseChance: 1, bonesPerCorpse: s.yard ?? 0,
    cap: capFromHeart(s.heart ?? 1) + sg('legion') * 2, respawn: respawnTime(s.circle ?? 0), summonDiscount: Math.min(.4, (s.circle ?? 0) * .02),
    cryptHp: Math.pow(1.3, s.heart ?? 1), cryptRegen: false, spell: 1, burst: 1, burstR: 1, raiseExtra: 0, wallDur: 10, wallHp: 1, poison: 1, necro: 1,
    slow: 0, vsBeast: 0, vsBoss: 0, holyRes: 0, spiritSplash: 0, fleshSteal: 0, skeletonCrowding: 0,
    refine: refineEff(s.well ?? 0), research: (1 + (s.library ?? 0) * .08) * (1 + sg('rites') * .1), expSpeed: 1 + sg('rites') * .1, expReward: 1,
    offlineEff: .6, offlineCap: 8 * 3600 + sg('patience') * 3600, shards: 1 + sg('hunger') * .2, sigilGain: 1 + sg('kings') * .1 + Math.max(0, (s.throne ?? 0) - 1) * .1,
    relicPow: 1 + (s.reliquary ?? 0) * .05, autoCast: !!R.rote || !!st.unl?.autocast, slots: (s.reliquary ?? 0) > 0 ? Math.min(6, (s.reliquary ?? 0) + 1) : 1, // one slot from the first relic (UNLOCK_PLAN v3), more from the reliquary
    desks: (s.library ?? 0) >= 5 ? 2 : 1, expSlots: 2, skelDiscount: 0,
  };
  if (R.graves) m.corpseChance += .2;
  if (R.whet) m.dmg.skeleton *= 1.3;
  if (R.haste) m.respawn *= .75;
  if (R.lens) { m.burst *= 1.6; m.burstR *= 1.25; }
  if (R.flesh) m.hp.flesh *= 1.35;
  if (R.robbing) m.gold *= 1.3;
  if (R.massgrave) m.raiseExtra += 3;
  if (R.wards) { m.cryptHp *= 1.4; m.cryptRegen = true; }
  if (R.ether) m.dmg.spirit *= 1.35;
  if (R.alchemy) m.refine *= 1.4;
  if (R.bulwark) { m.wallDur += 5; m.wallHp *= 1.6; }
  if (R.doctrine) m.cap += 6;
  if (R.miasma) m.poison *= 1.7;
  if (R.dreaming) { m.offlineEff = .8; m.offlineCap += 7200; }
  if (R.cartography) { m.expSpeed *= 1.2; m.expReward *= 1.25; }
  if (R.oldtongue) m.research *= 1.15;
  if (R.relicstudy) { m.relicPow *= 1.2; m.shards *= 1.25; }
  if (R.marrow) { m.hp.skeleton *= 1.5; m.dmg.skeleton *= 1.25; }
  if (R.veil) { m.evade.spirit += .1; m.dmg.spirit *= 1.3; }
  if (R.stitch) { for (const f of ['flesh', 'elite'] as Family[]) { m.hp[f] *= 1.4; m.dmg[f] *= 1.4; } }
  if (st.ent.patronage) { m.offlineCap += 7200; m.expSlots += 1; }
  // equipped relics
  for (const id of Object.values(st.relics.equipped)) {
    if (!id) continue;
    const v = relicValue(st, id, m); const d = RELIC[id];
    switch (d.stat) {
      case 'dmg': m.dmgAll *= 1 + v; break;
      case 'slow': m.slow += v; break;
      case 'spell': m.spell *= 1 + v; break;
      case 'spiritsplash': m.spiritSplash += v; break;
      case 'necro': m.necro *= 1 + v; break;
      case 'haste': m.haste *= 1 + v; break;
      case 'fleshsteal': m.fleshSteal += v; break;
      case 'crypt': m.cryptHp *= 1 + v; break;
      case 'hp': m.hpAll *= 1 + v; break;
      case 'crowding': m.skeletonCrowding = 1; m.hp.skeleton *= 1 + (st.relics.owned[id] - 1) * .05; break;
      case 'souls': m.souls *= 1 + v; break;
      case 'beast': m.vsBeast += v; break;
      case 'boss': m.vsBoss += v; break;
      case 'holyres': m.holyRes += v; break;
    }
  }
  applyTalents(st, m);
  applyDominion(st, m);
  if (st.cata) cataMods(st, m);
  if (st.glim) keepsakeMods(st, m);
  // conquest: tithe from regions held this reign, plus eternal crypts
  for (const r of REGIONS) {
    const k = (st.realm?.held[r.id] ? r.tithe.held * titheShare(st, r.id) * (st.research.done.sovereign ? 1.25 : 1) : 0) + (st.realm?.crypts[r.id] ?? 0) * r.tithe.perCrypt;
    if (!k) continue;
    if (r.tithe.stat === 'souls') m.souls *= 1 + k; else if (r.tithe.stat === 'corpse') m.corpse *= 1 + k; else m.dmgAll *= 1 + k;
  }
  const pact = CONTRACT[st.contract]; if (pact?.souls) m.souls *= 1 + pact.souls; if (pact?.shards) m.shards *= 1 + pact.shards;
  if (st.surgeUntil > st.clock) m.souls *= 2;
  return m;
}

/** prestige II: edicts (permanent) and the doctrine (chosen per dominion, deepened by ranks) */
export function applyDominion(st: GameState, m: Mods) {
  const D = st.dominion; if (!D) return;
  const e = (id: string) => D.edicts[id] ?? 0;
  m.dmgAll *= 1 + e('dread') * .2; m.hpAll *= 1 + e('iron') * .2;
  m.souls *= 1 + e('tithe') * .2; m.gold *= 1 + e('tithe') * .2;
  m.sigilGain *= 1 + e('throne') * .15; m.cap += e('muster') * 2;
  m.offlineCap += e('vigil') * 3600; m.offlineEff += e('vigil') * .03;
  const d = DOCTRINE[D.doctrine]; if (!d) return;
  const r = Math.max(1, D.ranks[d.id] ?? 1);
  const deep = (v: number) => v > 1 ? 1 + (v - 1) * (1 + (r - 1) * DOCTRINE_GROW) : v;   // ranks grow strengths, never drawbacks
  for (const [f, v] of Object.entries(d.dmg)) m.dmg[f as Family] *= deep(v!);
  for (const [f, v] of Object.entries(d.hp)) m.hp[f as Family] *= deep(v!);
  if (d.cap) m.cap += Math.round(d.cap * (1 + (r - 1) * DOCTRINE_GROW));
  if (d.skelDiscount) m.skelDiscount = Math.min(.6, d.skelDiscount * (1 + (r - 1) * DOCTRINE_GROW * .5));
  if (d.poison) m.poison *= deep(d.poison);
  if (d.spell) m.spell *= deep(d.spell);
  if (d.evadeSpirit) m.evade.spirit += d.evadeSpirit * (1 + (r - 1) * DOCTRINE_GROW);
  if (d.fleshSteal) m.fleshSteal += d.fleshSteal * (1 + (r - 1) * DOCTRINE_GROW);
  if (d.capMult) m.cap = Math.max(4, Math.floor(m.cap * d.capMult));
}

export function unitCap(m: Mods, u: UnitDef) {
  return u.family === 'skeleton' && m.skeletonCrowding ? Math.max(1, u.cap - 1) : u.cap;
}
export function usedCap(st: GameState, m: Mods, includeAway = true) {
  let c = 0;
  for (const u of Object.values(UNIT)) c += unitCap(m, u) * (st.units[u.id]?.n ?? 0);
  return c;
}
export function awayCount(st: GameState, id: string) {
  let n = 0; for (const e of st.exps) n += e.squad[id] ?? 0; return n;
}

export function unitStats(st: GameState, m: Mods, u: UnitDef, lvl?: number) {
  const l = lvl ?? st.units[u.id]?.lvl ?? 1;
  const k = lvlMult(l);
  return {
    hp: u.hp * k * m.hp[u.family] * m.hpAll,
    dmg: u.dmg * k * m.dmg[u.family] * m.dmgAll,
    period: u.period / m.haste,
    dps: u.dmg * k * m.dmg[u.family] * m.dmgAll / (u.period / m.haste) * (1 + (u.splash ?? 0) * .6 + (u.pierce ? .5 : 0)),
  };
}

export function summonCost(st: GameState, m: Mods, u: UnitDef): Cost {
  const n = st.units[u.id]?.n ?? 0;
  const base = u.id === 'thrall' ? Math.max(0, n - 3) : n;
  const disc = (1 - m.summonDiscount) * (u.family === 'skeleton' ? 1 - m.skelDiscount : 1);
  const k = Math.pow(1.32, base) * disc;
  return { corpses: Math.ceil((u.summon.corpses ?? 0) * (1 + base * .2) * disc), souls: Math.ceil((u.summon.souls ?? 0) * k) };
}

export function structCost(id: string, lvl: number): Cost {
  const d = STRUCT[id]; const out: Cost = {};
  for (const [r, v] of Object.entries(d.base)) out[r as Res] = Math.ceil(v! * Math.pow(d.growth, lvl));
  if (id === 'heart' && lvl >= 3) out.bones = Math.ceil(5 * Math.pow(1.5, lvl - 3));
  if (id === 'circle' && lvl >= 4) out.bones = Math.ceil(8 * Math.pow(1.45, lvl - 4));
  return out;
}

export function canAfford(st: GameState, c: Cost, times = 1) {
  for (const [r, v] of Object.entries(c)) if ((st.res[r as Res] ?? 0) < (v ?? 0) * times - 1e-9) return false;
  return true;
}
export function pay(st: GameState, c: Cost) {
  for (const [r, v] of Object.entries(c)) st.res[r as Res] = Math.max(0, st.res[r as Res] - (v ?? 0));
}

export function sigilsForSuccession(st: GameState, m: Mods) {
  const g = st.maxGw;
  if (g < 60) return 0;
  return Math.floor(Math.pow((g - 40) / 5, 1.3) * m.sigilGain * (1 + (CONTRACT[st.contract]?.sigils ?? 0)) * GATES.sigilGainMult);
}
export const sigilNodeCost = (id: string, lvl: number) => SIGIL[id].cost(lvl);

/** the current region's rule, or null in the first reign */
export function activeRule(st: GameState): RegionRule | null {
  return st.prestige.count + 1 >= RULES_FROM_REIGN ? REGIONS[st.region]?.rule ?? null : null;
}
export const eternalUnlocked = (st: GameState) => st.prestige.count >= ETERNAL_AFTER;
