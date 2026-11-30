// Daily orders and weekly decrees (design doc §19). Progress is read from st.tally, a set of counters that only grow;
// each objective stores the counter's value when it was issued, so progress = tally now - base.
import type { Res } from './types';

/** counters the game increments (core/battle.ts and core/game.ts) */
export type TallyKey = 'kill' | 'kill_holy' | 'kill_beast' | 'wave' | 'boss' | 'summon' | 'spell' | 'exp' | 'research' | 'build' | 'relic' | 'conquer' | 'succession' | 'challenge' | 'talent' | 'contract' | 'ascend';

export interface ObjectiveDef {
  id: string; key: TallyKey; text: string;           // text: '{n}' is the target
  target: (best: number) => number;                  // best = best global wave ever (prestige.best)
  minBest?: number;                                  // only offered once the player has reached this wave
}
const r5 = (x: number) => Math.max(5, Math.round(x / 5) * 5);

export const DAILY: ObjectiveDef[] = [
  { id: 'd_kill', key: 'kill', text: 'slay {n} of the living', target: b => r5(120 + b * 4) },
  { id: 'd_holy', key: 'kill_holy', text: 'slay {n} holy foes', target: b => r5(15 + b * .6), minBest: 8 },
  { id: 'd_beast', key: 'kill_beast', text: 'slay {n} beasts', target: b => r5(15 + b * .5), minBest: 4 },
  { id: 'd_wave', key: 'wave', text: 'clear {n} waves', target: b => r5(12 + b * .1) },
  { id: 'd_summon', key: 'summon', text: 'raise {n} undead', target: b => Math.round(6 + Math.min(14, b / 8)) },
  { id: 'd_spell', key: 'spell', text: 'cast {n} spells', target: b => r5(15 + b * .15), minBest: 3 },
  { id: 'd_boss', key: 'boss', text: 'defeat {n} champions', target: () => 2, minBest: 15 },
  { id: 'd_exp', key: 'exp', text: 'bring back {n} expeditions', target: () => 2, minBest: 8 },
  { id: 'd_research', key: 'research', text: 'begin {n} studies', target: () => 2, minBest: 6 },
  { id: 'd_build', key: 'build', text: 'raise or deepen {n} crypt structures', target: () => 5 },
];
export const WEEKLY: ObjectiveDef[] = [
  { id: 'w_boss', key: 'boss', text: 'defeat {n} champions', target: b => Math.round(8 + Math.min(12, b / 10)) },
  { id: 'w_wave', key: 'wave', text: 'clear {n} waves', target: b => r5(120 + b) },
  { id: 'w_conquer', key: 'conquer', text: 'conquer {n} regions', target: b => b >= 60 ? 3 : b >= 30 ? 2 : 1 },
  { id: 'w_succession', key: 'succession', text: 'perform a throne succession', target: () => 1, minBest: 60 },
  { id: 'w_exp', key: 'exp', text: 'bring back {n} expeditions', target: () => 10, minBest: 8 },
  { id: 'w_relic', key: 'relic', text: 'empower relics {n} times', target: () => 5, minBest: 30 },
  { id: 'w_research', key: 'research', text: 'begin {n} studies', target: () => 8, minBest: 6 },
  { id: 'w_chal', key: 'challenge', text: 'win {n} challenges', target: () => 2, minBest: 40 },
];
export const OBJ = Object.fromEntries([...DAILY, ...WEEKLY].map(o => [o.id, o])) as Record<string, ObjectiveDef>;
export const DAILY_COUNT = 3, WEEKLY_COUNT = 3;

/** reward for one objective; the set bonus (all done) is a dark chest for dailies, three for weeklies */
export function objReward(weekly: boolean, best: number): Partial<Record<Res, number>> {
  const b = Math.max(1, best);
  return weekly ? { shards: Math.round(12 + b / 4), essence: Math.round(10 + b / 3), corpses: Math.round(40 + b * 2) }
    : { shards: Math.round(3 + b / 12), essence: Math.round(2 + b / 10), corpses: Math.round(10 + b / 2) };
}
export const objText = (id: string, n: number) => OBJ[id].text.replace('{n}', String(n));

/** deterministic pick of `count` objectives for a period key (same day → same orders, even after a reinstall) */
export function pickObjectives(pool: ObjectiveDef[], count: number, seedKey: string, best: number) {
  const open = pool.filter(o => (o.minBest ?? 0) <= best);
  let h = 2166136261; for (const c of seedKey) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; }
  const out: ObjectiveDef[] = []; const left = [...open];
  const seen = new Set<string>();
  while (out.length < count && left.length) {
    h = Math.imul(h ^ (h >>> 15), 2246822507) >>> 0; h = Math.imul(h ^ (h >>> 13), 3266489909) >>> 0;
    const o = left.splice(h % left.length, 1)[0];
    if (seen.has(o.key)) continue; // never two orders on the same counter
    seen.add(o.key); out.push(o);
  }
  return out;
}
