import { chromium } from 'playwright';
import { readFileSync, existsSync } from 'node:fs';
const dir = '/home/claude/necro/game/dist-dev';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
const mime = p => p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'application/javascript' : p.endsWith('.css') ? 'text/css' : p.endsWith('.json') ? 'application/json' : p.endsWith('.png') ? 'image/png' : 'font/ttf';
await ctx.route('https://appassets.necroimperium/**', r => { let p = new URL(r.request().url()).pathname.slice(1) || 'index.html'; const f = dir + '/' + p;
  if (!existsSync(f)) return r.fulfill({ status: 404, body: 'nf' }); r.fulfill({ status: 200, body: readFileSync(f), headers: { 'content-type': mime(p) } }); });
await ctx.addInitScript(() => { window.NecroNative = { vibrate() {}, flavor: () => 'dev', version: () => 'test', keepAwake() {}, telemetry: () => false, track() {} }; });
const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
await p.goto('https://appassets.necroimperium/index.html'); await p.waitForTimeout(3500);
const form = +(process.env.FORM ?? 0), tag = process.env.TAG ?? 'u';
await p.evaluate((form) => { const { g, ui } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal(); ui.scene.formIdx = form;
  const keys = ['thrall','warrior','archer','spearman','boneguard','rotting','hulk','ghoul','bileghoul','wisp','wraith','acolyte','gravepriest'];
  const U = window.__necro.UNITS ?? null; const b = g.battle;
  console.log('A units', Object.keys(ui.scene.A.units).length, 'proj', Object.keys(ui.scene.A.proj).length);
  if (U) keys.forEach((k, i) => { const d = U.find(u => u.id === k); if (d) b.spawnUnit(d, false, 130 + (i % 5) * 28, 372 + Math.floor(i / 5) * 34); });
}, form);
await p.waitForTimeout(1200);
await p.evaluate(() => { const { g, ui } = window.__necro; const sc = ui.scene; g.battle.foes.length = 0;
  const fr = sc.frame.bind(sc); const pos = new Map();
  sc.frame = (dt, a) => { g.battle.foes.length = 0; g.battle.units.forEach((e, i) => { if (!pos.has(e.id)) pos.set(e.id, [150 + (pos.size % 5) * 30, 380 + Math.floor(pos.size / 5) * 30]); const s = pos.get(e.id); e.x = e.px = s[0]; e.y = e.py = s[1]; if (e.state !== 'dead') e.state = 'idle'; }); return fr(dt, a); }; });
await p.evaluate(() => { const sc = window.__necro.ui.scene; sc.camX = sc.clampCam(120); sc.manualT = 999; });
await p.waitForTimeout(800);
const LIGHTS = [null,
  { keys: [{ x: 0, y: 0, dx: .55, dy: -.83, col: '#ff4535', a: .95, w: 1 }], noFire: true },
  { keys: [{ x: 40, y: 470, col: '#8dff5a', a: .95, w: 1 }], noFire: true },
  { keys: [{ x: 230, y: 380, col: '#ffb060', a: 1, w: 1 }], noFire: true }];
for (let st = 0; st < 5; st++) for (let L = 0; L < 4; L++) {
  await p.evaluate(([st, o]) => { const sc = window.__necro.ui.scene; sc.rimStyle = st; sc.rimOverride = o; }, [st, LIGHTS[L]]);
  await p.waitForTimeout(250); await p.screenshot({ path: `shots/rim-${st}-${L}.png`, clip: { x: 40, y: 600, width: 300, height: 230 } });
}
console.log(JSON.stringify(errs)); await b.close();
