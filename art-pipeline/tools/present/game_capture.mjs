// Captures one paused game frame layer by layer (scene.sc colour, scene.lc light, scene.ec emissive, scene.shc shadows) plus
// the screenshot, at the start position and panned to the gate. Needs a dev build (npm run build:dev in game/).
// usage: node game_capture.mjs <out dir>   (GAME_DIST overrides the dist-dev path; run where 'playwright' resolves)
import { chromium } from 'playwright';
import { readFileSync, existsSync } from 'node:fs';
const dir = process.env.GAME_DIST || new URL('../../../game/dist-dev', import.meta.url).pathname, out = process.argv[2] || '/tmp/shot';
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
const mime = p => p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'application/javascript' : p.endsWith('.css') ? 'text/css' : p.endsWith('.json') ? 'application/json' : p.endsWith('.png') ? 'image/png' : 'font/ttf';
await ctx.route('https://appassets.necroimperium/**', r => { let p = new URL(r.request().url()).pathname.slice(1) || 'index.html'; const f = dir + '/' + p;
  if (!existsSync(f)) return r.fulfill({ status: 404, body: 'nf' }); r.fulfill({ status: 200, body: readFileSync(f), headers: { 'content-type': mime(p) } }); });
await ctx.addInitScript(() => { window.NecroNative = { vibrate() {}, flavor: () => 'dev', version: () => 'test', keepAwake() {}, telemetry: () => false, track() {} }; });
const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto('https://appassets.necroimperium/index.html'); await p.waitForTimeout(3500);
await p.evaluate(() => { const { g, ui } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal(); g.st.region = 0; g.st.wave = 6; g.recompute(); });
await p.evaluate(() => { const { g, ui } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal(); g.st.region = 0; g.st.wave = 6; g.recompute(); });
const fs = await import('node:fs');
async function grab(tag) {
  await p.evaluate(() => { window.__raf = window.requestAnimationFrame; window.requestAnimationFrame = cb => { window.__pend = cb; return 0; }; });
  await p.waitForTimeout(400);
  const d = await p.evaluate(() => { const s = window.__necro.ui.scene ?? window.__necro.scene; return { sc: s.sc.toDataURL(), lc: s.lc.toDataURL(), ec: s.ec.toDataURL(), shc: s.shc.toDataURL(), vw: s.vw, vh: s.vh, k: s.k, camX: s.camX, sw: s.sc.width, sh: s.sc.height, lw: s.lc.width, ew: s.ec.width }; });
  for (const k of ['sc', 'lc', 'ec', 'shc']) fs.writeFileSync(`${out}/${tag}_${k}.png`, Buffer.from(d[k].split(',')[1], 'base64'));
  await p.screenshot({ path: `${out}/${tag}_final.png` });
  console.log(tag, JSON.stringify({ vw: d.vw, vh: d.vh, k: d.k, camX: d.camX, sw: d.sw, sh: d.sh, lw: d.lw, ew: d.ew }));
  await p.evaluate(() => { window.requestAnimationFrame = window.__raf; if (window.__pend) window.__raf(window.__pend); });
}
await p.waitForTimeout(12000); await grab('start');
await p.evaluate(() => { const s = window.__necro.ui.scene ?? window.__necro.scene; if (s && s.pan) s.pan(260); });
await p.waitForTimeout(7000); await grab('gate');
console.log(JSON.stringify(errs)); await b.close();
