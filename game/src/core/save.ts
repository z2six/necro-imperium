import { GameState, migrate } from './state';

declare const __BUILD_FLAVOR__: string;
// Dev and production builds use separate save namespaces so test profiles never touch a real save.
const NS = `necro.${typeof __BUILD_FLAVOR__ !== 'undefined' ? __BUILD_FLAVOR__ : 'test'}.`;
const KEY = NS + 'save', BAK = NS + 'save.bak';

function checksum(s: string) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); }
function pack(st: GameState) { const body = JSON.stringify(st); return JSON.stringify({ c: checksum(body), body }); }
function unpack(raw: string | null): GameState | null {
  if (!raw) return null;
  try { const o = JSON.parse(raw); if (!o.body || checksum(o.body) !== o.c) return null; return migrate(JSON.parse(o.body)); } catch { return null; }
}
let flip = false;
export function save(st: GameState) {
  st.lastSeen = Date.now();
  const s = pack(st);
  try {
    // keep the previous good copy as a backup before overwriting the main slot
    flip = !flip;
    if (flip) { const prev = localStorage.getItem(KEY); if (prev) localStorage.setItem(BAK, prev); }
    localStorage.setItem(KEY, s);
  } catch (e) { console.warn('save failed', e); }
}
export function load(): { st: GameState | null; recovered: boolean } {
  const main = unpack(localStorage.getItem(KEY));
  if (main) return { st: main, recovered: false };
  const bak = unpack(localStorage.getItem(BAK));
  return { st: bak, recovered: !!bak };
}
export function wipe() { localStorage.removeItem(KEY); localStorage.removeItem(BAK); }
export function exportSave(st: GameState) { return btoa(unescape(encodeURIComponent(pack(st)))); }
export function importSave(s: string): GameState | null { try { return unpack(decodeURIComponent(escape(atob(s.trim())))); } catch { return null; } }
export const SAVE_NS = NS;
