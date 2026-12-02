// Unlock order (notes/design/UNLOCK_PLAN.md, approved direction 2026-12-02; timing is Balance's to tune).
// Each system opens on an in-game trigger, never a clock alone. Once open it stays open for this save
// (st.unl), so a succession never takes a system away. Units, spells and structures keep their wave gates
// in content (unlockGw); this table holds the systems that open on other events.
import type { GameState } from './state';
import { necroLevel } from './necro';
import { GATES } from '../content/gates';
import { REGIONS } from '../content/regions';

export interface UnlockDef {
  id: string;
  /** shown in the "new" toast */
  name: string;
  /** shown on the locked control before it opens */
  tease: string;
  open: (st: GameState) => boolean;
}

const t = (st: GameState, k: string) => st.tally[k] ?? 0;
const bossesDown = (st: GameState) => Object.keys(st.codex.bosses).length;

export const UNLOCKS: UnlockDef[] = [
  { id: 'research', name: 'the library of ash', tease: 'defeat your first boss', open: st => bossesDown(st) > 0 },
  { id: 'orders', name: 'daily orders', tease: 'finish your first research', open: st => t(st, 'research') > 0 },
  { id: 'grimoire', name: 'the grimoire', tease: 'reach necromancer level 2', open: st => necroLevel(st.necro.xp).lvl >= GATES.grimoireLevel },
  { id: 'hound', name: "the huntmaster's hound", tease: 'defeat huntmaster brann', open: st => !!st.codex.bosses.huntmaster },
  { id: 'map', name: 'the world map', tease: 'conquer frostgrave pass', open: st => t(st, 'conquer') >= GATES.mapConquests },
  { id: 'expeditions', name: 'expeditions', tease: 'conquer frostgrave pass', open: st => t(st, 'conquer') >= GATES.mapConquests },
  { id: 'autocast', name: 'auto-cast', tease: `cast ${GATES.autocastCasts} spells`, open: st => t(st, 'spell') >= GATES.autocastCasts },
  { id: 'relief', name: 'relief armies and seals', tease: 'conquer a second region', open: st => t(st, 'conquer') >= GATES.reliefConquests },
  { id: 'weekly', name: 'weekly decrees and challenges', tease: 'opens on your second day', open: st => t(st, 'conquer') > 0 && st.clock >= GATES.day2Clock },
  { id: 'blood', name: 'blood vials', tease: 'reach greywall in your second reign', open: st => st.prestige.count + 1 >= GATES.blood.reign && st.regionUnlocked >= GATES.blood.region },
  { id: 'darkknow', name: 'dark knowledge and dark contracts', tease: 'defeat the first boss of your third reign', open: st => st.prestige.count + 1 >= GATES.darkKnowledge.reign && st.maxGw >= GATES.darkKnowledge.gw },
  { id: 'catacombs', name: 'the catacombs', tease: 'conquer blackfen marsh', open: st => { const r = REGIONS[GATES.catacombs.region]; return !!r && !!st.realm.record[r.id]; } },
];
export const UNLOCK: Record<string, UnlockDef> = Object.fromEntries(UNLOCKS.map(u => [u.id, u]));

export const isOpen = (st: GameState, id: string) => !!st.unl[id];

/** open everything whose trigger has fired; returns the newly opened ids (in table order) */
export function checkUnlocks(st: GameState): string[] {
  const out: string[] = [];
  for (const u of UNLOCKS) if (!st.unl[u.id] && u.open(st)) { st.unl[u.id] = 1; out.push(u.id); }
  return out;
}
