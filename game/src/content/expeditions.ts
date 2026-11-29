// Expeditions (timed away missions).
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface ExpDef { id: string; name: string; time: number; cap: number; gw: number; desc: string; reward: Partial<Record<Res | 'relic', number>> }
export const EXPEDITIONS: ExpDef[] = [
  { id: 'barrows', name: 'haunted barrows', time: 15 * 60, cap: 4, gw: 6, desc: 'shallow tombs. easy bones.', reward: { corpses: 1, bones: 1, gold: .5 } },
  { id: 'chapel', name: 'sunken chapel', time: 60 * 60, cap: 8, gw: 18, desc: 'a drowned shrine full of old souls.', reward: { essence: 1, shards: .5, souls: 1 } },
  { id: 'crows', name: 'battlefield of crows', time: 4 * 3600, cap: 14, gw: 32, desc: 'last year\'s war, still lying where it fell.', reward: { corpses: 3, gold: 2, relic: .35, shards: 1 } },
  { id: 'fcrypts', name: 'the frost crypts', time: 8 * 3600, cap: 20, gw: 45, desc: 'sealed vaults beneath the pass. something waits.', reward: { relic: 1, essence: 3, shards: 2 } },
];
export const EXP = Object.fromEntries(EXPEDITIONS.map(e => [e.id, e])) as Record<string, ExpDef>;
