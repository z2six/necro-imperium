// Glimpses and Keepsakes (MGDD §18b). A Glimpse is a tiny scene in one backdrop of a region; caught while zoomed in,
// it drops a permanent Keepsake that ranks up when caught again. Art: <bg>/fx/<bg>/bg_<bg>.glimpse.json.
// NUMBERS ARE PLACEHOLDERS (Developer 4, 2026-12-03) until Balance sets them from simulator runs (MGDD: "numbers are
// deliberately open"). Balance owns `per`, `cap` and GLIMPSE_GAP.

export interface GlimpseDef { id: string; region: string; name: string; bgs: string[]; keepsake: string; cry: string }
export interface KeepsakeDef { id: string; name: string; stat: 'gold' | 'souls' | 'dmg' | 'hp'; per: number; cap: number; desc: string }

/** each region's pool; bgs = the backdrops this Glimpse's art is anchored to (one is drawn) */
export const GLIMPSES: GlimpseDef[] = [
  { id: 'innkeeper', region: 'frost', name: 'the innkeeper at the inn door', bgs: ['frost'], keepsake: 'chamberstick', cry: 'eep!' },
];
export const KEEPSAKES: KeepsakeDef[] = [
  { id: 'chamberstick', name: 'brass chamberstick', stat: 'gold', per: .04, cap: 5, desc: 'the innkeeper dropped it. +{v}% gold.' },
];
export const GLIMPSE = Object.fromEntries(GLIMPSES.map(g => [g.id, g])) as Record<string, GlimpseDef>;
export const KEEPSAKE = Object.fromEntries(KEEPSAKES.map(k => [k.id, k])) as Record<string, KeepsakeDef>;
/** seconds between plays of a drawn Glimpse while the battle screen is open: frequent from the start (owner 2026-12-02) */
export const GLIMPSE_GAP: [number, number] = [18, 40];
