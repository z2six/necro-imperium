// Relief armies (WORLD.md, owner decision 2026-12-01). Until the capital falls, the crown sends relief armies that retake
// conquered land, 5 waves at a time from the end nearest the capital. Each region has a fixed time to full refill;
// the gap between arrivals is that time over the number of 5-wave steps. A seal stops relief at one region for a while:
// the free daily seal for 6 hours, a bought seal for 12 (owner decision 2026-12-01).
// Time is the game clock (st.clock, seconds), which runs while playing and jumps by the full absence when you return.
import type { GameState } from './state';
import { REGIONS, WAVES_PER_REGION } from './content';

export const RELIEF_STEP = 5;
export const SEAL_SECS = { free: 6 * 3600, bought: 12 * 3600 };
export type SealKind = keyof typeof SEAL_SECS;
export const FREE_SEAL_SECS = 24 * 3600;
/** the $0.99 seal pack (store stub until Play Billing consumables are wired) */
export const SEAL_PACK = { sku: 'ni_seal_pack', name: 'necromancer\'s seal', seals: 1, price: '€0.99' };

export interface RegionRelief { lost: number; prog: number; sealFrom: number; sealTo: number }
export interface ReliefState { t: number; regions: Record<string, RegionRelief>; free: number; freeAt: number; bought: number }
export const newRelief = (): ReliefState => ({ t: -1, regions: {}, free: 1, freeAt: 0, bought: 0 });

/** seconds between arrivals at region i (0 = never retaken) */
export function reliefGap(i: number) { const h = REGIONS[i]?.relief ?? 0; return h > 0 ? h * 3600 / (WAVES_PER_REGION / RELIEF_STEP) : 0; }
/** regions the crown can retake: held this reign, with a relief time */
export function reliefTargets(st: GameState) { return REGIONS.map((r, i) => ({ r, i })).filter(({ r, i }) => st.realm.held[r.id] && reliefGap(i) > 0); }
export function lostWaves(st: GameState, id: string) { return st.relief?.regions[id]?.lost ?? 0; }
/** the share of a held region's tithe still paid (each arrival shrinks it) */
export function titheShare(st: GameState, id: string) { return Math.max(0, 1 - lostWaves(st, id) / WAVES_PER_REGION); }
/** the banner only falls when the whole region is retaken */
export function fallen(st: GameState, id: string) { return !!st.realm.held[id] && lostWaves(st, id) >= WAVES_PER_REGION; }
export function sealed(st: GameState, id: string) { const r = st.relief?.regions[id]; return !!r && st.clock < r.sealTo; }
/** the legion defends the region it stands in: no relief lands there */
const defended = (st: GameState, i: number) => st.region === i;

function entry(st: GameState, id: string) { return st.relief.regions[id] ??= { lost: 0, prog: 0, sealFrom: 0, sealTo: 0 }; }

/** advance relief to the game clock. Returns the arrivals: region index and waves retaken. */
export function reliefTick(st: GameState): { i: number; waves: number; fell: boolean }[] {
  const R = st.relief, now = st.clock, out: { i: number; waves: number; fell: boolean }[] = [];
  if (R.t < 0 || R.t > now) R.t = now;
  // the free seal recharges once a day
  if (R.free < 1 && now >= R.freeAt) R.free = 1;
  const from = R.t; R.t = now;
  for (const { r, i } of reliefTargets(st)) {
    const e = entry(st, r.id), gap = reliefGap(i);
    if (e.lost >= WAVES_PER_REGION) { e.prog = 0; continue; }
    if (defended(st, i)) continue;
    // time the army marched: the span minus any part of it under a seal
    const ov = Math.max(0, Math.min(now, e.sealTo) - Math.max(from, e.sealFrom));
    e.prog += Math.max(0, now - from - ov);
    let n = 0;
    while (e.prog >= gap && e.lost < WAVES_PER_REGION) { e.prog -= gap; e.lost = Math.min(WAVES_PER_REGION, e.lost + RELIEF_STEP); n += RELIEF_STEP; }
    if (e.lost >= WAVES_PER_REGION) e.prog = 0;
    if (n) out.push({ i, waves: n, fell: e.lost >= WAVES_PER_REGION });
  }
  return out;
}
/** seconds until the next arrival at region i (Infinity if none is coming) */
export function nextArrival(st: GameState, i: number) {
  const r = REGIONS[i], gap = reliefGap(i); if (!gap || !st.realm.held[r.id]) return Infinity;
  const e = st.relief.regions[r.id] ?? { lost: 0, prog: 0, sealFrom: 0, sealTo: 0 };
  if (e.lost >= WAVES_PER_REGION) return Infinity;
  return Math.max(0, gap - e.prog) + Math.max(0, e.sealTo - st.clock);
}
export function sealsLeft(st: GameState) { return (st.relief.free >= 1 ? 1 : 0) + st.relief.bought; }
export function canSeal(st: GameState, i: number, kind: SealKind = 'free') {
  const r = REGIONS[i]; if (!r || !reliefGap(i) || !st.realm.held[r.id] || fallen(st, r.id)) return false;
  return kind === 'free' ? st.relief.free >= 1 : st.relief.bought > 0;
}
/** seal a region: the free seal for 6 hours, a bought one for 12. Sealing a sealed region adds the time (chained seals). */
export function useSeal(st: GameState, i: number, kind: SealKind = 'free') {
  if (!canSeal(st, i, kind)) return false;
  const R = st.relief, now = st.clock, e = entry(st, REGIONS[i].id);
  reliefTick(st);
  if (kind === 'free') { R.free = 0; R.freeAt = now + FREE_SEAL_SECS; } else R.bought--;
  const d = SEAL_SECS[kind];
  if (now < e.sealTo) e.sealTo += d; else { e.sealFrom = now; e.sealTo = now + d; }
  return true;
}
