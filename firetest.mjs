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
await p.waitForTimeout(6000);
// pin the fighters around the fire at (292, 352): one close, one mid, one far; freeze them each frame
await p.evaluate(() => { const { g, ui } = window.__necro; const sc = ui.scene; const spots = [[275, 372], [320, 392], [250, 420], [360, 445], [200, 440], [300, 455]];
  const fr = sc.frame.bind(sc); sc.frame = (dt, a) => { const all = [...g.battle.units, ...g.battle.foes].filter(e => e.state !== 'dead');
    all.forEach((e, i) => { const s = spots[i % spots.length]; e.x = e.px = s[0]; e.y = e.py = s[1]; e.state = 'idle'; }); return fr(dt, a); };
  sc.camX = sc.clampCam(190); sc.manualT = 99; });
for (const i of [0, 1, 2]) { await p.waitForTimeout(300); await p.screenshot({ path: `shots/fire-${i}.png` }); }
console.log(JSON.stringify(errs)); await b.close();
