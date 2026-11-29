import { chromium } from 'playwright';
import { readFileSync, existsSync } from 'node:fs';
const dir = '/home/claude/necro/game/dist-prod';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, hasTouch: true, isMobile: true });
const mime = p => p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'application/javascript' : p.endsWith('.css') ? 'text/css' : p.endsWith('.json') ? 'application/json' : p.endsWith('.png') ? 'image/png' : 'font/ttf';
await ctx.route('https://appassets.necroimperium/**', r => { let p = new URL(r.request().url()).pathname.slice(1) || 'index.html'; const f = dir + '/' + p;
  if (!existsSync(f)) return r.fulfill({ status: 404, body: 'nf' }); r.fulfill({ status: 200, body: readFileSync(f), headers: { 'content-type': mime(p) } }); });
const log = []; let window_del = 0; let doc = null;
const cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*', 'content-type': 'application/json' };
await ctx.route('https://identitytoolkit.googleapis.com/**', r => { if (r.request().method() === 'OPTIONS') return r.fulfill({ status: 204, headers: cors });
  const body = JSON.parse(r.request().postData()); log.push('auth ' + new URL(r.request().url()).pathname + ' ' + JSON.stringify({ postBody: body.postBody, idToken: body.idToken }));
  if (r.request().url().includes('accounts:delete')) { window_del = (window_del || 0) + 1; return window_del === 1 ? r.fulfill({ status: 400, headers: cors, body: JSON.stringify({ error: { message: 'CREDENTIAL_TOO_OLD_LOGIN_AGAIN' } }) }) : r.fulfill({ status: 200, headers: cors, body: '{}' }); }
  if (body.postBody?.startsWith('code=')) return r.fulfill({ status: 400, headers: cors, body: JSON.stringify({ error: { message: 'INVALID_IDP_RESPONSE : test' } }) });
  r.fulfill({ status: 200, headers: cors, body: JSON.stringify({ localId: 'pg1', displayName: 'Shin', idToken: 'tok', refreshToken: 'ref', expiresIn: '3600' }) }); });
await ctx.route('https://firestore.googleapis.com/**', r => { const m = r.request().method(); if (m === 'OPTIONS') return r.fulfill({ status: 204, headers: cors });
  log.push('firestore ' + m + ' ' + new URL(r.request().url()).pathname);
  if (m === 'PATCH') { doc = JSON.parse(r.request().postData()); return r.fulfill({ status: 200, headers: cors, body: JSON.stringify(doc) }); }
  if (!doc) return r.fulfill({ status: 404, headers: cors, body: '{}' }); r.fulfill({ status: 200, headers: cors, body: JSON.stringify(doc) }); });
