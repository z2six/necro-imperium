// Necromancer level and talents (design doc §14). The necromancer's level is earned from battle, conquest, research
// and orders, and is never lost: it survives every succession. Each level grants one talent point. Six branches,
// each with three tiers and a capstone; deeper tiers open with points spent in that branch, so a player can go deep
// in one branch or spread across several. 60 levels give 60 points against 96 ranks, so every build is a choice.

import { GATES } from './gates';

export type Branch = 'harvest' | 'command' | 'sorcery' | 'fleshcraft' | 'gravecraft' | 'spiritweaving';
export interface TalentDef { id: string; branch: Branch; tier: 0 | 1 | 2 | 3; name: string; max: number; desc: string }
export const BRANCHES: { id: Branch; name: string; desc: string }[] = [
  { id: 'harvest', name: 'harvest', desc: 'souls, corpses, gold and the night shift' },
  { id: 'command', name: 'command', desc: 'a bigger, tougher, faster legion' },
  { id: 'sorcery', name: 'sorcery', desc: 'spells, curses and study' },
  { id: 'fleshcraft', name: 'fleshcraft', desc: 'ghouls, abominations and plague' },
  { id: 'gravecraft', name: 'gravecraft', desc: 'skeletons, bone walls and the crypt' },
  { id: 'spiritweaving', name: 'spiritweaving', desc: 'wraiths, wisps and ethereal harm' },
];
/** points that must be spent in a branch before a tier opens */
export const TIER_GATE = [0, 5, 10, 15];
export const LEVEL_MAX = 60;
const T = (branch: Branch, tier: 0 | 1 | 2 | 3, id: string, name: string, desc: string, max = tier === 3 ? 1 : 5): TalentDef => ({ id, branch, tier, name, max, desc });
export const TALENTS: TalentDef[] = [
  T('harvest', 0, 'reaping', 'reaping', 'souls +6% per rank.'),
  T('harvest', 0, 'gravedigger', 'gravedigger', 'corpses +6% per rank.'),
  T('harvest', 1, 'quickening', 'quickening', 'the dead rise 4% faster per rank.'),
  T('harvest', 1, 'dreamer', 'dreamer', 'offline gains +3% per rank.'),
  T('harvest', 2, 'plunder', 'plunder', 'gold +8% per rank.'),
  T('harvest', 3, 'bounty', 'bountiful dead', 'relic shards +25%.'),
  T('command', 0, 'warhost', 'warhost', 'legion capacity +1 per rank.'),
  T('command', 0, 'bulwark_t', 'iron discipline', 'legion health +4% per rank.'),
  T('command', 1, 'drill', 'drillmaster', 'legion attack speed +3% per rank.'),
  T('command', 1, 'warbanner', 'black banners', 'legion damage +4% per rank.'),
  T('command', 2, 'muster', 'muster', 'summon costs −2% per rank.'),
  T('command', 3, 'endless', 'endless legion', 'legion capacity +5.'),
  T('sorcery', 0, 'channel', 'channeling', 'spell power +8% per rank.'),
  T('sorcery', 0, 'study', 'forbidden study', 'research +5% faster per rank.'),
  T('sorcery', 1, 'soulfire', 'soulfire', 'soul burst +8% damage and +3% radius per rank.'),
  T('sorcery', 1, 'frailty', 'curse of frailty', 'enemies move 2% slower per rank.'),
  T('sorcery', 2, 'necrotic', 'necrotic will', "the necromancer's own damage +10% per rank."),
  T('sorcery', 3, 'archmage', 'archlich', 'spell power +30%.'),
  T('fleshcraft', 0, 'sinew', 'sinew', 'flesh units health +8% per rank.'),
  T('fleshcraft', 0, 'maw', 'maw', 'flesh units damage +8% per rank.'),
  T('fleshcraft', 1, 'contagion', 'contagion', 'poison +10% per rank.'),
  T('fleshcraft', 1, 'gorge', 'gorge', 'flesh units heal 1% of damage dealt per rank.'),
  T('fleshcraft', 2, 'grafting', 'grafting', 'elite units health and damage +6% per rank.'),
  T('fleshcraft', 3, 'colossus', 'colossus', 'flesh and elite units health and damage +25%.'),
  T('gravecraft', 0, 'marrowed', 'marrow', 'skeleton health +8% per rank.'),
  T('gravecraft', 0, 'honed', 'honed bone', 'skeleton damage +8% per rank.'),
  T('gravecraft', 1, 'ossuary', 'ossuary walls', 'bone wall health +10% and +1s duration per rank.'),
  T('gravecraft', 1, 'boneyard', 'boneyard', 'bones per corpse +0.2 per rank.'),
  T('gravecraft', 2, 'sepulchre', 'sepulchre', 'crypt health +8% per rank.'),
  T('gravecraft', 3, 'charnel', 'charnel king', 'skeleton health and damage +25%.'),
  T('spiritweaving', 0, 'ether_t', 'ether', 'spirit damage +8% per rank.'),
  T('spiritweaving', 0, 'fade', 'fade', 'spirits evade +1.5% per rank.'),
  T('spiritweaving', 1, 'wail', 'wail', 'spirit hits splash 3% per rank.'),
  T('spiritweaving', 1, 'unhallowed', 'unhallowed', 'holy damage taken −3% per rank.'),
  T('spiritweaving', 2, 'soulsiphon', 'soul siphon', 'souls +5% per rank.'),
  T('spiritweaving', 3, 'veilborn', 'veilborn', 'spirit damage +30%.'),
];
export const TALENT = Object.fromEntries(TALENTS.map(t => [t.id, t])) as Record<string, TalentDef>;

/** experience for the next level */
/** level 1 -> 2 is GATES.level2Xp (first Grimoire point, Balance pass 3); the rest of the curve is unchanged */
export const xpNeed = (lvl: number) => lvl === 1 ? GATES.level2Xp : Math.round(50 * Math.pow(lvl, 1.55));
/** necromancer experience per event */
export const XP = {
  wave: (gw: number) => 3 + Math.floor(gw / 8),
  boss: (gw: number) => 20 + Math.floor(gw / 2),
  conquer: 150, ascend: 500, research: 15, daily: 40, weekly: 150, offlineKills: .08,
};
/** relic shards to unbind every talent (free while few points are spent) */
export const respecCost = (spent: number) => spent <= 5 ? 0 : 10 + spent * 2;
