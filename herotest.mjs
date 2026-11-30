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
await p.evaluate(() => { const { g, ui } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal(); });
await p.evaluate(() => { const sc = window.__necro.ui.scene; sc.hero = { s: 'spawn', t: 0 }; sc.home(); sc.manualT = 999; });
for (let i = 0; i < 14; i++) { await p.waitForTimeout(150); await p.screenshot({ path: `shots/hero-${i}.png` }); }
await p.waitForTimeout(2000); await p.evaluate(() => { const sc = window.__necro.ui.scene; sc.home(); sc.manualT = 999; window.__necro.g.battle.necroCast = .5; }); for (let i = 0; i < 8; i++) { await p.waitForTimeout(90); await p.screenshot({ path: `shots/herob-${i}.png` }); }
await p.evaluate(() => { const sc = window.__necro.ui.scene; sc.home(); sc.manualT = 999; sc.hero = { s: 'death', t: 0 }; }); for (let i = 0; i < 7; i++) { await p.waitForTimeout(150); await p.screenshot({ path: `shots/heroc-${i}.png` }); }
console.log(JSON.stringify(errs)); await b.close();
