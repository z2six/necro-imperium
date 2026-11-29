// Generates dev test profiles by letting the greedy bot play the real simulation headlessly.
// Output: src/dev/profiles.json (only ever imported by the dev-only module).
import { writeFileSync } from 'node:fs';
(globalThis as any).__BUILD_FLAVOR__ = 'test';
const { Game, DT } = await import('../src/core/game');
const { bot } = await import('../src/dev/bot');

const targets: { id: string; name: string; desc: string; until: (g: any) => boolean }[] = [
  { id: 'r1mid', name: 'frostgrave, wave 12', desc: 'region 1 midgame: several unit types, library unlocked', until: g => g.st.maxGw >= 12 },
  { id: 'r1boss', name: 'before sir aldren', desc: 'wave 29 of region 1, ready for the first region boss', until: g => g.st.maxGw >= 29 },
  { id: 'r2', name: 'ashen hamlet start', desc: 'region 2 just unlocked', until: g => g.st.regionUnlocked >= 1 },
  { id: 'r3', name: 'greywall barricades', desc: 'region 3 just unlocked, throne of succession available', until: g => g.st.regionUnlocked >= 2 },
  { id: 'presucc', name: 'pre-succession', desc: 'late region 3, throne built, succession worth taking', until: g => g.st.maxGw >= 80 && g.canSucceed() },
];
const out: any[] = [];
const g = new Game(); g.battle.headless = true; g.st.spellAuto = true; g.st.tut.done = true;
let ti = 0; const t0 = Date.now(); let i = 0;
while (ti < targets.length && g.st.clock < 40 * 3600) {
  g.step(DT); if (++i % 40 === 0) bot(g);
  if (targets[ti].until(g)) {
    const t = targets[ti++]; console.log(`${t.id} at ${(g.st.clock / 3600).toFixed(2)}h gw${g.st.maxGw}`);
    out.push({ id: t.id, name: t.name, desc: t.desc, hours: +(g.st.clock / 3600).toFixed(2), state: JSON.parse(JSON.stringify(g.st)) });
  }
}
// post-succession: take the succession from the last snapshot, then play 30 more minutes
if (g.canSucceed()) {
  const n = g.succession(); g.battle.headless = true; g.st.spellAuto = true;
  for (let k = 0; k < 1800 / DT; k++) { g.step(DT); if (k % 40 === 0) bot(g); }
  console.log(`postsucc +${n} sigils`);
  out.push({ id: 'postsucc', name: 'second reign', desc: `after one throne succession (+${n} sigils), 30 minutes in`, hours: +(g.st.clock / 3600).toFixed(2), state: JSON.parse(JSON.stringify(g.st)) });
}
for (const p of out) { p.state.exps = []; p.state.log = []; }
writeFileSync(new URL('../src/dev/profiles.json', import.meta.url), JSON.stringify(out));
console.log('done in', ((Date.now() - t0) / 1000).toFixed(1), 's');
