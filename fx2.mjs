import { chromium } from 'playwright';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, hasTouch: true, isMobile: true });
const p = await ctx.newPage(); const log = []; p.on('pageerror', e => log.push('PAGEERROR ' + e.message));
await p.goto('http://localhost:4173/'); await p.waitForTimeout(3500);
const c = async (s, w = 300) => { try { await p.click(s, { timeout: 2000 }); } catch { log.push('fail ' + s); } await p.waitForTimeout(w); };
await c('[data-a=skiptut]'); await c('[data-a=dev]'); await c('[data-d="tab:profiles"]'); await c('[data-d="prof:r1mid"]'); await c('[data-d=x]', 1500);
await p.evaluate(() => { const n = window.__necro; n.g.st.spellAuto = false; Object.assign(n.g.st.structs, { heart: 20, circle: 10, well: 5, yard: 10, graveyard: 16, library: 5, reliquary: 2, throne: 1 }); n.g.recompute(); n.scene.pan(-999); });
await p.waitForTimeout(800);
await p.screenshot({ path: '/home/claude/necro/shots/g0.png', clip: { x: 0, y: 420, width: 412, height: 495 } });
await p.evaluate(() => { const b = window.__necro.g.battle; for (const u of b.units.slice(0, 5)) b.kill(u, null); for (const r of b.respawn) r.t = 0; });
for (let i = 0; i < 3; i++) { await p.waitForTimeout(120); await p.screenshot({ path: `/home/claude/necro/shots/r${i}.png`, clip: { x: 0, y: 600, width: 412, height: 315 } }); }
await p.waitForTimeout(2500);
await p.evaluate(() => { const n = window.__necro; n.g.battle.cd.burst = 0; n.scene.manualT = 0; });
await p.waitForTimeout(1500);
await p.evaluate(() => { const n = window.__necro; n.runtime.paused = false; n.g.cast('burst'); });
for (let i = 0; i < 6; i++) { await p.waitForTimeout(90); await p.screenshot({ path: `/home/claude/necro/shots/b${i}.png`, clip: { x: 0, y: 600, width: 412, height: 315 } }); }
console.log(log.join('\n')); await b.close();
