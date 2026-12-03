// Glimpses and Keepsakes (MGDD §18b). A Glimpse is a tiny scene in one backdrop of a region; caught while zoomed in,
// it drops a permanent Keepsake that ranks up when caught again. Art: <bg>/fx/<bg>/bg_<bg>.glimpse.json.
// Numbers: Balance 2026-12-03 (DECISIONS, ECONOMY §12). Balance owns `per`, `cap`, KEEPSAKE_PER and GLIMPSE_GAP.

export interface GlimpseDef { id: string; region: string; name: string; bgs: string[]; keepsake: string; cry: string }
export interface KeepsakeDef { id: string; name: string; stat: 'gold' | 'souls' | 'dmg' | 'hp'; per: number; cap: number; desc: string; flavor?: string }

/** each region's pool; bgs = the backdrops this Glimpse's art is anchored to (one is drawn) */
export const GLIMPSES: GlimpseDef[] = [
  { id: 'innkeeper', region: 'frost', name: 'the innkeeper at the inn door', bgs: ['frost'], keepsake: 'chamberstick', cry: 'eep!' },
];
export const KEEPSAKES: KeepsakeDef[] = [
  { id: 'chamberstick', name: 'brass chamberstick', stat: 'gold', per: .10, cap: 5, desc: 'the innkeeper dropped it. +{v}% gold.', flavor: 'still warm. someone in frostgrave will sleep in the dark tonight.' },
];
export const GLIMPSE = Object.fromEntries(GLIMPSES.map(g => [g.id, g])) as Record<string, GlimpseDef>;
export const KEEPSAKE = Object.fromEntries(KEEPSAKES.map(k => [k.id, k])) as Record<string, KeepsakeDef>;
/** seconds between plays of a drawn Glimpse while the battle screen is open: frequent from the start (owner 2026-12-02) */
export const GLIMPSE_GAP: [number, number] = [12, 28];
/** Balance 2026-12-03 (ECONOMY §12): power per rank of each region's Keepsakes, all cap 5 (eclipse = Greywall; ids of unbuilt regions are provisional) */
export const KEEPSAKE_PER: Record<string, number> = { frost: .10, ash: .12, eclipse: .14, blackfen: .16, sunspire: .18, iron: .20, cathedral: .22, aurelgard: .25 };

/** the reveal's look per Keepsake (ui/reveal.ts): ray colours (each ray blends two), the glow, particle colours and how they drift */
export interface RevealLook { rays: string[]; glow: string; motes: string[]; drift: 'rise' | 'fall' | 'orbit'; rate: number }
export const REVEAL_LOOK: Record<string, RevealLook> = {
  default: { rays: ['rgba(110,255,205,.9)', 'rgba(150,120,255,.85)', 'rgba(90,200,255,.85)', 'rgba(230,240,255,.8)'], glow: 'rgba(120,255,210,.9)', motes: ['#6effcd', '#b9a6ff', '#e8f4ff'], drift: 'orbit', rate: 10 },
  // a candle's warmth: gold, amber and rose rays with a cool violet between them so the warm ones read; embers rise
  chamberstick: { rays: ['rgba(255,214,120,.95)', 'rgba(255,150,70,.9)', 'rgba(255,120,150,.8)', 'rgba(255,244,214,.85)', 'rgba(170,140,255,.6)'],
    glow: 'rgba(255,190,100,.95)', motes: ['#ffd36a', '#ff9a3c', '#ff6a2a', '#fff3c4'], drift: 'rise', rate: 16 },
};
