import { chromium } from 'playwright';
import { readFileSync, existsSync } from 'node:fs';
const dir = '/home/claude/necro/game/dist-dev';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
const mime = p => p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'application/javascript' : p.endsWith('.css') ? 'text/css' : p.endsWith('.json') ? 'application/json' : p.endsWith('.png') ? 'image/png' : 'font/ttf';
await ctx.route('https://appassets.necroimperium/**', r => { let p = new URL(r.request().url()).pathname.slice(1) || 'index.html'; const f = dir + '/' + p;
  if (!existsSync(f)) return r.fulfill({ status: 404, body: 'nf' }); r.fulfill({ status: 200, body: readFileSync(f), headers: { 'content-type': mime(p) } }); });
await ctx.addInitScript(() => { window.NecroNative = { vibrate() {}, flavor: () => 'dev', version: () => 'test', keepAwake() {}, telemetry: () => false, track() {} }; });
const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto('https://appassets.necroimperium/index.html'); await p.waitForTimeout(3500);
await p.evaluate(() => { const { g, ui } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal(); g.st.structs.heart = 12; });
await p.waitForTimeout(2000);
// the gate and terrace fires (world x ~ 180..520), then the inn door (backdrop x 418 -> world 158)
for (const [cx, n] of [[300, 'gate'], [380, 'gate2']]) { await p.evaluate(c => { const sc = window.__necro.ui.scene; sc.camX = sc.clampCam(c); sc.manualT = 999; }, cx);
  for (let i = 0; i < 3; i++) { await p.waitForTimeout(250); await p.screenshot({ path: `shots/fx-${n}-${i}.png` }); } }
await p.evaluate(() => { const sc = window.__necro.ui.scene; sc.camX = sc.clampCam(60); sc.manualT = 999; for (const r of sc.fxRun.values()) { r.g.mode = 'peek'; r.g.t = 0; } });
for (let i = 0; i < 6; i++) { await p.waitForTimeout(500); await p.screenshot({ path: `shots/fx-peek-${i}.png` }); }
await p.evaluate(() => { const sc = window.__necro.ui.scene; for (const r of sc.fxRun.values()) { r.g.mode = 'startle'; r.g.t = 0; } });
await p.waitForTimeout(2200); await p.screenshot({ path: `shots/fx-startle.png` });
console.log(JSON.stringify(errs), await p.evaluate(() => [...window.__necro.ui.scene.fxRun.values()].map(r => [r.fx.fire.length, r.fx.emitters.length, !!r.fx.glimpse, r.pts.length])));
await b.close();
