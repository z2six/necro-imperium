// Dominion (prestige layer II) and the scaffolding for Eternal Coronation (prestige layer III).
// Dominion seals the whole throne (sigils and the sigil tree) for Dominion Shards, which buy permanent edicts and
// shape the legion through one doctrine. Owner decision 2026-11-30: until the capital exists, Dominion opens once the
// last region in the game is conquered in a late reign; when Aurelgard ships the gate moves to taking the capital.
import type { Family } from './types';

/** the gate while the capital isn't built: conquer this region in reign `reigns` or later */
export const DOMINION_GATE = { region: 'eclipse', reigns: 5 };

/** shards for sealing the throne: grow with the sigils earned since the last ascension (square root, so a long
 *  dominion pays more but chaining short ones is not punished) */
export const dominionShardsFor = (sigilsEarned: number) => sigilsEarned < 40 ? 0 : Math.floor(3 * Math.sqrt(sigilsEarned / 10));

export interface EdictDef { id: string; name: string; max: number; cost: (l: number) => number; desc: string }
export const EDICTS: EdictDef[] = [
  { id: 'dread', name: 'edict of dread', max: 20, cost: l => 1 + l, desc: 'legion damage +20% per level.' },
  { id: 'iron', name: 'edict of iron bone', max: 20, cost: l => 1 + l, desc: 'legion health +20% per level.' },
  { id: 'tithe', name: 'edict of tithes', max: 10, cost: l => 2 + l, desc: 'souls and gold +20% per level.' },
  { id: 'throne', name: 'edict of the throne', max: 10, cost: l => 2 + l * 2, desc: 'sigils from succession +15% per level.' },
  { id: 'muster', name: 'edict of muster', max: 10, cost: l => 2 + l, desc: 'legion capacity +2 per level.' },
  { id: 'inherit', name: 'edict of inheritance', max: 5, cost: l => 3 + l * 2, desc: 'keep 10% of your sigils per level when you ascend.' },
  { id: 'twin', name: 'edict of twin graves', max: 3, cost: l => 4 + l * 3, desc: 'one more unit per level may field both its b and c forms, with a split you set in the catacombs.' },
  { id: 'vigil', name: 'edict of the long night', max: 6, cost: l => 2 + l * 2, desc: 'offline cap +1h and offline gains +3% per level.' },
];
export const EDICT = Object.fromEntries(EDICTS.map(e => [e.id, e])) as Record<string, EdictDef>;

/** a doctrine shapes the legion for the whole dominion. Choosing one is free; it can be changed at each ascension.
 *  Ranks (bought with shards) deepen the strengths; the drawback stays the same. */
export interface DoctrineDef {
  id: string; name: string; desc: string; drawback: string;
  /** per-family multipliers at rank 1; each further rank adds `grow` of the bonus part */
  dmg: Partial<Record<Family, number>>; hp: Partial<Record<Family, number>>;
  cap?: number; capMult?: number; skelDiscount?: number; poison?: number; spell?: number; evadeSpirit?: number; fleshSteal?: number;
}
export const DOCTRINE_MAX = 5;
export const DOCTRINE_GROW = .25;
export const doctrineRankCost = (r: number) => 3 + r * 3;   // shards for rank r -> r+1
export const DOCTRINES: DoctrineDef[] = [
  { id: 'legion', name: 'legion doctrine', desc: 'endless bone: skeletons cost 35% less, have +25% health and damage, capacity +4.', drawback: 'spirits deal 20% less damage.',
    dmg: { skeleton: 1.25, spirit: .8 }, hp: { skeleton: 1.25 }, cap: 4, skelDiscount: .35 },
  { id: 'rot', name: 'rot doctrine', desc: 'plague and flesh: flesh units +35% health and damage, poison +60%, flesh lifesteal +3%.', drawback: 'skeletons deal 15% less damage.',
    dmg: { flesh: 1.35, skeleton: .85 }, hp: { flesh: 1.35 }, poison: 1.6, fleshSteal: .03 },
  { id: 'spectral', name: 'spectral doctrine', desc: 'spirits and curses: spirits +40% damage and +5% evasion, spells +30%.', drawback: 'flesh units have 15% less health.',
    dmg: { spirit: 1.4 }, hp: { flesh: .85 }, spell: 1.3, evadeSpirit: .05 },
  { id: 'sovereign', name: 'sovereign doctrine', desc: 'few but terrible: every unit +45% health and damage, elites a further +25%.', drawback: 'legion capacity is 30% smaller.',
    dmg: { skeleton: 1.45, flesh: 1.45, spirit: 1.45, specialist: 1.45, elite: 1.81 }, hp: { skeleton: 1.45, flesh: 1.45, spirit: 1.45, specialist: 1.45, elite: 1.81 }, capMult: .7 },
];
export const DOCTRINE = Object.fromEntries(DOCTRINES.map(d => [d.id, d])) as Record<string, DoctrineDef>;

/** Prestige III, Eternal Coronation: architected, not playable yet. It will open after CORONATION.dominions
 *  ascensions and the fall of the king; it pays Eternal Crowns for reality-altering modifiers and alternate worlds. */
export const CORONATION = { dominions: 5, needsKing: true, playable: false };
