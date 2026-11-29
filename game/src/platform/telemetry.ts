// Analytics, crash reports and remote config. Everything goes through the Android shell's Firebase SDKs when the build
// has them (google-services.json present); otherwise it is a no-op in production and a console log in DEV.
import { native } from './native';
import { AD_LIMITS, AdPlacement } from '../core/content';
import { live, LiveConfig } from '../core/live';
export { live, activeEvents } from '../core/live';

const on = () => native.telemetry();
let installed = false;

/** event names follow Firebase rules: snake_case, <= 40 chars; params are numbers or short strings */
export function track(name: string, params: Record<string, string | number | boolean> = {}) {
  if (on()) native.track(name, params);
  else if (__BUILD_FLAVOR__ === 'dev') console.debug('[track]', name, params);
}

/** game (JS) errors become non-fatal crash reports with their stack */
export function installErrorReporting() {
  if (installed) return; installed = true;
  window.addEventListener('error', e => native.jsError(String(e.message), `${e.filename}:${e.lineno}:${e.colno}\n${(e.error as Error | undefined)?.stack ?? ''}`));
  window.addEventListener('unhandledrejection', e => { const r = (e as PromiseRejectionEvent).reason; native.jsError(String(r?.message ?? r), String(r?.stack ?? '')); });
}

// ------------------------------------------------------------------ remote config
/** what the studio can change without an update. Unknown keys are ignored, bad values fall back to the built-in ones. */
const BASE_LIMITS = { ...AD_LIMITS };

function num(v: unknown, lo: number, hi: number) { const n = Number(v); return isFinite(n) && n >= lo && n <= hi ? n : undefined; }

export function applyConfig(raw: { live_config?: string; events?: string; min_version_code?: string }) {
  let c: any = {}, ev: any = [];
  try { c = JSON.parse(raw.live_config || '{}') ?? {}; } catch { c = {}; }
  try { ev = JSON.parse(raw.events || '[]') ?? []; } catch { ev = []; }
  const cfg: LiveConfig = {};
  if (c.ad_limits && typeof c.ad_limits === 'object') { cfg.ad_limits = {}; for (const k of Object.keys(BASE_LIMITS) as AdPlacement[]) { const n = num(c.ad_limits[k], 0, 20); if (n !== undefined) cfg.ad_limits[k] = Math.floor(n); } }
  cfg.chest_mult = num(c.chest_mult, .5, 5); cfg.offline_mult = num(c.offline_mult, .5, 3); cfg.surge_minutes = num(c.surge_minutes, 5, 120);
  if (typeof c.featured_product === 'string') cfg.featured_product = c.featured_product;
  if (c.verify_fail_open === true) cfg.verify_fail_open = true;
  if (typeof c.banner === 'string') cfg.banner = c.banner.slice(0, 140);
  live.config = cfg;
  live.events = Array.isArray(ev) ? ev.filter((e: any) => e && typeof e.id === 'string' && typeof e.start === 'string' && typeof e.end === 'string').slice(0, 20) : [];
  live.minVersion = num(raw.min_version_code, 0, 1e9) ?? 0;
  for (const k of Object.keys(BASE_LIMITS) as AdPlacement[]) AD_LIMITS[k] = cfg.ad_limits?.[k] ?? BASE_LIMITS[k];
  live.loaded = true;
}

export async function loadConfig() { applyConfig(await native.fetchConfig()); return live; }

// ------------------------------------------------------------------ progress milestones (polled, so no game code changes)
import type { Game } from '../core/game';
let prev: { gw: number; region: number; step: number; done: boolean; reign: number } | null = null;
export function watchProgress(g: Game) {
  const st = g.st, cur = { gw: st.maxGw, region: st.regionUnlocked, step: st.tut.step, done: st.tut.done, reign: st.prestige.count };
  if (!prev) { prev = cur; return; }
  if (cur.step > prev.step && !cur.done) track('tutorial_step', { step: cur.step });
  if (cur.done && !prev.done) track('tutorial_complete', { play_min: Math.round(st.stats.play / 60) });
  if (Math.floor(cur.gw / 5) > Math.floor(prev.gw / 5)) track('wave_reached', { wave: cur.gw, reign: cur.reign + 1, play_min: Math.round(st.stats.play / 60) });
  if (cur.region > prev.region) track('region_unlocked', { region: cur.region, play_min: Math.round(st.stats.play / 60) });
  if (cur.reign > prev.reign) track(cur.reign === 1 ? 'first_succession' : 'succession', { reign: cur.reign + 1, play_min: Math.round(st.stats.play / 60) });
  // first use of each system (once per install)
  const firsts: [string, boolean][] = [['research', st.research.active.length > 0 || Object.keys(st.research.done).length > 0],
    ['expedition', st.exps.length > 0], ['relic_equip', Object.keys(st.relics.equipped).length > 0], ['structure', Object.values(st.structs).some(v => (v ?? 0) > 0)]];
  for (const [sys, used] of firsts) if (used && !firstSeen.has(sys)) { firstSeen.add(sys); if (!firstInit) track('first_use', { system: sys, play_min: Math.round(st.stats.play / 60) }); }
  firstInit = false;
  prev = cur;
}
const firstSeen = new Set<string>(); let firstInit = true;
