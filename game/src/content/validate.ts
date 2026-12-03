// Content checks: run by `npm run check:content` (and before every build) so a typo in a new region, unit or
// product fails the build instead of the game. Returns a list of problems; empty = fine.
import { DOORS, DOOR, CATA_ROOT } from './catacombs';
import { FORM_STATS } from './forms';
import { GLIMPSES, KEEPSAKE, KEEPSAKE_PER } from './keepsakes';
import { UNITS, UNIT, ENEMIES, BOSSES, ENEMY, REGIONS, SPELLS, STRUCTS, RESEARCH, RESEARCH_BY, RELICS, EXPEDITIONS, SIGILS, PRODUCTS, AD_LIMITS, SLOTS } from './index';

export function validateContent(sprites?: Set<string>): string[] {
  const out: string[] = [];
  const uniq = (what: string, ids: string[]) => { const seen = new Set<string>(); for (const id of ids) { if (seen.has(id)) out.push(`${what}: duplicate id "${id}"`); seen.add(id); } };
  uniq('units', UNITS.map(u => u.id)); uniq('enemies+bosses', [...ENEMIES, ...BOSSES].map(e => e.id)); uniq('regions', REGIONS.map(r => r.id));
  uniq('spells', SPELLS.map(s => s.id)); uniq('structures', STRUCTS.map(s => s.id)); uniq('research', RESEARCH.map(r => r.id));
  uniq('relics', RELICS.map(r => r.id)); uniq('expeditions', EXPEDITIONS.map(e => e.id)); uniq('sigils', SIGILS.map(s => s.id));
  uniq('products', PRODUCTS.map(p => p.id)); uniq('product skus', PRODUCTS.map(p => p.sku));

  for (const r of REGIONS) {
    for (const e of r.pool) if (!ENEMY[e]) out.push(`region ${r.id}: enemy "${e}" in pool does not exist`);
    for (const b of [r.midBoss, r.boss]) if (!ENEMY[b]) out.push(`region ${r.id}: boss "${b}" does not exist`);
  }
  for (const e of ENEMIES) if (e.region < 0 || e.region >= REGIONS.length) out.push(`enemy ${e.id}: region ${e.region} out of range`);
  for (const r of RESEARCH) for (const q of r.req ?? []) if (!RESEARCH_BY[q]) out.push(`research ${r.id}: requires unknown "${q}"`);
  const bossIds = new Set(BOSSES.map(b => b.id)), expIds = new Set(EXPEDITIONS.map(e => e.id));
  for (const r of RELICS) {
    if (!SLOTS.includes(r.slot)) out.push(`relic ${r.id}: unknown slot ${r.slot}`);
    if (r.source && !bossIds.has(r.source) && !expIds.has(r.source) && !REGIONS.some(g => g.id === r.source)) out.push(`relic ${r.id}: source "${r.source}" is not a boss, expedition or region`);
  }
  for (const p of PRODUCTS) {
    if (!/^ni_[a-z0-9_]+$/.test(p.sku)) out.push(`product ${p.id}: sku "${p.sku}" must look like ni_lower_case`);
    if (!p.perks.length) out.push(`product ${p.id}: no perks listed`);
  }
  // the Catacombs (MGDD §07b): doors link to real doors, every unit with B/C forms has exactly one tomb, spells exist
  uniq('door', DOORS.map(d => d.id));
  for (const d of DOORS) {
    for (const l of d.links) if (l !== CATA_ROOT && !DOOR[l]) out.push(`door ${d.id}: links to unknown "${l}"`);
    if (d.type === 'tomb' && (!d.unit || !UNIT[d.unit] || !FORM_STATS[d.unit])) out.push(`door ${d.id}: tomb of unknown or form-less unit "${d.unit}"`);
    if (d.type === 'spell' && !SPELLS.some(s => s.id === d.spell && s.crypt)) out.push(`door ${d.id}: spell "${d.spell}" is not a crypt spell`);
  }
  for (const id of Object.keys(FORM_STATS)) { if (!UNIT[id]) out.push(`forms: unknown unit "${id}"`); if (DOORS.filter(d => d.unit === id).length !== 1) out.push(`forms: unit ${id} needs exactly one tomb`); }
  for (const [k, v] of Object.entries(AD_LIMITS)) if (!(v >= 0 && v <= 20)) out.push(`ad limit ${k}: ${v} out of range`);
  if (sprites) {
    for (const u of UNITS) if (!sprites.has(u.sprite)) out.push(`unit ${u.id}: sprite "${u.sprite}" missing from the atlas`);
    for (const e of [...ENEMIES, ...BOSSES]) if (!sprites.has(e.sprite)) out.push(`enemy ${e.id}: sprite "${e.sprite}" missing from the atlas`);
  }
  // Glimpses and Keepsakes (MGDD §18b)
  for (const g of GLIMPSES) {
    if (!REGIONS.some(r => r.id === g.region)) out.push(`glimpse ${g.id}: unknown region ${g.region}`);
    if (!KEEPSAKE[g.keepsake]) out.push(`glimpse ${g.id}: unknown keepsake ${g.keepsake}`);
    else if (KEEPSAKE_PER[g.region] !== undefined && KEEPSAKE[g.keepsake].per !== KEEPSAKE_PER[g.region]) out.push(`keepsake ${g.keepsake}: per must be ${KEEPSAKE_PER[g.region]} (its region's Balance value)`);
    if (!g.bgs.length || g.bgs.some(b => !b.startsWith(REGIONS.find(r => r.id === g.region)?.bg ?? '?'))) out.push(`glimpse ${g.id}: bgs must be backdrops of its region`);
  }
  return out;
}
