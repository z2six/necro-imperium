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
await p.waitForTimeout(1500); await p.screenshot({ path: 'shots/pan-start.png' });
const s = () => p.evaluate(() => { const sc = window.__necro.ui.scene; return [Math.round(sc.camX), sc.minCam, sc.maxCam]; });
console.log('start', await s());
// real drag with touch-like pointer
for (const [from, to, name] of [[100, 380, 'left'], [260, 10, 'right'], [260, 10, 'right2'], [260, 10, 'right3'], [260, 10, 'right4'], [260, 10, 'right5']]) {
  await p.mouse.move(from, 300); await p.mouse.down(); for (let i = 1; i <= 10; i++) await p.mouse.move(from + (to - from) * i / 10, 300); await p.mouse.up();
  await p.waitForTimeout(400); console.log(name, await s()); await p.screenshot({ path: `shots/pan-${name}.png` });
}
console.log(JSON.stringify(errs)); await b.close();
