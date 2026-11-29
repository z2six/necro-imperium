import { chromium } from 'playwright';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, hasTouch: true, isMobile: true });
const p = await ctx.newPage(); const log = []; p.on('pageerror', e => log.push('PAGEERROR ' + e.message)); p.on('console', m => { if (m.type() === 'error') log.push(m.text()); });
await p.goto('http://localhost:4173/'); await p.waitForTimeout(3500);
const c = async (s, w = 300) => { try { await p.click(s, { timeout: 2000 }); } catch { log.push('fail ' + s); } await p.waitForTimeout(w); };
await c('[data-a=skiptut]'); await c('[data-a=dev]'); await c('[data-d="tab:profiles"]'); await c('[data-d="prof:r3"]'); await c('[data-d=x]', 2500);
const shot = async n => { await p.screenshot({ path: `/home/claude/necro/shots/${n}.png`, clip: { x: 0, y: 480, width: 412, height: 435 } }); };
await shot('f0');
await p.evaluate(() => { const n = window.__necro; n.g.st.spellAuto = false; for (const k of Object.keys(n.g.battle.cd)) n.g.battle.cd[k] = 0; });
await p.evaluate(() => window.__necro.g.cast('wall')); await p.waitForTimeout(150); await shot('f1'); await p.waitForTimeout(500); await shot('f2');
await p.evaluate(() => window.__necro.g.cast('plague')); await p.waitForTimeout(900); await shot('f3');
await p.evaluate(() => window.__necro.g.cast('burst')); await p.waitForTimeout(220); await shot('f4'); await p.waitForTimeout(250); await shot('f5'); await p.waitForTimeout(700); await shot('f6');
// rise: kill some units
await p.evaluate(() => { const b = window.__necro.g.battle; for (const u of b.units.slice(0, 6)) b.kill(u, null); });
await p.evaluate(() => { const b = window.__necro.g.battle; for (const r of b.respawn) r.t = 0; });
await p.waitForTimeout(350); await shot('f7');
// pan
await p.mouse.move(300, 700); await p.mouse.down(); await p.mouse.move(150, 705, { steps: 8 }); await p.mouse.up(); await p.waitForTimeout(200);
log.push('camX ' + await p.evaluate(() => window.__necro.scene.camX));
await shot('f8');
console.log(log.join('\n')); await b.close();
