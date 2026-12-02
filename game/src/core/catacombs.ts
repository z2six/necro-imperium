// The Catacombs, Tomb Keys, B/C form picks, the Exhumation Writ and dual forms (MGDD §07b). Pure state logic, no DOM.
import type { GameState } from './state';
import { DOOR, DOORS, DOOR_INFO, KEYS, CATA_ROOT, WRITS } from '../content/catacombs';
import { REGIONS, BOSSES } from './content';
import { FORM_STATS } from '../content/forms';
import { isOpen } from './unlocks';
import type { Mods } from './mods';

export interface CataState {
  /** unspent Tomb Keys: never reset */
  keys: number;
  /** key and writ sources already paid out (r:<region>, b:<boss>, d:<n>, w:<boss>): never reset */
  got: Record<string, 1>;
  /** opened doors: reset on Dominion */
  open: Record<string, 1>;
  /** chosen form per unit, 1 = B, 2 = C (absent = A): reset on Dominion */
  forms: Record<string, number>;
  /** Exhumation Writs held, and whether the one free reset was used: never reset */
  writs: number; freeUsed: boolean;
  /** dual forms (Dominion edict "twin"): unit -> share of B in percent (the rest C): reset on Dominion */
  dual: Record<string, number>;
}
export const newCata = (): CataState => ({ keys: 0, got: {}, open: {}, forms: {}, writs: 0, freeUsed: false, dual: {} });

/** pay out keys and writs for every source reached so far (idempotent). Keys bank up before the Catacombs open. */
export function syncKeys(st: GameState): number {
  const c = st.cata; let got = 0;
  const pay = (k: string, keys: number, writs = 0) => { if (c.got[k]) return; c.got[k] = 1; c.keys += keys; c.writs += writs; got += keys; };
  for (const r of REGIONS) if (st.realm.record[r.id]) pay('r:' + r.id, KEYS.conquest);
  for (const b of BOSSES) if (st.codex.bosses[b.id]) pay('b:' + b.id, KEYS.boss);
  for (const r of REGIONS) if (st.codex.bosses[r.boss]) pay('w:' + r.boss, 0, WRITS.regionBoss);
  for (let n = 1; n <= st.dominion.count; n++) pay('d:' + n, KEYS.dominion);
  return got;
}

/** a wing opens with its region's first conquest ever */
export const wingOpen = (st: GameState, w: number) => !!REGIONS[w] && !!st.realm.record[REGIONS[w].id];
export const doorOpen = (st: GameState, id: string) => id === CATA_ROOT || !!st.cata.open[id];
export const doorCost = (id: string) => DOOR_INFO[DOOR[id].type].keys;
/** why a door can't be opened ('' = it can) */
export function doorBlock(st: GameState, id: string): string {
  const d = DOOR[id]; if (!d) return 'no such door';
  if (!isOpen(st, 'catacombs')) return 'the catacombs are sealed';
  if (st.cata.open[id]) return 'already open';
  if (!wingOpen(st, d.wing)) return REGIONS[d.wing] ? `conquer ${REGIONS[d.wing].name} to open this wing` : 'this wing lies beyond the known lands';
  if (!d.links.some(l => doorOpen(st, l))) return 'open a door next to it first';
  if (st.cata.keys < doorCost(id)) return `needs ${doorCost(id)} tomb keys`;
  return '';
}
export function openDoor(st: GameState, id: string) {
  if (doorBlock(st, id)) return false;
  st.cata.keys -= doorCost(id); st.cata.open[id] = 1; return true;
}

/** the unit's tomb is open, so its B or C form can be chosen */
export const tombOpen = (st: GameState, unit: string) => !!st.cata.open['t_' + unit];
export const hasForms = (unit: string) => !!FORM_STATS[unit];
export const formOf = (st: GameState, unit: string) => st.cata.forms[unit] ?? 0;
export function pickForm(st: GameState, unit: string, f: number) {
  if (!tombOpen(st, unit) || !hasForms(unit) || formOf(st, unit) || (f !== 1 && f !== 2)) return false;
  st.cata.forms[unit] = f; return true;
}
/** Exhumation Writ: reset a unit's pick. The first reset ever is free. */
export const canExhume = (st: GameState, unit: string) => !!formOf(st, unit) && (!st.cata.freeUsed || st.cata.writs > 0);
export function exhume(st: GameState, unit: string) {
  if (!canExhume(st, unit)) return false;
  if (!st.cata.freeUsed) st.cata.freeUsed = true; else st.cata.writs--;
  delete st.cata.forms[unit]; delete st.cata.dual[unit]; return true;
}

/** dual forms: the "twin" edict lets this many units field both B and C */
export const dualSlots = (st: GameState) => st.dominion.edicts.twin ?? 0;
export function setDual(st: GameState, unit: string, splitB: number | null) {
  if (splitB === null) { delete st.cata.dual[unit]; return true; }
  if (!tombOpen(st, unit) || !hasForms(unit)) return false;
  if (!(unit in st.cata.dual) && Object.keys(st.cata.dual).length >= dualSlots(st)) return false;
  st.cata.dual[unit] = Math.max(0, Math.min(100, Math.round(splitB / 10) * 10)); return true;
}
/** the form a newly raised unit takes: its dual split when set, otherwise the chosen form */
export function rollForm(st: GameState, unit: string, r: number) {
  const d = st.cata.dual[unit]; if (d !== undefined) return r * 100 < d ? 1 : 2;
  return formOf(st, unit);
}

/** the open doors' effects on the army */
export function cataMods(st: GameState, m: Mods) {
  let dmg = 0, hp = 0;
  for (const id of Object.keys(st.cata.open)) {
    const e = DOOR[id]?.eff; if (!e) continue;
    dmg += e.dmgAll ?? 0; hp += e.hpAll ?? 0;
    if (e.fam) { m.dmg[e.fam.f] *= 1 + (e.fam.dmg ?? 0); m.hp[e.fam.f] *= 1 + (e.fam.hp ?? 0); }
    if (e.cap) m.cap += e.cap;
    if (e.respawn) m.respawn *= 1 - e.respawn;
    if (e.summonDiscount) m.summonDiscount = Math.min(.5, m.summonDiscount + e.summonDiscount);
    if (e.skelDiscount) m.skelDiscount += e.skelDiscount;
  }
  m.dmgAll *= 1 + dmg; m.hpAll *= 1 + hp;
}
/** spells granted by open spell crypts */
export const cataSpell = (st: GameState, spell: string) => DOORS.some(d => d.spell === spell && st.cata.open[d.id]);
/** Dominion: the maze closes again; keys, writs and paid-out sources stay */
export const resetCata = (c: CataState): CataState => ({ ...c, open: {}, forms: {}, dual: {} });
