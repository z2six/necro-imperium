// Necromancer level and talents: pure helpers on the game state (see content/talents.ts).
import type { GameState } from './state';
import type { Mods } from './mods';
import { TALENT, TALENTS, TIER_GATE, LEVEL_MAX, xpNeed, Branch } from '../content/talents';

/** level and progress from total experience */
export function necroLevel(xp: number) {
  let lvl = 1, rest = xp;
  while (lvl < LEVEL_MAX && rest >= xpNeed(lvl)) { rest -= xpNeed(lvl); lvl++; }
  return { lvl, into: rest, need: lvl < LEVEL_MAX ? xpNeed(lvl) : 0 };
}
export const gainXp = (st: GameState, n: number) => { if (n > 0) st.necro.xp += n; };
export const spentIn = (st: GameState, b?: Branch) => TALENTS.reduce((s, t) => s + (!b || t.branch === b ? st.necro.talents[t.id] ?? 0 : 0), 0);
export const pointsFree = (st: GameState) => necroLevel(st.necro.xp).lvl - 1 - spentIn(st);
export function canLearn(st: GameState, id: string) {
  const t = TALENT[id]; if (!t) return false;
  return pointsFree(st) > 0 && (st.necro.talents[id] ?? 0) < t.max && spentIn(st, t.branch) >= TIER_GATE[t.tier];
}
export const rank = (st: GameState, id: string) => st.necro.talents[id] ?? 0;

/** fold talents into the derived multipliers */
export function applyTalents(st: GameState, m: Mods) {
  const r = (id: string) => st.necro?.talents[id] ?? 0;
  m.souls *= 1 + r('reaping') * .06 + r('soulsiphon') * .05; m.corpse *= 1 + r('gravedigger') * .06;
  m.respawn *= 1 - r('quickening') * .04; m.offlineEff += r('dreamer') * .03; m.gold *= 1 + r('plunder') * .08;
  if (r('bounty')) m.shards *= 1.25;
  m.cap += r('warhost') + r('endless') * 5; m.hpAll *= 1 + r('bulwark_t') * .04; m.haste *= 1 + r('drill') * .03;
  m.dmgAll *= 1 + r('warbanner') * .04; m.summonDiscount = Math.min(.5, m.summonDiscount + r('muster') * .02);
  m.spell *= (1 + r('channel') * .08) * (r('archmage') ? 1.3 : 1); m.research *= 1 + r('study') * .05;
  m.burst *= 1 + r('soulfire') * .08; m.burstR *= 1 + r('soulfire') * .03; m.slow += r('frailty') * .02; m.necro *= 1 + r('necrotic') * .1;
  const col = r('colossus') ? 1.25 : 1;
  m.hp.flesh *= (1 + r('sinew') * .08) * col; m.dmg.flesh *= (1 + r('maw') * .08) * col; m.poison *= 1 + r('contagion') * .1; m.fleshSteal += r('gorge') * .01;
  m.hp.elite *= (1 + r('grafting') * .06) * col; m.dmg.elite *= (1 + r('grafting') * .06) * col;
  const ch = r('charnel') ? 1.25 : 1;
  m.hp.skeleton *= (1 + r('marrowed') * .08) * ch; m.dmg.skeleton *= (1 + r('honed') * .08) * ch;
  m.wallHp *= 1 + r('ossuary') * .1; m.wallDur += r('ossuary'); m.bonesPerCorpse += r('boneyard') * .2; m.cryptHp *= 1 + r('sepulchre') * .08;
  m.dmg.spirit *= (1 + r('ether_t') * .08) * (r('veilborn') ? 1.3 : 1); m.evade.spirit += r('fade') * .015; m.spiritSplash += r('wail') * .03; m.holyRes += r('unhallowed') * .03;
}
