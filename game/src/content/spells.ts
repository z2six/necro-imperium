// Necromancer spells.
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface SpellDef { id: SpellId; name: string; icon: string; cd: number; desc: string; unlockGw: number }
export const SPELLS: SpellDef[] = [
  { id: 'raise', name: 'raise dead', icon: 'raise', cd: 20, unlockGw: 7, desc: 'spend fresh corpses to raise thralls for 25s.' },
  { id: 'burst', name: 'soul burst', icon: 'burst', cd: 14, unlockGw: 9, desc: 'detonate soulfire on the thickest knot of the living. kills yield +50% souls.' },
  { id: 'wall', name: 'bone wall', icon: 'wall', cd: 30, unlockGw: 13, desc: 'raise a barricade of bone that the living must hack through.' },
  { id: 'plague', name: 'plague cloud', icon: 'plague', cd: 24, unlockGw: 17, desc: 'a festering cloud that poisons everything inside it.' },
];

