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
await p.addInitScript(() => { window.REG = 1; });
await p.goto('https://appassets.necroimperium/index.html'); await p.waitForTimeout(3500);
const heart = +(process.env.HEART ?? 20);
await p.evaluate((heart) => { const { g, ui } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal();
  g.st.region = +(window.REG ?? 0); Object.assign(g.st.structs, { heart, yard: 10, well: 5, circle: 10, library: 5, reliquary: 1, throne: 1, graveyard: 16 }); }, heart);
await p.waitForTimeout(9000);
if (process.env.DBG) await p.evaluate(() => { const sc = window.__necro.ui.scene; const o = sc.flushShadows; sc.flushShadows = function () { o.call(this, 1); }; });
const tag = process.env.TAG ?? 'a';
for (const [cx, name] of [[-260, 'L'], [-140, 'L2'], [-60, 'M'], [150, 'R']]) {
  await p.evaluate((cx) => { const sc = window.__necro.ui.scene; sc.camX = sc.clampCam(cx); sc.manualT = 99; }, cx);
  await p.waitForTimeout(500); await p.screenshot({ path: `shots/sh-${tag}-${name}.png` });
}
console.log(JSON.stringify(errs)); await b.close();
