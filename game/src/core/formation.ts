// Formation (MGDD §09, ALPHA_SYSTEMS row 11): each unit type stands in the front, middle or back row. The player sets it
// in the legion tab; the default follows the unit's role. A preference, kept through every prestige.
import type { GameState } from './state';

export type Row = 'front' | 'mid' | 'back';
export const ROWS: Row[] = ['front', 'mid', 'back'];
/** where each row forms up (world x of its first rank) and how far each further rank steps back */
export const ROW_X: Record<Row, number> = { front: 182, mid: 150, back: 128 };
export const ROW_STEP: Record<Row, number> = { front: 13, mid: 10, back: 10 };
export const defaultRow = (role: string): Row => role === 'melee' ? 'front' : role === 'ranged' ? 'mid' : 'back';
export const rowOf = (st: GameState, id: string, role: string): Row => (st.formation?.[id] as Row) ?? defaultRow(role);
/** the next row in the cycle front → mid → back; returns the new row */
export function cycleRow(st: GameState, id: string, role: string): Row {
  const r = ROWS[(ROWS.indexOf(rowOf(st, id, role)) + 1) % 3];
  if (r === defaultRow(role)) delete st.formation[id]; else st.formation[id] = r;
  return r;
}

// Army presets (MGDD §24, ALPHA_SYSTEMS row 12): save and load legion setups. A preset holds the formation and the
// dual-form splits, the parts of a setup that are free to change. B/C picks are not in a preset: changing one costs an
// Exhumation Writ (MGDD §07b), so a preset load must not swap them.
export const PRESET_SLOTS = 2;
export interface Preset { formation: Record<string, string>; dual: Record<string, number> }
export function savePreset(st: GameState, i: number) {
  if (i < 0 || i >= PRESET_SLOTS) return false;
  st.presets[i] = { formation: { ...st.formation }, dual: { ...st.cata.dual } }; return true;
}
/** load a preset; dual splits apply only to units whose split is still allowed (setDual checks tombs and slots) */
export function loadPreset(st: GameState, i: number, setDual: (unit: string, split: number | null) => boolean) {
  const p = st.presets[i]; if (!p) return false;
  st.formation = { ...p.formation };
  for (const u of Object.keys(st.cata.dual)) setDual(u, null);
  for (const [u, v] of Object.entries(p.dual)) setDual(u, v);
  return true;
}
