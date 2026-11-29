// Throne sigil tree (prestige layer I).
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface SigilDef { id: string; name: string; max: number; cost: (l: number) => number; desc: string }
export const SIGILS: SigilDef[] = [
  { id: 'majesty', name: 'dread majesty', max: 25, cost: l => 1 + l, desc: 'legion damage +15% per level.' },
  { id: 'hoard', name: 'hoarded souls', max: 10, cost: l => 2 + l * 2, desc: 'begin each reign with gold, souls and corpses (x5 per level).' },
  { id: 'legion', name: 'legion without end', max: 10, cost: l => 3 + l * 2, desc: 'legion capacity +2 per level.' },
  { id: 'graves', name: 'deep graves', max: 10, cost: l => 2 + l, desc: 'corpses +15% per level.' },
  { id: 'patience', name: 'eternal patience', max: 8, cost: l => 3 + l * 3, desc: 'offline cap +1h per level.' },
  { id: 'rites', name: 'swift rites', max: 10, cost: l => 2 + l * 2, desc: 'research and expeditions +10% faster per level.' },
  { id: 'hunger', name: 'relic hunger', max: 10, cost: l => 3 + l * 2, desc: 'relic shards +20% per level.' },
  { id: 'kings', name: 'succession of kings', max: 10, cost: l => 5 + l * 4, desc: 'sigils from succession +10% per level.' },
];
export const SIGIL = Object.fromEntries(SIGILS.map(s => [s.id, s])) as Record<string, SigilDef>;
