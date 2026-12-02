// Targeted pacing check (Balance): continuous play from a new save; prints the active minute at waves 10, 20 and 30.
// Usage: tsx scripts/pace.ts
(globalThis as any).__DEV_TOOLS__ = false;
(globalThis as any).__BUILD_FLAVOR__ = 'test';
const { Game, DT } = await import('../src/core/game');
const { bot } = await import('../src/dev/bot');
const g = new Game(); g.battle.headless = true; g.st.spellAuto = true; g.st.tut.done = true;
const want = [10, 20, 30]; const out: string[] = [];
let t = 0;
for (let i = 0; i < 90 * 60 / DT && want.length; i++) {
  g.step(DT); t += DT;
  if (i % 40 === 0) bot(g, { succeedAt: 75 });
  while (want.length && g.st.maxGw >= want[0]) out.push(`wave ${want.shift()}: ${(t / 60).toFixed(1)} min`);
}
console.log(out.join('\n') || 'none reached in 90 min'); console.log(`maxGw ${g.st.maxGw} after ${(t / 60).toFixed(1)} min`);
