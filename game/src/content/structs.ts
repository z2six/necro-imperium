// Crypt structures and their curves.
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface StructDef { id: string; name: string; icon: string; max: number; base: Cost; growth: number; unlockGw: number; desc: string; effect: (l: number) => string }
export const STRUCTS: StructDef[] = [
  { id: 'heart', name: 'crypt heart', icon: 'tower', max: 40, base: { gold: 40 }, growth: 1.55, unlockGw: 0, desc: 'the crypt itself. if it falls, the legion falls back.',
    effect: l => `crypt hp x${(Math.pow(1.3, l)).toFixed(1)} · legion cap ${capFromHeart(l)}` },
  { id: 'circle', name: 'summoning circle', icon: 'portal', max: 30, base: { gold: 60 }, growth: 1.5, unlockGw: 8, desc: 'where your dead return. faster with every rune.',
    effect: l => `respawn ${respawnTime(l).toFixed(1)}s · raise costs -${Math.min(40, l * 2)}%` },
  { id: 'well', name: 'soul well', icon: 'soul', max: 30, base: { gold: 120, bones: 10 }, growth: 1.6, unlockGw: 5, desc: 'deepens soul harvest. can refine souls into essence.',
    effect: l => `souls +${l * 12}% · refine ${(refineEff(l) * 100).toFixed(0)}%` },
  { id: 'yard', name: 'bone yard', icon: 'bone', max: 30, base: { gold: 90 }, growth: 1.5, unlockGw: 11, desc: 'grinds harvested corpses for bone.',
    effect: l => `+${l} bones per corpse harvested` },
  { id: 'graveyard', name: 'graveyard', icon: 'corpse', max: 25, base: { gold: 200, bones: 30 }, growth: 1.65, unlockGw: 9, desc: 'fresh graves turn up bodies even while you sleep.',
    effect: l => `+${(l * 1.5).toFixed(1)} corpses / min` },
  { id: 'library', name: 'library of ash', icon: 'scroll', max: 20, base: { gold: 250, bones: 20 }, growth: 1.7, unlockGw: 6, desc: 'unlocks research. a second desk at level 5.',
    effect: l => `research speed +${l * 8}%${l >= 5 ? ' · 2 desks' : ''}` },
  { id: 'reliquary', name: 'reliquary', icon: 'relic', max: 10, base: { gold: 900, bones: 120, essence: 10 }, growth: 2.2, unlockGw: 14, desc: 'houses relics. each level opens a slot.',
    effect: l => `${Math.min(6, l + 1)} relic slots · relic power +${l * 5}%` },
  { id: 'throne', name: 'throne of night', icon: 'crown', max: 10, base: { gold: 2e5, bones: 3000, essence: 150 }, growth: 3, unlockGw: 60, desc: 'seat of succession. sealing your power here begins a new reign.',
    effect: l => `succession unlocked · sigils +${(l - 1) * 10}%` },
];
export const STRUCT = Object.fromEntries(STRUCTS.map(s => [s.id, s])) as Record<string, StructDef>;
export function capFromHeart(l: number) { return 8 + l * 2 + Math.floor(l / 5) * 2; }
export function respawnTime(l: number) { return Math.max(1.5, 8 * Math.pow(0.93, l)); }
export function refineEff(l: number) { return 0.6 + l * 0.08; }
