import { chromium } from 'playwright';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, hasTouch: true, isMobile: true });
const p = await ctx.newPage(); const log = []; p.on('pageerror', e => log.push('PAGEERROR ' + e.message));
await p.goto('http://localhost:4173/'); await p.waitForTimeout(3500);
const c = async (s, w = 300) => { try { await p.click(s, { timeout: 2000 }); } catch { log.push('fail ' + s); } await p.waitForTimeout(w); };
await c('[data-a=skiptut]'); await c('[data-a=dev]'); await c('[data-d="tab:profiles"]'); await c('[data-d="prof:r1mid"]'); await c('[data-d=x]', 4000);
for (let k = 0; k < 40; k++) { const r = await p.evaluate(() => { const n = window.__necro; n.g.st.spellAuto = false; n.g.battle.cd.burst = 0; const ok = n.g.cast('burst'); if (ok) n.runtime.speed = .05; return ok; }); if (r) { log.push('cast at try ' + k); break; } await p.waitForTimeout(250); }
// step frames manually while paused: scene still renders with dt; fx advance by frame dt.
for (let i = 0; i < 6; i++) { await p.waitForTimeout(400); await p.screenshot({ path: `/home/claude/necro/shots/b${i}.png`, clip: { x: 0, y: 600, width: 412, height: 315 } }); }
log.push(JSON.stringify(await p.evaluate(() => window.__necro.scene.fx.map(f => f.kind + ':' + f.t.toFixed(2)))));
console.log(log.join('\n')); await b.close();
