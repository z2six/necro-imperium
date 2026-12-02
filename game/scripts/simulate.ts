// Economy simulator (guidelines 6.5). Plays the real logic core through simulated calendar days for six player
// profiles: sessions are played live by the greedy bot, gaps between sessions go through the real offline code,
// rewarded ads and purchases use the real reward functions. Prints milestone times and writes sim-latest.md to SIM_OUT, or to the PC's notes\ when it exists.
// Usage: tsx scripts/simulate.ts [days=7] [--smoke]   (--smoke: 1 day, 2 profiles, no file written; used by verify)
import { writeFileSync, existsSync } from 'node:fs';
import { necroLevel } from '../src/core/necro';
(globalThis as any).__DEV_TOOLS__ = false;
(globalThis as any).__BUILD_FLAVOR__ = 'test';
const { Game, DT } = await import('../src/core/game');
const { bot } = await import('../src/dev/bot');
const { AD_LIMITS } = await import('../src/core/content');
const { reliefTargets, nextArrival } = await import('../src/core/relief');

interface Profile { id: string; label: string; sessions: number; minutes: number; ads: boolean; buy: string[]; seals?: boolean }
const PROFILES: Profile[] = [
  { id: 'free-casual', label: 'free, casual', sessions: 3, minutes: 4, ads: false, buy: [] },
  { id: 'typical', label: 'typical (benchmark median: 4 × 3.5 min, ads)', sessions: 4, minutes: 3.5, ads: true, buy: [] },
  { id: 'free-engaged', label: 'free, engaged', sessions: 6, minutes: 10, ads: false, buy: [] },
  { id: 'ads-casual', label: 'ad-watcher, casual', sessions: 3, minutes: 4, ads: true, buy: [] },
  { id: 'ads-engaged', label: 'ad-watcher, engaged', sessions: 6, minutes: 10, ads: true, buy: [] },
  { id: 'payer-small', label: "payer, small (founder's coffin day 1)", sessions: 6, minutes: 10, ads: true, buy: ['coffin'] },
  { id: 'seal-buyer', label: 'seal buyer (engaged, ads; buys a €0.99 seal whenever relief would retake a region)', sessions: 6, minutes: 10, ads: true, buy: [], seals: true },
  { id: 'payer-large', label: 'payer, large (all four products day 1)', sessions: 6, minutes: 10, ads: true, buy: ['patronage', 'coffin', 'moonlit', 'spectral'] },
];
const MILESTONES: [string, (g: any) => boolean][] = [
  ['wave 10', g => g.st.maxGw >= 10],
  ['wave 30 (region 1 boss)', g => g.st.maxGw >= 30],
  ['region 2', g => g.st.regionUnlocked >= 1],
  ['region 3', g => g.st.regionUnlocked >= 2],
  ['first succession', g => g.st.prestige.count >= 1],
  ['second succession (reign 3: region rules)', g => g.st.prestige.count >= 2],
  ['eternal crypts (4th succession)', g => g.st.prestige.count >= 4],
  ['dominion (first ascension)', g => g.st.dominion.count >= 1],
  ['a challenge won', g => (g.st.tally.challenge ?? 0) >= 1],
  ['necromancer lv 10', g => necroLevel(g.st.necro.xp).lvl >= 10],
  ['lv 20', g => necroLevel(g.st.necro.xp).lvl >= 20],
  ['lv 30', g => necroLevel(g.st.necro.xp).lvl >= 30],
];

