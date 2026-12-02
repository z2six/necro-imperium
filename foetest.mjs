import { chromium } from 'playwright';
import { readFileSync, existsSync } from 'node:fs';
const dir = '/home/claude/necro/game/dist-dev';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
const mime = p => p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'application/javascript' : p.endsWith('.css') ? 'text/css' : p.endsWith('.json') ? 'application/json' : p.endsWith('.png') ? 'image/png' : 'font/ttf';
await ctx.route('https://appassets.necroimperium/**', r => { let p = new URL(r.request().url()).pathname.slice(1) || 'index.html'; const f = dir + '/' + p;
  if (!existsSync(f)) return r.fulfill({ status: 404, body: 'nf' }); r.fulfill({ status: 200, body: readFileSync(f), headers: { 'content-type': mime(p) } }); });
await ctx.addInitScript(() => { window.NecroNative = { vibrate() {}, flavor: () => 'dev', version: () => 'test', keepAwake() {}, telemetry: () => false, track() {} }; });
const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); else if (m.text().startsWith('FOES')) console.log(m.text()); });
await p.goto('https://appassets.necroimperium/index.html'); await p.waitForTimeout(3500);
await p.evaluate((FOES) => { const { g, ui } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal();
  console.log('FOES', Object.keys(ui.scene.A.foes).join(','), 'proj', Object.keys(ui.scene.A.proj).filter(k => /xbow|exorcist|lantern|scout/.test(k)).join(','));
  const b = g.battle; b.queue = []; b.foes.length = 0; const ids = FOES.split(',');
  ids.forEach((id, i) => { const e = b.spawnFoe(id); const f = b.foes[b.foes.length - 1]; f.x = f.px = 250 + (i % 4) * 55; f.y = f.py = 380 + Math.floor(i / 4) * 50; });
  const U = window.__necro.UNITS; ['warrior','archer','thrall','spearman'].forEach((k, i) => { const d = U.find(u => u.id === k); b.spawnUnit(d, false, 200, 380 + i * 20); });
  const sc = ui.scene; sc.camX = sc.clampCam(180); sc.manualT = 999; }, process.env.FOES || 'recruit,torchbearer,warden,ranger,sister,paladin,huntmaster,aldren');
for (let i = 0; i < 10; i++) { await p.waitForTimeout(300); await p.screenshot({ path: `shots/foe-${i}.png` }); }
console.log(JSON.stringify(errs)); await b.close();
