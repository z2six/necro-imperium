// Glimpses and Keepsakes (MGDD §18b): the per-region draw, the catch and the Keepsake ranks. Deterministic given the rng.
import { GLIMPSES, GLIMPSE, KEEPSAKE } from '../content/keepsakes';
import { REGIONS } from '../content/regions';
import type { GameState } from './state';
import type { Mods } from './mods';

/** drawn: region id -> the Glimpse drawn for this Dominion cycle and the backdrop it sits on; caught: region id -> caught this cycle.
 *  keep: Keepsake id -> rank (permanent) */
export interface GlimState { drawn: Record<string, { id: string; bg: string }>; caught: Record<string, boolean>; keep: Record<string, number> }
export const newGlim = (): GlimState => ({ drawn: {}, caught: {}, keep: {} });

/** draw one Glimpse per region from its pool, with replacement; fills only regions without a draw unless `all` */
export function drawGlimpses(st: GameState, rnd: () => number, all = false) {
  if (all) { st.glim.drawn = {}; st.glim.caught = {}; }
  for (const r of REGIONS) {
    if (st.glim.drawn[r.id]) continue;
    const pool = GLIMPSES.filter(g => g.region === r.id); if (!pool.length) continue;
    const g = pool[Math.floor(rnd() * pool.length)];
    st.glim.drawn[r.id] = { id: g.id, bg: g.bgs[Math.floor(rnd() * g.bgs.length)] };
  }
}
/** the Glimpse that may play on backdrop `bg` of region `region` right now (null when none or already caught) */
export function activeGlimpse(st: GameState, region: string, bg: string) {
  const d = st.glim.drawn[region]; return d && d.bg === bg && !st.glim.caught[region] ? GLIMPSE[d.id] ?? null : null;
}
/** a catch: the Glimpse stays away for the rest of the Dominion cycle; its Keepsake is granted or ranked up (to its cap) */
export function catchGlimpse(st: GameState, region: string): { keepsake: string; rank: number; up: boolean } | null {
  const d = st.glim.drawn[region]; if (!d || st.glim.caught[region]) return null;
  const g = GLIMPSE[d.id], k = KEEPSAKE[g.keepsake]; st.glim.caught[region] = true;
  const r = st.glim.keep[k.id] ?? 0, n = Math.min(k.cap, r + 1); st.glim.keep[k.id] = n;
  return { keepsake: k.id, rank: n, up: n > r };
}
export const keepsakeValue = (id: string, rank: number) => KEEPSAKE[id].per * rank;
export function keepsakeMods(st: GameState, m: Mods) {
  for (const [id, rank] of Object.entries(st.glim.keep)) {
    const k = KEEPSAKE[id]; if (!k || !rank) continue; const v = keepsakeValue(id, rank);
    switch (k.stat) { case 'gold': m.gold *= 1 + v; break; case 'souls': m.souls *= 1 + v; break; case 'dmg': m.dmgAll *= 1 + v; break; case 'hp': m.hpAll *= 1 + v; break; }
  }
}