function run(p: Profile, days: number) {
  let g = new Game(); g.battle.headless = true; g.st.spellAuto = true; g.st.tut.done = true;
  let day = 0; (g as any).today = () => `sim-${day}`; (g as any).week = () => `sim-w${Math.floor(day / 7)}`;
  const hit: Record<string, { day: number; active: number }> = {};
  let active = 0, adViews = 0, sealsBought = 0;
  // seal buyer: before relief would arrive within the horizon, buy one €0.99 seal and place it there (chains onto a running seal)
  const buySeals = (horizon: number) => { if (!p.seals) return; for (const { i } of reliefTargets(g.st)) if (nextArrival(g.st, i) <= horizon) { g.grantSeals(1); if (g.seal(i, 'bought')) sealsBought++; } };
  const check = () => { for (const [n, f] of MILESTONES) if (!hit[n] && f(g)) hit[n] = { day: +(day + 1).toFixed(0), active: +(active / 3600).toFixed(2) }; };
  for (const id of p.buy) g.grantEntitlement(id);
  const patron = () => !!g.st.ent.patronage;
  const useAd = (pl: any) => { if ((p.ads || patron()) && g.adLeft(pl) > 0) { g.useAd(pl); if (!patron()) adViews++; return true; } return false; };
  const gap = 16 * 3600 / p.sessions;
  for (day = 0; day < days; day++) {
    for (let s = 0; s < p.sessions; s++) {
      // time away: overnight before the first session of a day, otherwise the spacing between sessions
      const away = day === 0 && s === 0 ? 0 : (s === 0 ? 8 * 3600 + gap - p.minutes * 60 : gap - p.minutes * 60);
      if (away > 0) buySeals(away);
      if (away > 0) { const rep = g.computeOffline(away); g.applyOffline(rep, useAd('offline2x') ? 2 : 1); }
      if (useAd('surge')) g.surge();
      if (useAd('chest')) g.grant(g.chestReward());
      if (g.st.exps.length && useAd('hasten')) g.hasten(0);
      const steps = Math.round(p.minutes * 60 / DT);
      for (let i = 0; i < steps; i++) {
        g.step(DT); active += DT;
        if (i % 40 === 0) { bot(g, { succeedAt: 75 }); buySeals(40 * DT); if (g.battle.headless !== true) { g.battle.headless = true; } check(); }
      }
    }
  }
  check();
  return { p, hit, adViews, sealsBought, end: { gw: g.st.maxGw, region: g.st.regionUnlocked + 1, reigns: g.st.prestige.count, sigils: g.st.prestige.earned, activeH: +(active / 3600).toFixed(1), lvl: necroLevel(g.st.necro.xp).lvl } };
}

