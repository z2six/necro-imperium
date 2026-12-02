// Unlock order (notes/design/UNLOCK_PLAN.md, approved direction 2026-12-02; timing is Balance's to tune).
// Each system opens on an in-game trigger, never a clock alone. Once open it stays open for this save
// (st.unl), so a succession never takes a system away. Units, spells and structures keep their wave gates
// in content (unlockGw); this table holds the systems that open on other events.
import type { GameState } from './state';
import { necroLevel } from './necro';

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
/** "day 2": a day of game time (offline time counts) after the start */
export const DAY2_CLOCK = 18 * 3600;
/** casts before auto-cast is offered */
export const AUTOCAST_CASTS = 50;

export const UNLOCKS: UnlockDef[] = [
  { id: 'research', name: 'the library of ash', tease: 'defeat your first boss', open: st => bossesDown(st) > 0 },
  { id: 'orders', name: 'daily orders', tease: 'finish your first research', open: st => t(st, 'research') > 0 },
  { id: 'grimoire', name: 'the grimoire', tease: 'reach necromancer level 2', open: st => necroLevel(st.necro.xp).lvl >= 2 },
  { id: 'hound', name: "the huntmaster's hound", tease: 'defeat huntmaster brann', open: st => !!st.codex.bosses.huntmaster },
  { id: 'map', name: 'the world map', tease: 'conquer frostgrave pass', open: st => t(st, 'conquer') > 0 },
  { id: 'expeditions', name: 'expeditions', tease: 'conquer frostgrave pass', open: st => t(st, 'conquer') > 0 },
  { id: 'autocast', name: 'auto-cast', tease: `cast ${AUTOCAST_CASTS} spells`, open: st => t(st, 'spell') >= AUTOCAST_CASTS },
  { id: 'relief', name: 'relief armies and seals', tease: 'conquer a second region', open: st => t(st, 'conquer') >= 2 },
  { id: 'weekly', name: 'weekly decrees and challenges', tease: 'opens on your second day', open: st => t(st, 'conquer') > 0 && st.clock >= DAY2_CLOCK },
];
export const UNLOCK: Record<string, UnlockDef> = Object.fromEntries(UNLOCKS.map(u => [u.id, u]));

export const isOpen = (st: GameState, id: string) => !!st.unl[id];

/** open everything whose trigger has fired; returns the newly opened ids (in table order) */
export function checkUnlocks(st: GameState): string[] {
  const out: string[] = [];
  for (const u of UNLOCKS) if (!st.unl[u.id] && u.open(st)) { st.unl[u.id] = 1; out.push(u.id); }
  return out;
}
