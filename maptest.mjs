import { chromium } from 'playwright';
import { readFileSync, existsSync } from 'node:fs';
const dir = '/home/claude/necro/game/dist-dev';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, hasTouch: true, isMobile: true });
const mime = p => p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'application/javascript' : p.endsWith('.css') ? 'text/css' : p.endsWith('.json') ? 'application/json' : p.endsWith('.png') ? 'image/png' : 'font/ttf';
await ctx.route('https://appassets.necroimperium/**', r => { let p = new URL(r.request().url()).pathname.slice(1) || 'index.html'; const f = dir + '/' + p;
  if (!existsSync(f)) return r.fulfill({ status: 404, body: 'nf' }); r.fulfill({ status: 200, body: readFileSync(f), headers: { 'content-type': mime(p) } }); });
await ctx.addInitScript(() => { window.NecroNative = { vibrate() {}, flavor: () => 'dev', version: () => '0.11.0-test', keepAwake() {}, telemetry: () => true, track: (n, p) => { (window.__ev = window.__ev || []).push(n + ' ' + JSON.stringify(p ?? {})); } }; });
const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto('https://appassets.necroimperium/index.html'); await p.waitForTimeout(3500);
// skip the tutorial and close any open card
await p.evaluate(() => { const { g, ui } = window.__necro; g.st.tut.done = true; ui.coach(null); ui.closeModal(); });
// 1) conquest after a relic card: the relic card must stay, the ceremony follows
await p.evaluate(() => { const { g, ui } = window.__necro; ui.relicFound('bloodvial'); g.st.wave = 30; g.battle.conquer(0); ui.battleEvents(); g.battle.events.length = 0; });
const first = await p.evaluate(() => document.querySelector('#modal h2')?.textContent);
await p.evaluate(() => window.__necro.ui.closeModal()); await p.waitForTimeout(100);
const second = await p.evaluate(() => document.querySelector('#modal h2')?.textContent);
await p.screenshot({ path: 'shots/conquest.png' });
await p.click('[data-a^="raisecrypt"]'); await p.waitForTimeout(300);
// 2) map in the first reign
await p.evaluate(() => { const { g } = window.__necro; g.st.maxGw = 40; g.st.region = 1; g.st.wave = 11; g.st.regionUnlocked = 1; g.recompute(); });
await p.click('#mapb'); await p.waitForTimeout(300);
await p.screenshot({ path: 'shots/map-reign1.png' });
const m1 = await p.evaluate(() => document.querySelector('.wm')?.innerText);
await p.evaluate(() => window.__necro.ui.closeModal());
// 3) after three successions: banners faded, rules on, eternal crypts
await p.evaluate(() => { const { g } = window.__necro; const st = g.st; st.prestige.count = 4; st.realm.held = {}; st.realm.record = { frost: 4, ash: 4, eclipse: 3 }; st.realm.held.frost = true; st.realm.record.frost = 5; st.res.shards = 200; st.region = 1; st.wave = 5; st.maxGw = 34; g.recompute(); });
await p.click('#mapb'); await p.waitForTimeout(300);
await p.click('[data-a="crypt:ash"]'); await p.waitForTimeout(300);
const crypt = await p.evaluate(() => window.__necro.g.st.realm.crypts);
await p.screenshot({ path: 'shots/map-reign4.png' });
await p.evaluate(() => { document.querySelector('.wmv').scrollTop = 0; }); await p.waitForTimeout(100);
await p.screenshot({ path: 'shots/map-reign4-top.png' });
const ev = await p.evaluate(() => (window.__ev || []).filter(e => /map_open|region_conquered|eternal_crypt/.test(e)));
console.log(JSON.stringify({ first, second, crypt, ev, errs }, null, 1)); console.log(m1);
await b.close();