await ctx.addInitScript(() => {
  window.NecroNative = { vibrate() {}, flavor: () => 'dev', version: () => '0.6.0-test', keepAwake() {}, hasGoogle: () => true, googleSignIn() {},
    hasPlayGames: () => true, playGamesCode: (id, inter) => { window.__pgcalls = (window.__pgcalls || 0) + 1; setTimeout(() => window.__onPlayGamesCode('4/abc', ''), 50); },
    hasAds: () => true, adsTest: () => true, adsInit: () => setTimeout(() => { for (const p of ['offline2x','surge','hasten','chest']) window.__onAds({ t: 'ready', p, ok: true }); window.__onAds({ t: 'privacy', required: true }); }, 200), adsShow: (p) => { window.__shown = p; setTimeout(() => window.__onAds({ t: 'done', p, earned: true }), 100); }, adsPrivacyRequired: () => true, adsPrivacy: () => { window.__priv = 1; },
    hasBilling: () => true, billingConnect: (csv) => { window.__skus = csv; setTimeout(() => { window.__onBilling({ t: 'ready', products: csv.split(',').map(s => ({ sku: s, price: '€ 4,99' })) }); window.__onBilling({ t: 'owned', skus: ['ni_theme_moonlit'] }); }, 100); }, billingBuy: (sku) => setTimeout(() => window.__onBilling({ t: 'purchased', sku, item: { sku, token: 'tok-' + sku, orderId: 'GPA.1' } }), 100), billingRestore: () => setTimeout(() => window.__onBilling({ t: 'owned', skus: ['ni_theme_moonlit'] }), 50),
    hasHub: () => true, telemetry: () => true, track: (n, p) => { (window.__ev = window.__ev || []).push(n); }, jsError: () => {}, setUser: (u) => { window.__uid = u; }, fetchConfig: () => setTimeout(() => window.__onConfig(JSON.stringify({ live_config: '{"ad_limits":{"surge":5},"banner":"blood moon weekend"}', events: '[]', min_version_code: '0' })), 50), versionCode: () => 11, notifySchedule: (j) => { window.__notif = JSON.parse(j); }, notifyCancel: () => {}, notifyAllowed: () => true, notifyRequest: () => {}, verifyPurchases: () => true, hubPost: (path, json, id) => { (window.__posts = window.__posts || []).push(path); setTimeout(() => window.__onHubPost(id, 200, path.includes('voided') ? JSON.stringify({ ok: true, voided: [] }) : JSON.stringify({ ok: true, state: 'purchased' })), 30); }, hubSend: (j) => { window.__hub = JSON.parse(j); setTimeout(() => window.onHubReport(true, '42'), 50); } };
});
const p = await ctx.newPage(); p.on('pageerror', e => log.push('PAGEERROR ' + e.message));
p.on('console', m => { if (m.type() === 'warning' || m.type() === 'error') log.push('console ' + m.text()); });
await p.goto('https://appassets.necroimperium/index.html'); await p.waitForTimeout(4000);
log.push('pg calls ' + await p.evaluate(() => window.__pgcalls) + ' session ' + await p.evaluate(() => Object.keys(localStorage).filter(k => k.includes('cloud') || k.includes('pg')).map(k => k + '=' + localStorage[k]).join(' ')));
const c = async s => { try { await p.click(s, { timeout: 3000 }); } catch { log.push('click fail ' + s); } await p.waitForTimeout(500); };
await c('[data-a=skiptut]'); await p.mouse.move(206, 880); await p.mouse.down(); await p.mouse.move(206, 500, { steps: 8 }); await p.mouse.up(); await p.waitForTimeout(600);
log.push('skus ' + await p.evaluate(() => window.__skus));
await c('[data-a="tab:shop"]'); await p.screenshot({ path: 'shots/b0.png' });
await c('[data-a^="ad:surge"]'); await p.waitForTimeout(400); log.push('ad shown ' + await p.evaluate(() => window.__shown)); await p.screenshot({ path: 'shots/a1.png' });
await c('[data-a="buy:patronage"]'); await p.waitForTimeout(500); await p.screenshot({ path: 'shots/b1.png' });
await c('[data-a=restore]'); await p.waitForTimeout(500);
await p.keyboard.press('Escape');
await p.evaluate(() => { document.querySelector('#modal')?.classList.remove('show'); });
await c('[data-a=settings]'); await c('[data-a=cloud]'); await c('[data-a=cdel]'); await c('[data-a=cdelok]'); await p.waitForTimeout(1500);
log.push('after delete: session=' + await p.evaluate(() => localStorage.getItem('necro.prod.cloud')) + ' noauto=' + await p.evaluate(() => localStorage.getItem('necro.prod.noauto')));
await p.evaluate(() => { document.dispatchEvent(new Event('visibilitychange')); });
log.push('events ' + JSON.stringify(await p.evaluate(() => window.__ev)));
log.push('posts ' + JSON.stringify(await p.evaluate(() => window.__posts)));
log.push('surge limit text ' + await p.evaluate(() => document.body.innerText.includes('blood moon')));
console.log(log.join('\n')); await b.close();
