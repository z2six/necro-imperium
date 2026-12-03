import { newRelief, type ReliefState } from './relief';
import { checkUnlocks } from './unlocks';
import { newCata, syncKeys, type CataState } from './catacombs';
import { newGlim, type GlimState } from './glimpses';
import type { Preset } from './formation';
import { Res, Slot, SpellId, AdPlacement, UNITS, STRUCTS, REGIONS, WAVES_PER_REGION } from './content';

export const SAVE_VERSION = 11;

export interface UnitState { lvl: number; n: number }
export interface ObjState { id: string; target: number; base: number; done: boolean; claimed: boolean }
export interface ExpRun { id: string; start: number; end: number; squad: Record<string, number>; power: number }
export interface Settings {
  autoHide: boolean; hideDelay: number; reduceMotion: boolean; quality: 'low' | 'med' | 'high';
  sound: boolean; buyMult: number; shake: boolean; numbers: boolean; reminders: boolean;
}

export interface GameState {
  v: number; created: number; lastSeen: number; clock: number; // clock: simulated seconds (drives timers)
  res: Record<Res, number>;
  region: number; wave: number; farming: boolean; maxGw: number; regionUnlocked: number;
  units: Record<string, UnitState>;
  structs: Record<string, number>;
  research: { done: Record<string, boolean>; active: { id: string; left: number; total: number }[] };
  relics: { owned: Record<string, number>; equipped: Partial<Record<Slot, string>> };
  exps: ExpRun[];
  spellAuto: boolean; refine: boolean;
  prestige: { count: number; nodes: Record<string, number>; earned: number; best: number };
  codex: { kills: Record<string, number>; bosses: Record<string, number> };
  stats: { kills: number; play: number; spells: number; raised: number; deaths: number; retreats: number };
  ads: { day: string; used: Partial<Record<AdPlacement, number>> };
  surgeUntil: number;
  ent: Record<string, boolean>;           // entitlements (supporter, bundles, cosmetics)
  gifts: Record<string, string>;          // redeemed gift codes (normalised code → reward string)
  /** conquest. held: regions conquered this reign (reset by succession: the villagers take them back).
   *  record: region → last reign it was held (kept: faded banners on the map). crypts: eternal crypt levels (kept). */
  realm: { held: Record<string, boolean>; record: Record<string, number>; crypts: Record<string, number> };
  /** relief armies retaking held regions, and the necromancer's seals (core/relief.ts). Regions reset with the realm. */
  relief: ReliefState;
  /** a reclaim siege in progress: re-clearing the lost waves of a region; back = where the front stood */
  reclaim: { region: number; back: { region: number; wave: number; farming: boolean } } | null;
  /** counters that only grow (objectives read them); kept through succession */
  tally: Record<string, number>;
  /** daily orders and weekly decrees; kept through succession */
  obj: { day: string; week: string; daily: ObjState[]; weekly: ObjState[]; dailyBonus: boolean; weeklyBonus: boolean };
  /** the necromancer's level (from total xp) and talent ranks; never reset */
  necro: { xp: number; talents: Record<string, number>; seen: number };
  /** a challenge in progress (null when fighting the campaign); back = where the campaign resumes */
  challenge: { id: string; tier: number; wave: number; gw: number; back: { region: number; wave: number; farming: boolean } } | null;
  /** this week's challenge board: best tier won per challenge (1..3) */
  chal: { week: string; done: Record<string, number> };
  /** the dark contract signed this reign ('' = none); reset by succession */
  contract: string;
  /** prestige II: ascensions, unspent and lifetime Dominion Shards, the chosen doctrine and its ranks, edict levels; never reset */
  dominion: { count: number; shards: number; earned: number; doctrine: string; ranks: Record<string, number>; edicts: Record<string, number> };
  /** prestige III scaffolding (Eternal Coronation): not playable yet */
  eternal: { count: number; crowns: number };
  cosmetic: { crypt: string; vfx: string };
  settings: Settings;
  tut: { step: number; done: boolean; seen: Record<string, boolean> };
  /** systems opened by the unlock order (core/unlocks.ts): id -> 1; never reset */
  unl: Record<string, number>;
  /** the Catacombs: Tomb Keys, open doors, B/C form picks, writs, dual forms (core/catacombs.ts) */
  cata: CataState;
  /** Glimpses drawn this Dominion cycle, caught ones, and the permanent Keepsakes with their ranks (core/glimpses.ts) */
  glim: GlimState;
  /** formation: unit id -> 'front' | 'mid' | 'back' where it differs from the role's default (core/formation.ts); kept */
  formation: Record<string, string>;
  /** army presets (core/formation.ts): formation and dual splits per slot; kept */
  presets: (Preset | null)[];
  daily: { day: string; claimed: boolean; streak: number };
  rates: { gold: number; souls: number; corpses: number; bones: number; essence: number; kps: number; wps: number };
  log: string[];
}