const smoke = process.argv.includes('--smoke');
const days = smoke ? 1 : Number(process.argv.find(a => /^\d+$/.test(a)) ?? 7);
// SIM_ONLY=id,id runs just those profiles (a targeted check; sim-latest.md is then written only to an explicit SIM_OUT)
const only = (process.env.SIM_ONLY ?? '').split(',').filter(Boolean);
const list = smoke ? [PROFILES[1], PROFILES[5]] : only.length ? PROFILES.filter(p => only.includes(p.id)) : PROFILES;
const t0 = Date.now();
const res = list.map(p => run(p, days));
const fmt = (h?: { day: number; active: number }) => h ? `d${h.day} (${h.active}h)` : '–';
const head = `| profile | ${MILESTONES.map(m => m[0]).join(' | ')} | end of day ${days} | ad views | seals bought |`;
const sep = `|${'---|'.repeat(MILESTONES.length + 4)}`;
const rows = res.map(r => `| ${r.p.label} | ${MILESTONES.map(m => fmt(r.hit[m[0]])).join(' | ')} | wave ${r.end.gw}, region ${r.end.region}, ${r.end.reigns} reign(s), ${r.end.activeH}h played, lv ${r.end.lvl} | ${r.adViews} | ${r.sealsBought} |`);
const table = [head, sep, ...rows].join('\n');
console.log(table);
// invariants the simulator enforces on every run
let bad = 0;
const by = Object.fromEntries(res.map(r => [r.p.id, r]));
if (res.some(r => !r.hit['wave 10'])) { console.error('FAIL: a profile never reached wave 10 on day 1'); bad++; }
if (!smoke) {
  const t = (id: string, m: string) => by[id]?.hit[m] ? by[id].hit[m].day * 100 + by[id].hit[m].active : 1e9;
  if (t('ads-engaged', 'region 2') > t('free-engaged', 'region 2')) { console.error('FAIL: ads made region 2 slower'); bad++; }
  // no product may more than halve the time to the first succession compared with a free ad-watcher
  const act = (id: string) => by[id]?.hit['first succession']?.active ?? 1e9;
  if (act('payer-large') < act('ads-engaged') * .5 || act('payer-small') < act('ads-engaged') * .5) { console.error('FAIL: a product more than halves the time to the first succession'); bad++; }
}
// pacing targets (ECONOMY.md in the PC docs folder; Assumed until the owner sets them). Reported, not enforced, until Gate 3.
const targets: string[] = [];
if (!smoke) {
  const d = (id: string, m: string) => by[id]?.hit[m]?.day ?? 99;
  const T = (ok: boolean, txt: string) => targets.push(`- ${ok ? 'MET ' : 'MISS'} ${txt}`);
  const a = (id: string, m: string) => by[id]?.hit[m]?.active ?? 99;
  // owner's cadence (2026-11-30): a big unlock on days 1, 3 and 5 for a typical player
  const tp = (m: string) => d('typical', m);
  T(tp('wave 30 (region 1 boss)') === 1, `CADENCE typical: day 1 = first region conquered (now day ${tp('wave 30 (region 1 boss)')})`);
  T(tp('first succession') === 3, `CADENCE typical: day 3 = first succession and the sigil tree (now day ${tp('first succession')})`);
  T(Math.abs(tp('second succession (reign 3: region rules)') - 5) <= 1, `CADENCE typical: day 5 (±1) = third reign, region rules (now day ${tp('second succession (reign 3: region rules)')})`);
  T(tp('eternal crypts (4th succession)') >= 7, `CADENCE typical: eternal crypts after week 1 (now day ${tp('eternal crypts (4th succession)')})`);
  T(d('free-engaged', 'first succession') >= 2, `CADENCE free engaged: first succession not on day 1 (now day ${d('free-engaged', 'first succession')})`);
  T(a('free-engaged', 'first succession') >= 2, `free engaged: first succession after ≥ 2 active hours (concept §26 "mid game 2–20 h"; now ${a('free-engaged', 'first succession')} h)`);
  T(a('free-engaged', 'wave 30 (region 1 boss)') <= 2, `free engaged: first boss within the first 2 active hours (concept §26 "early game 0–2 h"; now ${a('free-engaged', 'wave 30 (region 1 boss)')} h)`);
  T(d('free-engaged', 'first succession') >= 3 && d('free-engaged', 'first succession') <= 5, `free engaged: first succession on day 3–5 (now day ${d('free-engaged', 'first succession')})`);
  T(d('free-casual', 'first succession') >= 5 && d('free-casual', 'first succession') <= 8, `free casual: first succession on day 5–8 (now day ${d('free-casual', 'first succession')})`);
  T(d('free-engaged', 'region 3') >= 3, `free engaged: region 3 not before day 3 (now day ${d('free-engaged', 'region 3')})`);
  T(d('payer-large', 'second succession (reign 3: region rules)') >= 3, `payer large: second succession not before day 3 (now day ${d('payer-large', 'second succession (reign 3: region rules)')})`);
  console.log('\npacing targets:\n' + targets.join('\n'));
}
console.log(`simulate: ${bad ? 'FAILED' : 'OK'} — ${list.length} profile(s) × ${days} day(s) in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
const simOut = process.env.SIM_OUT || (only.length ? '' : existsSync('C:/Programming/NecroImperium/notes') ? 'C:/Programming/NecroImperium/notes/sim-latest.md' : '');
if (!smoke && !simOut) console.log('sim-latest.md not written: set SIM_OUT, or run on the PC where notes exists');
if (!smoke && simOut) writeFileSync(simOut, `# Simulator result (latest)\n\nGenerated by \`npm run simulate\` on ${new Date().toISOString().slice(0, 10)}, ${days} simulated days. Cells: calendar day reached (active hours played).\n\n${table}\n\nPacing targets (Assumed, see ECONOMY.md):\n\n${targets.join('\n')}\n`);
if (bad) process.exit(1);
