// Challenges (design doc §05 "challenge battle", §19, §26 "challenge mutators") and dark contracts (§19).
//
// Challenges: short self-contained battles under altered rules, fought with your current legion. Three are posted
// each week (the same for everyone in that week); each has three tiers that set the starting wave. Win every wave
// to take the reward; a retreat simply ends the attempt. Your place in the campaign is kept and restored.
//
// Dark contracts: one optional pact per reign, signed while you are still in the first region. A pact makes the
// reign harder in a fixed way and pays out at succession (more sigils) or during the reign. Cancel any time; the
// reward is forfeit.

export type MutId = 'frenzy' | 'ironclad' | 'swarm' | 'glass' | 'silence' | 'nospirit' | 'champions' | 'zeal' | 'famine';
export interface Mutator { id: MutId; name: string; desc: string }
export const MUTATORS: Mutator[] = [
  { id: 'frenzy', name: 'frenzy', desc: 'foes move 30% faster and hit 20% harder.' },
  { id: 'ironclad', name: 'ironclad', desc: 'foes gain 25% armor.' },
  { id: 'swarm', name: 'swarm', desc: 'twice the foes, each with half the health.' },
  { id: 'glass', name: 'glass legion', desc: 'your legion has 40% less health but deals 40% more damage.' },
  { id: 'silence', name: 'silence', desc: 'no spells.' },
  { id: 'nospirit', name: 'no spirits', desc: 'wraiths and wisps stay in the crypt.' },
  { id: 'champions', name: 'champions', desc: 'a champion leads every third wave.' },
  { id: 'zeal', name: 'zeal', desc: 'holy foes heal twice as much and resist your spells.' },
  { id: 'famine', name: 'famine', desc: 'no corpses fall: the dead cannot be raised mid-fight.' },
];
export const MUT = Object.fromEntries(MUTATORS.map(m => [m.id, m])) as Record<MutId, Mutator>;

export interface ChallengeDef { id: string; name: string; region: number; waves: number; muts: MutId[]; desc: string }
export const CHALLENGES: ChallengeDef[] = [
  { id: 'wolfnight', name: 'night of wolves', region: 0, waves: 5, muts: ['frenzy', 'swarm'], desc: 'the pass howls. they come fast and many.' },
  { id: 'tithebarn', name: 'the tithe barn', region: 1, waves: 5, muts: ['famine'], desc: 'they burned the bodies first. fight with what you brought.' },
  { id: 'vigil', name: 'the long vigil', region: 1, waves: 6, muts: ['zeal', 'silence'], desc: 'a choir that will not stop singing.' },
  { id: 'ironwall', name: 'iron at the wall', region: 2, waves: 5, muts: ['ironclad', 'champions'], desc: 'the wall sends its best, in full plate.' },
  { id: 'bonesonly', name: 'bones alone', region: 0, waves: 6, muts: ['nospirit', 'champions'], desc: 'no ghosts tonight. only marrow and spite.' },
  { id: 'glasshost', name: 'the glass host', region: 2, waves: 5, muts: ['glass', 'frenzy'], desc: 'strike first. you will not get a second chance.' },
  { id: 'redmass', name: 'red mass', region: 2, waves: 6, muts: ['zeal', 'swarm'], desc: 'templars by the hundred under the eclipse.' },
];
export const CHALLENGE = Object.fromEntries(CHALLENGES.map(c => [c.id, c])) as Record<string, ChallengeDef>;
export const CHALLENGE_COUNT = 3;
export const CHALLENGES_FROM_GW = 30;              // open after the first region is won
export const TIERS = [{ name: 'bronze', off: -12 }, { name: 'silver', off: 0 }, { name: 'gold', off: 12 }];
/** starting global wave for a tier, from the best wave ever reached */
export const challengeGw = (best: number, tier: number) => Math.max(10, Math.floor(best * .85) + TIERS[tier].off);
export const challengeReward = (best: number, tier: number) => ({
  shards: Math.round((6 + best / 6) * (1 + tier * .75)), essence: Math.round((4 + best / 8) * (1 + tier * .5)), xp: 60 + tier * 60 + best,
});
/** the week's three challenges, deterministic from the week key */
export function weekChallenges(week: string): string[] {
  let h = 2166136261; for (const c of week) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0;
  const ids = CHALLENGES.map(c => c.id), out: string[] = [];
  while (out.length < CHALLENGE_COUNT) { h = Math.imul(h ^ (h >>> 13), 2654435761) >>> 0; const id = ids[h % ids.length]; if (!out.includes(id)) out.push(id); }
  return out;
}

export interface ContractDef { id: string; name: string; desc: string; reward: string; foeHp?: number; holyMore?: boolean; noSpirit?: boolean; noSpells?: boolean; sigils?: number; souls?: number; shards?: number }
export const CONTRACTS: ContractDef[] = [
  { id: 'hardened', name: 'pact of hardened foes', desc: 'every foe has 25% more health.', reward: '+30% sigils at succession', foeHp: 1.25, sigils: .3 },
  { id: 'choir', name: 'pact of the choir', desc: 'holy foes appear far more often.', reward: 'souls +40% this reign', holyMore: true, souls: .4 },
  { id: 'marrow', name: 'pact of marrow', desc: 'no spirit units this reign.', reward: 'relic shards +50% this reign', noSpirit: true, shards: .5 },
  { id: 'mute', name: 'pact of silence', desc: 'no spells this reign.', reward: '+25% sigils at succession', noSpells: true, sigils: .25 },
];
export const CONTRACT = Object.fromEntries(CONTRACTS.map(c => [c.id, c])) as Record<string, ContractDef>;
