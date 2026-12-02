// Enemy traits and their counters (MGDD §12, decided 2026-11-30). Basic alpha version: the counter is read from
// how a unit fights, so every unit and later B/C form counts without a list. Effect sizes are Balance's.
export type Trait = 'armored' | 'swift' | 'warded' | 'swarming';
export const TRAITS: Trait[] = ['armored', 'swift', 'warded', 'swarming'];
/** damage multipliers: a counter hits harder, a poor match hits softer; never required to win */
export const TRAIT_K = { counter: 1.25, weak: .8 };
export const TRAIT_INFO: Record<Trait, { name: string; col: string; counter: string }> = {
  armored: { name: 'armored', col: '#9aa4b4', counter: 'crushing hits and armour shred; arrows do less' },
  swift: { name: 'swift', col: '#7fd6ff', counter: 'reach, ranged units and slows' },
  warded: { name: 'warded', col: '#ffe08a', counter: 'mundane bone and flesh; spirit magic does less' },
  swarming: { name: 'swarming', col: '#e0866a', counter: 'splash and cleave' },
};
/** what about an attacker counts for a trait (attacker fields as on a battle entity) */
export interface Hitter { role: string; range: number; magic: boolean; splash: number; pierce: number; shred: number; slowHit: number; kind: string }
export function traitMult(t: Trait | undefined, a: Hitter, spell = false): number {
  if (!t) return 1;
  const { counter: C, weak: W } = TRAIT_K;
  switch (t) {
    case 'armored': return a.shred > 0 || (a.role === 'melee' && a.splash > 0) ? C : a.role === 'ranged' && !a.magic ? W : 1;
    case 'swift': return a.slowHit > 0 || a.role === 'ranged' || a.range >= 20 ? C : 1;
    case 'warded': return spell || a.magic || a.kind === 'spirit' ? W : a.kind === 'skeleton' || a.kind === 'flesh' ? C : 1;
    case 'swarming': return a.splash > 0 || a.pierce > 0 ? C : 1;
  }
}