export function newGame(now = Date.now(), keep?: Partial<GameState>): GameState {
  const units: Record<string, UnitState> = {};
  for (const u of UNITS) units[u.id] = { lvl: 1, n: 0 };
  units.thrall.n = 3;
  const structs: Record<string, number> = {};
  for (const s of STRUCTS) structs[s.id] = 0;
  structs.heart = 1;
  const st: GameState = {
    v: SAVE_VERSION, created: now, lastSeen: now, clock: 0,
    res: { gold: 0, souls: 0, corpses: 0, bones: 0, essence: 0, shards: 0, sigils: 0, vials: 0, lore: 0 },
    region: 0, wave: 1, farming: false, maxGw: 0, regionUnlocked: 0,
    units, structs,
    research: { done: {}, active: [] },
    relics: { owned: {}, equipped: {} },
    exps: [], spellAuto: false, refine: false,
    prestige: { count: 0, nodes: {}, earned: 0, best: 0 },
    codex: { kills: {}, bosses: {} },
    stats: { kills: 0, play: 0, spells: 0, raised: 0, deaths: 0, retreats: 0 },
    ads: { day: '', used: {} }, surgeUntil: 0,
    ent: {}, gifts: {}, realm: { held: {}, record: {}, crypts: {} }, relief: newRelief(), reclaim: null, tally: {}, obj: { day: '', week: '', daily: [], weekly: [], dailyBonus: false, weeklyBonus: false }, necro: { xp: 0, talents: {}, seen: 1 }, challenge: null, chal: { week: '', done: {} }, contract: '', dominion: { count: 0, shards: 0, earned: 0, doctrine: '', ranks: {}, edicts: {} }, eternal: { count: 0, crowns: 0 }, cosmetic: { crypt: 'default', vfx: 'jade' },
    settings: { autoHide: false, hideDelay: 6, reduceMotion: false, quality: 'high', sound: true, buyMult: 1, shake: true, numbers: true, reminders: false },
    tut: { step: 0, done: false, seen: {} },
    unl: {},
    cata: newCata(),
    glim: newGlim(),
    formation: {},
    presets: [null, null],
    daily: { day: '', claimed: false, streak: 0 },
    rates: { gold: 0, souls: 0, corpses: 0, bones: 0, essence: 0, kps: 0, wps: 0 },
    log: [],
  };
  if (keep) Object.assign(st, keep);
  return st;
}

/** Fill any fields added since the save was written (forward migration). */
export function migrate(raw: any): GameState {
  const base = newGame(raw?.created ?? Date.now());
  const merge = (a: any, b: any): any => {
    if (b === undefined || b === null) return a;
    if (typeof a !== 'object' || a === null || Array.isArray(a)) return b;
    const out: any = { ...a };
    for (const k of Object.keys(b)) out[k] = k in a ? merge(a[k], b[k]) : b[k];
    return out;
  };
  const st = merge(base, raw) as GameState;
  if ((raw?.v ?? 0) < 4) { backfillRealm(st); if (st.codex.bosses.lantern || st.prestige.count > 0) st.research.done.rite = true; } // 0.11: earlier players keep their throne path
  if ((raw?.v ?? 0) < 6) { const t = st.tally; st.necro.xp = (t.wave ?? 0) * 5 + (t.boss ?? 0) * 30 + (t.conquer ?? 0) * 150; } // 0.14: earlier play counts
  if ((raw?.v ?? 0) < 8) checkUnlocks(st); // 0.18: systems a player already reached stay open
  if ((raw?.v ?? 0) < 9) syncKeys(st); // 0.19: keys for conquests, bosses and Dominions already behind you
  if ((raw?.v ?? 0) < 11) st.settings.autoHide = false; // owner 2026-12-03: the drawer is pinned by default; earlier saves start pinned too
  st.v = SAVE_VERSION;
  for (const k of Object.keys(st.res) as Res[]) if (!isFinite(st.res[k]) || st.res[k] < 0) st.res[k] = 0;
  return st;
}

/** saves from before 0.11: regions already conquered this reign count as held; bosses beaten in earlier reigns leave a banner */
function backfillRealm(st: GameState) {
  const reign = st.prestige.count + 1;
  REGIONS.forEach((r, i) => {
    const thisReign = i < st.regionUnlocked || (i === REGIONS.length - 1 && st.maxGw >= REGIONS.length * WAVES_PER_REGION);
    if (thisReign) { st.realm.held[r.id] = true; st.realm.record[r.id] = reign; }
    else if (st.codex.bosses[r.boss] && st.prestige.count > 0) st.realm.record[r.id] = st.prestige.count;
  });
}

export const ADS_SPELL: SpellId[] = ['raise', 'burst', 'wall', 'plague'];
