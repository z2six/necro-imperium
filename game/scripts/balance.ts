// Headless pacing check: a greedy bot plays the real simulation and logs progression over time.
import { Game, DT } from '../src/core/game';
import { UNITS } from '../src/core/content';
import { bot as runBot } from '../src/dev/bot';
(globalThis as any).__DEV_TOOLS__ = false;
const HOURS = Number(process.argv[2] ?? 3);
const g = new Game();
g.battle.headless = true;
g.st.spellAuto = true;
let lastLog = -1; const t0 = Date.now();
const total = HOURS * 3600 / DT;
for (let i = 0; i < total; i++) {
  g.step(DT);
  if (i % 40 === 0) runBot(g, { succeedAt: 75, log: console.log });
  const min = Math.floor(g.st.clock / 600);
  if (min !== lastLog) {
    lastLog = min; const st = g.st;
    const army = UNITS.filter(u => st.units[u.id].n).map(u => `${u.id}${st.units[u.id].n}@${st.units[u.id].lvl}`).join(' ');
    console.log(`${(st.clock / 60).toFixed(0).padStart(4)}m r${st.region} w${st.wave} max${st.maxGw} farm${+st.farming} retreats${st.stats.retreats} | souls ${st.res.souls.toExponential(1)} gold ${st.res.gold.toExponential(1)} corpses ${st.res.corpses.toFixed(0)} ess ${st.res.essence.toFixed(0)} | cap ${g.m.cap} heart${st.structs.heart} | ${army}`);
  }
}
console.log('done in', ((Date.now() - t0) / 1000).toFixed(1), 's; research', Object.keys(g.st.research.done).length, 'relics', Object.keys(g.st.relics.owned).join(','));
