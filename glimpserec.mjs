import { chromium } from 'playwright';
import { readFileSync, existsSync } from 'node:fs';
const dir = '/home/claude/necro/game/dist-dev';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
const mime = p => p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'application/javascript' : p.endsWith('.css') ? 'text/css' : p.endsWith('.json') ? 'application/json' : p.endsWith('.png') ? 'image/png' : 'font/ttf';
await ctx.route('https://appassets.necroimperium/**', r => { let p = new URL(r.request().url()).pathname.slice(1) || 'index.html'; const f = dir + '/' + p;
  if (!existsSync(f)) return r.fulfill({ status: 404, body: 'nf' }); r.fulfill({ status: 200, body: readFileSync(f), headers: { 'content-type': mime(p) } }); });
await ctx.addInitScript(() => { window.NecroNative = { vibrate() {}, flavor: () => 'dev', version: () => 'test', keepAwake() {}, telemetry: () => false, track() {} }; });
const p = await ctx.newPage();
await p.goto('https://appassets.necroimperium/index.html'); await p.waitForTimeout(3500);
// pause the real clock and step the scene by hand, so every frame is exactly 1/20 s of game time
await p.evaluate(() => { const { g, ui, runtime } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal(); runtime.paused = true; });
await p.waitForTimeout(1500);
await p.evaluate(() => { const sc = window.__necro.ui.scene; sc.camX = sc.clampCam(80); sc.manualT = 9999; for (const r of sc.fxRun.values()) { r.g.mode = 'idle'; r.g.t = 0; r.g.next = .5; }
  sc._f = sc.frame.bind(sc); sc.frame = () => {}; });
const N = +(process.env.N ?? 140);
for (let i = 0; i < N; i++) {
  await p.evaluate((i) => { const sc = window.__necro.ui.scene; const r = [...sc.fxRun.values()][0];
    if (i === 100) { r.g.mode = 'startle'; r.g.t = 0; } sc._f(.05, 1); }, i);
  await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
  await p.screenshot({ path: `/tmp/grec/f${String(i).padStart(4, '0')}.png`, clip: { x: 0, y: 300, width: 412, height: 560 } });
}
await b.close();
