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
await p.evaluate(() => { const { g, ui } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal(); g.st.regionUnlocked = 2; });
for (const [r, w] of [[0, 5], [0, 15], [0, 27], [1, 5], [1, 15], [1, 27], [2, 5], [2, 15], [2, 27]]) {
  await p.evaluate(([r, w]) => { const { g } = window.__necro; g.st.region = r; g.st.wave = w; g.battle.advanceTo(r, w); g.recompute(); }, [r, w]);
  await p.waitForTimeout(5000); await p.screenshot({ path: `shots/all-${r}-${w}.png` });
}
console.log(JSON.stringify(errs)); await b.close();
